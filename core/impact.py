"""Impact (workflow D): spot / vol shocks → MM-side $gamma / $vega and hedge notionals.

Framing
-------
The sheets book is *fund* holdings, not exchange MM open interest. Impact numbers
assume dealers are short the fund's option overlay (street = −ETF). That is an
upper bound on hedge flow if APs / issuers warehouse 100% of the overlay with
street options desks.

ACYN is a prospectus proxy of separate SPX/NDX puts, not a true worst-of. Use
`correlated_index_shock` / `acyN_basket_note` when quoting multi-index risk.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Dict, Iterable, Optional, Sequence, Union

import numpy as np
import pandas as pd

from .greek_engine import MarketData, aggregate, price_book

# Underlyings that move with an SPX / NDX / RTY shock.
SPX_UNDERLYINGS = frozenset({"SPX", "SPY", "XSP", "ES"})
NDX_UNDERLYINGS = frozenset({"NDX", "NDXP", "NQX", "QQQ", "NQ"})
RTY_UNDERLYINGS = frozenset({"RTY", "RUT", "IWM", "RT"})

# Futures / ETF share hedge instruments for translating $gamma into tradeables.
# Contract notional ≈ multiplier × spot (ES $50/pt, NQ $20/pt; ETF shares m=1).
HEDGE_SPECS: Dict[str, Dict[str, Union[str, float]]] = {
    "SPX": {"instrument": "ES", "kind": "future", "multiplier": 50.0},
    "SPY": {"instrument": "SPY", "kind": "etf", "multiplier": 1.0},
    "NDX": {"instrument": "NQ", "kind": "future", "multiplier": 20.0},
    "QQQ": {"instrument": "QQQ", "kind": "etf", "multiplier": 1.0},
    "RTY": {"instrument": "RTY", "kind": "future", "multiplier": 50.0},
    "IWM": {"instrument": "IWM", "kind": "etf", "multiplier": 1.0},
}

MM_FRAMING = (
    "Assume the street is short the fund option overlay (mm_* = −ETF). "
    "Book = fund holdings, not exchange OI — treat as an upper-bound dealer inventory."
)


def index_family(underlying: str) -> str:
    """Map an underlying ticker to 'SPX', 'NDX', 'RTY', or 'OTHER'."""
    name = underlying.upper()
    if name in SPX_UNDERLYINGS:
        return "SPX"
    if name in NDX_UNDERLYINGS:
        return "NDX"
    if name in RTY_UNDERLYINGS:
        return "RTY"
    return "OTHER"


def shock_market(
    market: MarketData,
    spx_shock: float = 0.0,
    ndx_shock: float = 0.0,
    rty_shock: float = 0.0,
    other_shock: float = 0.0,
    days_forward: float = 0.0,
) -> MarketData:
    """Return a copy of market with family-specific spot shocks applied."""
    shocked_spots = {}
    for underlying, spot in market.spots.items():
        family = index_family(underlying)
        if family == "SPX":
            shock = spx_shock
        elif family == "NDX":
            shock = ndx_shock
        elif family == "RTY":
            shock = rty_shock
        else:
            shock = other_shock
        shocked_spots[underlying] = spot * (1.0 + shock)

    new_date = pd.Timestamp(market.valuation_date) + pd.Timedelta(days=days_forward)
    return replace(market, spots=shocked_spots, valuation_date=new_date.date())


def equity_shock_beta(
    market: MarketData,
    corr: float,
    driver: str = "SPX",
    follower: str = "NDX",
    tenor: float = 30.0 / 365.0,
) -> float:
    """Conditional shock beta: E[shock_follower | shock_driver] = beta · shock_driver.

    Uses ATM IV from ``market.surfaces`` as a vol proxy:
    ``beta = corr * sigma_follower / sigma_driver``.
    With sigma_NDX > sigma_SPX and corr≈0.85 this yields beta > 1 (NDX moves more).
    Falls back to ``corr`` if surfaces / spots are missing.
    """
    surfaces = getattr(market, "surfaces", None) or {}
    spots = getattr(market, "spots", None) or {}
    if driver not in surfaces or follower not in surfaces:
        return float(corr)
    if driver not in spots or follower not in spots:
        return float(corr)
    try:
        sig_d = float(
            surfaces[driver].iv(
                [spots[driver]], tenor, spot=spots[driver], mode="sticky_strike"
            )[0]
        )
        sig_f = float(
            surfaces[follower].iv(
                [spots[follower]], tenor, spot=spots[follower], mode="sticky_strike"
            )[0]
        )
    except Exception:
        return float(corr)
    if not np.isfinite(sig_d) or not np.isfinite(sig_f) or sig_d <= 0:
        return float(corr)
    return float(corr) * float(sig_f) / float(sig_d)


def correlated_index_shock(
    market: MarketData,
    spx_shock: float,
    corr_ndx: float = 0.85,
    corr_rty: float = 0.75,
    days_forward: float = 0.0,
    beta_ndx: Optional[float] = None,
    beta_rty: Optional[float] = None,
) -> MarketData:
    """Shock SPX by `spx_shock` and co-move NDX/RTY with vol-consistent betas.

    Default: ``E[NDX|SPX] = beta_ndx · SPX`` with
    ``beta_ndx = corr_ndx * sigma_NDX / sigma_SPX`` (ATM IV proxy), so NDX
    typically moves *more* than SPX. Pass ``beta_ndx`` / ``beta_rty`` to override.
    """
    b_ndx = (
        float(beta_ndx)
        if beta_ndx is not None
        else equity_shock_beta(market, corr_ndx, "SPX", "NDX")
    )
    b_rty = (
        float(beta_rty)
        if beta_rty is not None
        else equity_shock_beta(market, corr_rty, "SPX", "RTY")
    )
    return shock_market(
        market,
        spx_shock=spx_shock,
        ndx_shock=spx_shock * b_ndx,
        rty_shock=spx_shock * b_rty,
        other_shock=spx_shock * b_ndx,
        days_forward=days_forward,
    )


def index_shock_scenario(
    book: pd.DataFrame,
    market: MarketData,
    spx_shock: float = 0.0,
    ndx_shock: float = 0.0,
    rty_shock: float = 0.0,
    other_shock: float = 0.0,
    vol_shift: float = 0.0,
    vol_mode: Optional[str] = None,
    by: Union[str, Sequence[str], None] = "bucket",
) -> pd.DataFrame:
    """Reprice the book under one SPX/NDX/RTY spot shock (and optional parallel vol shift)."""
    pricing_market = replace(
        market,
        vol_mode=vol_mode or market.vol_mode,
        use_book_iv=False,
    )
    shocked = shock_market(
        pricing_market,
        spx_shock=spx_shock,
        ndx_shock=ndx_shock,
        rty_shock=rty_shock,
        other_shock=other_shock,
    )
    priced = price_book(book, shocked, vol_shift=vol_shift)

    if by is None:
        summary = aggregate(priced)
    else:
        summary = aggregate(priced, by=by).reset_index()

    summary.insert(0, "spx_shock", round(float(spx_shock), 6))
    summary.insert(1, "ndx_shock", round(float(ndx_shock), 6))
    summary.insert(2, "rty_shock", round(float(rty_shock), 6))
    summary.insert(3, "vol_shift", round(float(vol_shift), 6))
    return summary


def index_shock_ladder(
    book: pd.DataFrame,
    market: MarketData,
    shocks: Iterable[float] = np.linspace(-0.10, 0.10, 21),
    mode: str = "parallel",
    vol_mode: Optional[str] = "sticky_delta",
    by: Union[str, Sequence[str], None] = "bucket",
    vol_shift: float = 0.0,
    corr_ndx: float = 0.85,
    corr_rty: float = 0.75,
    beta_ndx: Optional[float] = None,
    beta_rty: Optional[float] = None,
) -> pd.DataFrame:
    """Ladder of MM dollar gamma / vega under equity shocks.

    mode:
      parallel     — same shock on SPX, NDX, RTY
      spx_only     — shock SPX-family only
      ndx_only     — shock NDX-family only
      correlated   — SPX shock; NDX/RTY = beta · SPX with
                     beta = corr * sigma_follower / sigma_SPX (ATM IV),
                     so higher-vol indices move more (override via beta_*)
    """
    if mode == "correlated":
        b_ndx = (
            float(beta_ndx)
            if beta_ndx is not None
            else equity_shock_beta(market, corr_ndx, "SPX", "NDX")
        )
        b_rty = (
            float(beta_rty)
            if beta_rty is not None
            else equity_shock_beta(market, corr_rty, "SPX", "RTY")
        )
    else:
        b_ndx = b_rty = None

    rows = []
    for shock in shocks:
        shock = float(shock)
        if mode == "parallel":
            spx_shock, ndx_shock, rty_shock = shock, shock, shock
        elif mode == "spx_only":
            spx_shock, ndx_shock, rty_shock = shock, 0.0, 0.0
        elif mode == "ndx_only":
            spx_shock, ndx_shock, rty_shock = 0.0, shock, 0.0
        elif mode == "correlated":
            spx_shock = shock
            ndx_shock = shock * float(b_ndx)
            rty_shock = shock * float(b_rty)
        else:
            raise ValueError(
                "mode must be parallel, spx_only, ndx_only, or correlated; "
                f"got {mode!r}"
            )

        rows.append(
            index_shock_scenario(
                book,
                market,
                spx_shock=spx_shock,
                ndx_shock=ndx_shock,
                rty_shock=rty_shock,
                vol_shift=vol_shift,
                vol_mode=vol_mode,
                by=by,
            )
        )
    return pd.concat(rows, ignore_index=True)


def hedge_notionals(
    priced: pd.DataFrame,
    spots: Optional[Dict[str, float]] = None,
    by: Union[str, Sequence[str], None] = "underlying",
) -> pd.DataFrame:
    """Translate MM $gamma (1% move) into futures / ETF share hedge sizes.

    After a +1% spot move, dollar delta changes by `mm_dollar_gamma_1pct`. Flattening
    that requires trading the same dollar notional of the hedge instrument:

        contracts = mm_dollar_gamma_1pct / (multiplier × spot)

    $vega is left in dollars-per-vol-point (dealers shed that many $ of vega).
    """
    work = priced.copy()
    if "index_family" not in work.columns:
        work["index_family"] = work["underlying"].map(index_family)
    if spots is None:
        if "spot" not in work.columns:
            raise ValueError("priced book needs a spot column, or pass spots=")
        spot_map = work.groupby("underlying")["spot"].first().to_dict()
    else:
        spot_map = spots

    group_keys = ["underlying"] if by is None else ([by] if isinstance(by, str) else list(by))
    if "underlying" not in group_keys:
        group_keys = ["underlying", *group_keys]

    greek_cols = [
        c for c in (
            "mm_dollar_gamma_1pct",
            "mm_dollar_vega_1vol",
            "mm_dollar_vanna_1vol",
            "mm_dollar_volga_1vol",
            "mm_dollar_delta",
        )
        if c in work.columns
    ]
    summary = work.groupby(group_keys, dropna=False)[greek_cols].sum().reset_index()
    summary["spot"] = summary["underlying"].map(spot_map)
    summary["index_family"] = summary["underlying"].map(index_family)

    rows = []
    for _, row in summary.iterrows():
        und = row["underlying"]
        spec = HEDGE_SPECS.get(und) or HEDGE_SPECS.get(index_family(und))
        spot = float(row["spot"]) if np.isfinite(row.get("spot", np.nan)) else np.nan
        gamma = float(row.get("mm_dollar_gamma_1pct", np.nan))
        if not np.isfinite(spot) or spot == 0:
            instrument, kind, mult, contracts = None, None, np.nan, np.nan
        elif spec is not None:
            instrument = str(spec["instrument"])
            kind = str(spec["kind"])
            mult = float(spec["multiplier"])
            contracts = gamma / (mult * spot)
        else:
            # Single-name residual: hedge in shares of the underlying.
            instrument, kind, mult = und, "shares", 1.0
            contracts = gamma / spot
        out = row.to_dict()
        out.update({
            "hedge_instrument": instrument,
            "hedge_kind": kind,
            "hedge_multiplier": mult,
            "hedge_contracts_per_1pct": contracts,
            "hedge_notional_1pct": gamma,
            "vega_usd_per_vol": float(row.get("mm_dollar_vega_1vol", np.nan)),
        })
        rows.append(out)
    return pd.DataFrame(rows)


def mm_inventory_report(
    priced: pd.DataFrame,
    by: Union[str, Sequence[str], None] = "bucket",
) -> pd.DataFrame:
    """Compact MM-side inventory table (street = −ETF)."""
    work = priced.copy()
    if "index_family" not in work.columns:
        work["index_family"] = work["underlying"].map(index_family)
    summary = aggregate(work, by=by)
    if by is not None:
        summary = summary.reset_index()
    summary.insert(0, "mm_framing", MM_FRAMING)
    return summary


def acyN_basket_note() -> str:
    """Caveat for ACYN: book is parallel single-index puts, not true worst-of."""
    return (
        "ACYN prospectus risk is a worst-of SPX/NDX (historically also RTY) autocallable "
        "put overlay. The sheets book proxies this with separate index puts sized to AUM. "
        "That overstates diversification and understates gap risk when the worst name "
        "gaps alone. Prefer mode='correlated' shocks; true worst-of needs a basket pricer."
    )


def liquidity_normalize(priced: pd.DataFrame, oi_adv: pd.DataFrame) -> pd.DataFrame:
    """Express MM dollar gamma / vega relative to ADV and OI notional.

    oi_adv columns: underlying, oi_contracts, adv_contracts
    Join is on underlying only (coarse until contract-level data lands).
    """
    liquidity = oi_adv.groupby("underlying", as_index=False).agg(
        oi_contracts=("oi_contracts", "sum"),
        adv_contracts=("adv_contracts", "sum"),
    )
    out = priced.merge(liquidity, on="underlying", how="left")
    multiplier = out["multiplier"] if "multiplier" in out else 100.0
    spot = out["spot"]
    adv_notional = out["adv_contracts"] * multiplier * spot
    oi_notional = out["oi_contracts"] * multiplier * spot
    out["gamma_vs_adv"] = out["mm_dollar_gamma_1pct"] / adv_notional.replace(0, np.nan)
    out["vega_vs_oi"] = out["mm_dollar_vega_1vol"] / oi_notional.replace(0, np.nan)
    return out


def story_outline() -> dict:
    """Short outline for the vol-impact slide."""
    return {
        "hook": "After a spot shock, how much $gamma / $vega does the street sit on.",
        "method": "Price the full book under sticky-delta SPX/NDX ladders off vols_v2; report mm_*.",
        "mm_convention": MM_FRAMING,
        "hedges": "Map mm_$gamma → ES/NQ/SPY/QQQ hedge contracts; mm_$vega is vol the street must shed.",
        "acyN": acyN_basket_note(),
        "extensions": "Roll-date event study; vega vs call skew; net vs leveraged-ETF gamma.",
        "open_data": "Optional: oi_adv.csv for capacity; 1W–3W OVDV for JEPI/JEPQ weeklies.",
    }
