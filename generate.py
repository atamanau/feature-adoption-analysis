"""Generate an independent order-history feature pilot for a fictional retailer."""

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq


START = datetime(2025, 2, 3, tzinfo=timezone.utc)
CUTOFF = START + timedelta(weeks=12)
PRODUCTS = {"Paper": 36, "Toner": 95, "Shipping labels": 27, "Coffee": 21}
UTC = pa.timestamp("us", tz="UTC")
SCHEMAS = {
    "eligible": pa.schema([
        ("account_id", pa.int64()), ("product", pa.string()), ("market", pa.string()),
        ("initial_device", pa.string()), ("previous_order", pa.date32()),
        ("last_order", pa.date32()), ("eligible_at", UTC),
    ]),
    "events": pa.schema([
        ("event_id", pa.int64()), ("display_id", pa.int64()), ("account_id", pa.int64()),
        ("product", pa.string()), ("device", pa.string()), ("event_time", UTC),
        ("event_name", pa.string()),
    ]),
    "purchases": pa.schema([
        ("line_id", pa.int64()), ("account_id", pa.int64()), ("product", pa.string()),
        ("paid_at", UTC), ("device", pa.string()), ("route", pa.string()),
        ("source_display_id", pa.int64()),
    ]),
}


def simulate(seed):
    rng, telemetry = Random(seed), Random(seed + 1)
    eligible, events, purchases = [], [], []
    display_id = event_id = 0

    def log(name, when):
        nonlocal event_id
        if when >= CUTOFF or telemetry.random() < .012:
            return
        event_id += 1
        row = (event_id, display_id, account, product, device, when, name)
        events.append(row)
        if telemetry.random() < .018:
            events.append(row)

    for account in range(1, 30001):
        market = rng.choices(["GB", "IE", "DE", "NL"], [38, 14, 31, 17])[0]
        mobile_share = {"GB": .47, "IE": .59, "DE": .34, "NL": .42}[market]
        initial = "Mobile" if rng.random() < mobile_share else "Desktop"
        first = START + timedelta(seconds=rng.randrange(84 * 86400))
        products = rng.sample(list(PRODUCTS), rng.choice([1, 1, 2, 2, 3]))
        for position, product in enumerate(products):
            cycle = max(10, round(PRODUCTS[product] * rng.uniform(.7, 1.4)))
            gap = max(7, round(cycle * rng.uniform(.15, 1.75)))
            last = first.date() - timedelta(days=gap)
            previous = last - timedelta(days=round(cycle * rng.uniform(.75, 1.25)))
            eligible.append((account, product, market, initial, previous, last, first))
            due = last + timedelta(days=round(cycle * rng.uniform(.7, 1.45)))
            visit, device = first, initial
            hidden = False
            for _ in range(5):
                if visit >= CUTOFF or visit >= first + timedelta(days=14):
                    break
                distance = (due - visit.date()).days
                needs_stock = -12 <= distance <= 6
                visible = not hidden and rng.random() < (.94 - position*.17 - .18*(device == "Mobile"))
                clicked = False
                if visible:
                    display_id += 1
                    log("impression", visit + timedelta(seconds=1))
                    clicked = rng.random() < (.29 if needs_stock else .045)
                    if clicked:
                        log("buy_again", visit + timedelta(seconds=rng.randint(2, 30)))
                    elif rng.random() < (.06 if needs_stock else .16):
                        log("not_now", visit + timedelta(seconds=rng.randint(2, 30)))
                        hidden = True

                # A buyer can use an existing route even after trying the shortcut.
                via_card = clicked and rng.random() < (.72 if device == "Desktop" else .56)
                if via_card or rng.random() < (.18 if needs_stock else .034):
                    paid = visit + timedelta(minutes=rng.randint(2, 1500))
                    if paid < CUTOFF:
                        payment_device = rng.choice(["Desktop", "Mobile"]) if rng.random() < .24 else device
                        route = "Card" if via_card else rng.choice(["Catalogue", "Saved list"])
                        purchases.append((len(purchases)+1, account, product, paid, payment_device,
                                          route, display_id if via_card else None))
                    break
                visit += timedelta(hours=rng.randint(28, 216))
                device = "Mobile" if rng.random() < mobile_share else "Desktop"
    return {"eligible": eligible, "events": events, "purchases": purchases}


def generate(folder, seed):
    for name, rows in simulate(seed).items():
        schema = SCHEMAS[name]
        columns = [pa.array(values, type=field.type) for field, values in zip(schema, zip(*rows), strict=True)]
        pq.write_table(pa.Table.from_arrays(columns, schema=schema), folder / f"{name}.parquet", compression="zstd")
        print(f"{name}: {len(rows):,} rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=38117)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "data")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists. Choose a new directory with --output.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        target = Path(tmp) / "sample"
        target.mkdir()
        generate(target, args.seed)
        target.rename(args.output)
