# Project data readiness — next steps

_Snapshot after `greeks_v2` + MM / shock-vol demos (2026-11-20 valuation)._

## Done

| Piece | Status |
|-------|--------|
| Holdings / issuer look-through for buffer FoFs | In book (`INFERRED` SPY FLEX for BUFR/BUFD) |
| Autocallable ACYN worst-of index puts | In book (proxy single-index puts) |
| JEPI/JEPQ ELN → SPX/NDX call overlays | In book (proxy sizes) |
| Complete OVDV surfaces SPX/NDX/SPY/QQQ/RTY | `vols/` and `vols_v2/ovdv/` |
| Per-leg IV for 5 opaque funds | `vols_v2/five_funds_leg_iv.csv`; `Option_Book_Copy` IV_MID filled (122/122) |
| Smoke BSM price + $γ / $ν / $vanna / $volga | `greek_engine.price_book` |
| **`greeks_v2`** | `data/sheets/greeks_v2/` + [METHODOLOGY](greeks_v2/METHODOLOGY.md); `scripts/build_greeks_v2.py` |
| **MM impact + shocks demo** | `examples/mm_impact_demo.ipynb` — Part A inventory/hedges; Part B SPX/NDX + vol shocks → `scenarios_v2/` |

## 1. `greeks_v2` — done (rebuild anytime)

```bash
python scripts/build_greeks_v2.py
```

Surface-first (`use_book_iv=False` + `vols_v2/ovdv`). Book IV / `default_vol` fill gaps.

**Still optional:**

- JEPI/JEPQ weeklies (7–28 DTE) use `tenor_below_grid` on 30D+ OVDV → refetch **1W/2W/3W** when possible (`vols/TOFETCH.md`).
- No dividend / borrow term structure beyond flat sheet yields.

## 2. MM-perspective impact — demo ready; data gaps remain

**Have now:** full-book sticky-delta ladders; `impact.hedge_notionals` (ES/NQ/SPY/QQQ/shares); explicit MM-short-overlay framing; `mode="correlated"` for ACYN-style multi-index moves.

**Still missing / weak:**

| Need | Why |
|------|-----|
| Liquidity / capacity for hedges | Need `oi_adv.csv` for `liquidity_normalize` |
| True worst-of ACYN pricer | Book remains parallel single-index puts |
| Realized vs implied for buffer roll calendars | FoF look-through is static snapshot |
| Dealer participation share ≠ 100% | Framing is upper-bound inventory |

## 3. Shock + vol (vanna / volga) — demo ready

**Have now:** analytical `dollar_volga_1vol`; `spot_vol_scenarios` spot × parallel-vol grid; FD cross-check under sticky-strike; notebook writes `scenarios_v2/`.

**Still optional:**

| Item | Note |
|------|------|
| Sticky-strike vs sticky-delta bump API on `VolSurface` | Grid uses parallel `vol_shift` + mode flag; no local smile morph yet |
| Full-book (all single names) scenario CSV | Demo grids index overlays for speed / surface consistency |

## Data still optional / external

- Short-tenor OVDV (1W–3W) for SPX/NDX — improves JEPI/JEPQ.
- Single-name / other underlyings in `vols/TOFETCH.md` if universe expands beyond index overlays.
- Do **not** need BBG for the five funds’ opaque wrappers if proxy surfaces remain the methodology.

## Artifact layout

```
data/sheets/
  vols/           # cleaned BBG dump (reference)
  vols_v2/        # complete curves + five_funds_leg_iv
  greeks_v2/      # fund + leg greeks, METHODOLOGY
  scenarios_v2/   # written by examples/mm_impact_demo.ipynb (Part B)
NEXT_STEPS.md
examples/
  mm_impact_demo.ipynb   # inventory (A) + shocks (B)
```
