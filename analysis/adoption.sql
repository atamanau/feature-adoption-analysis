-- Databricks notebook source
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

-- COMMAND ----------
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

-- COMMAND ----------
-- The first paid line closes the opportunity, even if a later order uses the shortcut.
CREATE OR REPLACE TEMP VIEW first_purchase AS
SELECT c.account_id, c.product, p.paid_at, p.route, p.source_display_id, p.device AS payment_device
FROM cohort c JOIN purchases p ON c.account_id=p.account_id AND c.product=p.product
WHERE p.paid_at >= c.eligible_at AND p.paid_at < c.eligible_at + INTERVAL 14 DAYS
QUALIFY row_number() OVER (PARTITION BY c.account_id, c.product ORDER BY p.paid_at, p.line_id)=1;

-- COMMAND ----------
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

-- COMMAND ----------
-- result: funnel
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

-- COMMAND ----------
-- result: segments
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

-- COMMAND ----------
-- result: routes
SELECT coalesce(route, 'No paid reorder') AS purchase_route,
       count(*) AS pairs, count(CASE WHEN clicks>0 THEN 1 END) AS clicked,
       count(CASE WHEN dismissals>0 THEN 1 END) AS dismissed, sum(adopted) AS verified
FROM outcomes WHERE days_observed=14 GROUP BY route ORDER BY purchase_route;

-- COMMAND ----------
-- result: dismissals
-- Not now applies to the card. It doesn't rule out a later purchase through a different route.
SELECT timing, count(*) AS dismissed_pairs,
       count(CASE WHEN clicks>0 THEN 1 END) AS also_clicked,
       count(route) AS subsequently_reordered
FROM outcomes WHERE days_observed=14 AND dismissals>0
GROUP BY timing ORDER BY timing;

-- COMMAND ----------
-- result: follow_up
-- A missing shortcut conversion isn't necessarily an unpaid order.
SELECT initial_device, count(*) AS clicked_without_verified_purchase,
       count(CASE WHEN route IS NULL THEN 1 END) AS no_reorder,
       count(CASE WHEN route IN ('Catalogue','Saved list') THEN 1 END) AS another_route,
       count(CASE WHEN route='Card' THEN 1 END) AS incomplete_link
FROM outcomes WHERE days_observed=14 AND clicks>0 AND adopted=0
GROUP BY initial_device ORDER BY initial_device;

-- COMMAND ----------
-- Input: unit_economics, one row per product with the pack price and contribution margin from Commercial.
-- Contribution assumes one pack per paid line. It values orders, not the effect of the card.
CREATE OR REPLACE TEMP VIEW valued AS
SELECT o.*, u.pack_price_eur*u.contribution_margin_pct/100e0 AS contribution_eur
FROM outcomes o JOIN unit_economics u ON o.product=u.product
WHERE o.days_observed=14;

-- COMMAND ----------
-- result: value
-- What the reorders were worth, by product. The card's share is route choice, not additional contribution.
SELECT product, count(*) AS eligible_pairs, count(route) AS reordered, sum(adopted) AS adopted,
       avg(CASE WHEN route IS NOT NULL THEN contribution_eur END) AS contribution_per_reorder_eur,
       sum(CASE WHEN route IS NOT NULL THEN contribution_eur ELSE 0 END) AS reorder_contribution_eur,
       sum(adopted*contribution_eur) AS shortcut_contribution_eur
FROM valued GROUP BY GROUPING SETS ((product), ()) ORDER BY product NULLS FIRST;

-- COMMAND ----------
-- result: mobile_gap
-- Compare devices within each product, so a different product mix can't create or hide the gap.
SELECT product, initial_device, max(contribution_eur) AS contribution_eur,
       count(CASE WHEN clicks>0 THEN 1 END) AS tried, sum(adopted) AS adopted,
       count(CASE WHEN clicks>0 AND route IS NULL THEN 1 END) AS no_reorder
FROM valued GROUP BY product, initial_device ORDER BY product, initial_device;

-- COMMAND ----------
-- result: accounts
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
