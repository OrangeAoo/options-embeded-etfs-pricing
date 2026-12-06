# greeks_v2 — methodology

Valuation date: **2026-11-20**. Rebuild:

```bash
python scripts/build_greeks_v2.py
```

## Inputs

| Input | Role |
|-------|------|
| `pipeline.build_from_sheets()` | Full option book from `Option_Book_Copy` + `holdings/` (incl. `INFERRED` legs for JEPI / JEPQ / BUFR / BUFD / ACYN) |
| `Underlying_Market_Copy.csv` | Spots, dividend yields |
| `vols_v2/ovdv/` | SPX / NDX / SPY / QQQ / RTY moneyness × tenor surfaces |
| Flat rate `4%` | Same as engine default (no full discount curve yet) |

## Pricing

- Model: European Black–Scholes–Merton.
- **Surface-first IV:** `use_book_iv=False`. Legs with a matching OVDV surface take interpolated IV (log-moneyness, total-variance tenor interp — see `core/vol_surface.py`).
- Fallback: book `IV_MID` when no surface; else `default_vol` (20%) for remaining single-name gaps.
- Baseline tables use `vol_mode=sticky_strike`. Shock notebooks flip to `sticky_delta`.

## Dollar Greek conventions (ETF side)

| Column | Definition |
|--------|------------|
| `dollar_delta` | contracts × m × Δ × S |
| `dollar_gamma_1pct` | contracts × m × Γ × S² × 0.01 |
| `dollar_vega_1vol` | contracts × m × Vega × 0.01 |
| `dollar_theta_1d` | contracts × m × Θ_per_day |
| `dollar_vanna_1vol` | contracts × m × Vanna × S × 0.01 |
| `dollar_volga_1vol` | contracts × m × Volga × 0.01² (Volga = Vega × d1 × d2 / σ) |

`mm_*` columns are the street / MM side: **−ETF**. Framing: assume dealers are short the fund overlay (upper bound on hedge flow; book ≠ exchange OI).

## Outputs

| File | Content |
|------|---------|
| `leg_greeks.csv` | Per-leg BSM + dollar Greeks |
| `fund_greeks.csv` | Sum by fund |
| `underlying_greeks.csv` | Sum by underlying |
| `bucket_greeks.csv` | Sum by strategy bucket |

## Caveats

- JEPI / JEPQ weeklies (7–28 DTE) sit below the 30D OVDV grid (`tenor_below_grid`); short-tenor OVDV is optional (`vols/TOFETCH.md`).
- ACYN is separate SPX/NDX puts, not a true worst-of basket — see `core/impact.acyN_basket_note()`.
- No dividend / borrow term structure beyond flat yields in the market sheet.
- v1 `data/v1_greeks/` remains the audited teammate baseline (opaque funds excluded there).
