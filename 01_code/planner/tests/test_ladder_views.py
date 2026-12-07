from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from planner import ladder_service
from planner.models import Budget, Goal, LadderSettings, TaxProfile
from products import loader
from products.models import AffiliateLink, Broker, UserBroker

DISCLAIMER = "not investment advice and not tax advice"


def ladder_signature(ladder):
    return [(r.key, r.quote.id if r.quote else None, round(r.amount, 2), round(r.end_value, 2)) for r in ladder.rungs]


class LadderViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("saver", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Buffer", amount=Decimal("2000"), liquidity="liquid", priority=1)
        Goal.objects.create(user=cls.user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=700), target_date=today + timedelta(days=800))
        Goal.objects.create(user=cls.user, name="Car", amount=Decimal("6000"), liquidity="semi_liquid", priority=3,
                            earliest_date=today + timedelta(days=1300), target_date=today + timedelta(days=1400))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("300"), starting_capital=Decimal("20000"))

    def setUp(self):
        self.client.force_login(self.user)

    def test_disclaimer_on_every_ladder_response(self):
        for _ in range(2):  # nothing is stored: it comes back every time
            response = self.client.get(reverse("strategy:plan"))
            self.assertContains(response, 'id="disclaimer"')
            self.assertContains(response, DISCLAIMER)
            self.assertContains(response, "certified financial adviser or tax adviser")
            self.assertContains(response, "<noscript>")

    def test_ladder_shows_rungs_tax_and_calendar(self):
        response = self.client.get(reverse("strategy:plan"))
        self.assertContains(response, "Your bond ladder")
        self.assertContains(response, 'data-flow="flow-g')  # one flow chart per goal
        self.assertContains(response, '<script id="flow-g', count=3)
        self.assertContains(response, "Table view")
        self.assertContains(response, "saver's allowance")
        self.assertContains(response, 'data-toggle="tax"')  # "Tax over the plan" opens the tax panel
        self.assertContains(response, 'data-close="tax"')  # ... and the panel's own button closes it
        self.assertNotContains(response, "Cash-flow calendar")  # moved to its own tab
        self.assertContains(response, reverse("strategy:cashflows"))
        self.assertContains(response, "rates stay unchanged</strong>")
        self.assertContains(response, "nominal euros on the goal date")

    def test_cash_flows_tab_shows_calendar_and_ledger(self):
        response = self.client.get(reverse("strategy:cashflows"))
        self.assertContains(response, "Cash-flow calendar")
        self.assertContains(response, "Current account ledger")
        self.assertContains(response, 'aria-current="page">Cash flows<')

    def test_plan_terms_are_amount_date_and_platform(self):
        from planner import ladder_view

        ladder = ladder_service.build_for(self.user, use_cache=False)
        today = timezone.localdate()
        rungs = [r for p in ladder.goals for r in ladder_view.goal_flow(p, today)["rungs"]]
        self.assertTrue(rungs)
        for r in rungs:
            self.assertEqual([k[0] for k in r["planTerms"]], ["Invested", "Investment date", "Platform"])

    def test_interest_tile_replaces_free_money(self):
        ladder = ladder_service.build_for(self.user, use_cache=False)
        dated = [p for p in ladder.goals if p.goal.earliest_date]
        for p in dated:  # dated goals: value after tax minus the money put in
            self.assertAlmostEqual(p.interest_after_tax, p.after_tax - p.invested, places=6)
        self.assertGreater(ladder.interest_total, 0)
        response = self.client.get(reverse("strategy:plan"))
        self.assertContains(response, "Interest you earn")
        self.assertNotContains(response, "Not needed for goals")

    def test_settings_saved_notice_is_a_closable_popup(self):
        response = self.client.post(reverse("strategy:settings"), {
            "s-min_rung": "500", "s-new_account_hurdle": "10", "s-max_accounts": "",
            "t-allowance": "1000.00", "t-used_elsewhere": "0", "t-mode": "standard",
            "t-personal_rate": "", "t-church_tax": "0"}, follow=True)
        self.assertContains(response, 'class="toast msg success"')
        self.assertContains(response, "data-toast-close")

    def test_settings_save_brokers_and_tax_profile(self):
        broker = Broker.objects.get(name="Trade Republic")
        data = {
            "s-min_rung": "500", "s-new_account_hurdle": "10", "s-max_accounts": "",
            "t-allowance": "2000.00", "t-used_elsewhere": "300", "t-mode": "standard",
            "t-personal_rate": "", "t-church_tax": "9",
            f"b{broker.pk}-has_account": "on", f"b{broker.pk}-current_fsa": "400",
        }
        response = self.client.post(reverse("strategy:settings"), data)
        self.assertRedirects(response, reverse("strategy:plan"))
        s = LadderSettings.objects.get(user=self.user)
        self.assertEqual((s.min_rung, s.new_account_hurdle), (Decimal("500"), Decimal("10")))
        t = TaxProfile.objects.get(user=self.user)
        self.assertEqual((t.allowance, t.church_tax), (Decimal("2000"), 9))
        self.assertEqual(UserBroker.objects.get(user=self.user).current_fsa, Decimal("400"))
        prefs = ladder_service.preferences_for(self.user)
        self.assertEqual(prefs.my_brokers, ("Trade Republic",))

    def test_personal_rate_mode_needs_a_rate(self):
        data = {"s-min_rung": "250", "s-new_account_hurdle": "25",
                "t-allowance": "1000.00", "t-used_elsewhere": "0", "t-mode": "personal_rate", "t-church_tax": "0"}
        response = self.client.post(reverse("strategy:settings"), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter your estimated personal rate")

    def test_brokers_are_per_user(self):
        other = User.objects.create_user("other", password="pw-12345678")
        UserBroker.objects.create(user=other, broker=Broker.objects.first())
        self.assertEqual(ladder_service.preferences_for(self.user).my_brokers, ())

    def test_how_we_rank_is_public(self):
        self.client.logout()
        response = self.client.get(reverse("strategy:how_we_rank"))
        self.assertContains(response, "never change the ranking")
        self.assertContains(response, "6. Break-even: what call money would have to pay")
        self.assertContains(response, "Highest average over any period of")
        self.assertNotContains(response, "Backtest")


class AffiliateNeutralityTests(TestCase):
    """Changing affiliate data must never change a ladder (plan §2)."""

    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("neutral", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Trip", amount=Decimal("9000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=900), target_date=today + timedelta(days=900))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("200"), starting_capital=Decimal("15000"))

    def test_links_do_not_change_the_ladder(self):
        before_ladder = ladder_service.build_for(self.user, use_cache=False)
        before = ladder_signature(before_ladder)
        keys = {"Raisin", "Check24", "Trade Republic", "Smartbroker+"}  # also products that were *not* chosen
        for rung in before_ladder.rungs:
            keys |= set(filter(None, (rung.quote and rung.quote.id, rung.option.account, rung.quote and rung.quote.isin)))
            keys |= {a.provider for a in rung.alternatives}
        for key in keys:
            AffiliateLink.objects.create(product_key=key, url="https://example.com/ref")
        after = ladder_service.build_for(self.user, use_cache=False)
        self.assertEqual(ladder_signature(after), before)
        alternatives = lambda l: [(a.label, round(a.after_tax, 2)) for r in l.rungs for a in r.alternatives]
        self.assertEqual(alternatives(after), alternatives(before_ladder))  # alternatives are neutral too
        self.assertTrue(ladder_service.affiliate_links(after))


class FlowDataTests(TestCase):
    """The detail panel's data: three key figures first, the rest under "More details"."""

    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("flow", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Buffer", amount=Decimal("2000"), liquidity="liquid", priority=1)
        Goal.objects.create(user=cls.user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=700), target_date=today + timedelta(days=800))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("300"), starting_capital=Decimal("20000"))

    def test_key_terms_are_issuer_rate_and_term(self):
        from planner import ladder_view

        ladder = ladder_service.build_for(self.user, use_cache=False)
        today = timezone.localdate()
        flows = [ladder_view.goal_flow(p, today) for p in ladder.goals]
        rungs = [r for f in flows for r in f["rungs"]]
        self.assertTrue(rungs)
        for r in rungs:
            labels = [k[0] for k in r["keyTerms"]]
            self.assertEqual(len(labels), 3)
            self.assertIn(labels[0], ("Issuer", "Provider"))
            self.assertEqual(labels[2], "Term & maturity")
            more = [t[0] for t in r["terms"]]
            self.assertNotIn("Issuer", more)  # not repeated below the key figures
            self.assertLessEqual(len(r["alternatives"]), 5)



class StrategyNavigationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("nav", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=700), target_date=today + timedelta(days=800))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("300"), starting_capital=Decimal("20000"))

    def setUp(self):
        self.client.force_login(self.user)

    def test_pages_need_login(self):
        self.client.logout()
        for name in ("strategy:start", "strategy:universe", "strategy:plan", "strategy:settings"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)
            self.assertIn(reverse("login"), response["Location"])

    def test_pages_need_goals_and_budget(self):
        empty = User.objects.create_user("empty", password="pw-12345678")
        self.client.force_login(empty)
        for name in ("strategy:start", "strategy:universe", "strategy:plan", "strategy:settings"):
            self.assertRedirects(self.client.get(reverse(name)), reverse("planner:start"), target_status_code=302)

    def test_start_opens_the_universe_first_then_the_plan(self):
        self.assertRedirects(self.client.get(reverse("strategy:start")), reverse("strategy:universe"))
        s = ladder_service.settings_for(self.user)
        s.universe_saved_at = timezone.now()
        s.save()
        self.assertRedirects(self.client.get(reverse("strategy:start")), reverse("strategy:plan"))

    def test_old_urls_redirect_on_get_only(self):
        for old, new in (("/plan/ladder/", "strategy:plan"), ("/plan/settings/", "strategy:settings"),
                         ("/plan/how-we-rank/", "strategy:how_we_rank")):
            self.assertRedirects(self.client.get(old), reverse(new), fetch_redirect_response=False)
            self.assertEqual(self.client.post(old, {}).status_code, 405)

    def test_nav_shows_my_goals_and_strategy(self):
        response = self.client.get(reverse("strategy:plan"))
        self.assertContains(response, ">My goals</a>")
        self.assertContains(response, "Investment strategy</a>")
        self.assertContains(response, 'aria-label="Investment strategy"')  # the sub-navigation
        self.assertContains(response, "Investment universe:")  # one-line summary on the plan page
        self.assertNotContains(response, "My plan</a>")


class UniverseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("uni", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=700), target_date=today + timedelta(days=800))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("300"), starting_capital=Decimal("20000"))

    def setUp(self):
        self.client.force_login(self.user)

    def post(self, **extra):
        data = {"u-min_rating": "A", "u-share_class": "acc", "u-rate_assumption": "constant",
                "u-asset_types": ["fixed_deposit", "bund"],
                "u-countries": ["DE"], **extra}
        return self.client.post(reverse("strategy:universe"), data)

    def test_page_lists_types_countries_and_goals(self):
        response = self.client.get(reverse("strategy:universe"))
        self.assertContains(response, "Investment universe")
        self.assertContains(response, 'value="call_money"')
        self.assertContains(response, "disabled")  # call money can't be switched off
        self.assertContains(response, "Germany")
        self.assertContains(response, "What your goals can use")

    def test_save_stores_exclusions_and_keeps_call_money(self):
        self.assertRedirects(self.post(), reverse("strategy:plan"))
        s = LadderSettings.objects.get(user=self.user)
        self.assertEqual((s.min_rating, s.share_class), ("A", "acc"))
        self.assertNotIn("call_money", s.excluded_asset_types)  # not submitted (disabled), still included
        self.assertEqual(sorted(s.excluded_asset_types), ["mm_etf", "tm_etf"])
        self.assertIn("IT", s.excluded_countries)
        self.assertNotIn("DE", s.excluded_countries)
        self.assertIsNotNone(s.universe_saved_at)
        prefs = ladder_service.preferences_for(self.user)
        self.assertEqual(prefs.excluded_asset_types, ("mm_etf", "tm_etf"))

    def test_ladder_respects_the_universe(self):
        self.post()
        ladder = ladder_service.build_for(self.user, use_cache=False)
        for rung in ladder.rungs:
            q = rung.quote
            if q is None:
                continue
            self.assertNotIn(q.type, ("mm_etf", "tm_etf"))
            if q.type in ("fixed_deposit", "call_money") and q.platform != "Broker":
                self.assertEqual(q.country, "DE")

    def test_settings_form_no_longer_has_rating(self):
        response = self.client.get(reverse("strategy:settings"))
        self.assertNotContains(response, 'name="s-min_rating"')
        self.assertNotContains(response, 'name="s-share_class"')


class CurveEditorTests(TestCase):
    """The yield curve on the universe page (plan §5.5)."""

    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("curve", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=700), target_date=today + timedelta(days=800))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("300"), starting_capital=Decimal("20000"))

    def setUp(self):
        self.client.force_login(self.user)

    def official(self):
        yc = ladder_service.curve_for(loader.active_snapshot())
        return yc, {"c-short": str(yc.short_rate), **{f"c-p{int(t)}": str(y) for t, y in yc.points}}

    def test_curve_editor_is_interactive_without_forward_line(self):
        response = self.client.get(reverse("strategy:universe"))
        self.assertContains(response, 'id="curve-data"')  # data for static/js/yield_curve.js
        self.assertContains(response, "js/yield_curve.js")
        self.assertContains(response, 'data-fitted="p5"')
        self.assertNotContains(response, "s-forward")

    def test_page_shows_choice_comparison_and_curve(self):
        response = self.client.get(reverse("strategy:universe"))
        self.assertContains(response, "Rates for future investments")
        self.assertContains(response, "Rates implied by today")
        self.assertContains(response, 'class="s-spot"')  # the chart
        self.assertContains(response, 'name="c-p10"')  # the editable table
        self.assertContains(response, "Official data")

    def test_shift_saves_a_custom_curve_and_changes_the_cache_key(self):
        yc, data = self.official()
        before = ladder_service.preferences_for(self.user)
        self.assertEqual(before.custom_curve, ())
        self.client.post(reverse("strategy:curve"), {**data, "c-shift_bp": "50", "action": "save"})
        s = LadderSettings.objects.get(user=self.user)
        self.assertAlmostEqual(s.custom_curve["points"][0][1], float(yc.points[0][1]) + 0.5, places=4)
        self.assertEqual(s.custom_curve_base_as_of, yc.as_of)
        after = ladder_service.preferences_for(self.user)
        self.assertNotEqual(str(before), str(after))  # part of the ladder cache key
        self.assertContains(self.client.get(reverse("strategy:universe")), "Edited by you")

    def test_unchanged_curve_stays_official_and_reset_clears(self):
        _, data = self.official()
        self.client.post(reverse("strategy:curve"), {**data, "action": "save"})
        self.assertIsNone(LadderSettings.objects.get(user=self.user).custom_curve)
        self.client.post(reverse("strategy:curve"), {**data, "c-shift_bp": "-25", "action": "save"})
        self.assertIsNotNone(LadderSettings.objects.get(user=self.user).custom_curve)
        self.client.post(reverse("strategy:curve"), {"action": "reset"})
        self.assertIsNone(LadderSettings.objects.get(user=self.user).custom_curve)

    def test_out_of_range_value_is_rejected(self):
        _, data = self.official()
        response = self.client.post(reverse("strategy:curve"), {**data, "c-p5": "40", "action": "save"}, follow=True)
        self.assertContains(response, "Curve not saved")
        self.assertIsNone(LadderSettings.objects.get(user=self.user).custom_curve)

    def test_stale_curve_can_be_moved_to_new_data(self):
        yc, data = self.official()
        self.client.post(reverse("strategy:curve"), {**data, "c-p2": str(float(yc.points[1][1]) + 1), "action": "save"})
        s = LadderSettings.objects.get(user=self.user)
        s.custom_curve_base_as_of = yc.as_of - timedelta(days=7)  # as if new official data had arrived since
        s.custom_curve["base"]["points"][1][1] -= 0.2  # ...and the old official 2-year value was 0.2 lower
        s.save()
        self.assertContains(self.client.get(reverse("strategy:universe")), "Apply my changes to the new data")
        self.client.post(reverse("strategy:curve"), {"action": "rebase"})
        s.refresh_from_db()
        two = dict((t, y) for t, y in s.custom_curve["points"])[2.0]
        self.assertAlmostEqual(two, float(yc.points[1][1]) + 1.2, places=4)  # the edit (+1.2 vs old base) is kept
        self.assertEqual(s.custom_curve_base_as_of, yc.as_of)

    def universe_data(self, **extra):
        _, curve = self.official()
        return {"u-min_rating": "A-", "u-share_class": "any", "u-rate_assumption": "constant",
                "u-asset_types": ["fixed_deposit", "bund", "tm_etf", "mm_etf"], "u-countries": ["DE", "NL"],
                **curve, **extra}

    def test_one_save_button_stores_universe_and_changed_curve(self):
        yc, _ = self.official()
        response = self.client.post(reverse("strategy:universe"), self.universe_data(**{"c-shift_bp": "25"}))
        self.assertRedirects(response, reverse("strategy:plan"))
        s = LadderSettings.objects.get(user=self.user)
        self.assertIsNotNone(s.universe_saved_at)
        self.assertAlmostEqual(s.custom_curve["short_rate"], float(yc.short_rate) + 0.25, places=4)

    def test_saving_the_universe_leaves_an_untouched_curve_alone(self):
        yc, _ = self.official()
        self.client.post(reverse("strategy:universe"), self.universe_data())
        self.assertIsNone(LadderSettings.objects.get(user=self.user).custom_curve)
        # An edited, outdated curve keeps its base date (the "new data" notice must not disappear silently).
        s = LadderSettings.objects.get(user=self.user)
        s.custom_curve = {"short_rate": float(yc.short_rate), "points": [[t, y + 0.1] for t, y in yc.points],
                          "base": {"short_rate": float(yc.short_rate), "points": yc.points}}
        s.custom_curve_base_as_of = yc.as_of - timedelta(days=7)
        s.save()
        data = self.universe_data(**{"c-short": str(yc.short_rate),
                                     **{f"c-p{int(t)}": f"{y + 0.1:.4f}" for t, y in yc.points}})
        self.client.post(reverse("strategy:universe"), data)
        s.refresh_from_db()
        self.assertEqual(s.custom_curve_base_as_of, yc.as_of - timedelta(days=7))

    def test_invalid_curve_value_blocks_saving(self):
        response = self.client.post(reverse("strategy:universe"), self.universe_data(**{"c-p3": "99"}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The yield curve has errors")
        self.assertIsNone(LadderSettings.objects.get(user=self.user).universe_saved_at)

    def test_plan_names_the_rate_assumption(self):
        s = ladder_service.settings_for(self.user)
        s.rate_assumption = "forward"
        s.save()
        response = self.client.get(reverse("strategy:plan"))
        self.assertContains(response, "rates implied by today")
        self.assertContains(response, "not a forecast")


class ThemeAndAccountMenuTests(TestCase):
    def test_base_has_theme_script_and_account_menu(self):
        user = User.objects.create_user("menu", password="pw-12345678", email="menu@example.org")
        self.client.force_login(user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, 'localStorage.getItem("theme")')  # applied before the first paint
        self.assertContains(response, '<html lang="en-gb" data-theme="light">')  # light is the default
        self.assertContains(response, '<meta name="color-scheme" content="light dark">')
        self.assertContains(response, 'aria-label="Account menu, menu"')
        self.assertContains(response, 'role="radiogroup"')
        self.assertContains(response, 'data-theme-choice="system"')
        self.assertContains(response, "menu@example.org")
        self.assertContains(response, "js/ui.js")
        self.assertNotContains(response, 'role="menu"')

    def test_role_chip(self):
        admin = User.objects.create_superuser("boss", password="pw-12345678")
        self.client.force_login(admin)
        self.assertContains(self.client.get(reverse("home")), '<span class="chip ok">Admin</span>')

    def test_static_urls_carry_a_version(self):
        # Browsers must not keep an outdated stylesheet or script after a change (config/storage.py).
        response = self.client.get(reverse("home"))
        self.assertRegex(response.content.decode(), r'/static/css/site\.css\?v=\d+')
        self.assertRegex(response.content.decode(), r'/static/js/ui\.js\?v=\d+')
