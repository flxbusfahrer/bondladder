from django.urls import path

from planner import rate_risk_views, views

app_name = "strategy"
urlpatterns = [
    path("", views.strategy_start, name="start"),
    path("universe/", views.universe, name="universe"),
    path("universe/curve/", views.curve_save, name="curve"),
    path("plan/", views.ladder, name="plan"),
    path("cash-flows/", views.cashflows, name="cashflows"),
    path("rate-risk/", rate_risk_views.rate_risk_page, name="rate_risk"),
    path("rate-risk/apply/", rate_risk_views.rate_risk_apply, name="rate_risk_apply"),
    path("rate-risk/revert/", rate_risk_views.rate_risk_revert, name="rate_risk_revert"),
    path("settings/", views.plan_settings, name="settings"),
    path("how-we-rank/", views.how_we_rank, name="how_we_rank"),
]
