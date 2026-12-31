# Supporting checks

These checks sit behind the adoption figures in the [README](../README.md). Each one changed a number I'd otherwise have reported.

## Why not just compare clicks?

The website recorded 85,888 impressions and 10,646 valid Buy again clicks. That's 12.4 clicks per 100 impressions. But 27,068 of the 43,143 account-product pairs with an impression saw the card more than once. A buyer who sees the card five times and clicks once contributes five impressions.

When I counted each account and product once, 10,132 of the 43,143 pairs with an impression had at least one click, or **23.5%**. Of those, **68.3%** had a confirmed payment linked to the same display. The two click rates answer different questions. The first describes the performance of each display. The second describes how many of the products shown got a response.

Across the whole pilot population with complete follow-up, 6,419 of 25,080 accounts used the shortcut for at least one verified purchase. That's 25.6% of accounts, compared with 15.25% of eligible account-product pairs. The account rate gives a buyer with three eligible products three chances to qualify.

## How do the payments reconcile?

| First paid route within 14 days | Products reordered | With a recorded Buy again click |
| --- | ---: | ---: |
| Buy again, including incomplete event trails | 7,099 | 6,931 |
| Catalogue | 4,360 | 411 |
| Saved list | 4,634 | 434 |
| Total | 16,093 | 7,776 |

A click and a purchase of the same product aren't enough to credit the shortcut. In 845 cases the buyer clicked Buy again but paid through the catalogue or a saved list. Another nine had a valid click, but it didn't match the display linked to the paid line.

The order system attributed 7,099 purchases to the card. I could match 6,922 to an earlier impression and click on the exact display. Using the order system alone would raise the adoption estimate from 15.25% to 15.64%. I'd inspect those 177 incomplete event trails before changing the attribution rule.

**Not now didn't always mean no purchase.** Of 9,908 pairs with a dismissal, 1,305 were reordered by another route within the window. I'd keep the dismissal in place rather than treat it as permission to prompt again.

## Did device or market change the picture?

| Device at first eligibility | Eligible pairs | Reached | Clicked among reached | Verified purchase among clicking pairs | Adoption |
| --- | ---: | ---: | ---: | ---: | ---: |
| Desktop | 25,410 | 96.4% | 24.0% | 71.4% | 16.5% |
| Mobile | 19,981 | 93.4% | 22.9% | 64.1% | 13.7% |

I'd check the mobile basket journey as well as card visibility. The click rates among those reached were close, but the gap after a click was larger. The initial device isn't necessarily the payment device. In 2,310 verified reorders the two differed. A business account can also have more than one buyer, so this doesn't prove an individual switched devices.

| Market | Eligible pairs | Verified purchases | Adoption |
| --- | ---: | ---: | ---: |
| Great Britain | 17,256 | 2,564 | 14.9% |
| Germany | 14,085 | 2,217 | 15.7% |
| Ireland | 6,447 | 922 | 14.3% |
| Netherlands | 7,603 | 1,219 | 16.0% |

The difference between the highest and lowest market rates was under two percentage points. I'd look at the mix of products, devices and time since purchase before treating this as a market-specific problem.

## How sensitive is adoption to the time window?

The pilot recorded 54,214 eligible pairs. Of those, 8,823 didn't have a complete 14-day follow-up. I used the same remaining 45,391 pairs for both comparisons.

| Follow-up | Verified purchases | Adoption | All paid reorders | Card share of paid reorders |
| --- | ---: | ---: | ---: | ---: |
| 7 days | 4,606 | 10.15% | 10,436 | 44.1% |
| 14 days | 6,922 | 15.25% | 16,093 | 43.0% |

The extra week added 2,316 verified purchases. The shortcut's share of all reorders barely changed. Reporting adoption without the observation window would make a longer follow-up look like a better feature.
