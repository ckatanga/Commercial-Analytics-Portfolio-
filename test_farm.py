from pathlib import Path
import sqlite3
import unittest
from farm import HERE, analyse, area_m2, boundaries, load_rows


class FieldAnalysis(unittest.TestCase):
    def setUp(self):
        self.rings = boundaries()
        self.budgets = load_rows(HERE / "budgets.csv")

    def test_area_and_direction(self):
        for f, ha in zip("ABC", [20, 15, 10]):
            ring = self.rings[f]
            self.assertAlmostEqual(area_m2(ring), 10000 * ha)
            self.assertAlmostEqual(area_m2(ring[::-1]), 10000 * ha)

    def test_totals(self):
        r = analyse(self.rings, self.budgets)
        self.assertEqual([x["variance_zmw"] for x in r], [-100000, 75000, -50000])
        self.assertEqual(sum(x["budget_zmw"] for x in r), 545000)
        self.assertEqual(sum(x["forecast_zmw"] for x in r), 470000)

    def test_price_stress(self):
        r = analyse(self.rings, self.budgets, price=4500)
        self.assertEqual(sum(x["forecast_zmw"] for x in r), 315000)
        self.assertEqual(r[2]["forecast_zmw"], -15000)

    def test_parcel_mismatch(self):
        for bad in [self.budgets[:-1], self.budgets + self.budgets[:1]]:
            with self.assertRaises(ValueError):
                analyse(self.rings, bad)
        with self.assertRaises(ValueError):
            area_m2([(0, 0), (10, 0), (20, 0)])

    def test_gis_export(self):
        db = sqlite3.connect((HERE / 'fields.gpkg').as_uri() + '?mode=ro', uri=True)
        try:
            rows = db.execute('SELECT field, ha, variance_zmw FROM fields ORDER BY field').fetchall()
            self.assertEqual(rows, [('A', 20, -100000), ('B', 15, 75000), ('C', 10, -50000)])
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
