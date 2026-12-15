"""Build a formula-driven Excel companion; original workbook is never edited."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import xlsxwriter
from .planning_model import ROOT, forecast, summarize

INPUTS = ("starting_customers", "starting_cash", "arpu", "monthly_churn",
          "monthly_expansion", "cac", "cogs_rate", "fixed_opex_monthly",
          "capex_monthly", "collection_lag_months")
COLUMNS = ("month", "opening_customers", "new_customers", "churned_customers",
           "closing_customers", "opening_mrr", "churn_mrr", "expansion_mrr",
           "new_mrr", "closing_mrr", "arr", "revenue", "cogs",
           "acquisition_expense", "fixed_opex", "ebitda", "collections",
           "opening_receivables", "closing_receivables", "capex", "opening_cash",
           "cash_change", "closing_cash", "net_burn")


def build(path, assumptions):
    if set(assumptions) != {"Base", "Downside"}:
        raise ValueError("Expected Base and Downside assumptions.")
    results = {name: forecast(a) for name, a in assumptions.items()}
    with xlsxwriter.Workbook(str(path)) as wb:
        wb.set_calc_mode("auto")
        header = wb.add_format({"bold": True, "bg_color": "#17324D", "font_color": "#FFFFFF", "text_wrap": True})
        title = wb.add_format({"bold": True, "font_size": 16, "font_color": "#17324D"})
        num = '#,##0.00;[Red](#,##0.00);"-"'
        whole = '#,##0;[Red](#,##0);"-"'
        formula = wb.add_format({"num_format": num})
        currency = wb.add_format({"num_format": whole})
        inp = wb.add_format({"font_color": "#0000FF", "num_format": num})
        inp_pct = wb.add_format({"font_color": "#0000FF", "num_format": "0.0%"})
        annual = wb.add_worksheet("Summary")
        inputs = wb.add_worksheet("Assumptions")
        for ws in (annual, inputs):
            ws.hide_gridlines(2)
        inputs.write_row("A1", ["Illustrative input", "Base", "Downside", "Source / units"], header)
        inputs.set_column("A:A", 35)
        inputs.set_column("B:C", 18)
        inputs.set_column("D:D", 65)
        inputs.freeze_panes(1, 1)
        names = ("Base", "Downside")
        for i, key in enumerate(INPUTS, 1):
            inputs.write(i, 0, key)
            inputs.write(i, 3, "scenarios/assumptions.json; INR, counts, decimal monthly rates or months as labeled")
            for j, name in enumerate(names, 1):
                inputs.write_number(i, j, assumptions[name][key], inp_pct if key in {"monthly_churn", "monthly_expansion", "cogs_rate"} else inp)
                inputs.write_comment(i, j, "Source: scenarios/assumptions.json; illustrative, not observed company data.")
        for y in range(3):
            inputs.write(11+y, 0, f"new customers/month Y{y+1}")
            for j, name in enumerate(names, 1):
                inputs.write_number(11+y, j, assumptions[name]["new_customers_per_month_by_year"][y], inp)
                inputs.write_comment(11+y, j, "Source: scenarios/assumptions.json; illustrative acquisition pace.")
        # Data validation catches ordinary edits. A second check also catches
        # pasted values and cleared cells, which can bypass the edit prompt.
        for area in ("B2:C4", "B6:C7", "B9:C10", "B12:C14"):
            inputs.data_validation(area, {
                "validate": "decimal", "criteria": ">=", "value": 0,
                "ignore_blank": False, "error_message": "Enter a nonnegative number.",
            })
        for area in ("B5:C5", "B8:C8", "B11:C11"):
            lag = area == "B11:C11"
            inputs.data_validation(area, {
                "validate": "integer" if lag else "decimal", "criteria": "between",
                "minimum": 0, "maximum": 1, "ignore_blank": False,
                "error_message": "Enter 0 or 1 month." if lag else "Enter a rate from 0% to 100%.",
            })
        inputs.write("A16", "Input status")
        inputs.write("D16", "Use numbers only. Churn and COGS must be 0% to 100%. Lag must be 0 or 1 month.")
        for j, name in enumerate(names, 1):
            col = "BC"[j-1]
            status = (
                f'=IFERROR(IF(AND(COUNT({col}2:{col}14)=13,MIN({col}2:{col}14)>=0,'
                f'{col}5<=1,{col}8<=1,OR({col}11=0,{col}11=1)),"OK","Check inputs"),"Check inputs")'
            )
            inputs.write_formula(f"{col}16", status, None, "OK")
            ws = wb.add_worksheet(name)
            ws.hide_gridlines(2)
            ws.freeze_panes(1, 1)
            ws.set_row(0, 36)
            ws.set_column("A:A", 9)
            ws.set_column("B:E", 17, formula)
            ws.set_column("F:X", 18, currency)
            ws.write_row(0, 0, [c.replace("_", " ") + (" (INR)" if k >= 5 else "") for k,c in enumerate(COLUMNS)], header)
            def ref(n):
                return f"Assumptions!${col}${n}"
            for i, v in enumerate(results[name], 2):
                p = i-1
                y = (i-2)//12
                fs = [
                    f"={ref(2)}" if i==2 else f"=E{p}",
                    f"={ref(12+y)}",
                    f"=B{i}*{ref(5)}",
                    f"=B{i}+C{i}-D{i}",
                    f"=B{i}*{ref(4)}" if i==2 else f"=J{p}",
                    f"=F{i}*{ref(5)}",
                    f"=(F{i}-G{i})*{ref(6)}",
                    f"=C{i}*{ref(4)}",
                    f"=F{i}-G{i}+H{i}+I{i}",
                    f"=12*J{i}",
                    f"=(F{i}+J{i})/2",
                    f"=L{i}*{ref(8)}",
                    f"=C{i}*{ref(7)}",
                    f"={ref(9)}",
                    f"=L{i}-SUM(M{i}:O{i})",
                    f"=IF({ref(11)}=0,L{i},R{i})",
                    "=0" if i==2 else f"=S{p}",
                    f"=R{i}+L{i}-Q{i}",
                    f"={ref(10)}",
                    f"={ref(3)}" if i==2 else f"=W{p}",
                    f"=P{i}-(S{i}-R{i})-T{i}",
                    f"=U{i}+V{i}",
                    f"=MAX(0,-V{i})",
                ]
                ws.write_number(i-1, 0, v["month"])
                for k, (key, expr) in enumerate(zip(COLUMNS[1:], fs), 1):
                    guarded = f'=IF({ref(16)}="OK",{expr[1:]},NA())'
                    ws.write_formula(i-1, k, guarded, formula if k<5 else currency, v[key])
            ws.conditional_format("W2:W37", {"type":"cell","criteria":"<","value":0,"format":wb.add_format({"bg_color":"#FCE8E6","font_color":"#A61C00"})})
        annual.write("A1", "36-month SaaS planning | INR", title)
        annual.write("A2", "Synthetic assumptions; not an actual forecast. Edit blue inputs on Assumptions.")
        annual.write_row("A4", ["Scenario", "Year", "Revenue (INR)", "ARR (INR)", "Acquisition (INR)", "EBITDA (INR)", "Cash change (INR)", "Closing cash (INR)", "Min cash (INR)", "Funding gap (INR)", "First exhaustion (month)"], header)
        annual.set_row(3, 34)
        annual.set_column("A:A", 18)
        annual.set_column("B:B", 9)
        annual.set_column("C:K", 19)
        annual.freeze_panes(4, 2)
        index = 4
        for name, col in zip(names, "BC"):
            a = assumptions[name]
            rows = results[name]
            for y, v in enumerate(summarize(name, a, rows)):
                lo, hi = 2+y*12, 13+y*12
                prefix = name+"!"
                period = rows[y*12:(y+1)*12]
                fields = [
                    (f"=SUM({prefix}L{lo}:L{hi})", sum(x["revenue"] for x in period)),
                    (f"={prefix}K{hi}", period[-1]["arr"]),
                    (f"=SUM({prefix}N{lo}:N{hi})", sum(x["acquisition_expense"] for x in period)),
                    (f"=SUM({prefix}P{lo}:P{hi})", sum(x["ebitda"] for x in period)),
                    (f"=SUM({prefix}V{lo}:V{hi})", sum(x["cash_change"] for x in period)),
                    (f"={prefix}W{hi}", period[-1]["closing_cash"]),
                    (f"=MIN({prefix}U{lo},{prefix}W{lo}:W{hi})", min([period[0]["opening_cash"]]+[x["closing_cash"] for x in period])),
                    (f"=MAX(0,-MIN({prefix}U2,{prefix}W2:W{hi}))", max(0,-min([a["starting_cash"]]+[x["closing_cash"] for x in rows[:(y+1)*12]]))),
                    (f'=IF({prefix}U2<=0,0,IF(COUNTIF({prefix}W2:W{hi},"<=0")=0,"Not reached",MATCH(TRUE,INDEX({prefix}W2:W{hi}<=0,0),0)))', v["first_cash_exhaustion_month"] if v["first_cash_exhaustion_month"] != "" else "Not reached"),
                ]
                annual.write(index, 0, name)
                annual.write_number(index, 1, y+1)
                for k,(expr,value) in enumerate(fields,2):
                    guarded = f'=IF(Assumptions!${col}$16="OK",{expr[1:]},"Check inputs")'
                    annual.write_formula(index, k, guarded, currency, value)
                index += 1
        annual.write("A13", "Cash below zero is an unfunded continuation; see scenarios/README.md for exclusions.")
        chart = wb.add_chart({"type":"line"})
        for name in names:
            chart.add_series({"name":name,"categories":[name,1,0,36,0],"values":[name,1,22,36,22]})
        chart.set_title({"name":"Monthly closing cash (INR)"})
        chart.set_x_axis({"name":"Month"})
        chart.set_y_axis({"name":"INR"})
        annual.insert_chart("A15",chart,{"x_scale":1.5,"y_scale":1.2})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=ROOT/"scenarios"/"SaaS_Planning_Companion.xlsx")
    args = p.parse_args()
    build(args.output, json.loads((ROOT/"scenarios"/"assumptions.json").read_text()))


if __name__ == "__main__":
    main()
