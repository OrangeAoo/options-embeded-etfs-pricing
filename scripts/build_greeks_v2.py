#!/usr/bin/env python3
"""Build data/sheets/greeks_v2 from the full sheets book + vols_v2 surfaces.

Prefer surface IV (use_book_iv=False): sticky-delta / spot shocks stay consistent
with vols_v2/ovdv. Book IV fills gaps when no surface exists (single-name covers).
Missing both → market.default_vol.

Run from any directory:
    python scripts/build_greeks_v2.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "sheets" / "greeks_v2"
LEG_OUT = OUT / "leg_greeks.csv"
FUND_OUT = OUT / "fund_greeks.csv"
UNDER_OUT = OUT / "underlying_greeks.csv"
BUCKET_OUT = OUT / "bucket_greeks.csv"


def main() -> None:
    import sys

    sys.path.insert(0, str(ROOT))
    from core import aggregate, pipeline, price_book
    from core.data_io import attach_vol_surfaces

    book, coverage, etfs, market = pipeline.build_from_sheets()
    market = attach_vol_surfaces(market, use_book_iv=False, vol_mode="sticky_strike")
    priced = price_book(book, market)

    # Provenance columns for the deliverable tables.
    aum = dict(zip(etfs["fund"], etfs["aum_usd"]))
    priced = priced.copy()
    priced["aum_usd"] = priced["fund"].map(aum)
    priced["iv_source"] = priced.apply(
        lambda r: (
            "vols_v2_surface"
            if r["underlying"] in market.surfaces
            else ("book_iv" if pd.notna(r.get("iv")) else "default_vol")
        ),
        axis=1,
    )
    priced["valuation_date"] = market.valuation_date.isoformat()
    priced["model"] = "European_Black_Scholes_Merton"
    priced["vol_mode"] = market.vol_mode
    priced["use_book_iv"] = market.use_book_iv

    dollar_cols = [
        "dollar_delta",
        "dollar_gamma_1pct",
        "dollar_vega_1vol",
        "dollar_theta_1d",
        "dollar_vanna_1vol",
        "dollar_volga_1vol",
    ]
    mm_cols = [f"mm_{c}" for c in dollar_cols]

    leg_cols = [
        "valuation_date", "fund", "ticker", "holding_id", "bucket", "source",
        "underlying", "expiry", "cp", "strike", "position", "contracts",
        "multiplier", "spot", "T", "dte", "iv", "iv_used", "iv_source",
        "moneyness", "price", "delta", "gamma", "vega", "theta", "vanna", "volga",
        "notional", *dollar_cols, *mm_cols, "aum_usd", "model", "vol_mode",
        "use_book_iv",
    ]
    leg = priced[[c for c in leg_cols if c in priced.columns]].copy()

    fund = aggregate(priced, by="fund").reset_index()
    fund["aum_usd"] = fund["fund"].map(aum)
    fund["valuation_date"] = market.valuation_date.isoformat()
    fund = fund.merge(
        coverage[["fund", "status", "n_legs", "bucket"]].rename(
            columns={"n_legs": "coverage_n_legs"}
        ),
        on="fund",
        how="left",
    )
    source_counts = (
        priced.groupby(["fund", "source"]).size().unstack(fill_value=0).rename(
            columns={"observed": "observed_legs", "inferred": "inferred_legs"}
        )
    )
    for col in ("observed_legs", "inferred_legs"):
        if col not in source_counts.columns:
            source_counts[col] = 0
    fund = fund.merge(source_counts[["observed_legs", "inferred_legs"]], on="fund", how="left")
    fund[["observed_legs", "inferred_legs"]] = fund[["observed_legs", "inferred_legs"]].fillna(0).astype(int)
    fund["scope_note"] = (
        "Surface-first BSM; street mm_* = -ETF. "
        "JEPI/JEPQ <30D use tenor_below_grid on vols_v2 until 1W–3W OVDV lands."
    )

    under = aggregate(priced, by="underlying").reset_index()
    under["valuation_date"] = market.valuation_date.isoformat()

    bucket = aggregate(priced, by="bucket").reset_index()
    bucket["valuation_date"] = market.valuation_date.isoformat()

    OUT.mkdir(parents=True, exist_ok=True)
    leg.to_csv(LEG_OUT, index=False)
    fund.to_csv(FUND_OUT, index=False)
    under.to_csv(UNDER_OUT, index=False)
    bucket.to_csv(BUCKET_OUT, index=False)

    print(f"Wrote {LEG_OUT.relative_to(ROOT)} ({len(leg)} legs)")
    print(f"Wrote {FUND_OUT.relative_to(ROOT)} ({len(fund)} funds)")
    print(f"Wrote {UNDER_OUT.relative_to(ROOT)} ({len(under)} underlyings)")
    print(f"Wrote {BUCKET_OUT.relative_to(ROOT)} ({len(bucket)} buckets)")
    print(
        "MM $gamma 1% total:",
        f"{priced['mm_dollar_gamma_1pct'].sum():,.0f}",
        "| MM $vega 1vol:",
        f"{priced['mm_dollar_vega_1vol'].sum():,.0f}",
    )


if __name__ == "__main__":
    main()
