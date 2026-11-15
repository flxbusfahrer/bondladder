# Development plan – Interest rate risk (rate scenarios)

> **Status (15 Nov 2026, round 2):** implemented on branch `feature/rate-risk`, not committed. 271 tests pass (round 4).
>
> **Round 2 (after the first review with Felix):**
> - **Accounts decided for the whole plan:** `optimizer.plan_accounts`.
>   - Candidates are the accounts used in greedy passes plus the accounts the hurdle turned down with a gain (at most 4).
>   - Every subset is compared, scored by the plan's net result minus the hurdle per new account.
>   - This fixed the order-dependence. The demo user's base plan improved (interest €354 → €389).
>   - Cost: the uncached build takes 0.3 → 0.7 s.
> - **ECB Watch (`planner/ecb_watch.py`):** the undocumented JSON endpoint `https://ecb-watch.eu/probabilities`.
>   - It holds probabilities of the deposit facility rate per ECB meeting, derived from €STR futures.
>   - Hardened fetch: allowlist, timeout, byte cap. Validated, cached for 6 h. The stored copy in `03_input/ecb_watch/` is git-ignored, because no licence is published.
>   - Two presets: "Market expectation" (probability-weighted) and "Most likely ECB decisions". On a forward base only the difference to the forward rates is added.
>   - The chart shows the expected path with its 10–90 % range.
> - **Redesign:**
>   - The rate path and the scenario are one card.
>   - The chart is editable with the mouse (`static/js/rate_path.js`): click to add a move, drag to change it, double-click or Delete to remove it, arrow keys to adjust. It stays in sync with the table, and a server-drawn chart is the fallback without JS.
>   - Compact results.
>   - **Building blocks** per goal (`rate_risk.building_blocks`): products drop out / come in / change / stay, on a time axis, in the colours of the plan page.
>   - The confirmation page shows "what you'd do differently today".
> - **Checked in a real browser** (Playwright/Chromium, EN and DE): every interaction works and there are no console errors. The page loads in 2.4 s uncached and 0.7 s cached.
>
> **Round 3:**
> - The chart is drawn at the container's width with a fixed 300 px height, so text no longer scales up on wide screens.
> - ECB Watch is no longer fetched or built in. A "What markets expect (ECB Watch) ↗" button opens ecb-watch.eu in a new window. The market presets, the probability table and the market dots are gone.
> - The building blocks have a product-type colour legend and a colour indicator on every summary line; unchanged products are listed too ("=").
> - The legend names the base line "your assumption (edited yield curve)" when the user edited the curve.
> - `planner/ecb_watch.py` and the local copy `03_input/ecb_watch/` were deleted (confirmed by Felix).
>
> **Round 4:**
> - The chart points show the size and the date of each move. When moves are crowded (e.g. one per ECB meeting), only points with room get a label; the others show it on hover or focus.
> - Investments recorded under "Track goals" get a green ✓ on their bar, a "✓ Investments made: n" chip in the goal header, and a ✓ in the table view.
> - "This month" is renamed to "Track goals" (DE "Ziele verfolgen"); the URL is now `/track/` and `/this-month/` redirects.
>
> **Deviations from the plan below:** the curve change is a table of bp per maturity (no drag editor), and the break-even move is not built.
> **Open:** ECB Watch licence (ask the author before any public use). Its data date (13 Nov) differs from the product snapshot (28 Oct).

# Plan: "Interest rate risk" tab (rate scenarios, stress test, recommendation, apply)

## Context
Today every plan is built under a single rate assumption:
- "rates stay as today", or
- "rates implied by today's market" (forwards), or
- one edited curve that holds from tomorrow on.

Users can't see what an ECB move in 6 months, 1 year, 2 or 3 years would do to their goals. They also can't see how the strategy should change if they expect such a move.

The new tab:
1. lets the user describe a rate path
2. shows how the current plan behaves on that path
3. computes the plan that fits the path, and is honest about what it costs if the path doesn't happen
4. lets the user apply that plan

**Decided with you:**
- Moves are an overlay on the plan's own rate assumption.
- Re-investment gets a two-stage valuation.
- Bank pass-through is adjustable, with calibrated defaults.
- The section is a tab under Investment strategy.

## 1. Concept

### 1.1 Scenario = additive overlay Δ(s, τ)
- **Events:** up to 4, each on an **absolute date** (relative offsets like "in 6 months" would slide forward every day). Presets fill in the dates today + 6 m, 1 y, 2 y, 3 y. Each event has a shape:
  - **policy** (default for ECB moves): Δ·L1(τ), i.e. the Nelson-Siegel slope factor β1 is shifted. The full move hits the short end and fades to about 0.27·Δ at 5 years, which is how ECB moves mostly act.
  - **parallel:** the same Δ at every maturity (shift of β0).
  - **curve (advanced):** the user edits the curve in the existing editor, starting from the curve in effect just before the event date. What's stored is the change per maturity (bp), interpolated linearly between maturities. This is the "new curve from date X" feature.
- **Events add up** (an ECB path): Δ(s, τ) = Σ of all δ_k(τ) with s_k ≤ s. Rates move in steps on the event dates.
- **Base:**
  - Under "rates stay as today" a scenario is an absolute rate view.
  - Under "forwards" it is a surprise against what the market already prices.
  - Next to each event the page shows "the market already prices +X bp by then": f(s, s+3m) − z(3m) on the official curve.
  - A 0 bp scenario reproduces the current plan exactly (regression test).
- **Pass-through** of Δ to products:
  - Bunds, target-maturity ETFs and money-market ETFs: 1.0 (market prices).
  - Fixed deposits: β_term, default **0.8**. The MFI data gives 0.72 for 2022–23 hikes and 0.86 for 2023–25 cuts.
  - Call money (including parked payouts and the "typical rate" after a promo ends): β_call, default **0.5**. This is an **assumption, flagged**: the MFI average for overnight deposits is about 0.1, but best offers move faster and there's no data on them.
  - Both are editable on the page. The 0 % retail floor stays.
- **Products keep their spread** over the curve (existing convention).
- **Past events:** once a date has passed, the event drops out of the overlay with a warning ("update the scenario: actual rates are in the new data"). This prevents double counting.

### 1.2 "Your current plan in this scenario" (no re-optimisation)
The same products, brokers, dates and amounts are revalued under the overlay:

| Rung | What changes in the scenario |
|---|---|
| Held / firm (bought today) | Terms fixed; only coupons, parked payouts and re-investments move |
| Planned (future purchase) | Same product, rate from the scenario |
| Re-investment | Amount scaled by the parent's change in value |
| Planned payments (reserves) | Floating interest stays at 0 % (guarantee); only their planned fixed purchases change |

**Method: delta revaluation.**
- Every non-held rung is valued twice with the same harness, under the base and under the scenario.
- The page reports the **difference**, so modelling errors of the harness cancel.
- Tax: `tax.assess` runs on all events in both worlds, so the saver's allowance is handled non-linearly.

**Output per goal:**
- value after tax (base → scenario), Δ, shortfall or surplus
- extra monthly saving needed (the annuity formula `build_ladder` already uses)
- Δ split into planned purchases / floating and parked money / re-investments

**No mark-to-market:** Bunds and ETFs mature on or before the goal date by construction (`quote_ok`), and the existing +1/+2 pp early-sale risk (`_risk`) stays on the plan page.

**Honest effect size:** e.g. €10k × 25 bp × 2 years ≈ €50 before tax. The presets therefore also include ±100 bp.

### 1.3 Recommendation
- **Build:** `build_ladder` with the overlay active is the plan that fits this path. Holdings stay fixed.
- **Two-stage valuation** (new, applies to every plan): "stay short now, lock in later" only becomes visible when re-investment is valued properly.
  - In the choice of product, a payout that comes back ≥ 90 days before the goal date is valued as re-invested in the best eligible fixed deposit (term ≤ the gap) or call money, at the assumed rate on the payout date.
  - Today it's assumed to sit in call money instead.
  - Not for planned payments, since a future deposit isn't guaranteed.
  - Tax on the extra return is approximated with the user's rate (flagged).
  - The committed value of the rung itself doesn't change; the actual re-investment still happens in the simulation.
- **Regret table** (plans × rate worlds):

  | | rates stay | your scenario | opposite scenario (all Δ negated) |
  |---|---|---|---|
  | **current plan** | | | |
  | **recommended plan** | | | |

- **Only recommend if** the recommended plan gains ≥ the new-account hurdle (default €25) in the scenario. Otherwise show "Your plan holds up in this scenario: no change needed". This guards against perfect-foresight bias and flip-flopping.
- **Diff:**
  - today's actions: what to buy now (`tracking.buy_actions` for both plans)
  - per goal: fixed-rate share, average term locked, first lock-in date
  - a short template text, e.g. "Before the hikes the plan keeps €X in call money and locks 24-month deposits in May 2027 instead of today."
- **Wording:** "Under your assumption the calculation selects …" (not advice). The earlier design plan already flags that naming securities in a personalised plan is likely investment advice; a recommendation conditional on a rate view makes that stronger.

### 1.4 Apply / revert
- **Apply** sets `rate_scenario.applied = true` after a confirmation that shows the diff of today's actions.
- From then on **Investment plan, Cash flows and This month** follow the scenario:
  - a banner: "Your plan assumes the scenario … (not a forecast)"
  - the planned badge reads "at your scenario's rates"
- **Revert** clears `applied`; the draft scenario is kept.
- The universe page's constant/forward comparison always runs without the overlay.

## 2. Code changes

### Engine
- **`planner/curves.py`**
  - `Overlay` (frozen): events (date, shape, deltas), β_term, β_call. Methods `delta(d, τ)` and `short_delta(t)`.
  - `RateModel.overlay`. Δ is added in `_rate_at` (so also `shift()` → Bunds in constant mode and target-maturity ETFs), `deposit_shift` (× β_term), `_phi` / `growth`, and `user_forward_premium`.
  - The floating index gets a second cumulative grid for Δ, so `growth(..., pass_through=β)` serves both call money (β_call) and money-market ETFs / the ETF cash leg (1.0).
  - `active` is also True with an overlay.
  - The forward Bund cache (`_FORWARD_CACHE`, keyed on the official curve) stays untouched; Δ is added afterwards in `valuation.bund_yield_at`.
- **`planner/valuation.py`**
  - `bund_yield_at`: + Δ(start, maturity − start) in forward mode.
  - `call_money_cash` / `mm_etf` / `tm_etf`: pass-through argument.
- **`planner/optimizer.py`**
  - `Preferences.scenario` (hashable tuple, so it's part of the cache key); `rate_model()` builds the overlay.
  - Two-stage valuation in `_Planner.options()` / `quick_value()`: a re-invest uplift, cached by (release date, end).
  - `_why` text: "incl. expected re-investment".
  - `planned_basis` / `_badges` learn the scenario.
- **New `planner/rate_risk.py`** (pure Python)
  - `parse_scenario()`, `presets(today)`, `opposite()`, `market_priced()`
  - `revalue(ladder, market, prefs, profile, today, overlay)`
  - `compare()` (regret table, hurdle rule), `diff_actions()`, `explain()`

### Django
- **`planner/models.py` + migration 0009:** `LadderSettings.rate_scenario` JSON:
  ```
  {events: [{date, shape, bp | deltas}], beta_term, beta_call, applied}
  ```
  One scenario per user; no named scenarios (cut).
- **`planner/ladder_service.py`:** `preferences_for` adds the overlay if `applied`; `build_for(..., scenario=)` override; cache key unchanged (prefs).
- **`planner/forms.py`:** `ScenarioForm`
  - event rows: date, bp, shape
  - β fields
  - preset buttons
  - one optional curve event that reuses `CurveForm` rows (values = change vs. the curve before)
- **Views and URLs**
  - `strategy/rate-risk/` (GET page; POST save / preset / apply / revert)
  - `strategy/rate-risk/apply/` with a confirm step
  - subnav tab "Interest rate risk" in `templates/strategy/_subnav.html`
- **Templates**
  - `templates/strategy/rate_risk.html`: scenario builder → rate path chart → "your plan in this scenario" table → recommendation + regret table + apply.
  - The rate path chart is a server-drawn SVG like `universe._chart`: step lines for O/N and 2 y, base vs. scenario.
  - The curve editor reuses `static/js/yield_curve.js` (no new math in JS); a small JS file for preset buttons and adding/removing rows.
  - Everything works without JS (form posts, the existing pattern).
- **Banners:** `planner/ladder.html`, `track/month.html`.
- **Docs:** "How we rank": a "Rate scenarios" section with the overlay, pass-through (with sources and the flagged call-money assumption), surprise vs. priced in, two-stage valuation and limitations.
- **Limitations stated there:**
  - The Basiszins stays at 3.2 %, so the Vorabpauschale doesn't react.
  - The optimizer is greedy, not optimal.
  - It assumes perfect foresight.
- **Translations:** German strings in `locale_src/de.py` + `compile_translations`.

## 3. Phases
1. **Overlay engine** + 0 bp regression test + unit tests (policy/parallel/curve, cumulative events, β, floor, past events).
2. **Two-stage valuation** + update affected tests in `test_optimizer.py`. Document the change in base numbers on the demo user.
3. **`rate_risk.py`:** revalue / compare / diff + tests.
4. **UI:** tab, forms, chart, apply/revert, banners.
5. **Docs:** How we rank, translations, a note in `00_context/` (e.g. `plan_rate_risk.md`).

**Stretch (only if time):** a "break-even move" per firm rung: how big a hike in 6 months must be before waiting beats locking in today (bisection on the parallel bp).

## 4. Verification
- **Tests:** `python manage.py test planner products` from `01_code/`; all existing and new tests green.
- **Key tests:**
  - 0 bp = base ladder (values, rungs, tax)
  - +25 bp policy raises call-money growth by β_call·25 bp and leaves firm deposit terms unchanged
  - a past event is dropped
  - opposite = negated deltas
  - hurdle rule ("no change needed" below €25)
  - apply/revert changes `preferences_for` and This month's buy actions
  - the cache key differs with and without the scenario
- **Performance:** time the rate-risk page for `demo_user` (base cached + 1 recommended build + revaluations). Target < 3 s on a laptop; otherwise cut the bisection for the recommended build.
- **Manual (`python run.py`, demo_user):**
  - preset "ECB +25 bp ×4": the call-money share rises or stays; check that the regret table is plausible
  - preset −100 bp: longer locks today
  - hand-check one deposit rung
  - apply → Investment plan banner and This month actions change; revert restores them

## 5. Review log (critic agent → changes)
**Adopted:**
- Overlay instead of a third rate mode.
- Two-stage valuation; without it, recommendations are mostly identical to the current plan.
- Delta revaluation instead of a full replay.
- Pass-through β.
- Hurdle rule + opposite scenario.
- Absolute dates + expiry of past events.
- Confirmation before applying.
- Cut: mark-to-market, named scenarios, a German-only chart.

**Corrected:**
- The critic put call money at 1.2–1.8 %; the demo data has a median of 2.64 % (1.1–3.05 %). Its conclusion still holds: 2–3-year deposits pay about 3.5–3.75 %, so small hikes rarely make waiting pay.
- The "policy shape" is a shift of β1 (Δ·L1(τ)), not of β0 + β1.
