"""Small examples for attribution rules that materially change adoption."""

import unittest

import duckdb

from run import HERE


class Attribution(unittest.TestCase):
    def setUp(self):
        self.db = duckdb.connect()
        self.addCleanup(self.db.close)
        self.db.execute("SET TimeZone='UTC'")
        self.db.execute("CREATE TEMP MACRO datediff(e, s) AS date_diff('day', s, e)")
        self.db.execute("""
            CREATE TABLE eligible AS SELECT 1 account_id, 'Paper' product, 'GB' market,
                'Desktop' initial_device, DATE '2025-02-03' previous_order, DATE '2025-03-15' last_order,
                TIMESTAMP '2025-04-14 00:00:00' eligible_at;
            CREATE TABLE events(event_id INTEGER, display_id INTEGER, account_id INTEGER,
                product VARCHAR, event_name VARCHAR, event_time TIMESTAMP);
            CREATE TABLE unit_economics AS SELECT 'Paper' product, 24.0 pack_price_eur, 18 contribution_margin_pct;
            CREATE TABLE purchases(line_id INTEGER, account_id INTEGER, product VARCHAR, paid_at TIMESTAMP,
                route VARCHAR, source_display_id INTEGER, device VARCHAR);
            INSERT INTO events VALUES (1, 10, 1, 'Paper', 'impression', '2025-04-14 10:00:00'),
                                      (1, 10, 1, 'Paper', 'impression', '2025-04-14 10:00:00'),
                                      (2, 10, 1, 'Paper', 'buy_again', '2025-04-14 10:00:05');
        """)
        cells = (HERE / "adoption.sql").read_text(encoding="utf-8").split("-- COMMAND ----------")
        for cell in cells:
            if "CREATE OR REPLACE TEMP VIEW" in cell:
                self.db.execute(cell)

    def test_cross_device_payment_at_seven_days_only_counts_in_longer_window(self):
        self.db.execute("INSERT INTO purchases VALUES (1,1,'Paper','2025-04-21','Card',10,'Mobile')")
        rows = self.db.execute("""
            SELECT days_observed, impressions, clicks, adopted FROM outcomes ORDER BY days_observed
        """).fetchall()
        self.assertEqual(rows, [(7, 1, 1, 0), (14, 1, 1, 1)])

    def test_first_catalogue_purchase_closes_the_opportunity(self):
        self.db.execute("""
            INSERT INTO purchases VALUES (1,1,'Paper','2025-04-15','Catalogue',NULL,'Desktop'),
                                         (2,1,'Paper','2025-04-16','Card',10,'Desktop')
        """)
        self.assertEqual(self.db.execute("SELECT DISTINCT route, adopted FROM outcomes").fetchall(),
                         [("Catalogue", 0)])

    def test_unrelated_click_and_late_assignment_do_not_inflate_the_funnel(self):
        self.db.execute("""
            INSERT INTO purchases VALUES (1,1,'Paper','2025-04-17','Card',11,'Desktop');
            INSERT INTO eligible SELECT 2, product, market, initial_device, previous_order, last_order,
                eligible_at + INTERVAL 1 SECOND FROM eligible;
            INSERT INTO eligible SELECT 3, product, market, initial_device, previous_order, last_order,
                eligible_at FROM eligible WHERE account_id=1
        """)
        rows = self.db.execute("""
            SELECT account_id, impressions, adopted FROM outcomes WHERE days_observed=14 ORDER BY account_id
        """).fetchall()
        self.assertEqual(rows, [(1, 1, 0), (3, 0, 0)])
