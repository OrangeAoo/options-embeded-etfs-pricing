"""Freeze the supplied Bloomberg IV workbook as one CSV (stdlib only).

The pricing-input builder reads the CSV, never this workbook. Re-run this
exporter only when replacing the original workbook with a new BBG export.
"""
from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Project10_IV_By_Underlying.xlsx"
OUTPUT = ROOT / "data" / "sheets" / "Bloomberg_IV_Snapshot_2026_11_20.csv"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
FIELDS = [
    "source_sheet", "as_of_date", "security", "tenor", "moneyness_pct",
    "expiry", "strike", "put_call", "iv_pct", "iv_date", "exercise_style",
    "underlying_security", "field",
]
SOURCE_FIELDS = [
    "AS_OF_DATE", "SECURITY", "TENOR", "MONEYNESS (%)", "EXPIRE_DT",
    "STRIKE_PX", "PUT_CALL", "IVOL (%)", "IVOL_DATE", "EXER_TYP",
    "UNDERLYING_SECURITY", "FIELD",
]


def cells(row: ET.Element) -> dict[str, str]:
    result = {}
    for cell in row:
        column = re.match(r"[A-Z]+", cell.attrib["r"]).group()
        value = cell.find("m:v", NS)
        inline = cell.find("m:is/m:t", NS)
        result[column] = (value.text or "") if value is not None else (
            (inline.text or "") if inline is not None else ""
        )
    return result


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    out = []
    with zipfile.ZipFile(SOURCE) as archive:
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        sheets = [s.attrib["name"] for s in workbook.find("m:sheets", NS)]
        for index, name in enumerate(sheets, 1):
            root = ET.fromstring(archive.read(f"xl/worksheets/sheet{index}.xml"))
            rows = root.findall(".//m:sheetData/m:row", NS)
            if not rows:
                continue
            header = cells(rows[0])
            if "IVOL (%)" not in header.values():
                raise ValueError(f"{name}: missing IVOL (%) header")
            for xml_row in rows[1:]:
                raw = cells(xml_row)
                named = {label: raw.get(col, "") for col, label in header.items()}
                item = dict(zip(FIELDS[1:], (named.get(k, "") for k in SOURCE_FIELDS)))
                item["source_sheet"] = name
                if item["iv_pct"]:
                    out.append(item)
    if len(out) != 273:
        raise ValueError(f"Expected 273 supplied Bloomberg IV rows, got {len(out)}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(out)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: {len(out)} rows, {len(sheets)} sheets")


if __name__ == "__main__":
    main()
