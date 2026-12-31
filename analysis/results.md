# Query results

Each query from the [SQL notebook](adoption.sql) with the rows it returned for the default dataset (seed 38117). The [local runner](run.py) writes this file with `--results`, so it can be regenerated and compared. An empty dimension means the row aggregates across it.

## cohort

```sql
-- All times are UTC. Both follow-up windows use the same population.
CREATE OR REPLACE TEMP VIEW cohort AS
WITH history AS (
    SELECT *, datediff(CAST(eligible_at AS DATE), last_order) AS elapsed_days,
           datediff(last_order, previous_order) AS interval_days
    FROM eligible
    WHERE eligible_at >= TIMESTAMP '2025-02-03 00:00:00'
      AND eligible_at + INTERVAL 14 DAYS <= TIMESTAMP '2025-04-28 00:00:00'
)
SELECT *, CASE WHEN 4*elapsed_days < 3*interval_days THEN 'Earlier'
               WHEN 4*elapsed_days > 5*interval_days THEN 'Later'
               ELSE 'Around previous interval' END AS timing
FROM history;
```

## displays

```sql
-- Exact event retries are removed before any counts. The runner checks for conflicting IDs.
CREATE OR REPLACE TEMP VIEW displays AS
WITH deduplicated AS (
    SELECT DISTINCT event_id, display_id, account_id, product, event_name, event_time FROM events
), cards AS (
    SELECT account_id, product, display_id,
           min(CASE WHEN event_name='impression' THEN event_time END) AS shown,
           min(CASE WHEN event_name='buy_again' THEN event_time END) AS clicked,
           min(CASE WHEN event_name='not_now' THEN event_time END) AS dismissed
    FROM deduplicated GROUP BY account_id, product, display_id
)
SELECT account_id, product, display_id, shown,
       CASE WHEN clicked > shown THEN clicked END AS clicked,
       CASE WHEN dismissed > shown THEN dismissed END AS dismissed
FROM cards;
```

## first_purchase

```sql
-- The first paid line closes the opportunity, even if a later order uses the shortcut.
CREATE OR REPLACE TEMP VIEW first_purchase AS
SELECT c.account_id, c.product, p.paid_at, p.route, p.source_display_id, p.device AS payment_device
FROM cohort c JOIN purchases p ON c.account_id=p.account_id AND c.product=p.product
WHERE p.paid_at >= c.eligible_at AND p.paid_at < c.eligible_at + INTERVAL 14 DAYS
QUALIFY row_number() OVER (PARTITION BY c.account_id, c.product ORDER BY p.paid_at, p.line_id)=1;
```

## outcomes

```sql
-- One row per opportunity and observation window. A hidden card or a missing event cannot remove a buyer.
CREATE OR REPLACE TEMP VIEW outcomes AS
WITH windows AS (
    SELECT *, 7 AS days_observed, eligible_at + INTERVAL 7 DAYS AS cutoff FROM cohort
    UNION ALL
    SELECT *, 14 AS days_observed, eligible_at + INTERVAL 14 DAYS AS cutoff FROM cohort
), matched AS (
    SELECT w.account_id, w.product, w.market, w.initial_device, w.timing, w.days_observed,
           p.route, p.payment_device, d.shown,
           CASE WHEN d.clicked < w.cutoff AND (p.paid_at IS NULL OR d.clicked < p.paid_at)
                THEN d.clicked END AS clicked,
           CASE WHEN d.dismissed < w.cutoff AND (p.paid_at IS NULL OR d.dismissed < p.paid_at)
                THEN d.dismissed END AS dismissed,
           CASE WHEN p.route='Card' AND p.source_display_id=d.display_id AND d.clicked < p.paid_at
                THEN 1 ELSE 0 END AS verified
    FROM windows w
    LEFT JOIN first_purchase p ON w.account_id=p.account_id AND w.product=p.product AND p.paid_at<w.cutoff
    LEFT JOIN displays d ON w.account_id=d.account_id AND w.product=d.product
                        AND d.shown>=w.eligible_at AND d.shown<w.cutoff
                        AND (p.paid_at IS NULL OR d.shown<p.paid_at)
)
SELECT account_id, product, market, initial_device, timing, days_observed, route, payment_device,
       count(shown) AS impressions, count(clicked) AS clicks, count(dismissed) AS dismissals,
       max(verified) AS adopted
FROM matched GROUP BY account_id, product, market, initial_device, timing, days_observed, route, payment_device;
```

## funnel

```sql
SELECT days_observed, count(*) AS eligible_pairs, count(DISTINCT account_id) AS accounts,
       sum(impressions) AS impressions, sum(clicks) AS clicks,
       count(CASE WHEN impressions>0 THEN 1 END) AS reached,
       count(CASE WHEN clicks>0 THEN 1 END) AS tried,
       count(CASE WHEN dismissals>0 THEN 1 END) AS dismissed,
       count(route) AS reordered, sum(adopted) AS adopted,
       count(CASE WHEN route='Card' AND adopted=0 THEN 1 END) AS incomplete_links,
       count(CASE WHEN route IN ('Catalogue','Saved list') THEN 1 END) AS other_routes,
       count(CASE WHEN clicks>0 AND route IN ('Catalogue','Saved list') THEN 1 END) AS other_after_click,
       count(CASE WHEN adopted=1 AND payment_device<>initial_device THEN 1 END) AS changed_device,
       count(CASE WHEN impressions>1 THEN 1 END) AS repeat_exposure,
       count(DISTINCT CASE WHEN adopted=1 THEN account_id END) AS adopting_accounts
FROM outcomes GROUP BY days_observed ORDER BY days_observed;
```

| days_observed | eligible_pairs | accounts | impressions | clicks | reached | tried | dismissed | reordered | adopted | incomplete_links | other_routes | other_after_click | changed_device | repeat_exposure | adopting_accounts |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 45391 | 25080 | 57943 | 7296 | 39821 | 7088 | 6597 | 10436 | 4606 | 114 | 5716 | 482 | 1192 | 15949 | 4390 |
| 14 | 45391 | 25080 | 85888 | 10646 | 43143 | 10132 | 9908 | 16093 | 6922 | 177 | 8994 | 845 | 2310 | 27068 | 6419 |

## segments

```sql
-- Each breakdown is a different view of the same opportunities.
WITH counts AS (
    SELECT initial_device, market, product, timing, count(*) AS eligible_pairs,
           count(CASE WHEN impressions>0 THEN 1 END) AS reached,
           count(CASE WHEN clicks>0 THEN 1 END) AS tried,
           count(CASE WHEN dismissals>0 THEN 1 END) AS dismissed,
           sum(adopted) AS adopted, count(route) AS reordered
    FROM outcomes WHERE days_observed=14
    GROUP BY GROUPING SETS ((), (initial_device), (market), (product), (timing), (product,timing))
)
SELECT *, 100e0*reached/eligible_pairs AS reach_pct, 100e0*tried/nullif(reached,0) AS click_pct,
       100e0*dismissed/nullif(reached,0) AS dismissal_pct,
       100e0*adopted/nullif(tried,0) AS paid_per_clicking_pair_pct,
       100e0*adopted/eligible_pairs AS adoption_pct,
       100e0*reordered/eligible_pairs AS reorder_pct,
       100e0*adopted/nullif(reordered,0) AS verified_share_of_reorders_pct
FROM counts ORDER BY initial_device NULLS FIRST, market NULLS FIRST, product NULLS FIRST, timing NULLS FIRST;
```

| initial_device | market | product | timing | eligible_pairs | reached | tried | dismissed | adopted | reordered | reach_pct | click_pct | dismissal_pct | paid_per_clicking_pair_pct | adoption_pct | reorder_pct | verified_share_of_reorders_pct |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
|  |  |  |  | 45391 | 43143 | 10132 | 9908 | 6922 | 16093 | 95.05 | 23.48 | 22.97 | 68.32 | 15.25 | 35.45 | 43.01 |
|  |  |  | Around previous interval | 14422 | 13568 | 4219 | 2440 | 2928 | 6567 | 94.08 | 31.10 | 17.98 | 69.40 | 20.30 | 45.53 | 44.59 |
|  |  |  | Earlier | 16981 | 16310 | 2975 | 4303 | 1986 | 4965 | 96.05 | 18.24 | 26.38 | 66.76 | 11.70 | 29.24 | 40.00 |
|  |  |  | Later | 13988 | 13265 | 2938 | 3165 | 2008 | 4561 | 94.83 | 22.15 | 23.86 | 68.35 | 14.36 | 32.61 | 44.03 |
|  |  | Coffee |  | 11351 | 10736 | 3266 | 1969 | 2221 | 5102 | 94.58 | 30.42 | 18.34 | 68.00 | 19.57 | 44.95 | 43.53 |
|  |  | Coffee | Around previous interval | 3640 | 3402 | 1296 | 457 | 889 | 1995 | 93.46 | 38.10 | 13.43 | 68.60 | 24.42 | 54.81 | 44.56 |
|  |  | Coffee | Earlier | 4269 | 4086 | 1038 | 894 | 680 | 1683 | 95.71 | 25.40 | 21.88 | 65.51 | 15.93 | 39.42 | 40.40 |
|  |  | Coffee | Later | 3442 | 3248 | 932 | 618 | 652 | 1424 | 94.36 | 28.69 | 19.03 | 69.96 | 18.94 | 41.37 | 45.79 |
|  |  | Paper |  | 11384 | 10833 | 2460 | 2619 | 1700 | 3897 | 95.16 | 22.71 | 24.18 | 69.11 | 14.93 | 34.23 | 43.62 |
|  |  | Paper | Around previous interval | 3609 | 3397 | 1091 | 618 | 756 | 1676 | 94.13 | 32.12 | 18.19 | 69.29 | 20.95 | 46.44 | 45.11 |
|  |  | Paper | Earlier | 4261 | 4109 | 672 | 1167 | 455 | 1083 | 96.43 | 16.35 | 28.40 | 67.71 | 10.68 | 25.42 | 42.01 |
|  |  | Paper | Later | 3514 | 3327 | 697 | 834 | 489 | 1138 | 94.68 | 20.95 | 25.07 | 70.16 | 13.92 | 32.38 | 42.97 |
|  |  | Shipping labels |  | 11284 | 10703 | 2792 | 2259 | 1930 | 4451 | 94.85 | 26.09 | 21.11 | 69.13 | 17.10 | 39.45 | 43.36 |
|  |  | Shipping labels | Around previous interval | 3568 | 3350 | 1186 | 474 | 848 | 1841 | 93.89 | 35.40 | 14.15 | 71.50 | 23.77 | 51.60 | 46.06 |
|  |  | Shipping labels | Earlier | 4183 | 4013 | 768 | 1045 | 521 | 1368 | 95.94 | 19.14 | 26.04 | 67.84 | 12.46 | 32.70 | 38.08 |
|  |  | Shipping labels | Later | 3533 | 3340 | 838 | 740 | 561 | 1242 | 94.54 | 25.09 | 22.16 | 66.95 | 15.88 | 35.15 | 45.17 |
|  |  | Toner |  | 11372 | 10871 | 1614 | 3061 | 1071 | 2643 | 95.59 | 14.85 | 28.16 | 66.36 | 9.42 | 23.24 | 40.52 |
|  |  | Toner | Around previous interval | 3605 | 3419 | 646 | 891 | 435 | 1055 | 94.84 | 18.89 | 26.06 | 67.34 | 12.07 | 29.26 | 41.23 |
|  |  | Toner | Earlier | 4268 | 4102 | 497 | 1197 | 330 | 831 | 96.11 | 12.12 | 29.18 | 66.40 | 7.73 | 19.47 | 39.71 |
|  |  | Toner | Later | 3499 | 3350 | 471 | 973 | 306 | 757 | 95.74 | 14.06 | 29.04 | 64.97 | 8.75 | 21.63 | 40.42 |
|  | DE |  |  | 14085 | 13440 | 3149 | 3131 | 2217 | 5026 | 95.42 | 23.43 | 23.30 | 70.40 | 15.74 | 35.68 | 44.11 |
|  | GB |  |  | 17256 | 16380 | 3811 | 3739 | 2564 | 6080 | 94.92 | 23.27 | 22.83 | 67.28 | 14.86 | 35.23 | 42.17 |
|  | IE |  |  | 6447 | 6097 | 1413 | 1424 | 922 | 2227 | 94.57 | 23.18 | 23.36 | 65.25 | 14.30 | 34.54 | 41.40 |
|  | NL |  |  | 7603 | 7226 | 1759 | 1614 | 1219 | 2760 | 95.04 | 24.34 | 22.34 | 69.30 | 16.03 | 36.30 | 44.17 |
| Desktop |  |  |  | 25410 | 24487 | 5866 | 5702 | 4189 | 9255 | 96.37 | 23.96 | 23.29 | 71.41 | 16.49 | 36.42 | 45.26 |
| Mobile |  |  |  | 19981 | 18656 | 4266 | 4206 | 2733 | 6838 | 93.37 | 22.87 | 22.55 | 64.06 | 13.68 | 34.22 | 39.97 |

## routes

```sql
SELECT coalesce(route, 'No paid reorder') AS purchase_route,
       count(*) AS pairs, count(CASE WHEN clicks>0 THEN 1 END) AS clicked,
       count(CASE WHEN dismissals>0 THEN 1 END) AS dismissed, sum(adopted) AS verified
FROM outcomes WHERE days_observed=14 GROUP BY route ORDER BY purchase_route;
```

| purchase_route | pairs | clicked | dismissed | verified |
| --- | ---: | ---: | ---: | ---: |
| Card | 7099 | 6931 | 0 | 6922 |
| Catalogue | 4360 | 411 | 633 | 0 |
| No paid reorder | 29298 | 2356 | 8603 | 0 |
| Saved list | 4634 | 434 | 672 | 0 |

## dismissals

```sql
-- Not now applies to the card. It doesn't rule out a later purchase through a different route.
SELECT timing, count(*) AS dismissed_pairs,
       count(CASE WHEN clicks>0 THEN 1 END) AS also_clicked,
       count(route) AS subsequently_reordered
FROM outcomes WHERE days_observed=14 AND dismissals>0
GROUP BY timing ORDER BY timing;
```

| timing | dismissed_pairs | also_clicked | subsequently_reordered |
| --- | ---: | ---: | ---: |
| Around previous interval | 2440 | 100 | 414 |
| Earlier | 4303 | 75 | 588 |
| Later | 3165 | 94 | 303 |

## follow_up

```sql
-- A missing shortcut conversion isn't necessarily an unpaid order.
SELECT initial_device, count(*) AS clicked_without_verified_purchase,
       count(CASE WHEN route IS NULL THEN 1 END) AS no_reorder,
       count(CASE WHEN route IN ('Catalogue','Saved list') THEN 1 END) AS another_route,
       count(CASE WHEN route='Card' THEN 1 END) AS incomplete_link
FROM outcomes WHERE days_observed=14 AND clicks>0 AND adopted=0
GROUP BY initial_device ORDER BY initial_device;
```

| initial_device | clicked_without_verified_purchase | no_reorder | another_route | incomplete_link |
| --- | ---: | ---: | ---: | ---: |
| Desktop | 1677 | 1243 | 430 | 4 |
| Mobile | 1533 | 1113 | 415 | 5 |

## valued

```sql
-- Input: unit_economics, one row per product with the pack price and contribution margin from Commercial.
-- Contribution assumes one pack per paid line. It values orders, not the effect of the card.
CREATE OR REPLACE TEMP VIEW valued AS
SELECT o.*, u.pack_price_eur*u.contribution_margin_pct/100e0 AS contribution_eur
FROM outcomes o JOIN unit_economics u ON o.product=u.product
WHERE o.days_observed=14;
```

## value

```sql
-- What the reorders were worth, by product. The card's share is route choice, not additional contribution.
SELECT product, count(*) AS eligible_pairs, count(route) AS reordered, sum(adopted) AS adopted,
       avg(CASE WHEN route IS NOT NULL THEN contribution_eur END) AS contribution_per_reorder_eur,
       sum(CASE WHEN route IS NOT NULL THEN contribution_eur ELSE 0 END) AS reorder_contribution_eur,
       sum(adopted*contribution_eur) AS shortcut_contribution_eur
FROM valued GROUP BY GROUPING SETS ((product), ()) ORDER BY product NULLS FIRST;
```

| product | eligible_pairs | reordered | adopted | contribution_per_reorder_eur | reorder_contribution_eur | shortcut_contribution_eur |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 45391 | 16093 | 6922 | 9.14 | 147033.04 | 61713.56 |
| Coffee | 11351 | 5102 | 2221 | 5.88 | 29999.76 | 13059.48 |
| Paper | 11384 | 3897 | 1700 | 4.32 | 16835.04 | 7344.00 |
| Shipping labels | 11284 | 4451 | 1930 | 5.60 | 24925.60 | 10808.00 |
| Toner | 11372 | 2643 | 1071 | 28.48 | 75272.64 | 30502.08 |

## mobile_gap

```sql
-- Compare devices within each product, so a different product mix can't create or hide the gap.
SELECT product, initial_device, max(contribution_eur) AS contribution_eur,
       count(CASE WHEN clicks>0 THEN 1 END) AS tried, sum(adopted) AS adopted,
       count(CASE WHEN clicks>0 AND route IS NULL THEN 1 END) AS no_reorder
FROM valued GROUP BY product, initial_device ORDER BY product, initial_device;
```

| product | initial_device | contribution_eur | tried | adopted | no_reorder |
| --- | --- | ---: | ---: | ---: | ---: |
| Coffee | Desktop | 5.88 | 1900 | 1341 | 399 |
| Coffee | Mobile | 5.88 | 1366 | 880 | 328 |
| Paper | Desktop | 4.32 | 1412 | 1030 | 282 |
| Paper | Mobile | 4.32 | 1048 | 670 | 281 |
| Shipping labels | Desktop | 5.60 | 1634 | 1166 | 334 |
| Shipping labels | Mobile | 5.60 | 1158 | 764 | 284 |
| Toner | Desktop | 28.48 | 920 | 652 | 228 |
| Toner | Mobile | 28.48 | 694 | 419 | 220 |

## accounts

```sql
-- The proposed test assigns accounts, so its baseline is measured per account across all routes.
WITH per_account AS (
    SELECT account_id, count(route) AS reordered, sum(adopted) AS adopted,
           sum(CASE WHEN route IS NOT NULL THEN contribution_eur ELSE 0 END) AS contribution_eur
    FROM valued GROUP BY account_id
)
SELECT count(*) AS accounts, count(CASE WHEN reordered>0 THEN 1 END) AS accounts_with_reorder,
       count(CASE WHEN adopted>0 THEN 1 END) AS accounts_with_verified_purchase,
       avg(contribution_eur) AS mean_contribution_eur, stddev_samp(contribution_eur) AS sd_contribution_eur
FROM per_account;
```

| accounts | accounts_with_reorder | accounts_with_verified_purchase | mean_contribution_eur | sd_contribution_eur |
| ---: | ---: | ---: | ---: | ---: |
| 25080 | 13266 | 6419 | 5.86 | 9.19 |

## quality

Checks on the full extract, calculated by the runner before the queries.

| all_pairs | immature | event_retries | actions_without_impression |
| ---: | ---: | ---: | ---: |
| 54214 | 8823 | 2173 | 281 |
