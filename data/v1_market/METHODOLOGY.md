# Project 10: option market inputs

## Rebuild and coverage

Run these commands from the repository root:

```powershell
python scripts/build_etf_holdings_v1.py
python scripts/build_option_market_inputs_v1.py
python scripts/build_dollar_greeks_v1.py
```

`option_market_inputs_2026_11_20.csv` has **252 rows for 15 ETFs**, matching the holdings rows with `include_in_greeks=1`. The valuation convention is **November 20, 2026, after that day's option expirations**. The output provides one row of market inputs per live option contract equivalent; the downstream Greek script writes the option and ETF dollar-exposure tables.

The build reads CSVs and uses the Python standard library. The supplied Bloomberg workbook `Project10_IV_By_Underlying.xlsx` was frozen into `data/sheets/Bloomberg_IV_Snapshot_2026_11_20.csv` by `python scripts/export_iv_workbook_csv.py`. That CSV contains 273 IV records from 70 workbook sheets. Rebuilding the dated tables uses the frozen CSV; refreshing the workbook snapshot requires running the export script first.

| Input | Role |
|---|---|
| [ETF holdings table](../v1_holdings/etf_holdings_2026_11_20.csv) | Option ID, ETF, position sign and size, strike, expiry, underlying, and row-level holding evidence; [processing details](../v1_holdings/METHODOLOGY.md) |
| `data/sheets/Option_Book_Copy.csv` | Bloomberg contract terms and `IV_MID` |
| `data/sheets/Underlying_Market_Copy.csv` | Bloomberg November 20 `PX_LAST` and available dividend yields |
| `data/sheets/holdings/<ETF>.csv` | Bloomberg option market values used where IV is solved from price |
| `data/sheets/Bloomberg_IV_Snapshot_2026_11_20.csv` | Bloomberg contract IVs and SPX volatility grid frozen from the supplied workbook |
| `treasury_curve_2026_11_20.csv` | [U.S. Treasury November 20 nominal par-yield curve](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?field_tdr_date_value=2026&type=daily_treasury_yield_curve) |

## Price, time, dividend yield, and rate

**Underlying price.** All 252 `spot_usd` values use the November 20 Bloomberg `PX_LAST` table. BFB is matched to the table's `BF/B US` identifier. `spot_source` and `spot_date` identify that input for every row.

**Time.** `days_to_expiry` is the calendar-day difference between expiry and November 20, and `time_to_expiry_years = days_to_expiry / 365`. Every included option expires after the valuation date. The same-day expiry records are kept in the [holdings audit table](../v1_holdings/METHODOLOGY.md), outside this market-input table.

**Dividend yield.** Bloomberg supplies 212 of the 252 yields, converted from percentage points to decimal units. For 21 SPX rows, the script uses the same Bloomberg table's SPY distribution yield of **1.0953%**; for three NDX rows, it uses QQQ's **0.494%**. The remaining 16 rows have no available yield in that file and use a zero-dividend model input. `dividend_source` identifies each direct value or proxy. The SPY/QQQ yields proxy index dividend assumptions; a zero input is a modeling assumption, not a finding that the security pays no dividends.

**Risk-free rate.** The frozen [U.S. Treasury curve](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?field_tdr_date_value=2026&type=daily_treasury_yield_curve) has 1, 1.5, 2, 3, 4, 6, and 12-month nominal par yields of **4.19%, 4.26%, 4.28%, 4.32%, 4.32%, 4.38%, and 4.51%**. The script linearly interpolates yields by calendar maturity, uses the one-month point below the grid, and the 12-month point above it. There are 117 below-grid, 133 inside-grid, and two above-grid rows. `rate_method` records the treatment. Using a par yield directly as the Black–Scholes continuously compounded rate is a rate-convention approximation.

## Implied volatility selection

`iv_decimal` is expressed per 1.00 volatility, so a 30% IV is stored as `0.30`. The script applies these methods in order; the counts are mutually exclusive:

| Rows | `iv_method` | Processing |
|---:|---|---|
| 139 | `exact_contract_bloomberg_crosschecked` | Match the Bloomberg `Option_Book_Copy.csv` `IV_MID` to the same contract ID and November 20 quote date in the independent Bloomberg workbook snapshot. The script rejects differences above 0.1 volatility percentage points. |
| 6 | `exact_contract_bloomberg_snapshot_date_assumed` | Use exact-contract `IV_MID` where the original option-book CSV lacks an IV timestamp and the workbook has no independent matching row. The November 20 date follows the working snapshot convention and is marked `2026-11-20_assumed_from_workbook`. |
| 10 | `BSM_inverse_of_Bloomberg_reported_market_value` | Divide November 20 Bloomberg reported option market value by signed contracts and multiplier to obtain a per-share option price, then solve European Black–Scholes–Merton IV by bisection using the row's spot, time, rate, and dividend yield. The script accepts positive prices inside model price bounds and resulting IV between 3% and 200%. These rows mainly involve GPIX, GPIQ, HELO, and BALT. `observed_option_premium_usd` retains the inverted price. |
| 89 | `SPX_index_surface_logm_total_variance` | For missing contract IVs, interpolate the same-day Bloomberg SPX grid across log strike/spot moneyness and total variance `IV² × T` across maturities. SPY options use SPX as a related-index proxy. Outside-grid points use the nearest boundary; `iv_boundary` identifies 31 below-strike-grid and 12 above-strike-grid rows. |
| 8 | `box_spread_common_atm_index_proxy` | BOXX legs receive a common, same-expiry ATM IV from the relevant index surface. The value supplies a consistent numerical input for the four-leg box and is not a leg-specific market quote. |

Thus **145 rows use Bloomberg exact-contract IV**, 10 use IV inverted from Bloomberg reported option values, and 97 use surface or box proxies. The inversion depends on the European pricing model; the SPX proxy depends on the index relationship and grid boundaries. `iv_source`, `iv_source_date`, `iv_method`, `iv_reference_ids`, and `iv_boundary` retain the distinction for every row. All 252 rows have `input_status=primary_iv_ready`, meaning the model inputs are populated; the evidence type remains visible in those fields.

## Contract style and downstream calculation

The workbook's exact-contract exercise style is used when present. The [BALT summary prospectus](https://www.innovatoretfs.com/pdf/balt_summary_prospectus.pdf) specifies European-style FLEX contracts. First Trust's [target-outcome product brief](https://www.ftportfolios.com/LoadContent/gc4d1pbagway) describes European-style options for that product family, so BUFR/BUFD look-through legs are marked `European_product_family`. Other rows without specific terms remain `unknown_or_American` or `European_assumed` according to the underlying and available evidence.

The downstream [Greek calculation script](../../scripts/build_dollar_greeks_v1.py) applies **European Black–Scholes–Merton to all 252 rows**, including those whose exercise style is not individually confirmed. It uses each row's `spot_usd`, `strike`, `time_to_expiry_years`, `rate_decimal`, `dividend_yield_decimal`, and `iv_decimal`. Signed ETF-side dollar Gamma is the first-order change in dollar Delta for a 1% underlying-price move; signed dollar Vega is the value change for a one-percentage-point IV increase.

## Excluded holdings

The [holdings methodology](../v1_holdings/METHODOLOGY.md) documents the excluded records and links their source disclosures. The 82 November 20 expiry legs are `pre_expiry` audit rows and have no remaining option Gamma/Vega under the after-expiration convention. KNG's 68 December calls are observed only in its [November 25 issuer holdings](https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=KNG); their November 20 closing presence and size cannot be established, so they are `post_roll` audit rows, not market-input rows. The September 30 [JEPI](https://www.sec.gov/Archives/edgar/data/1485894/000207169126029230/JPMEPIETF.htm) and [JEPQ](https://www.sec.gov/Archives/edgar/data/1485894/000207169126029202/JPMNEPIETF.htm) SEC schedules identify ELNs that matured before the valuation date; current embedded option terms are unavailable. The [ACYN prospectus](https://www.ftportfolios.com/Funds/ETF/Prospectus/ACYN) describes a swap referencing synthetic autocallable contracts, for which contract-level vanilla-option inputs are unavailable. Those products have coverage-status rows in the holdings and ETF-level output, without constructed market-input rows.

If verified November 20 contract quotes become available, `data/v1_market/supplemental_option_quotes.csv` can be added with the same columns as the frozen Bloomberg IV snapshot. The build validates contract IDs and quote dates. Changing the valuation date or including KNG's later calls also requires a correspondingly dated holdings snapshot.
