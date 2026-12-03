"""Django settings for the wedding website.

Every value that differs between a developer's machine and production comes from
an environment variable with a safe local default, so the app runs with no `.env`
file (AD-14, NFR-8). All variables are listed in `.env.example`. With
`APP_ENV=production` the app refuses to start on unsafe values.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from config.env import (
    LOCAL_ALLOWED_HOSTS,
    LOCAL_SECRET_KEY,
    production_problems,
    read_bool,
    read_database,
    read_list,
    read_str,
    refusal_message,
    validate_app_env,
)

BASE_DIR = Path(__file__).resolve().parent.parent


# Environment and the production guard (AD-14)

APP_ENV = validate_app_env(os.environ.get("APP_ENV"))
IS_PRODUCTION = APP_ENV == "production"

DEBUG = read_bool(os.environ, "DEBUG", default=not IS_PRODUCTION)
SECRET_KEY = read_str(os.environ, "SECRET_KEY", default=LOCAL_SECRET_KEY)
ALLOWED_HOSTS = read_list(
    os.environ, "ALLOWED_HOSTS", default=[] if IS_PRODUCTION else LOCAL_ALLOWED_HOSTS
)

if IS_PRODUCTION and (problems := production_problems(DEBUG, SECRET_KEY, ALLOWED_HOSTS)):
    raise ImproperlyConfigured(refusal_message(problems))


# Applications. `/admin/` belongs to the `dashboard` app, so Django's own admin
# is not installed (AD-10).

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    # Under runserver, WhiteNoise serves static files too, through the middleware,
    # so they carry `X-Robots-Tag` like every other response (AD-15). It must
    # come before staticfiles; tests/test_guest_privacy.py checks the order.
    "whitenoise.runserver_nostatic",
    "django.contrib.staticfiles",
    "wedding",
    "guests",
    "dashboard",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "config.middleware.noindex_middleware",  # X-Robots-Tag on every response (AD-15)
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "config.middleware.guest_link_throttle_middleware",  # NFR-4: slow repeated link guesses
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

# Guest pages never tell other sites where the visitor came from (AD-15, NFR-4).
# Django's default, set here so it can be traced. Never `no-referrer`: Django's
# CSRF check needs the Referer on HTTPS forms and would reject every one.
SECURE_REFERRER_POLICY = "same-origin"

# A form that fails the CSRF check gets a calm page instead of Django's own:
# under `/admin/` the couple's own, otherwise the guest page, under a valid link
# with the couple's phones, else impersonal (Story 1.8, FR-5, FR-6, AD-15;
# Story 3.1, UX-DR36). config/error_handlers.py chooses; the 400, 403, 404 and
# 500 handlers are named in config/urls.py.
CSRF_FAILURE_VIEW = "config.error_handlers.csrf_failure"

# The RSVP form's templates live with the form in wedding/rsvp/ (AD-7, the
# Structural Seed), which is a package and not an app, so its folder is listed
# here; app templates are found through APP_DIRS (Story 2.1).
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "wedding" / "rsvp" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Database: the local SQLite file unless DATABASE_URL names PostgreSQL, which is
# what the hosted site uses (AD-5). Through the ORM only. The SQLite options give
# short IMMEDIATE transactions and WAL; requests are deliberately not wrapped in
# transactions (no ATOMIC_REQUESTS).

DATABASES = {"default": read_database(os.environ, sqlite_path=BASE_DIR / "db.sqlite3")}

CACHES = {
    "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"},
    # Story 6.6: the login and unknown-link limiter. `wedding.services.rate_limits`
    # refuses new rows before the live ones pass MAX_ENTRIES, so the cull only ever
    # removes expired rows. 50 000 rows is a few MB of SQLite.
    "rate_limits": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "wedding_rate_limits",
        "OPTIONS": {"MAX_ENTRIES": 50_000, "CULL_FREQUENCY": 4},
    },
}


# Users: the couple and helpers log in; guests never do (AD-10).

AUTH_USER_MODEL = "wedding.User"

# Story 3.1 (FR-46, NFR-4, AD-10, AD-13): the login page, and where a login leads
# when no `next` is given.
LOGIN_URL = "dashboard:login"
LOGIN_REDIRECT_URL = "dashboard:home"

# The couple's session lasts 20 hours since the last request (every request
# renews it), and its cookie is sent only under `/admin/`, so a guest request
# never carries it. A guest request creates no session row: Django saves a
# session only when it holds data (AD-13, AD-10).
SESSION_COOKIE_AGE = 20 * 60 * 60
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_PATH = "/admin/"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Language and time: Norwegian bokmål, stored in UTC and shown in Oslo time
# (NFR-6, AD-11).

LANGUAGE_CODE = "nb"
TIME_ZONE = "Europe/Oslo"
USE_I18N = True
USE_TZ = True


# Static files: self-hosted and served by WhiteNoise (AD-15).

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]


# Email is never sent; the console backend keeps anything Django tries to send
# on the machine.

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}


# Logging: Django's defaults, written out so every handler masks link codes
# (Story 1.4c, FR-4, NFR-4, AD-15). `MaskLinkCodes` comes first on every
# handler, so a record is masked before any other filter can reject it and pass
# it on unmasked; it turns «Not Found: /<code>/» into «Not Found: /[code]/».
# `errors` writes WARNING and above whatever DEBUG is, and sits on the root
# logger, so loggers outside `django` never fall through to Python's unmasked
# last-resort handler. With DEBUG on, `console` adds Django's INFO lines. No
# `mail_admins` handler: mail is never sent, and its body would carry the
# whole request.

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "filters": {
        "mask_link_codes": {"()": "config.logging_filters.MaskLinkCodes"},
        "require_debug_true": {"()": "django.utils.log.RequireDebugTrue"},
        "below_warning": {"()": "config.logging_filters.BelowWarning"},
        "log_budget": {"()": "config.logging_filters.LogBudget"},
    },
    "formatters": {
        "django.server": {
            "()": "django.utils.log.ServerFormatter",
            "format": "[{server_time}] {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "level": "INFO",
            "filters": ["mask_link_codes", "require_debug_true", "below_warning"],
            "class": "logging.StreamHandler",
        },
        "errors": {
            "level": "WARNING",
            "filters": ["mask_link_codes", "log_budget"],
            "class": "logging.StreamHandler",
        },
        "django.server": {
            "level": "INFO",
            "filters": ["mask_link_codes"],
            "class": "logging.StreamHandler",
            "formatter": "django.server",
        },
    },
    "root": {"handlers": ["errors"], "level": "WARNING"},
    "loggers": {
        "django": {"handlers": ["console"], "level": "INFO"},
        "django.server": {"handlers": ["django.server"], "level": "INFO", "propagate": False},
    },
}
