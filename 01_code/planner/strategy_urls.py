from django.urls import path

from planner import views

app_name = "strategy"
urlpatterns = [
    path("", views.strategy_start, name="start"),
    path("universe/", views.universe, name="universe"),
    path("universe/curve/", views.curve_save, name="curve"),
    path("plan/", views.ladder, name="plan"),
    path("cash-flows/", views.cashflows, name="cashflows"),
    path("settings/", views.plan_settings, name="settings"),
    path("how-we-rank/", views.how_we_rank, name="how_we_rank"),
]
