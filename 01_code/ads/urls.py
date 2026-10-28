from django.urls import path

from ads import views

app_name = "ads"
urlpatterns = [
    path("portal/", views.dashboard, name="dashboard"),
    path("portal/offers/new/", views.offer_edit, name="offer_create"),
    path("portal/offers/<int:pk>/", views.offer_edit, name="offer_edit"),
    path("portal/campaigns/new/", views.campaign_edit, name="campaign_create"),
    path("portal/campaigns/<int:pk>/", views.campaign_edit, name="campaign_edit"),
    path("portal/campaigns/<int:pk>/<str:action>/", views.campaign_action, name="campaign_action"),
    path("click/<int:pk>/", views.click, name="click"),
]
