"""Rebuild the dated Project 10 ETF option holdings table (stdlib only).

Inputs: frozen Bloomberg CSVs under data/sheets and two issuer disclosure
inputs under data/v1_holdings. Output: one complete, provenance-rich CSV.
No network, IV, Greeks, or external Python packages are required.
"""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BBG = ROOT / "data" / "sheets"
WORK = ROOT / "data" / "v1_holdings"
AS_OF = date(2026, 11, 20)
OUTPUT = WORK / "etf_holdings_2026_11_20.csv"

ISSUER = {
    "JEPI": "J.P. Morgan Asset Management", "JEPQ": "J.P. Morgan Asset Management",
    "HELO": "J.P. Morgan Asset Management", "BOXX": "Alpha Architect",
    "QQQI": "NEOS Investments", "SPYI": "NEOS Investments",
    "BUFR": "First Trust / FT Vest", "BUFD": "First Trust / FT Vest",
    "KNG": "First Trust / FT Vest", "ACYN": "First Trust / FT Vest",
    "FTHI": "First Trust", "FNOV": "First Trust / FT Vest",
    "QYLD": "Global X", "XYLD": "Global X", "DIVO": "Amplify ETFs",
    "GPIX": "Goldman Sachs Asset Management", "GPIQ": "Goldman Sachs Asset Management",
    "BALT": "Innovator ETFs", "SFLR": "Innovator ETFs", "ACIO": "Aptus Capital Advisors",
}

# Two Bloomberg FNOV positions are share equivalents, exactly 100 times the
# matching short legs. Preserve the raw values and normalize only these IDs.
FNOV_SHARE_EQUIVALENT_IDS = {"BBG01YQ74700 Equity", "BBG01YQ74CT8 Equity"}

COLUMNS = [
    "valuation_date", "etf_ticker", "fund_name", "issuer", "strategy",
    "aum_usd", "instrument_role", "bottom_etf", "option_id", "underlying",
    "put_call", "strike", "expiration", "multiplier",
    "raw_bloomberg_position", "source_fund_option_contracts",
    "signed_contract_equivalents", "include_in_greeks", "greek_phase", "evidence_class",
    "valuation_status", "source_holding_date", "primary_source",
    "secondary_source", "inference_method", "parent_bottom_shares",
    "source_fund_net_value_usd", "target_bottom_nav_usd", "nav_evidence", "note",
]


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def number(value: object) -> float:
    return float(str(value).replace(",", ""))


def bbg_date(value: str) -> date:
    value = value.strip()
    return ((date(1899, 12, 30) + timedelta(days=int(value))) if value.isdigit()
            else datetime.fromisoformat(value).date())


def mkrow(fund: dict[str, str], **values: object) -> dict[str, object]:
    ticker = fund["Ticker"]
    row: dict[str, object] = {k: "" for k in COLUMNS}
    row.update({
        "valuation_date": AS_OF.isoformat(),
        "etf_ticker": ticker,
        "fund_name": fund["Fund Name"],
        "issuer": ISSUER[ticker],
        "strategy": fund["Strategy (preliminary)"],
        "aum_usd": round(number(fund["AUM (USD mn)"]) * 1_000_000, 2),
    })
    row.update(values)
    return row


def main() -> None:
    funds = read(BBG / "ETF_List.csv")
    if len(funds) != 20 or len({r["Ticker"] for r in funds}) != 20:
        raise ValueError("Expected the selected 20-fund Bloomberg ETF list")
    by_ticker = {r["Ticker"]: r for r in funds}
    if set(by_ticker) != set(ISSUER):
        raise ValueError("Issuer map and selected ETF list differ")

    raw_holdings: dict[str, list[dict[str, str]]] = {}
    bbg_options: dict[tuple[str, str], dict[str, str]] = {}
    bottom_shares: dict[tuple[str, str], float] = {}
    for ticker in by_ticker:
        holdings = read(BBG / "holdings" / f"{ticker}.csv")
        dates = {bbg_date(r["SECURITY_TYP.ID_DATE"]) for r in holdings}
        if dates != {AS_OF}:
            raise ValueError(f"{ticker}: expected 2026-11-20 Bloomberg holdings, got {dates}")
        raw_holdings[ticker] = holdings
        for h in holdings:
            if "Option" in h["SECURITY_TYP"]:
                key = (ticker, h["ID"])
                if key in bbg_options:
                    raise ValueError(f"Duplicate Bloomberg option holding: {key}")
                bbg_options[key] = h
            if ticker in ("BUFR", "BUFD") and h["SECURITY_TYP"] == "ETP":
                bottom = h["ID"].split()[0]
                bottom_shares[(ticker, bottom)] = number(h["id().position.POSITION"])
    if len(bottom_shares) != 24:
        raise ValueError("Expected 24 Bloomberg bottom-ETF share holdings")

    # Bloomberg option terms are a separate CSV. Fill down its ETF ticker and
    # join on (fund, security ID), retaining the source position without edits.
    terms = read(BBG / "Option_Book_Copy.csv")
    rows: list[dict[str, object]] = []
    direct_by_fund: dict[str, list[dict[str, object]]] = defaultdict(list)
    seen: set[tuple[str, str]] = set()
    ticker = ""
    for t in terms:
        ticker = t["ETF_Ticker"] or ticker
        key = (ticker, t["Option Security ID"])
        if ticker not in by_ticker or key not in bbg_options or key in seen:
            raise ValueError(f"Unmatched/duplicate Bloomberg option term: {key}")
        seen.add(key)
        h = bbg_options[key]
        raw_pos = number(h["id().position.POSITION"])
        divisor = 100 if ticker == "FNOV" and key[1] in FNOV_SHARE_EQUIVALENT_IDS else 1
        normalized = raw_pos / divisor
        expiry = datetime.strptime(t["Expiry"], "%m/%d/%Y").date()
        effective = normalized if expiry >= AS_OF and normalized else 0.0
        phase = ("pre_expiry" if expiry == AS_OF and normalized else
                 "both" if effective else "none")
        status = ("expired_at_baseline_close" if phase == "pre_expiry" else
                  "active_observed" if effective else "zero_reported_position")
        row = mkrow(
            by_ticker[ticker], instrument_role="direct_option",
            option_id=key[1], underlying=t["Underlying"].removesuffix(" US"),
            put_call="C" if t["Call / Put"].lower() == "call" else "P",
            strike=number(t["Strike"]), expiration=expiry.isoformat(),
            multiplier=number(t["Contract Size"]), raw_bloomberg_position=raw_pos,
            source_fund_option_contracts=normalized,
            signed_contract_equivalents=effective,
            include_in_greeks=int(bool(effective) and phase == "both"),
            greek_phase=phase,
            evidence_class="observed_bloomberg",
            valuation_status=status, source_holding_date=AS_OF.isoformat(),
            primary_source=f"data/sheets/holdings/{ticker}.csv",
            secondary_source="data/sheets/Option_Book_Copy.csv",
            inference_method="FNOV raw position / 100" if divisor == 100 else "Bloomberg reported position",
            note=("FNOV raw field appears share-equivalent; normalized by contract multiplier 100"
                  if divisor == 100 else "Observed on expiry date; intraday Greeks require a synchronized timestamp."
                  if phase == "pre_expiry" else ""),
        )
        rows.append(row)
        direct_by_fund[ticker].append(row)
    if len(seen) != 285 or seen != set(bbg_options):
        raise ValueError("Bloomberg option terms do not match all 285 holdings")

    # Issuer source book: 22 active buffer tranches (88 rows), one historical
    # DNOV tranche (4 rows), and KNG's next monthly call series (68 rows).
    issuer_options = read(WORK / "issuer_option_disclosures.csv")
    fund_values = {r["bottom_ticker"]: r for r in read(WORK / "issuer_fund_values.csv")}
    if len(issuer_options) != 160 or len(fund_values) != 24:
        raise ValueError("Issuer disclosure inputs changed; review the source ledger")
    by_source_fund: dict[str, list[dict[str, str]]] = defaultdict(list)
    for o in issuer_options:
        by_source_fund[o["fund_ticker"]].append(o)
    if len(by_source_fund["KNG"]) != 68 or len(by_source_fund["DNOV"]) != 4:
        raise ValueError("KNG/DNOV issuer source counts changed")
    if set(fund_values) != ((set(by_source_fund) - {"KNG"}) | {"FNOV"}):
        raise ValueError("Active buffer funds and valuation inputs differ")

    for bottom, value in fund_values.items():
        if bottom in {"FNOV", "DNOV"}:
            continue
        legs = by_source_fund[bottom]
        if (len(legs) != 4 or len({o["expiration"] for o in legs}) != 1
                or len({abs(number(o["signed_fund_contracts"])) for o in legs}) != 1
                or sum(number(o["signed_fund_contracts"]) > 0 for o in legs) != 2):
            raise ValueError(f"{bottom}: expected balanced four-leg issuer package")
        if {o["source_as_of"] for o in legs} != {value["source_as_of"]}:
            raise ValueError(f"{bottom}: issuer date mismatch")
        parent = "BUFR" if bottom.startswith("F") else "BUFD"
        shares = bottom_shares[(parent, bottom)]
        nav = number(value["nav_2026_11_20_usd"])
        source_assets = number(value["source_holdings_net_value_usd"])
        same_date = bottom == "FDEC" and value["source_as_of"] == AS_OF.isoformat()
        denominator = (number(value["official_net_assets_2026_11_20_usd"])
                       if same_date else source_assets)
        if source_assets <= 0 or denominator <= 0 or nav <= 0:
            raise ValueError(f"{bottom}: invalid source valuation")
        for o in legs:
            if date.fromisoformat(o["expiration"]) <= AS_OF:
                raise ValueError(f"{bottom}: carried expired issuer option")
            q = number(o["signed_fund_contracts"])
            estimated = q * shares * nav / denominator
            rows.append(mkrow(
                by_ticker[parent], instrument_role="fund_of_funds_lookthrough",
                bottom_etf=bottom, option_id=o["instrument_id"],
                underlying=o["underlying"], put_call=o["put_call"],
                strike=number(o["strike"]), expiration=o["expiration"],
                multiplier=100, source_fund_option_contracts=q,
                signed_contract_equivalents=round(estimated, 4), include_in_greeks=1,
                greek_phase="both",
                evidence_class="inferred_issuer_same_date" if same_date else "inferred_issuer_other_date",
                valuation_status="active_inferred", source_holding_date=o["source_as_of"],
                primary_source=o["source_url"], secondary_source=value["nav_url"],
                inference_method=("issuer contracts * parent shares * same-day NAV / same-day net assets"
                                  if same_date else
                                  "issuer contracts * parent shares * 11/20 NAV / issuer-source net holdings value"),
                parent_bottom_shares=shares, source_fund_net_value_usd=denominator,
                target_bottom_nav_usd=nav, nav_evidence=value["nav_evidence"],
                note=("Same-date ownership look-through; NAV rounded to cents" if same_date else
                      "Assumes fixed outcome-period four-leg structure and stable contracts per dollar NAV; "
                      "source date differs from valuation date. " + o["capture_note"]),
            ))

    # The November tranches remain in the 11/20 pre-expiry inventory. Convert
    # the parent's bottom-ETF shares to a fraction of the bottom fund's shares.
    # New outcome-period terms start Nov 23 and are never backdated.
    if len(direct_by_fund["FNOV"]) != 4:
        raise ValueError("Expected four FNOV Bloomberg option legs")
    fnov_value = fund_values["FNOV"]
    fnov_parent_shares = bottom_shares[("BUFR", "FNOV")]
    fnov_nav = number(fnov_value["nav_2026_11_20_usd"])
    fnov_assets = number(fnov_value["official_net_assets_2026_11_20_usd"])
    for old in direct_by_fund["FNOV"]:
        q = number(old["source_fund_option_contracts"])
        rows.append(mkrow(
            by_ticker["BUFR"], instrument_role="fund_of_funds_lookthrough",
            bottom_etf="FNOV", option_id=old["option_id"],
            underlying=old["underlying"], put_call=old["put_call"],
            strike=old["strike"], expiration=old["expiration"], multiplier=100,
            source_fund_option_contracts=q,
            signed_contract_equivalents=round(q * fnov_parent_shares * fnov_nav / fnov_assets, 4),
            include_in_greeks=0, greek_phase="pre_expiry",
            evidence_class="inferred_expiry_day_lookthrough",
            valuation_status="expired_at_baseline_close",
            source_holding_date=AS_OF.isoformat(), primary_source=old["primary_source"],
            secondary_source=fnov_value["nav_url"],
            inference_method="same-day FNOV option contracts * BUFR FNOV shares * FNOV 11/20 NAV / FNOV 11/20 net assets",
            parent_bottom_shares=fnov_parent_shares,
            source_fund_net_value_usd=fnov_assets, target_bottom_nav_usd=fnov_nav,
            nav_evidence=fnov_value["nav_evidence"],
            note="Same-day Bloomberg FNOV option package; pre-expiry only; intraday time/marks needed for Greeks.",
        ))
    dnov_value = fund_values["DNOV"]
    dnov_parent_shares = bottom_shares[("BUFD", "DNOV")]
    dnov_nav = number(dnov_value["nav_2026_11_20_usd"])
    dnov_assets = number(dnov_value["official_net_assets_2026_11_20_usd"])
    for o in by_source_fund["DNOV"]:
        if o["expiration"] != AS_OF.isoformat():
            raise ValueError("DNOV prior-period expiration changed")
        q = number(o["signed_fund_contracts"])
        rows.append(mkrow(
            by_ticker["BUFD"], instrument_role="fund_of_funds_lookthrough",
            bottom_etf="DNOV", option_id=o["instrument_id"],
            underlying=o["underlying"], put_call=o["put_call"],
            strike=number(o["strike"]), expiration=o["expiration"], multiplier=100,
            source_fund_option_contracts=q,
            signed_contract_equivalents=round(q * dnov_parent_shares * dnov_nav / dnov_assets, 4),
            include_in_greeks=0, greek_phase="pre_expiry",
            evidence_class="inferred_expiry_day_lookthrough",
            valuation_status="expired_at_baseline_close",
            source_holding_date=o["source_as_of"], primary_source=o["source_url"],
            secondary_source=dnov_value["nav_url"],
            inference_method="10/01 DNOV option contracts * BUFD DNOV shares * DNOV 11/20 NAV / DNOV 11/20 net assets",
            parent_bottom_shares=dnov_parent_shares,
            source_fund_net_value_usd=dnov_assets, target_bottom_nav_usd=dnov_nav,
            nav_evidence=dnov_value["nav_evidence"],
            note="Assumes 10/01 DNOV old package quantity remains on 11/20 before expiry; intraday time/marks needed.",
        ))

    # KNG normally writes the next monthly call on the third Friday. A later
    # issuer book is a dated post-roll proxy, with almost unchanged fund shares.
    kng_share_ratio = (3_339_049_825 / 50.96) / (3_447_346_717 / 52.61)
    for o in by_source_fund["KNG"]:
        q = number(o["signed_fund_contracts"])
        if (o["source_as_of"] != "2026-11-25" or o["expiration"] != "2026-12-18"
                or o["put_call"] != "C" or q >= 0):
            raise ValueError("KNG post-roll issuer disclosure changed")
        rows.append(mkrow(
            by_ticker["KNG"], instrument_role="post_roll_proxy",
            option_id=o["instrument_id"], underlying=o["underlying"],
            put_call="C", strike=number(o["strike"]), expiration=o["expiration"],
            multiplier=100, source_fund_option_contracts=q,
            signed_contract_equivalents=round(q * kng_share_ratio, 4),
            include_in_greeks=0, greek_phase="post_roll",
            evidence_class="inferred_issuer_post_roll",
            valuation_status="unconfirmed_at_baseline_close",
            source_holding_date=o["source_as_of"],
            primary_source=o["source_url"],
            secondary_source="https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=KNG",
            inference_method="11/25 contracts * (11/20 net assets / 11/20 NAV) / (11/25 net assets / 11/25 NAV)",
            note="Monthly call roll inferred from issuer methodology; actual 11/20 trade time and precise book unobserved.",
        ))

    # Preserve all 20 ETF metadata rows, but no invented JEPI/JEPQ contracts.
    eln_disclosures = {
        "JEPI": "https://www.sec.gov/Archives/edgar/data/1485894/000207169126029230/JPMEPIETF.htm",
        "JEPQ": "https://www.sec.gov/Archives/edgar/data/1485894/000207169126029202/JPMNEPIETF.htm",
    }
    for ticker, historical_sec_url in eln_disclosures.items():
        rows.append(mkrow(
            by_ticker[ticker], instrument_role="unresolved_eln",
            include_in_greeks=0, evidence_class="scope_unresolved",
            valuation_status="unresolved_not_zero", source_holding_date=AS_OF.isoformat(),
            primary_source=f"data/sheets/holdings/{ticker}.csv",
            secondary_source=historical_sec_url,
            inference_method="No current ELN option terms observed; no synthetic contract inserted",
            note="The earlier SEC ELNs matured before November 20; current embedded option legs and notional are unobserved.",
        ))

    # A fund that is permitted to be ignored must remain visible as excluded,
    # never silently become a zero option position.
    rows.append(mkrow(
        by_ticker["ACYN"], instrument_role="excluded_opaque_swap",
        signed_contract_equivalents="", include_in_greeks=0,
        evidence_class="scope_exclusion", valuation_status="excluded_not_zero",
        source_holding_date=AS_OF.isoformat(),
        primary_source="data/sheets/holdings/ACYN.csv",
        secondary_source="https://www.ftportfolios.com/Funds/ETF/Prospectus/ACYN",
        inference_method="Project 10 permits omission of opaque swap option terms",
        note="Autocall/OTC swap structure cannot be reduced to observed vanilla legs; AUM remains in sample list.",
    ))

    if len(rows) != 452 or {r["etf_ticker"] for r in rows} != set(by_ticker):
        raise ValueError("Final table must cover all 20 ETFs and 452 audit rows")
    active = [r for r in rows if r["include_in_greeks"]]
    if len(active) != 252:
        raise ValueError(f"Expected 252 baseline Greek inputs, got {len(active)}")
    for r in active:
        expiry = date.fromisoformat(str(r["expiration"]))
        if (expiry <= AS_OF or r["greek_phase"] != "both"
                or number(r["signed_contract_equivalents"]) == 0
                or number(r["strike"]) <= 0 or number(r["multiplier"]) <= 0):
            raise ValueError(f"Invalid active input: {r['etf_ticker']} {r['option_id']}")
    if any(r["include_in_greeks"] and r["greek_phase"] != "both" for r in rows):
        raise ValueError("Non-baseline phase entered Greek input")
    rows.sort(key=lambda r: (list(by_ticker).index(str(r["etf_ticker"])),
                             str(r["instrument_role"]), str(r["bottom_etf"]),
                             str(r["expiration"]), str(r["option_id"])))
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    counts = Counter(str(r["evidence_class"]) for r in active)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: {len(rows)} rows, 20 ETFs; "
          f"{len(active)} baseline Greek inputs in 15 ETFs; evidence={dict(counts)}")


if __name__ == "__main__":
    main()
