"""Build dated, provenance-rich market inputs for every active V1 option.

Runtime inputs are CSV only. No default 20% IV or 4% rate is silently applied.
Unresolved IV is blank; no cross-sectional IV is silently inserted.
"""
from __future__ import annotations

import csv
import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = date(2026, 11, 20)
HOLD = ROOT / "data/v1_holdings/etf_holdings_2026_11_20.csv"
BBG = ROOT / "data/sheets"
WORK = ROOT / "data/v1_market"
OUT = WORK / "option_market_inputs_2026_11_20.csv"
IV_FILE = BBG / "Bloomberg_IV_Snapshot_2026_11_20.csv"
SUPPLEMENTAL_IV_FILE = WORK / "supplemental_option_quotes.csv"
RATE_FILE = WORK / "treasury_curve_2026_11_20.csv"

FIELDS = [
    "valuation_date", "etf_ticker", "option_id", "bottom_etf", "evidence_class",
    "greek_phase",
    "underlying", "put_call", "strike", "expiration", "signed_contract_equivalents",
    "multiplier", "days_to_expiry", "time_to_expiry_years",
    "spot_usd", "spot_source", "spot_date",
    "dividend_yield_decimal", "dividend_source", "rate_decimal", "rate_source",
    "rate_method", "iv_decimal", "iv_source", "iv_source_date", "iv_method",
    "iv_reference_ids", "observed_option_premium_usd", "iv_boundary",
    "exercise_style", "exercise_style_source",
    "model_recommendation", "input_status", "note",
]


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def num(value: str) -> float | None:
    try:
        n = float(value.replace(",", ""))
        return n if math.isfinite(n) else None
    except (ValueError, AttributeError):
        return None


def normalize(name: str) -> str:
    name = name.strip().removesuffix(" Equity").removesuffix(" US").removesuffix(" Index")
    if name in ("BF/B", "BFB", "BRK_B"):
        return {"BF/B": "BFB", "BFB": "BFB", "BRK_B": "BRK/B"}[name]
    return name


def iso(value: str) -> str:
    return value[:10]


def days(expiry: str) -> int:
    return (date.fromisoformat(expiry) - DATE).days


def interp(x: float, points: list[tuple[float, float]]) -> tuple[float, str]:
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
    underlying: str, strike: float, spot: float, dte: int,
    surfaces: dict[str, dict[int, list[tuple[float, float]]]],
) -> tuple[float, str]:
    grid = surfaces[underlying]
    m = strike / spot
    at_tenor = []
    boundaries = []
    for tenor, smile in sorted(grid.items()):
        value, boundary = interp(math.log(m), [(math.log(x), y) for x, y in smile])
        at_tenor.append((tenor, value))
        boundaries.append(boundary)
    if dte <= at_tenor[0][0]:
        return at_tenor[0][1], "tenor_below_grid;" + boundaries[0]
    if dte >= at_tenor[-1][0]:
        return at_tenor[-1][1], "tenor_above_grid;" + boundaries[-1]
    for i in range(len(at_tenor) - 1):
        t0, v0 = at_tenor[i]
        t1, v1 = at_tenor[i + 1]
        if t0 <= dte <= t1:
            total0, total1 = v0 * v0 * t0, v1 * v1 * t1
            total = total0 + (total1 - total0) * (dte - t0) / (t1 - t0)
            return math.sqrt(max(total / dte, 1e-12)), (
                "tenor_inside_grid;" + boundaries[i] + ";" + boundaries[i + 1]
            )
    raise AssertionError(dte)


def bs_price(s: float, k: float, t: float, r: float, q: float, vol: float, cp: str) -> float:
    d1 = (math.log(s / k) + (r - q + vol * vol / 2) * t) / (vol * math.sqrt(t))
    d2 = d1 - vol * math.sqrt(t)
    norm = lambda x: (1 + math.erf(x / math.sqrt(2))) / 2
    if cp == "C":
        return s * math.exp(-q * t) * norm(d1) - k * math.exp(-r * t) * norm(d2)
    return k * math.exp(-r * t) * norm(-d2) - s * math.exp(-q * t) * norm(-d1)


def invert_iv(premium: float, s: float, k: float, dte: int, r: float, q: float, cp: str) -> float | None:
    if premium <= 0 or dte <= 0 or s <= 0 or k <= 0:
        return None
    t = dte / 365.0
    lower = max(0.0, s * math.exp(-q * t) - k * math.exp(-r * t)) if cp == "C" else max(
        0.0, k * math.exp(-r * t) - s * math.exp(-q * t)
    )
    upper = s * math.exp(-q * t) if cp == "C" else k * math.exp(-r * t)
    if not (lower + 1e-6 < premium < upper - 1e-6):
        return None
    lo, hi = 0.001, 3.0
    if bs_price(s, k, t, r, q, hi, cp) < premium:
        return None
    for _ in range(70):
        mid = (lo + hi) / 2
        if bs_price(s, k, t, r, q, mid, cp) < premium:
            lo = mid
        else:
            hi = mid
    result = (lo + hi) / 2
    if not (0.03 <= result <= 2.0):
        return None
    return result


def main() -> None:
    holdings = [r for r in read(HOLD) if r["include_in_greeks"] == "1"]
    if len(holdings) != 252 or {r["valuation_date"] for r in holdings} != {DATE.isoformat()}:
        raise ValueError("Expected exactly 252 baseline 2026-11-20 holdings")
    options = {r["Option Security ID"]: r for r in read(BBG / "Option_Book_Copy.csv")}
    market = {normalize(r["Underlying"]): r for r in read(BBG / "Underlying_Market_Copy.csv")}
    iv_rows = read(IV_FILE)
    if len(iv_rows) != 273:
        raise ValueError("Frozen IV workbook CSV count changed")
    if SUPPLEMENTAL_IV_FILE.exists():
        iv_rows.extend(read(SUPPLEMENTAL_IV_FILE))
    exact_iv: dict[str, dict[str, str]] = {}
    quote_pool: dict[str, list[dict[str, object]]] = defaultdict(list)
    surfaces: dict[str, dict[int, list[tuple[float, float]]]] = defaultdict(lambda: defaultdict(list))
    tenor_days = {"30DAY": 30, "60DAY": 60, "3MTH": 91, "6MTH": 182, "12MTH": 365}
    for r in iv_rows:
        iv = num(r["iv_pct"])
        if iv is None or iv <= 0:
            continue
        if iso(r["as_of_date"]) != DATE.isoformat():
            raise ValueError("IV workbook contains mixed dates")
        if r["iv_date"] and iso(r["iv_date"]) != DATE.isoformat():
            raise ValueError("IV quote date differs from valuation date")
        ident = r["security"]
        if r["expiry"] and r["strike"] and r["put_call"]:
            if ident in exact_iv:
                raise ValueError(f"Duplicate exact IV: {ident}")
            exact_iv[ident] = r
            quote_pool[normalize(r["underlying_security"])].append({
                "iv": iv / 100, "strike": float(r["strike"]),
                "dte": days(iso(r["expiry"])), "id": ident,
                "underlying": normalize(r["underlying_security"]),
            })
        elif r["tenor"] in tenor_days and num(r["moneyness_pct"]) is not None:
            surfaces[normalize(r["source_sheet"])][tenor_days[r["tenor"]]].append(
                (float(r["moneyness_pct"]) / 100, iv / 100)
            )
    if not {"SPX", "NDX"} <= set(surfaces):
        raise ValueError("Missing index surface")
    # CSV option IV supplies additional exact BBG values not present in the workbook.
    for ident, r in options.items():
        iv = num(r["IV_MID"])
        if iv is None or iv <= 0:
            continue
        underlying = normalize(r["Underlying"])
        try:
            expiry = date.fromisoformat(r["Expiry"])
        except ValueError:
            from datetime import datetime
            expiry = datetime.strptime(r["Expiry"], "%m/%d/%Y").date()
        if expiry > DATE and ident not in exact_iv:
            quote_pool[underlying].append({
                "iv": iv / 100, "strike": float(r["Strike"]),
                "dte": (expiry - DATE).days, "id": ident,
                "underlying": underlying,
            })
    rate_rows = read(RATE_FILE)
    if {r["date"] for r in rate_rows} != {DATE.isoformat()}:
        raise ValueError("Treasury curve date mismatch")
    rates = [(float(r["tenor_days"]), float(r["par_yield_pct"]) / 100) for r in rate_rows]
    if len(rates) != 7:
        raise ValueError("Expected seven short Treasury maturities")
    treasury_url = rate_rows[0]["source_url"]
    # Same-day KNG stock holdings supply the few prices missing from market CSV.
    kng_equities = {}
    for r in read(BBG / "holdings/KNG.csv"):
        if r["SECURITY_TYP"] != "Common Stock":
            continue
        position = num(r["id().position.POSITION"])
        value = num(r["id().reported_mkt_val.REPORTED_MKT_VAL"])
        if position and value and position > 0:
            kng_equities[normalize(r["ID"].removesuffix(" Equity"))] = value / position
    output = []
    for h in holdings:
        u = normalize(h["underlying"])
        k = float(h["strike"])
        dte = days(h["expiration"])
        if dte <= 0 or h["greek_phase"] != "both":
            raise ValueError(f"Non-baseline holding entered market inputs: {h['option_id']}")
        row = {col: "" for col in FIELDS}
        row.update({col: h[col] for col in (
            "valuation_date", "etf_ticker", "option_id", "bottom_etf",
            "evidence_class", "greek_phase", "underlying", "put_call", "strike", "expiration",
            "signed_contract_equivalents", "multiplier",
        )})
        row["underlying"] = u
        row["days_to_expiry"] = dte
        row["time_to_expiry_years"] = round(dte / 365, 10)
        mr = market.get(u)
        spot = num(mr["PX_LAST (BDH)"]) if mr else None
        if spot:
            row["spot_usd"] = spot
            row["spot_source"] = "data/sheets/Underlying_Market_Copy.csv"
        elif u in kng_equities:
            spot = kng_equities[u]
            row["spot_usd"] = round(spot, 6)
            row["spot_source"] = "data/sheets/holdings/KNG.csv: reported_mkt_val / shares"
        else:
            raise ValueError(f"No same-day Bloomberg spot for {u}")
        row["spot_date"] = DATE.isoformat()
        yield_pct = num(mr["Dividend Yield (to collect)"]) if mr else None
        if yield_pct is not None:
            q = yield_pct / 100
            row["dividend_source"] = "data/sheets/Underlying_Market_Copy.csv"
        elif u in ("SPX", "NDX"):
            proxy = "SPY" if u == "SPX" else "QQQ"
            q = float(market[proxy]["Dividend Yield (to collect)"]) / 100
            row["dividend_source"] = f"proxy: Bloomberg {proxy} distribution yield"
        else:
            q = 0.0
            row["dividend_source"] = "missing Bloomberg yield; zero-dividend model assumption"
        row["dividend_yield_decimal"] = round(q, 8)
        r, edge = interp(dte, rates)
        row["rate_decimal"] = round(r, 8)
        row["rate_source"] = treasury_url
        row["rate_method"] = "linear par-yield tenor interpolation; " + edge
        ident = h["option_id"]
        csv_iv = num(options.get(ident, {}).get("IV_MID", ""))
        workbook = exact_iv.get(ident)
        if workbook and csv_iv is not None and abs(csv_iv - float(workbook["iv_pct"])) > 0.1:
            raise ValueError(f"Bloomberg IV sources disagree for {ident}")
        if csv_iv is not None and csv_iv > 0:
            row["iv_decimal"] = round(csv_iv / 100, 8)
            row["iv_source"] = "data/sheets/Option_Book_Copy.csv: IV_MID"
            row["iv_method"] = (
                "exact_contract_bloomberg_crosschecked" if workbook
                else "exact_contract_bloomberg_snapshot_date_assumed"
            )
            row["iv_source_date"] = (
                DATE.isoformat() if workbook else "2026-11-20_assumed_from_workbook"
            )
        elif workbook:
            row["iv_decimal"] = round(float(workbook["iv_pct"]) / 100, 8)
            row["iv_source"] = "data/sheets/Bloomberg_IV_Snapshot_2026_11_20.csv"
            row["iv_method"] = "exact_contract_bloomberg"
            row["iv_source_date"] = DATE.isoformat()
        # A Bloomberg position market value is usable only if its implied
        # premium is positive and no-arbitrage admissible under the chosen model.
        if not row["iv_decimal"] and h["evidence_class"] == "observed_bloomberg" and h["etf_ticker"] != "BOXX":
            for raw in read(BBG / "holdings" / f"{h['etf_ticker']}.csv"):
                if raw["ID"] != ident:
                    continue
                position = num(raw["id().position.POSITION"])
                value = num(raw["id().reported_mkt_val.REPORTED_MKT_VAL"])
                if position and value:
                    premium = value / (position * float(h["multiplier"]))
                    inverted = invert_iv(premium, spot, k, dte, r, q, h["put_call"])
                    if inverted is not None:
                        row["iv_decimal"] = round(inverted, 8)
                        row["iv_source"] = "data/sheets/holdings/" + h["etf_ticker"] + ".csv"
                        row["iv_method"] = "BSM_inverse_of_Bloomberg_reported_market_value"
                        row["iv_source_date"] = DATE.isoformat()
                        row["iv_reference_ids"] = ident
                        row["observed_option_premium_usd"] = round(premium, 8)
                break
        if not row["iv_decimal"] and u in ("SPX", "NDX", "SPY", "QQQ"):
            benchmark = {"SPY": "SPX", "QQQ": "NDX"}.get(u, u)
            # BOXX is a four-leg box. A common ATM IV is a numerical
            # convention; European put-call parity cancels its Greek risk.
            surface_k = spot if h["etf_ticker"] == "BOXX" else k
            iv, boundary = surface_iv(benchmark, surface_k, spot, dte, surfaces)
            row["iv_decimal"] = round(iv, 8)
            row["iv_source"] = "data/sheets/Bloomberg_IV_Snapshot_2026_11_20.csv"
            row["iv_method"] = (
                "box_spread_common_atm_index_proxy" if h["etf_ticker"] == "BOXX"
                else f"{benchmark}_index_surface_logm_total_variance"
            )
            row["iv_source_date"] = DATE.isoformat()
            row["iv_boundary"] = boundary
        if not row["iv_decimal"] and u in quote_pool:
            # Sparse single-stock snapshots rarely form a full smile. Pick
            # nearest expiry and log-moneyness, reporting the distance.
            candidates = [x for x in quote_pool[u] if x["dte"] > 0 and 0.03 <= x["iv"] <= 2.0]
            if candidates:
                nearest = min(candidates, key=lambda x: (
                    abs(x["dte"] - dte) / 30
                    + abs(math.log(x["strike"] / spot) - math.log(k / spot)) / 0.1
                ))
                if (abs(nearest["dte"] - dte) <= 30
                        and abs(math.log(nearest["strike"] / k)) <= 0.15):
                    row["iv_decimal"] = round(nearest["iv"], 8)
                    row["iv_source"] = "same-day Bloomberg stock option quote"
                    row["iv_method"] = "nearest_same_underlying_listed_option"
                    row["iv_source_date"] = DATE.isoformat()
                    row["iv_reference_ids"] = nearest["id"]
                    row["iv_boundary"] = f"quote_dte={nearest['dte']};target_dte={dte};quote_strike={nearest['strike']}"
        workbook_exercise = workbook["exercise_style"] if workbook else ""
        if workbook_exercise:
            row["exercise_style"] = workbook_exercise
            row["exercise_style_source"] = "exact-contract Bloomberg IV workbook"
        elif h["etf_ticker"] == "BALT":
            row["exercise_style"] = "European"
            row["exercise_style_source"] = "https://www.innovatoretfs.com/pdf/balt_summary_prospectus.pdf"
        elif h["etf_ticker"] in ("BUFR", "BUFD"):
            row["exercise_style"] = "European_product_family"
            row["exercise_style_source"] = "https://www.ftportfolios.com/LoadContent/gc4d1pbagway"
        elif u in ("SPX", "NDX"):
            row["exercise_style"] = "European_assumed"
            row["exercise_style_source"] = "index option convention; exact FLEX terms unverified"
        else:
            row["exercise_style"] = "unknown_or_American"
            row["exercise_style_source"] = "exact exercise terms unavailable in source CSV"
        row["model_recommendation"] = (
            "BSM_European" if row["exercise_style"].startswith("European")
            else "American_model_or_BSM_sensitivity"
        )
        row["input_status"] = "primary_iv_ready" if row["iv_decimal"] else "missing_iv"
        if h["etf_ticker"] == "BOXX":
            row["note"] = "Box spread: extreme strikes; common proxy IV is only for parity-cancelling Greeks."
        elif row["iv_method"] == "nearest_same_underlying_listed_option":
            row["note"] = "Sparse same-stock IV proxy; inspect strike/tenor distance before reporting."
        elif not row["iv_decimal"]:
            row["note"] = "No defensible same-stock 11/20 option IV found; excluded from Greek calculation."
        output.append(row)
    if len(output) != 252:
        raise ValueError("Output coverage changed")
    keys = [(x["etf_ticker"], x["bottom_etf"], x["option_id"]) for x in output]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate ETF/bottom-fund/contract market-input row")
    for x in output:
        if not (float(x["spot_usd"]) > 0 and float(x["rate_decimal"]) > 0
                and float(x["days_to_expiry"]) > 0):
            raise ValueError(f"Nonpositive required market input: {x['option_id']}")
        if x["input_status"] == "primary_iv_ready":
            if not (0 < float(x["iv_decimal"]) < 3):
                raise ValueError(f"Invalid primary IV: {x['option_id']}")
        elif x["input_status"] == "missing_iv":
            if x["iv_decimal"]:
                raise ValueError(f"Invalid missing-IV status: {x['option_id']}")
        else:
            raise ValueError(f"Unknown IV status: {x['input_status']}")
    if any(x["input_status"] != "primary_iv_ready" for x in output):
        raise ValueError("Baseline Greek table has unresolved IV")
    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(output)
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(output)} rows")
    print("Primary IV methods:", dict(Counter(x["iv_method"] or "unresolved" for x in output)))
    print("Status:", dict(Counter(x["input_status"] for x in output)))


if __name__ == "__main__":
    main()
