from django.urls import path

from planner import import_views, views

app_name = "planner"
urlpatterns = [
    path("", views.start, name="start"),
    path("goals/", views.goals, name="goals"),
    path("goals/<int:pk>/", views.goals, name="goal_edit"),
    path("goals/<int:pk>/delete/", views.goal_delete, name="goal_delete"),
    path("goals/suggestions/<int:pk>/accept/", views.proposal_accept, name="proposal_accept"),
    path("goals/suggestions/<int:pk>/dismiss/", views.proposal_dismiss, name="proposal_dismiss"),
    path("goals/brief/", views.brief_save, name="brief_save"),
    path("goals/brief/delete/", views.brief_delete, name="brief_delete"),
    path("budget/", views.budget, name="budget"),
    path("budget/payments/", views.cashflow_add, name="cashflow_add"),
    path("budget/payments/<int:pk>/delete/", views.cashflow_delete, name="cashflow_delete"),
    path("budget/import/", import_views.upload, name="import_upload"),
    path("budget/import/sample/<str:name>", import_views.sample_download, name="import_sample"),
    path("budget/import/columns/", import_views.map_columns, name="import_map"),
    path("budget/import/review/", import_views.review, name="import_review"),
    path("budget/import/use/", import_views.use_estimate, name="import_use"),
    path("budget/bank-data/delete/", import_views.delete_bank_data, name="bank_data_delete"),
    path("overview/", views.overview, name="overview"),
    # Moved to the investment strategy section (strategy/...); kept as redirects for old links.
    path("ladder/", views.moved("strategy:plan"), name="ladder"),
    path("settings/", views.moved("strategy:settings"), name="settings"),
    path("how-we-rank/", views.moved("strategy:how_we_rank"), name="how_we_rank"),
]
