"""Read settings from environment variables, with safe local defaults (AD-14, NFR-8).

Everything here is a plain function of its arguments, so each case of the
production guard is an ordinary unit test. `config/settings.py` collects the
values and raises; these helpers only parse and judge them. Messages are in
Norwegian because they are what a person sees when the app refuses to start.
"""

from collections.abc import Mapping
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlsplit

from django.core.exceptions import ImproperlyConfigured

APP_ENVS = ("local", "production")
DEFAULT_APP_ENV = "local"

# Safe only on a developer's own machine; production refuses to start with it.
LOCAL_SECRET_KEY = "django-insecure-local-only-never-use-in-production"
LOCAL_ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]

_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off"}


def _read(environ: Mapping[str, str], name: str) -> str | None:
    """Return the variable's value, treating unset, empty and blank alike as None."""
    value = environ.get(name)
    if value is None or not value.strip():
        return None
    return value


def validate_app_env(value: str | None) -> str:
    """Return the app environment, refusing anything outside the allow list (AD-14).

    Unset or empty means `local`, so the examiner needs no `.env` (NFR-8). Any
    other value must match exactly: `prod` or `Production` on a server must never
    fall back to local defaults with DEBUG on.
    """
    if value is None or not value.strip():
        return DEFAULT_APP_ENV
    if value not in APP_ENVS:
        allowed = " eller ".join(f"«{env}»" for env in APP_ENVS)
        raise ImproperlyConfigured(f"APP_ENV er «{value}», men må være {allowed}.")
    return value


def read_bool(environ: Mapping[str, str], name: str, *, default: bool) -> bool:
    """Read a true/false variable such as DEBUG; unset or empty gives `default`."""
    value = _read(environ, name)
    if value is None:
        return default
    normalised = value.strip().lower()
    if normalised in _TRUE:
        return True
    if normalised in _FALSE:
        return False
    raise ImproperlyConfigured(f"{name} er «{value}», men må være «true» eller «false».")


def read_str(environ: Mapping[str, str], name: str, *, default: str) -> str:
    """Read a text variable such as SECRET_KEY; unset or empty gives `default`."""
    value = _read(environ, name)
    return default if value is None else value


def read_list(environ: Mapping[str, str], name: str, *, default: list[str]) -> list[str]:
    """Read a comma-separated variable such as ALLOWED_HOSTS; unset or empty gives `default`."""
    value = _read(environ, name)
    if value is None:
        return list(default)
    return [item.strip() for item in value.split(",") if item.strip()]


def read_database(environ: Mapping[str, str], *, sqlite_path: Path) -> dict:
    """Build Django's default database from DATABASE_URL (AD-5, AD-14).

    Unset or empty means the local SQLite file, so the examiner needs no setup.
    A `postgres://` or `postgresql://` address means PostgreSQL, which is what
    the hosted site uses. Anything else is refused. The message never repeats
    the address, because it contains the password.
    """
    url = _read(environ, "DATABASE_URL")
    if url is None:
        return {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": sqlite_path,
            "OPTIONS": {
                "timeout": 20,
                "init_command": "PRAGMA journal_mode=WAL;",
                "transaction_mode": "IMMEDIATE",
            },
        }
    parts = urlsplit(url.strip())
    name = parts.path.lstrip("/")
    if parts.scheme not in ("postgres", "postgresql") or not parts.hostname or not name:
        raise ImproperlyConfigured(
            "DATABASE_URL må ha formen postgresql://bruker:passord@vert/database."
        )
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": name,
        "USER": unquote(parts.username or ""),
        "PASSWORD": unquote(parts.password or ""),
        "HOST": parts.hostname,
        "PORT": str(parts.port or ""),
        "OPTIONS": dict(parse_qsl(parts.query)),
        # Neon's pooled address shares connections between requests, where a
        # server-side cursor would not survive.
        "DISABLE_SERVER_SIDE_CURSORS": True,
        # Speed story (2026-12-06): a warm function keeps its connection for a
        # minute instead of a new TLS handshake to Neon on every request. Neon
        # drops idle connections when it suspends, so each reuse is checked first.
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
    }


# Django's own rule for a strong key (`security.W009` in `check --deploy`).
MIN_SECRET_KEY_LENGTH = 50
MIN_SECRET_KEY_DISTINCT = 5
INSECURE_KEY_PREFIX = "django-insecure-"


def is_strong_secret_key(secret_key: str) -> bool:
    """Whether the key passes Django's `security.W009` rule (AD-14, NFR-4)."""
    return (
        len(secret_key) >= MIN_SECRET_KEY_LENGTH
        and len(set(secret_key)) >= MIN_SECRET_KEY_DISTINCT
        and not secret_key.startswith(INSECURE_KEY_PREFIX)
    )


def production_problems(debug: bool, secret_key: str, allowed_hosts: list[str]) -> list[str]:
    """List every reason the app must not start with `APP_ENV=production` (AD-14, NFR-4).

    An empty list means production settings are safe to start with. All problems
    are returned together so one restart is enough to see what to fix.
    """
    problems = []
    if debug:
        problems.append("DEBUG er slått på. Sett DEBUG=false.")
    if secret_key == LOCAL_SECRET_KEY or not is_strong_secret_key(secret_key):
        problems.append(
            "SECRET_KEY mangler, er den lokale standardnøkkelen eller er for svak. "
            f"Sett en tilfeldig nøkkel på minst {MIN_SECRET_KEY_LENGTH} tegn."
        )
    if not allowed_hosts:
        problems.append("ALLOWED_HOSTS er tom. Sett domenet nettsiden skal svare på.")
    elif any("*" in host for host in allowed_hosts):
        problems.append(
            "ALLOWED_HOSTS inneholder «*». Sett domenet nettsiden skal svare på, uten jokertegn."
        )
    return problems


def csrf_trusted_origins(allowed_hosts: list[str]) -> list[str]:
    """The HTTPS origins Django's CSRF check trusts, derived from ALLOWED_HOSTS (AD-14).

    Each host gives `https://host`; `.example.com` (Django's form for a domain and
    its subdomains) gives only `https://example.com`. No wildcard origin: a form
    posted to the host it came from already passes Django's same-origin check, and
    `.vercel.app` must never make every other Vercel site trusted. Deriving them
    means the host needs no extra variable.
    """
    return [f"https://{host.removeprefix('.')}" for host in allowed_hosts]


def refusal_message(problems: list[str]) -> str:
    """Join the production problems into the one message shown when startup is refused."""
    lines = "\n".join(f"- {problem}" for problem in problems)
    return f"Appen starter ikke med APP_ENV=production:\n{lines}"
