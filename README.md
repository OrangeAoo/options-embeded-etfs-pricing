# Options-Embedded ETFs: Aggregate Dollar Gamma & Vega

Derivatives final project (Columbia MSFE, Fall 2026), with practitioner **Max Grinacoff (UBS)**.

> Compute aggregate dollar gamma and dollar vega for the largest option-embedded ETFs, and what that does to the equity vol environment.

📄 **Project doc:** [Derivatives – Project 10 (Google Doc)](https://docs.google.com/document/d/1XphPv-kb6I0xemkoTza6mu3xkfeFQ33LmR3KySt7UcE/edit)

---

## Data

### Bloomberg snapshots (`data/sheets/`)

```
data/sheets/
  ETF_List.csv
  Option_Book_Copy.csv
  Underlying_Market_Copy.csv
  Bloomberg_IV_Snapshot_2026_11_20.csv
  holdings/<TICKER>.csv          # BQL; JEPI/JEPQ/BUFR/BUFD/ACYN also carry INFERRED legs
  vols/ovdv/, vols/chain/        # cleaned IV grids / chain IVs (see vols/TOFETCH.md)
  vols_v2/                       # complete surfaces + five-fund IVs (prefer for pricing)
  greeks_v2/                     # surface-first $Γ / $ν / $vanna / $volga
```

Code never reads `data/Project10_ETF_List.xlsx`. Refresh CSVs with:

```bash
python scripts/export_sheets_from_xlsx.py   # read-only from the frozen xlsx
python scripts/export_vols_from_iv_xlsx.py  # split IV workbook → vols/ (xlsx untouched)
python scripts/build_vols_v2.py            # complete surfaces + five-fund IVs
python scripts/build_greeks_v2.py          # greeks_v2 from sheets + vols_v2
```

### Dated v1 deliverables (2026-11-20)

Audited holdings / market inputs / dollar Greeks from the teammate pipeline
(tag `v1`). See methodologies for IV provenance (BBG mid, price invert, SPX
surface) and issuer look-through links:

| Path | Role |
|---|---|
| [data/v1_holdings/](data/v1_holdings/) | Consolidated option holdings + issuer disclosures ([METHODOLOGY](data/v1_holdings/METHODOLOGY.md)) |
| [data/v1_market/](data/v1_market/) | Per-leg spots, rates, dividends, IV ([METHODOLOGY](data/v1_market/METHODOLOGY.md)) |
| [data/v1_greeks/](data/v1_greeks/) | Option- and ETF-level $Γ / $ν |

```bash
python scripts/build_etf_holdings_v1.py
python scripts/build_option_market_inputs_v1.py
python scripts/build_dollar_greeks_v1.py
```

Baseline: **252** live legs across **15** ETFs (`include_in_greeks=1`). JEPI /
JEPQ / ACYN / KNG are unresolved or unverified in that baseline; for synthetic
coverage of the five hard funds use `data/sheets/holdings/` `INFERRED` rows
(from `scripts/infer_prospectus_holdings.py`).

## Quick start

```bash
pip install -r requirements.txt
pytest
jupyter lab examples/
```

```python
from core import pipeline, greek_engine
from core.data_io import attach_vol_surfaces
import numpy as np

book, coverage, etfs, market = pipeline.build_from_sheets()  # sheets holdings (incl. INFERRED)
market = attach_vol_surfaces(market, use_book_iv=False)     # vols_v2 surfaces
priced = greek_engine.price_book(book, market)
greek_engine.aggregate(priced, by="fund")
ladder = greek_engine.spot_ladder(book, market, np.linspace(-0.1, 0.1, 21), by="bucket")
```

Demo: `examples/mm_impact_demo.ipynb` — Part A MM inventory / hedges; Part B SPX/NDX + vol shocks.

## Layout

```text
./
├── data/
│   ├── sheets/     # BBG snapshots, vols/, vols_v2/, greeks_v2/, inferred holdings
│   ├── v1_holdings/
│   ├── v1_market/
│   └── v1_greeks/
├── core/           # BS pricing, Greeks, impact
├── examples/
└── README.md
```

## Conventions

| Quantity | Definition |
|---|---|
| contracts | `position / multiplier` if `units == "shares"`, else `position` |
| $Gamma per 1% | contracts × m × Γ × S² × 1% |
| $Vega per vol pt | contracts × m × Vega × 1% |
| $Vanna per vol pt | contracts × m × Vanna × S × 1% |
| $Volga per vol pt² | contracts × m × Volga × (1%)² |
| `mm_*` | street / MM side = −ETF |
