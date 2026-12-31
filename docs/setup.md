# Reproduce the post-launch review

Run the following from the project root with Python 3.12. The analysis uses DuckDB locally. No cloud account or external data is needed.

```powershell
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' .\generate.py
& '.\.venv\Scripts\python.exe' -m unittest discover -s analysis
& '.\.venv\Scripts\python.exe' .\analysis\run.py --charts-dir .\data\figures
```

The commands on this page are written for PowerShell on Windows, which is where I ran them. On macOS or Linux, create the environment with `python3.12 -m venv .venv` and use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

The generator uses seed `38117` and won't replace an existing folder. If the sample is already present, skip generation. For a second sample pass `--output .\repeat --seed 71` to the generator and `--data .\repeat` to the runner. The figures in this report use the default seed.

The [runner](../analysis/run.py) executes the [SQL notebook](../analysis/adoption.sql) in order. It sets UTC, provides a DuckDB equivalent of the two-argument `datediff` and prints the funnel, segments, purchase routes, dismissals, follow-up groups, contribution by product, the device gap within each product and data checks. It reads the [prices and margins](unit-economics.csv) from the repository, not from the generated data. The `follow_up` table accounts for every pair that clicked without a verified card purchase. A dash in a dimension means the row aggregates across that dimension. The [figures](../analysis/charts.py) use the same result sets. Omit `--charts-dir` for tables only.

```powershell
& '.\.venv\Scripts\python.exe' .\analysis\run.py --results .\data\results.md
& '.\.venv\Scripts\python.exe' .\analysis\sizing.py
```

The first command writes each query and the rows it returned to a Markdown file. With the default dataset, the output is identical to the [published results](../analysis/results.md). The second prints the [decision sizing](../analysis/sizing.py): contribution by product, the value and sampling range of the mobile gap, how long a fix would take to pay back, the share of the card's contribution that covers its running cost and what a test could detect with the pilot's accounts.

## Source files

| File | Default rows | Grain and fields |
| --- | ---: | --- |
| `eligible.parquet` | 54,214 | One `account_id` and `product` pair. `eligible_at`, `initial_device` and `market` describe its first eligible visit. `previous_order` and `last_order` are the two preceding purchase dates in chronological order. |
| `events.parquet` | 123,136 | One recorded `impression`, `buy_again` or `not_now` event, including retries. `event_id` identifies the event and `display_id` links actions to a display. `event_time`, `device`, `account_id` and `product` describe the interaction. |
| `purchases.parquet` | 18,440 | One paid reorder line, identified by `line_id`. `route` is Card, Catalogue or Saved list. Only a card line has a `source_display_id`. The remaining fields are `account_id`, `product`, `paid_at` and `device`. |

All timestamps are UTC. The raw logs include the final two weeks of entrants and payments that fall outside an individual opportunity's follow-up. The main analysis uses the [14-day eligibility and attribution rules](measurement.md).

## Data checks and limitations

The default log contains 2,173 duplicate deliveries. Repeated event IDs must have identical records. The runner rejects conflicting copies, duplicate account-product opportunities, orphan records and inconsistent route identifiers. Across the full extract, 281 distinct actions had no preceding recorded impression on the same display. They don't qualify for the ordered funnel.

The tests cover a cross-device payment on the seven-day boundary, an earlier catalogue purchase, a mismatched display, an opportunity with no events and a buyer just outside the maturity cutoff. The runner also reconciles totals across device, market, timing and product groups.

## Simulation assumptions

The [generator](../generate.py) creates 30,000 fictional business accounts, each eligible for one to three products. Only the pilot's first opportunity per account and product is modelled. The simulation varies product replenishment cycles, the timing and device of return visits, card visibility and the likelihood of payment. A separate random stream introduces event loss and duplicate deliveries without changing the underlying bookings.

Stock needs aren't observed by the analyst. The previous order interval is a noisy proxy. The generator allows at most one paid reorder per opportunity, and subsequent visits for that product stop after payment. The results illustrate how the measures behave under these assumptions. They aren't a forecast for a real retailer.
