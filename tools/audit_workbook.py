"""Read-only OOXML workbook inspection. Does not calculate or modify cells."""
import argparse
import json
import posixpath
import re
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
EXPECTED = {"Dashboard", "Assumptions", "Revenue", "UnitEconomics", "PnL", "Burn & Runway"}


def inspect(path):
    with ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.attrib["Id"]: r.attrib["Target"] for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = ["".join(t.text or "" for t in si.findall(".//s:t", NS))
                      for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", NS)]
        sheets = []
        for sheet in wb.findall("s:sheets/s:sheet", NS):
            name = sheet.attrib["name"]
            target = rels[sheet.attrib[REL]]
            target = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl", target))
            root = ET.fromstring(z.read(target))
            rows = []
            formulas = errors = missing = 0
            for row in root.findall(".//s:sheetData/s:row", NS):
                cells = []
                for c in row.findall("s:c", NS):
                    v, f = c.find("s:v", NS), c.find("s:f", NS)
                    val = v.text if v is not None else None
                    if c.get("t") == "s" and val is not None:
                        val = shared[int(val)]
                    elif c.get("t") == "inlineStr":
                        val = "".join(t.text or "" for t in c.findall(".//s:t", NS))
                    if c.get("t") == "e":
                        errors += 1
                    if f is not None:
                        formulas += 1
                        missing += val is None or val == ""
                    if val is not None or f is not None:
                        cells.append({"cell": c.get("r"), "value": val, "formula": f.text if f is not None else None, "formula_attributes": f.attrib if f is not None else None})
                if cells:
                    rows.append(cells)
            sheets.append({"name": name, "formula_count": formulas, "missing_formula_caches": missing, "cached_errors": errors, "rows": rows})
        return {"sheets": sheets, "external_links": [n for n in z.namelist() if n.startswith("xl/externalLinks/") and n.endswith(".xml")]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workbook", type=Path)
    p.add_argument("--json", type=Path)
    args = p.parse_args()
    report = inspect(args.workbook)
    if args.json:
        args.json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Read-only inspection; cached values are not independent recalculation.")
    for s in report["sheets"]:
        print(f"\nSHEET {s['name']}: formulas={s['formula_count']}; missing_caches={s['missing_formula_caches']}; cached_errors={s['cached_errors']}")
        # Include first and last periods plus representative formulas across each row.
        for row in s["rows"]:
            selected = row if len(row) <= 8 else row[:6] + row[-2:]
            print(" | ".join(f"{c['cell']}:{c['value'] if c['value'] is not None else ''}" + (f" [={c['formula']}]" if c["formula"] is not None else "") for c in selected))
    print("External link parts:", len(report["external_links"]))
    names = {s["name"] for s in report["sheets"]}
    if names != EXPECTED:
        print("Workbook sheet names differ from documented names:", sorted(names))


if __name__ == "__main__":
    main()
