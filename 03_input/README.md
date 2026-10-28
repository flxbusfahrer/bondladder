# 03_input

Input data for the app and the evaluation.

- `products/<date>/`: rate snapshots (staff-curated, dated, with source, see `SOURCES.md`). These are the **only**
  rate input of the ladder engine. `products/raw/` and the full deposit scrapes are local only (git-ignored).
- `backtest/`: official monthly rates (ECB MFI statistics, €STR, Bundesbank) and the backtest results.
- Labelled sets (transaction categorisation, goal phrasings).
- Synthetic bank CSV samples for the demo.

`private/` is git-ignored. Put real bank exports or anything with personal data there, never elsewhere.
