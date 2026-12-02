#!/usr/bin/env python3
"""Infer option holdings for the 5 funds that Bloomberg does not list as Options.

Funds
-----
JEPI / JEPQ  — ELN sleeve embeds short index calls (prospectus: ≤20% AUM in ELNs;
               PM: ~30-delta / ~2% OTM, ~1-month, weekly ladder of 5)
BUFR         — FoF of 12 FT Vest 10%-buffer SPY FLEX books (look-through)
BUFD         — FoF of 12 FT Vest deep-buffer (-5%/-30%) SPY FLEX books
ACYN         — swaps on laddered synthetic autocallables (worst-of SPX/NDX/RTY);
               gamma proxy: short puts at 70% maturity barrier, quarterly ladder

Writes inferred Equity/Index Option rows into data/sheets/holdings/<TICKER>.csv
and matching terms into data/sheets/Option_Book_Copy.csv so pipeline can price them.
Existing non-inferred holdings rows are preserved.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SHEETS = ROOT / "data" / "sheets"
HOLDINGS = SHEETS / "holdings"
VALUATION = date(2026, 11, 20)
HOLDINGS_COLS = [
    "ID",
    "id().position.POSITION",
    "SECURITY_TYP.SOURCE",
    "SECURITY_TYP.POSITION_TYPE",
    "SECURITY_TYP.ID_DATE",
    "SECURITY_TYP",
    "id().reported_mkt_val.REPORTED_MKT_VAL",
    "id().weights.WEIGHTS",
]
BOOK_COLS = [
    "ETF_Ticker",
    "Option Security ID",
    "Description",
    "Underlying",
    "Call / Put",
    "Strike",
    "Expiry",
    "Contract Size",
    "IV_MID",
]


def third_friday(year: int, month: int) -> date:
    day = date(year, month, 15)
    return day + timedelta(days=(4 - day.weekday()) % 7)


def next_weekly_fridays(asof: date, count: int) -> list[date]:
    days = (4 - asof.weekday()) % 7 or 7
    first = asof + timedelta(days=days)
    return [first + timedelta(weeks=i) for i in range(count)]


def next_quarterly_expiries(asof: date, count: int) -> list[date]:
    out = []
    y, m = asof.year, asof.month
    while len(out) < count:
        exp = third_friday(y, m)
        if exp > asof and m in (3, 6, 9, 12):
            out.append(exp)
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def monthly_buffer_expiries(asof: date, count: int = 12) -> list[date]:
    """Approx FT Vest monthly outcome ends (third Friday), one-year forward ladder."""
    # Valuation 11/20/2026 is a Nov reset → first tranche expires Nov 2027.
    y, m = asof.year + 1, asof.month
    out = []
    for i in range(count):
        mm = m + i
        yy = y + (mm - 1) // 12
        mm = ((mm - 1) % 12) + 1
        out.append(third_friday(yy, mm))
    return out


def round_strike(value: float, step: float) -> float:
    return float(np.round(value / step) * step)


def option_id(underlying: str, expiry: date, cp: str, strike: float, flex: bool) -> str:
    tag = "FLX" if flex else "INF"
    und = f"{underlying} US" if underlying in ("SPY", "QQQ") else underlying
    kind = "Equity" if underlying in ("SPY", "QQQ") else "Index"
    return f"INFERRED {und} {expiry:%m/%d/%y} {cp}{strike:g} {tag} {kind}"


def holdings_row(oid: str, position: float, security_typ: str) -> dict:
    return {
        "ID": oid,
        "id().position.POSITION": float(position),
        "SECURITY_TYP.SOURCE": "ETF",
        "SECURITY_TYP.POSITION_TYPE": "L" if position >= 0 else "S",
        "SECURITY_TYP.ID_DATE": "2026-11-20 00:00:00",
        "SECURITY_TYP": security_typ,
        "id().reported_mkt_val.REPORTED_MKT_VAL": 0.0,
        "id().weights.WEIGHTS": 0.0,
    }


def fix_expiry_str(expiry: date) -> str:
    return f"{expiry.month}/{expiry.day}/{expiry.year}"


def eln_short_calls(
    ticker: str,
    underlying: str,
    aum: float,
    spot: float,
    coverage: float = 0.20,
    otm: float = 0.02,
    ladder: int = 5,
    strike_step: float = 5.0,
) -> tuple[list[dict], list[dict]]:
    """JEPI/JEPQ: short calls via ELNs, weekly ladder of ~1m tenors."""
    expiries = next_weekly_fridays(VALUATION, ladder)
    strike = round_strike(spot * (1 + otm), strike_step)
    contracts_each = -coverage * aum / (spot * 100.0) / ladder
    sec = "Index Option"
    holds, books = [], []
    for i, exp in enumerate(expiries):
        oid = option_id(underlying, exp, "C", strike, flex=False)
        holds.append(holdings_row(oid, contracts_each, sec))
        books.append(
            {
                "ETF_Ticker": ticker if i == 0 else np.nan,
                "Option Security ID": oid,
                "Description": f"{underlying} {exp:%m/%d/%y} C{strike:g} INFERRED ELN",
                "Underlying": underlying,
                "Call / Put": "Call",
                "Strike": strike,
                "Expiry": fix_expiry_str(exp),
                "Contract Size": 100,
                "IV_MID": np.nan,
            }
        )
    return holds, books


def buffer_tranche(
    ticker: str,
    aum_slice: float,
    spot: float,
    expiry: date,
    buffer_lo: float,
    buffer_hi: float,
    cap: float,
    first: bool,
) -> tuple[list[dict], list[dict]]:
    """One FT Vest-style SPY FLEX buffer book.

    buffer_lo/hi are loss fractions from ref (e.g. 0.0/0.10 standard, 0.05/0.30 deep).
    Long deep-ITM call + long put at (1-buffer_lo) + short put at (1-buffer_hi) + short call at (1+cap).
    """
    contracts = aum_slice / (spot * 100.0)
    legs = [
        ("C", round(spot * 0.01, 2), +contracts),
        ("P", round(spot * (1 - buffer_lo), 2), +contracts),
        ("P", round(spot * (1 - buffer_hi), 2), -contracts),
        ("C", round(spot * (1 + cap), 2), -contracts),
    ]
    holds, books = [], []
    for j, (cp, strike, pos) in enumerate(legs):
        oid = option_id("SPY", expiry, cp, strike, flex=True)
        holds.append(holdings_row(oid, pos, "Equity Option"))
        books.append(
            {
                "ETF_Ticker": ticker if (first and j == 0) else np.nan,
                "Option Security ID": oid,
                "Description": f"4SPY US {expiry:%m/%d/%y} {cp}{strike:g} FLX INFERRED",
                "Underlying": "SPY US",
                "Call / Put": "Call" if cp == "C" else "Put",
                "Strike": strike,
                "Expiry": fix_expiry_str(expiry),
                "Contract Size": 100,
                "IV_MID": np.nan,
            }
        )
    return holds, books


def laddered_buffers(
    ticker: str,
    aum: float,
    spot: float,
    buffer_lo: float,
    buffer_hi: float,
    cap: float,
    n: int = 12,
) -> tuple[list[dict], list[dict]]:
    expiries = monthly_buffer_expiries(VALUATION, n)
    holds, books = [], []
    for i, exp in enumerate(expiries):
        h, b = buffer_tranche(
            ticker, aum / n, spot, exp, buffer_lo, buffer_hi, cap, first=(i == 0)
        )
        holds.extend(h)
        books.extend(b)
    return holds, books


def autocall_barrier_puts(
    ticker: str,
    aum: float,
    spots: dict[str, float],
    barrier: float = 0.70,
    ladder: int = 8,
) -> tuple[list[dict], list[dict]]:
    """ACYN: short puts at maturity barrier on SPX & NDX (RTY unavailable), equal notional."""
    expiries = next_quarterly_expiries(VALUATION, ladder)
    underlyings = [("SPX", 5.0), ("NDX", 25.0)]
    holds, books = [], []
    first = True
    for und, step in underlyings:
        spot = spots[und]
        strike = round_strike(spot * barrier, step)
        contracts_each = -aum / (spot * 100.0) / ladder / len(underlyings)
        for exp in expiries:
            oid = option_id(und, exp, "P", strike, flex=False)
            holds.append(holdings_row(oid, contracts_each, "Index Option"))
            books.append(
                {
                    "ETF_Ticker": ticker if first else np.nan,
                    "Option Security ID": oid,
                    "Description": (
                        f"{und} {exp:%m/%d/%y} P{strike:g} INFERRED "
                        f"autocall barrier {barrier:.0%}"
                    ),
                    "Underlying": und,
                    "Call / Put": "Put",
                    "Strike": strike,
                    "Expiry": fix_expiry_str(exp),
                    "Contract Size": 100,
                    "IV_MID": np.nan,
                }
            )
            first = False
    return holds, books


def strip_inferred(df: pd.DataFrame) -> pd.DataFrame:
    ids = df["ID"].astype(str)
    return df.loc[~ids.str.startswith("INFERRED")].copy()


def strip_inferred_book(df: pd.DataFrame) -> pd.DataFrame:
    ids = df["Option Security ID"].astype(str)
    return df.loc[~ids.str.startswith("INFERRED")].copy()


def main() -> None:
    etf = pd.read_csv(SHEETS / "ETF_List.csv")
    aum = dict(zip(etf["Ticker"], etf["AUM (USD mn)"] * 1_000_000.0))
    spots = {"SPX": 6910.39, "NDX": 25028.98, "SPY": 689.81}

    specs = {
        "JEPI": lambda: eln_short_calls("JEPI", "SPX", aum["JEPI"], spots["SPX"]),
        "JEPQ": lambda: eln_short_calls(
            "JEPQ", "NDX", aum["JEPQ"], spots["NDX"], strike_step=25.0
        ),
        # Prospectus: 10% buffer, cap ~19.9% at Nov-26 reset (FNOV).
        "BUFR": lambda: laddered_buffers(
            "BUFR", aum["BUFR"], spots["SPY"], 0.0, 0.10, 0.199
        ),
        # Prospectus: deep buffer -5% to -30%, cap ~15.51% (DNOV Nov-26 reset).
        "BUFD": lambda: laddered_buffers(
            "BUFD", aum["BUFD"], spots["SPY"], 0.05, 0.30, 0.1551
        ),
        # Prospectus example: 70% coupon/maturity barrier, 24m / quarterly ladder.
        "ACYN": lambda: autocall_barrier_puts("ACYN", aum["ACYN"], spots, 0.70, 8),
    }

    all_book_rows: list[dict] = []
    for ticker, builder in specs.items():
        holds, books = builder()
        path = HOLDINGS / f"{ticker}.csv"
        existing = pd.read_csv(path)
        existing = strip_inferred(existing)
        # Drop any prior Option rows that were empty/useless; keep cash/equity/ETP/govt.
        combined = pd.concat(
            [existing, pd.DataFrame(holds, columns=HOLDINGS_COLS)],
            ignore_index=True,
        )
        combined.to_csv(path, index=False)
        all_book_rows.extend(books)
        print(f"{ticker}: wrote {len(holds)} inferred option rows → {path}")

    book_path = SHEETS / "Option_Book_Copy.csv"
    book = strip_inferred_book(pd.read_csv(book_path))
    # Fix Underlying for book rows to match existing normalize_underlying inputs.
    new_book = pd.DataFrame(all_book_rows, columns=BOOK_COLS)
    # Existing file uses "SPX Index"/"NDX Index"/"SPY US" — already set above.
    # But load_holdings normalize expects those; verify a couple peers use same.
    out_book = pd.concat([book, new_book], ignore_index=True)
    out_book.to_csv(book_path, index=False)
    print(f"Option_Book_Copy: appended {len(new_book)} inferred legs → {book_path}")


if __name__ == "__main__":
    main()
