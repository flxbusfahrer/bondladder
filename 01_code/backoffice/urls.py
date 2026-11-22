from django.urls import path

from backoffice import views

app_name = "backoffice"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("users/", views.user_list, name="user_list"),
    path("users/new/", views.user_create, name="user_create"),
    path("users/<int:pk>/", views.user_edit, name="user_edit"),
    path("users/<int:pk>/password/", views.user_password, name="user_password"),
    path("users/<int:pk>/delete/", views.user_delete, name="user_delete"),
    path("products/", views.product_list, name="product_list"),
    path("products/new/", views.product_edit, name="product_create"),
    path("products/<int:pk>/", views.product_edit, name="product_edit"),
    path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("banks/", views.issuer_list, name="issuer_list"),
    path("brokers/", views.broker_list, name="broker_list"),
    path("brokers/new/", views.broker_edit, name="broker_create"),
    path("brokers/<int:pk>/", views.broker_edit, name="broker_edit"),
    path("brokers/<int:pk>/reset/", views.broker_reset, name="broker_reset"),
    path("brokers/<int:pk>/delete/", views.broker_delete, name="broker_delete"),
    path("data/", views.data, name="data"),
    path("data/reload/", views.data_reload, name="data_reload"),
    path("data/fetch/", views.data_fetch, name="data_fetch"),
    path("data/discard/", views.data_discard, name="data_discard"),
]
