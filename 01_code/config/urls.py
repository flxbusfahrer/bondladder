from django.contrib import admin
from django.urls import include, path

from core import views as core_views

urlpatterns = [
    path("", core_views.home, name="home"),
    path("healthz", core_views.healthz, name="healthz"),
    path("styleguide/", core_views.styleguide, name="styleguide"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/", include("accounts.urls")),
    path("goals/", include("planner.urls")),
    path("ads/", include("ads.urls")),
    path("admin/", admin.site.urls),
]
