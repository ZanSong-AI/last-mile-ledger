import unittest
import sqlite3

from ledger import connect, expiry, kpis, select, validate


class OperatingChecks(unittest.TestCase):
    def setUp(self):
        self.db = connect()
        self.addCleanup(self.db.close)

    def one(self, sql):
        return self.db.execute(sql).fetchone()[0]

    def test_split_order_waits_for_last_carton(self):
        r = select(self.db, "SELECT * FROM service WHERE order_id='PO-1001'")[0]
        self.assertEqual((r['legs'],r['arrived'],r['status'],r['latest']), (2,4,'Late','2026-11-03'))
        self.assertEqual(r['freight_cents'],7010+6170)

    def test_open_orders_stay_in_denominator(self):
        k=kpis(self.db)
        self.assertEqual((k['on_time'],k['open'],k['due']), (73,5,96))
        self.assertEqual(self.one("SELECT count(cycle_days) FROM service WHERE status='Open'"),0)

    def test_cancelled_delivery_removes_completion(self):
        self.db.execute("UPDATE shipments SET delivered=NULL WHERE shipment='S-1001B'")
        self.assertEqual(self.one("SELECT status FROM service WHERE order_id='PO-1001'"), 'Open')

    def test_no_shipment_order_is_open(self):
        self.db.execute("INSERT INTO orders VALUES ('extra','Cedar','AX','2026-11-01','2026-11-02',3)")
        self.assertEqual(kpis(self.db)['open'],6)

    def test_sensor_grain_does_not_change_volume_or_cost(self):
        before=kpis(self.db)
        self.db.execute("DELETE FROM readings WHERE shipment='S-1001A'")
        after=kpis(self.db)
        self.assertEqual(after['known'],before['known']-1)
        for field in ('stock','otd','freight','cycle'):
            self.assertEqual(after[field],before[field])

    def test_incomplete_breach_never_counts_as_pass(self):
        self.db.execute("DELETE FROM readings WHERE shipment='S-1001A' AND sample>0")
        self.db.execute("UPDATE readings SET celsius=20 WHERE shipment='S-1001A'")
        self.assertEqual(self.one("SELECT cold_status FROM legs WHERE shipment='S-1001A'"),'Excursion')

    def test_incomplete_clean_logs_stay_unknown(self):
        k=kpis(self.db)
        self.assertEqual((k['within'], k['known'], k['cold']), (46,52,56))

    def test_serial_trace(self):
        self.assertEqual(self.one("SELECT count(*) FROM events WHERE serial='S-1001B-01'"),3)
        self.assertEqual(self.one("SELECT count(*) FROM events WHERE serial='S-1023A-01'"),2)

    def test_carton_balance(self):
        self.assertEqual(self.one('SELECT count(*) FROM cartons'),
                         self.one('SELECT sum(shipped_qty) FROM legs')+kpis(self.db)['stock'])

    def test_duplicate_serial_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO cartons SELECT * FROM cartons LIMIT 1")

    def test_wrong_product_rejected(self):
        self.db.execute("UPDATE cartons SET lot='BX-101' WHERE serial='S-1001B-01'")
        with self.assertRaisesRegex(ValueError,'bad SKU'):
            validate(self.db)

    def test_risk_uses_shared_capacity(self):
        rows=expiry(self.db)
        self.assertEqual((rows[0]['projected_use'],rows[0]['at_risk']),(65,107))
        # Later lots cannot also consume units already allocated to earlier lots.
        self.assertEqual(next(r['at_risk'] for r in rows if r['lot']=='CX-102'),27)
        self.assertEqual(sum(r['at_risk'] for r in expiry(self.db,0)),1817)

    def test_earliest_expiry_and_missingness(self):
        self.assertEqual(self.one("SELECT usable FROM pace WHERE sku='AX'"),21)
        self.db.execute("UPDATE lots SET expiry='2026-12-01' WHERE lot='AX-101'")
        self.assertEqual(expiry(self.db)[0]['projected_use'],0)
        self.db.execute("DELETE FROM usage WHERE sku='AX'")
        with self.assertRaisesRegex(ValueError,'usage gap'):
            validate(self.db)

    def test_same_day_cutoff(self):
        self.db.execute("INSERT INTO orders VALUES ('future','Cedar','AX','2026-11-29','2026-12-01',2)")
        self.assertEqual(kpis(self.db)['due'],96)

    def test_reconciliation(self):
        self.assertEqual(self.one("SELECT sum(on_time+late+overdue) FROM clinics"),96)
        self.assertEqual(self.one("SELECT sum(delivered) FROM clinics"),
                         self.one("SELECT sum(shipped_qty) FROM legs WHERE delivered IS NOT NULL"))


if __name__=='__main__':
    unittest.main()
