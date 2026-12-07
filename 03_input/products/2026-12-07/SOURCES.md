# Product data snapshot – 28 Oct 2026

Sample data for development and the course project. **Not for investment decisions.**

| File | Rows | Source | Retrieved | Notes |
|---|---|---|---|---|
| `fixed_deposits.csv` | 1,968 (product × term × minimum-amount tier) | [finanzfluss.de Festgeld-Vergleich](https://www.finanzfluss.de/vergleich/festgeld/), page data (Nuxt payload); data originally from **Biallo** (`biallo_id`) | 28 Oct 2026 | 338 offers, 12+ countries. `source_status` = CMS status ("draft" offers also feed the page headline). Fees not in source, so assumed 0. Biallo affiliate links deliberately **not** copied. |
| `call_money.csv` | 147 | [finanzfluss.de Tagesgeld-Vergleich](https://www.finanzfluss.de/vergleich/tagesgeld/), same method | 28 Oct 2026 | 54 offers have a promotional rate (rate, months, target customers). |
| `bunds.csv` | 77 listed federal securities (inflation-linked excluded) | [Deutsche Bundesbank reference prices & yields](https://www.bundesbank.de/de/service/bundeswertpapiere/kurse-und-renditen) (monthly XLSX, one sheet per trading day) + [Finanzagentur list of outstanding securities](https://www.deutsche-finanzagentur.de/bundeswertpapiere/handel/umlaufende-bundeswertpapiere) (XLSX, security type) | 28 Oct 2026 | Official, free. Yield = Bundesbank yield on the reference price. |
| `yield_curve_bundesbank.csv` | 10 (1–10 years) | [Bundesbank SDMX API](https://www.bundesbank.de/en/statistics/time-series-databases/help-for-sdmx-web-service), series BBSIS …ZAR.ZI… "yields on listed Federal securities with annual coupon payments" | 28 Oct 2026 | Free, no key. **Relabelled as par yields** (column `par_yield_pct`; earlier wrongly called zero yields). The engine bootstraps zero rates from them for the static-curve base case. |
| `swap_curve_estr_sample.csv` | 11 (1M–10Y; 6Y and 9Y not quoted) | [BlueGamma €STR swap rates](https://www.bluegamma.io/swap-rates/estr-swap-rates), page table "Live" column | 11 Nov 2026 (page dated 11 Nov 2026, 16:30 London) | **Sample values**: third-party indicative mids ("built from interdealer broker and exchange quotes"), not licensed market data; no day count stated on the page. Assumed: ≤ 6M money-market (simple, ACT/360), ≥ 1Y annual fixed vs €STR. Dated two weeks after the product snapshot. Used only for the path of floating rates (call money, parked payouts, money-market ETFs) under "rates implied by today's market". |
| `tm_etfs.csv` | 11 target-maturity ETFs | Issuer pages ([Amundi](https://www.amundietf.de/de/professionell/etf-strategien/laufzeit-etfs), [iShares 2027 Corp](https://www.ishares.com/uk/individual/en/products/332475/ishares-ibonds-dec-2027-term-corp-ucits-etf), [iShares 2028 Italy](https://www.ishares.com/uk/individual/en/products/338580/ishares-ibonds-dec-2028-term-italy-govt-bond-ucits-etf)), Deutsche Börse, comparison sites | 26–28 Oct 2026 | Curated by hand. **Gaps (YTM, TER) are left empty, never guessed.** No euro government-bond iBonds/Xtrackers fund was found. Corporate funds carry credit risk. |
| `brokers.csv` | 5 | Comparison sites (2026) + **sample values** | 28 Oct 2026 | Numeric fee columns (fixed, %, min, max, free-from amount, custody) plus interest on cash (`cash_rate_pct`, `cash_rate_cap_eur`, frequency, tax, insurance) and `min_bond_order_eur`. Every broker is assumed to offer every Bund and ETF in the data. Columns listed in `sample_fields` are **sample values that resemble real conditions** and must be checked against the price lists; `verified = no` for all. |
| `demo_fixed_deposits.csv`, `demo_call_money.csv` | ~107 / ~10 | Reduced subset of the two files above, built by `manage.py build_demo_products` | 28 Oct 2026 | **Committed** demo subset: per term the best offers rated ≥ A-, the best with automatic tax deduction, and two below the floor (to show the filter). Used when the full files are absent. |
| `etfs.csv` | 49 target-maturity and money-market ETFs | Built by `manage.py build_demo_products` from the local ETF universe and Amundi factsheets | 28 Oct 2026 | **Committed.** Issuer facts (ISIN, name, TER, YTM, average rating, duration, maturity) plus our own `eligible` / `eligibility_reason` / `eligibility_as_of`, recomputed from the data on every build (plan §3a). No Finanzfluss rating or government-share figures. |

## Backtest data (`03_input/backtest/`)
| File | Source | Notes |
|---|---|---|
| `rates_monthly.csv` | ECB Data Portal: MFI interest-rate statistics for Germany, households, new business (`MIR.M.DE.B.L21.A…`, `L22.F…`, `L22.G…`); €STR (`EST.B.EU000A2X2A25.WT`, monthly average); Deutsche Bundesbank Bund zero-coupon yields 1y/2y (`BBSIS.M.I.ZAR.ZI…R01XX/R02XX`) | Official, free. Refresh with `manage.py backtest --fetch`. |
| `results.csv`, `summary.json` | computed | One row per start month and horizon. |

## Licensing caveat
- **Finanzfluss/Biallo:** this is a one-off snapshot for a non-public university project, kept in a private repository. `robots.txt` allows the comparison pages. A production product needs a **licensed feed** (e.g. Biallo or FMH data licences, or the product feeds of affiliate networks/platforms) because of the EU database right (§ 87b UrhG).
- **Bundesbank, Finanzagentur and ECB data:** official publications, free to use with attribution (verify the exact terms before production use).

## Update 28 Oct 2026: bond and money-market ETFs (local only, not in git)
| File (in `03_input/products/raw/`, git-ignored) | Rows | Source | Notes |
|---|---|---|---|
| `etf_universe_2026-10-28.csv` | 142 bond and money-market ETFs (29 target maturity, 20 money market, 18 short duration, 36 government, 39 other) | Finanzfluss ETF detail pages (`/informer/etf/<isin>/`, allowed by robots.txt), ~330 requests at ~1 req/s. ISINs come from Finanzfluss guide pages (Geldmarkt-ETFs, iBonds) plus known product families. | Fields: TER, distribution, replication, volume, domicile, partial exemption, rating and maturity breakdown, government share, Xetra ticker, exchanges, **brokers offering a savings plan**. `current_yield` is coupon/price, **not** yield to maturity. |
| `finanzfluss_etf/2026-10-28/*.json` | 325 raw page payloads | as above | Raw data, kept local for re-normalisation. |
| `issuers/2026-10-28/ishares_datapoints.json` | 87 iShares product pages | iShares DE product pages (from the iShares product sitemap) | YTM = "yield to worst" (= YTM for non-callable bonds), as of 26 Oct 2026. |
| `issuers/2026-10-28/amundi_factsheets.json` | 14 Amundi factsheets | Amundi monthly factsheets (issuer PDFs) | YTM, modified duration, average rating, as of 30 Sep 2026. Money-market factsheets publish no YTM. |

The Finanzfluss ETF **search API** (`api.finanzfluss.de`) forbids crawlers in its robots.txt (`Disallow: /`), so it was **not** used. Xtrackers loads its fund data only client-side, so its YTMs are missing. YTMs are gross of TER (deduct the TER for net yield). Money-market ETFs earn roughly €STR (see `estr_ecb.csv`, ECB Data Portal) ± index spread − TER.

**Correction:** in `tm_etfs.csv` (the earlier manual list), the Amundi Fixed Maturity 2028 Euro Government Bond Broad fund's ISIN with a published factsheet is **LU2780871401** (LU2780871310 gives 404). `tm_etfs.csv` is superseded by `etf_universe_2026-10-28.csv`.

## Refresh 2026-11-22 (automatic, `manage.py refresh_bunds`)
Retrieved 2026-11-22 12:35. Copied unchanged from `2026-11-22/`: every file except the three below (deposits and call money keep their own `as_of`).

| File | Source | Data as of |
|---|---|---|
| `bunds.csv` (77 securities) | Deutsche Bundesbank reference prices ([2026-11-excel-data.xlsx](https://www.bundesbank.de/resource/blob/972722/ef0b4f60508293f7aca70fa2216b1b45/472B63F073F071307366337C94F8C870/2026-11-excel-data.xlsx)) + Finanzagentur list of outstanding securities (security type) | 2026-11-20 |
| `yield_curve_bundesbank.csv` (1–10 years) | Bundesbank SDMX API, BBSIS …ZAR.ZI… | 2026-11-20 |
| `estr_ecb.csv` | ECB Data Portal, EST.B.EU000A2X2A25.WT | 2026-11-19 |

## Refresh 2026-12-07 (automatic, `manage.py refresh_bunds`)
Retrieved 2026-12-07 18:06. Copied unchanged from `2026-11-22/`: every file except the three below (deposits and call money keep their own `as_of`).

| File | Source | Data as of |
|---|---|---|
| `bunds.csv` (77 securities) | Deutsche Bundesbank reference prices ([2026-12-excel-data.xlsx](https://www.bundesbank.de/resource/blob/972720/6ce0506884e6f77b80a0d0a1b8461e68/472B63F073F071307366337C94F8C870/2026-12-excel-data.xlsx)) + Finanzagentur list of outstanding securities (security type) | 2026-12-07 |
| `yield_curve_bundesbank.csv` (1–10 years) | Bundesbank SDMX API, BBSIS …ZAR.ZI… | 2026-12-07 |
| `estr_ecb.csv` | ECB Data Portal, EST.B.EU000A2X2A25.WT | 2026-12-04 |
