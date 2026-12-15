"""Illustrative 36-month SaaS planning companion. Not a recalculation of the legacy workbook."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _valid_number(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and value >= 0)


def forecast(a):
    required = ("starting_customers", "starting_cash", "arpu", "monthly_churn",
                "monthly_expansion", "cac", "cogs_rate", "fixed_opex_monthly",
                "capex_monthly", "collection_lag_months")
    if not all(_valid_number(a.get(k)) for k in required):
        raise ValueError("Assumptions must be finite and nonnegative.")
    if a["monthly_churn"] > 1 or a["cogs_rate"] > 1 or a["collection_lag_months"] not in (0, 1):
        raise ValueError("Invalid rate or collection lag (0 or 1 month).")
    additions = a.get("new_customers_per_month_by_year")
    if (not isinstance(additions, (list, tuple)) or len(additions) != 3
            or not all(_valid_number(x) for x in additions)):
        raise ValueError("Expected three nonnegative annual acquisition paces.")
    customers = a["starting_customers"]
    mrr = customers * a["arpu"]
    cash = a["starting_cash"]
    receivables = 0.0
    rows = []
    for month in range(1, 37):
        year = (month - 1) // 12
        new = additions[year]
        churned = customers * a["monthly_churn"]
        churn_mrr = mrr * a["monthly_churn"]
        expansion = (mrr - churn_mrr) * a["monthly_expansion"]
        closing_mrr = mrr - churn_mrr + expansion + new * a["arpu"]
        closing_customers = customers - churned + new
        # Mid-month approximation for recurring subscription revenue.
        revenue = (mrr + closing_mrr) / 2
        cogs = revenue * a["cogs_rate"]
        acquisition = new * a["cac"]  # fully loaded acquisition cost, once
        opex = a["fixed_opex_monthly"]
        ebitda = revenue - cogs - acquisition - opex
        collections = revenue if a["collection_lag_months"] == 0 else receivables
        closing_ar = receivables + revenue - collections
        cash_change = ebitda - (closing_ar - receivables) - a["capex_monthly"]
        closing_cash = cash + cash_change
        rows.append(dict(month=month, opening_customers=customers, new_customers=new,
                         churned_customers=churned, closing_customers=closing_customers,
                         opening_mrr=mrr, churn_mrr=churn_mrr, expansion_mrr=expansion,
                         new_mrr=new * a["arpu"], closing_mrr=closing_mrr,
                         arr=12 * closing_mrr, revenue=revenue, cogs=cogs,
                         acquisition_expense=acquisition, fixed_opex=opex, ebitda=ebitda,
                         collections=collections, opening_receivables=receivables,
                         closing_receivables=closing_ar, capex=a["capex_monthly"],
                         opening_cash=cash, cash_change=cash_change,
                         closing_cash=closing_cash, net_burn=max(0, -cash_change)))
        customers, mrr, cash, receivables = closing_customers, closing_mrr, closing_cash, closing_ar
    return rows


def summarize(name, a, rows):
    exhausted = 0 if a["starting_cash"] <= 0 else next(
        (r["month"] for r in rows if r["closing_cash"] <= 0), None)
    result = []
    for y in range(3):
        period = rows[y*12:(y+1)*12]
        last = period[-1]
        minimum = min([period[0]["opening_cash"]] + [r["closing_cash"] for r in period])
        result.append(dict(scenario=name, year=y+1,
                           new_customers=round(sum(r["new_customers"] for r in period), 2),
                           closing_customers=round(last["closing_customers"], 2),
                           revenue_inr=round(sum(r["revenue"] for r in period)),
                           arr_inr=round(last["arr"]),
                           acquisition_expense_inr=round(sum(r["acquisition_expense"] for r in period)),
                           ebitda_inr=round(sum(r["ebitda"] for r in period)),
                           net_cash_change_inr=round(sum(r["cash_change"] for r in period)),
                           average_monthly_net_burn_inr=round(sum(r["net_burn"] for r in period)/12),
                           closing_cash_inr=round(last["closing_cash"]),
                           minimum_cash_inr=round(minimum),
                           first_cash_exhaustion_month=exhausted if exhausted is not None and exhausted <= (y+1)*12 else "",
                           funding_gap_through_year_inr=round(max(0, -min([a["starting_cash"]] + [r["closing_cash"] for r in rows[:(y+1)*12]])))))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--assumptions", type=Path, default=ROOT / "scenarios/assumptions.json")
    p.add_argument("--output", type=Path, default=ROOT / "scenarios/annual_summary.csv")
    args = p.parse_args()
    inputs = json.loads(args.assumptions.read_text())
    result = []
    for name, a in inputs.items():
        result.extend(summarize(name, a, forecast(a)))
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(result[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    for row in result:
        print(row)


if __name__ == "__main__":
    main()
