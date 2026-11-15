from django.urls import path

from planner import track_views

app_name = "track"
urlpatterns = [
    path("", track_views.month, name="month"),
    path("check-in/", track_views.checkin, name="checkin"),
    path("payments/<int:pk>/", track_views.settle_payment, name="settle_payment"),
    path("investments/new/", track_views.holding_new, name="holding_new"),
    path("investments/<int:pk>/payout/", track_views.holding_payout, name="holding_payout"),
    path("goals/<int:pk>/done/", track_views.goal_done, name="goal_done"),
    path("history/<int:pk>/undo/", track_views.undo, name="undo"),
    # Test tools (account menu)
    path("test/date/", track_views.set_date, name="set_date"),
    path("test/reset/", track_views.reset_account, name="reset_account"),
]
