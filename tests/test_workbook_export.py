"""Inspect exported formulas and stored values; not native Excel recalculation."""
import json
import math
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from scenarios.build_workbook import build, COLUMNS
from scenarios.planning_model import ROOT, forecast

NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

class WorkbookTests(unittest.TestCase):
    def test_formula_and_cache_parity(self):
        assumptions = json.loads((ROOT/"scenarios/assumptions.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"model.xlsx"
            build(path, assumptions)
            with ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                for i,name in enumerate(("Base","Downside"),3):
                    sheet = ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
                    cells = {c.get("r"):c for c in sheet.findall(".//s:c",NS)}
                    for row,values in enumerate(forecast(assumptions[name]),2):
                        for col,key in enumerate(COLUMNS[1:],1):
                            cell=cells[chr(65+col)+str(row)]
                            self.assertIsNotNone(cell.find("s:f",NS))
                            self.assertTrue(math.isclose(float(cell.find("s:v",NS).text), values[key], abs_tol=1e-7))
                    col = "B" if name == "Base" else "C"
                    guard = f'IF(Assumptions!${col}$16="OK",'
                    for address, expression in {
                        "N2": f"C2*Assumptions!${col}$7",
                        "W2": "U2+V2",
                        "Q37": f"IF(Assumptions!${col}$11=0,L37,R37)",
                    }.items():
                        self.assertEqual(cells[address].find("s:f", NS).text,
                                         guard + expression + ",NA())")
                summary=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
                cells={c.get("r"):c for c in summary.findall(".//s:c",NS)}
                self.assertEqual(float(cells["K10"].find("s:v",NS).text),29)
                self.assertGreater(float(cells["J10"].find("s:v",NS).text),125000)

    def test_each_case_rejects_unsupported_inputs(self):
        defaults = json.loads((ROOT/"scenarios/assumptions.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"model.xlsx"
            build(path, defaults)
            with ZipFile(path) as z:
                inputs = ET.fromstring(z.read("xl/worksheets/sheet2.xml"))
                rules = {r.get("sqref"): r for r in inputs.findall(".//s:dataValidation", NS)}
                self.assertEqual(rules["B11:C11"].get("type"), "whole")
                self.assertEqual(rules["B11:C11"].find("s:formula1", NS).text, "0")
                self.assertEqual(rules["B11:C11"].find("s:formula2", NS).text, "1")
                summary = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
                for col, start in (("B", 5), ("C", 8)):
                    status = inputs.find(f".//s:c[@r='{col}16']/s:f", NS).text
                    for check in (f"COUNT({col}2:{col}14)=13", f"MIN({col}2:{col}14)>=0",
                                  f"{col}5<=1", f"{col}8<=1", f"OR({col}11=0,{col}11=1)"):
                        self.assertIn(check, status)
                    for year in range(start, start + 3):
                        for field in "CDEFGHIJK":
                            cell = summary.find(f".//s:c[@r='{field}{year}']/s:f", NS)
                            self.assertTrue(cell.text.startswith(f'IF(Assumptions!${col}$16="OK",'))
                            self.assertTrue(cell.text.endswith(',"Check inputs")'))

    def test_invalid_model_inputs(self):
        a = json.loads((ROOT/"scenarios/assumptions.json").read_text())["Base"]
        for key, bad in (("collection_lag_months", 2), ("collection_lag_months", 0.5),
                         ("monthly_churn", 1.1), ("fixed_opex_monthly", -1),
                         ("arpu", None), ("cac", True), ("cogs_rate", float("nan")),
                         ("new_customers_per_month_by_year", [1, None, 3])):
            with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                forecast({**a, key: bad})
