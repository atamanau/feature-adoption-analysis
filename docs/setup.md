# Generate the pilot data

Run the following from the project root with Python 3.12. No cloud account or external data is needed.

```powershell
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' .\generate.py
```

The commands on this page are written for PowerShell on Windows, which is where I ran them. On macOS or Linux, create the environment with `python3.12 -m venv .venv` and use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

The generator uses seed `38117` and won't replace an existing folder. For a second sample, pass `--output .\repeat --seed 71`. Generated files stay outside version control.

## Source files

| File | Default rows | Grain and fields |
| --- | ---: | --- |
| `eligible.parquet` | 54,214 | One `account_id` and `product` pair. `eligible_at`, `initial_device` and `market` describe its first eligible visit. `previous_order` and `last_order` are the two preceding purchase dates in chronological order. |
| `events.parquet` | 123,136 | One recorded `impression`, `buy_again` or `not_now` event, including retries. `event_id` identifies the event and `display_id` links actions to a display. `event_time`, `device`, `account_id` and `product` describe the interaction. |
| `purchases.parquet` | 18,440 | One paid reorder line, identified by `line_id`. `route` is Card, Catalogue or Saved list. Only a card line has a `source_display_id`. The remaining fields are `account_id`, `product`, `paid_at` and `device`. |

All timestamps are UTC. The raw logs include the final two weeks of entrants and payments that fall outside an individual opportunity's follow-up. The [measurement rules](measurement.md) define which opportunities and purchases count.

## Known data issues

The event log contains duplicate deliveries and some lost events, as a real tracking feed would. Repeated event IDs should have identical records, so exact copies can be removed. Some actions have no preceding recorded impression on the same display. The measurement rules say how each case is treated.

## Simulation assumptions

The [generator](../generate.py) creates 30,000 fictional business accounts, each eligible for one to three products. Only the pilot's first opportunity per account and product is modelled. The simulation varies product replenishment cycles, the timing and device of return visits, card visibility and the likelihood of payment. A separate random stream introduces event loss and duplicate deliveries without changing the underlying bookings.

Stock needs aren't observed by the analyst. The previous order interval is a noisy proxy. The generator allows at most one paid reorder per opportunity, and subsequent visits for that product stop after payment. The results illustrate how the measures behave under these assumptions. They aren't a forecast for a real retailer.
