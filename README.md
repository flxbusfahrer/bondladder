# Zinstreppe – goal-based bond ladder (FIN 608 demo)

Local-only Django web app. Consumers plan goals; banks advertise fixed-income offers in labelled ad slots.
Runs on `127.0.0.1` by default. A temporary hosted copy for testers (Vercel) is described under [Hosted demo](#hosted-demo-vercel-temporary).

## For reviewers (FIN 608)

The written report is handed in separately and is not part of this repository. This table maps its claims to the files behind them.

| Report section | What to look at | Where |
|---|---|---|
| 1 – Product: goal-to-ladder planner, tax, call-money promo rule | Planner and ranking | `01_code/planner/ladder_service.py`, `01_code/planner/` |
| 1 – Ad-blind ranking, "How we rank" disclosure | Models, public method page | `01_code/products/models.py`, `01_code/ads/models.py`, `01_code/templates/planner/how_we_rank.html` |
| 1 – Product universe (deposits, Bunds, ETFs) | Product snapshots and their sources | `03_input/products/<date>/` (demo subset; the full deposit scrapes stay local, see `03_input/README.md`) |
| 1 – Budget from bank exports (keyword rules, no AI) | Categorisation | `01_code/planner/statements/categorize.py` |
| 1 – 340 automated tests | Test suite | `01_code/*/tests*`; run as shown below |
| 1, 2 – Break-even call-money rate (3.52 %) | Calculation and caveats | `05_finance/call_money_break_even.md` |
| 1, 2, App. B – Unit economics, LTV/CAC, profitable states | Workbook, its generator and notes | `05_finance/Zinstreppe_Unit_Economics.xlsx`, `05_finance/build_unit_economics.py`, `05_finance/README.md` |
| 1, App. C – User survey (4 testers, SUS) | LimeSurvey structure, anonymous responses, R analysis and output | `06_analysis/R Workspace/` |
| 3, App. E–F – AI workflow | Development plans reviewed by agent personas; standing instructions for the agent | `00_context/plan_*.md`, `00_context/zinstreppe-concept.md`, `CLAUDE.md` |

**Run it:** double-click the launcher (see [Start](#start)). It builds the virtual environment offline from `vendor/`, creates the demo database and opens the browser. Demo logins are listed below.

**Run the tests** (after the first start, which creates the virtual environment):

```bash
cd 01_code
../.venv-mac.nosync/bin/python manage.py test        # macOS
..\.venv-win\Scripts\python.exe manage.py test       # Windows
```

The hosted demo's link and access code are in the report (Appendix A).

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
| Platform admin (admin panel `/backoffice/`, Django admin `/admin/`) | `admin` | `demo-admin-pass` |

Demo loop:
1. `demo_bank` creates a campaign in the portal and submits it.
2. `admin` approves it in the Django admin (`/admin/`, linked from the admin panel dashboard) under Campaigns → action "Approve".
3. `demo_user` sees it under "My goals" (overview) and "Investment strategy" → Investment plan, labelled *Anzeige · Sponsored*.
4. Clicks show up on the advertiser dashboard.

Planner flow:
1. Log in as `demo_new` and click "Get started".
2. Describe your goals in the "Describe it" tab (text or dictation), or add them manually.
3. Set a budget by hand, or click "Estimate from bank export" and upload a sample file.
4. Add planned payments, then continue to the overview.
5. Click "Build your investment strategy →". The first visit opens the investment universe; saving it opens the
   investment plan (the ladder). A notice that this is not investment or tax advice appears every time the plan opens.

Navigation: **My goals** (Goals → Budget → Summary) and **Investment strategy** with the tabs Investment universe,
Investment plan and Settings & taxes (`/strategy/…`). The old `/plan/ladder/`, `/plan/settings/` and
`/plan/how-we-rank/` links redirect (GET only). The account button top right opens a small menu with your details,
the appearance (System / Light / Dark, saved in the browser) and Log out.

Tracking (**Track goals**, `/track/`): the plan starts from what actually happened.
- **Cash balance** = the "money available now" entered on the budget page plus every confirmed event since then
  (entering a new amount there replaces it).
- **Monthly check-in**: one question per saving date since the amount was entered ("€500 put aside?").
- **Past planned payments** no longer count as planned (no double counting); you confirm whether they happened and
  the actual amount moves the cash balance.
- **"I did this"** on a fixed deposit, Bund or ETF the plan proposes today records it as an investment; the optimizer
  then treats it as fixed and its payout returns on maturity. Investments bought elsewhere can be added by hand.
- **Matured investments and goals whose date has come** are confirmed there too. Every confirmation can be undone
  (History).

Language and test tools:
- **English / German** switch (EN | DE) in the top bar. German texts live in `01_code/locale_src/de.py`
  (English text → German text); `python manage.py compile_translations` builds `locale/` (the launcher does this on
  start; no GNU gettext needed). A test fails if a text marked for translation has no German entry. Still English:
  the landing page, "How we rank", texts generated by the optimizer (badges, calendar, warnings, the rung detail
  panel), the bank import pages, ads and the admin panel.
- **Account menu → Test tools**: "Set date" simulates another date for your login only (a banner shows it;
  "Back to today" ends it), so check-ins and maturities can be tried out. "Reset this account's progress" deletes
  confirmations, investments and statuses; goals, budget and settings stay.

Optimizer:
- **Investment universe** (`/strategy/universe/`): asset types (call money is always included), minimum rating,
  countries for bank deposits (grouped by rating, with offer counts), "only automatic tax deduction", ETF share
  class, and **rates for future investments**: "Rates stay as today" (default) or "Rates implied by today's market"
  (forward rates), with both shown side by side for your plan. Floating rates (call money, money-market ETFs) follow the €STR swap curve
  (sample values, see `03_input/products/2026-10-28/SOURCES.md`). The **yield curve** (Bundesbank Federal securities +
  €STR, Nelson-Siegel fit) can be edited point by point or shifted; edits change future rates only, today's offers
  keep their quotes. Method and sources: How we rank.
- **Investment plan** (`/strategy/plan/`): for every goal and planned payment, a flow chart from the money sources
  (starting capital, monthly savings, planned income) to the rungs on a time axis and on to the goal. Planned rungs
  (bought later) are hatched. Payouts that come back 30–90 days before a goal date are parked in a visible
  call-money rung. Clicking a bar shows issuer, rate and term & maturity first (more terms folded away), at most
  five alternatives (one slot for another product type) and the same product at every broker. Below the charts:
  free money, the cash-flow calendar and the current-account ledger. The "Tax over the plan" box opens the tax panel.
- Planned payments are guaranteed on a strict basis (floating interest at 0 %).
- **Settings & taxes** (`/strategy/settings/`): minimum rung (€250), new-account hurdle (€25), max. accounts, your
  brokers (any number) and your tax profile. Every broker offers every Bund and ETF and pays interest on cash. Broker
  conditions were checked against the price lists on 7 Dec 2026.
- **Planned payments** can be marked "uncertain" (e.g. a bonus that isn't promised). Uncertain income never funds
  essential goals or planned payments.
- **How we rank** (`/strategy/how-we-rank/`, public): rate assumptions and the yield curve, ranking rules, eligibility,
  ad/affiliate neutrality and the break-even yardstick (what call money would have to pay).
- `demo_user` has only €3,000 starting capital, which goes to the buffer and the planned holiday. Raise it on the budget
  page (e.g. to €20,000) to see deposits, Bunds and ETFs in the ladder.

Admin panel (`/backoffice/`, superusers only, "Admin panel" in the menu):
- **Users:** create, edit, set a password, deactivate or delete. Only account fields are shown; goals, budgets and
  bank transactions are private (counts only). Admin rights can't be changed in the panel, and admin accounts
  can't be deactivated or deleted there. Deleted demo accounts come back at the next start.
- **Products:** search, filter, sort, add, edit and delete the products of the active snapshot. The same checks as the
  CSV import apply. Edits last until the product CSVs change or you choose "Discard product edits".
- **Banks:** read-only list of the issuers in the product data, each linked to its products.
- **Brokers:** brokers saved in the panel are marked "edited in panel" and the CSV import leaves them unchanged.
  Use "Reset to CSV values" to undo that.
- **Data:** status of the CSV files, "Reload from CSV" and "Discard product edits (reload from CSV)". A reload that
  changes the number of products by more than 30 % is blocked and the previous data keeps serving.
- Every change is listed under "Recent changes" on the dashboard (and in the Django admin's log).

**Sample bank exports:** these contain fictional data. Create them with `manage.py make_sample_statements`, which writes them to `03_input/samples/`. The layouts imitate typical German bank CSVs and are not exact copies of any bank's format.

## Hosted demo (Vercel, temporary)

A copy for friends, family and the supervisor, online for about a month. It runs only with `ZINSTREPPE_ENV=production`; without that variable everything above stays as it is.

**What's different in the hosted copy**
- **Access code before every page** (`core/middleware.py`). Only the code page, privacy note, legal notice, `robots.txt` and the cron endpoint are open. The code is entered by form, never in the URL. Changing `SITE_ACCESS_CODE` and redeploying locks everyone out.
- **No README logins.** Testers sign up with their own account (no e-mail). `seed` refuses to create the demo logins in a non-SQLite database. `prepare_production` checks that no README password works.
- **Postgres (Neon) instead of SQLite**, plus a database cache (shared by all function instances). Vercel's disk is read-only.
- **Off or changed:** password reset (no mail; reset passwords in the admin panel), `/healthz`, styleguide, "Update Bunds & yield curve" (update locally and redeploy). The Django admin lives at `/<ADMIN_PATH>/`.
- **Limits against expensive requests:** dates at most 40 years ahead, "Set date" within ±10 years, at most 20 goals, 50 planned payments, 50 open investments, 3 bank files per import. Each request is capped at 20 s (`vercel.json`). These limits apply locally too.
- **Bank data:** "Use sample data" works without a file. For unknown layouts the rows are stored masked (no IBANs, e-mails, long numbers) until the columns are assigned. A daily Vercel Cron job deletes transactions older than 24 h (`/cron/purge-bank-data`, needs `CRON_SECRET`).
- **Headers:** HTTPS only, HSTS (1 day), CSP (scripts only from the site plus one nonce), `X-Frame-Options: DENY`, `noindex`. Plus a privacy note, a legal notice and "Delete my account" (account menu).
- **Upload to Vercel:** only what `.vercelignore` allows (`01_code/`, the product snapshots without the full scrapes, `requirements.txt`, `vercel.json`). `.env`, the SQLite file, `00_context/` and `Literature/` stay local.

**One-time setup**
1. **Accounts:** Vercel (Hobby, free) and Neon (free), both with 2FA. GitHub also has 2FA.
2. **Database:** create a Neon project in region *AWS Europe Central 1 (Frankfurt)* directly on neon.tech, not through the Vercel Marketplace (it injects the URL into every environment). Copy the *pooled* connection string.
3. **Vercel project:** run `npm i -g vercel`, `vercel login` and `vercel link` in the project folder. Under Project Settings → Environment Variables, add the variables below **for Production only**. A preview deployment then fails at start instead of touching the real database.

   | Variable | Value |
   |---|---|
   | `ZINSTREPPE_ENV` | `production` |
   | `SECRET_KEY` | 60+ random characters |
   | `DATABASE_URL` | Neon pooled connection string |
   | `SITE_ACCESS_CODE` | 16+ random characters (share it separately from the link) |
   | `ADMIN_PATH` | 20 random characters |
   | `CRON_SECRET` | 32 random characters |
   | `OPERATOR_NAME`, `OPERATOR_EMAIL`, `OPERATOR_ADDRESS` | for the privacy note and legal notice (`\n` = new line in the address) |
   | `HOSTED_UNTIL` | end date, e.g. `31.12.2026` |
   | `ALLOWED_HOSTS` | optional: your `*.vercel.app` domain (Vercel's own variables are added automatically) |

   Random values: `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`. Mark them as *Sensitive*. The admin and demo-bank passwords are **not** stored in Vercel.
4. **Prepare the database** from your laptop, in a separate venv with the Postgres driver. Open a terminal **in the project folder**. Run the lines **one at a time**: pasted as a block, each `read` would take the next pasted line as its answer. The secrets are typed in, so they don't land in the shell history.
   ```bash
   .venv-mac.nosync/bin/python -m venv .venv-deploy && .venv-deploy/bin/pip install -r requirements.txt "psycopg[binary]==3.3.9"
   ```
   (This uses the app's own Python; start the app once first if `.venv-mac.nosync` doesn't exist yet.) Then, line by line:
   ```bash
   read -rs "DATABASE_URL?DATABASE_URL: "; export DATABASE_URL
   read -r "ADMIN_USERNAME?Admin username (not 'admin'): "; export ADMIN_USERNAME
   read -rs "ADMIN_PASSWORD?Admin password (24+ chars): "; export ADMIN_PASSWORD
   read -rs "DEMO_BANK_PASSWORD?demo_bank password (16+ chars, optional): "; export DEMO_BANK_PASSWORD
   (cd 01_code && ../.venv-deploy/bin/python manage.py prepare_production)
   unset DATABASE_URL ADMIN_PASSWORD DEMO_BANK_PASSWORD
   ```
   It migrates, creates the cache table, loads the committed demo product subset (never the full local scrapes), seeds banks, offers and campaigns without logins, and sets up your admin account. Run it again after every deploy that adds migrations or new product data. Keep the passwords in a password manager.
5. **Deploy:** `vercel --prod` (always with `--prod`). Vercel finds `01_code/manage.py`, runs `collectstatic` and serves `/static/` from its CDN.
6. **Firewall** (Vercel dashboard → Firewall; Hobby has 3 custom rules and 1 rate-limit rule):
   - Rate limit: requests with method POST, per IP, e.g. 30 per minute → deny.
   - Custom rule: path contains `.php`, `/wp-`, `/.env` or `/.git` → deny.
   - Kill switch, prepared but **off**: all requests → deny. It works at once, without a redeploy.

**Check after deploying**
- `curl -sI https://<domain>/` and a few other paths → redirect to `/access/`. `/admin/` and `/healthz` → 404 after the code.
- The README passwords don't work. The response headers include HSTS, CSP, `X-Frame-Options` and `nosniff` (e.g. securityheaders.com).
- "Use sample data" works. In the deployment's *Source* tab there's no `.env`, `.sqlite3` or `00_context/`.
- The next day, the cron run shows up in the logs (Settings → Cron Jobs).
- Test the production settings locally (SQLite): run `ZINSTREPPE_ENV=production` plus the variables above with `manage.py test core.tests_hosting.ProductionSettingsSmokeTests`.

**During the month**
- Look at Usage (Active CPU, invocations) and Neon storage daily. Hobby pauses for the rest of the month once a limit is hit.
- **Incident:** turn on the kill switch. Then rotate `SITE_ACCESS_CODE`, `SECRET_KEY` (logs everyone out) and the Neon password, and redeploy. Check what happened. If personal data leaked, the data protection authority must be told within 72 hours, and the testers too.

**Teardown (at `HOSTED_UNTIL`)**
1. Tell testers a few days before.
2. Delete the Vercel project and the Neon project, including its branches.
3. Run `vercel logout` and revoke the token under Account → Tokens.
4. Delete `.venv-deploy` and any local copies of production data.
5. Don't publish the old `*.vercel.app` link anywhere: after deletion someone else can claim the name.

## Reset the demo

```bash
.venv-mac.nosync/bin/python 01_code/manage.py seed --reset      # macOS
.venv-win\Scripts\python.exe 01_code\manage.py seed --reset     # Windows
```

This **deletes all data** in the database and recreates the demo data. Campaign dates are relative to the day of seeding.

## Product data and backtest

- **Product snapshot:** `03_input/products/<date>/`. The app loads the newest one at start (`manage.py load_products`).
  It uses the full local deposit scrapes if present, otherwise the committed demo subset (`demo_*.csv`).
- **Update Bunds, yield curve and €STR:** `manage.py refresh_bunds`, or the button "Update Bunds & yield curve" in
  the admin panel (Product data). It downloads the Bundesbank reference prices and yields, the Finanzagentur list of
  outstanding securities, the Bundesbank yield curve and €STR (ECB), checks them, writes a new folder
  `03_input/products/<today>/` and loads it. All other files (deposits, call money, ETFs, brokers, €STR swap curve)
  are copied from the newest folder, so the snapshot counts as of today although deposit rates keep their own date.
  `--no-load` only writes the folder. Internet needed; see `products/refresh.py`.
- `manage.py build_demo_products` rebuilds the committed demo subset and the ETF eligibility flags from the local full
  data (needs the git-ignored files).
- `manage.py backtest` recomputes the old kill-criterion backtest from `03_input/backtest/rates_monthly.csv`; add
  `--fetch` to download fresh official data (ECB, Bundesbank; internet needed). It is kept for reference only and is
  not used as evidence: it compares average bank rates, not what the app would have proposed, because there is no
  history of which offers existed. The report uses the break-even call-money rate instead
  (`05_finance/call_money_break_even.md`).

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
- The app itself calls no AI model: the planner is deterministic and bank transactions are categorised by keyword
  rules. The only exception is optional dictation, which uses the browser's own speech recognition (Web Speech API,
  `static/js/voice.js`). AI (Claude Code) was used to build the app, not inside it.
- Secrets never go into the repository: `.env` is git-ignored (see `.env.example`).

## Copying or handing in the folder

**Leave these out:** `.env`, `.venv-*`, `02_databases/*.sqlite3`, `03_input/private/`, `03_input/products/raw/` and the full deposit scrapes `03_input/products/*/fixed_deposits.csv` and `call_money.csv` (third-party data, local use only), `.DS_Store` (and `Literature/` if sharing publicly). They're recreated automatically or are private.

A copied venv from another machine gets detected and rebuilt, so leaving it in is harmless but wastes space.

## Troubleshooting

- **macOS: "cannot be opened" / unidentified developer.** Go to System Settings → Privacy & Security → *Open Anyway*. Alternatively run `xattr -dr com.apple.quarantine <project folder>`. Since macOS 15, right-click → Open no longer bypasses this.
- **macOS: double-click does nothing / "permission denied".** The executable bit was lost while copying. Run `bash 04_executables/start_mac.command`, or `chmod +x` it once.
- **Windows: SmartScreen warning.** Click *More info → Run anyway*.
- **Windows: Python not found, although "python" opens the Microsoft Store.** That's a stub. Install Python from python.org.
- **"database is locked" / "disk I/O error".** The project is likely in a cloud-synced folder (iCloud Desktop & Documents, OneDrive). Move the project out of the synced folder, or set `ZINSTREPPE_DB_PATH` in `.env` to a local path (see `.env.example`).
