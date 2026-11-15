"""
Django settings for the Zinstreppe project.

Local-only demo: runs on 127.0.0.1, never deployed. All paths are relative to
the project folder so the folder can be copied to another machine.
"""
import os
import sys
from pathlib import Path

from config.env import ensure_env

BASE_DIR = Path(__file__).resolve().parent.parent  # 01_code/
PROJECT_ROOT = BASE_DIR.parent

ENV = ensure_env(PROJECT_ROOT / ".env")
SECRET_KEY = ENV["SECRET_KEY"]

# Acceptable because the app only ever listens on localhost.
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
DB_PATH = Path(os.environ.get("ZINSTREPPE_DB_PATH") or ENV.get("ZINSTREPPE_DB_PATH") or PROJECT_ROOT / "02_databases" / "app.sqlite3")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DB_PATH,
        "OPTIONS": {"timeout": 20, "transaction_mode": "IMMEDIATE"},
    }
}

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
