"""
Django settings for the Zinstreppe project.

Default: local demo on 127.0.0.1. All paths are relative to the project folder so the folder can be copied to
another machine.

Hosted demo (Vercel, see README "Hosted demo"): set ZINSTREPPE_ENV=production. Then every secret comes from
environment variables, nothing is written to disk, DEBUG is off and the security settings at the end apply.
"""
import os
import sys
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from config.env import database_from_url, ensure_env

BASE_DIR = Path(__file__).resolve().parent.parent  # 01_code/
PROJECT_ROOT = BASE_DIR.parent

PRODUCTION = os.environ.get("ZINSTREPPE_ENV") == "production"
# Vercel sets VERCEL=1. Local mode there would build fine and then crash on every request (read-only disk), so stop
# the build with a clear message instead.
if os.environ.get("VERCEL") and not PRODUCTION:
    raise ImproperlyConfigured("Running on Vercel without ZINSTREPPE_ENV=production: set the environment variables "
                               "(README 'Hosted demo', step 3) for Production and redeploy.")


def required_env(name, min_length=1):
    value = os.environ.get(name, "")
    if len(value) < min_length:
        raise ImproperlyConfigured(f"Environment variable {name} must be set (at least {min_length} characters).")
    return value


if PRODUCTION:
    ENV = {}  # .env is never read or written in production (read-only disk; it belongs to the local copy)
    SECRET_KEY = required_env("SECRET_KEY", 50)
    DEBUG = False
    # Own domain(s) from ALLOWED_HOSTS (comma-separated) plus Vercel's system variables for the production domain
    # and this deployment's own URL (Vercel's cron calls may use it).
    ALLOWED_HOSTS = sorted({
        h.strip() for h in [*os.environ.get("ALLOWED_HOSTS", "").split(","),
                            os.environ.get("VERCEL_PROJECT_PRODUCTION_URL", ""), os.environ.get("VERCEL_URL", "")]
        if h.strip()
    })
    if not ALLOWED_HOSTS:
        raise ImproperlyConfigured("Set ALLOWED_HOSTS (e.g. my-app.vercel.app).")
    CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS]
else:
    ENV = ensure_env(PROJECT_ROOT / ".env")
    SECRET_KEY = ENV["SECRET_KEY"]
    # Acceptable because the local app only ever listens on localhost.
    DEBUG = True
    ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "ads",
    "planner",
    "products",
    "core",
    "backoffice",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "core.middleware.AccessGateMiddleware",  # hosted demo only: shared access code before anything else
    "django.middleware.csp.ContentSecurityPolicyMiddleware",  # header only if SECURE_CSP is set (production)
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "planner.middleware.SimulatedDateMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.csp",
                "core.context_processors.hosting",
                "core.context_processors.tour",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "planner.context_processors.todos",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# SQLite file in 02_databases/. Override with ZINSTREPPE_DB_PATH, e.g. to move
# it out of a cloud-synced folder. No WAL mode: it misbehaves on synced drives.
# Hosted: Postgres from DATABASE_URL (Neon). Tests always use SQLite.
if os.environ.get("DATABASE_URL") and "test" not in sys.argv:
    DATABASES = {"default": database_from_url(os.environ["DATABASE_URL"])}
elif PRODUCTION and "test" not in sys.argv:  # tests may run with production settings on SQLite
    raise ImproperlyConfigured("DATABASE_URL must be set in production (SQLite can't persist on Vercel).")
else:
    DB_PATH = Path(os.environ.get("ZINSTREPPE_DB_PATH") or ENV.get("ZINSTREPPE_DB_PATH") or PROJECT_ROOT / "02_databases" / "app.sqlite3")
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": DB_PATH,
            "OPTIONS": {"timeout": 20, "transaction_mode": "IMMEDIATE"},
        }
    }

# Hosted database: the ladder cache must be shared by all function instances, so it lives in the database too
# (table created by prepare_production). Tied to the database, not to ZINSTREPPE_ENV, so prepare_production run
# from a laptop sees the same cache settings as the hosted app.
CACHE_TABLE = "django_cache"
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": CACHE_TABLE}}

AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Fast (insecure) hashing only while running the test suite.
if "test" in sys.argv:
    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

LANGUAGE_CODE = "en-gb"
# English (default) and German. Translations: locale_src/de.py → `manage.py compile_translations` → locale/.
LANGUAGES = [("en-gb", "English"), ("de", "Deutsch")]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Europe/Berlin"
USE_I18N = True
USE_TZ = True

# Bank exports are read in memory only (never written to a temp file on disk).
FILE_UPLOAD_HANDLERS = ["django.core.files.uploadhandler.MemoryFileUploadHandler"]
FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024  # larger files are dropped and rejected
DATA_UPLOAD_MAX_NUMBER_FIELDS = 7000  # transaction review form: 2 fields x up to 3000 rows

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    # ?v=<modification time> on every static URL, so browsers never keep an outdated CSS/JS file.
    "staticfiles": {"BACKEND": "config.storage.VersionedStaticStorage"},
}

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}

# ---------------------------------------------------------------------------------------------------------------
# Hosted demo (ZINSTREPPE_ENV=production)
# ---------------------------------------------------------------------------------------------------------------
# Shared access code in front of every page (core/middleware.py). Empty = gate off (local use).
SITE_ACCESS_CODE = os.environ.get("SITE_ACCESS_CODE", "") if PRODUCTION else ""
# Secret Vercel Cron sends as "Authorization: Bearer <CRON_SECRET>". Empty = the purge endpoint answers 404.
CRON_SECRET = os.environ.get("CRON_SECRET", "") if PRODUCTION else ""
# Unguessable path for the Django admin (needed to approve campaigns), still behind the access gate.
ADMIN_PATH = (os.environ.get("ADMIN_PATH", "").strip("/") if PRODUCTION else "") or "admin"
# Operator contact for the privacy note and legal notice (hosted copy only).
OPERATOR_NAME = os.environ.get("OPERATOR_NAME", "")
OPERATOR_EMAIL = os.environ.get("OPERATOR_EMAIL", "")
OPERATOR_ADDRESS = os.environ.get("OPERATOR_ADDRESS", "").replace("\\n", "\n")  # "\n" in the variable = new line
HOSTED_UNTIL = os.environ.get("HOSTED_UNTIL", "")  # shown in the privacy note, e.g. "31.12.2026"

if PRODUCTION:
    if len(SITE_ACCESS_CODE) < 16:
        raise ImproperlyConfigured("SITE_ACCESS_CODE must be set (at least 16 random characters).")
    if ADMIN_PATH == "admin":
        raise ImproperlyConfigured("Set ADMIN_PATH to an unguessable path (e.g. 20 random characters).")
    for name in ("OPERATOR_NAME", "OPERATOR_EMAIL", "HOSTED_UNTIL"):  # privacy note and legal notice
        required_env(name)

    from django.utils.csp import CSP

    # Vercel terminates HTTPS and forwards the original scheme.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_AGE = 7 * 24 * 3600  # one week
    # Short HSTS without preload: the domain only lives for about a month.
    SECURE_HSTS_SECONDS = 24 * 3600
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_HSTS_PRELOAD = False
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
    X_FRAME_OPTIONS = "DENY"
    # Scripts only from our own files plus the one inline theme script (nonce). Inline style attributes are
    # used in many templates, so styles allow 'unsafe-inline' (much lower risk than inline scripts).
    SECURE_CSP = {
        "default-src": [CSP.SELF],
        "script-src": [CSP.SELF, CSP.NONCE],
        "style-src": [CSP.SELF, CSP.UNSAFE_INLINE],
        "img-src": [CSP.SELF, "data:"],
        "connect-src": [CSP.SELF],
        "object-src": [CSP.NONE],
        "base-uri": [CSP.NONE],
        "form-action": [CSP.SELF],
        "frame-ancestors": [CSP.NONE],
    }
    # Vercel serves STATIC_ROOT from its CDN after running collectstatic in the build.
    STATIC_ROOT = BASE_DIR / "staticfiles"
    # The console mailer would write e-mails (e.g. password-reset links) into the logs: no mail at all.
    MAILERS = {"default": {"BACKEND": "django.core.mail.backends.dummy.EmailBackend"}}
    SILENCED_SYSTEM_CHECKS = [
        "mail.E001",  # no mail on purpose (dummy backend above)
        "security.W005", "security.W021",  # HSTS without subdomains/preload: temporary, shared *.vercel.app domain
    ]
    LOGGING = {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {"console": {"class": "logging.StreamHandler"}},
        "root": {"handlers": ["console"], "level": "WARNING"},
        "loggers": {"django": {"handlers": ["console"], "level": "WARNING", "propagate": False}},
    }
