# The next test: when to show the card

For a buyer who ordered paper 40 days apart, the middle group covers a visit 30 to 50 days after the last order. Timing is set on the first eligible visit, not the eventual payment date.

| First eligible visit | Eligible pairs | Dismissed among those reached | Reordered by any route | Verified card purchases | Card share of paid reorders |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 16,981 | 26.4% | 4,965 | 1,986 | 40.0% |
| Around the previous interval | 14,422 | 18.0% | 6,567 | 2,928 | 44.6% |
| Later | 13,988 | 23.9% | 4,561 | 2,008 | 44.0% |

Buyers used the card most when they returned around their previous order interval, and 4,303 early offers were dismissed. The middle group had the highest verified adoption rate for each of the four products, so the pattern isn't just the result of having more coffee in that group.

That doesn't mean a later card would turn an early visitor into a buyer. They might not come back to order history when the product runs out. A test can tell the two apart.

## Design

I'd randomly assign accounts to the current rule or a delayed card. The delayed version would wait until at least 75% of the previous order interval had passed. Buyers could still use the catalogue and saved lists in both groups. The same account would keep its assignment across products and devices.

I'd start the clock at the first eligible visit under the original rule, even if the delayed card is never shown. The primary measure would be contribution per assigned account from reorders of the initially eligible products through **any** route within 14 days. I'd track the share of accounts that reorder, impressions and dismissals alongside it, and check a longer window for slower products before making a permanent change.

The question is whether the retailer can show fewer prompts without losing orders. I'd agree the acceptable loss with the product owner and size the test on it before launch.

## Why there's no group without the card

A no-card group would show whether the card adds orders. With the pilot's 25,080 accounts in three groups, it could detect an effect of about EUR 10,000 across all accounts. The card needs to add about EUR 2,800 to cover its running cost, and an effect that size would be detected 12% of the time. The [findings](findings.md#does-the-card-pay-for-itself) show the full table.

With two groups of 12,540 accounts, the timing comparison detects a difference of EUR 0.33 in contribution per account, or about EUR 8,200 across all accounts. That's also too coarse for small effects. I'd use it to rule out a large loss from delaying the card, not to prove a small gain.

I'd add the no-card group if the retailer considers extending the card to many more products. The cost and the possible effect would both be larger, and withholding the card from some accounts would be easier to justify.
