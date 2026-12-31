# Buy again: is the shortcut worth keeping?

A fictional office supplies retailer added a **Buy again** card to the order history of its business customers. The product owner wants to know whether to show the card for more products, change when it appears or leave it as it is.

## What changed for the buyer?

Previously, buyers could find a product in the catalogue or open a saved list. The new card appears in order history for products an account has bought at least twice. **Buy again** adds the same product to the basket. It doesn't place the order. **Not now** hides that product's card for the rest of the observation window.

The pilot covers paper, toner, shipping labels and coffee in Great Britain, Ireland, Germany and the Netherlands.

## Why clicks won't answer the question

The same account can see the same card several times. A buyer can click on a phone and pay on a laptop the next morning, or click and then order through a saved list instead. Counting clicks per impression would mix all of these up.

The analysis follows each eligible account and product for 14 days and counts it once at each stage. A purchase counts as using the shortcut only when the order system links the paid line to the same card the buyer clicked. The [measurement rules](docs/measurement.md) set this out with a worked example.

The order data has no prices. To size the decisions in money, the analysis uses a pack price and margin for each product and three cost estimates, all fictional. They're [fixed in this first step](docs/measurement.md#commercial-inputs), before any results are calculated.

## Data

- [Measurement rules](docs/measurement.md): the population, follow-up window, attribution and commercial inputs.
- [Generate the data](docs/setup.md): create the three synthetic logs locally with Python.

## About this case study

This case is inspired by a post-launch review I carried out in my work. The original review covered the feature funnel and differences by device and market. The retailer, data, order attribution, timing analysis, unit economics and decision sizing are independent additions for this project. I used AI assistance to develop the simulation and the Python around the SQL, run the analysis and draft the write-up. No employer code or customer records are included.
