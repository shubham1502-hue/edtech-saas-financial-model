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

The workflow publishes the generated workbook as a downloadable Actions artifact. Unit tests inspect formulas and cached values. Repeat the independent calculation below after changing the generator.

## Desktop Excel recalculation

On 15 December 2026, Microsoft Excel for Mac 16.115.2 recalculated local test copies generated from `b9560d0` and `4334e6c`. The generator used XlsxWriter 3.2.9 locally. The repository pins 3.2.5 in CI. The original learning workbook was excluded from the edit tests.

1. Generate a fresh companion and keep an unchanged copy. On separate copies, change only the indicated Assumptions cells. Keep unspecified inputs at their defaults.
2. For the recorded check, the test harness removed worksheet formula caches before opening the files. Recalculate in Excel and save. Reopen the saved values independently.
3. Run `forecast` from `scenarios/planning_model.py` on those same inputs. Compare 36 months of columns B through X and all three annual rows in columns C through K. Compare unrounded amounts before display rounding. Verify the first exhaustion month and each cumulative funding gap.

| Scenario | Change to default | Closing cash at month 36 (INR, rounded) | First exhaustion month |
| --- | --- | ---: | --- |
| Base | None | 17,556,380 | Not reached |
| Downside | None | -108,998 | 29 |
| No customers | Base B2 and B12:B14 set to 0 | -1,732,000 | 27 |
| No churn | Downside C5 set to 0 | 6,042,000 | Not reached |
| Delayed collections | Base B11 set to 1 | 15,723,509 | Not reached |
| Higher CAC | Downside C7 set to 55,000 | -5,868,998 | 13 |
| Higher fixed costs | Base B9 set to 500,000 | 6,288,380 | Not reached |
| Low opening cash | Downside C3 set to 10,000 | -5,098,998 | 1 |
| No opening cash | Base B3 set to 0 | 12,556,380 | 0 |
| Later acquisition change | Downside C14 set to 16 and C10 set to 0 | -1,077,128 | 28 |

Each version matched the model on all 8,550 comparisons across these ten cases, using absolute tolerance 0.000001 or relative tolerance 0.00000000001 for numeric outputs. The downside case needs up to INR 125,908 of additional cash under the stated assumptions. A positive final balance in the zero-opening-cash case still leaves an earlier funding shortfall.

Four additional edits exposed the original companion's missing input checks. A two-month lag, 110% churn, negative fixed expense and blank ARPU each produced numeric forecasts. With the correction, Excel displayed “Check inputs” for all affected summary results and `#N/A` in the affected monthly schedules. The Python model rejected all four. These tests verify the specified behaviors on synthetic data. They do not validate a commercial forecast or repair the original workbook.
