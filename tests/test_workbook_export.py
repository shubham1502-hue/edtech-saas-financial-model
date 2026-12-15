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
                    self.assertEqual(cells["N2"].find("s:f",NS).text, "C2*Assumptions!$"+("B" if name=="Base" else "C")+"$7")
                    self.assertEqual(cells["W2"].find("s:f",NS).text,"U2+V2")
                summary=ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
                cells={c.get("r"):c for c in summary.findall(".//s:c",NS)}
                self.assertEqual(float(cells["K10"].find("s:v",NS).text),29)
                self.assertGreater(float(cells["J10"].find("s:v",NS).text),125000)
