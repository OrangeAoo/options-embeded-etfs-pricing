#!/usr/bin/env python3
"""Build vols_v2: index surfaces from the v1 IV freeze + IVs for the five hard funds.

Sources
-------
* data/sheets/Bloomberg_IV_Snapshot_2026_11_20.csv  — SPX/NDX/RTY OVDV grids (same as v1)
* data/sheets/Underlying_Market_Copy.csv            — spots / div yields
* data/v1_market/treasury_curve_2026_11_20.csv      — rates (for provenance only)
* data/sheets/holdings/{JEPI,JEPQ,BUFR,BUFD,ACYN}.csv + Option_Book_Copy.csv
  — prospectus INFERRED legs on main

Method (matches build_option_market_inputs_v1 surface path)
----------------------------------------------------------
* SPY IV uses the SPX moneyness × tenor grid (related-index proxy).
* QQQ IV would use NDX (not needed for the five-fund INFERRED book).
* Per-leg IV: interpolate in log-moneyness, then in total variance IV²·T across tenors.
* Flat outside the grid (nearest boundary), same as v1.

Writes
------
data/sheets/vols_v2/
  ovdv/{SPX,NDX,RTY,SPY,QQQ}.csv
  five_funds_leg_iv.csv
  README.md
Also patches Option_Book_Copy.csv IV_MID for INFERRED option IDs.
"""
from __future__ import annotations

import math
import shutil
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SHEETS = ROOT / "data" / "sheets"
OUT = SHEETS / "vols_v2"
OVDV_OUT = OUT / "ovdv"
IV_SNAP = SHEETS / "Bloomberg_IV_Snapshot_2026_11_20.csv"
MARKET = SHEETS / "Underlying_Market_Copy.csv"
BOOK = SHEETS / "Option_Book_Copy.csv"
HOLDINGS = SHEETS / "holdings"
VALUATION = date(2026, 11, 20)
FIVE = ("JEPI", "JEPQ", "BUFR", "BUFD", "ACYN")
TENOR_DAYS = {"30DAY": 30, "60DAY": 60, "3MTH": 91, "6MTH": 182, "12MTH": 365}
PROXY = {"SPY": "SPX", "QQQ": "NDX"}


def normalize(name: str) -> str:
    name = str(name).strip()
    name = name.removesuffix(" Equity").removesuffix(" US").removesuffix(" Index")
    if name in ("BF/B", "BFB", "BRK_B"):
        return "BRK/B" if name != "BFB" else "BFB"
    return name


def parse_expiry(value: str) -> date:
    value = str(value).strip()
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return datetime.strptime(value, "%m/%d/%Y").date()


def load_spots() -> dict[str, float]:
    raw = pd.read_csv(MARKET)
    spots = {}
    for _, row in raw.iterrows():
        u = normalize(row["Underlying"])
        spot = pd.to_numeric(row.get("PX_LAST (BDH)"), errors="coerce")
        if u and pd.notna(spot):
            spots[u] = float(spot)
    return spots


def load_surfaces(iv: pd.DataFrame) -> dict[str, dict[int, list[tuple[float, float]]]]:
    surfaces: dict[str, dict[int, list[tuple[float, float]]]] = defaultdict(lambda: defaultdict(list))
    grid = iv[iv["tenor"].notna() & iv["moneyness_pct"].notna()].copy()
    for _, r in grid.iterrows():
        und = normalize(r["source_sheet"])
        tenor = TENOR_DAYS.get(str(r["tenor"]).strip())
        mny = float(r["moneyness_pct"]) / 100.0
        iv_dec = float(r["iv_pct"]) / 100.0
        if tenor is None or iv_dec <= 0:
            continue
        surfaces[und][tenor].append((mny, iv_dec))
    for und in list(surfaces):
        for tenor in list(surfaces[und]):
            smile = sorted(surfaces[und][tenor], key=lambda x: x[0])
            # unique moneyness (last wins)
            by_m = {m: v for m, v in smile}
            surfaces[und][tenor] = sorted(by_m.items())
    if not {"SPX", "NDX"} <= set(surfaces):
        raise ValueError(f"Need SPX/NDX surfaces, got {sorted(surfaces)}")
    return surfaces


def interp_1d(x: float, points: list[tuple[float, float]]) -> tuple[float, str]:
    points = sorted(points)
    if x <= points[0][0]:
        return points[0][1], "below_grid" if x < points[0][0] else "on_grid"
    if x >= points[-1][0]:
        return points[-1][1], "above_grid" if x > points[-1][0] else "on_grid"
    for (a, v0), (b, v1) in zip(points, points[1:]):
        if a <= x <= b:
            if a == b:
                return v0, "on_grid"
            return v0 + (v1 - v0) * (x - a) / (b - a), "inside_grid"
    raise AssertionError(x)


def surface_iv(
    underlying: str,
    strike: float,
    spot: float,
    dte: int,
    surfaces: dict[str, dict[int, list[tuple[float, float]]]],
) -> tuple[float, str, str]:
    benchmark = PROXY.get(underlying, underlying)
    if benchmark not in surfaces:
        raise KeyError(benchmark)
    grid = surfaces[benchmark]
    log_m = math.log(strike / spot)
    at_tenor = []
    boundaries = []
    for tenor, smile in sorted(grid.items()):
        value, boundary = interp_1d(log_m, [(math.log(m), v) for m, v in smile])
        at_tenor.append((tenor, value))
        boundaries.append(boundary)
    if dte <= at_tenor[0][0]:
        return at_tenor[0][1], benchmark, "tenor_below_grid;" + boundaries[0]
    if dte >= at_tenor[-1][0]:
        return at_tenor[-1][1], benchmark, "tenor_above_grid;" + boundaries[-1]
    for i in range(len(at_tenor) - 1):
        t0, v0 = at_tenor[i]
        t1, v1 = at_tenor[i + 1]
        if t0 <= dte <= t1:
            total0, total1 = v0 * v0 * t0, v1 * v1 * t1
            total = total0 + (total1 - total0) * (dte - t0) / (t1 - t0)
            iv = math.sqrt(max(total / dte, 1e-12))
            return iv, benchmark, "tenor_inside_grid;" + boundaries[i] + ";" + boundaries[i + 1]
    raise AssertionError(dte)


def write_ovdv(surfaces: dict[str, dict[int, list[tuple[float, float]]]]) -> None:
    if OVDV_OUT.exists():
        shutil.rmtree(OVDV_OUT)
    OVDV_OUT.mkdir(parents=True)

    # Materialize ETF proxies as full grids for VolSurface.from_frame consumers.
    export = {
        "SPX": ("SPX", "index"),
        "NDX": ("NDX", "index"),
        "RTY": ("RTY", "index"),
        "SPY": ("SPX", "proxy_from_SPX"),
        "QQQ": ("NDX", "proxy_from_NDX"),
    }
    tenor_label = {v: k for k, v in TENOR_DAYS.items()}
    for name, (src, kind) in export.items():
        if src not in surfaces:
            continue
        rows = []
        for tenor_days, smile in sorted(surfaces[src].items()):
            for mny, iv in smile:
                rows.append({
                    "as_of_date": VALUATION.isoformat(),
                    "underlying": name,
                    "source_surface": src,
                    "surface_kind": kind,
                    "tenor": tenor_label.get(tenor_days, str(tenor_days)),
                    "tenor_days": tenor_days,
                    "moneyness": mny,
                    "moneyness_pct": round(mny * 100, 4),
                    "iv": iv,
                    "iv_pct": round(iv * 100, 6),
                    "field": f"{tenor_label.get(tenor_days, tenor_days)}_IMPVOL_{mny*100:g}%MNY_DF",
                })
        pd.DataFrame(rows).to_csv(OVDV_OUT / f"{name}.csv", index=False)


def collect_inferred_legs() -> pd.DataFrame:
    book = pd.read_csv(BOOK)
    book["ETF_Ticker"] = book["ETF_Ticker"].ffill()
    book["opt_id"] = book["Option Security ID"].astype(str).str.strip()
    inferred_book = book[book["opt_id"].str.contains("INFERRED", case=False, na=False)].copy()
    inferred_book = inferred_book[inferred_book["ETF_Ticker"].isin(FIVE)]

    rows = []
    for fund in FIVE:
        hold = pd.read_csv(HOLDINGS / f"{fund}.csv")
        hold_ids = set(
            hold.loc[
                hold["ID"].astype(str).str.contains("INFERRED", case=False, na=False),
                "ID",
            ].astype(str).str.strip()
        )
        sub = inferred_book[inferred_book["ETF_Ticker"] == fund].copy()
        # keep only IDs that still exist in holdings
        sub = sub[sub["opt_id"].isin(hold_ids)]
        pos = hold.set_index(hold["ID"].astype(str).str.strip())["id().position.POSITION"]
        for _, r in sub.iterrows():
            expiry = parse_expiry(r["Expiry"])
            rows.append({
                "etf_ticker": fund,
                "option_id": r["opt_id"],
                "underlying": normalize(r["Underlying"]),
                "put_call": str(r["Call / Put"]).upper()[0],
                "strike": float(r["Strike"]),
                "expiration": expiry.isoformat(),
                "days_to_expiry": (expiry - VALUATION).days,
                "multiplier": float(r["Contract Size"]) if pd.notna(r["Contract Size"]) else 100.0,
                "signed_contracts": float(pos.get(r["opt_id"], float("nan"))),
                "book_iv_mid_before": pd.to_numeric(r["IV_MID"], errors="coerce"),
            })
    return pd.DataFrame(rows)


def main() -> None:
    if not IV_SNAP.exists():
        raise FileNotFoundError(IV_SNAP)
    iv = pd.read_csv(IV_SNAP)
    surfaces = load_surfaces(iv)
    spots = load_spots()
    OUT.mkdir(parents=True, exist_ok=True)
    write_ovdv(surfaces)

    legs = collect_inferred_legs()
    if legs.empty:
        raise ValueError("No INFERRED legs found for the five funds")

    filled = []
    for _, leg in legs.iterrows():
        u = leg["underlying"]
        spot = spots.get(u)
        if spot is None:
            raise ValueError(f"No spot for {u}")
        dte = int(leg["days_to_expiry"])
        if dte <= 0:
            iv_dec, bench, boundary = float("nan"), "", "expired"
            method = "expired_skip"
        else:
            iv_dec, bench, boundary = surface_iv(u, float(leg["strike"]), spot, dte, surfaces)
            method = f"{bench}_index_surface_logm_total_variance"
            if u in PROXY:
                method = f"{bench}_proxy_for_{u}_" + method
        filled.append({
            **leg.to_dict(),
            "valuation_date": VALUATION.isoformat(),
            "spot_usd": spot,
            "moneyness": float(leg["strike"]) / spot,
            "iv_decimal": None if math.isnan(iv_dec) else round(iv_dec, 8),
            "iv_pct": None if math.isnan(iv_dec) else round(iv_dec * 100, 6),
            "iv_method": method,
            "iv_boundary": boundary,
            "iv_source": "data/sheets/Bloomberg_IV_Snapshot_2026_11_20.csv",
            "surface_benchmark": bench,
        })
    out_legs = pd.DataFrame(filled)
    out_legs.to_csv(OUT / "five_funds_leg_iv.csv", index=False)

    # Patch Option_Book_Copy IV_MID for these INFERRED IDs.
    book = pd.read_csv(BOOK)
    id_col = "Option Security ID"
    iv_map = {
        r.option_id: r.iv_pct
        for r in out_legs.itertuples()
        if r.iv_pct is not None and pd.notna(r.iv_pct)
    }
    before_blank = book.loc[book[id_col].astype(str).isin(iv_map), "IV_MID"].isna().sum()
    book.loc[book[id_col].astype(str).map(iv_map).notna(), "IV_MID"] = (
        book[id_col].astype(str).map(iv_map)
    )
    book.to_csv(BOOK, index=False)

    (OUT / "README.md").write_text(
        f"""# vols_v2 — surfaces + five-fund IVs (as-of {VALUATION.isoformat()})

Built by `scripts/build_vols_v2.py` from the **v1** Bloomberg IV freeze, using the
same log-moneyness / total-variance interpolation as
`scripts/build_option_market_inputs_v1.py`.

## Contents

| Path | Role |
|---|---|
| `ovdv/SPX.csv`, `NDX.csv`, `RTY.csv` | Index OVDV grids from the v1 snapshot |
| `ovdv/SPY.csv` | **Proxy** copy of SPX grid (related-index) |
| `ovdv/QQQ.csv` | **Proxy** copy of NDX grid |
| `five_funds_leg_iv.csv` | Per-leg IV for JEPI / JEPQ / BUFR / BUFD / ACYN `INFERRED` options |

## Five-fund coverage

- JEPI → SPX surface
- JEPQ → NDX surface
- BUFR / BUFD → SPY strikes priced on **SPX proxy** surface
- ACYN → SPX / NDX barrier puts on respective surfaces

`Option_Book_Copy.csv` `IV_MID` was updated for these INFERRED IDs ({before_blank} previously blank among patched rows).

## Still missing vs ideal

- No **1W / 2W / 3W** tenors on the grids (v1 freeze starts at 30D)
- SPY/QQQ are **proxies**, not native ETF OVDV pulls
- v1 issuer look-through BUFR/BUFD legs (in `data/v1_holdings`) are a parallel book; this file prices the **main** synthetic `INFERRED` ladder in `data/sheets/holdings/`
""",
        encoding="utf-8",
    )

    n_ok = out_legs["iv_decimal"].notna().sum()
    print(f"vols_v2 → {OUT}")
    print(f"ovdv underlyings: {sorted(p.stem for p in OVDV_OUT.glob('*.csv'))}")
    print(f"five-fund legs: {len(out_legs)} with IV: {n_ok}")
    print(out_legs.groupby("etf_ticker")["iv_pct"].agg(["count", "mean", "min", "max"]).round(3).to_string())
    print(f"patched Option_Book_Copy INFERRED IVs: {len(iv_map)}")


if __name__ == "__main__":
    main()
