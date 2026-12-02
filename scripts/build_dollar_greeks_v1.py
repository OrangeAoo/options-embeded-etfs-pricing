"""Build dated option and ETF dollar Gamma/Vega tables from the two V1 CSVs.

Run from any directory: python scripts/build_dollar_greeks_v1.py

The ETF side is signed. Dollar Gamma is the first-order change in dollar
delta for a +1% spot move: contracts * multiplier * gamma * spot**2 * 0.01.
Dollar Vega is the option-value change for a +1 volatility point (0.01):
contracts * multiplier * vega_per_1.00_vol * 0.01.
Neither measure is a 1% spot-move option P&L.

All live options are valued with European Black-Scholes-Merton and a
continuous dividend yield, as requested. No missing input is defaulted.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HOLDINGS = ROOT / "data/v1_holdings/etf_holdings_2026_11_20.csv"
MARKET = ROOT / "data/v1_market/option_market_inputs_2026_11_20.csv"
OUT_DIR = ROOT / "data/v1_greeks"
OPTION_OUT = OUT_DIR / "option_dollar_exposures_2026_11_20.csv"
ETF_OUT = OUT_DIR / "etf_dollar_exposures_2026_11_20.csv"
VALUATION_DATE = date(2026, 11, 20)
KEY = ("etf_ticker", "bottom_etf", "option_id")
GREEK_FIELDS = (
    "dollar_gamma_1pct",
    "dollar_vega_1vol",
)
OPTION_FIELDS = (
    "valuation_date", "etf_ticker", "fund_name", "issuer", "strategy",
    "aum_usd", "bottom_etf", "option_id", "underlying", "put_call",
    "strike", "expiration", "signed_contract_equivalents", "multiplier",
    "spot_usd", "time_to_expiry_years", "rate_decimal",
    "dividend_yield_decimal", "iv_decimal", "d1", "unit_gamma",
    "unit_vega_per_1vol", "dollar_gamma_1pct", "dollar_vega_1vol",
    "abs_dollar_gamma_1pct", "abs_dollar_vega_1vol",
    "evidence_class", "source_holding_date", "iv_method", "iv_source_date",
    "exercise_style", "model", "holding_source", "iv_source",
)
ETF_FIELDS = (
    "valuation_date", "etf_ticker", "fund_name", "issuer", "strategy",
    "aum_usd", "coverage_status", "option_count", "observed_option_count",
    "inferred_option_count", "net_dollar_gamma_1pct",
    "gross_dollar_gamma_1pct", "net_dollar_vega_1vol",
    "gross_dollar_vega_1vol", "scope_note",
)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError(f"Empty input: {path}")
    return rows


def key(row: dict[str, str]) -> tuple[str, str, str]:
    return tuple(row[field] for field in KEY)


def number(row: dict[str, str], field: str, *, positive: bool = False) -> float:
    raw = row.get(field, "")
    try:
        value = float(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{key(row)}: missing/invalid {field}={raw!r}") from exc
    if not math.isfinite(value) or (positive and value <= 0):
        raise ValueError(f"{key(row)}: invalid {field}={raw!r}")
    return value


def fmt(value: float) -> str:
    # Keep enough significant digits for independent reconstruction and sums.
    return format(value, ".16g")


def unique_holdings(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    funds: dict[str, dict[str, str]] = {}
    metadata = ("fund_name", "issuer", "strategy", "aum_usd")
    for row in rows:
        ticker = row["etf_ticker"]
        if not ticker:
            raise ValueError("Holdings row lacks an ETF ticker")
        if ticker in funds and any(funds[ticker][f] != row[f] for f in metadata):
            raise ValueError(f"Inconsistent ETF metadata: {ticker}")
        funds[ticker] = row
    return funds


def bs_gamma_vega(
    spot: float, strike: float, years: float, rate: float,
    dividend_yield: float, iv: float,
) -> tuple[float, float, float]:
    """Return d1, per-share Gamma, and per-share Vega per 1.00 IV.

    Calls and puts have identical Gamma and Vega under this model; their
    position signs come entirely from signed_contract_equivalents.
    """
    sqrt_t = math.sqrt(years)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * iv * iv) * years
    ) / (iv * sqrt_t)
    pdf = math.exp(-0.5 * d1 * d1) / math.sqrt(2.0 * math.pi)
    discount_dividend = math.exp(-dividend_yield * years)
    gamma = discount_dividend * pdf / (spot * iv * sqrt_t)
    vega = spot * discount_dividend * pdf * sqrt_t
    return d1, gamma, vega


def make_option_rows(
    holdings: list[dict[str, str]], market: list[dict[str, str]],
) -> list[dict[str, str]]:
    active = [row for row in holdings if row["include_in_greeks"] == "1"]
    if any(row["greek_phase"] != "both" for row in active):
        raise ValueError("Active holdings include an expiry or unconfirmed roll leg")
    active_by_key = {key(row): row for row in active}
    if len(active_by_key) != len(active):
        raise ValueError("Duplicate active holdings key")
    market_by_key = {key(row): row for row in market}
    if len(market_by_key) != len(market):
        raise ValueError("Duplicate market-input key")
    if active_by_key.keys() != market_by_key.keys():
        missing = active_by_key.keys() - market_by_key.keys()
        extra = market_by_key.keys() - active_by_key.keys()
        raise ValueError(f"Holdings/market key mismatch: missing={missing}, extra={extra}")
    if any(row["include_in_greeks"] != "1" and key(row) in market_by_key for row in holdings):
        raise ValueError("Market inputs contain an inactive holdings leg")

    output = []
    for k in sorted(active_by_key):
        h, m = active_by_key[k], market_by_key[k]
        if h["valuation_date"] != VALUATION_DATE.isoformat() or m["valuation_date"] != VALUATION_DATE.isoformat():
            raise ValueError(f"{k}: unexpected valuation date")
        accepted_iv_date = (
            m["iv_source_date"] == VALUATION_DATE.isoformat()
            or (
                m["iv_source_date"] == "2026-11-20_assumed_from_workbook"
                and m["iv_method"] == "exact_contract_bloomberg_snapshot_date_assumed"
            )
        )
        if m["spot_date"] != VALUATION_DATE.isoformat() or not accepted_iv_date:
            raise ValueError(f"{k}: market price or IV is not dated to the valuation day")
        if m["input_status"] != "primary_iv_ready":
            raise ValueError(f"{k}: market inputs are not ready")
        for field in ("underlying", "put_call", "strike", "expiration",
                      "signed_contract_equivalents", "multiplier", "evidence_class"):
            if h[field] != m[field]:
                raise ValueError(f"{k}: inconsistent {field} across input tables")
        if h["put_call"] not in ("C", "P"):
            raise ValueError(f"{k}: unsupported option type")
        expiration = date.fromisoformat(h["expiration"])
        days = (expiration - VALUATION_DATE).days
        if days <= 0 or days != int(m["days_to_expiry"]):
            raise ValueError(f"{k}: expired or inconsistent expiry")

        spot = number(m, "spot_usd", positive=True)
        strike = number(m, "strike", positive=True)
        years = number(m, "time_to_expiry_years", positive=True)
        if not math.isclose(years, days / 365.0, rel_tol=1e-8, abs_tol=1e-10):
            raise ValueError(f"{k}: inconsistent year fraction")
        rate = number(m, "rate_decimal")
        dividend = number(m, "dividend_yield_decimal")
        iv = number(m, "iv_decimal", positive=True)
        contracts = number(m, "signed_contract_equivalents")
        multiplier = number(m, "multiplier", positive=True)
        if contracts == 0:
            raise ValueError(f"{k}: zero active position")
        d1, gamma, vega = bs_gamma_vega(spot, strike, years, rate, dividend, iv)
        dollar_gamma = contracts * multiplier * gamma * spot * spot * 0.01
        dollar_vega = contracts * multiplier * vega * 0.01
        if not all(math.isfinite(x) for x in (d1, gamma, vega, dollar_gamma, dollar_vega)):
            raise ValueError(f"{k}: nonfinite Greek")

        row = {
            "valuation_date": h["valuation_date"],
            "etf_ticker": h["etf_ticker"],
            "fund_name": h["fund_name"],
            "issuer": h["issuer"],
            "strategy": h["strategy"],
            "aum_usd": h["aum_usd"],
            "bottom_etf": h["bottom_etf"],
            "option_id": h["option_id"],
            "underlying": h["underlying"],
            "put_call": h["put_call"],
            "strike": h["strike"],
            "expiration": h["expiration"],
            "signed_contract_equivalents": h["signed_contract_equivalents"],
            "multiplier": h["multiplier"],
            "spot_usd": m["spot_usd"],
            "time_to_expiry_years": m["time_to_expiry_years"],
            "rate_decimal": m["rate_decimal"],
            "dividend_yield_decimal": m["dividend_yield_decimal"],
            "iv_decimal": m["iv_decimal"],
            "d1": fmt(d1),
            "unit_gamma": fmt(gamma),
            "unit_vega_per_1vol": fmt(vega),
            "dollar_gamma_1pct": fmt(dollar_gamma),
            "dollar_vega_1vol": fmt(dollar_vega),
            "abs_dollar_gamma_1pct": fmt(abs(dollar_gamma)),
            "abs_dollar_vega_1vol": fmt(abs(dollar_vega)),
            "evidence_class": h["evidence_class"],
            "source_holding_date": h["source_holding_date"],
            "iv_method": m["iv_method"],
            "iv_source_date": m["iv_source_date"],
            "exercise_style": m["exercise_style"],
            "model": "European_Black_Scholes_Merton",
            "holding_source": h["primary_source"],
            "iv_source": m["iv_source"],
        }
        output.append(row)
    return output


def make_etf_rows(
    holdings: list[dict[str, str]], options: list[dict[str, str]],
) -> list[dict[str, str]]:
    funds = unique_holdings(holdings)
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in options:
        grouped[row["etf_ticker"]].append(row)

    result = []
    known = set(grouped) | {"FNOV"}
    unresolved_notes = {
        "ACYN": "Opaque OTC swap excluded; underlying option risk is not zero.",
        "JEPI": "Embedded ELN option terms unresolved; exposure is unknown.",
        "JEPQ": "Embedded ELN option terms unresolved; exposure is unknown.",
        "KNG": "Old calls expired; 11/20 close timing of later-disclosed roll is unverified.",
    }
    if grouped["FNOV"] or any(grouped[ticker] for ticker in unresolved_notes):
        raise ValueError("An ETF coverage classification changed; review its aggregate status")
    if set(funds) - known != set(unresolved_notes):
        raise ValueError(f"Unexpected ETF coverage: {sorted(set(funds) - known)}")
    for ticker in sorted(funds):
        h = funds[ticker]
        legs = grouped[ticker]
        if ticker == "FNOV":
            status = "expired_no_active_options_at_baseline"
            note = "Four 11/20-expiring legs retained only in holdings audit; no next-period options until 11/23."
        elif ticker in unresolved_notes:
            status = "excluded_opaque_swap" if ticker == "ACYN" else (
                "unresolved_eln" if ticker in ("JEPI", "JEPQ") else "unverified_roll"
            )
            note = unresolved_notes[ticker]
        else:
            status = "calculated"
            note = "European BSM; see option-level evidence_class and iv_method."
        row = {
            "valuation_date": VALUATION_DATE.isoformat(),
            "etf_ticker": ticker,
            "fund_name": h["fund_name"],
            "issuer": h["issuer"],
            "strategy": h["strategy"],
            "aum_usd": h["aum_usd"],
            "coverage_status": status,
            "option_count": len(legs),
            "observed_option_count": sum(x["evidence_class"] == "observed_bloomberg" for x in legs),
            "inferred_option_count": sum(x["evidence_class"] != "observed_bloomberg" for x in legs),
            "scope_note": note,
        }
        if ticker in known:
            for field, out_net, out_gross in (
                ("dollar_gamma_1pct", "net_dollar_gamma_1pct", "gross_dollar_gamma_1pct"),
                ("dollar_vega_1vol", "net_dollar_vega_1vol", "gross_dollar_vega_1vol"),
            ):
                values = [float(x[field]) for x in legs]
                row[out_net] = fmt(math.fsum(values))
                row[out_gross] = fmt(math.fsum(abs(x) for x in values))
        else:
            for field in GREEK_FIELDS:
                label = "gamma_1pct" if field == "dollar_gamma_1pct" else "vega_1vol"
                row["net_dollar_" + label] = ""
                row["gross_dollar_" + label] = ""
        result.append(row)

    covered = [row for row in result if row["etf_ticker"] in known]
    all_funds = list(result)
    def total_row(label: str, rows: list[dict[str, str]], note: str, available: bool) -> dict[str, str]:
        row = {
            "valuation_date": VALUATION_DATE.isoformat(),
            "etf_ticker": label,
            "fund_name": label,
            "issuer": "",
            "strategy": "",
            "aum_usd": fmt(math.fsum(float(x["aum_usd"]) for x in rows)),
            "coverage_status": "partial_aggregate" if available else "incomplete_unreportable",
            "option_count": sum(int(x["option_count"]) for x in rows),
            "observed_option_count": sum(int(x["observed_option_count"]) for x in rows),
            "inferred_option_count": sum(int(x["inferred_option_count"]) for x in rows),
            "scope_note": note,
        }
        for label_part in ("gamma_1pct", "vega_1vol"):
            for measure in ("net", "gross"):
                field = f"{measure}_dollar_{label_part}"
                row[field] = fmt(math.fsum(float(x[field]) for x in rows)) if available else ""
        return row

    result.append(total_row(
        "TOTAL_COVERED", covered,
        "Only 16 ETFs with calculable baseline exposure (15 active plus FNOV zero after expiry); excludes ACYN, JEPI, JEPQ, KNG.",
        True,
    ))
    result.append(total_row(
        "TOTAL_TOP20", all_funds,
        "Full top-20 Gamma/Vega cannot be reported: ACYN, JEPI, JEPQ and KNG exposures unresolved/excluded.",
        False,
    ))
    if len(result) != len(funds) + 2:
        raise ValueError("ETF aggregation lost a fund")
    for field, out_net, out_gross in (
        ("dollar_gamma_1pct", "net_dollar_gamma_1pct", "gross_dollar_gamma_1pct"),
        ("dollar_vega_1vol", "net_dollar_vega_1vol", "gross_dollar_vega_1vol"),
    ):
        net = math.fsum(float(x[field]) for x in options)
        gross = math.fsum(abs(float(x[field])) for x in options)
        if not math.isclose(float(result[-2][out_net]), net, rel_tol=1e-12, abs_tol=1e-6):
            raise ValueError(f"Aggregate {out_net} differs from option-level sum")
        if not math.isclose(float(result[-2][out_gross]), gross, rel_tol=1e-12, abs_tol=1e-6):
            raise ValueError(f"Aggregate {out_gross} differs from option-level sum")
    return result


def write_csv(path: Path, fields: tuple[str, ...], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    holdings = read_csv(HOLDINGS)
    market = read_csv(MARKET)
    option_rows = make_option_rows(holdings, market)
    etf_rows = make_etf_rows(holdings, option_rows)
    write_csv(OPTION_OUT, OPTION_FIELDS, option_rows)
    write_csv(ETF_OUT, ETF_FIELDS, etf_rows)
    print(f"Wrote {OPTION_OUT.relative_to(ROOT)}: {len(option_rows)} options")
    print(f"Wrote {ETF_OUT.relative_to(ROOT)}: {len(etf_rows) - 2} ETFs + 2 total rows")
    for row in etf_rows[-2:]:
        print(row["etf_ticker"], row["coverage_status"],
              row["net_dollar_gamma_1pct"], row["net_dollar_vega_1vol"])


if __name__ == "__main__":
    main()
