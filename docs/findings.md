# Keep the card, and keep toner in it

I'd keep Buy again on all four products. In money, toner matters most, even though it has the lowest adoption rate. I'd spend EUR 1,800 tracing mobile clicks through to payment before considering a EUR 9,000 basket fix. I wouldn't run a no-card test to find out whether the card pays for itself, because it couldn't answer that.

| Decision | What it rests on |
| --- | --- |
| Keep the card | It handled EUR 61,714 of contribution and costs about EUR 2,800 to run over the same period. It covers that if 4.5% of what it handled is additional. |
| Keep toner | 9.4% adoption, but 49.4% of the contribution that went through the card. |
| Trace mobile clicks, starting with toner | Matching desktop conversion would be worth at most EUR 3,326 per ten weeks. Toner accounts for EUR 2,074 of that. |
| Test the timing of the prompt next | Buyers used the card most when they returned around their previous order interval. |

The money figures cover opportunities that started in the pilot's first ten weeks, each followed for 14 days. The pack prices, margins and cost estimates are [fictional inputs](measurement.md#commercial-inputs) that I fixed before calculating any values. Contribution assumes one pack per reorder.

## What were the reorders worth?

| Product | Contribution per reorder | Adoption | Verified card purchases | Contribution through the card | Share of the card total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coffee | EUR 5.88 | 19.6% | 2,221 | EUR 13,059 | 21.2% |
| Shipping labels | EUR 5.60 | 17.1% | 1,930 | EUR 10,808 | 17.5% |
| Paper | EUR 4.32 | 14.9% | 1,700 | EUR 7,344 | 11.9% |
| Toner | EUR 28.48 | 9.4% | 1,071 | EUR 30,502 | 49.4% |
| All four | EUR 9.14 on average | 15.25% | 6,922 | EUR 61,714 | 100% |

Ranked by adoption, toner is the weakest product. Ranked by contribution, it brings in almost as much as the other three combined. Its low adoption mostly reflects how seldom an office needs toner within a fortnight. Only 23.2% of eligible toner opportunities led to a purchase by any route, against 44.9% for coffee. Among the toner that was reordered, the card handled 40.5%, close to coffee's 43.5%.

These figures show what the card handled. They don't show what it added. A buyer who would have used a saved list anyway brings the same contribution by either route.

## Does the card pay for itself?

Engineering estimates two days a month to keep the card working. That's EUR 1,200 a month, or about EUR 2,800 over ten weeks. The card covers it if 4.5% of the contribution it handled is additional: about 310 orders at the average value, or fewer than 100 toner orders.

I can't show from this pilot that the share is above 4.5%. There was no group without the card. A test with one wouldn't settle it either.

| If the card adds | Share of what it handled | Chance a three-group test detects it |
| ---: | ---: | ---: |
| EUR 2,769, the running cost | 4.5% | 12% |
| EUR 5,538 | 9.0% | 34% |
| EUR 11,077 | 17.9% | 87% |
| EUR 16,615 | 26.9% | Over 99% |

With the pilot's 25,080 accounts in three groups, a test detects a difference of EUR 0.40 in contribution per account. That's about EUR 10,000 across all accounts. An effect that only just covers the running cost would be missed seven times out of eight.

So keeping the card is a judgement, and I'd present it as one. The bar is low: about EUR 1 in every EUR 22 it handles. Withdrawing the card to measure it would take a route that carried 43.0% of paid reorders away from a third of accounts, for an answer that would most likely be inconclusive.

A no-card group makes sense if the decision becomes expensive, such as extending the card to the whole catalogue. The question would then be whether the card adds several times its cost, and a test can answer that.

## What is the mobile gap worth?

Among pairs with a click, 64.1% had a verified card purchase when first eligible on mobile, compared with 71.4% on desktop. The gap appears within each of the four products, so product mix doesn't explain it.

There were 1,533 mobile-origin pairs with a click and no verified card purchase.

| First paid route within 14 days | Pairs | Contribution if every one was a lost order |
| --- | ---: | ---: |
| No recorded reorder | 1,113 | EUR 10,999 |
| Catalogue or saved list | 415 | None. The order was placed. |
| Card, but the paid line didn't match the recorded click | 5 | None. The order was placed. |

The EUR 10,999 is a ceiling. Some of those buyers didn't need the product yet: 21.2% of desktop pairs with a click also went without a reorder, against 26.1% on mobile.

Matching desktop conversion within each product would add about 314 verified card purchases, worth EUR 3,326 per ten weeks. Sampling alone puts that between EUR 2,325 and EUR 4,327. Toner accounts for EUR 2,074 of it, from 73 purchases.

Even that is generous. A buyer who switches from a saved list to the card raises the figure without placing another order.

| Share of the gain that is additional | Value per ten weeks | Weeks for a EUR 9,000 fix to pay back |
| --- | ---: | ---: |
| All of it | EUR 3,326 | 27 |
| Half | EUR 1,663 | 54 |
| A quarter | EUR 832 | 108 |

Engineering's estimate for changing the mobile basket is 15 days, or EUR 9,000. If all of the gain were new orders and later cohorts behaved the same, the fix would still take half a year to pay back. I wouldn't commission it on this evidence.

The trace takes three days, or EUR 1,800. I'd do it, toner first, because it can change the picture cheaply. If it finds a defect, such as the basket dropping the item, the 1,113 pairs become the relevant figure and the fix pays back much sooner. If it finds a missing identifier, the fix belongs in the reporting. The initial device isn't necessarily the device used to click or pay, so the trace should use the device recorded on the click.

## When did buyers use the card?

![All-route reorder rates were 29.2%, 45.5% and 32.6% for earlier, around the prior gap and later visits. The corresponding verified shortcut rates were 11.7%, 20.3% and 14.4%.](../figures/timing.png)

Buyers used the card most when their first eligible visit fell around the previous order interval: 20.3% verified adoption, against 11.7% for earlier visits and 14.4% for later ones. The pattern held for each of the four products. Among earlier visits that reached the card, 26.4% dismissed it.

It doesn't follow that delaying an offer would turn an early visitor into a buyer. They might not return to order history when the product runs out. That makes timing the next product test: the current rule against a delayed card, [without a no-card group](next-test.md).

## What would change these decisions?

- **The margins.** If toner's margin were half the figure I used, toner would still be the largest product, at 33% of the card total.
- **Order quantities.** The data has one line per reorder and no quantity. If buyers order several packs of paper at a time, paper matters more than it appears here.
- **The running cost.** At four days a month, the card would need 9.0% of what it handled to be additional. That's still below what a test could detect reliably.
- **Later reorders.** The pilot covers each account's first opportunity per product. I haven't projected annual figures from it.

The [supporting checks](checks.md) cover click counting, payment reconciliation, device, market and the follow-up window. The [sizing script](../analysis/sizing.py) recalculates every money figure from the [query results](../analysis/results.md).
