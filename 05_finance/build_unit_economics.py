"""Build the Zinstreppe unit-economics workbook (05_finance/Zinstreppe_Unit_Economics.xlsx).

Run:  ../.venv-mac.nosync/bin/python build_unit_economics.py
Inputs live in GLOBAL (scenario columns) and SEGMENTS (one column per age segment); every result is a formula.
Version 2 (1 Dec 2026): four age segments with a selectable sign-up mix, scenario multipliers, Google AdSense.
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.utils import column_index_from_string as CI
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).with_name("Zinstreppe_Unit_Economics.xlsx")

# ---------------------------------------------------------------- styles
FONT = "Arial"
F_BASE = Font(name=FONT, size=10)
F_BOLD = Font(name=FONT, size=10, bold=True)
F_TITLE = Font(name=FONT, size=14, bold=True)
F_SUB = Font(name=FONT, size=10, italic=True, color="595959")
F_INPUT = Font(name=FONT, size=10, color="0000FF")
F_INPUT_B = Font(name=FONT, size=10, color="0000FF", bold=True)
F_LINK = Font(name=FONT, size=10, color="008000")
F_LINK_B = Font(name=FONT, size=10, color="008000", bold=True)
F_HDR = Font(name=FONT, size=10, bold=True, color="FFFFFF")
F_MEMO = Font(name=FONT, size=10, italic=True, color="595959")
FILL_HDR = PatternFill("solid", fgColor="1F3864")
FILL_SEC = PatternFill("solid", fgColor="D9E1F2")
FILL_KEY = PatternFill("solid", fgColor="FFFF00")
FILL_OUT = PatternFill("solid", fgColor="E2EFDA")
FILL_BLEND = PatternFill("solid", fgColor="F2F2F2")
B_TOP = Border(top=Side(style="thin", color="000000"))
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
RIGHT = Alignment(horizontal="right")

EUR0 = '€#,##0;(€#,##0);"-"'
EUR2 = '€#,##0.00;(€#,##0.00);"-"'
EUR3 = '€#,##0.000;(€#,##0.000);"-"'
PCT1 = '0.0%;(0.0%);"-"'
PCT2 = '0.00%;(0.00%);"-"'
NUM0 = '#,##0;(#,##0);"-"'
NUM1 = '#,##0.0;(#,##0.0);"-"'
NUM2 = '#,##0.00;(#,##0.00);"-"'
NUM3 = '#,##0.000;(#,##0.000);"-"'
MULT = '0.00"x";(0.00"x");"-"'
USD2 = '$#,##0.00;($#,##0.00);"-"'
SIGNED = '+0.00;-0.00;0.00'
FMT = {"pct": PCT1, "pct2": PCT2, "eur0": EUR0, "eur2": EUR2, "num0": NUM0, "num1": NUM1, "num2": NUM2,
       "usd2": USD2, "mult": MULT, "signed": SIGNED}
SECTION = "section"

# ---------------------------------------------------------------- global inputs (Bear, Base, Bull)
# (key, label, unit, fmt, bear, base, bull, key_driver, source / rationale)
GLOBAL = [
    (SECTION, "A. Referral (affiliate) economics: same for all segments"),
    ("cpo", "Commission per qualified account (CPO)", "€ / account", "eur0", 30, 40, 55, True,
     "Public financeAds programs pay €35-40 per new Tagesgeld/Festgeld customer [S22-S25]; Base €40 is the top of that "
     "range. Awin listings €25-32.50, DKB €30 [S1] (snippets, login needed) support Bear €30. Bull €55 assumes a "
     "negotiated rate; no published program pays it (Raisin's €50 [S3] is a customer referral, not a commission). "
     "Broker CPOs not published [S12]. Get quotes from Awin/financeAds."),
    ("cov", "Affiliate coverage: share of recommended products with a paying program", "% of accounts", "pct",
     0.70, 0.70, 0.70, False,
     "Assumption. The engine is ad-blind, so some best picks (Bunds via the Finanzagentur, banks without a program) pay nothing."),
    ("loss", "Attribution loss (cookies, app-to-web tracking, ad blockers)", "% of accounts", "pct", 0.15, 0.15, 0.15,
     False, "Assumption. Awin programs use e.g. 30-day cookies [S1]."),
    ("umb", "Revenue share kept by partner / liability umbrella (Haftungsdach)", "% of referral revenue", "pct",
     0.10, 0.10, 0.10, False,
     "Assumption (blended), equal in all scenarios because it is a regulatory cost. Recommending specific ETFs/Bunds probably "
     "needs a licence or an umbrella, which keeps part of commissions [S11]. Check with a lawyer."),
    ("newplat", "Share of repeat openings at a NEW bank/platform (only these pay a CPO)", "% of openings", "pct",
     0.50, 0.50, 0.50, False,
     "Assumption. CPOs pay only a customer's first application per platform [S1]; switches inside a deposit "
     "marketplace or a second ETF at the same broker pay nothing."),
    ("delay", "Months from onboarding until the first repeat opening", "months", "num0", 6, 6, 6, False,
     "Assumption: typical promo-rate period of ~6 months."),
    ("volshare", "Share of placed money earning a volume commission", "% of volume", "pct", 0.0, 0.0, 0.0, False,
     "Speculative, so 0. The only example is a business-account program (FYRST 0.1% p.a. [S2]). Enter a value to test it; "
     "it matters most for the older segments, which place more money."),
    ("volrate", "Volume commission rate", "% p.a.", "pct2", 0.001, 0.001, 0.001, False, "FYRST on Awin [S2]."),
    (SECTION, "B. Direct bank ad slots (own portal, CPC billing as in the app)"),
    ("imp", "Direct ad impressions per session", "impressions", "num1", 1.5, 1.5, 1.5, False,
     "App design: 'Anzeige - Sponsored' slots."),
    ("fill", "Fill rate (share of impressions with a paying campaign)", "%", "pct", 0.50, 0.50, 0.50, False,
     "Assumption. Direct sales to banks."),
    ("ctr", "Click-through rate on direct ads", "%", "pct", 0.01, 0.01, 0.01, False, "Assumption."),
    ("cpc", "Price per click paid by the bank", "€ / click", "eur2", 0.80, 0.80, 0.80, False,
     "Google search CPC DE ~€1.32 average, finance €2-6 [S4]; a small app without search intent earns less."),
    ("adops", "Ad sales and ad-ops cost", "% of direct ad revenue", "pct", 0.20, 0.20, 0.20, False, "Assumption."),
    (SECTION, "C. Google AdSense (programmatic display ads on the pages): optional feature"),
    ("gs_on", "Google AdSense switched on? (1 = on, 0 = off)", "switch", "num0", 1, 1, 1, True,
     "Your choice. Off = the earlier model. On adds page-view revenue but also a conversion penalty (row below)."),
    ("pages", "Page views per session", "pages", "num1", 4.0, 4.0, 4.0, False,
     "Assumption: dashboard, goal, ladder, calendar pages."),
    ("adblock", "Share of page views with an ad blocker", "%", "pct", 0.32, 0.32, 0.32, False,
     "eMarketer via Horizont: 32% of German internet users block ads; other surveys 25-40% [S16]."),
    ("consent", "Share of users accepting ad cookies (personalised ads)", "%", "pct", 0.40, 0.40, 0.40, False,
     "etracker 2025: ~40% consent with equal accept/reject buttons; DACH benchmark ~35% [S17]."),
    ("rpm", "AdSense revenue per 1,000 ad-visible page views with consent (RPM)", "€ / 1,000 views", "eur2",
     5.0, 10.0, 20.0, True,
     "Vendor blogs: Germany $10-25, finance niche $20-50 [S15]. Those are self-reported and from content sites "
     "with many ads per page, so Base is set lower. Measure with your own AdSense account."),
    ("npf", "RPM of non-personalised ads, as a share of personalised RPM", "%", "pct", 0.50, 0.50, 0.50, False,
     "Assumption; Google says non-personalised ads earn less, without a figure."),
    ("gs_pen", "Loss in referral conversion when AdSense is on", "relative %", "pct", 0.05, 0.05, 0.05, False,
     "Assumption. Third-party ads (incl. competitors and banks the ranking did not pick) distract from the plan, "
     "take users off the page and weaken the 'neutral, ad-blind' message. Competitor and category blocking in AdSense "
     "reduces this. Set 0 to ignore."),
    (SECTION, "D. Variable costs: same for all segments"),
    ("host", "Hosting and database per active user per month", "€ / month", "eur2", 0.03, 0.03, 0.03, False,
     "Assumption (serverless)."),
    ("psd2price", "PSD2 aggregator price per connected user per month", "€ / month", "eur2", 0.30, 0.30, 0.30, False,
     "finAPI €0.30/user at 1,001-5,000 users [S6]; GoCardless €0.25 per requisition/month [S7]."),
    ("tok_in", "LLM input tokens per active user per month", "tokens", "num0", 30000, 30000, 30000, False,
     "Assumption."),
    ("tok_out", "LLM output tokens per active user per month", "tokens", "num0", 5000, 5000, 5000, False,
     "Assumption."),
    ("p_in", "LLM price, input", "$ / 1M tokens", "usd2", 0.10, 0.10, 0.10, False, "Claude Haiku 5.5 [S10]."),
    ("p_out", "LLM price, output", "$ / 1M tokens", "usd2", 0.50, 0.50, 0.50, False, "Claude Haiku 5.5 [S10]."),
    ("fx", "EUR per USD", "€ / $", "num2", 0.90, 0.90, 0.90, False, "Assumption; negligible effect."),
    ("supp_cost", "Cost per support contact", "€", "eur2", 5.0, 5.0, 5.0, False, "Assumption."),
    ("cac_org", "Cost per organic sign-up (referral bonuses, content)", "€ / sign-up", "eur2", 1.5, 1.5, 1.5, False,
     "Assumption."),
    (SECTION, "E. Fixed costs per year (full run-rate; Projection scales the early years down)"),
    ("fte", "Team size", "FTE", "num1", 2.0, 2.0, 2.0, False, "Assumption: founders plus part-time developer."),
    ("fte_cost", "Fully loaded cost per FTE", "€ / year", "eur0", 60000, 60000, 60000, False,
     "Assumption: founder salaries. At market rates (~€85k loaded, judgement) fixed costs rise by ~€50k/yr."),
    ("data", "Rate and product data licences", "€ / year", "eur0", 12000, 12000, 12000, False,
     "Assumption; get quotes. The MVP scrapes public data."),
    ("legal", "Legal, compliance, umbrella fixed fees, data protection", "€ / year", "eur0", 15000, 15000, 15000,
     False, "Assumption. Umbrella fees exist, amounts not public [S11]. Licence route still open."),
    ("ins", "Insurance (professional liability, cyber)", "€ / year", "eur0", 3000, 3000, 3000, False, "Assumption."),
    ("psd2fix", "PSD2 platform base fee", "€ / year", "eur0", 2400, 2400, 2400, False, "finAPI €200/month [S6]."),
    ("hostfix", "Hosting plans, monitoring, SaaS tools", "€ / year", "eur0", 4000, 4000, 4000, False, "Assumption."),
    ("acct", "Accounting and tax advisor", "€ / year", "eur0", 5000, 5000, 5000, False, "Assumption."),
    ("brand", "Brand and content marketing (not in CAC)", "€ / year", "eur0", 6000, 6000, 6000, False,
     "Assumption. An all-ages brand may need more."),
    ("other", "Other (travel, office, events)", "€ / year", "eur0", 3000, 3000, 3000, False, "Assumption."),
    (SECTION, "F. Finance"),
    ("disc", "Discount rate (cost of capital)", "% p.a.", "pct", 0.12, 0.12, 0.12, False,
     "Assumption; venture investors usually demand 30%+, so 12% is lenient."),
    ("lag", "Commission payment lag (sale to cash)", "months", "num0", 2, 2, 2, False,
     "Assumption: networks pay roughly 30-90 days after the sale."),
    (SECTION, "G. Scenario levers: multiply (or add to) every segment's Base value on the Segments table below"),
    ("m_act", "Activation multiplier", "x", "mult", 0.75, 1.0, 1.25, True, "Bear 0.75x, Bull 1.25x."),
    ("m_conv", "Referral-conversion multiplier", "x", "mult", 0.60, 1.0, 1.40, True, "Bear 0.6x, Bull 1.4x."),
    ("m_rep", "Repeat-openings multiplier (Bull = autopilot built)", "x", "mult", 0.50, 1.0, 3.0, True,
     "Bull assumes the autopilot proposes promo switches; it is not built yet."),
    ("m_churn", "Churn multiplier", "x", "mult", 1.50, 1.0, 0.75, True, "Bear: users leave 1.5x as fast."),
    ("d_paid", "Change in paid share of sign-ups (percentage points)", "pp", "signed", 0.20, 0.0, -0.10, True,
     "Added to each segment's paid share, capped between 0 and 100%."),
    ("m_cac", "Paid-CAC multiplier", "x", "mult", 1.50, 1.0, 0.70, True, "Bear 1.5x, Bull 0.7x."),
]
FIXED_KEYS = ["data", "legal", "ins", "psd2fix", "hostfix", "acct", "brand", "other"]

# ---------------------------------------------------------------- segment inputs (Base values)
SEG_NAMES = ["Students & trainees (18-25)", "Young professionals (26-35)", "Established savers (36-55)",
             "Best agers & retirees (56+)"]
SEG_SHORT = ["Students 18-25", "Young prof. 26-35", "Established 36-55", "56+"]
# (key, label, unit, fmt, [s1, s2, s3, s4], rationale)
SEGMENTS = [
    ("mixA", "Sign-up mix, preset 'All ages'", "% of sign-ups", "pct", [0.25, 0.30, 0.30, 0.15],
     "Assumption: a digital product still skews young. Must add up to 100%."),
    ("mixB", "Sign-up mix, preset 'Young only' (original concept)", "% of sign-ups", "pct", [0.45, 0.55, 0.0, 0.0],
     "Original target group: students and young professionals."),
    ("s_act", "Activation: share of sign-ups who build a ladder plan", "%", "pct", [0.40, 0.40, 0.35, 0.30],
     "Assumption. Older users: the 1-5-year goal framing fits less well (no exams or first car), and fewer use digital "
     "tools heavily (online banking 65-74: 83% per Bitkom, under 50% per vzbv [S20])."),
    ("s_conv", "Referral conversion: share of activated users opening at least 1 account via a link", "%", "pct",
     [0.25, 0.25, 0.28, 0.30],
     "Assumption. Fixed and call deposits are 'central' from age 45 (forsa [S21]), and older savers have more to place. "
     "Many young users already hold a neobroker account and earn no CPO."),
    ("s_acc", "New product accounts per converting user (onboarding)", "accounts", "num2", [1.5, 1.5, 1.7, 1.8],
     "Assumption. Larger balances are spread over several banks to stay under the €100k deposit-insurance limit."),
    ("s_rep", "Repeat openings per converted user per year (no autopilot)", "openings / yr", "num2",
     [0.5, 0.5, 0.6, 0.8],
     "Assumption. Switching pays more with more money: 1 pp more on €40k is €400/yr, on €3k only €30."),
    ("s_nq", "Non-qualification (minimum deposit not met, KYC drop-off, clawback)", "%", "pct",
     [0.30, 0.25, 0.20, 0.15], "Assumption. Small balances miss minimum deposits more often [S1]."),
    ("s_vol", "Average money placed per converting user", "€", "eur0", [3000, 8000, 20000, 40000],
     "Assumption, scaled to wealth by age: median household net wealth €17.3k under 35 vs €172.5k at 75+ "
     "(Bundesbank PHF 2023 via IW [S18]; includes property). Only used by the volume commission."),
    ("s_churn", "Monthly churn of active users", "% / month", "pct", [0.045, 0.040, 0.035, 0.030],
     "Assumption. Young users move, graduate and switch apps more; older savers are more loyal once set up."),
    ("s_paid", "Share of sign-ups from paid channels", "%", "pct", [0.35, 0.40, 0.50, 0.55],
     "Assumption. Students can be reached organically (campus, word of mouth); older savers mostly through paid "
     "search and social, where Check24, Verivox, Biallo and Finanztip already compete."),
    ("s_cacp", "Cost per paid sign-up", "€ / sign-up", "eur2", [8.0, 10.0, 14.0, 16.0],
     "Assumption; no German benchmark per sign-up. Bux ~€15 per customer [S8]. 'Festgeld'/'Tagesgeld' search terms "
     "are contested by comparison portals [S4]."),
    ("s_sess", "Sessions per active user per month", "sessions", "num1", [2.0, 2.0, 2.0, 3.0],
     "Assumption. Retirees have more time and check rates more often."),
    ("s_psd2", "Share of active users with a live PSD2 bank connection", "%", "pct", [0.30, 0.30, 0.30, 0.20],
     "Assumption. Older users are more reluctant to connect a bank account."),
    ("s_supp", "Support contacts per active user per month", "%", "pct", [0.010, 0.010, 0.012, 0.020],
     "Assumption. Older users ask for help more often."),
]
# chain key -> (segment row key, scenario lever key, how)
SEG_MAP = {"act": ("s_act", "m_act", "mul"), "conv": ("s_conv", "m_conv", "mul"), "acc": ("s_acc", None, None),
           "rep": ("s_rep", "m_rep", "mul"), "nq": ("s_nq", None, None), "vol": ("s_vol", None, None),
           "churn": ("s_churn", "m_churn", "mul"), "paid": ("s_paid", "d_paid", "add"),
           "cac_paid": ("s_cacp", "m_cac", "mul"), "sess": ("s_sess", None, None),
           "psd2share": ("s_psd2", None, None), "supp_rate": ("s_supp", None, None)}

SOURCES = [
    ("S1", "Awin merchant profiles for German banks: Tagesgeld €32.50 and Festgeld €25 CPO, 'only for a customer's first "
           "application'; DKB €30 CPO; Bigbank 30-day cookie.", "https://ui.awin.com/merchant-profile/11878",
     "Search snippets of program listings; check terms in the Awin dashboard."),
    ("S2", "FYRST on Awin: Festgeld 0.1% of the amount p.a. for the term (business accounts).",
     "https://ui.awin.com/merchant-profile/16612", "Snippet; profile ID not confirmed for this listing."),
    ("S3", "Raisin customer referral: €50 for the referred customer and €50 for the referrer.",
     "https://www.raisin.com/de-de/referral/", "Customer referral, not an affiliate program."),
    ("S4", "Google Ads CPC Germany: average ~€1.32 (Q1 2026); finance/insurance €2-6; no benchmark with a disclosed method.",
     "https://www.shopify.com/de/blog/google-ads-kosten ; https://braverytechnology.com/de/?p=3080 ; https://ostend.digital/?p=35904",
     "Agency estimates."),
    ("S5", "Display banner TKP (CPM) typically €2-8 in Germany.", "https://rechner-portal.de/finanzen/selbststaendigkeit/tkp-rechner",
     "Weak source."),
    ("S6", "finAPI price list: e.g. €0.30 per user for 1,001-5,000 users; AIS licence €200/month up to 200 users.",
     "https://www.finapi.io/en/prices/", "Official page; table partly garbled when read."),
    ("S7", "GoCardless Bank Account Data: paid tier €100/month + €0.25 per requisition/month.",
     "https://gocardless.com/bank-account-data/personal-finance", "Official page."),
    ("S8", "Bux free-share campaign in Germany: CAC of about €15.", "https://omr.com/en/bux-free-shares-growth/",
     "Journalistic estimate."),
    ("S9", "Finance app day-30 retention ~2% (Adjust 2025) to 4.5% (AppsFlyer).",
     "https://getstream.io/blog/app-retention-guide ; https://businessofapps.com/?p=98027", "Per install."),
    ("S10", "Anthropic API: Claude Haiku 5.5 $0.10 / $0.50 per 1M input/output tokens; Claude Sonnet 5.5 $2 / $10.",
     "https://platform.claude.com/docs/en/about-claude/pricing", "Model table as of 3 Nov 2026."),
    ("S11", "Liability umbrella (Haftungsdach): fixed fees plus retention of part of commissions; amounts not public.",
     "https://www.dasinvestment.com/warum-vermittler-gern-unter-haftungsdaecher-schluepfen/", "Structure only."),
    ("S12", "Scalable Capital and comdirect run affiliate programs; amounts not public.",
     "https://de.scalable.capital/en/affiliate ; https://www.comdirect.de/cms/partnerprogramm.html", "No amounts."),
    ("S13", "Trade Republic: >5m customers in Germany (2025).",
     "https://www.boersen-zeitung.de/banken-finanzen/trade-republic-steigert-kundengelder-und-verdoppelt-nutzerzahl",
     "Press report."),
    ("S14", "Destatis: 2,864,200 students, winter term 2025/26.",
     "https://www.destatis.de/DE/Presse/Pressemitteilungen/Zahl-der-Woche/2026/PD26_41_p002.html", "Press release."),
    ("S15", "AdSense RPM: Germany $10-25 (general), finance niche $20-50; Mediavine €15-35 for EU bloggers.",
     "https://www.ranktracker.com/de/blog/geographic-variations-in-cpc-and-rpm-for-adsense/ ; "
     "https://www.ranktracker.com/de/blog/which-niches-have-the-highest-rpm-in-adsense/",
     "SEO-vendor blogs, self-reported, USD; weak. Base is set lower on purpose."),
    ("S16", "Ad blockers: 32% of German internet users (eMarketer); other surveys 25-40%.",
     "https://www.horizont.net/medien/nachrichten/e-marketer-jeder-dritte-deutsche-internetnutzer-nutzt-adblocker-169506",
     "Survey-based; date of the eMarketer figure unclear."),
    ("S17", "Cookie consent in Germany: ~40% with equal accept/reject buttons (etracker 2025); DACH benchmark ~35%.",
     "https://peakace.agency/en/latest/consent-optimisation/", "Industry benchmarks."),
    ("S18", "Bundesbank PHF 2023 (IW evaluation): median household net wealth €103,100; under-35 median €17,300; 75+ median "
            "€172,500. Net wealth incl. property.",
     "https://www.iwkoeln.de/studien/judith-niehues-maximilian-stockhausen-ein-vermoegensvergleich-nach-altersgruppen.html",
     "Official survey data, evaluated by IW."),
    ("S19", "Population end of 2025: 83,467,117; 20-60 years 50.4%, over 60 31% (Destatis via Umweltbundesamt).",
     "https://www.umweltbundesamt.de/system/files/medien/384/bilder/dateien/3_Abb_Altersstruktur-2026-08-06.pdf",
     "Used for the 'adults 20+' reference (about 68m)."),
    ("S20", "Online banking among 65-74-year-olds: 83% (Bitkom 2025) vs. under 50% for 65-75 (vzbv 2024).",
     "https://www.bitkom.org/Presse/Presseinformation/Online-Banking-auf-Hoechststand-Bankfilialen-unter-Druck ; "
     "https://www.vzbv.de/sites/default/files/2026-03/25-02-03_vzbv_Bericht_Nutzung%20Onlinebanking_final.pdf",
     "Methods differ."),
    ("S21", "Barmenia Gothaer / forsa: Festgeld and Tagesgeld play a central role from age 45; Bankenverband: Tagesgeld "
            "most popular product (37%).",
     "https://www.experten.de/id/4949548/Geldanlage-wird-zur-Generationenfrage-Junge-investieren-digital-Aeltere-bleiben-klassisch/index.pdf ; "
     "https://bankenverband.de/sites/default/files/medien/4/dokumente/2025-01-07-charts-geldanlage_2024-25.pdf",
     "Surveys."),
    ("S22", "financeAds, Bank of Scotland: €40 per sale (Tagesgeld or Festgeld account opened and legitimised); "
            "30-day cookie.",
     "https://www.financeads.net/partnerprogramme/bankofscotland/",
     "Public program page, read 9 Dec 2026; no validity date shown."),
    ("S23", "financeAds, Hamburg Direct Bank: €35 per Tagesgeld sale with at least €1,000 paid in, +€10 for a Festgeld "
            "within 2 months; 90-day cookie.",
     "https://www.financeads.net/partnerprogramme/hamburg_direct_bank/",
     "Public program page, read 9 Dec 2026; no validity date shown; page also states 'up to €45'."),
    ("S24", "financeAds, Suresse Direkt Bank: €35 per Tagesgeld/Festgeld sale, new customers only, after the deposit "
            "is paid in; 30-day cookie.",
     "https://www.financeads.net/partnerprogramme/suresse_direkt_bank/",
     "Public program page, read 9 Dec 2026; no validity date shown."),
    ("S25", "financeAds, UmweltBank: €40 per Tagesgeld account (€50 per Girokonto), first-time new customers only, "
            "after video identification; 60-day cookie.",
     "https://www.financeads.net/partnerprogramme/umweltbank/",
     "Public program page, read 9 Dec 2026; no validity date shown."),
    ("Int","Project documents: README.md, 00_context/plan_ladder_optimizer.md, 00_context/zinstreppe-concept.md.",
     "local", "Internal."),
]


# ---------------------------------------------------------------- helpers
def put(ws, ref, value, font=F_BASE, fmt=None, fill=None, align=None):
    c = ws[ref]
    c.value = value
    c.font = font
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if align:
        c.alignment = align
    return c


def header_row(ws, row, labels, start_col=1, height=None):
    for i, lab in enumerate(labels):
        c = ws.cell(row=row, column=start_col + i, value=lab)
        c.font = F_HDR
        c.fill = FILL_HDR
        c.alignment = CENTER
    if height:
        ws.row_dimensions[row].height = height


def section_row(ws, row, text, ncols):
    for col in range(1, ncols + 1):
        ws.cell(row=row, column=col).fill = FILL_SEC
    ws.cell(row=row, column=1, value=text).font = F_BOLD


wb = Workbook()
ws_r = wb.active
ws_r.title = "README"

# ====================================================================== Assumptions
ws_a = wb.create_sheet("Assumptions")
A, SR = {}, {}
ws_a.column_dimensions["A"].width = 3
ws_a.column_dimensions["B"].width = 64
ws_a.column_dimensions["C"].width = 18
for col in "DEFG":
    ws_a.column_dimensions[col].width = 15
ws_a.column_dimensions["H"].width = 95
put(ws_a, "A1", "Zinstreppe: assumptions (all model inputs)", F_TITLE)
put(ws_a, "A2", "Blue = input. Yellow = key driver or choice. Black = formula. Green = link to another sheet.", F_SUB)
put(ws_a, "B4", "Scenario (Bear / Base / Bull)", F_BOLD)
put(ws_a, "E4", "Base", F_INPUT_B, fill=FILL_KEY, align=CENTER)
put(ws_a, "F4", "index:", F_MEMO, align=RIGHT)
put(ws_a, "G4", "=MATCH($E$4,$D$8:$F$8,0)", align=CENTER)
put(ws_a, "B5", "Target market (All ages / Young only)", F_BOLD)
put(ws_a, "E5", "All ages", F_INPUT_B, fill=FILL_KEY, align=CENTER)
put(ws_a, "F5", "index:", F_MEMO, align=RIGHT)
put(ws_a, "G5", '=IF($E$5="Young only",2,1)', align=CENTER)
put(ws_a, "H4", "Bear and Bull change only the yellow key drivers; everything else equals Base.", F_MEMO)
put(ws_a, "H5", "Chooses which sign-up mix row of the Segments table is used everywhere.", F_MEMO)
for cell, opts in (("E4", '"Bear,Base,Bull"'), ("E5", '"All ages,Young only"')):
    dv = DataValidation(type="list", formula1=opts, allow_blank=False)
    ws_a.add_data_validation(dv)
    dv.add(cell)

put(ws_a, "A7", "GLOBAL INPUTS", F_BOLD)
header_row(ws_a, 8, ["", "Parameter", "Unit", "Bear", "Base", "Bull", "Active", "Source / rationale"])
r = 9
for item in GLOBAL:
    if item[0] == SECTION:
        section_row(ws_a, r, item[1], 8)
        r += 1
        continue
    key, label, unit, fmt, bear, base, bull, keydrv, src = item
    A[key] = r
    put(ws_a, f"B{r}", label, align=WRAP)
    put(ws_a, f"C{r}", unit, F_MEMO)
    for col, v in zip("DEF", (bear, base, bull)):
        put(ws_a, f"{col}{r}", v, F_INPUT, FMT[fmt])
    if keydrv:
        for col in "DEF":
            ws_a[f"{col}{r}"].fill = FILL_KEY
    put(ws_a, f"G{r}", f"=INDEX(D{r}:F{r},$G$4)", F_BOLD, FMT[fmt])
    put(ws_a, f"H{r}", src, F_MEMO, align=WRAP)
    r += 1
A["fixed"] = r
put(ws_a, f"B{r}", "Total fixed costs per year", F_BOLD)
put(ws_a, f"C{r}", "€ / year", F_MEMO)
for col in "DEFG":
    others = "+".join(f"{col}{A[k]}" for k in FIXED_KEYS)
    c = put(ws_a, f"{col}{r}", f"={col}{A['fte']}*{col}{A['fte_cost']}+{others}", F_BOLD, EUR0, FILL_OUT)
    c.border = B_TOP
r += 3

put(ws_a, f"A{r}", "SEGMENTS (Base values; the scenario levers in section G scale the activation, conversion, repeat, "
                   "churn, paid-share and paid-CAC rows)", F_BOLD)
r += 1
SEG_HDR = r
header_row(ws_a, r, ["", "Parameter", "Unit"] + SEG_NAMES + ["Source / rationale"], height=30)
r += 1
for key, label, unit, fmt, vals, src in SEGMENTS:
    SR[key] = r
    put(ws_a, f"B{r}", label, align=WRAP)
    put(ws_a, f"C{r}", unit, F_MEMO)
    for col, v in zip("DEFG", vals):
        put(ws_a, f"{col}{r}", v, F_INPUT, FMT[fmt])
    put(ws_a, f"H{r}", src, F_MEMO, align=WRAP)
    r += 1
    if key == "mixB":
        SR["mix"] = r
        put(ws_a, f"B{r}", "Sign-up mix used (from the target-market choice)", F_BOLD)
        put(ws_a, f"C{r}", "% of sign-ups", F_MEMO)
        for col in "DEFG":
            put(ws_a, f"{col}{r}", f"=IF($G$5=2,{col}{SR['mixB']},{col}{SR['mixA']})", F_BOLD, PCT1, FILL_OUT)
        put(ws_a, f"H{r}", f'="Check: mix adds up to "&TEXT(SUM(D{r}:G{r}),"0%")&" (must be 100%)"', F_MEMO)
        r += 1
ws_a.freeze_panes = "D9"
MIX = f"Assumptions!$D${SR['mix']}:$G${SR['mix']}"
MIXA = f"Assumptions!$D${SR['mixA']}:$G${SR['mixA']}"
MIXB = f"Assumptions!$D${SR['mixB']}:$G${SR['mixB']}"
SEGCOLS = "DEFG"  # segment columns on Assumptions


def resolver(scen_of, override=None):
    """Return f(key, seg_index) -> Excel expression for an input, given scen_of(key) -> Assumptions column (D/E/F/G).
    override maps a global/lever key to an Excel expression that replaces the Assumptions cell."""
    override = override or {}

    def lev(k):
        return override.get(k, f"Assumptions!${scen_of(k)}${A[k]}")

    def res(key, s):
        if key in SEG_MAP:
            skey, lever, how = SEG_MAP[key]
            base = f"Assumptions!${SEGCOLS[s]}${SR[skey]}"
            if how == "mul":
                return f"({base}*{lev(lever)})"
            if how == "add":
                return f"MIN(1,MAX(0,{base}+{lev(lever)}))"
            return base
        return lev(key)
    return res


# ---------------------------------------------------------------- the per-segment chain
# (key, label, unit, fmt, template, note, style, blend)  blend: S = sign-up weighted, A = active weighted, X = special, "" = none
CHAIN = [
    (SECTION, "1. Onboarding referral revenue (once per sign-up)"),
    ("actd", "Activated users per sign-up", "%", PCT1, "={a:act}", "activation rate", None, "S"),
    ("conv_eff", "Referral conversion after AdSense penalty", "%", PCT1, "={a:conv}*(1-{a:gs_on}*{a:gs_pen})",
     "conversion x (1 - AdSense on x penalty)", None, "X"),
    ("qual_onb", "Qualified paid accounts per sign-up", "accounts", NUM3,
     "={u:actd}*{u:conv_eff}*{a:acc}*{a:cov}*(1-{a:loss})*(1-{a:nq})",
     "activation x conversion x accounts x coverage x (1 - loss) x (1 - non-qualification)", None, "S"),
    ("gross_onb", "Gross onboarding commission per sign-up", "€", EUR2, "={u:qual_onb}*{a:cpo}", "x CPO", None, "S"),
    ("umb_onb", "Less partner / umbrella share", "€", EUR2, "=-{u:gross_onb}*{a:umb}", "", None, "S"),
    ("net_onb", "Net onboarding referral revenue per sign-up", "€", EUR2, "={u:gross_onb}+{u:umb_onb}", "", "total", "S"),
    (SECTION, "2. Recurring referral revenue per active user per year"),
    ("qual_rep_raw", "Qualified repeat accounts per active user-year, once past the delay", "accounts", NUM3,
     "={u:conv_eff}*{a:rep}*{a:newplat}*{a:cov}*(1-{a:loss})*(1-{a:nq})",
     "conversion x openings per converted user x new-platform share x coverage x (1 - loss) x (1 - non-qual.)", None, "A"),
    ("rep_factor", "Share of active users past the first-repeat delay (steady state)", "%", PCT1,
     "=(1-{a:churn})^{a:delay}", "(1 - churn) ^ delay", None, ""),
    ("qual_rep", "Qualified repeat accounts per active user-year (steady state)", "accounts", NUM3,
     "={u:qual_rep_raw}*{u:rep_factor}", "", None, "A"),
    ("rep_rev", "Repeat referral commission (gross)", "€", EUR2, "={u:qual_rep}*{a:cpo}", "x CPO", None, "A"),
    ("vol_rev", "Volume commission (gross)", "€", EUR2, "={u:conv_eff}*{a:vol}*{a:volshare}*{a:volrate}",
     "conversion x money placed x share with volume commission x rate", None, "A"),
    ("umb_rec", "Less partner / umbrella share", "€", EUR2, "=-({u:rep_rev}+{u:vol_rev})*{a:umb}", "", None, "A"),
    (SECTION, "3. Advertising revenue per active user per year"),
    ("imps", "Direct ad impressions sold", "impressions", NUM1, "={a:sess}*{a:imp}*{a:fill}*12",
     "sessions x impressions x fill x 12", None, "A"),
    ("ad_rev", "Direct bank ads (CPC)", "€", EUR2, "={u:imps}*{a:ctr}*{a:cpc}", "x CTR x CPC", None, "A"),
    ("gs_pv", "Ad-visible page views (AdSense)", "views", NUM0, "={a:sess}*{a:pages}*12*(1-{a:adblock})",
     "sessions x pages x 12 x (1 - ad-block share)", None, "A"),
    ("gs_rpm", "Effective AdSense RPM after consent mix", "€ / 1,000", EUR2,
     "={a:rpm}*({a:consent}+(1-{a:consent})*{a:npf})", "RPM x (consent + (1 - consent) x non-personalised share)", None, ""),
    ("gs_rev", "Google AdSense revenue", "€", EUR2, "={u:gs_pv}*{u:gs_rpm}/1000*{a:gs_on}", "x switch", None, "A"),
    ("rec_rev", "Recurring revenue per active user-year (net of partner share)", "€", EUR2,
     "={u:rep_rev}+{u:vol_rev}+{u:umb_rec}+{u:ad_rev}+{u:gs_rev}", "", "total", "A"),
    (SECTION, "4. Variable costs per active user per year"),
    ("c_host", "Hosting and database", "€", EUR2, "={a:host}*12", "", None, "A"),
    ("c_psd2", "PSD2 aggregator", "€", EUR2, "={a:psd2share}*{a:psd2price}*12", "", None, "A"),
    ("c_llm", "LLM API", "€", EUR3, "=({a:tok_in}*{a:p_in}+{a:tok_out}*{a:p_out})/1000000*{a:fx}*12", "", None, "A"),
    ("c_supp", "Customer support", "€", EUR2, "={a:supp_rate}*{a:supp_cost}*12", "", None, "A"),
    ("c_adops", "Ad sales and ad-ops (direct ads only)", "€", EUR2, "={u:ad_rev}*{a:adops}", "", None, "A"),
    ("c_total", "Total variable cost per active user-year", "€", EUR2,
     "={u:c_host}+{u:c_psd2}+{u:c_llm}+{u:c_supp}+{u:c_adops}", "", "total", "A"),
    (SECTION, "5. Contribution and lifetime"),
    ("contrib_yr", "Contribution per active user-year", "€", EUR2, "={u:rec_rev}-{u:c_total}", "", "total", "A"),
    ("life_m", "Expected active lifetime", "months", NUM1, "=1/{a:churn}", "1 / monthly churn", None, ""),
    ("yrs", "Active user-years per sign-up", "years", NUM3, "={u:actd}*{u:life_m}/12",
     "activation x lifetime in years; also the weight for blending per-user rows", None, "S"),
    ("ltv_signup", "LTV per sign-up (undiscounted)", "€", EUR2, "={u:net_onb}+{u:yrs}*{u:contrib_yr}",
     "onboarding referral + active years x contribution", "total", "S"),
    ("d_m", "Monthly discount rate", "%", PCT2, "=(1+{a:disc})^(1/12)-1", "", None, ""),
    ("lagf", "Discount factor for the commission lag", "factor", NUM3, "=(1+{u:d_m})^(-{a:lag})", "", None, ""),
    ("dltv_signup", "Discounted LTV per sign-up (investor view, incl. lag)", "€", EUR2,
     "={u:net_onb}*{u:lagf}+{u:actd}*(({u:contrib_yr}-{u:rep_rev}*(1-{a:umb}))/12/({u:d_m}+{a:churn})"
     "+{u:qual_rep_raw}*{a:cpo}*(1-{a:umb})/12*((1-{a:churn})/(1+{u:d_m}))^{a:delay}/({u:d_m}+{a:churn})*{u:lagf})",
     "present value with geometric churn; repeat commissions after the delay; commissions after the lag. With a "
     "negative contribution, discounting shrinks losses and can lift this above the undiscounted LTV", "total", "S"),
    (SECTION, "6. Customer acquisition"),
    ("cac", "Blended CAC per sign-up", "€", EUR2, "={a:paid}*{a:cac_paid}+(1-{a:paid})*{a:cac_org}",
     "paid share x paid CAC + organic share x organic cost", "total", "S"),
    ("cac_conv", "CAC per converting user (opens at least 1 account)", "€", EUR2,
     "={u:cac}/({u:actd}*{u:conv_eff})", "compare with the CPO", "key", "X"),
    (SECTION, "7. Verdict"),
    ("profit_signup", "LTV - CAC per sign-up", "€", EUR2, "={u:ltv_signup}-{u:cac}", "> 0: each sign-up adds profit",
     "key", "S"),
    ("ltv_cac", "LTV / CAC", "x", MULT, "=IFERROR({u:ltv_signup}/{u:cac},0)", ">3x healthy, <1x loses money", "key", "X"),
    ("dltv_cac", "Discounted LTV / CAC", "x", MULT, "=IFERROR({u:dltv_signup}/{u:cac},0)", "", "key", "X"),
    (SECTION, "8. Revenue mix in steady state (per active user-year)"),
    ("k", "Sign-ups needed per active user per year", "sign-ups", NUM2, "=1/{u:yrs}", "replaces churned users", None, "X"),
    ("mix_onb", "Onboarding referral", "€", EUR2, "={u:k}*{u:net_onb}", "", None, "X"),
    ("mix_rep", "Repeat referral (net)", "€", EUR2, "={u:rep_rev}*(1-{a:umb})", "", None, "A"),
    ("mix_vol", "Volume commission (net)", "€", EUR2, "={u:vol_rev}*(1-{a:umb})", "", None, "A"),
    ("mix_ads", "Direct bank ads", "€", EUR2, "={u:ad_rev}", "", None, "A"),
    ("mix_gs", "Google AdSense", "€", EUR2, "={u:gs_rev}", "", None, "A"),
    ("arpu", "Revenue per active user-year (ARPU)", "€", EUR2,
     "={u:mix_onb}+{u:mix_rep}+{u:mix_vol}+{u:mix_ads}+{u:mix_gs}", "", "total", "X"),
    ("sh_ads", "Share of revenue from advertising (direct + AdSense)", "%", PCT1,
     "=IFERROR(({u:mix_ads}+{u:mix_gs})/{u:arpu},0)", "", "key", "X"),
    ("sh_gs", "  of which Google AdSense", "%", PCT1, "=IFERROR({u:mix_gs}/{u:arpu},0)", "", None, "X"),
    (SECTION, "9. Helpers for the 'what must be true' levers and grids (per sign-up)"),
    ("slope_onb", "Profit per sign-up per €1 of CPO, onboarding part", "€", NUM3, "={u:qual_onb}*(1-{a:umb})", "", None, "S"),
    ("slope", "Profit per sign-up per €1 of CPO, total", "€", NUM3,
     "=(1-{a:umb})*({u:qual_onb}+{u:yrs}*{u:qual_rep})", "", None, "S"),
    ("rsig", "Repeat-referral contribution per sign-up", "€", EUR2, "={u:yrs}*{u:rep_rev}*(1-{a:umb})", "", None, "S"),
    ("adsig_cpc", "Direct-ad contribution per sign-up", "€", EUR2, "={u:yrs}*{u:ad_rev}*(1-{a:adops})", "", None, "S"),
    ("adsig_gs", "AdSense contribution per sign-up", "€", EUR2, "={u:yrs}*{u:gs_rev}", "", None, "S"),
]
U = {}
r = 6
for item in CHAIN:
    if item[0] == SECTION:
        r += 1
        continue
    U[item[0]] = r
    r += 1
CHAIN_LAST = r


def write_block(ws, first_col, scen_of, row_off=0, labels=False, style_cells=True, override=None):
    """Write the chain for 4 segments (columns first_col..+3) and a blended column (first_col+4)."""
    res = resolver(scen_of, override)
    cols = [CL(CI(first_col) + i) for i in range(5)]
    seg_cols, bcol = cols[:4], cols[4]
    r = 6
    for item in CHAIN:
        if item[0] == SECTION:
            if labels:
                section_row(ws, r + row_off, item[1], 8)
            r += 1
            continue
        key, label, unit, fmt, tmpl, note, style, blend = item
        row = U[key] + row_off
        if labels:
            put(ws, f"A{row}", label, F_BOLD if style in ("total", "key") else F_BASE, align=WRAP)
            put(ws, f"B{row}", unit, F_MEMO)
            put(ws, f"H{row}", note, F_MEMO, align=WRAP)
        font = F_BOLD if style in ("total", "key") else F_BASE
        for s, col in enumerate(seg_cols):
            f = tmpl
            for k in list(SEG_MAP) + [g[0] for g in GLOBAL if g[0] != SECTION]:
                f = f.replace("{a:" + k + "}", res(k, s))
            for k in U:
                f = f.replace("{u:" + k + "}", f"{col}{U[k] + row_off}")
            assert "{" not in f, (key, f)
            c = put(ws, f"{col}{row}", f, font if style_cells else F_MEMO, fmt)
            if style == "total" and style_cells:
                c.border = B_TOP
        # blended column
        rng = lambda k: f"{seg_cols[0]}{U[k] + row_off}:{seg_cols[3]}{U[k] + row_off}"
        b = lambda k: f"{bcol}{U[k] + row_off}"
        bf = None
        if blend == "S":
            bf = f"=SUMPRODUCT({MIX},{rng(key)})"
        elif blend == "A":
            bf = f"=IFERROR(SUMPRODUCT({MIX},{rng('yrs')},{rng(key)})/SUMPRODUCT({MIX},{rng('yrs')}),0)"
        elif blend == "X":
            special = {
                "conv_eff": f"=IFERROR(SUMPRODUCT({MIX},{rng('actd')},{rng('conv_eff')})/SUMPRODUCT({MIX},{rng('actd')}),0)",
                "cac_conv": f"=IFERROR({b('cac')}/SUMPRODUCT({MIX},{rng('actd')},{rng('conv_eff')}),0)",
                "ltv_cac": f"=IFERROR({b('ltv_signup')}/{b('cac')},0)",
                "dltv_cac": f"=IFERROR({b('dltv_signup')}/{b('cac')},0)",
                "k": f"=IFERROR(1/{b('yrs')},0)",
                "mix_onb": f"={b('k')}*{b('net_onb')}",
                "arpu": f"={b('mix_onb')}+{b('mix_rep')}+{b('mix_vol')}+{b('mix_ads')}+{b('mix_gs')}",
                "sh_ads": f"=IFERROR(({b('mix_ads')}+{b('mix_gs')})/{b('arpu')},0)",
                "sh_gs": f"=IFERROR({b('mix_gs')}/{b('arpu')},0)",
            }
            bf = special[key]
        if bf:
            c = put(ws, f"{bcol}{row}", bf, font if style_cells else F_MEMO, fmt)
            if style_cells:
                c.fill = FILL_BLEND
                if style == "total":
                    c.border = B_TOP
        r += 1
    return cols


# ====================================================================== Unit_Economics (Selected scenario)
ws_u = wb.create_sheet("Unit_Economics")
ws_u.column_dimensions["A"].width = 60
ws_u.column_dimensions["B"].width = 12
for col in "CDEFG":
    ws_u.column_dimensions[col].width = 15
ws_u.column_dimensions["H"].width = 70
put(ws_u, "A1", "Unit economics per user, by age segment (selected scenario)", F_TITLE)
put(ws_u, "A2", '="Scenario: "&Assumptions!$E$4&"   |   Target market: "&Assumptions!$E$5&'
                '"   |   Blended = weighted by the sign-up mix (per sign-up rows) or by active users (per active-user rows)"',
    F_SUB)
put(ws_u, "A3", "'Sign-up' = registered user (costs CAC). 'Active user' = activated and not yet churned.", F_SUB)
header_row(ws_u, 5, ["Metric", "Unit"] + SEG_NAMES + ["Blended (mix)", "How it is calculated"], height=30)
write_block(ws_u, "C", lambda k: "G", labels=True)
ws_u.freeze_panes = "C6"
ws_u.conditional_formatting.add(f"C{U['profit_signup']}:G{U['profit_signup']}",
                                CellIsRule(operator="lessThan", formula=["0"], font=Font(name=FONT, bold=True, color="C00000")))
ws_u.conditional_formatting.add(f"C{U['profit_signup']}:G{U['profit_signup']}",
                                CellIsRule(operator="greaterThan", formula=["0"], font=Font(name=FONT, bold=True, color="00803C")))


def UE(key, col="G"):
    return f"Unit_Economics!${col}${U[key]}"


# ====================================================================== Scenario_Calc (Bear, Base, Bull)
ws_c = wb.create_sheet("Scenario_Calc")
ws_c.column_dimensions["A"].width = 55
put(ws_c, "A1", "Scenario calculation block (Bear, Base, Bull side by side; feeds Break_Even). Do not edit.", F_TITLE)
SC = {}
for name, scol, first in (("Bear", "D", "C"), ("Base", "E", "H"), ("Bull", "F", "M")):
    cols = write_block(ws_c, first, lambda k, sc=scol: sc, labels=False, style_cells=False)
    SC[name] = cols
    for i, col in enumerate(cols):
        ws_c.column_dimensions[col].width = 13
        put(ws_c, f"{col}5", f"{name}: " + (SEG_SHORT[i] if i < 4 else "blended"), F_HDR, fill=FILL_HDR, align=CENTER)
    ws_c.row_dimensions[5].height = 30
for item in CHAIN:
    if item[0] != SECTION:
        put(ws_c, f"A{U[item[0]]}", item[1], F_MEMO)

# ====================================================================== Break_Even
ws_b = wb.create_sheet("Break_Even")
B = {}
ws_b.column_dimensions["A"].width = 60
ws_b.column_dimensions["B"].width = 13
for col in "CDEFGHIJ":
    ws_b.column_dimensions[col].width = 14
put(ws_b, "A1", "Break-even: how many users does Zinstreppe need?", F_TITLE)
put(ws_b, "A2", "Steady state: churned users are replaced by new sign-ups. Annual profit = sign-ups per year x (LTV - CAC "
                "per sign-up) - fixed costs, so break-even sign-ups = fixed costs / (LTV - CAC). If LTV <= CAC no size works.",
    F_SUB)
put(ws_b, "A3", '="Target market used in part A and C: "&Assumptions!$E$5', F_SUB)

# --- Part A: by scenario
r = 5
section_row(ws_b, r, "A. By scenario (target market from Assumptions!E5)", 6)
r += 1
header_row(ws_b, r, ["Metric", "Unit", "Bear", "Base", "Bull", "Selected"])
ws_b[f"F{r}"].value = '="Selected: "&Assumptions!$E$4'
r += 1
src_col = {"C": ("Scenario_Calc", SC["Bear"][4]), "D": ("Scenario_Calc", SC["Base"][4]),
           "E": ("Scenario_Calc", SC["Bull"][4]), "F": ("Unit_Economics", "G")}
fix_col = {"C": "D", "D": "E", "E": "F", "F": "G"}
ADULTS = 68.0e6
PA = [("fixed", "Annual fixed costs", "€ / year", EUR0), ("cac", "Blended CAC per sign-up", "€", EUR2),
      ("cac_conv", "CAC per converting user", "€", EUR2), ("ltv", "LTV per sign-up", "€", EUR2),
      ("ltv_cac", "LTV / CAC", "x", MULT), ("dltv_cac", "Discounted LTV / CAC", "x", MULT),
      ("ps", "LTV - CAC per sign-up", "€", EUR2), ("yrs", "Active user-years per sign-up", "years", NUM3),
      ("S", "BREAK-EVEN SIGN-UPS PER YEAR", "sign-ups / yr", NUM0),
      ("N", "BREAK-EVEN ACTIVE USERS", "users", NUM0), ("mk", "Acquisition spend per year at break-even", "€ / yr", EUR0),
      ("rev", "Revenue per year at break-even", "€ / yr", EUR0),
      ("adults", "Break-even active users as % of adults 20+ (~68m)", "%", PCT2),
      ("ads", "Advertising share of revenue (direct + AdSense)", "%", PCT1),
      ("read", "Reading", "", None)]
for key, label, unit, fmt in PA:
    B["A_" + key] = r
    put(ws_b, f"A{r}", label, F_BOLD if key in ("S", "N") else F_BASE)
    put(ws_b, f"B{r}", unit, F_MEMO)
    r += 1
B["adults_ref"] = r + 1
put(ws_b, f"A{r + 1}", "Reference: people aged 20+ in Germany, end of 2025 (83.47m x 81.4%) [S19]")
put(ws_b, f"C{r + 1}", ADULTS, F_INPUT, NUM0)
for col, (sheet, sc) in src_col.items():
    ref = lambda k: f"{sheet}!${sc}${U[k]}"
    g = lambda k: f"{col}{B['A_' + k]}"
    put(ws_b, g("fixed"), f"=Assumptions!${fix_col[col]}${A['fixed']}", F_LINK, EUR0)
    for k, uk, fmt in (("cac", "cac", EUR2), ("cac_conv", "cac_conv", EUR2), ("ltv", "ltv_signup", EUR2),
                       ("ltv_cac", "ltv_cac", MULT), ("dltv_cac", "dltv_cac", MULT), ("ps", "profit_signup", EUR2),
                       ("yrs", "yrs", NUM3), ("ads", "sh_ads", PCT1)):
        put(ws_b, g(k), f"={ref(uk)}", F_LINK, fmt)
    put(ws_b, g("S"), f'=IF({g("ps")}>0,{g("fixed")}/{g("ps")},"not reachable")', F_BOLD, NUM0, FILL_OUT, RIGHT)
    put(ws_b, g("N"), f'=IF(ISNUMBER({g("S")}),{g("S")}*{g("yrs")},"not reachable")', F_BOLD, NUM0, FILL_OUT, RIGHT)
    put(ws_b, g("mk"), f'=IF(ISNUMBER({g("S")}),{g("S")}*{g("cac")},"n/a")', F_BASE, EUR0, align=RIGHT)
    put(ws_b, g("rev"), f'=IF(ISNUMBER({g("N")}),{g("N")}*{ref("arpu")},"n/a")', F_BASE, EUR0, align=RIGHT)
    put(ws_b, g("adults"), f'=IF(ISNUMBER({g("N")}),{g("N")}/$C${B["adults_ref"]},"n/a")', F_BASE, PCT2, align=RIGHT)
    put(ws_b, g("read"), f'=IF(NOT(ISNUMBER({g("N")})),"LTV <= CAC: no break-even at any size",'
                         f'IF({g("N")}>1000000,"over 1m active users: not reachable in practice",'
                         f'IF({g("N")}>150000,"large: needs a top-3 market position","plausible order of magnitude")))',
        F_MEMO, align=WRAP)
ws_b.row_dimensions[B["A_read"]].height = 42

# --- Part B: market comparison (Selected scenario)
r = B["adults_ref"] + 2
section_row(ws_b, r, "B. Target market comparison (selected scenario): whole mix vs. each segment on its own", 8)
r += 1
header_row(ws_b, r, ["Metric", "Unit", "All ages mix", "Young only mix"] + SEG_SHORT, height=30)
r += 1
PB = [("cac", "Blended CAC per sign-up", "€", EUR2, "cac"), ("ltv", "LTV per sign-up", "€", EUR2, "ltv_signup"),
      ("ltv_cac", "LTV / CAC", "x", MULT, None), ("ps", "LTV - CAC per sign-up", "€", EUR2, "profit_signup"),
      ("yrs", "Active user-years per sign-up", "years", NUM3, "yrs"),
      ("S", "Break-even sign-ups per year", "sign-ups / yr", NUM0, None),
      ("N", "Break-even active users", "users", NUM0, None)]
for key, label, unit, fmt, uk in PB:
    B["B_" + key] = r
    put(ws_b, f"A{r}", label, F_BOLD if key in ("N", "ltv_cac") else F_BASE)
    put(ws_b, f"B{r}", unit, F_MEMO)
    r += 1
for j, col in enumerate("CDEFGH"):
    g = lambda k: f"{col}{B['B_' + k]}"
    for key, label, unit, fmt, uk in PB:
        if uk is None:
            continue
        if j == 0:
            f = f"=SUMPRODUCT({MIXA},Unit_Economics!$C${U[uk]}:$F${U[uk]})"
        elif j == 1:
            f = f"=SUMPRODUCT({MIXB},Unit_Economics!$C${U[uk]}:$F${U[uk]})"
        else:
            f = f"=Unit_Economics!${'CDEF'[j - 2]}${U[uk]}"
        put(ws_b, g(key), f, F_LINK if j >= 2 else F_BASE, fmt)
    put(ws_b, g("ltv_cac"), f"=IFERROR({g('ltv')}/{g('cac')},0)", F_BOLD, MULT)
    put(ws_b, g("S"), f'=IF({g("ps")}>0,$F${B["A_fixed"]}/{g("ps")},"not reachable")', F_BASE, NUM0, align=RIGHT)
    put(ws_b, g("N"), f'=IF(ISNUMBER({g("S")}),{g("S")}*{g("yrs")},"not reachable")', F_BOLD, NUM0, FILL_OUT, RIGHT)
put(ws_b, f"A{r}", "Each segment column assumes Zinstreppe signs up only that segment (fixed costs unchanged).", F_MEMO)
r += 2

# --- Part C: what must be true (Selected scenario, chosen mix)
section_row(ws_b, r, "C. What must be true? (selected scenario and target market; one lever at a time)", 6)
r += 1
B["target"] = r
put(ws_b, f"A{r}", "Target number of active users you consider achievable", F_BOLD)
put(ws_b, f"B{r}", "users", F_MEMO)
put(ws_b, f"F{r}", 50000, F_INPUT_B, NUM0, FILL_KEY)
r += 1
H = {}
helpers = [
    ("P", "LTV - CAC per sign-up (blended)", EUR2, f"={UE('profit_signup')}"),
    ("LTV", "LTV per sign-up (blended)", EUR2, f"={UE('ltv_signup')}"),
    ("CAC", "CAC per sign-up (blended)", EUR2, f"={UE('cac')}"),
    ("Y", "Active user-years per sign-up (blended)", NUM3, f"={UE('yrs')}"),
    ("so", "Profit per sign-up per €1 CPO, onboarding", NUM3, f"={UE('slope_onb')}"),
    ("sl", "Profit per sign-up per €1 CPO, total", NUM3, f"={UE('slope')}"),
    ("R", "Repeat-referral contribution per sign-up", EUR2, f"={UE('rsig')}"),
    ("Hc", "Direct-ad contribution per sign-up", EUR2, f"={UE('adsig_cpc')}"),
    ("Hg", "AdSense contribution per sign-up", EUR2, f"={UE('adsig_gs')}"),
    ("CPO", "Current CPO", EUR2, f"=Assumptions!$G${A['cpo']}"),
    ("RPM", "Current AdSense RPM", EUR2, f"=Assumptions!$G${A['rpm']}"),
    ("F", "Annual fixed costs", EUR0, f"=Assumptions!$G${A['fixed']}"),
    ("FS", "Fixed cost per sign-up at the target (= fixed / (target / active years per sign-up))", EUR2, None),
]
put(ws_b, f"A{r}", "Helper values", F_MEMO)
r += 1
for key, label, fmt, f in helpers:
    H[key] = r
    put(ws_b, f"A{r}", label, F_MEMO)
    if f is None:
        f = f"=F{H['F']}/(F{B['target']}/F{H['Y']})"
    put(ws_b, f"F{r}", f, F_LINK if f.count("!") == 1 and "/" not in f else F_BASE, fmt)
    r += 1


def h(k):
    return f"$F${H[k]}"


r += 1
header_row(ws_b, r, ["Lever (one at a time)", "Unit", "", "", "Current", "Needed"])
r += 1
LEV = [
    ("Required CPO", "€ / account", EUR2, f"={h('CPO')}",
     f'=IF({h("sl")}<=0,"n/a",{h("CPO")}+({h("FS")}-{h("P")})/{h("sl")})'),
    ("Maximum blended CAC per sign-up", "€ / sign-up", EUR2, f"={h('CAC')}",
     f'=IF({h("LTV")}-{h("FS")}<0,"not reachable even at €0 CAC",{h("LTV")}-{h("FS")})'),
    ("Required repeat openings, as a multiple of today's", "x", MULT, "1",
     f'=IF({h("R")}<=0,"n/a",MAX(0,1+({h("FS")}-{h("P")})/{h("R")}))'),
    ("Required advertising revenue (direct + AdSense), as a multiple of today's", "x", MULT, "1",
     f'=IF({h("Hc")}+{h("Hg")}<=0,"n/a",MAX(0,1+({h("FS")}-{h("P")})/({h("Hc")}+{h("Hg")})))'),
]
for label, unit, fmt, cur, f in LEV:
    put(ws_b, f"A{r}", label, F_BOLD)
    put(ws_b, f"B{r}", unit, F_MEMO)
    put(ws_b, f"E{r}", f"={cur}" if not cur.startswith("=") else cur, F_LINK, fmt)
    put(ws_b, f"F{r}", f, F_BOLD, fmt, FILL_OUT, RIGHT)
    r += 1
put(ws_b, f"A{r}", "Needed CPO, repeat and ad multiples are floors; CAC is a ceiling. Others stay at today's values.", F_MEMO)
r += 2


def grid(r0, title, row_label, col_label, row_vals, col_vals, row_fmt, col_fmt, fn):
    section_row(ws_b, r0, title, 10)
    put(ws_b, f"A{r0 + 1}", f"Rows: {row_label}. Columns: {col_label}. Cells: break-even active users (n/r = not reachable). "
                            "Green = at or below the target in part C. Blue headers are editable.", F_MEMO, align=WRAP)
    ws_b.row_dimensions[r0 + 1].height = 28
    hdr = r0 + 2
    put(ws_b, f"B{hdr}", "row \\ col", F_MEMO, align=CENTER)
    for j, v in enumerate(col_vals):
        put(ws_b, f"{CL(3 + j)}{hdr}", v, F_INPUT_B, col_fmt, align=CENTER)
    for i, v in enumerate(row_vals):
        rr = hdr + 1 + i
        put(ws_b, f"B{rr}", v, F_INPUT_B, row_fmt, align=CENTER)
        for j in range(len(col_vals)):
            p = fn(f"$B{rr}", f"{CL(3 + j)}${hdr}")
            put(ws_b, f"{CL(3 + j)}{rr}", f'=IFERROR(IF({p}>0,{h("F")}/({p})*{h("Y")},"n/r"),"n/r")', F_BASE, NUM0,
                align=RIGHT)
    rng = f"C{hdr + 1}:{CL(2 + len(col_vals))}{hdr + len(row_vals)}"
    ws_b.conditional_formatting.add(rng, FormulaRule(formula=[f'AND(ISNUMBER(C{hdr + 1}),C{hdr + 1}<=$F${B["target"]})'],
                                                     fill=PatternFill("solid", fgColor="C6EFCE")))
    ws_b.conditional_formatting.add(rng, FormulaRule(formula=[f"NOT(ISNUMBER(C{hdr + 1}))"],
                                                     fill=PatternFill("solid", fgColor="F2F2F2"),
                                                     font=Font(name=FONT, color="A6A6A6")))
    return hdr + len(row_vals) + 2


r = grid(r, "D1. Commission per account (CPO) x blended CAC", "CPO in €", "blended CAC per sign-up in €",
         [20, 30, 40, 50, 60, 80, 100], [1, 2, 3, 4, 5, 7, 10], EUR0, EUR2,
         lambda cpo, cac: f"{h('P')}+{h('sl')}*({cpo}-{h('CPO')})-({cac}-{h('CAC')})")
r = grid(r, "D2. Repeat openings (multiple of today's; 3x = autopilot) x CPO", "repeat multiple", "CPO in €",
         [0.5, 1, 2, 3, 4, 6], [30, 40, 50, 60, 80, 100, 120], MULT, EUR0,
         lambda m, cpo: f"{h('P')}+{h('so')}*({cpo}-{h('CPO')})+{h('R')}*({m}*{cpo}/{h('CPO')}-1)")
r = grid(r, "D3. Advertising: sessions (multiple of today's) x AdSense RPM (needs AdSense on)", "sessions multiple",
         "AdSense RPM in € per 1,000 consented views", [0.5, 1, 2, 3, 5, 10], [5, 10, 15, 20, 30, 40, 60], MULT, EUR0,
         lambda m, rpm: f"{h('P')}+({m}-1)*{h('Hc')}+({m}*{rpm}/{h('RPM')}-1)*{h('Hg')}")
ws_b.freeze_panes = "C5"

# ====================================================================== Projection (Selected scenario, chosen mix)
ws_p = wb.create_sheet("Projection")
ws_p.column_dimensions["A"].width = 46
for i in range(2, 21):
    ws_p.column_dimensions[CL(i)].width = 13
put(ws_p, "A1", "5-year projection (selected scenario and target market; monthly engine, yearly summary)", F_TITLE)
put(ws_p, "A2", "Sign-ups per year is a growth plan you set; they split into segments by the sign-up mix.", F_SUB)
header_row(ws_p, 4, ["Growth plan (inputs)", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"])
put(ws_p, "A5", "New sign-ups per year")
for col, v in zip("BCDEF", [5000, 15000, 35000, 60000, 90000]):
    put(ws_p, f"{col}5", v, F_INPUT, NUM0, FILL_KEY)
put(ws_p, "A6", "Fixed costs as share of full run-rate")
for col, v in zip("BCDEF", [0.6, 0.8, 1.0, 1.0, 1.0]):
    put(ws_p, f"{col}6", v, F_INPUT, PCT1)
ws_p["A5"].comment = Comment("Assumption: illustrative plan, not a forecast.", "Model")

MT = 36
M0, M1 = MT + 1, MT + 60
mcols = ["Month", "Year", "Sign-ups"] + [f"Active: {s}" for s in SEG_SHORT] + [
    "Active users total", "Onboarding referral (after lag)", "Repeat referral (after delay + lag)", "Volume (net)",
    "Direct bank ads", "Google AdSense", "Total revenue", "Variable costs", "Acquisition (CAC)", "Fixed costs", "EBIT",
    "Cumulative EBIT", "EBIT >= 0?"]
section_row(ws_p, MT - 1, "Monthly engine: commissions arrive after the payment lag; repeat openings only from users active "
                          "(delay + lag) months earlier who are still active", 20)
header_row(ws_p, MT, mcols, height=45)
res_sel = resolver(lambda k: "G")
lag = f"ROUND(Assumptions!$G${A['lag']},0)"
dl = f"ROUND(Assumptions!$G${A['delay']}+Assumptions!$G${A['lag']},0)"
for i in range(60):
    rr = M0 + i
    put(ws_p, f"A{rr}", i + 1, F_BASE, NUM0)
    put(ws_p, f"B{rr}", f"=INT((A{rr}-1)/12)+1", F_BASE, NUM0)
    put(ws_p, f"C{rr}", f"=INDEX($B$5:$F$5,B{rr})/12", F_BASE, NUM0)
    rep_terms = []
    for s, col in enumerate("DEFG"):
        prev = "0" if i == 0 else f"{col}{rr - 1}"
        churn = res_sel("churn", s)
        put(ws_p, f"{col}{rr}", f"={prev}*(1-{churn})+$C{rr}*Assumptions!${SEGCOLS[s]}${SR['mix']}"
                                f"*Unit_Economics!${'CDEF'[s]}${U['actd']}", F_BASE, NUM0)
        rep_terms.append(f"IF($A{rr}>{dl},INDEX(${col}${M0}:${col}${M1},$A{rr}-{dl})*(1-{churn})"
                         f"^Assumptions!$G${A['delay']},0)*Unit_Economics!${'CDEF'[s]}${U['qual_rep_raw']}")
    put(ws_p, f"H{rr}", f"=SUM(D{rr}:G{rr})", F_BOLD, NUM0)
    put(ws_p, f"I{rr}", f"=IF(A{rr}>{lag},INDEX($C${M0}:$C${M1},A{rr}-{lag}),0)*{UE('net_onb')}", F_BASE, EUR0)
    put(ws_p, f"J{rr}", "=(" + "+".join(rep_terms) + f")*Assumptions!$G${A['cpo']}*(1-Assumptions!$G${A['umb']})/12",
        F_BASE, EUR0)
    seg = lambda k: f"Unit_Economics!$C${U[k]}:$F${U[k]}"
    put(ws_p, f"K{rr}", f"=SUMPRODUCT(D{rr}:G{rr},{seg('vol_rev')})*(1-Assumptions!$G${A['umb']})/12", F_BASE, EUR0)
    put(ws_p, f"L{rr}", f"=SUMPRODUCT(D{rr}:G{rr},{seg('ad_rev')})/12", F_BASE, EUR0)
    put(ws_p, f"M{rr}", f"=SUMPRODUCT(D{rr}:G{rr},{seg('gs_rev')})/12", F_BASE, EUR0)
    put(ws_p, f"N{rr}", f"=SUM(I{rr}:M{rr})", F_BASE, EUR0)
    put(ws_p, f"O{rr}", f"=SUMPRODUCT(D{rr}:G{rr},{seg('c_total')})/12", F_BASE, EUR0)
    put(ws_p, f"P{rr}", f"=C{rr}*{UE('cac')}", F_BASE, EUR0)
    put(ws_p, f"Q{rr}", f"=Assumptions!$G${A['fixed']}*INDEX($B$6:$F$6,B{rr})/12", F_BASE, EUR0)
    put(ws_p, f"R{rr}", f"=N{rr}-O{rr}-P{rr}-Q{rr}", F_BOLD, EUR0)
    put(ws_p, f"S{rr}", f"={'0' if i == 0 else f'S{rr - 1}'}+R{rr}", F_BASE, EUR0)
    put(ws_p, f"T{rr}", f"=IF(R{rr}>=0,1,0)", F_BASE, NUM0)

header_row(ws_p, 8, ["Yearly summary (€)", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"])
SUMROWS = [("Sign-ups", "C", NUM0, False), ("Active users at year end", "idxH", NUM0, False),
           ("Onboarding referral revenue", "I", EUR0, False), ("Repeat referral revenue", "J", EUR0, False),
           ("Volume commission", "K", EUR0, False), ("Direct bank ads", "L", EUR0, False),
           ("Google AdSense", "M", EUR0, False), ("Total revenue", "N", EUR0, True),
           ("Variable costs", "O", EUR0, False), ("Acquisition costs (CAC)", "P", EUR0, False),
           ("Fixed costs", "Q", EUR0, False), ("Total costs", "tc", EUR0, True), ("EBIT", "R", EUR0, True),
           ("Cumulative EBIT (funding need if negative)", "idxS", EUR0, False), ("EBIT margin", "m", PCT1, False)]
P = {}
for i, (label, src, fmt, bold) in enumerate(SUMROWS):
    rr = 9 + i
    P[label] = rr
    put(ws_p, f"A{rr}", label, F_BOLD if bold else F_BASE)
    for j, col in enumerate("BCDEF"):
        y = j + 1
        if src.startswith("idx"):
            f = f"=INDEX(${src[3]}${M0}:${src[3]}${M1},{12 * y})"
        elif src == "tc":
            f = f"={col}{P['Variable costs']}+{col}{P['Acquisition costs (CAC)']}+{col}{P['Fixed costs']}"
        elif src == "m":
            f = f"=IFERROR({col}{P['EBIT']}/{col}{P['Total revenue']},0)"
        else:
            f = f"=SUMIF($B${M0}:$B${M1},{y},${src}${M0}:${src}${M1})"
        c = put(ws_p, f"{col}{rr}", f, F_BOLD if bold else F_BASE, fmt)
        if bold:
            c.border = B_TOP
kr = 9 + len(SUMROWS) + 1
section_row(ws_p, kr, "Key results", 6)
KR = [("First month with EBIT >= 0", f'=IFERROR(MATCH(1,$T${M0}:$T${M1},0),"not within 5 years")', NUM0),
      ("Peak funding need (lowest cumulative EBIT)", f"=-MIN(0,MIN($S${M0}:$S${M1}))", EUR0),
      ("Active users at end of year 5", f"=INDEX($H${M0}:$H${M1},60)", NUM0),
      ("Steady-state break-even active users (Break_Even, selected)", f"=Break_Even!$F${B['A_N']}", NUM0)]
for i, (label, f, fmt) in enumerate(KR):
    put(ws_p, f"A{kr + 1 + i}", label)
    put(ws_p, f"B{kr + 1 + i}", f, F_LINK_B if "Break_Even" in f else F_BOLD, fmt, FILL_OUT, RIGHT)
put(ws_p, f"C{kr + 1}", "Month 1 = launch. EBIT excludes interest and income tax.", F_MEMO)
put(ws_p, f"C{kr + 4}", "During growth CAC is paid up front, so the projection breaks even later than the steady state.",
    F_MEMO)
chart = BarChart()
chart.type, chart.grouping = "col", "clustered"
chart.title = "Revenue vs. total costs per year (€)"
for lab in ("Total revenue", "Total costs"):
    chart.add_data(Reference(ws_p, min_col=1, max_col=6, min_row=P[lab], max_row=P[lab]), from_rows=True,
                   titles_from_data=True)
chart.set_categories(Reference(ws_p, min_col=2, max_col=6, min_row=8, max_row=8))
chart.roundedCorners = False
chart.legend.position = "b"
chart.legend.overlay = False
chart.title.overlay = False
chart.x_axis.delete = False
chart.y_axis.delete = False
chart.y_axis.numFmt = "#,##0"
chart.height, chart.width = 7.5, 16
ws_p.add_chart(chart, "H4")
ws_p.freeze_panes = "B5"

# ====================================================================== Tornado (one lever at a time around Base, chosen mix)
ws_t = wb.create_sheet("Tornado")
TORNADO_KEYS = ["m_cac", "d_paid", "m_conv", "cpo", "m_rep", "m_act", "rpm", "m_churn"]  # order set by swing
CALC0 = 100
ws_t.column_dimensions["A"].width = 52
for i in range(2, 10):
    ws_t.column_dimensions[CL(i)].width = 14
put(ws_t, "A1", "Tornado: which lever moves blended LTV - CAC per sign-up most?", F_TITLE)
put(ws_t, "A2", "One lever moves to its Bear or Bull value; everything else stays at Base. Uses the target market chosen "
                "on Assumptions!E5. The calculation block starts at row 100.", F_SUB)
header_row(ws_t, 4, ["Lever", "Bear value", "Base value", "Bull value", "LTV-CAC at Bear value", "LTV-CAC at Bull value",
                     "Swing (€)", "Change vs Base at Bear value", "Change vs Base at Bull value"], height=42)
put(ws_t, "A5", "Base case (all inputs at Base)", F_BOLD)
for col in "EF":
    put(ws_t, f"{col}5", f"=Scenario_Calc!${SC['Base'][4]}${U['profit_signup']}", F_LINK_B, EUR2)
glabel = {g[0]: g[1] for g in GLOBAL if g[0] != SECTION}
gfmt = {g[0]: FMT[g[3]] for g in GLOBAL if g[0] != SECTION}
col_i = 2
for i, key in enumerate(TORNADO_KEYS):
    rr = 6 + i
    put(ws_t, f"A{rr}", glabel[key], align=WRAP)
    ws_t.row_dimensions[rr].height = 28
    for col, acol in zip("BCD", "DEF"):
        put(ws_t, f"{col}{rr}", f"=Assumptions!${acol}${A[key]}", F_LINK, gfmt[key])
    for out_col, acol in (("E", "D"), ("F", "F")):
        first = CL(col_i)
        cols = write_block(ws_t, first, lambda k, kk=key, ac=acol: ac if k == kk else "E", row_off=CALC0,
                           style_cells=False)
        put(ws_t, f"{first}{CALC0 + 4}", f"{key} @ {'Bear' if out_col == 'E' else 'Bull'}", F_BOLD)
        put(ws_t, f"{out_col}{rr}", f"={cols[4]}{CALC0 + U['profit_signup']}", F_BASE, EUR2)
        col_i += 5
    put(ws_t, f"G{rr}", f"=ABS(F{rr}-E{rr})", F_BOLD, EUR2)
    put(ws_t, f"H{rr}", f"=E{rr}-$E$5", F_BASE, EUR2)
    put(ws_t, f"I{rr}", f"=F{rr}-$E$5", F_BASE, EUR2)
put(ws_t, f"A{CALC0}", "Calculation block (rows = Unit_Economics rows + 100; 5 columns per case: 4 segments + blended)",
    F_BOLD)
for item in CHAIN:
    if item[0] != SECTION:
        put(ws_t, f"A{CALC0 + U[item[0]]}", item[1], F_MEMO)
tlast = 5 + len(TORNADO_KEYS)
put(ws_t, f"A{tlast + 2}", "Row order was set by swing when the file was built; it does not re-sort if you change inputs.",
    F_MEMO)
tchart = BarChart()
tchart.type, tchart.grouping, tchart.overlap = "bar", "clustered", 100
tchart.title = "Change in blended LTV - CAC per sign-up vs. Base (€)"
tchart.add_data(Reference(ws_t, min_col=8, max_col=9, min_row=4, max_row=tlast), titles_from_data=True)
tchart.set_categories(Reference(ws_t, min_col=1, min_row=6, max_row=tlast))
tchart.roundedCorners = False
tchart.legend.position = "b"
tchart.legend.overlay = False
tchart.title.overlay = False
tchart.x_axis.delete = False
tchart.y_axis.delete = False
tchart.x_axis.scaling.orientation = "maxMin"
tchart.height, tchart.width = 9, 22
ws_t.add_chart(tchart, f"A{tlast + 4}")

# ====================================================================== Profitable_States (which combinations break even?)
ws_q = wb.create_sheet("Profitable_States")
SN = "Profitable_States"
ws_q.column_dimensions["A"].width = 5
ws_q.column_dimensions["B"].width = 40
ws_q.column_dimensions["C"].width = 34
for i in range(4, 20):
    ws_q.column_dimensions[CL(i)].width = 14
put(ws_q, "A1", "In which states does Zinstreppe turn profitable?", F_TITLE)
put(ws_q, "A2", "A 'state' = one combination of four levers (3 x 2 x 2 x 2 = 24 states). Each state runs the full 4-segment "
                "model; the levers below replace the scenario values, all other inputs follow the selected scenario and "
                "target market on Assumptions.", F_SUB)
put(ws_q, "A3", '="Selected scenario: "&Assumptions!$E$4&"   |   Target market: "&Assumptions!$E$5', F_SUB)

# --- thresholds
put(ws_q, "B5", "Active users you consider reachable (profitable 'within reach')", F_BOLD)
put(ws_q, "D5", 50000, F_INPUT_B, NUM0, FILL_KEY)
put(ws_q, "B6", "Upper limit for 'profitable only at large scale'", F_BOLD)
put(ws_q, "D6", 250000, F_INPUT_B, NUM0, FILL_KEY)
put(ws_q, "E5", "Same idea as the target on Break_Even. Above the upper limit = needs an unrealistic user base.", F_MEMO)

# --- lever definitions (inputs)
r = 8
section_row(ws_q, r, "Lever definitions (blue = editable)", 9)
r += 1
header_row(ws_q, r, ["", "Lever / level", "What it means", "Change in paid share (pp)", "Extra fixed costs (€/yr)",
                     "Extra revenue share to partner", "Activation x", "Conversion x", "Repeat x", "CPO (€)"], height=42)
r += 1
LEV_ACQ = [("Paid-heavy (today)", "Mix of paid ads and organic sign-ups as modelled", 0.0, 0, 0.0),
           ("Content-led", "SEO pages, rate-alert newsletter, YouTube: like Finanztip/Finanzfluss; needs a content "
                           "person", -0.30, 60000, 0.0),
           ("Partner-led", "Finance creators or a bank/broker bring the users; partner keeps a revenue share",
            -1.00, 0, 0.30)]
LEV_FUN = [("Funnel today", "Activation and conversion as modelled", 1.0, 1.0),
           ("Funnel improved", "Ladder shown before sign-up, one-click account opening, reminders", 1.25, 1.40)]
LEV_REP = [("No autopilot", "Users switch banks on their own", 1.0),
           ("Autopilot", "App proposes promo switches and reinvestments", 3.0)]
LEV_CPO = [("CPO today", "Commission per account as on Assumptions (Base)", 40),
           ("CPO negotiated", "Higher commissions, e.g. exclusive or volume deals", 55)]
LR = {}
for name, desc, dp, fx, sh in LEV_ACQ:
    LR[name] = r
    put(ws_q, f"B{r}", name, F_BOLD)
    put(ws_q, f"C{r}", desc, F_MEMO, align=WRAP)
    put(ws_q, f"D{r}", dp, F_INPUT, SIGNED)
    put(ws_q, f"E{r}", fx, F_INPUT, EUR0)
    put(ws_q, f"F{r}", sh, F_INPUT, PCT1)
    ws_q.row_dimensions[r].height = 28
    r += 1
for name, desc, ma, mc in LEV_FUN:
    LR[name] = r
    put(ws_q, f"B{r}", name, F_BOLD)
    put(ws_q, f"C{r}", desc, F_MEMO, align=WRAP)
    put(ws_q, f"G{r}", ma, F_INPUT, MULT)
    put(ws_q, f"H{r}", mc, F_INPUT, MULT)
    ws_q.row_dimensions[r].height = 28
    r += 1
for name, desc, mr in LEV_REP:
    LR[name] = r
    put(ws_q, f"B{r}", name, F_BOLD)
    put(ws_q, f"C{r}", desc, F_MEMO, align=WRAP)
    put(ws_q, f"I{r}", mr, F_INPUT, MULT)
    r += 1
for name, desc, cpo in LEV_CPO:
    LR[name] = r
    put(ws_q, f"B{r}", name, F_BOLD)
    put(ws_q, f"C{r}", desc, F_MEMO, align=WRAP)
    put(ws_q, f"J{r}", cpo, F_INPUT, EUR0)
    r += 1
put(ws_q, f"B{r}", "Assumptions, not benchmarks: a content person ~€60k/yr incl. production; partner share 30%; improved "
                   "funnel and autopilot use the Bull multipliers.", F_MEMO)
r += 2

# --- matrix (filled after the detail list exists)
MAT0 = r
r += 12

# --- detail list
section_row(ws_q, r, "All 24 states in detail", 19)
r += 1
DH = r
header_row(ws_q, r, ["No.", "Acquisition", "Funnel", "Repeat", "CPO", "Paid share change", "Extra fixed",
                     "Partner share", "Activation x", "Conversion x", "Repeat x", "CPO (€)", "CAC per sign-up",
                     "LTV per sign-up", "LTV / CAC", "Fixed costs (€/yr)", "Break-even sign-ups / yr",
                     "Break-even active users", "Verdict"], height=42)
ws_q.column_dimensions["S"].width = 30
r += 1
CALC_Q = 120
states = []
col_i = 2
for a in LEV_ACQ:
    for f in LEV_FUN:
        for rp in LEV_REP:
            for c in LEV_CPO:
                states.append((a[0], f[0], rp[0], c[0]))
for i, (a, f, rp, c) in enumerate(states):
    rr = r + i
    put(ws_q, f"A{rr}", i + 1, F_BASE, NUM0)
    put(ws_q, f"B{rr}", a)
    put(ws_q, f"C{rr}", f)
    put(ws_q, f"D{rr}", rp)
    put(ws_q, f"E{rr}", c)
    for col, src, fmt in (("F", f"$D${LR[a]}", SIGNED), ("G", f"$E${LR[a]}", EUR0), ("H", f"$F${LR[a]}", PCT1),
                          ("I", f"$G${LR[f]}", MULT), ("J", f"$H${LR[f]}", MULT), ("K", f"$I${LR[rp]}", MULT),
                          ("L", f"$J${LR[c]}", EUR0)):
        put(ws_q, f"{col}{rr}", f"={src}", F_BASE, fmt)
    ov = {"d_paid": f"{SN}!$F${rr}", "m_act": f"{SN}!$I${rr}", "m_conv": f"{SN}!$J${rr}", "m_rep": f"{SN}!$K${rr}",
          "cpo": f"{SN}!$L${rr}", "umb": f"MIN(1,Assumptions!$G${A['umb']}+{SN}!$H${rr})"}
    first = CL(col_i)
    cols = write_block(ws_q, first, lambda k: "G", row_off=CALC_Q, style_cells=False, override=ov)
    put(ws_q, f"{first}{CALC_Q + 4}", f"State {i + 1}", F_BOLD)
    col_i += 5
    bc = cols[4]
    put(ws_q, f"M{rr}", f"={bc}{CALC_Q + U['cac']}", F_BASE, EUR2)
    put(ws_q, f"N{rr}", f"={bc}{CALC_Q + U['ltv_signup']}", F_BASE, EUR2)
    put(ws_q, f"O{rr}", f"=IFERROR(N{rr}/M{rr},0)", F_BOLD, MULT)
    put(ws_q, f"P{rr}", f"=Assumptions!$G${A['fixed']}+G{rr}", F_BASE, EUR0)
    put(ws_q, f"Q{rr}", f'=IF(N{rr}-M{rr}>0,P{rr}/(N{rr}-M{rr}),"never")', F_BASE, NUM0, align=RIGHT)
    put(ws_q, f"R{rr}", f'=IF(ISNUMBER(Q{rr}),Q{rr}*{bc}{CALC_Q + U["yrs"]},"never")', F_BOLD, NUM0, align=RIGHT)
    put(ws_q, f"S{rr}", f'=IF(NOT(ISNUMBER(R{rr})),"Never (LTV <= CAC)",IF(R{rr}<=$D$5,"Profitable within reach",'
                        f'IF(R{rr}<=$D$6,"Profitable only at large scale","Needs unrealistic scale")))', F_BOLD)
DL0, DL1 = r, r + len(states) - 1
rng = f"R{DL0}:S{DL1}"
for formula, color in ((f'$S{DL0}="Profitable within reach"', "C6EFCE"),
                       (f'$S{DL0}="Profitable only at large scale"', "FFEB9C"),
                       (f'$S{DL0}="Needs unrealistic scale"', "F8CBAD"),
                       (f'$S{DL0}="Never (LTV <= CAC)"', "E7E6E6")):
    ws_q.conditional_formatting.add(rng, FormulaRule(formula=[formula], fill=PatternFill("solid", fgColor=color)))
put(ws_q, f"A{CALC_Q}", "Calculation block: 5 columns per state (4 segments + blended), rows = Unit_Economics rows + "
                         f"{CALC_Q}. Do not edit.", F_BOLD)

# --- matrix view + summary
r = MAT0
section_row(ws_q, r, "Overview: break-even active users per state (green = within reach, yellow = large scale, "
                     "red = unrealistic, grey = never)", 9)
r += 1
put(ws_q, f"B{r}", "States profitable within reach", F_BOLD)
put(ws_q, f"D{r}", f'=COUNTIF($S${DL0}:$S${DL1},"Profitable within reach")', F_BOLD, NUM0, FILL_OUT)
put(ws_q, f"E{r}", "Profitable only at large scale", F_BOLD)
put(ws_q, f"G{r}", f'=COUNTIF($S${DL0}:$S${DL1},"Profitable only at large scale")', F_BOLD, NUM0)
put(ws_q, f"H{r}", "Unrealistic / never", F_BOLD)
put(ws_q, f"J{r}", f'=COUNTIF($S${DL0}:$S${DL1},"Needs unrealistic scale")+COUNTIF($S${DL0}:$S${DL1},"Never (LTV <= CAC)")',
    F_BOLD, NUM0)
r += 2
header_row(ws_q, r, ["", "Acquisition", "Funnel", "No autopilot, CPO today", "No autopilot, CPO negotiated",
                     "Autopilot, CPO today", "Autopilot, CPO negotiated"], height=42)
MH = r
r += 1
for ai, a in enumerate(LEV_ACQ):
    for fi, f in enumerate(LEV_FUN):
        put(ws_q, f"B{r}", a[0], F_BOLD)
        put(ws_q, f"C{r}", f[0])
        for k in range(4):
            rp_i, c_i = divmod(k, 2)
            idx = ((ai * 2 + fi) * 2 + rp_i) * 2 + c_i
            put(ws_q, f"{CL(4 + k)}{r}", f"=R{DL0 + idx}", F_BOLD, NUM0, align=RIGHT)
        r += 1
mrng = f"D{MH + 1}:G{r - 1}"
ws_q.conditional_formatting.add(mrng, FormulaRule(formula=[f"AND(ISNUMBER(D{MH + 1}),D{MH + 1}<=$D$5)"],
                                                  fill=PatternFill("solid", fgColor="C6EFCE")))
ws_q.conditional_formatting.add(mrng, FormulaRule(formula=[f"AND(ISNUMBER(D{MH + 1}),D{MH + 1}<=$D$6)"],
                                                  fill=PatternFill("solid", fgColor="FFEB9C")))
ws_q.conditional_formatting.add(mrng, FormulaRule(formula=[f"ISNUMBER(D{MH + 1})"],
                                                  fill=PatternFill("solid", fgColor="F8CBAD")))
ws_q.conditional_formatting.add(mrng, FormulaRule(formula=[f"NOT(ISNUMBER(D{MH + 1}))"],
                                                  fill=PatternFill("solid", fgColor="E7E6E6")))
put(ws_q, f"B{r}", "Cells show break-even active users; 'never' = LTV <= CAC. Content-led adds €60k fixed costs; "
                   "partner-led gives away 30% of referral revenue.", F_MEMO)
ws_q.freeze_panes = "A5"
QS = {"within": f"{SN}!$D${MAT0 + 1}", "large": f"{SN}!$G${MAT0 + 1}", "never": f"{SN}!$J${MAT0 + 1}"}
# move the sheet right after Break_Even
wb._sheets.remove(ws_q)
wb._sheets.insert(wb._sheets.index(ws_b) + 1, ws_q)

# ====================================================================== Sources
ws_s = wb.create_sheet("Sources")
for col, w in zip("ABCD", (6, 90, 60, 50)):
    ws_s.column_dimensions[col].width = w
put(ws_s, "A1", "Sources (web searches on 1 Dec 2026, S22-S25 read on 9 Dec 2026; [Sx] tags on Assumptions point here)", F_TITLE)
put(ws_s, "A2", "S1-S21: search-result snippets, not full documents. S22-S25: full public pages. Check commission and price terms before relying on them.", F_SUB)
header_row(ws_s, 4, ["ID", "What it says (used for)", "URL", "Reliability note"])
for i, (sid, what, url, note) in enumerate(SOURCES):
    rr = 5 + i
    put(ws_s, f"A{rr}", sid, F_BOLD)
    put(ws_s, f"B{rr}", what, align=WRAP)
    put(ws_s, f"C{rr}", url, F_MEMO, align=WRAP)
    put(ws_s, f"D{rr}", note, F_MEMO, align=WRAP)

# ====================================================================== README
ws = ws_r
ws.column_dimensions["A"].width = 34
for col in "BCDEFG":
    ws.column_dimensions[col].width = 16
put(ws, "A1", "Zinstreppe: unit economics (referral links + direct bank ads + Google AdSense), all age segments", F_TITLE)
put(ws, "A2", "FIN 608 venture project. Version 2, 1 Dec 2026. All results are formulas; change the blue cells.", F_SUB)
lines = [
    ("How to use", None),
    ("1.", "Assumptions!E4: scenario (Bear / Base / Bull). Assumptions!E5: target market (All ages / Young only)."),
    ("2.", "Change blue inputs: global ones (top of Assumptions) or per age segment (Segments table). Each row cites a "
           "source [Sx] or says 'Assumption'."),
    ("3.", "Read Unit_Economics (per segment + blended), Break_Even (A: by scenario, B: market comparison, C: what must be "
           "true, D: grids), Tornado and Projection."),
    ("4.", "Profitable_States: all 24 combinations of acquisition strategy, funnel, autopilot and CPO, with break-even "
           "users and a verdict per state."),
    ("Colour code", None),
    ("Legend", "Blue text: input | Black: formula | Green: link to another sheet | Yellow fill: key driver or choice | "
               "Light green fill: key output | Grey fill: blended column"),
    ("Model logic", None),
    ("Segments", "Four age segments with their own activation, conversion, accounts, repeat switching, churn, CAC, "
                 "sessions and support needs. Results are blended by the sign-up mix."),
    ("Revenue 1: referrals", "A CPO for each qualified first account: at onboarding, then on repeat openings at NEW banks "
                             "by converted users, after a delay. Volume commission off by default."),
    ("Revenue 2: direct ads", "Bank ad slots in the own portal, billed per click."),
    ("Revenue 3: AdSense", "Google display ads on the pages (switchable). Revenue = page views x (1 - ad blockers) x RPM "
                           "adjusted for cookie consent. When on, referral conversion drops by a set percentage."),
    ("Break-even", "Steady state: break-even sign-ups per year = fixed costs / (LTV - CAC per sign-up); active users = "
                   "sign-ups x active years per sign-up. If LTV <= CAC there is no break-even."),
    ("Not modelled", "VAT; income tax; banks excluding promo-hopper traffic; B2B2C licence model; user fees; brand costs "
                     "of an all-ages launch beyond the brand line; AdSense policy limits."),
]
r = 4
for a, b in lines:
    if b is None:
        section_row(ws, r, a, 7)
    else:
        put(ws, f"A{r}", a, F_BOLD if a[0].isalpha() else F_BASE, align=WRAP)
        ws.merge_cells(f"B{r}:G{r}")
        put(ws, f"B{r}", b, align=WRAP)
        ws.row_dimensions[r].height = 15 if len(b) < 120 else (30 if len(b) < 230 else 45)
    r += 1
r += 1
section_row(ws, r, '="Results snapshot (live): by scenario, target market = "&Assumptions!$E$5', 7)
r += 1
header_row(ws, r, ["Metric", "Bear", "Base", "Bull", "Selected"])
r += 1
for label, key, fmt in (("Blended CAC per sign-up", "cac", EUR2), ("CAC per converting user", "cac_conv", EUR2),
                        ("LTV per sign-up", "ltv", EUR2), ("LTV / CAC", "ltv_cac", MULT),
                        ("Advertising share of revenue", "ads", PCT1), ("Break-even sign-ups per year", "S", NUM0),
                        ("Break-even active users", "N", NUM0), ("Reading", "read", None)):
    put(ws, f"A{r}", label, F_BOLD if key == "N" else F_BASE)
    for col, src in zip("BCDE", "CDEF"):
        c = put(ws, f"{col}{r}", f"=Break_Even!{src}{B['A_' + key]}", F_LINK_B if key == "N" else F_LINK, fmt,
                FILL_OUT if key == "N" else None)
        c.alignment = WRAP if key == "read" else RIGHT
    if key == "read":
        ws.row_dimensions[r].height = 42
    r += 1
r += 1
section_row(ws, r, "Profitable states (selected scenario and target market; see Profitable_States)", 7)
r += 1
for label, key in (("States profitable within reach", "within"), ("States profitable only at large scale", "large"),
                   ("States needing unrealistic scale or never profitable", "never")):
    put(ws, f"A{r}", label, F_BOLD if key == "within" else F_BASE)
    put(ws, f"B{r}", f'={QS[key]}&" of 24"', F_LINK_B if key == "within" else F_LINK, align=RIGHT)
    r += 1
r += 1
section_row(ws, r, "Target market comparison (selected scenario)", 7)
r += 1
header_row(ws, r, ["Metric", "All ages", "Young only"] + SEG_SHORT, height=30)
r += 1
for label, key, fmt in (("LTV / CAC", "ltv_cac", MULT), ("Break-even active users", "N", NUM0)):
    put(ws, f"A{r}", label, F_BOLD)
    for col, src in zip("BCDEFG", "CDEFGH"):
        put(ws, f"{col}{r}", f"=Break_Even!{src}{B['B_' + key]}", F_LINK, fmt, align=RIGHT)
    r += 1

for wsx in wb.worksheets:
    wsx.sheet_view.showGridLines = False
    for row in wsx.iter_rows():
        for c in row:
            if c.font is None or c.font.name != FONT:
                c.font = Font(name=FONT, size=10, bold=c.font.bold if c.font else False,
                              italic=c.font.italic if c.font else False, color=c.font.color if c.font else None)

wb.calculation.fullCalcOnLoad = True
wb.save(OUT)
print("saved", OUT)
