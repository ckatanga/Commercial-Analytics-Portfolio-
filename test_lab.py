import unittest
from lab import evaluate, inputs, routing


class Economics(unittest.TestCase):
    def setUp(self):
        self.a = inputs()

    def test_seven_options(self):
        rows, _ = evaluate(self.a)
        expected = [0, 263450.39, -50751.64, 1421189.16, 836700.64, -5097963.74, -470581.27]
        self.assertEqual(len(expected), len(rows))
        for row, target in zip(rows, expected):
            self.assertAlmostEqual(row["npv_usd"], target, delta=0.02)
        self.assertAlmostEqual(rows[1]["irr"], 0.86811, places=5)
        self.assertAlmostEqual(rows[1]["payback_years"], 1.09141, places=5)

    def test_routing(self):
        flow = routing(self.a)
        self.assertAlmostEqual(flow["sent"], 22752)
        self.assertAlmostEqual(flow["unconfirmed"], 288)
        self.assertAlmostEqual(flow["priority"] + flow["flagged"] + flow["audited"], flow["sent"])

    def test_confirmation(self):
        data = dict(self.a, audit_fraction=1.0)
        flow = routing(data)
        self.assertEqual(flow["unconfirmed"], 0)
        self.assertEqual(flow["sent"], 36000)
        self.assertIsNone(evaluate(data)[1]["miss_vs_prep_usd"])

    def test_price_credit(self):
        rows, _ = evaluate(dict(self.a, lab_accepts_preparation=False))
        self.assertAlmostEqual(rows[1]["npv_usd"], -716339.02, delta=0.02)

    def test_switching_values(self):
        _, levels = evaluate(self.a)
        for target, param, threshold, testrow in [
            (1, "annual_value_per_day_earlier_usd", "per_day_earlier_usd", 2),
            (2, "loss_per_unconfirmed_hit_usd", "miss_vs_screen_all_usd", 3),
            (1, "loss_per_unconfirmed_hit_usd", "miss_vs_prep_usd", 3),
        ]:
            rows, _ = evaluate(dict(self.a, **{param: levels[threshold]}))
            self.assertAlmostEqual(rows[testrow]["adjusted_npv_usd"], rows[target]["adjusted_npv_usd"], places=5)

    def test_bounds(self):
        with self.assertRaises(ValueError):
            evaluate(dict(self.a, sensitivity=1.01))


if __name__ == "__main__":
    unittest.main()
