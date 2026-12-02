# Vol surfaces & chain IVs (`data/sheets/vols/`)

Split from `data/sheets/Project10_IV_By_Underlying.xlsx` (**xlsx left untouched**).

```bash
python scripts/export_vols_from_iv_xlsx.py
```

| Path | Format | Role |
|---|---|---|
| `ovdv/<U>.csv` | tenor × moneyness grid | feeds `VolSurface` (`tenor_days`, `moneyness`, `iv`) |
| `chain/<U>.csv` | per-option `ivol(mid)` | book-leg IV audit / fill |
| `_ovdv_manifest.csv` | index | row counts, tenors, orphans stripped |
| `_chain_manifest.csv` | index | chain file inventory |
| `_smile_quirks.csv` | diagnostics | OTM-call wing upticks |
| `FETCH.md` | checklist | what / how to re-pull from BBG |

## Cleanups applied

1. **Format split** — OVDV grids → `ovdv/`; option-chain tabs → `chain/`.
2. **SPX/NDX pollution** — book-leg `ivol(mid)` rows pasted onto surface tabs (blank `TENOR` / `MONEYNESS`) were **stripped** from `ovdv/` and saved as `chain/SPX.csv` (21) and `chain/NDX.csv` (2).
3. Filenames use `_` for `/` (e.g. `BRK_B.csv`); column `underlying` keeps Bloomberg-style `BRK/B`.

## Current coverage (as-of 2026-11-20)

- OVDV: `SPX`, `NDX`, `RTY` — tenors `30DAY|60DAY|3MTH|6MTH|12MTH` × mny 80–120%.
- Chain: 67 equity underlyings + stripped SPX/NDX legs. Most equities are **sparse** (1–3 strikes), not a surface.

See [FETCH.md](FETCH.md) for Bloomberg re-pull checklist (incl. 1W/2W/3W and the 5 funds without BBG listed holdings).

## Successor

For pricing the five opaque funds + complete index curves used in analysis, use **`../vols_v2/`** (built by `scripts/build_vols_v2.py`). This `vols/` tree remains the cleaned Bloomberg dump.
