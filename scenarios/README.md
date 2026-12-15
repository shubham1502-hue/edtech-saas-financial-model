# SaaS financial planning companion

An independent illustrative operating model, not an Excel replacement or a forecast for an actual business. The original workbook is unchanged. Run from repository root:

```sh
python -m scenarios.planning_model
python -m unittest discover -s tests -v
```

Inputs are in [assumptions.json](assumptions.json); the [annual summary](annual_summary.csv) is regenerated from them. The model keeps expected (fractional) customers rather than rounding monthly churn to whole logos. End-of-month MRR is opening MRR less proportional revenue churn plus expansion on surviving MRR plus new MRR. Monthly subscription revenue approximates mid-month changes as the mean of opening and closing MRR; ARR is ending MRR times 12, not annual revenue.

## Assumptions and cash bridge

The base borrows the original workbook's illustrative opening customers, cash, price, churn, expansion, acquisition pace, CAC and COGS. Fixed R&D/G&A is a new rounded INR 187,000/month assumption informed by the legacy Year 1 R&D/G&A allocation (approximately INR 187,143/month), not observed staffing spend. It is constant across scenarios. All S&M is treated as fully loaded acquisition expense; no separate S&M percentage is charged. Downside assumptions are deliberately adverse, not a forecast: lower price, slower acquisition, greater churn, higher CAC/COGS, no expansion, one-month collection lag and INR 25,000 monthly capex.

EBITDA = revenue minus COGS, acquisition and fixed operating expense. Cash change = EBITDA minus increase in receivables minus capex; all costs are paid in the current month. Opening receivables are zero. No taxes, interest, debt, financing, other working capital, annual prepayments or depreciation are modeled. Net burn is max(0, negative monthly cash change). Cash exhaustion is the first month-end at or below zero, including month zero; funding gap is the cumulative minimum cash shortfall, not a fundraising recommendation. Negative balances are an unfunded mechanical continuation, not an operating plan.

## Decision use

Review the downside before approving spend. If the case runs out of cash, test acquisition pacing, cost commitments, collection terms and funding timing; do not treat a later positive balance as proof of solvency. These are assumed economics, not empirical estimates. LTV and NRR are deliberately not calculated as a substitute for actual cohort data.
