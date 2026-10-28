"""Rule-based transaction categories. First matching rule wins.

Keywords up to 4 characters match whole words only (so "esso" doesn't match
"espresso" and "etf" doesn't match "netflix"); longer ones match anywhere,
which handles German compound words ("Haftpflichtversicherung").
"""
import re

INCOME, FIXED, VARIABLE, SAVINGS, TRANSFER = "income", "fixed", "variable", "savings", "transfer"
GROUP_LABELS = {
    INCOME: "Income",
    FIXED: "Fixed costs",
    VARIABLE: "Variable spending",
    SAVINGS: "Savings & investments",
    TRANSFER: "Own-account transfers (ignored)",
}

# key: (label, group)
CATEGORIES = {
    "salary": ("Salary & regular income", INCOME),
    "other_income": ("Other income & refunds", INCOME),
    "rent": ("Rent & housing", FIXED),
    "utilities": ("Utilities & phone", FIXED),
    "insurance": ("Insurance", FIXED),
    "fees": ("Fees & broadcasting levy", FIXED),
    "subscriptions": ("Subscriptions & gym", FIXED),
    "transport_pass": ("Public transport pass", FIXED),
    "groceries": ("Groceries & drugstore", VARIABLE),
    "dining": ("Eating out & delivery", VARIABLE),
    "transport": ("Transport & fuel", VARIABLE),
    "leisure": ("Leisure & travel", VARIABLE),
    "shopping": ("Shopping", VARIABLE),
    "cash": ("Cash withdrawals", VARIABLE),
    "credit_card": ("Credit card settlement", VARIABLE),
    "other": ("Other spending", VARIABLE),
    "savings": ("Savings plan / investments", SAVINGS),
    "transfer": ("Own-account transfer", TRANSFER),
}

RULES = [
    ("transfer", ["umbuchung", "übertrag", "uebertrag", "eigenes konto", "eigene konten", "own account"]),
    ("savings", ["sparplan", "sparrate", "wertpapier", "depot", "tagesgeld", "festgeld", "sparkonto", "bauspar", "etf"]),
    ("salary", ["gehalt", "lohn", "bezüge", "bezuege", "bafög", "bafoeg", "stipendium", "salary", "unterhalt"]),
    ("other_income", ["erstattung", "gutschrift", "refund", "kindergeld", "rückzahlung", "rueckzahlung"]),
    ("rent", ["miete", "wohnheim", "studierendenwerk", "studentenwerk", "hausverwaltung", "nebenkosten"]),
    ("insurance", ["versicherung", "krankenkasse", "haftpflicht", "hausrat", "huk", "allianz", "axa", "techniker", "aok", "barmer"]),
    ("fees", ["rundfunk", "beitragsservice", "kontoführung", "kontofuehrung", "entgelt", "gebühr", "gebuehr", "semesterbeitrag"]),
    ("subscriptions", ["netflix", "spotify", "disney", "prime video", "amazon prime", "apple.com", "google play", "youtube", "fitness", "mcfit", "urban sports", "gym"]),
    ("transport_pass", ["deutschlandticket", "d-ticket", "semesterticket", "bahncard", "monatskarte", "rnv", "mvv", "bvg", "hvv"]),
    ("utilities", ["strom", "stadtwerke", "energie", "telekom", "vodafone", "telefonica", "o2", "1&1", "internet", "mobilfunk"]),
    ("groceries", ["rewe", "edeka", "aldi", "lidl", "penny", "netto", "kaufland", "dm-drogerie", "dm drogerie", "rossmann", "tegut", "alnatura", "supermarkt"]),
    ("dining", ["lieferando", "wolt", "restaurant", "mensa", "cafe", "café", "bäckerei", "baeckerei", "mcdonald", "burger king", "starbucks", "pizza"]),
    ("transport", ["db vertrieb", "deutsche bahn", "flixbus", "tankstelle", "aral", "shell", "esso", "uber", "bolt", "sixt"]),
    ("leisure", ["kino", "cinema", "theater", "konzert", "eventim", "booking.com", "airbnb", "ryanair", "lufthansa", "eurowings", "steam", "playstation"]),
    ("shopping", ["amazon", "zalando", "h&m", "ikea", "mediamarkt", "saturn", "about you", "decathlon", "primark", "ebay"]),
    ("cash", ["bargeld", "geldautomat", "atm", "auszahlung"]),
    ("credit_card", ["kreditkarte", "kreditkartenabrechnung", "visa", "mastercard", "amex"]),
]


def _pattern(keyword):
    escaped = re.escape(keyword)
    return re.compile(rf"(?<!\w){escaped}(?!\w)" if len(keyword) <= 4 else escaped)


COMPILED = [(category, [_pattern(k) for k in keywords]) for category, keywords in RULES]


def group_of(category: str) -> str:
    return CATEGORIES[category][1]


def categorize(match_text: str, amount) -> str:
    text = match_text.lower()
    category = next((c for c, patterns in COMPILED if any(p.search(text) for p in patterns)), None)
    if amount > 0:
        # Money coming in: income, or money back from savings/own accounts (ignored).
        if category in ("savings", "transfer"):
            return "transfer"
        if category in ("salary", "other_income"):
            return category
        return "other_income"  # e.g. a refund from a shop
    if category in (None, "salary", "other_income"):
        return "other"
    return category
