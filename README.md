# Buy again: is the shortcut worth keeping?

**Keep the card, and keep toner in it.** The product owner at a fictional office supplies retailer wants to know whether to extend the Buy again shortcut to more products, change it or leave it alone.

| Decision | What it rests on |
| --- | --- |
| Keep the card on all four products | It handled EUR 61,714 of contribution over the pilot and costs about EUR 2,800 to run. It covers that if 4.5% of what it handled is additional. |
| Don't run a no-card test to prove it | With the pilot's accounts, a test would miss an effect that size seven times out of eight. |
| Trace mobile clicks before paying for a basket fix | Matching desktop conversion is worth at most EUR 3,326 per ten weeks. A EUR 9,000 fix would take half a year to pay back at best. The trace costs EUR 1,800. |
| Defer expansion and test the timing of the prompt next | Buyers used the card most when they returned around their previous order interval. |

Keeping the card is a judgement. The pilot shows which route buyers used, not whether the card added orders. The [findings](docs/findings.md) set out what each decision is worth in money and what would change it. Prices, margins and costs are [fictional inputs](docs/measurement.md#commercial-inputs).

## Why keep toner?

Buyers used the shortcut for **19.6% of eligible coffee offers and 9.4% of toner offers**. But how often does an office need toner in a fortnight? Among products that were reordered, the shortcut accounted for **43.5% of coffee purchases and 40.5% of toner purchases**. Much of the difference was in how often buyers reordered at all.

In money, the order reverses. A toner reorder contributes EUR 28.48, against EUR 5.88 for coffee. Toner accounts for **49.4% of the contribution that went through the card**. Dropping it for low adoption would remove the card's most valuable product.

![Verified Buy again purchases as a share of eligible account-product pairs and as a share of paid reorders. Coffee and toner differ much less on the second measure.](figures/products.png)

## What changed for the buyer?

Previously, buyers could find a product in the catalogue or open a saved list. The new card appears in order history for products an account has bought at least twice. **Buy again** adds the same product to the basket. It doesn't place the order. **Not now** hides that product's card for the rest of the observation window.

Counting clicks alone misses two things: the same account can see the same card several times, and the buyer can still pay through another route.

## How much was the feature used?

The analysis covers 25,080 business accounts. I followed each product for 14 days from the account's first eligible visit. One account eligible for paper and toner contributes two opportunities. Each opportunity counts once at each stage.

| Stage | Account-product pairs | Share of eligible pairs |
| --- | ---: | ---: |
| Eligible for the card | 45,391 | 100% |
| Recorded impression | 43,143 | 95.05% |
| Clicked Buy again after an impression | 10,132 | 22.32% |
| Paid for the item through that same card | 6,922 | 15.25% |

In total, 16,093 products were reordered across all routes. The 6,922 verified shortcut purchases account for 43.0% of those reorders. That's a measure of route choice, not a sales uplift.

## Explore the case

- [Findings](docs/findings.md): what the reorders were worth, whether the card pays for itself and what the mobile gap is worth.
- [Supporting checks](docs/checks.md): click counting, payment reconciliation, device, market and the follow-up window.
- [The next test](docs/next-test.md): when to show the card, and why there's no group without it.
- [Measurement rules](docs/measurement.md): a worked example, event definitions, the attribution window and the commercial inputs.
- [SQL investigation](analysis/adoption.sql): deduplicate the events, reconstruct the funnel and reconcile payments.
- [Query results](analysis/results.md): each query with the rows it returned, so you can check the figures without running anything.
- [Decision sizing](analysis/sizing.py): what each decision is worth in contribution and what a test could detect.
- [Reproduce the analysis](docs/setup.md): regenerate the data and both figures locally with Python and DuckDB.

The analysis is in the [SQL notebook](analysis/adoption.sql). The Python stands in for what a company would already have: it generates the fictional logs, runs the notebook locally in DuckDB, checks the results and draws the charts. In the [decision sizing](analysis/sizing.py) it also calculates sampling ranges and the chance that a test would detect an effect.

## About this case study

This case is inspired by a post-launch review I carried out in my work. The original review covered the feature funnel and differences by device and market. The retailer, data, order attribution, timing analysis, unit economics and decision sizing are independent additions for this project. I used AI assistance to develop the simulation and the Python around the SQL, run the analysis and draft the write-up. No employer code or customer records are included.
