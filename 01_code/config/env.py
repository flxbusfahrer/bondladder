"""Minimal .env handling (KEY=VALUE lines). Only SECRET_KEY lives here; API keys never do."""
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
