"""Guided tours: which page has which steps. Texts are marked for translation here, so they follow the normal
German-translation workflow (locale_src/de.py). `target` is the value of a `data-tour="..."` attribute in a
template; a step whose element isn't on the page (e.g. no ladder yet) is skipped by static/js/tour.js.
"""
from django.utils.translation import gettext_lazy as _

# Tour shown before the first page tour. No targets: centred cards.
WELCOME = "welcome"

TOURS = {
    WELCOME: [
        {"target": None, "title": _("Welcome to Zinstreppe"),
         "text": _("Zinstreppe turns your life goals into an investment plan: what to put where, and when. This short "
                   "tour shows you the main parts. You can leave at any time and reopen it with the ? button at the top.")},
        {"target": None, "title": _("How it works"),
         "text": _("1. Tell us what you are saving for and how much you can save. 2. We build a bond ladder: your money "
                   "goes into fixed deposits, German government bonds (Bunds) and bond ETFs that pay out just before each "
                   "goal is due. 3. You follow the plan and confirm what you did.")},
        {"target": None, "title": _("Comparison, not advice"),
         "text": _("Zinstreppe compares products and calculates with rates and tax rules as we know them. It is not "
                   "investment or tax advice, and the figures can be wrong or out of date.")},
    ],
    "goals": [
        {"target": "stepper", "title": _("Three steps"),
         "text": _("Setup has three steps: your goals, your budget and a summary. You are on step 1. Click a step to "
                   "jump there.")},
        {"target": "goal-tabs", "title": _("Two ways to add goals"),
         "text": _("Describe what you are saving for in your own words and we turn it into goals, or add each goal "
                   "manually.")},
        {"target": "goal-brief", "title": _("Describe it"),
         "text": _("Write a few sentences, for example amounts and rough dates. You can also dictate. Goals we find "
                   "appear as suggestions that you confirm. Nothing is added without your OK.")},
        {"target": "goal-form", "title": _("A goal in numbers"),
         "text": _("Give it a name, an amount and the date you need the money. Add an earliest date if you could need it "
                   "sooner: a wider window lets us choose better investments.")},
        {"target": "goal-liquidity", "title": _("Liquidity and priority"),
         "text": _("Liquidity says how fast you need access: liquid goals stay in call money (a savings account with "
                   "daily access), locked goals may use fixed deposits and bonds held to maturity, which usually pay "
                   "more. Priority decides which goal gets money first.")},
    ],
    "budget": [
        {"target": "budget-form", "title": _("What you can save"),
         "text": _("Enter how much you can put aside each month and how much you already have available now.")},
        {"target": "budget-import", "title": _("Not sure? Estimate it"),
         "text": _("Upload a bank export (CSV or Excel). We sort your transactions and estimate your free cash flow "
                   "(income minus fixed and regular costs). You decide how much of it to save. Or try the sample data.")},
        {"target": "budget-payments", "title": _("Planned payments"),
         "text": _("Known one-off money in or out, like a bonus or a holiday. The plan takes them into account.")},
    ],
    "overview": [
        {"target": "overview-stats", "title": _("Your starting point"),
         "text": _("Number of goals, monthly savings and money available now: the inputs of your plan.")},
        {"target": "overview-feasibility", "title": _("Can you reach your goals?"),
         "text": _("This check counts your savings alone, without interest. Short on a goal? That is where Zinstreppe "
                   "helps: it puts every euro into deposits, Bunds and ETFs that pay out just in time, so interest "
                   "can close part of the gap. The investment strategy shows how much.")},
        {"target": "overview-continue", "title": _("Next: the strategy"),
         "text": _("When you are happy, open the Investment strategy in the top menu to see where your money goes.")},
    ],
    "universe": [
        {"target": "subnav", "title": _("Investment strategy"),
         "text": _("This area has several pages: the universe (what we may use), the plan itself, cash flows, interest "
                   "rate risk and settings.")},
        {"target": "universe-assets", "title": _("What may we invest in?"),
         "text": _("Choose the asset types: fixed deposits, German government bonds (Bunds) and target-maturity ETFs "
                   "(funds that hold bonds ending in one year). Offers outside your choice are never proposed.")},
        {"target": "universe-safety", "title": _("Safety and tax"),
         "text": _("Set the minimum credit rating and whether the bank must withhold tax for you automatically. "
                   "Stricter rules mean fewer offers and often lower rates.")},
        {"target": "universe-save", "title": _("Save and calculate"),
         "text": _("Saving recalculates your plan. Then open the Investment plan page.")},
    ],
    "plan": [
        {"target": "subnav", "title": _("Your plan lives here"),
         "text": _("Use these tabs to change the universe, check cash flows or test what happens if interest rates "
                   "move.")},
        {"target": "plan-summary", "title": _("The big picture"),
         "text": _("How many goals are on track, how many new accounts you would need, the tax you pay and the "
                   "interest you earn after fees and tax.")},
        {"target": "plan-chart", "title": _("The bond ladder"),
         "text": _("Each bar is one investment (a rung). It starts when you invest and ends when it matures. Click a bar "
                   "to see who the issuer is, the rate, the term and where to open the account. The planned rungs in "
                   "the future use today's rates and can change.")},
        {"target": "plan-table", "title": _("Same plan as a table"),
         "text": _("Open the table view for every rung with date, product, amount, rate and value at the end. "
                   "When you have made an investment, click \"I did this\" so Track goals knows about it.")},
    ],
    "track": [
        {"target": "track-stats", "title": _("Where you stand"),
         "text": _("Cash you can use now, money already invested and what still needs your confirmation.")},
        {"target": "track-confirm", "title": _("Confirm what happened"),
         "text": _("When a saving date or payout has passed, tell us if it happened. Your plan always starts from what "
                   "really happened, so it stays accurate.")},
        {"target": "track-todo", "title": _("What to do now"),
         "text": _("The next steps of your plan, e.g. open an account or buy a bond. Do them with your bank or broker, "
                   "then record them here.")},
        {"target": "track-investments", "title": _("Your investments"),
         "text": _("All investments you hold. Already invested elsewhere? Add them so the plan can use them.")},
    ],
}

# URL name (namespace:name) -> tour key. Several URLs may share a tour.
PAGES = {
    "planner:goals": "goals", "planner:goal_edit": "goals",
    "planner:budget": "budget",
    "planner:overview": "overview",
    "strategy:universe": "universe",
    "strategy:plan": "plan",
    "track:month": "track",
}

KEYS = frozenset(TOURS)
