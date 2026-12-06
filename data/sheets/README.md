# Working data (`data/sheets/`)

Bloomberg snapshots used by `core/` and as inputs to the dated v1 builders.

| File | Role |
|---|---|
| `ETF_List.csv` | Universe, AUM, strategy notes |
| `Option_Book_Copy.csv` | Option terms + IV_MID |
| `Underlying_Market_Copy.csv` | Spots, dividend yields, valuation date |
| `Bloomberg_IV_Snapshot_2026_11_20.csv` | Frozen contract IVs + index OVDV grids |
| `holdings/<TICKER>.csv` | BQL positions; JEPI/JEPQ/BUFR/BUFD/ACYN include `INFERRED` prospectus legs |
| `vols/ovdv/`, `vols/chain/` | Cleaned surfaces / chain IVs ([vols/README](vols/README.md), [TOFETCH](vols/TOFETCH.md)) |
| `vols_v2/` | Complete OVDV + five-fund IVs — prefer for pricing ([vols_v2/README](vols_v2/README.md)) |
| `greeks_v2/` | Surface-first dollar Greeks ([METHODOLOGY](greeks_v2/METHODOLOGY.md); `scripts/build_greeks_v2.py`) |
| `scenarios_v2/` | Spot × vol tables from `examples/mm_impact_demo.ipynb` (Part B) |
| `Project10_IV_By_Underlying.xlsx` | Frozen IV workbook — do not edit; split via `scripts/export_vols_from_iv_xlsx.py` |
| `NEXT_STEPS.md` | Data / analysis readiness checklist |

Dated v1 outputs (issuer look-through, filled IVs, dollar Greeks) live under
`data/v1_holdings/`, `data/v1_market/`, `data/v1_greeks/` — not in this folder.

## Rules

1. `core/` loaders read **only** from `data/sheets/` (plus `vols_v2/` via `attach_vol_surfaces`).
2. Do not point loaders at `data/Project10_ETF_List.xlsx`.
3. Refresh BBG CSVs with `scripts/export_sheets_from_xlsx.py` (read-only on the xlsx).
4. Re-freeze the IV workbook CSV with `python scripts/export_iv_workbook_csv.py`.
5. Keep prospectus `INFERRED` rows in `holdings/` for the five funds without listed BBG options; v1 treats JEPI/JEPQ/ACYN as unresolved in its greeks baseline — sheets `greeks_v2` covers them via INFERRED + surfaces.
