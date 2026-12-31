# Buy again: is the shortcut worth keeping?

A fictional office supplies retailer added a **Buy again** card to the order history of its business customers. The product owner wants to know whether to show the card for more products, change when it appears or leave it as it is.

## What changed for the buyer?

Previously, buyers could find a product in the catalogue or open a saved list. The new card appears in order history for products an account has bought at least twice. **Buy again** adds the same product to the basket. It doesn't place the order. **Not now** hides that product's card for the rest of the observation window.

The pilot covers paper, toner, shipping labels and coffee in Great Britain, Ireland, Germany and the Netherlands.

## Why clicks won't answer the question

The same account can see the same card several times. A buyer can click on a phone and pay on a laptop the next morning, or click and then order through a saved list instead. Counting clicks per impression would mix all of these up.

The analysis follows each eligible account and product for 14 days and counts it once at each stage. A purchase counts as using the shortcut only when the order system links the paid line to the same card the buyer clicked. The [measurement rules](docs/measurement.md) set this out with a worked example.

The order data has no prices. To size the decisions in money, the analysis uses a pack price and margin for each product and three cost estimates, all fictional. They were [fixed before any results were calculated](docs/measurement.md#commercial-inputs).

## How much was the feature used?

The analysis covers 25,080 business accounts. I followed each product for 14 days from the account's first eligible visit. One account eligible for paper and toner contributes two opportunities. Each opportunity counts once at each stage.

| Stage | Account-product pairs | Share of eligible pairs |
| --- | ---: | ---: |
| Eligible for the card | 45,391 | 100% |
| Recorded impression | 43,143 | 95.05% |
| Clicked Buy again after an impression | 10,132 | 22.32% |
| Paid for the item through that same card | 6,922 | 15.25% |

In total, 16,093 products were reordered across all routes. The 6,922 verified shortcut purchases account for 43.0% of those reorders. That's a measure of route choice, not a sales uplift.

## Adoption or share of reorders?

Buyers used the shortcut for **19.6% of eligible coffee offers and 9.4% of toner offers**. But how often does an office need toner in a fortnight? Among products that were reordered, the shortcut accounted for **43.5% of coffee purchases and 40.5% of toner purchases**. Much of the difference was in how often buyers reordered at all.

![Verified Buy again purchases as a share of eligible account-product pairs and as a share of paid reorders. Coffee and toner differ much less on the second measure.](figures/products.png)

## Explore the analysis

- [Measurement rules](docs/measurement.md): the population, follow-up window, attribution and commercial inputs.
- [SQL investigation](analysis/adoption.sql): deduplicate the events, reconstruct the funnel and reconcile payments.
- [Query results](analysis/results.md): each query with the rows it returned, so you can check the figures without running anything.
- [Supporting checks](docs/checks.md): click counting, payment reconciliation, device, market and the follow-up window.
- [Reproduce the analysis](docs/setup.md): regenerate the data, run the tests and recreate both figures locally with Python and DuckDB.

The analysis is in the [SQL notebook](analysis/adoption.sql). The Python stands in for what a company would already have: it generates the fictional logs, runs the notebook locally in DuckDB, checks the results and draws the charts.

## About this case study

This case is inspired by a post-launch review I carried out in my work. The original review covered the feature funnel and differences by device and market. The retailer, data, order attribution, timing analysis, unit economics and decision sizing are independent additions for this project. I used AI assistance to develop the simulation and the Python around the SQL, run the analysis and draft the write-up. No employer code or customer records are included.
