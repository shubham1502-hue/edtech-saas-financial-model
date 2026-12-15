# Formula-driven spreadsheet companion

The original workbook remains unchanged. This separate workbook is generated from the validated illustrative planning model. It contains a summary, editable assumptions, and 36-month Base and Downside sheets. Derived outputs are Excel formulas, not static copied CSVs. The generator stores default cached values from the Python model so previews show the starting scenario.

```sh
python -m pip install -r requirements-workbook.txt
python -m scenarios.build_workbook
python -m unittest discover -s tests -v
```

## Input checks

Enter nonnegative numbers in all 13 blue cells for each scenario. Churn and cost of sales must fall between 0% and 100%. Collections are either immediate (0) or one month later (1). Longer or fractional delays require a different receivables schedule.

Check row 16 on Assumptions after editing. Pasting can bypass Excel's entry prompts. If a required value is missing or invalid, the affected scenario shows “Check inputs” in the summary and intentionally returns `#N/A` in its monthly formulas until corrected. The other scenario calculates independently. Zero customers, zero churn and zero starting cash are supported.

## Verification

The workflow publishes the generated workbook as a downloadable Actions artifact. Tests check the workbook ZIP, presence of formulas, cached-value parity with the independent planning model, and selected formula expressions. They do **not** independently execute Excel's formula engine. Open the workbook in desktop Excel, enable automatic calculation, recalculate, change assumptions, and compare outputs with the Python model before relying on edits. The formula workbook is a new learning companion, not a verified repair of the legacy workbook. Issue #1 stays open for native recalculation and any remaining legacy remediation. No employer financial information is included.
