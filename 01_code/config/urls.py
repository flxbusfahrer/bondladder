from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView
from django.urls import include, path

from core import views as core_views

if settings.PRODUCTION:
    # Hosted demo: only login, logout and password change. No password reset: there is no mail, and reset
    # links would end up in the logs. Resets go through the admin panel.
    auth_urls = [
        path("login/", auth_views.LoginView.as_view(), name="login"),
        path("logout/", auth_views.LogoutView.as_view(), name="logout"),
        path("password_change/", auth_views.PasswordChangeView.as_view(), name="password_change"),
        path("password_change/done/", auth_views.PasswordChangeDoneView.as_view(), name="password_change_done"),
    ]
    local_only = []
else:
    auth_urls = [path("", include("django.contrib.auth.urls"))]
    local_only = [
        path("healthz", core_views.healthz, name="healthz"),  # run.py's check for a running instance
        path("styleguide/", core_views.styleguide, name="styleguide"),
    ]

urlpatterns = [
    path("", core_views.home, name="home"),
    *local_only,
    path("access/", core_views.access_gate, name="access_gate"),
    path("robots.txt", core_views.robots_txt, name="robots_txt"),
    path("privacy/", core_views.privacy, name="privacy"),
    path("legal-notice/", core_views.legal_notice, name="legal_notice"),
    path("cron/purge-bank-data", core_views.cron_purge, name="cron_purge"),
    path("i18n/", include("django.conf.urls.i18n")),  # set_language (language switch in the top bar)
    path("accounts/", include(auth_urls)),
    path("accounts/", include("accounts.urls")),
    path("plan/", include("planner.urls")),
    path("strategy/", include("planner.strategy_urls")),
    path("track/", include("planner.track_urls")),
    path("this-month/", RedirectView.as_view(pattern_name="track:month")),  # former name of "Track goals"
    path("ads/", include("ads.urls")),
    path("backoffice/", include("backoffice.urls")),
    path(f"{settings.ADMIN_PATH}/", admin.site.urls),
]
