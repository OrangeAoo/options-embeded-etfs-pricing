# Options-Embedded ETFs: Aggregate Dollar Gamma & Vega

Derivatives final project (Columbia MSFE, Fall 2026), with practitioner **Max Grinacoff (UBS)**.

> Compute aggregate dollar gamma and dollar vega for the largest option-embedded ETFs, and what that does to the equity vol environment.

📄 **Project doc:** [Derivatives – Project 10 (Google Doc)](https://docs.google.com/document/d/1XphPv-kb6I0xemkoTza6mu3xkfeFQ33LmR3KySt7UcE/edit)

---

## Data and 2026-11-20 estimated holdings book

The original Bloomberg export is in `data/sheets/`. The consolidated
[ETF holdings table](data/v1_holdings/etf_holdings_2026_11_20.csv) is rebuilt by
`python scripts/build_etf_holdings_v1.py` from those CSVs and the two frozen
issuer inputs in `data/v1_holdings/`. See the [complete source and inference
methodology](data/v1_holdings/METHODOLOGY.md) before using its 452
auditable rows. The 2026-11-20 after-expiration baseline uses only the 252
rows with `include_in_greeks=1` (`greek_phase=both`), across 15 ETFs.
Expired and unconfirmed roll legs remain in the holdings table for audit.

The [dated option market inputs](data/v1_market/option_market_inputs_2026_11_20.csv)
are rebuilt by `python scripts/build_option_market_inputs_v1.py`. The [market
input methodology](data/v1_market/METHODOLOGY.md) documents exact Bloomberg IV,
price-inverted IV, surface estimates, Treasury rates, and dividends. Its
252 rows match the active holdings one-for-one. KNG's later disclosed roll
and the 82 expiry-day legs are outside this baseline; KNG's new position at
the valuation time remains unverified.
The Bloomberg IV workbook is frozen once
to `data/sheets/Bloomberg_IV_Snapshot_2026_11_20.csv` by
`python scripts/export_iv_workbook_csv.py`; the main build reads CSV only.

```
data/sheets/
  ETF_List.csv
  Option_Book_Copy.csv
  Underlying_Market_Copy.csv
  Bloomberg_IV_Snapshot_2026_11_20.csv
  holdings/<TICKER>.csv
```

Code never reads `data/Project10_ETF_List.xlsx`. Refresh CSVs with:

```bash
python scripts/export_sheets_from_xlsx.py   # read-only from the frozen xlsx
```

For the current dated data deliverables, run:

```bash
python scripts/build_etf_holdings_v1.py
python scripts/build_option_market_inputs_v1.py
python scripts/build_dollar_greeks_v1.py
```

The last command writes [252 option-level dollar exposures](data/v1_greeks/option_dollar_exposures_2026_11_20.csv)
and [20 ETF rows plus aggregate rows](data/v1_greeks/etf_dollar_exposures_2026_11_20.csv).
It applies European Black-Scholes-Merton to every active option. ETF-side
`dollar_gamma_1pct = signed_contracts × multiplier × unit_gamma × spot² × 0.01`
is the change in dollar delta for a 1% spot move; ETF-side
`dollar_vega_1vol = signed_contracts × multiplier × unit_vega × 0.01`
is the option-value change for a one-percentage-point IV move. ETF rows
report signed net and absolute-leg gross values. `TOTAL_COVERED` sums
the 15 ETFs with active calculable options plus FNOV's zero after-expiry
book. `TOTAL_TOP20` leaves Greeks blank because ACYN, JEPI, JEPQ and KNG
cannot be fully resolved at the chosen valuation time.

## Quick start

```bash
pip install -r requirements.txt
pytest
jupyter lab examples/
```

```python
from core import pipeline, greek_engine
import numpy as np

book, coverage, etfs, market = pipeline.build_from_sheets()  # observed holdings only
priced = greek_engine.price_book(book, market)
greek_engine.aggregate(priced, by="fund")
ladder = greek_engine.spot_ladder(book, market, np.linspace(-0.1, 0.1, 21), by="bucket")
```

The `core.pipeline` example is an older observed-holdings demo. Use the dated
CSV deliverables above for Project 10 results; that demo still uses default
rate and IV assumptions and does not include inferred fund-of-funds holdings.

## Layout

```text
./
├── data/       # universe, holdings, ...
├── core/       # BS pricing, Greeks, prospectus -> holdings, SPX/NDX shocks, IV/Greeks impact
├── examples/   # demos & visualizations (universe, pipeline, shock analysis)
└── README.md   # project & pipeline overview
```

## Conventions

| Quantity | Definition |
|---|---|
| contracts | `position / multiplier` if `units == "shares"`, else `position` |
| $Gamma per 1% | contracts × m × Γ × S² × 1% |
| $Vega per vol pt | contracts × m × Vega × 1% |
| `mm_*` | street / MM side = −ETF |

