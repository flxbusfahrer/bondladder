# 03_input

Input data for the app and the evaluation.

- `products/<date>/`: rate snapshots (staff-curated, dated, with source, see `SOURCES.md`). These are the **only**
  rate input of the ladder engine. `manage.py refresh_bunds` (or the admin panel button) writes a new dated folder
  with fresh Bund prices, yield curve and €STR and copies the other files; its `refresh.json` and the last section of
  its `SOURCES.md` say what was fetched. `products/raw/` and the full deposit scrapes are local only (git-ignored).
- `backtest/`: official monthly rates (ECB MFI statistics, €STR, Bundesbank) and the backtest results.
- Labelled sets (transaction categorisation, goal phrasings).
- Synthetic bank CSV samples for the demo.

`private/` is git-ignored. Put real bank exports or anything with personal data there, never elsewhere.
