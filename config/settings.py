
<<<<<<< HEAD
"""
Django settings - PostgreSQL (Neon) only, deployable on Vercel.

Local development:
    Uses values from .env

Production:
    Uses Vercel Environment Variables
"""

import os
from pathlib import Path
from urllib.parse import urlparse

import dj_database_url
from decouple import AutoConfig
from dotenv import load_dotenv


# ----------------------------------------------------------------
# BASE DIRECTORY AND ENVIRONMENT
# ----------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

config = AutoConfig(search_path=BASE_DIR)

ON_VERCEL = os.environ.get("VERCEL") == "1"


def env(*names, default=""):
    """Read environment variables or local .env values."""

    for name in names:
        value = os.environ.get(name)
        if value not in (None, ""):
            return value

    for name in names:
        value = config(name, default=None)
        if value not in (None, ""):
            return value

    return default


def flag(value):
    return str(value).strip().lower() in (
        "1", "true", "yes", "on"
    )


def csv(value):
    return [
        item.strip()
        for item in str(value).split(",")
        if item.strip()
    ]


# ----------------------------------------------------------------
# CORE / SECURITY
# ----------------------------------------------------------------

DEBUG = flag(
    env(
        "DJANGO_DEBUG",
        "DEBUG",
        default="0" if ON_VERCEL else "1"
    )
)

SECRET_KEY = env("DJANGO_SECRET_KEY", "SECRET_KEY")

if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = (
            "django-insecure-local-development-only-change-before-deploy"
        )
    else:
        raise ValueError(
            "DJANGO_SECRET_KEY is missing. "
            "Add it to environment variables."
        )


ALLOWED_HOSTS = csv(
    env(
        "DJANGO_ALLOWED_HOSTS",
        "ALLOWED_HOSTS",
        default="localhost,127.0.0.1,.vercel.app"
    )
)

CSRF_TRUSTED_ORIGINS = csv(
    env("DJANGO_CSRF_TRUSTED_ORIGINS", default="")
)


# Vercel domain configuration

if ON_VERCEL:

    if ".vercel.app" not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(".vercel.app")

    for variable in (
        "VERCEL_URL",
        "VERCEL_BRANCH_URL",
        "VERCEL_PROJECT_PRODUCTION_URL"
    ):

        host = os.environ.get(variable, "").strip()

        if host:
            origin = f"https://{host}"

            if origin not in CSRF_TRUSTED_ORIGINS:
                CSRF_TRUSTED_ORIGINS.append(origin)

    for host in ALLOWED_HOSTS:

        if (
            host
            and not host.startswith(".")
            and host not in ("localhost", "127.0.0.1")
        ):

            origin = f"https://{host}"

            if origin not in CSRF_TRUSTED_ORIGINS:
                CSRF_TRUSTED_ORIGINS.append(origin)


# HTTPS security

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https"
)

SECURE_SSL_REDIRECT = not DEBUG

SESSION_COOKIE_SECURE = not DEBUG

CSRF_COOKIE_SECURE = not DEBUG

SECURE_HSTS_SECONDS = (
    31536000 if not DEBUG else 0
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG


# ----------------------------------------------------------------
# APPLICATIONS
# ----------------------------------------------------------------

INSTALLED_APPS = [

    "django.contrib.auth",

    "django.contrib.contenttypes",

    "django.contrib.sessions",

    "django.contrib.messages",

    "django.contrib.staticfiles",

    "portfolio",

    "analytics",

    "dashboard",
]


# ----------------------------------------------------------------
# MIDDLEWARE
# ----------------------------------------------------------------

MIDDLEWARE = [

    "django.middleware.security.SecurityMiddleware",

    "whitenoise.middleware.WhiteNoiseMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",

    "django.middleware.common.CommonMiddleware",

    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",

    "analytics.middleware.VisitorTrackingMiddleware",
]


# ----------------------------------------------------------------
# URL AND WSGI
# ----------------------------------------------------------------

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"


# ----------------------------------------------------------------
# TEMPLATES
# ----------------------------------------------------------------

TEMPLATES = [

    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [],

        "APP_DIRS": True,

        "OPTIONS": {

            "context_processors": [

                "django.template.context_processors.debug",

                "django.template.context_processors.request",

                "django.contrib.auth.context_processors.auth",

                "django.contrib.messages.context_processors.messages",

                "portfolio.context_processors.site",

            ],

        },

    },

]


# ----------------------------------------------------------------
# DATABASE - NEON POSTGRESQL ONLY
# ----------------------------------------------------------------

DATABASE_URL = env("DATABASE_URL")

if not DATABASE_URL:

    raise ValueError(
        "DATABASE_URL is missing. "
        "Add your Neon PostgreSQL connection string."
    )


_db_host = (
    urlparse(DATABASE_URL).hostname or ""
).lower()


_ssl_default = (
    "0"
    if _db_host in ("localhost", "127.0.0.1", "::1")
    else "1"
)

_ssl_require = flag(
    os.environ.get("DB_SSL_REQUIRE", _ssl_default)
)


DATABASES = {

    "default": dj_database_url.parse(

        DATABASE_URL,

        conn_max_age=60,

        ssl_require=_ssl_require

    )

}


if "postgres" not in DATABASES["default"]["ENGINE"]:

    raise ValueError(
        "DATABASE_URL must be a PostgreSQL connection string. "
        "Only PostgreSQL is supported."
    )


DATABASES["default"]["CONN_HEALTH_CHECKS"] = True

DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True

DATABASES["default"].setdefault(
    "OPTIONS", {}
)["prepare_threshold"] = None


# ----------------------------------------------------------------
# CACHE - POSTGRESQL
# ----------------------------------------------------------------

CACHES = {

    "default": {

        "BACKEND": "django.core.cache.backends.db.DatabaseCache",

        "LOCATION": "django_cache",

    }

}


# ----------------------------------------------------------------
# INTERNATIONALIZATION
# ----------------------------------------------------------------

LANGUAGE_CODE = "en-us"

TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = True


# ----------------------------------------------------------------
# STATIC FILES
# ----------------------------------------------------------------

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "public" / "static"

WHITENOISE_USE_FINDERS = True

WHITENOISE_MAX_AGE = (
    0 if DEBUG else 3600
)


# ----------------------------------------------------------------
# MEDIA FILES - POSTGRESQL STORAGE
# ----------------------------------------------------------------

MEDIA_URL = "/db-media/"

STORAGES = {

    "default": {

        "BACKEND": "portfolio.storage.PostgreSQLFileStorage"

    },

    "staticfiles": {

        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"

    }

}


# ----------------------------------------------------------------
# DEFAULT PRIMARY KEY
# ----------------------------------------------------------------

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ----------------------------------------------------------------
# DASHBOARD / AUTHENTICATION
# ----------------------------------------------------------------

LOGIN_URL = "dashboard:login"

LOGIN_REDIRECT_URL = "dashboard:home"

LOGOUT_REDIRECT_URL = "dashboard:login"


SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SAMESITE = "Lax"


# ----------------------------------------------------------------
# FILE UPLOAD LIMITS
# ----------------------------------------------------------------

DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024


# ----------------------------------------------------------------
# EMAIL CONFIGURATION
# ----------------------------------------------------------------

EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
)

EMAIL_HOST = os.environ.get("EMAIL_HOST", "")

EMAIL_PORT = int(
    os.environ.get("EMAIL_PORT", "587") or 587
)

EMAIL_HOST_USER = os.environ.get(
    "EMAIL_HOST_USER", ""
)

EMAIL_HOST_PASSWORD = os.environ.get(
    "EMAIL_HOST_PASSWORD", ""
)

EMAIL_USE_TLS = flag(
    os.environ.get("EMAIL_USE_TLS", "1")
)

EMAIL_USE_SSL = flag(
    os.environ.get("EMAIL_USE_SSL", "0")
)

if EMAIL_USE_SSL:

    EMAIL_USE_TLS = False


EMAIL_TIMEOUT = 15

DEFAULT_FROM_EMAIL = os.environ.get(
    "DEFAULT_FROM_EMAIL",
    EMAIL_HOST_USER
)

EMAIL_CONFIGURED = bool(
    EMAIL_HOST and DEFAULT_FROM_EMAIL
)


# ----------------------------------------------------------------
# ANALYTICS
# ----------------------------------------------------------------

ANALYTICS_ENABLED = flag(
    os.environ.get("ANALYTICS_ENABLED", "1")
)
=======
import os
from pathlib import Path
import dj_database_url
from urllib.parse import urlparse
from decouple import AutoConfig
SECURE_SSL_REDIRECT = False
BASE_DIR = Path(__file__).resolve().parent.parent
from dotenv import load_dotenv
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
# Load .env from project root
config = AutoConfig(search_path=BASE_DIR)



# Environment
ON_VERCEL = os.environ.get("VERCEL") == "1"

# Security settings
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or config(
    "SECRET_KEY",
    default="django-insecure-local-development-only-change-before-deploy"
)

if ON_VERCEL and not os.environ.get("DJANGO_SECRET_KEY"):
    raise ValueError("DJANGO_SECRET_KEY missing in Vercel")

DEBUG = os.environ.get(
    "DJANGO_DEBUG",
    "0" if ON_VERCEL else str(config("DEBUG", default=True))
).strip().lower() in ("1", "true", "yes", "on")

# Allowed Hosts
_allowed_hosts = os.environ.get(
    "DJANGO_ALLOWED_HOSTS",
    config("ALLOWED_HOSTS", default="localhost,127.0.0.1,.vercel.app")
)

ALLOWED_HOSTS = [
    host.strip()
    for host in _allowed_hosts.split(",")
    if host.strip()
]

# HTTPS and security
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG

# CSRF trusted origins
_csrf_origins = os.environ.get(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    ""
)

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in _csrf_origins.split(",")
    if origin.strip()
]

# Installed Apps
INSTALLED_APPS = [
    'django.contrib.admin',
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "portfolio",
    "analytics",
    "dashboard",
]

# Middleware
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "analytics.middleware.VisitorTrackingMiddleware",
]

ROOT_URLCONF = "config.urls"

# Templates
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "portfolio.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Neon PostgreSQL ONLY
DATABASE_URL = os.environ.get("DATABASE_URL") or config(
    "DATABASE_URL",
    default=""
)

if not DATABASE_URL:
   raise ValueError(
    "DATABASE_URL is missing. Configure your Neon PostgreSQL connection."
)

# SSL is required for remote databases (Neon). It is only relaxed for a PostgreSQL
# server running on this machine, or when DB_SSL_REQUIRE=0 is set explicitly.
_db_host = (urlparse(DATABASE_URL).hostname or "").lower()
_ssl_default = "0" if _db_host in ("localhost", "127.0.0.1", "::1") else "1"
_ssl_require = os.environ.get("DB_SSL_REQUIRE", _ssl_default).strip().lower() in ("1", "true", "yes", "on")

DATABASES = {
    "default": dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=0,
        ssl_require=_ssl_require,
    )
}

if "postgres" not in DATABASES["default"]["ENGINE"]:
    raise ValueError("DATABASE_URL must be a PostgreSQL connection string. No other database is supported.")

DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True

# Language and timezone
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"

USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# Uploaded images and documents are stored as binary data in Neon PostgreSQL.
MEDIA_URL = "/db-media/"

STORAGES = {
    "default": {
        "BACKEND": "portfolio.storage.PostgreSQLFileStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------- Dashboard / auth
LOGIN_URL = "dashboard:login"
LOGIN_REDIRECT_URL = "dashboard:home"
LOGOUT_REDIRECT_URL = "dashboard:login"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
DATA_UPLOAD_MAX_MEMORY_SIZE = 12 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 12 * 1024 * 1024

# ---------------------------------------------------------------- E-mail (replies to contact messages)
# Nothing is hardcoded: set these environment variables to enable sending.
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "1").strip().lower() in ("1", "true", "yes", "on")
EMAIL_USE_SSL = os.environ.get("EMAIL_USE_SSL", "0").strip().lower() in ("1", "true", "yes", "on")
if EMAIL_USE_SSL:
    EMAIL_USE_TLS = False
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER)
EMAIL_CONFIGURED = bool(EMAIL_HOST and DEFAULT_FROM_EMAIL)

# ---------------------------------------------------------------- Analytics
ANALYTICS_ENABLED = os.environ.get("ANALYTICS_ENABLED", "1").strip().lower() in ("1", "true", "yes", "on")
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
