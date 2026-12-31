"""Run the post-launch analysis in DuckDB. Only aggregated data leaves the connection."""

import argparse
from pathlib import Path

import duckdb


HERE = Path(__file__).resolve().parent


def validate(db):
    checks = {
        "duplicate opportunity or invalid order history": """
            SELECT count(*) - count(DISTINCT (account_id, product))
                   + countif(previous_order >= last_order OR last_order >= eligible_at::DATE)
            FROM eligible""",
        "conflicting event retries": """
            SELECT count(*)-count(DISTINCT event_id) FROM (SELECT DISTINCT * FROM events)""",
        "duplicate paid line": "SELECT count(*)-count(DISTINCT line_id) FROM purchases",
        "orphan or mistimed activity": """
            SELECT count(*) FROM (
                SELECT account_id, product, event_time AS at_time FROM events
                UNION ALL
                SELECT account_id, product, paid_at FROM purchases
            ) a LEFT JOIN eligible e USING(account_id, product)
            WHERE e.eligible_at IS NULL OR a.at_time < e.eligible_at
               OR a.at_time >= TIMESTAMP '2025-04-28 00:00:00'""",
        "inconsistent route or missing card identifier": """
            SELECT count(*) FROM purchases
            WHERE route NOT IN ('Card','Catalogue','Saved list')
               OR (route='Card') <> (source_display_id IS NOT NULL)""",
    }
    for label, query in checks.items():
        errors = db.execute(query).fetchall()[0][0]
        if errors:
            raise ValueError(f"{label}: {errors}")


def analyse(folder):
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        db.execute("CREATE TEMP MACRO datediff(end_day, start_day) AS date_diff('day', start_day, end_day)")
        for name in ("eligible", "events", "purchases"):
            db.read_parquet(str(folder / f"{name}.parquet")).create_view(name)
        db.read_csv(str(HERE.parent / "docs" / "unit-economics.csv")).create_view("unit_economics")
        validate(db)
        pairs, retries, unmatched = db.execute("""
            SELECT (SELECT count(*) FROM eligible),
                   (SELECT count(*)-count(DISTINCT event_id) FROM events),
                   (SELECT count(DISTINCT a.event_id) FROM events a ANTI JOIN events i
                    ON a.account_id=i.account_id AND a.product=i.product AND a.display_id=i.display_id
                    AND i.event_name='impression' AND i.event_time<a.event_time
                    WHERE a.event_name IN ('buy_again','not_now'))
        """).fetchall()[0]
        results = {}
        for cell in (HERE / "adoption.sql").read_text(encoding="utf-8").split("-- COMMAND ----------"):
            cursor = db.execute(cell)
            label = next((s for s in cell.splitlines() if s.startswith("-- result: ")), None)
            if label:
                names = [field[0] for field in cursor.description]
                results[label.removeprefix("-- result: ")] = [
                    dict(zip(names, row, strict=True)) for row in cursor.fetchall()
                ]
        expected = db.execute("SELECT count(*) FROM cohort").fetchall()[0][0]
        if not expected or [r["days_observed"] for r in results["funnel"]] != [7, 14]:
            raise ValueError("Both observation windows need mature opportunities")
        for row in results["funnel"]:
            if not (expected == row["eligible_pairs"] >= row["reached"] >= row["tried"] >= row["adopted"]):
                raise ValueError("Funnel counts do not reconcile")
            if row["reordered"] != row["adopted"] + row["incomplete_links"] + row["other_routes"]:
                raise ValueError("Purchase routes do not reconcile")
        total = results["funnel"][-1]
        follow_up = results["follow_up"]
        if sum(r["clicked_without_verified_purchase"] for r in follow_up) != total["tried"] - total["adopted"]:
            raise ValueError("Unmatched clicks do not reconcile with the funnel")
        for row in follow_up:
            if row["no_reorder"] + row["another_route"] + row["incomplete_link"] != row["clicked_without_verified_purchase"]:
                raise ValueError(f"Unmatched purchase routes do not reconcile for {row['initial_device']}")
        for dim in ("initial_device", "market", "product", "timing"):
            groups = [r for r in results["segments"] if r[dim] is not None
                      and not (r["product"] is not None and r["timing"] is not None)]
            for metric in ("eligible_pairs", "reached", "tried", "dismissed", "adopted", "reordered"):
                if sum(r[metric] for r in groups) != total[metric]:
                    raise ValueError(f"{dim} breakdown does not reconcile for {metric}")
        value = {row["product"]: row for row in results["value"]}
        if value[None]["reordered"] != total["reordered"] or value[None]["adopted"] != total["adopted"] or abs(
            sum(row["reorder_contribution_eur"] for product, row in value.items() if product)
            - value[None]["reorder_contribution_eur"]) > 1e-6:
            raise ValueError("Valued reorders do not reconcile with the funnel")
        for metric, target in (("tried", total["tried"]), ("adopted", total["adopted"]),
                               ("no_reorder", sum(r["no_reorder"] for r in follow_up))):
            if sum(row[metric] for row in results["mobile_gap"]) != target:
                raise ValueError(f"Product and device breakdown does not reconcile for {metric}")
        results["quality"] = [dict(all_pairs=pairs, immature=pairs-expected,
                                   event_retries=retries, actions_without_impression=unmatched)]
    return results


def markdown(rows):
    def text(value):
        if value is None:
            return ""
        return f"{value:.2f}" if isinstance(value, float) else str(value)

    fields = list(rows[0])
    right = [all(isinstance(row[key], (int, float)) or row[key] is None for row in rows) for key in fields]
    lines = ["| " + " | ".join(fields) + " |", "| " + " | ".join("---:" if r else "---" for r in right) + " |"]
    lines += ["| " + " | ".join(text(row[key]) for key in fields) + " |" for row in rows]
    return "\n".join(lines)


def write_results(tables, path):
    """Pair each query with the rows it returned, like an exported notebook."""
    parts = [
        "# Query results",
        "Each query from the [SQL notebook](adoption.sql) with the rows it returned for the default dataset "
        "(seed 38117). The [local runner](run.py) writes this file with `--results`, so it can be regenerated "
        "and compared. An empty dimension means the row aggregates across it.",
    ]
    for cell in (HERE / "adoption.sql").read_text(encoding="utf-8").split("-- COMMAND ----------"):
        lines = [line for line in cell.strip().splitlines() if line != "-- Databricks notebook source"]
        label = next((line for line in lines if line.startswith("-- result: ")), None)
        name = label.removeprefix("-- result: ") if label else next(
            line for line in lines if line.startswith("CREATE")).split(" AS")[0].split()[-1]
        parts += [f"## {name}", "```sql\n" + "\n".join(line for line in lines if line != label) + "\n```"]
        if label:
            parts.append(markdown(tables[name]))
    parts += ["## quality", "Checks on the full extract, calculated by the runner before the queries.",
              markdown(tables["quality"])]
    path.write_text("\n\n".join(parts) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE.parent / "data")
    parser.add_argument("--charts-dir", type=Path, help="Write the two report figures here")
    parser.add_argument("--results", type=Path, help="Write each query and its rows to a Markdown file")
    args = parser.parse_args()
    tables = analyse(args.data)
    for name, rows in tables.items():
        print(f"\n{name}")
        print("\t".join(rows[0]))
        for row in rows:
            print("\t".join("-" if v is None else f"{v:.2f}" if isinstance(v, float) else str(v)
                            for v in row.values()))
    if args.results:
        write_results(tables, args.results)
    if args.charts_dir:
        from charts import render

        render(tables, args.charts_dir)
