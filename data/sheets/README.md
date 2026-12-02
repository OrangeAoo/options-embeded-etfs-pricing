# Working data (`data/sheets/`)

This folder stores the original Bloomberg CSV snapshots. The dated V1
holdings and market-input pipelines additionally read the frozen issuer and
Treasury CSVs in `data/v1_holdings/` and `data/v1_market/`.

| File | Role |
|---|---|
| `ETF_List.csv` | Universe, AUM, strategy notes |
| `Option_Book_Copy.csv` | Option terms + IV_MID |
| `Underlying_Market_Copy.csv` | Spots, dividend yields, valuation date |
| `Bloomberg_IV_Snapshot_2026_11_20.csv` | Frozen per-contract IV and index IV surfaces from the supplied Bloomberg workbook |
| `holdings/<TICKER>.csv` | BQL positions per fund |

## Rules

1. The older `core/` demo reads from this folder; the dated V1 scripts also read their documented supplemental CSVs.
2. Do not point loaders at `data/Project10_ETF_List.xlsx`.
3. To refresh from Bloomberg, re-export into these CSVs (`scripts/export_sheets_from_xlsx.py` is read-only on the xlsx).
4. To re-freeze the supplied IV workbook, run `python scripts/export_iv_workbook_csv.py`. Routine reconstruction reads the resulting CSV.
