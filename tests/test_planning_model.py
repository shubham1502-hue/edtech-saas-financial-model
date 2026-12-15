import json
import unittest
from pathlib import Path
from scenarios.planning_model import forecast, summarize

ROOT = Path(__file__).resolve().parents[1]
INPUTS = json.loads((ROOT / "scenarios/assumptions.json").read_text())


class PlanningTests(unittest.TestCase):
    def test_roll_forwards_and_acquisition_reconciliation(self):
        for a in INPUTS.values():
            rows = forecast(a)
            self.assertEqual(len(rows), 36)
            for r in rows:
                self.assertAlmostEqual(r["closing_customers"], r["opening_customers"] + r["new_customers"] - r["churned_customers"])
                self.assertAlmostEqual(r["closing_mrr"], r["opening_mrr"] + r["new_mrr"] + r["expansion_mrr"] - r["churn_mrr"])
                self.assertAlmostEqual(r["acquisition_expense"], r["new_customers"] * a["cac"])
                self.assertAlmostEqual(r["cash_change"], r["collections"] - r["cogs"] - r["acquisition_expense"] - r["fixed_opex"] - r["capex"])
                self.assertAlmostEqual(r["closing_cash"], r["opening_cash"] + r["cash_change"])
                self.assertAlmostEqual(r["arr"], 12*r["closing_mrr"])
            for prev, cur in zip(rows, rows[1:]):
                self.assertEqual(prev["closing_cash"], cur["opening_cash"])
                self.assertEqual(prev["closing_mrr"], cur["opening_mrr"])
                self.assertEqual(prev["closing_receivables"], cur["opening_receivables"])

    def test_base_year_one_acquisition_cost(self):
        a = INPUTS["Base"]
        self.assertEqual(summarize("Base", a, forecast(a))[0]["acquisition_expense_inr"], 3000000)

    def test_collection_lag(self):
        a = dict(INPUTS["Base"], collection_lag_months=1)
        r = forecast(a)
        self.assertEqual(r[0]["collections"], 0)
        self.assertEqual(r[1]["collections"], r[0]["revenue"])
        self.assertEqual(r[0]["closing_receivables"], r[0]["revenue"])

    def test_zero_customer_and_zero_churn(self):
        a = dict(INPUTS["Base"], starting_customers=0, monthly_churn=0,
                 new_customers_per_month_by_year=[0, 0, 0])
        r = forecast(a)
        self.assertEqual(r[-1]["closing_customers"], 0)
        self.assertEqual(r[-1]["revenue"], 0)
        self.assertEqual(r[0]["net_burn"], a["fixed_opex_monthly"])
        self.assertEqual(summarize("zero", a, r)[-1]["first_cash_exhaustion_month"], 27)

    def test_downside_tracks_first_exhaustion_not_final_cash(self):
        a = INPUTS["Downside"]
        r = forecast(a)
        expected = next(row["month"] for row in r if row["closing_cash"] <= 0)
        self.assertEqual(summarize("Downside", a, r)[-1]["first_cash_exhaustion_month"], expected)
        self.assertGreater(summarize("Downside", a, r)[-1]["funding_gap_through_year_inr"], 0)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            forecast(dict(INPUTS["Base"], monthly_churn=1.1))


if __name__ == "__main__":
    unittest.main()
