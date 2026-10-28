# Development plan – goal input, budgeting, ladder hand-off (v2, agreed with Lisa)

> **Status (28 Oct 2026):**
> - **Phases 1, 2, 3 and 6 are implemented and tested.**
> - **Phase 4** (ladder engine) needs its own plan. `build_ladder()` is still a stub, and the ladder page is a placeholder.
> - **Phase 5** (Claude structuring) is waiting for an API decision.

## Context
The baseline has a placeholder "My goals" page and an engine skeleton (`planner/engine.py`).
This plan builds the input side of the product:
1. Goals, captured either through free text or voice or entered manually.
2. Budget: monthly savings entered manually or estimated from a bank export, plus planned future payments.
3. The goals and budget are stored on the account and handed to the ladder optimizer.

The optimizer itself gets its **own plan**. This plan fixes the data contract it receives.

## Build order (changed: engine before bank import)
| # | Phase | Why this position |
|---|---|---|
| 1 | Data model, onboarding routing, stepper, **manual goals** | Foundation |
| 2 | **Describe-it** tab (text + voice) as scratchpad | Explicit requirement; small |
| 3 | **Manual budget** + starting capital + planned payments + crude feasibility check | Enough input for the engine |
| 4 | **Minimal ladder engine** (separate plan) | Core of the product and of the grading |
| 5 | **Claude structuring** of the brief into goal proposals | The "AI" part; builds on 2 |
| 6 | **Bank import**: CSV first, then XLSX | Biggest schedule risk, so it comes last |

## User flow
```
Home "Get started" ─► not logged in: Sign up ─► planner:start
                      logged in:            ─► planner:start
planner:start:  no goals → Step 1 · goals but no budget → Step 2 · both → Overview
```
A stepper (1 Goals · 2 Budget · 3 Ladder) on every page. The user can go back at any time.

### Step 1 – Goals
- **Tab "Add manually"**: one form per goal, with existing goals listed above (edit and delete) and "Add another goal" below. Unlimited goals. Fields:
  - name, amount (€)
  - **target date** (deadline): optional only for `liquid` goals, e.g. an emergency buffer
  - **earliest date** ("could you need it earlier?"), which defaults to the target date
  - **liquidity**, **priority** (essential / important / nice-to-have)
- **Tab "Describe it"**: a textarea plus an opt-in mic button. Submitting saves a `GoalBrief`.
  - Until Claude structuring exists (phase 5), the brief is shown as **"Your description"** next to the manual form. That keeps it useful as a scratchpad, so it isn't a dead end.
  - The brief can be edited and deleted.
- Continue (≥1 goal) → Step 2.

### Liquidity = instrument eligibility (clear semantics for the engine)
Two **separate** constraints apply to every goal:
1. **Date window**: every rung matures on or before `earliest_date`.
2. **Liquidity** restricts only the instrument types:

| Level | Meaning for the user | Allowed instruments |
|---|---|---|
| `liquid` | Needs access within a few days (e.g. buffer) | Call money; since the optimizer plan v4 also money-market ETFs (T+2) |
| `semi_liquid` | Might need it before the earliest date, accepts market-price risk | Call money, Bunds, target-maturity ETFs. No fixed deposits, since they typically can't be broken early. The engine shows the price risk in plain numbers (e.g. "a 1 pp rate rise ≈ −€X"). |
| `locked` | Won't touch it before the date | All instruments, held to maturity |

Ordering for funding:
1. Priority first: essential goals are funded **fully** before any important ones (no pro-rata cuts on a shortfall).
2. Within the same priority, the earliest `earliest_date` first.
3. Liquid goals without a date come first.

### Step 2 – Budget
- **Monthly savings** (manual, or pre-filled from the bank import later).
- **Starting capital**, assumed to be liquid now.
- **Planned payments**: date, amount, direction (inflow such as a bonus or tax refund, or outflow such as a holiday), and label. One-off only; recurring items are added several times.
- **Feasibility check**: deliberately crude (no interest, funded in the order above). It shows "on track / short by €X" per goal and gets replaced by the engine output in phase 4.

### Voice input
- Web Speech API. The mic button is feature-detected (hidden in Firefox) and opt-in.
- A disclosure says where the audio goes: **Chrome sends it to Google, Safari to Apple.** Our server never receives audio.
- The transcript lands in the textarea for editing.
- Hint: OS dictation works too (macOS Fn twice, Windows Win+H).
- Note: microphone permission is stored per origin, so if the app falls back to port 8001 the browser asks again.

### Bank import (phase 6)
**Upload handling**
- Memory-only upload handler, 2 MB cap, raw file never stored, row cap.
- Old `.xls` files are rejected with the message "please save as CSV or XLSX".

**CSV**
- Encoding: `utf-8-sig`, then `cp1252`.
- Delimiter: tried explicitly (`;`, tab, `,`), no `csv.Sniffer`.
- German decimal comma.
- Signed amounts **or** debit/credit (Soll/Haben) columns.
- "Vorgemerkt" (pending) rows are skipped.

**XLSX**
- Before openpyxl opens the file: a zip check (≤50 MB uncompressed, compression ratio ≤100).
- Opened with `read_only=True, data_only=True`.
- Own row and column cap while iterating.
- Formula cells without a cached value → rejected.
- Dates handled both as serial numbers and as strings.
- `wb.close()` when done. defusedxml stays installed.

**Format detection**
- Known bank formats are recognised by their header row.
- Otherwise there's one mapping form with 4 dropdowns (date, amount or debit/credit, description).

**Categorising**
- A keyword-rule dict in code. The user corrects categories in a review table.
- An LLM hook comes later and receives masked descriptions only.

**Free-cash-flow estimate**
- Requires ≥3 full months (6+ recommended).
- Salary is shifted to the following month if it's booked after the usual salary day. That day is detected from the data, with the 25th as fallback.
- **Median** monthly free cash flow plus the range; the pre-filled value is conservative.
- Internal transfers and savings transfers are excluded. The app asks whether existing savings plans continue; if they do, they're subtracted.
- The user flags one-offs.
- Overlapping uploads are deduplicated.
- Known blind spots are shown to the user: refunds/PayPal, credit-card lump sums, other accounts.

**Privacy**
- `Transaction` rows exist only during import → review → estimate.
- They're deleted on "Use estimate", by a "Delete my bank data" button, and at startup for anything older than 24 h.
- Only aggregates are stored long-term: category totals per month, months covered, and the estimate.
- The counterparty column is never stored, and IBANs are masked.
- Purpose texts can reveal special-category data (health, religion, union membership). That's a point for the report's critical assessment.

## Data model (planner app, EUR, nominal amounts, `DecimalField`)
- `Goal`:
  - user, name, amount, earliest_date, target_date (nullable only if liquid)
  - liquidity, priority, source (`manual`/`ai`), status (`proposed`/`active`), brief FK (nullable), created_at
- `GoalBrief`: user, text, created_at.
- `Budget` (one per user): monthly_savings, starting_capital, method (`manual`/`estimated`), estimated_fcf (nullable), updated_at.
- `PlannedCashflow`: user, date, amount, direction, label.
- *(Phase 6)* `StatementSummary`: user, months covered, category totals per month as JSON, estimate. Temporary rows: `ImportSession`, `Transaction`.

All querysets are scoped to `request.user`, so other users' objects return 404 (same pattern as the ads portal).
The engine dataclasses in `planner/engine.py` are updated in phase 1 to match. They stay pure Python and ad-blind.

## Dependencies
- Phase 6 only: `openpyxl==3.1.5`, `et-xmlfile==2.0.0`, `defusedxml==0.7.1`.
- All pure-Python wheels, vendored in `vendor/`.
- No pandas.

## Validation
- Amount > 0 and ≤ €1m.
- `earliest_date` ≤ `target_date`. Both dates are today or later; near-term goals are allowed and end up in call money.
- Warning (not an error) beyond 10 years.
- Monthly savings ≥ 0. Starting capital ≥ 0.

## Tests
- Per-user scoping (404) for goals, briefs, budget, cash flows and imports.
- Signup and onboarding routing.
- Goal validation, including liquid goals with no date.
- Ordering: priority → date → no-date liquid first.
- Feasibility math.
- Phase 6:
  - parsing synthetic exports (2–3 bank formats in `03_input/samples/`, plus one XLSX)
  - debit/credit columns, pending rows, encodings
  - zip-bomb rejection, `.xls` rejection, formula cells
  - free-cash-flow estimate: median, salary shift, transfer exclusion, dedupe
  - data deletion after "Use estimate" and after 24 h

## Manual check
New user → Get started → sign up → describe goals (voice in Safari or Chrome) → add 3 goals manually (one liquid buffer without a date) → budget + 2 planned payments → feasibility check → overview → "Build my ladder" (the engine stub until phase 4).
