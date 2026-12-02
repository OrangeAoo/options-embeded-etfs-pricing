# Project memory (Claude / Cursor)

## Data

### `data/sheets/` (runtime for `core/`)

- `ETF_List.csv`, `Option_Book_Copy.csv`, `Underlying_Market_Copy.csv`
- `holdings/<TICKER>.csv` — BQL; **JEPI / JEPQ / BUFR / BUFD / ACYN** also have prospectus `INFERRED` option rows
- `vols/ovdv/`, `vols/chain/` — cleaned IV from `Project10_IV_By_Underlying.xlsx`
- `Bloomberg_IV_Snapshot_2026_11_20.csv` — flat freeze of the IV workbook
- Loaders: `core/data_io.py`, entry `pipeline.build_from_sheets()`
- Do **not** read/write `data/Project10_ETF_List.xlsx` from code

### Dated v1 deliverables (`data/v1_*`, tag `v1`)

- `v1_holdings/` — consolidated 2026-11-20 option book + issuer disclosures / METHODOLOGY
- `v1_market/` — per-leg IV (BBG / price-invert / SPX surface), rates, dividends
- `v1_greeks/` — option + ETF dollar gamma/vega
- Rebuild: `scripts/build_etf_holdings_v1.py` → `build_option_market_inputs_v1.py` → `build_dollar_greeks_v1.py`
- v1 baseline leaves JEPI/JEPQ/ACYN/KNG without live Greeks; use sheets `INFERRED` for synthetic coverage of the five hard funds

## Stack

- A = observed (+ inferred) sheets data (`data_io`, `pipeline`)
- C = prospectus inference (`infer_holdings`, `scripts/infer_prospectus_holdings.py`)
- B = Greeks / BSM (`greek_engine`, `vol_surface`)
- D = impact stub (`impact`) — SPX/NDX shock → MM $gamma / $vega
- Demos: `examples/pipeline_demo.ipynb`, `examples/universe_overview.ipynb`
