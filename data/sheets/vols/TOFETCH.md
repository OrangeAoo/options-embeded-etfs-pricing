# Bloomberg fetch notes — IV / vol surfaces

As-of target: **2026-11-20** (match `Underlying_Market_Copy` / option book).  
Source snapshot audited: `Project10_IV_By_Underlying.xlsx` → cleaned under `vols/`.

---

## 0. Five funds — holdings **inferred from prospectus**

These are **not** an IV-sheet gap; Bloomberg holdings do not expose usable listed-option books. Positions have come from **prospectus inference**, saved under `./data/sheets/holdings/`, then IV from index/ETF OVDV surfaces.

| Ticker | Bloomberg ID | Why BBG holdings fail | Pricing underlying (preliminary) |
|---|---|---|---|
| **JEPI** | JEPI US Equity | ELN sleeve — options embedded in notes, not HLDR Options | SPX |
| **JEPQ** | JEPQ US Equity | same (Nasdaq ELNs) | NDX |
| **BUFR** | BUFR US Equity | Fund-of-funds of 12 buffer ETFs — need look-through | SPY FLEX |
| **BUFD** | BUFD US Equity | Deep-buffer FoF — same | SPY FLEX |
| **ACYN** | ACYN US Equity | Autocallable barrier swaps, not listed options | SPX / NDX / RTY worst-of |

For these five: **do not** expect chain `ivol(mid)` on fund holdings. Pull **OVDV** for SPX/NDX/SPY/RTY (and short tenors below) and price inferred legs off the surface (`use_book_iv=False`).

---

## 1. What we already have (clean)

| Kind | Underlyings | Tenors | Notes |
|---|---|---|---|
| OVDV grid | SPX, NDX, RTY | 30D, 60D, 3M, 6M, 12M × 80–120% mny | Pollution stripped → `vols/ovdv/` |
| Chain IV | 67 names + SPX/NDX stripped legs | listed expiries only | Sparse; not a smile grid |

Matched chain IVs ≈ `Option_Book_Copy.IV_MID` (rounding only).

---

## 2. Details to inspect for smile quirks (do **not** discard blindly)

OVDV `%MNY_DF` points are **surface interpolations** — they have **no** single listed `PUT_CALL` / exchange expiry. Nominal 30D expiry from as-of 2026-11-20 ≈ **2026-12-20**.

### SPX 30DAY call-wing uptick (main quirk)

i.e. normally lower mny has higher IV (due to downside hedging demand); now inversed... probably bc:  

- **Upside tail or squeeze demand:** Heavy buying of far out-of-the-money (OTM) calls—or positioning for a sharp rally or short squeeze—drives up implied volatility on higher strikes. 
- **Volatility smile curvature:** A U-shaped smile lifts IV in the outer wings when the market prices fatter tails for extreme moves.
- **Uneven strike supply and hedging:** Steady call-overwriting or yield-generating supply around moderate OTM levels can keep 110 moneyness relatively subdued, while dealer delta/gamma hedging in a rising market can lift higher strikes. [1](https://www.vanquishtrader.com/volatility-skew)
- **Quote or pricing artifacts:** Wide bid-ask spreads, stale prints on deep OTM strikes, forward/dividend curve assumptions, or using illiquid deep in-the-money puts instead of OTM calls for high strikes can produce elevated IV readings

|                   |                                                                                  |
| ----------------- | -------------------------------------------------------------------------------- |
| As-of             | 2026-11-20                                                                       |
| Field pair        | `30DAY_IMPVOL_110.0%MNY_DF` → `30DAY_IMPVOL_120%MNY_DF`                          |
| IV                | **22.10% → 24.79%** (+2.69 vol pts)                                              |
| Longer SPX tenors | These seem fine: 60D / 3M / 6M / 12M are **monotone falling** into the 120% wing |

Show the OVDV 110→120 kink is **consistent with other nearby listed OTM call wings** (Dec31 / Jan, spot ≈ 6910; stripped into `chain/SPX.csv`), not an export typo:

| Expiry | DTE | Strike | Mny% | CP | IV% |
|---|---:|---:|---:|---|---:|
| 2026-12-18 | 28 | 7695–7825 | 111–113 | Call | 21.64–21.87 (flat / tiny up) |
| 2026-12-31 | 41 | 8450 / 8800 | 122 / 127 | Call | 23.11 → **26.12** |
| 2027-01-15 | 56 | 8500 / 8750 | 123 / 127 | Call | 21.27 → **22.98** |

### NDX — local bump just above ATM

Across 30D / 60D / 3M / 6M: **100% → 102.5%** IV rises ~0.6–1.3 pts, then falls through 120%. Different shape from SPX's far wing. Worth a BBG OVDV screen check; may be real short-tenor RR / sticky delta artefact.

### RTY 30DAY

Mild 110→120 uptick (25.23 → 25.61). Same family as SPX wing, smaller.

Diagnostics also in `vols/_smile_quirks.csv`.

---

## 3. Must fetch — priority list

### P0 — blank `IV_MID` on **observed** book legs (46)

Fill `Option_Book_Copy.csv` (and mirror into `vols/chain/` if useful).

**A. FLEX / yellow-key** `BBG`* **(24)** — BOXX, BALT, GPIX, GPIQ, FNOV on SPY/QQQ  
Odd strikes (e.g. 10.01, 10010.01, 1.91). On BBG: `DES` / `FLDS` → terms; try `IVOL_MID`. If blank (common), **price from SPY/QQQ OVDV** at that K,T.

**B. Listed blanks (22)**  

- HELO: `SPY US W3026C727000 Equity`  
- QYLD: `NDX US K2026A296750 Index`  
- XYLD / FTHI: SPX Nov-20 7740C / 7650C  
- ACIO: CL 97.5C, COST 1060C, GILD 165C  
- KNG (14): SWK, ECL, MDT, HRL, GD, FDS, MKC, TGT, ITW, WST, AFL, BDX, ADP, CLX, SHW Nov-20 calls

```text
# Terminal / BQL on each Option Security ID
IVOL_MID          # or BQL: ivol(mid)
```

### P1 — missing underlyings (60) — whole sheet absent

Includes `QQQ` (8 legs, all IV blank — critical for NDX-family shocks) plus most KNG/Aristocrat names:

`ABT, ADI, ADM, AFL, ALB, AMCR, AOS, APD, ATO, AXP, BDX, BEN, BF/B, BRO, CAH, CHD, CHRW, CINF, CLX, COST, CSCO, CTSH, DOV, ECL, EMR, ERIE, ES, ESS, EXPD, FAST, FDS, FRT, GD, GEV, GPC, GWW, HRL, IBM, ITW, LOW, MDT, META, MKC, MPC, MS, NDSN, NUE, O, PFE, PNR, QQQ, ROP, SHW, SJM, SPGI, SWK, SYY, TGT, TROW, WST`

Minimum: pull **chain** `ivol(mid)` **for every book** `Option Security ID` on these names. Full OVDV only if you shock single stocks.

### P2 — partial chain sheets

~66 listed legs where a `chain/<U>.csv` exists but IDs are incomplete (SPY −21, KO/WMT/CTAS/…). Re-export **full** book ID list per underlying, not a subset.

### P3 — OVDV surfaces for shock path (for impact analsis)

Engine needs grids for sticky-strike / sticky-delta. Today only SPX/NDX/RTY.

| Priority | Security | Why |
|---|---|---|
| Required | **SPY US Equity** | Largest book underlying; buffer/FLEX funds |
| Required | **QQQ US Equity** | GPIQ/BOXX + NDX family |
| Nice | Top single stocks if `other_shock ≠ 0` | else `default_vol` |

---

## 4. Shorter tenors — **1W / 2W / 3W** (for less biased short-term gamma/vega)

Current grids start at **30DAY**. Front-week ETF overlays, weekly ELN ladders (JEPI/JEPQ inference), and near-dated SPXW need better short-end interpolation; `VolSurface` is flat outside the grid, so missing 1W–3W **biases** short-dated gamma/vega.

### Add to every OVDV pull (SPX, NDX, SPY, QQQ, RTY)

| Tenor label | Typical BBG field prefix | `tenor_days` |
|---|---|---|
| **1W** | `1WEEK` or `7DAY` | 7 |
| **2W** | `2WEEK` or `14DAY` | 14 |
| **3W** | `3WEEK` or `21DAY` | 21 |
| (keep) 30D, 60D, 3M, 6M, 12M | as now | 30, 60, 91, 182, 365 |

Moneyness grid (same as now):  
`80, 90, 95, 97.5, 100, 102.5, 105, 110, 120`  
Optional wing densify: `115, 125`.

Field pattern (confirmed on current SPX/NDX export):

```text
{TENOR}_IMPVOL_{MNY}%MNY_DF
# examples
1WEEK_IMPVOL_100.0%MNY_DF
2WEEK_IMPVOL_110.0%MNY_DF
3WEEK_IMPVOL_90.0%MNY_DF
30DAY_IMPVOL_100.0%MNY_DF
```

If `1WEEK` / `2WEEK` / `3WEEK` are unavailable for an underlying, try `7DAY` / `14DAY` / `21DAY`, or build from listed expiries nearest those DTEs and convert to moneyness.

After download: append rows into `vols/ovdv/<U>.csv` (or re-run export after updating the xlsx) with `tenor_days` ∈ {7,14,21}.

---

## 5. How to pull (playbook)

### A. OVDV grid (preferred for surfaces)

Universe: `SPX Index`, `NDX Index`, `RTY Index`, `SPY US Equity`, `QQQ US Equity`.

```text
Tenors:  1WEEK, 2WEEK, 3WEEK, 30DAY, 60DAY, 3MTH, 6MTH, 12MTH
Mny %:   80 90 95 97.5 100 102.5 105 110 120
Fields:  {TENOR}_IMPVOL_{MNY}%MNY_DF
As-of:   2026-11-20 (or live — then refresh spots too)
```

Export columns: `AS_OF_DATE, SECURITY, TENOR, MONEYNESS (%), IVOL (%), FIELD`.  
**Do not** append chain `ivol(mid)` onto OVDV sheets (that caused SPX/NDX pollution).

### B. Listed option mid IV

Universe = every non-`BBG*` / non-`INFERRED*` `Option Security ID` in `Option_Book_Copy.csv`.

```text
IVOL_MID   # BQL: ivol(mid)
```

### C. FLEX / `BBG*` IDs

1. Resolve terms with `DES`.
2. `IVOL_MID` if available.
3. Else interpolate SPY/QQQ OVDV at strike & expiry.

### D. Land data in-repo

1. Patch `Option_Book_Copy.csv` `IV_MID` for the 46 blanks.
2. Drop new OVDV exports into `vols/ovdv/` (include 1W/2W/3W).
3. Optional: refresh `vols/chain/`.
4. Keep `Project10_IV_By_Underlying.xlsx` as frozen raw dump.

```bash
python scripts/export_vols_from_iv_xlsx.py   # only if the xlsx itself is replaced
```

---

## 6. Acceptance checklist

- [ ] SPX/NDX/SPY/QQQ OVDV include **1W, 2W, 3W** + existing tenors  
- [ ] No `ivol(mid)` orphans inside `vols/ovdv/*.csv`  
- [ ] QQQ chain or OVDV present; 8 QQQ book legs have IV or surface fallback  
- [ ] 46 observed blank `IV_MID` filled or explicitly surface-priced  
- [ ] JEPI / JEPQ / BUFR / BUFD / ACYN marked inferred — priced from OVDV, not HLDR Options  
- [ ] Spots / div yields as-of matches IV as-of  
