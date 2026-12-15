# EdTech SaaS Financial Model

Independent financial-planning learning project for a hypothetical subscription business.

**Start with the [validated planning companion](scenarios/README.md)** and [annual scenario results](scenarios/annual_summary.csv). It connects customer and MRR roll-forwards, fully loaded acquisition expense, operating costs, collection timing, cash burn and funding gaps. The [formula audit](docs/legacy-workbook-audit.md) documents the original workbook's limitations.

The original [Excel workbook](EdTech_SaaS_Financial_Model.xlsx) is retained as a legacy learning artifact, not a validated planning forecast. Its historical default outputs and benchmark labels should not be used for decisions. The [legacy assumptions](ASSUMPTIONS.md) describe that file, not the revised companion. The original file was inspected read-only. Its formulas and cached outputs remain unchanged.

## Evidence and scope

The companion is a simplified, independently constructed model with synthetic inputs, not employer or customer financial data. The published results are scenario outputs, not actual business outcomes. See the scenario guide for exclusions and interpretation.

## Spreadsheet companion

Generate a separate formula-driven Excel workbook from the planning assumptions. See [spreadsheet companion](docs/spreadsheet-companion.md) for generation, downloadable workflow artifact and validation boundaries. Desktop Excel recalculation of the companion matched the Python model across ten valid synthetic cases. The [validation record](docs/spreadsheet-companion.md#desktop-excel-recalculation) also covers four invalid inputs.

## Reproduce

```sh
python -m pip install -r requirements-workbook.txt
python -m scenarios.planning_model
python -m unittest discover -s tests -v
python tools/audit_workbook.py EdTech_SaaS_Financial_Model.xlsx
```

The audit reads formulas and cached values without changing the workbook. The tests validate the independent model; they do not validate the original workbook's formula calculations. See [issue #1](https://github.com/shubham1502-hue/edtech-saas-financial-model/issues/1) for remaining native workbook remediation.

[License](LICENSE)
