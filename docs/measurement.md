# What counts as using Buy again?

An office orders printer paper and toner on the same day. Three weeks later the buyer opens the orders page on a phone. The paper card is visible. The toner card is further down the page and never comes into view. The buyer adds paper to the basket, leaves and pays on a laptop the following morning.

That's two eligible products, one visible card, one click and one confirmed reorder. A session-based comparison would miss the purchase. Counting both cards as impressions would halve the apparent click rate.

## Product and decision

The fictional retailer supplies small businesses in Great Britain, Ireland, Germany and the Netherlands. Buyers can already order through the catalogue or a saved list. The pilot adds **Buy again** to the order history. It puts the last pack of a product in the basket, where the buyer can adjust the quantity before payment. **Not now** hides that product's card for the rest of the observation window.

The question for the product owner is whether to show the card for more products, change when it appears or leave the feature as it is. The review covers logged-in web visits, not orders placed by phone.

## Population and follow-up

An opportunity starts when an account first opens order history during the pilot with an in-stock product it has bought at least twice. The two latest purchase dates are known before the first offer. The pilot covers paper, toner, shipping labels and coffee. Each account contributes at most one opportunity per product. A business account can represent several buyers.

The extract covers 12 weeks from 3 February to 27 April 2025 inclusive. All timestamps are UTC. Every opportunity needs 14 days of follow-up. Those starting after 14 April 00:00 UTC are too recent and are excluded from both the numerator and the denominator. The interval starts at eligibility and ends just before the same time 14 days later. The seven-day sensitivity check uses the same mature population.

## Measures and attribution

| Question | Definition |
| --- | --- |
| How many offers were seen? | Eligible account-product pairs with a recorded impression / all eligible pairs. |
| How often did buyers click? | Pairs with a Buy again click after a recorded impression on the same card / pairs with an impression. |
| Did clicks lead to paid orders? | Pairs with a verified card-linked purchase / pairs with a qualifying click. |
| How often did the feature fulfil an eligible need? | Pairs with a verified card-linked purchase / all eligible pairs. This is the main adoption rate. |
| Did buyers dismiss the card? | Pairs with a recorded Not now action after a matching impression / pairs with an impression. A later dismissal can follow an earlier click. |
| Did buyers reorder at all? | Pairs with a paid repeat order through any route / all eligible pairs. |

An impression is recorded when at least half the card is visible for one second. Each display has its own ID. The event log can contain retries, so the analysis counts each event ID once. A card action needs an earlier impression on the same display. A click in one visit can't validate an action on a different display.

The order system retains the display ID when a basket line came from Buy again. A verified purchase needs an earlier qualifying click on that display, the same account and product, and payment inside the follow-up window. A purchase through another route after a click is still an ordinary reorder. A linked sale without a complete event trail is counted as a purchase, but not as verified adoption. The first paid reorder closes the opportunity. No later purchase counts towards it.

For comparison with a conventional events report, raw click-through is qualifying click events divided by recorded impressions after removing retries. One pair can contribute several impressions but counts once in the adoption funnel.

## Timing, device and market

At the first eligible visit, compare the days since the last order with the interval between the two previous orders of the same product. If those orders were 40 days apart, a visit after 20 days is at 50% of that interval.

| Group | Elapsed share of the previous interval |
| --- | --- |
| Earlier | Below 75% |
| Around the previous interval | 75% through 125%, inclusive |
| Later | Above 125% |

These are working categories, not a prediction of when stock will run out. The analysis uses the device at first eligibility and the account's market even if payment happens elsewhere. Rates by device, product and market describe overlapping views of the same opportunities. Their differences can't be added together.

There is no holdout. A card-linked purchase shows which route the buyer used, not whether the card generated an additional order.

## Commercial inputs

The order data has no prices. To size decisions in money, the analysis uses a pack price and contribution margin for each product from Commercial, and three cost estimates from Engineering. All of them are fictional. I fixed them before calculating any values, so the conclusions weren't shaped by adjusting the inputs.

| Product | Pack price | Contribution margin | Contribution per reorder |
| --- | ---: | ---: | ---: |
| Paper | EUR 24.00 | 18% | EUR 4.32 |
| Toner | EUR 89.00 | 32% | EUR 28.48 |
| Shipping labels | EUR 16.00 | 35% | EUR 5.60 |
| Coffee | EUR 21.00 | 28% | EUR 5.88 |

The [prices and margins](unit-economics.csv) are a small reference table. Contribution is the pack price times the margin, counted once per paid reorder line. The data has no order quantity, so an account that buys five boxes of paper at once counts as one pack.

| Cost | Estimate |
| --- | --- |
| Engineering or analyst day | EUR 600 |
| Tracing mobile clicks through the basket and payment records | 3 days, EUR 1,800 |
| Changing the mobile basket, if the trace finds a defect | 15 days, EUR 9,000 |
| Keeping the card working: stock rules, tracking and support | 2 days a month, about EUR 2,800 per ten weeks |

Money figures cover the mature opportunities, which started over ten weeks, each followed for 14 days. They value the orders a route handled. Only a comparison with accounts that didn't have the card could show how much of that contribution is additional.
