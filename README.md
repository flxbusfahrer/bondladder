# Zinstreppe – goal-based bond ladder (FIN 608 demo)

Local-only Django web app. Consumers plan goals; banks advertise fixed-income offers in labelled ad slots.
Runs on `127.0.0.1` only and is never deployed.

## Start

| OS | Double-click |
|---|---|
| macOS | `04_executables/start_mac.command` |
| Windows | `04_executables/start_windows.bat` |

The launcher finds Python 3.12+ and sets up a virtual environment on first start (offline, from `vendor/`). It then creates the database with demo data and opens the browser. Stop the app with **Ctrl+C** or by closing the window. Double-clicking again while the app runs just reopens the browser.

**Requirement:** Python 3.12–3.14 from [python.org](https://www.python.org/downloads/). On Windows, tick "Add python.exe to PATH". Newer versions work with a warning, since Django doesn't officially support them yet.

## Demo logins (local demo only)

| Role | Username | Password |
|---|---|---|
| Consumer with example goals & budget | `demo_user` | `demo-user-pass` |
| Consumer starting empty ("Get started" flow) | `demo_new` | `demo-new-pass` |
| Bank advertiser (Musterbank AG) | `demo_bank` | `demo-bank-pass` |
| Second bank (Beispielbank eG) | `other_bank` | `other-bank-pass` |
| Platform admin (`/admin/`) | `admin` | `demo-admin-pass` |

Demo loop:
1. `demo_bank` creates a campaign in the portal and submits it.
2. `admin` approves it under Admin → Campaigns → action "Approve".
3. `demo_user` sees it under "My plan" (overview and ladder pages), labelled *Anzeige · Sponsored*.
4. Clicks show up on the advertiser dashboard.

Planner flow:
1. Log in as `demo_new` and click "Get started".
2. Describe your goals in the "Describe it" tab (text or dictation), or add them manually.
3. Set a budget by hand, or click "Estimate from bank export" and upload a sample file.
4. Add planned payments, then continue to the overview.
5. Click "Let the optimizer help →" to open the ladder. A notice that this is not investment or tax advice appears
   every time the ladder opens.

Optimizer:
- **Ladder page** (`/plan/ladder/`): for every goal and planned payment, a flow chart from the money sources
  (starting capital, monthly savings, planned income) to the rungs on a time axis and on to the goal. Planned rungs
  (bought later at today's rates) are hatched. Clicking a bar shows the terms, the five best alternatives and
  the same product at every broker. Below the charts: free money, the cash-flow calendar and the current-account
  ledger. The "Tax over the plan" box opens the tax panel.
- **Base case:** if today's rates stay unchanged (not a forecast). Planned payments are guaranteed on a strict
  basis (floating interest at 0 %).
- **Settings & taxes** (`/plan/settings/`): rating floor (A-), minimum rung (€250), new-account hurdle (€25),
  max. accounts, ETF share class, your brokers (any number) and your tax profile. Every broker offers every Bund
  and ETF and pays interest on cash; some broker conditions are **sample values** (flagged, to be verified).
- **Planned payments** can be marked "uncertain" (e.g. a bonus that isn't promised). Uncertain income never funds
  essential goals or planned payments.
- **How we rank** (`/plan/how-we-rank/`, public): ranking rules, eligibility, ad/affiliate neutrality and the backtest.
- `demo_user` has only €3,000 starting capital, which goes to the buffer and the planned holiday. Raise it on the budget
  page (e.g. to €20,000) to see deposits, Bunds and ETFs in the ladder.

**Sample bank exports:** these contain fictional data. Create them with `manage.py make_sample_statements`, which writes them to `03_input/samples/`. The layouts imitate typical German bank CSVs and are not exact copies of any bank's format.

## Reset the demo

```bash
.venv-mac.nosync/bin/python 01_code/manage.py seed --reset      # macOS
.venv-win\Scripts\python.exe 01_code\manage.py seed --reset     # Windows
```

This **deletes all data** in the database and recreates the demo data. Campaign dates are relative to the day of seeding.

## Product data and backtest

- **Product snapshot:** `03_input/products/<date>/`. The app loads the newest one at start (`manage.py load_products`).
  It uses the full local deposit scrapes if present, otherwise the committed demo subset (`demo_*.csv`).
- `manage.py build_demo_products` rebuilds the committed demo subset and the ETF eligibility flags from the local full
  data (needs the git-ignored files).
- `manage.py backtest` recomputes the kill-criterion backtest from `03_input/backtest/rates_monthly.csv`; add `--fetch`
  to download fresh official data (ECB, Bundesbank; internet needed).

## Development

```bash
cd 01_code                                        # tests are discovered from here
../.venv-mac.nosync/bin/python manage.py runserver   # auto-reload while coding
../.venv-mac.nosync/bin/python manage.py test
```

Layout:
- `01_code/` has the apps `accounts`, `ads`, `planner` (goals, budget, optimizer, taxes), `products` (product data) and `core`.
- `02_databases/` holds the SQLite file, which is generated.
- `03_input/` holds data (see its README).
- `04_executables/` holds the launchers.

Design rules:
- The **ladder engine is ad-blind**. It only uses the staff-curated rate snapshots in `03_input/`, never advertiser-entered offers.
- API keys never go into the project folder. From W4 the LLM key is read from the `ANTHROPIC_API_KEY` env var or `~/.zinstreppe/llm_key`.

## Copying or handing in the folder

**Leave these out:** `.env`, `.venv-*`, `02_databases/*.sqlite3`, `03_input/private/`, `03_input/products/raw/` and the full deposit scrapes `03_input/products/*/fixed_deposits.csv` and `call_money.csv` (third-party data, local use only), `.DS_Store` (and `Literature/` if sharing publicly). They're recreated automatically or are private.

A copied venv from another machine gets detected and rebuilt, so leaving it in is harmless but wastes space.

## Troubleshooting

- **macOS: "cannot be opened" / unidentified developer.** Go to System Settings → Privacy & Security → *Open Anyway*. Alternatively run `xattr -dr com.apple.quarantine <project folder>`. Since macOS 15, right-click → Open no longer bypasses this.
- **macOS: double-click does nothing / "permission denied".** The executable bit was lost while copying. Run `bash 04_executables/start_mac.command`, or `chmod +x` it once.
- **Windows: SmartScreen warning.** Click *More info → Run anyway*.
- **Windows: Python not found, although "python" opens the Microsoft Store.** That's a stub. Install Python from python.org.
- **"database is locked" / "disk I/O error".** The project is likely in a cloud-synced folder (iCloud Desktop & Documents, OneDrive). Move the project out of the synced folder, or set `ZINSTREPPE_DB_PATH` in `.env` to a local path (see `.env.example`).
