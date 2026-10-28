# Development plan – product data & ladder optimizer (v5: taxes + disclaimer)

> **Status (28 Oct 2026):** 4a, 4b, 4c and 4e are implemented and tested. **Ladder v2** (reviewed with Marius, finance
> professor) is implemented: tranche-based planned ladder, static-curve base case, EDF allocation with priority
> protection, guaranteed planned payments, after-tax sizing, current-account ledger, flow charts with alternatives,
> broker call money (sample conditions). Plan: `~/.claude/plans/as-stated-in-this-replicated-aho.md`. 127 tests.
> Later: simplex test oracle, backtest redesign (HAC, investable legs, EONIA splice), rate scenarios. 4d is next.
> Not done yet from 4a: verifying 2 brokers against their price lists, the spot-check of draft deposit rows.
> Added during the build: target-maturity ETFs must be listed on a German exchange (the Amundi Gov Broad 2027/2029/2030
> Acc classes are listed only in Paris per the listing data). Backtest results: see "How we rank" and `03_input/backtest/`.

## Context
Goals, budget and planned payments are captured. `build_ladder()` in `planner/engine.py` is still a stub. This plan adds:
- the product data model
- the optimizer
- a data pipeline
- a backtest for the kill criterion
- affiliate links that can't bias the results (business model)

Data: a committable snapshot in `03_input/products/2026-10-28/`. Third-party data stays **local only** in `03_input/products/raw/` (git-ignored). See `SOURCES.md`.

**Scope being built:** 4a–4c, then 4e. 4d (refresh pipeline) comes later. Both former proposals are now decided: 25 % BBB cap, €25 new-account hurdle.

## Evidence so far (horizon-matched, from 28 Oct 2026)
Basis and assumptions:
- **Filters:** country rating ≥ A-, minimum ≤ €5,000, deposit insurance known.
- **All yields are effective annual.**
- **Deposit:** the best deposit for the nearest term that matures **on or before** the horizon, never a longer one. The remaining months earn base call money (3.05 %).
- **ETF:** issuer YTM − 0.09 % TER − 0.07 % one-off buy cost, annualised. The buy cost assumes €1 order fee + 0.05 % half-spread on €5,000.
- **Dates and rates:** ETF YTMs are as of 30 Sep, all other data as of 28 Oct. Call money is assumed to stay flat.

| Horizon | Deposit | Bund zero yield | Gov target-maturity ETF (net) | Deposit − call money | ETF − call money |
|---|---|---|---|---|---|
| Dec 2027 (14 m) | 3.52 % (12 m at 3.60 %) | 2.97 % | 2.78 % (German Bund 2027) | +0.47 pp | −0.27 pp |
| Dec 2028 (26 m) | 3.56 % (24 m at 3.60 %) | 3.09 % | 3.25 % (Gov Broad 2028) | +0.51 pp | +0.20 pp |
| Dec 2029 (38 m) | 3.77 % (36 m at 3.75 %, monthly) | 3.12 % | 3.45 % (Gov Broad 2029) | +0.72 pp | +0.40 pp |
| Dec 2030 (50 m) | 3.70 % (48 m at 3.73 %) | 3.15 % | 3.54 % (Gov Broad 2030) | +0.65 pp | +0.49 pp |

**After tax** (details in §3b):
- If interest stays under the €1,000 allowance, the after-tax spread equals the gross spread. €1,000 of interest needs about €28,600 at 3.5 %, so most students pay no tax.
- Above the allowance, spreads shrink by 26.375 % (about 28 % with church tax):

| Horizon | Deposit gross → taxed | ETF gross → taxed |
|---|---|---|
| Dec 2027 | +0.47 → +0.35 pp | −0.27 → −0.20 pp |
| Dec 2028 | +0.51 → +0.37 pp | +0.20 → +0.15 pp |
| Dec 2029 | +0.72 → +0.53 pp | +0.40 → +0.29 pp |
| Dec 2030 | +0.65 → +0.48 pp | +0.49 → +0.36 pp |

**Sensitivity – promo rotator:** a saver who chains new-customer call-money promos earns about **4.18 %** in year 1. That's 3 new accounts at roughly 4.1–4.25 % for 3–4 months each. It beats every ladder product in year 1, but the supply of such offers is finite.

**Reading:**
- The ladder beats a *passive* saver by about 0.5–0.7 pp, mostly through deposits.
- It doesn't beat an *active* promo rotator in the short run.
- The product's value is certainty plus convenience, not top yield.
- The ETF rows overstate the return slightly: in its last year a fund holds maturing cash at money-market rates, and that isn't modelled.
- The backtest (4e) has to confirm the kill criterion (> 0.3 pp after tax).
- **For the report:** the rotator case is a real threat to the value proposition, not a footnote. The product's edge has to be **rate lock-in plus convenience when call-money rates fall**, and the backtest must show that. The MFI statistics contain no historical promo rates, so the rotator case can only be a sensitivity; it can't be backtested.

## 1. Data model (new app `products`, staff-curated, ad-blind)
- **`Snapshot`:** source, as_of, fetched_at, row_count, hash, status, validation report.
- **`Issuer`:** a legal bank or issuer with:
  - country
  - deposit-insurance scheme, limit and currency
  - S&P country rating

  It groups one bank across platforms for the €100k cap.
- **`Product`:** one row per variant. Types are `fixed_deposit`, `call_money`, `bund`, `tm_etf` (target-maturity ETF) and `mm_etf` (money-market ETF). Fields:
  - issuer, name, isin, platform
  - yield_pa (gross; negative allowed), yield_as_of, yield_basis (`fixed`, `ytm_issuer`, `estr_linked`)
  - coupon; clean and dirty price; promo fields
  - maturity_date or term_months; interest_frequency; income_treatment
  - deposit insurance; ratings
  - tax_withheld_automatically (unknown counts as `no` + badge)
  - ter_pa; product fees; early_exit; asset_class; provenance
- **ETF fields:**
  - **Fund data:** `fund_id` (groups share classes), government_share_pct, average rating, rating buckets (AAA/AA/A/BBB/below), modified duration, currency, replication, partial exemption, Xetra ticker.
  - **Eligibility:** **`eligible` + `eligibility_reason`** (staff-set, see §3a).
- **`Broker`:** order fees (fixed, %, minimum, maximum), custody fee, minimum order, venues, half-spread, `verified`.
- **`UserBroker`:** the brokers a user already has an account at. Any number is allowed. Optional `current_fsa` (exemption order already set there).
- **`TaxProfile`** (planner app, one per user): allowance (€1,000 / €2,000 joint), allowance used elsewhere, church tax (none/8/9 %), mode (standard / NV certificate / personal rate), files a tax return.
- **`LadderSettings`** (planner app, one per user): the user settings from §3.
- **`AffiliateLink`:** a separate table that the engine never sees.
- **Validation:**
  - allowed values per field, ISIN check
  - yield between −2 % and 10 %
  - future maturity (live data)
  - no duplicates
  - row count changes by > 30 % → block; a yield jumps by > 1 pp → review

## 2. Affiliate links and neutrality (unchanged)
- Links are attached after ranking. Two tests prove they can't influence it:
  - a property test: changing affiliate data never changes the ladder
  - a static import test
- A disclosure sits next to every link. A "How we rank" page (§5b(2) UWG, German unfair-competition law) explains the ranking, including the rating rules and the account hurdle.
- For the report (uncertain, not legal advice):
  - Naming securities in a personalised ladder is likely investment advice; deposits are probably fine.
  - Affiliate data feeds create coverage bias: only partner products show up.
  - Biallo supplying both the data and the commission is a conflict of interest.

## 3. Optimizer (engine v1, pure Python, deterministic)
**User settings:**
- **Minimum country rating:** A- (decided). The ETF rule is in §3a.
- **Minimum rung:** €250 (decided). Below that, the money stays in call money. Product minimums still apply.
- **My brokers:** any number of existing accounts (decided). Securities are bought at the cheapest of them.
- **Max. accounts:** optional, default no limit (decided). It caps the user's existing accounts plus any new ones (Raisin counts as one).
- **New-account hurdle** (decided, default €25, adjustable, 0 allowed): a new bank or broker is proposed only if it gains at least this amount over the life of the rung, compared with the best option at existing accounts. The top of the ladder shows "This plan needs N new accounts".
- **Banks without automatic tax deduction:** allowed, with a "tax return needed" badge (decided).
- **Share-class preference:** accumulating, distributing, or no preference (default: no preference, cheapest wins).
- **Remaining saver allowance:** €1,000.

**Liquidity → instruments** (this redefines "liquid", and the label in `plan_goals_budget.md` and the goal form changes accordingly):

| Level | Meaning | Allowed instruments |
|---|---|---|
| `liquid` | Cash within about 3 business days, negligible price risk | call money, mm_etf (badge "T+2 settlement") |
| `semi_liquid` | Might need it earlier, accepts market-price risk | + Bunds, eligible tm_etf |
| `locked` | Held to the date | + fixed deposits |

**Tranches:**
- **t0 (firm):** starting capital at today's quotes.
- **Monthly savings** go into the best base-rate **call money**. There's no ETF savings-plan logic in v1.
- **Indicative rungs:** once a goal's pot reaches the minimum rung, the next rung is indicative.
- **Feasibility** counts future money at the call-money base rate only, which is conservative.
- **Planned outflows** are reserved in call money.

**Per goal** (in `funding_order`) and per tranche:
1. **Check eligibility:**
   - The liquidity level allows the type.
   - The product matures on or before `earliest_date`. For a tm_etf, the year-end date counts.
   - Rating rules, minimum and maximum amount, per-bank insurance cap, max accounts and promo rules all hold.
2. **Value it** at `earliest_date`, after fees and before tax:
   - interest on the product's actual payment schedule
   - ETFs: YTM − TER. For mm_etf: €STR + index spread − TER (indicative).
   - Bunds: dirty price
   - buy fee and half-spread at the cheapest of the user's brokers. A new account only if it clears the hurdle and the cap.
   - the gap until `earliest_date` earns base call money
3. **Pick the best.** Ties go to the higher rating, then an existing account, then automatic tax deduction, then German deposit insurance.
4. **Size** the rung to the remaining need. Leftovers move to the next goal.

**Tax:** see §3b. Ranking stays pre-tax; tax decides near-ties and is reported per goal and per year.

**Outputs:**
- rungs (firm or indicative), grouped per goal, with risk, tax and account badges
- per goal: funded amount with interest, shortfall, **monthly savings needed**
- the cash-flow calendar
- semi-liquid price risk: ≈ −duration × 1 pp × value
- "why this product"
- "rates as of …" (with a warning once the data is older than 7 days)

**Known limits:**
- The engine is greedy per goal.
- With €250 rungs, fixed fees weigh more: €1 is 0.4 %. The net valuation accounts for that, but it can push small amounts into call money.

### 3a. ETF eligibility
| Category | Use in v1 | Rule |
|---|---|---|
| Target-maturity, government | **yes** (semi-liquid/locked) | EUR, government share ≥ 90 %, published issuer YTM, **average rating ≥ A- AND share rated BBB or below ≤ 25 %** (decided). BBB share shown as a badge. |
| Target-maturity, corporate | no | The concept excludes credit risk. |
| Money market | **yes** (liquid) | EUR, exchange-traded, €STR-linked. Synthetic funds get a badge and are exempt from the rating rule, since their rating breakdown describes the collateral basket. **Excluded:** HSBC Euro Liquidity Fund (not exchange-traded), French PEA funds. |
| Short-duration / broad bond ETFs | no rungs (no maturity date → price risk on the goal date) | kept as comparison data |
| Other bond ETFs, USD funds | no | — |

**Applied to the current data:**
- **Eligible:** Amundi Fixed Maturity Gov Broad 2027, 2028, 2029, 2030 (BBB share 20–22 %) and German Bund 2027 (100 % AAA).
- **Not eligible:**
  - Gov Broad 2028 *Yield+* (55 % BBB)
  - Italy 2027/2028 (100 % BBB)
  - Gov Broad 2026 (government share 81 %; it matures in 2 months anyway)
- Xtrackers YTMs are missing because their website loads them only in the browser.
- **Rationale for the report:** the deposit floor guards against concentrated exposure to one country's insurance scheme. An ETF's BBB share is diversified exposure, so a capped share is acceptable.

### 3b. Taxes (German retail customers, 2026)
| Rule | Value | Status |
|---|---|---|
| Flat tax (Abgeltungsteuer) + Soli | 25 % + 5.5 % of it = 26.375 % | stable law |
| With church tax 8 % / 9 % | 27.82 % / 27.99 % (§32d(1) EStG) | computed, unit-tested |
| Saver's allowance (Sparer-Pauschbetrag) | €1,000 single, €2,000 joint | verified |
| Basiszins for the Vorabpauschale 2026 | 3.20 % → 70 % × 3.20 % = 2.24 % of the value on 1 Jan | verified (BMF letter 13 Jan 2026); later years assumed equal (flagged) |
| Partial exemption, bond and money-market funds | 0 % | stable law |
| Basic personal allowance (Grundfreibetrag) 2026 | €12,348 | one secondary source, flagged |

**Taxable income per product:**
- **Call money and deposits:** interest in the year it's credited.
- **Bunds:** coupons when paid; accrued interest paid at purchase (Stückzinsen) is negative income in the purchase year; the gain to par is taxed at maturity.
- **Accumulating ETF:** Vorabpauschale each year = min(2.24 % × value on 1 Jan, actual increase), reduced by 1/12 per full month before purchase. No Vorabpauschale in the year of sale or redemption. At redemption, the gain minus the Vorabpauschalen already taxed.
- **Distributing ETF:** distributions when paid (approximated as the net yield); Vorabpauschale = max(0, Basisertrag − distributions).
- **Banks without automatic tax deduction:** no exemption order possible; the interest goes into the tax return (Anlage KAP, mandatory) and the allowance is applied there.

**Key fact:** the exemption order (Freistellungsauftrag, FSA) only steers *withholding*. With a tax return, a badly split FSA is corrected. The FSA split saves hassle and liquidity, and only saves real money for users who don't file a return.

**Engine (`planner/tax.py`, pure Python):**
1. Income schedule `income[year][institution]` from all rungs and call money.
2. Tax per year = max(0, income − (allowance − used elsewhere)) × rate for the user's mode. Negative income offsets positive income in the same year (simplification: assumes the tax return or the same broker's loss pot).
3. FSA split for institutions with automatic tax deduction: firm rungs first, largest income first, rounded up to €10, total ≤ allowance. Output: "Set FSA at X: €Y (now €Z)".
4. Near-ties (< 0.05 pp p.a.) are decided by the incremental tax in the ladder's year context.
5. Per goal: value before and after tax. Per year: allowance used / left, tax due.
- **Dormant:** the "annual payout vs at-maturity" deposit swap. The deposit data has no at-maturity flag (multi-year deposits credit interest annually), so there's nothing to swap yet. The tax module handles lump years; the €20k example is a regression test.

**Tax features in v1:** yearly allowance bar, FSA split table, Anlage KAP list (income at banks without automatic deduction), Vorabpauschale cash reminder (January debit at the broker), NV-certificate hint for low-income users, church-tax and joint-assessment settings.
**Later:** January autopilot event "update your FSA split"; loss pot per institution and loss certificate hint; foreign withholding tax field.
**Legal flag (uncertain):** a personalised FSA split may count as help in tax matters (§2 StBerG). It's framed as a calculation from the user's own inputs, with a "not tax advice" note.

### 3c. Mandatory disclaimer
- Every time the ladder page opens, a modal dialog appears. The page stays inert until the user clicks "I understand"; Esc doesn't close it; nothing is stored.
- Text: "Zinstreppe compares products and analyses your plan. This is not investment advice and not tax advice. Rates and tax figures are estimates based on your inputs and may be wrong or out of date. If in doubt, talk to a certified financial adviser or tax adviser before you act."
- Without JavaScript the same text shows as a banner.
- For the report: a disclaimer doesn't change the legal substance. If a personalised ladder of named securities is investment advice, the disclaimer doesn't cure that (uncertain).

## 4. Data pipeline
| Data | Source | Automation |
|---|---|---|
| Bund master data | Finanzagentur XLSX | monthly |
| Bund prices and yields | Bundesbank reference prices (XLSX link from the listing page) | daily, **fragile** |
| Yield curve | Bundesbank SDMX API | daily |
| €STR | ECB Data Portal API | daily |
| Deposits, call money | Finanzfluss/Biallo one-off snapshot | production: a licensed feed |
| ETF master data | Finanzfluss ETF pages: about 330 polite requests, **local only**. The search API isn't used because `robots.txt` blocks crawlers. | manual re-run |
| ETF YTM | iShares product pages (via the product sitemap), Amundi monthly factsheets | weekly; the issuer pages' structure is **fragile** |
| Brokers | price lists, checked by hand (2 verified) | quarterly |

- **Fetch hardening:**
  - HTTPS only, host allowlist (including ishares.com, amundietf.de, data-api.ecb.europa.eu)
  - timeouts and byte caps
  - zip check, defusedxml
  - JSON and PDF are parsed, never executed
- **PDF parsing:** `pypdf==6.21.3` goes in a separate **`requirements-refresh.txt`** and isn't vendored, since refreshing needs internet anyway. PDFs have a size cap and are parsed in a subprocess with a timeout, because pypdf has had denial-of-service bugs. The app itself never imports it.
- **Loading:** `load_products` reads the committed demo subset, plus `raw/` if it's present. A fresh clone runs on the demo subset; a copied folder runs on the full data.

## 5. Licensing and repository
- **Finanzfluss data** (deposits, call money, ETF universe) stays **local**: git-ignored, verified with `git check-ignore`, and left out of hand-in copies.
- **Demo subset:** built by a deterministic script.
  - **Deposits and call money:** the top N offers per term and tier.
  - **ETFs:** issuer-sourced facts (ISIN, name, TER, YTM, maturity, average rating) plus our own **`eligible` + `eligibility_reason`**. The script rebuilds them from the snapshot's data every time (no hand edits) and stores the snapshot date next to each flag. A fixture test checks that the rule and the committed flags agree.
- **Spot-check:** 3–5 draft deposit rows against the banks' own websites, documented in `SOURCES.md`.
- **Uncertain:** the issuers' website terms (BlackRock restricts reuse). For teaching use this is probably acceptable, but that isn't verified. Flag it in the report.

## 6. Phases
1. **4a:**
   - `products` app and `load_products`
   - demo-subset script, spot-check, 2 brokers verified
   - neutrality tests
   - user settings page: rating floor, minimum rung, brokers, max accounts, account hurdle, share-class preference, **tax profile**
2. **4b:** Engine v1 and `planner/tax.py` with unit tests.
3. **4c:** Ladder UI: rungs grouped per goal, calendar, badges, tax panel (allowance bar, FSA table, Anlage KAP list), "How we rank", affiliate disclosure, **mandatory disclaimer**, updated liquidity labels.
4. **4e:** Backtest 2022–2026 with Bundesbank MFI averages (bank interest-rate statistics), conservative, assumptions stated. The promo-rotator case can't be backtested (no historical promo rates) and stays a sensitivity.
5. **4d:** Refresh pipeline for the official sources, issuer YTMs and €STR.

**Cut from v1:** corporate and other ineligible ETFs, ETF savings plans, extra what-ifs, the ECB rate-event feed, unverified brokers.

## 7. Verification
- **Engine tests:**
  - eligibility per liquidity level (mm_etf for liquid goals; tm_etf maturity ≤ earliest date)
  - ETF rating rule (average and BBB share; synthetic exemption)
  - minimum rung €250, max accounts, account hurdle, multi-broker cost choice, insurance cap
  - valuation (fees, dirty price, YTM − TER, €STR basis)
  - **taxes:** Vorabpauschale (purchase-year 1/12 rule, cap at actual gain, distributing fund), Bund Stückzinsen as negative income, allowance per year, FSA split ≤ allowance and covering auto-tax income, modes (NV / personal / church), church-tax rates vs §32d, the €20k lump-year example
  - disclaimer present on every ladder response
  - funding order and "monthly savings needed"
  - share-class grouping
  - affiliate neutrality tests
- **Pipeline tests** on fixtures: a Finanzfluss ETF payload, iShares data points, Amundi factsheet text, hostile files (oversized PDF, zip bomb).
- **Manual check** with `demo_user`:
  - Master's (locked) → fixed deposits
  - buffer (liquid) → call money
  - car (semi-liquid, about 2030) → Bunds or the Amundi Gov Broad 2029/2030 ETF
  - one rung recalculated by hand
