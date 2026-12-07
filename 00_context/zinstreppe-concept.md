# Zinstreppe – chosen project direction (updated 25 Oct 2026)

**Format:** Venture / product project (FIN 608, HWS 2026)
**Interactive overview:** https://claude.ai/artifact/SDmUeKn5nawGaSpPaDgwoK

## Concept
Consumer app that turns life goals into a bond ladder. The user states goals ("€8k for my Master's in Sept 2028"); the app builds a ladder across deposit-insured fixed deposits, German government bonds (Bunds) and target-maturity bond ETFs, shows it as a cash-flow calendar, and an autopilot proposes re-optimisations on ECB decisions, promo expiries and new offers.

**Extension – savings capacity:** reads the current account (MVP: bank CSV export; production: licensed PSD2 aggregator), AI categorises transactions, deterministic code derives fixed costs, variable spending and free cash flow, then a monthly savings amount per goal (earliest goal first). Monthly money lands in call money and is swept quarterly into the nearest goal's rung. No equities.

- **User:** savers of all ages (18+) with dated milestones 1–5 years out (broadened from "students and young professionals" on 1 Dec 2026). Segments: students & trainees (18–25), young professionals (26–35), established savers (36–55), best agers & retirees (56+); the unit-economics model assumes a sign-up mix of 25/30/30/15 % (`05_finance/`)
- **Instrument universe:** deposits + Bunds + target-maturity ETFs
- **Demo focus:** goal-to-ladder planner and savings capacity; autopilot kept lean (event simulation)

## Why now (documented need)
- ECB raised the deposit rate to 2.25% on 17 Jun 2026, first hike since 2023
- Call-money promo avg 3.07% vs 1.41% regular rate after promo (Jul 2026)
- 72% of Germans save, only ~40% of savers buy securities (Commerzbank 2026)
- Trade Republic Festzins: maturity ETFs from €1, but user picks one maturity; no goal link or ladder
- US analog: Wealthfront Automated Bond Ladder ($500 min, 0.15% fee); no European equivalent found

## Evidence & validation (15 pts) – plan
1. Customer need: documented need + market size from cited figures; optional 5 usability sessions as sanity check
2. Feasibility: engine test suite, backtest vs call money 2022–2026, categorisation accuracy (300 labelled transactions), goal-parsing accuracy (50+ phrasings), dated sourced rate snapshot
3. Key assumptions: register with test + kill threshold, fixed in week 1
   - Ladder gain < +0.3 pp p.a. after costs → pivot to promo management only
   - Categorisation < 90% on fixed costs → rule layer before LLM
   - Goal parsing < 95% on amount/date → form with AI assist
   - Unit economics need unrealistic user numbers → B2B2C via bank
   - No workable partner model → stay information tool

## Critical assessment (10 pts) – checklist
Look-ahead bias in backtest; gain attribution (rate lock vs promo management vs credit spread); single rate regime (run flat/falling/rising scenarios); early-sale risk (goal moved forward 12 months); snapshot vs live rates (±25 bp, promo length); categorisation error impact on savings suggestion; deposit insurance €100k per person and bank; small balances; DIY counterfactual (Festzins + spreadsheet).

## Plan
- W1 26 Oct–1 Nov: spec, kill criteria, data snapshot, competitor teardown
- W2 2–8 Nov: ladder engine + tests, backtest harness
- W3 9–15 Nov: calendar UI + goal capture; **14 Nov meeting with Paul Seidel**
- W4 16–22 Nov: savings-capacity module (CSV import, AI categorisation, labelled set, monthly plan)
- W5 23–29 Nov: lean autopilot event simulator + evaluation runs + stress scenarios
- W6 30 Nov–6 Dec: business model, unit economics, deploy, demo
- 7–10 Dec: 5-page report; submission 10 Dec 12:00

## Main risks
Incumbent copies feature; small balances (especially younger savers); older savers are costlier to acquire (paid search, comparison portals); regulation (MVP simulated, production via licensed partner); rate-data licensing; PSD2 bank-data access; scope creep into full budgeting.
