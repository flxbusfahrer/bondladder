from django.urls import path

from accounts import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("tour/seen/", views.tour_seen, name="tour_seen"),
    path("delete/", views.delete_account, name="delete_account"),
]
