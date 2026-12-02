# Project data readiness — next steps

_Snapshot after `vols_v2` (2026-11-20 valuation; surfaces + five-fund IVs)._

## Done

| Piece | Status |
|-------|--------|
| Holdings / issuer look-through for buffer FoFs | In book (`INFERRED` SPY FLEX for BUFR/BUFD) |
| Autocallable ACYN worst-of index puts | In book |
| JEPI/JEPQ ELN → SPX/NDX call overlays | In book (proxy sizes) |
| Complete OVDV surfaces SPX/NDX/SPY/QQQ/RTY | `vols/` and `vols_v2/ovdv/` |
| Per-leg IV for 5 opaque funds | `vols_v2/five_funds_leg_iv.csv`; `Option_Book_Copy` IV_MID filled (122/122) |
| Smoke BSM price + $γ / $ν / $vanna | Works via `greek_engine.price_book` |

## 1. Recalc `greeks_v2` (ready now)

**Have:** full book including 5 funds with IV; market spots; multipliers.

**Do:**

```python
from core import pipeline, greek_engine
book, coverage, etfs, market = pipeline.build_from_sheets()
priced = greek_engine.price_book(book, market)
agg = greek_engine.aggregate(priced, by="fund")  # also by underlying
# write e.g. data/sheets/greeks_v2/fund_greeks.csv + leg detail
```

**Gaps / caveats before treating as final:**

- JEPI/JEPQ weeklies (7–28 DTE) use `tenor_below_grid` on 30D+ OVDV → IVs are extrapolated; refetch **1W/2W/3W** into surfaces when possible (`vols/TOFETCH.md`).
- Still using **book IV** (`use_book_iv=True` path); for sticky-delta / surface shocks prefer pricing off `vols_v2/ovdv` via `VolSurface`.
- No separate dividend / borrow term structure beyond flat inputs already in engine.
- Optional: deposit `greeks_v2/` next to `v1_greeks/` with METHODOLOGY noting surface vs book IV.

**Missing for a clean deliverable folder:** output scripts + METHODOLOGY (logic exists in `core/greek_engine.py`).

## 2. MM-perspective impact analysis (partially ready)

**Have:** signed MM inventory (book signs); $gamma / $vega / $vanna aggregates; `core/impact.py` SPX/NDX shock stub → MM $γ/$ν.

**Do next:**

- Run impact on **full book** (not just observed issuer rows) after greeks_v2.
- Attribute hedge demand by **underlying** (SPX/SPY vs NDX/QQQ vs RTY) and by **bucket** (buffer / ELN / autocall).
- Translate $γ into **index futures / ETF share hedge notionals**; $ν into **vol units** dealers need to shed.

**Still missing / weak:**

| Need | Why |
|------|-----|
| Dealer share / participation assumption | Book = fund holdings, not exchange MM open interest; need explicit “assume MM is short the fund’s overlay” framing |
| Liquidity / capacity for hedges | Not in sheets |
| Cross-gamma / basket (ACYN worst-of) | Book is proxy single-name puts, not true worst-of pricing |
| Correlation / multi-index shock for ACYN | Impact stub is SPX/NDX scalar shocks |
| Realized vs implied for buffer roll calendars | FoF look-through is static snapshot |

## 3. Shock + vol moves → γ/ν change (vanna / volga / vomma)

User intent: simulate spot shocks **and** vol shocks; see how gamma and vega change → **vanna** (∂Δ/∂σ or ∂ν/∂S), **volga/vomma** (∂ν/∂σ).

**Have today:**

- Analytical **dollar_vanna** in `greek_engine` (spot×vol cross).
- Impact stub for **spot** shocks on aggregated $γ/$ν.
- Vol surfaces for **sticky** reprice paths.

**Missing for full story:**

| Greek / experiment | Status |
|--------------------|--------|
| Analytical **volga / vomma** (∂²V/∂σ²) | **Not implemented** — no `dollar_volga` column |
| Finite-difference **spot shock** reprice → Δ($γ), Δ($ν) | Partial via `impact`; extend to full book + report |
| Finite-difference **vol shock** (±1 vol point on surface or parallel) → Δ($γ), Δ($ν) | **Not wired** |
| Combined spot+vol scenarios (crash + vol spike) | **Not wired** |
| Sticky-strike vs sticky-delta surface bump | Surfaces exist; bump API / scenario runner not built |
| Second-order report tables (fund × scenario) | Need new notebook/script under e.g. `examples/` or `data/sheets/scenarios_v2/` |

**Minimal build order:**

1. Add BSM **volga** (and optionally verify vanna) in `greek_engine`; aggregate like vega.
2. Scenario runner: spot grid × vol parallel shift; reprice book with `use_book_iv=False` + bumped `VolSurface` from `vols_v2`.
3. Output Δgamma, Δvega, and analytical vanna/volga cross-check.
4. MM narrative: after shock, how much extra futures / vol the street must absorb.

## Data still optional / external

- Short-tenor OVDV (1W–3W) for SPX/NDX — improves JEPI/JEPQ.
- Single-name / other underlyings listed in `vols/TOFETCH.md` if universe expands beyond index overlays.
- Do **not** need BBG for the five funds’ opaque wrappers if proxy surfaces remain the methodology.

## Suggested artifact layout

```
data/sheets/
  vols/           # cleaned BBG dump (reference)
  vols_v2/        # complete curves + five_funds_leg_iv  ← use this
  greeks_v2/      # TODO: fund + leg greeks, METHODOLOGY
  scenarios_v2/   # TODO: shock / volga tables
NEXT_STEPS.md     # this file
```
