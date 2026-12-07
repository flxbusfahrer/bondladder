## Project context
**Format:** Venture / product project (FIN 608, HWS 2026)

## Concept
Consumer web app that turns life goals into a bond ladder. The user states goals ("€8k for my Master's in Sept 2028 +-6 months"); the app builds a ladder across deposit-insured fixed deposits, German government bonds (Bunds) and target-maturity bond ETFs, shows it as a cash-flow calendar, and an autopilot proposes re-optimisations on ECB decisions, promo expiries and new offers.

**Extension – savings capacity:** reads the current account (MVP: bank CSV export; production: licensed PSD2 aggregator), AI categorises transactions, deterministic code derives fixed costs, variable spending and free cash flow, then a monthly savings amount per goal (earliest goal first). Monthly money lands in call money and is swept quarterly into the nearest goal's rung. No equities.

- **User:** savers of all ages (18+) with dated milestones 1–5 years out (broadened from "students and young professionals" on 1 Dec 2026). Segments: students & trainees (18–25), young professionals (26–35), established savers (36–55), best agers & retirees (56+); the unit-economics model assumes a sign-up mix of 25/30/30/15 % (`05_finance/`)
- **Instrument universe:** deposits + Bunds + target-maturity ETFs
- **Demo focus:** goal-to-ladder planner and savings capacity; autopilot kept lean (event simulation)


## General instructions for Claude
- Be critical and reflect on ideas, never oversell something to me
- Never delete or purchase anything without my explicit consent
- Be concise in your responses
- Be explicit about assumptions behind your arguments, never make up answers and sell them to me like they are true
- Explain unfamiliar terms