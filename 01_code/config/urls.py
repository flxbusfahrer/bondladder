from django.contrib import admin
from django.views.generic import RedirectView
from django.urls import include, path

from core import views as core_views

urlpatterns = [
    path("", core_views.home, name="home"),
    path("healthz", core_views.healthz, name="healthz"),
    path("i18n/", include("django.conf.urls.i18n")),  # set_language (language switch in the top bar)
    path("styleguide/", core_views.styleguide, name="styleguide"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/", include("accounts.urls")),
    path("plan/", include("planner.urls")),
    path("strategy/", include("planner.strategy_urls")),
    path("track/", include("planner.track_urls")),
    path("this-month/", RedirectView.as_view(pattern_name="track:month")),  # former name of "Track goals"
    path("ads/", include("ads.urls")),
    path("backoffice/", include("backoffice.urls")),
    path("admin/", admin.site.urls),
]
