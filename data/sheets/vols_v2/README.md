# vols_v2 — complete surfaces + five-fund IVs

Built by `scripts/build_vols_v2.py` from:

1. **Complete OVDV curves** copied from `data/sheets/vols/ovdv/` (SPX, NDX, SPY, QQQ, RTY) — same tenor × moneyness grids as v1 / Bloomberg snapshot.
2. **Five opaque funds** (`JEPI`, `JEPQ`, `BUFR`, `BUFD`, `ACYN`): per-leg IVs interpolated off those surfaces (log-moneyness × total-variance), written to `five_funds_leg_iv.csv` and patched into `Option_Book_Copy.csv` for `INFERRED*` rows.

## Layout

```
vols_v2/
  ovdv/{SPX,NDX,SPY,QQQ,RTY}.csv   # complete vol surfaces
  five_funds_leg_iv.csv            # 122 inferred legs + IV method flags
  README.md
```

## Methods (aligned with v1)

| Fund | Underlying | Surface |
|------|------------|---------|
| JEPI | SPX | SPX OVDV |
| JEPQ | NDX | NDX OVDV |
| BUFR / BUFD | SPY | SPY OVDV |
| ACYN | SPX / NDX / RTY (worst-of legs) | matching index OVDV |

Extrapolation flags in `iv_boundary` (e.g. `tenor_below_grid` for JEPI/JEPQ weeklies vs 30D min tenor).

## Rebuild

```bash
python scripts/build_vols_v2.py
```

Does **not** replace `vols/` (kept as cleaned BBG dump). Use `vols_v2` for pricing + next-step analysis.
