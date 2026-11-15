"""Rate scenarios ("Interest rate risk"): the overlay on the rate assumption, the stress test and the recommendation."""
import math
from dataclasses import replace
from datetime import date, timedelta
from unittest import TestCase

from planner import curves, valuation as val
from planner.optimizer import Preferences, rate_model
from planner.tests.test_optimizer import ALL, BUND_28, CM, CURVE, FD12, FD24, TODAY, goal, market, run

SIX_M = TODAY + timedelta(days=182)


def overlay(*events, beta_term=0.8, beta_call=0.5):
    return curves.Overlay(tuple(events), beta_term, beta_call)


def hike(bp=25, when=SIX_M, shape=curves.POLICY):
    return curves.RateEvent(when, shape, bp)


def model(ov=curves.NO_OVERLAY, mode=curves.CONSTANT):
    m = market(*ALL)
    return rate_model(m, Preferences(rate_assumption=mode, scenario=ov), TODAY)


def summary(ladder):
    return [(r.key, r.quote.id if r.quote else None, round(r.amount, 6), round(r.end_value, 6), round(r.tax, 6),
             r.start) for r in ladder.rungs] + [round(ladder.monthly_needed_all, 6), round(ladder.free_total, 6)]


class OverlayTests(TestCase):
    def test_shapes(self):
        self.assertAlmostEqual(hike(shape=curves.PARALLEL).delta(5), 0.0025)
        policy = hike()
        self.assertAlmostEqual(policy.delta(0), 0.0025)
        self.assertAlmostEqual(policy.delta(5) / 0.0025, 0.27, places=2)  # fades with maturity like an ECB move
        curve = curves.RateEvent(SIX_M, curves.CURVE, deltas=((0, 50), (2, 0), (10, -20)))
        self.assertAlmostEqual(curve.delta(1), 0.0025)
        self.assertAlmostEqual(curve.delta(30), -0.002)  # flat outside

    def test_events_add_up_from_their_date(self):
        ov = overlay(hike(25, SIX_M, curves.PARALLEL), hike(25, TODAY + timedelta(days=365), curves.PARALLEL))
        self.assertEqual(ov.delta(SIX_M - timedelta(days=1), 2), 0)
        self.assertAlmostEqual(ov.delta(SIX_M, 2), 0.0025)
        self.assertAlmostEqual(ov.delta(TODAY + timedelta(days=400), 2), 0.005)

    def test_past_events_drop_out_and_opposite_negates(self):
        ov = overlay(hike(25, TODAY - timedelta(days=1)), hike(25, TODAY), hike(50))
        self.assertEqual([e.bp for e in ov.after(TODAY).events], [50])
        self.assertEqual([e.bp for e in ov.opposite().events], [-25, -25, -50])

    def test_zero_scenario_is_inactive(self):
        self.assertFalse(model(overlay(hike(0))).active)
        self.assertTrue(model(overlay(hike(25))).active)
        self.assertFalse(model(overlay(hike(25, TODAY))).scenario)  # an event today is already in the data


class RateModelTests(TestCase):
    def test_call_money_follows_with_beta_call(self):
        base, sc = model(), model(overlay(hike(100)))
        start, end = SIX_M + timedelta(days=30), SIX_M + timedelta(days=395)
        r = math.log(1.03)
        ratio = sc.growth(r, start, end) / base.growth(r, start, end)
        expected = math.exp(0.5 * 0.01 * curves._loadings(curves.ONE_MONTH)[1] * val.years(start, end))
        self.assertAlmostEqual(ratio, expected, places=4)
        market_ratio = sc.growth(r, start, end, floor=False) / base.growth(r, start, end, floor=False)
        self.assertAlmostEqual(math.log(market_ratio), 2 * math.log(expected), places=4)  # market rates: 1:1

    def test_before_the_event_nothing_changes(self):
        base, sc = model(), model(overlay(hike(100)))
        r = math.log(1.03)
        self.assertAlmostEqual(sc.growth(r, TODAY, SIX_M - timedelta(days=31)),
                               base.growth(r, TODAY, SIX_M - timedelta(days=31)), places=12)
        self.assertEqual(sc.deposit_shift(SIX_M - timedelta(days=1), 2), base.deposit_shift(SIX_M - timedelta(days=1), 2))

    def test_deposits_with_beta_term_bonds_one_to_one(self):
        base, sc = model(), model(overlay(hike(100, shape=curves.PARALLEL)))
        start = SIX_M + timedelta(days=1)
        self.assertAlmostEqual(sc.deposit_shift(start, 2) - base.deposit_shift(start, 2), 0.8, delta=0.03)
        maturity = date(2029, 8, 15)
        self.assertAlmostEqual(sc.shift(maturity, TODAY, start) - base.shift(maturity, TODAY, start), 1.0, delta=0.04)

    def test_floor_at_zero_for_retail_rates(self):
        sc = model(overlay(hike(-1000)))
        g = sc.growth(math.log(1.01), SIX_M + timedelta(days=1), SIX_M + timedelta(days=366))
        self.assertAlmostEqual(g, 1.0, places=6)

    def test_forward_mode_adds_the_scenario_to_bunds(self):
        start = SIX_M + timedelta(days=10)
        ctx_b = val.Context(TODAY, val.Cash(0.03, "x", True), model(mode=curves.FORWARD), 2.4)
        ctx_s = val.Context(TODAY, val.Cash(0.03, "x", True), model(overlay(hike(50, shape=curves.PARALLEL)),
                                                                     curves.FORWARD), 2.4)
        diff = val.bund_yield_at(BUND_28, start, ctx_s) - val.bund_yield_at(BUND_28, start, ctx_b)
        self.assertAlmostEqual(diff, 0.5, delta=0.02)


class LadderWithScenarioTests(TestCase):
    def test_zero_scenario_reproduces_the_base_ladder(self):
        goals = [goal(earliest=date(2029, 6, 1)), goal("Car", 6000, date(2028, 3, 1), gid=2)]
        for mode in (curves.CONSTANT, curves.FORWARD):
            base = run(goals, market(*ALL), Preferences(rate_assumption=mode), monthly=300)
            zero = run(goals, market(*ALL), Preferences(rate_assumption=mode, scenario=overlay(hike(0))), monthly=300)
            self.assertEqual(summary(base), summary(zero))

    def test_firm_terms_stay_planned_ones_move(self):
        g = goal(amount=30000, earliest=date(2029, 10, 1))
        base = run([g], market(CM, FD12, FD24), monthly=500, capital=10000)
        sc = run([g], market(CM, FD12, FD24), Preferences(scenario=overlay(hike(100, TODAY + timedelta(days=1)))),
                 monthly=500, capital=10000)
        firm_b = {r.quote.id: r.option.valuation.yield_used for r in base.rungs if r.firm and r.quote}
        firm_s = {r.quote.id: r.option.valuation.yield_used for r in sc.rungs if r.firm and r.quote}
        for k in firm_b.keys() & firm_s.keys():
            self.assertEqual(firm_b[k], firm_s[k])
        planned = [r for r in sc.rungs if r.status == "planned" and r.quote and r.quote.type == "fixed_deposit"]
        self.assertTrue(planned)
        for r in planned:
            self.assertGreater(r.option.valuation.yield_used, r.quote.yield_pa)

    def test_scenario_is_part_of_the_cache_key(self):
        self.assertNotEqual(str(Preferences()), str(Preferences(scenario=overlay(hike(25)))))
        self.assertNotEqual(str(Preferences(scenario=overlay(hike(25)))), str(Preferences(scenario=overlay(hike(-25)))))


class TwoStageValuationTests(TestCase):
    """The ranking counts the re-investment of an early payout at the assumed rates (not only call money)."""

    def test_short_deposit_gets_the_reinvestment_counted(self):
        from planner import optimizer, tax
        from planner.engine import ALLOWED_INSTRUMENTS, LOCKED
        g = goal(amount=10000, earliest=date(2028, 12, 1))
        planner = optimizer._Planner(market(CM, FD12, FD24), Preferences(hurdle=0), tax.TaxProfile(), TODAY)
        opts, _n = planner.options(g, TODAY, g.earliest_date, 9000.0, "x", ALLOWED_INSTRUMENTS[LOCKED])
        by_id = {o.quote.id: o for o in opts if o.quote}
        # 12 months + re-investment for the remaining year beats parking the payout in call money (3.0 %).
        self.assertGreater(by_id["fd12"].reinvest, 0)
        self.assertEqual(by_id["fd24"].reinvest, 0)  # matures within 90 days of the goal date
        self.assertEqual(by_id["cm"].reinvest, 0)
        self.assertAlmostEqual(by_id["fd12"].score, by_id["fd12"].after_tax + by_id["fd12"].reinvest)

    def test_expected_hikes_favour_short_terms_cuts_favour_long_ones(self):
        g = goal(amount=10000, earliest=date(2028, 12, 1))
        soon = TODAY + timedelta(days=60)
        up = run([g], market(CM, FD12, FD24), Preferences(hurdle=0, scenario=overlay(hike(150, soon, curves.PARALLEL),
                                                                                   beta_term=1)))
        down = run([g], market(CM, FD12, FD24), Preferences(hurdle=0, scenario=overlay(hike(-150, soon, curves.PARALLEL),
                                                                                     beta_term=1)))
        today_ids = lambda l: {r.quote.id for r in l.rungs if r.firm and r.quote and r.quote.type == "fixed_deposit"}
        self.assertIn("fd12", today_ids(up))
        self.assertIn("fd24", today_ids(down))

    def test_payment_reserves_get_no_uplift(self):
        from planner import engine
        from decimal import Decimal
        pay = engine.Cashflow(date(2028, 12, 1), Decimal("-5000"), "Rent deposit")
        ladder = run([], market(CM, FD12, FD24), cashflows=[pay])
        for r in ladder.reserves[0].rungs:
            self.assertNotIn("re-investing", r.why)


class StressTestTests(TestCase):
    """The current plan revalued in a scenario (same products, dates and amounts)."""

    def setUp(self):
        from planner import rate_risk, tax
        self.rr, self.profile = rate_risk, tax.TaxProfile()
        self.m = market(CM, FD12, FD24)
        self.goals = [goal(amount=30000, earliest=date(2029, 10, 1))]
        self.prefs = Preferences()
        self.ladder = run(self.goals, self.m, self.prefs, monthly=600, capital=10000)

    def impact(self, ov):
        return self.rr.impact(self.ladder, self.m, self.prefs, replace(self.prefs, scenario=ov), self.profile, TODAY)

    def test_same_world_and_zero_scenario_change_nothing(self):
        for ov in (None, overlay(hike(0))):
            imp = self.impact(ov)
            self.assertAlmostEqual(imp.delta, 0, places=6)
            g, plan = imp.goals[0], self.ladder.goals[0]
            self.assertAlmostEqual(g.base_after, plan.after_tax, places=6)

    def test_hikes_help_planned_purchases_cuts_hurt(self):
        up, down = self.impact(overlay(hike(100))), self.impact(overlay(hike(-100)))
        self.assertGreater(up.delta, 0)
        self.assertLess(down.delta, 0)
        self.assertGreater(up.goals[0].parts.get("planned", 0), 0)
        self.assertGreater(down.goals[0].shortfall, self.ladder.goals[0].shortfall)
        self.assertGreater(down.goals[0].monthly_needed, 0)

    def test_firm_only_plan_changes_only_through_floating_money(self):
        g = [goal(amount=10000, earliest=date(2028, 12, 1))]
        ladder = run(g, self.m, self.prefs, capital=20000)
        imp = self.rr.impact(ladder, self.m, self.prefs, replace(self.prefs, scenario=overlay(hike(100))),
                             self.profile, TODAY)
        self.assertEqual(imp.goals[0].parts.get("planned", 0.0), 0.0)

    def test_compare_recommends_only_above_the_hurdle(self):
        ov = overlay(hike(0))
        rec = run(self.goals, self.m, replace(self.prefs, scenario=ov), monthly=600, capital=10000)
        c = self.rr.compare(self.ladder, rec, self.m, self.prefs, ov, self.profile, TODAY)
        self.assertTrue(c.same_plan)
        self.assertFalse(c.recommend)
        self.assertAlmostEqual(c.regret("base"), 0, places=6)

    def test_compare_tables_are_consistent(self):
        ov = overlay(hike(150, TODAY + timedelta(days=60), curves.PARALLEL), beta_term=1)
        g = [goal(amount=10000, earliest=date(2028, 12, 1))]
        cur = run(g, self.m, Preferences(hurdle=0), capital=20000)
        rec = run(g, self.m, Preferences(hurdle=0, scenario=ov), capital=20000)
        c = self.rr.compare(cur, rec, self.m, Preferences(hurdle=0), ov, self.profile, TODAY)
        self.assertFalse(c.same_plan)
        # Recommended = what the optimizer builds under the scenario: in the scenario it is the better plan.
        self.assertGreaterEqual(c.gain, 0)
        # Its own figures in its own world (no revaluation error).
        self.assertAlmostEqual(c.recommended["scenario"].goals[0].after, rec.goals[0].after_tax, places=6)

    def test_presets_and_json_round_trip(self):
        events = self.rr.preset_events("hikes", TODAY)
        self.assertEqual(len(events), 4)
        ov = self.rr.overlay_from({"events": events, "beta_term": 0.7, "beta_call": 0.4})
        self.assertEqual([e.bp for e in ov.events], [25, 25, 25, 25])
        self.assertEqual((ov.beta_term, ov.beta_call), (0.7, 0.4))
        self.assertIsNone(self.rr.overlay_from({"events": []}))
        self.assertEqual(len(self.rr.past_events({"events": events}, val.add_months(TODAY, 13))), 2)

    def test_market_priced_on_an_upward_curve_is_positive(self):
        self.assertGreater(self.rr.market_priced_bp(model(), TODAY + timedelta(days=730)), 0)

    def test_goal_changes_and_today_actions(self):
        ov = overlay(hike(150, TODAY + timedelta(days=60), curves.PARALLEL), beta_term=1)
        g = [goal(amount=10000, earliest=date(2028, 12, 1))]
        cur = run(g, self.m, Preferences(hurdle=0), capital=20000)
        rec = run(g, self.m, Preferences(hurdle=0, scenario=ov), capital=20000)
        changes = self.rr.goal_changes(cur, rec)
        self.assertTrue(changes[0]["changes"])
        self.assertTrue(all(a["amount"] > 0 for a in self.rr.today_actions(rec, TODAY)))


from datetime import timedelta as _td  # noqa: E402
from decimal import Decimal  # noqa: E402

from django.test import TestCase as DjangoTestCase  # noqa: E402
from django.urls import reverse  # noqa: E402
from django.utils import timezone  # noqa: E402


class RateRiskViewTests(DjangoTestCase):
    @classmethod
    def setUpTestData(cls):
        from accounts.models import User
        from planner.models import Budget, Goal
        from products import loader
        loader.load()
        cls.user = User.objects.create_user("saver", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Buffer", amount=Decimal("2000"), liquidity="liquid", priority=1)
        Goal.objects.create(user=cls.user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + _td(days=700), target_date=today + _td(days=800))
        Goal.objects.create(user=cls.user, name="Car", amount=Decimal("6000"), liquidity="semi_liquid", priority=3,
                            earliest_date=today + _td(days=1300), target_date=today + _td(days=1400))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("300"), starting_capital=Decimal("8000"))

    def setUp(self):
        self.client.force_login(self.user)
        self.url = reverse("strategy:rate_risk")

    def settings(self):
        from planner.models import LadderSettings
        return LadderSettings.objects.get(user=self.user)

    def test_empty_page_and_tab(self):
        r = self.client.get(self.url)
        self.assertContains(r, "Your rate path")
        self.assertContains(r, 'aria-current="page">Interest rate risk')
        self.assertContains(r, 'id="disclaimer"')
        self.assertNotContains(r, "Your current plan on this path")
        self.assertContains(r, 'id="rate-path-data"')  # the chart is there before any scenario

    def test_preset_shows_the_stress_test_and_the_comparison(self):
        r = self.client.post(self.url, {"action": "preset:hikes"})
        self.assertRedirects(r, self.url)
        data = self.settings().rate_scenario
        self.assertEqual(len(data["events"]), 4)
        self.assertFalse(data["applied"])
        r = self.client.get(self.url)
        self.assertContains(r, "Your current plan on this path")
        self.assertContains(r, "If you expect this path")
        self.assertContains(r, 'class="handle"', count=4)  # one point per move in the server-drawn chart
        self.assertContains(r, "rate_path.js")

    def test_form_saves_moves_and_a_curve_change(self):
        today = timezone.localdate()
        post = {"action": "save", "beta_term": "0.7", "beta_call": "0.3",
                "e0_date": (today + _td(days=200)).isoformat(), "e0_bp": "50", "e0_shape": "parallel",
                "e1_shape": "policy", "e2_shape": "policy", "e3_shape": "policy",
                "curve_date": (today + _td(days=400)).isoformat(), "c_short": "-20", "c_p10": "30"}
        r = self.client.post(self.url, post)
        self.assertRedirects(r, self.url)
        data = self.settings().rate_scenario
        self.assertEqual([e["shape"] for e in data["events"]], ["parallel", "curve"])
        self.assertEqual(data["beta_call"], 0.3)
        curve = data["events"][1]["deltas"]
        self.assertIn([0.0, -20], curve)
        self.assertIn([10.0, 30], curve)

    def test_past_dates_are_rejected(self):
        post = {"action": "save", "beta_term": "0.8", "beta_call": "0.5", "e0_date": timezone.localdate().isoformat(),
                "e0_bp": "25", "e0_shape": "policy", "e1_shape": "policy", "e2_shape": "policy", "e3_shape": "policy"}
        r = self.client.post(self.url, post)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Pick a date after today")
        self.assertIsNone(self.settings().rate_scenario)

    def test_apply_changes_the_plan_and_revert_restores_it(self):
        from planner import ladder_service
        self.client.post(self.url, {"action": "preset:up100"})
        before = ladder_service.build_for(self.user)
        self.assertFalse(before.scenario)
        self.assertContains(self.client.get(reverse("strategy:rate_risk_apply")), "What you'd do differently today")
        r = self.client.post(reverse("strategy:rate_risk_apply"))
        self.assertRedirects(r, reverse("strategy:plan"))
        self.assertTrue(self.settings().scenario_applied)
        self.assertTrue(ladder_service.build_for(self.user).scenario)
        self.assertContains(self.client.get(reverse("strategy:plan")), "your rate scenario")
        self.assertContains(self.client.get(reverse("track:month")), "your rate scenario")
        # The universe page's constant/forward comparison never uses the scenario.
        self.assertEqual(self.client.get(reverse("strategy:universe")).status_code, 200)
        r = self.client.post(reverse("strategy:rate_risk_revert"), {"next": "https://evil.example/"})
        self.assertRedirects(r, self.url)
        self.assertFalse(self.settings().scenario_applied)
        self.assertFalse(ladder_service.build_for(self.user).scenario)

    def test_editing_an_applied_scenario_unapplies_it(self):
        self.client.post(self.url, {"action": "preset:hikes"})
        self.client.post(reverse("strategy:rate_risk_apply"))
        self.client.post(self.url, {"action": "preset:cuts"})
        self.assertFalse(self.settings().scenario_applied)

    def test_german_page_renders(self):
        self.client.post(self.url, {"action": "preset:cuts"})
        r = self.client.get(self.url, HTTP_ACCEPT_LANGUAGE="de")
        self.assertEqual(r.status_code, 200)


class ChartAndBlocksTests(TestCase):
    def test_chart_data_and_static_fallback(self):
        from planner import rate_risk
        data = {"events": rate_risk.preset_events("hikes", TODAY)}
        cd = rate_risk.chart_data(model(), data, TODAY)
        self.assertEqual(len(cd["moves"]), 4)
        self.assertEqual(len(cd["base"]), rate_risk.CHART_MONTHS + 1)
        self.assertTrue(all(b == 0 for _, b in cd["base"]))  # "rates stay as today"
        st = rate_risk.static_chart(cd)
        self.assertEqual(len(st["handles"]), 4)
        self.assertTrue(any(t["zero"] for t in st["ticks"]))

    def test_building_blocks_mark_what_drops_out_and_comes_in(self):
        from planner import rate_risk
        ov = overlay(hike(150, TODAY + timedelta(days=60), curves.PARALLEL), beta_term=1)
        g = [goal(amount=10000, earliest=date(2028, 12, 1))]
        cur = run(g, market(CM, FD12, FD24), Preferences(hurdle=0), capital=20000)
        rec = run(g, market(CM, FD12, FD24), Preferences(hurdle=0, scenario=ov), capital=20000)
        b = rate_risk.building_blocks(cur, rec, TODAY)
        goal_blocks = b["goals"][0]
        self.assertFalse(goal_blocks["same"])
        cur_ids = {blk["key"][0] for blk in goal_blocks["lanes"][0]["blocks"]}
        rec_ids = {blk["key"][0] for blk in goal_blocks["lanes"][1]["blocks"]}
        self.assertEqual({blk["key"][0] for blk in goal_blocks["out"]}, cur_ids - rec_ids)
        self.assertEqual({blk["key"][0] for blk in goal_blocks["in"]}, rec_ids - cur_ids)
        for lane in goal_blocks["lanes"]:
            for blk in lane["blocks"]:
                self.assertTrue(0 <= blk["left"] <= 100 and blk["width"] > 0)
        same = rate_risk.building_blocks(cur, cur, TODAY)
        self.assertTrue(all(x["same"] for x in same["goals"]))
        diff = rate_risk.today_diff(cur, rec, TODAY)
        self.assertTrue({d["status"] for d in diff} <= {"in", "out", "changed", "kept"})


class EcbWatchLinkTests(RateRiskViewTests):
    def test_market_expectations_are_a_link_not_data(self):
        r = self.client.get(self.url)
        self.assertContains(r, 'href="https://ecb-watch.eu" target="_blank" rel="noopener noreferrer"')
        self.assertNotContains(r, "preset:market")

