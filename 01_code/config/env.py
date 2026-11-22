"""Minimal .env handling (KEY=VALUE lines) and the DATABASE_URL parser of the hosted demo.

Only SECRET_KEY lives in .env; API keys never do."""
import secrets
from pathlib import Path


def load_env(path: Path) -> dict[str, str]:
    values = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip("'\"")
    return values


def ensure_env(path: Path) -> dict[str, str]:
    """Load .env and create a random SECRET_KEY on first run."""
    values = load_env(path)
    if not values.get("SECRET_KEY"):
        values["SECRET_KEY"] = secrets.token_urlsafe(50)
        with path.open("a", encoding="utf-8") as f:
            f.write(f"SECRET_KEY={values['SECRET_KEY']}\n")
    return values


def database_from_url(url: str) -> dict:
    """Django DATABASES entry from a Postgres URL (postgresql://user:password@host:port/name?sslmode=require).

    Query parameters (sslmode, channel_binding, ...) are passed to the driver. TLS is required unless the URL
    says otherwise. Each request opens its own connection (serverless functions), checked before reuse.
    """
    from urllib.parse import parse_qsl, unquote, urlsplit

    parts = urlsplit(url)
    if parts.scheme not in ("postgres", "postgresql"):
        raise ValueError("DATABASE_URL must start with postgresql://")
    options = dict(parse_qsl(parts.query))
    options.setdefault("sslmode", "require")
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(parts.path.lstrip("/")),
        "USER": unquote(parts.username or ""),
        "PASSWORD": unquote(parts.password or ""),
        "HOST": parts.hostname or "",
        "PORT": str(parts.port or 5432),
        "OPTIONS": options,
        "CONN_MAX_AGE": 0,
        "CONN_HEALTH_CHECKS": True,
        # Neon's pooled endpoint (PgBouncer, transaction mode) doesn't support server-side cursors.
        "DISABLE_SERVER_SIDE_CURSORS": True,
    }
