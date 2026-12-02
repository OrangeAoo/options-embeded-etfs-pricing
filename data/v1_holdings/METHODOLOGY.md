# Project 10: ETF option holdings data

## Rebuild and scope

Run `python scripts/build_etf_holdings_v1.py` from the repository root. The script reads the Bloomberg CSVs in `data/sheets/` and two frozen issuer inputs in this directory, then writes `etf_holdings_2026_11_20.csv`. It uses the Python standard library and makes no network requests.

The table has **452 rows for 20 ETFs**. Its valuation convention is **November 20, 2026, after that day's option expirations**. The **252 rows with `include_in_greeks=1`** represent still-live option legs in 15 ETFs and feed the market-input and Greek calculations. The other rows retain expired legs, later-disclosed KNG calls, zero positions, and product-level coverage statuses. Each row carries its source date, source path or URL, and inference method.

| Input | Contents |
|---|---|
| `data/sheets/ETF_List.csv` | The supplied 20-ETF list, names, strategies, and AUM |
| `data/sheets/holdings/<ETF>.csv` | November 20 Bloomberg position files for each ETF |
| `data/sheets/Option_Book_Copy.csv` | Bloomberg contract IDs, underlyings, call/put flags, strikes, expirations, and multipliers |
| `issuer_option_disclosures.csv` | 160 frozen First Trust option rows: 88 live underlying-fund legs, four DNOV expired-period legs, and 68 later-disclosed KNG calls |
| `issuer_fund_values.csv` | Source-period fund values and November 20 NAV inputs for 22 live underlying funds plus FNOV and DNOV |

The AUM values are carried through from `ETF_List.csv`. That file attributes AUM to `ETFpool.xlsx`, which is not in the repository and has no recorded observation date. The script does not rerank the supplied 20 ETFs or label those AUM values as November 20 closing AUM.

## Direct Bloomberg positions

The script joins each Bloomberg holding to `Option_Book_Copy.csv` by ETF and Bloomberg contract ID. All **285** Bloomberg option rows match: **164** have nonzero positions expiring after November 20, **74** have nonzero positions expiring that day, and **47** have zero positions. Only the first group enters the after-expiration baseline. The dated position files have no intraday timestamp.

The signed contract position is taken directly from Bloomberg except for two FNOV long legs, `BBG01YQ74700 Equity` and `BBG01YQ74CT8 Equity`. Their `POSITION` values are 3,100,400 each, while the paired short legs are −31,004 each and all four contract multipliers are 100. The script divides those two long positions by 100 to obtain **31,004 contract equivalents** each, retaining the raw figures alongside the adjustment. These FNOV legs expire on November 20 and remain in the audit rows.

BOXX contract IDs and positions come from Bloomberg. The reported option market values are inconsistent with the fund scale, so the holdings build does not derive BOXX contract counts or notional from those values. Contract-level underlyings are SPY and QQQ, as shown by the option IDs, rather than the preliminary SPX label in the ETF list.

## BUFR and BUFD: look-through to underlying ETFs

The November 20 Bloomberg files record **12 underlying ETF share positions** for each parent fund. The issuer's [BUFR holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=BUFR) and [BUFD holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=BUFD) pages identify the fund-of-funds structures. The parents do not directly hold the underlying funds' option contracts; the table reports **economic contract equivalents** based on their ownership shares.

The underlying funds use four-leg FLEX SPY packages: a long deep-in-the-money call, a long put, a short lower-strike put, and a short upper-strike call. The issuer's [target-outcome product brief](https://www.ftportfolios.com/LoadContent/gc4d1pbagway) describes the option-based outcome structure. Actual contract IDs, signs, strikes, expirations, quantities, disclosure dates, and source URLs are frozen row by row in `issuer_option_disclosures.csv`.

For the 22 underlying funds with live November 20 options, these are the issuer holdings snapshots used. The linked holdings pages are live pages; **the date in the table is the date of the record frozen in our CSV**, and a later visit can display a different snapshot. November 20 NAV sources are linked separately.

| BUFR fund | Holdings date | Sources | BUFD fund | Holdings date | Sources |
|---|---|---|---|---|---|
| FJAN | Oct 16 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FJAN) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FJAN) | DJAN | Oct 23 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DJAN) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DJAN) |
| FFEB | Oct 23 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FFEB) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FFEB) | DFEB | Oct 1 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DFEB) · NAV fallback |
| FMAR | Nov 19 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FMAR) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FMAR) | DMAR | Aug 31 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DMAR) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DMAR) |
| FAPR | Oct 16 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FAPR) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FAPR) | DAPR | Oct 23 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DAPR) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DAPR) |
| FMAY | Nov 13 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FMAY) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FMAY) | DMAY | Nov 13 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Print=Y&Ticker=DMAY) · NAV fallback |
| FJUN | Oct 16 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FJUN) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FJUN) | DJUN | Oct 2 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DJUN) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DJUN) |
| FJUL | Oct 26 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FJUL) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FJUL) | DJUL | Oct 23 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DJUL) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DJUL) |
| FAUG | Nov 19 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FAUG) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FAUG) | DAUG | Oct 30 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DAUG) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DAUG) |
| FSEP | Nov 18 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FSEP) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FSEP) | DSEP | Nov 23 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DSEP) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DSEP) |
| FOCT | Nov 6 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FOCT) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FOCT) | DOCT | Nov 24 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DOCT) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DOCT) |
| FDEC | Nov 20 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FDEC) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FDEC) | DDEC | Nov 23 | [Holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DDEC) · [NAV](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DDEC) |

All dates in the table are in **2026**. The later DSEP, DOCT, and DDEC snapshots identify option structures already in the same outcome period; they do not directly observe November 20 quantities. The DMAY November 13 holdings were captured from an indexed First Trust page on November 30; `capture_note` records that source limitation. Older snapshots, especially DMAR's August 31 record, provide progressively weaker estimates of the November 20 contract count.

The contract types, strikes, and expirations are carried from those disclosures because the identified FLEX package remains associated with its outcome period. Quantities are rescaled to the parent's November 20 ownership:

```text
parent contract equivalents
  = signed underlying-fund contracts at disclosure
  × parent shares of the underlying fund on November 20
  × underlying-fund NAV on November 20
  / underlying-fund net holdings value at disclosure
```

The denominator is the sum of the disclosed option and cash market values, used as an approximation to source-date fund assets. This scaling assumes a stable number of option contracts per dollar of fund assets during the outcome period. Flows, rebalancing, and NAV changes can alter the actual November 20 count. These 84 legs are marked `inferred_issuer_other_date`.

**FDEC** is the same-date exception. Its [November 20 holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FDEC) show 17,988 contracts per leg, and its [price history](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FDEC) shows NAV **$52.38** and net assets **$1,257,155,618**. Bloomberg gives BUFR **16,526,138** FDEC shares. Each leg is scaled as `17,988 × 16,526,138 × 52.38 / 1,257,155,618 = 12,385.9895` signed contract equivalents. These four rows are `inferred_issuer_same_date`. Fractional equivalents express the ownership share of an underlying fund's risk.

For most other funds, November 20 NAV comes from each linked First Trust price-history page. The DFEB and DMAY NAV values could not be obtained from those pages; the script uses the Bloomberg parent position's reported market value divided by shares, giving **$50.18** and **$46.31**, respectively. `nav_evidence=bloomberg_parent_implied_price_fallback` marks them.

## Expiry and KNG roll handling

The [FNOV fund page](https://www.ftportfolios.com/retail/etf/etfsummary.aspx?Ticker=FNOV) and [First Trust outcome-period schedule](https://www.ftportfolios.com/retail/etf/TargetOutcomeNewAndUpcoming.aspx) place the old November outcome period's end on **November 20** and the next period's start on **November 23**. FNOV's four November 20 legs are directly observed in Bloomberg. BUFR's four FNOV look-through legs use the Bloomberg FNOV contracts, parent FNOV shares, and [FNOV's November 20 NAV of $55.32 and net assets of $2,122,780,181](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=FNOV).

BUFD's four DNOV look-through legs use the [October 1 DNOV holdings disclosure](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=DNOV), parent DNOV shares from Bloomberg, and [DNOV's November 20 NAV of $49.56 and net assets of $731,033,497](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=DNOV). This proxy also assumes the old-period DNOV fund-level contract count was unchanged through November 20. The eight parent look-through legs and FNOV's four direct legs are `pre_expiry`, `include_in_greeks=0` in the after-expiration baseline. The new FNOV and DNOV period starts November 23 and is not assigned to November 20.

The [KNG prospectus](https://www.ftportfolios.com/Funds/ETF/Prospectus/KNG) says its index generally writes monthly covered calls on the third Friday, typically expiring the following third Friday. November 20, 2026 was the third Friday. Bloomberg lists **66 old calls expiring that day**. The [First Trust KNG holdings page](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=KNG) is dated **November 25** and lists **68 short calls expiring December 18**. The table retains both sets: the old 66 as `pre_expiry`, and the later-disclosed 68 as `post_roll`.

For the later-disclosed KNG calls, the script estimates November 20 contract equivalents using a fund-share ratio:

```text
estimated November 20 contracts
  = November 25 disclosed contracts
  × (November 20 net assets / November 20 NAV)
  / (November 25 net assets / November 25 NAV)
```

Both date inputs come from [First Trust's KNG price history](https://www.ftportfolios.com/Retail/Etf/EtfPriceHistory.aspx?Ticker=KNG); the ratio is about **0.99994662**. This estimates scale only. The Bloomberg holding record is dated November 20 without an intraday time, while the issuer disclosure establishes the new calls only by November 25. Their exact entry time and November 20 closing quantities are therefore unknown. Both KNG groups have `include_in_greeks=0` in the current after-expiration baseline. The old calls' remaining option Greeks are zero under that convention; the existence and size of new KNG exposure at that time remain unresolved.

## Unresolved ELNs, excluded swap, and aggregation

The November 20 Bloomberg files for JEPI and JEPQ contain stock positions but no terms for their embedded ELN options. The [JEPI September 30 SEC schedule](https://www.sec.gov/Archives/edgar/data/1485894/000207169126029230/JPMEPIETF.htm) lists ELNs at **13.7%** of assets, and the [JEPQ schedule](https://www.sec.gov/Archives/edgar/data/1485894/000207169126029202/JPMNEPIETF.htm) lists **15.4%**. Those specific notes matured by early November. The issuer's [JEPI strategy document](https://am.jpmorgan.com/content/dam/jpm-am-aem/americas/us/en/literature/fund-story/STO-JEPI.pdf) and [JEPQ strategy document](https://am.jpmorgan.com/content/dam/jpm-am-aem/americas/us/en/literature/fund-story/STO-JEPQ.pdf) describe index-call exposure, but do not supply the November 20 embedded strikes, expirations, and contract notionals. Each ETF therefore has one `unresolved_eln` status row, with no invented option contract.

The [ACYN prospectus](https://www.ftportfolios.com/Funds/ETF/Prospectus/ACYN) describes exposure through swaps referencing synthetic autocallable contracts. The Bloomberg file contains Treasury and cash positions but no contract-level barrier, observation-date, or payoff terms for a vanilla-option decomposition. ACYN has one `excluded_opaque_swap` status row under the project's opaque-swap exclusion. The ELN and swap status rows have empty Greek inputs; their actual economic exposures are not assigned zero.

FNOV itself is in the 20-ETF list, and BUFR also owns FNOV. An intraday, pre-expiry sum of direct FNOV and BUFR look-through legs would count part of the same underlying risk twice. FNOV's direct and BUFR look-through November legs both expire out of the current after-expiration calculation.

Final counts are **252 live baseline legs** (164 direct Bloomberg, 84 other-date look-through, four same-date look-through), **82 pre-expiry legs**, **68 later-disclosed KNG legs**, **47 Bloomberg zero-position rows**, and **three ELN/swap status rows**. The fields `evidence_class`, `source_holding_date`, `primary_source`, `secondary_source`, `inference_method`, and `nav_evidence` carry the row-level processing trail.
