"""Hardened downloads of official data (plan §4 "fetch hardening"): HTTPS only, a host allowlist, a timeout and a
byte cap. Used by `manage.py backtest --fetch` and the Bund/curve refresh (products.refresh). Responses are parsed
as CSV, HTML text or XLSX, never executed.
"""
import urllib.request
from urllib.parse import urlparse

ALLOWED_HOSTS = {
    "api.statistiken.bundesbank.de",  # Bundesbank SDMX API (yield curve, backtest series)
    "www.bundesbank.de",  # reference prices and yields of listed Federal securities (XLSX)
    "data-api.ecb.europa.eu",  # ECB Data Portal (€STR, MFI interest rates)
    "www.deutsche-finanzagentur.de",  # list of outstanding Federal securities (XLSX)
}
TIMEOUT = 20  # seconds per request
MAX_BYTES = 5_000_000
USER_AGENT = "Zinstreppe/1.0 (university project; official data refresh)"


class FetchError(Exception):
    """A download that was refused or failed (shown as a message; nothing is changed)."""


def check_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise FetchError(f"Refusing to fetch {url}: only HTTPS to {', '.join(sorted(ALLOWED_HOSTS))}")
    return parsed


def fetch_bytes(url, max_bytes=MAX_BYTES):
    check_url(url)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:  # noqa: S310 (allowlisted https host)
            final = response.geturl()
            data = response.read(max_bytes + 1)
    except OSError as exc:  # URLError, HTTPError, timeouts
        raise FetchError(f"Download failed ({urlparse(url).hostname}): {exc}") from exc
    check_url(final)  # a redirect must stay on an allowed host
    if len(data) > max_bytes:
        raise FetchError(f"Response too large (> {max_bytes:,} bytes): {url}")
    return data


def fetch(url, max_bytes=MAX_BYTES):
    """Text (UTF-8, BOM removed)."""
    return fetch_bytes(url, max_bytes).decode("utf-8-sig")
