"""URL validation, SSRF protection, in-memory rate limiting."""

import ipaddress
import socket
import time
from collections import defaultdict
from typing import Any
from urllib.parse import urlparse

from fastapi import Request

from .config import settings


# ---------------------------------------------------------------------
# URL validation
# ---------------------------------------------------------------------

def validate_url(url: str) -> tuple[bool, str]:
    """Shape validation: scheme, host, credentials."""
    if not url or len(url) > settings.max_url_length:
        return False, "URL is empty or too long"

    try:
        parsed = urlparse(url)
    except Exception:
        return False, "URL is malformed"

    if parsed.scheme.lower() not in ("http", "https"):
        return False, "Only http and https schemes are allowed"

    if parsed.username or parsed.password:
        return False, "URL credentials are not allowed"

    if not parsed.netloc or not parsed.hostname:
        return False, "URL must have a host"

    return True, ""


def _is_private_ip(ip: Any) -> bool:
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def is_public_host(host: str) -> tuple[bool, str]:
    """Reject loopback, private, and reserved addresses (SSRF guard)."""
    host_lower = host.lower().strip("[]")
    if host_lower in ("localhost", "localhost.localdomain"):
        return False, "Localhost is not allowed"

    # IP literal?
    try:
        ip = ipaddress.ip_address(host_lower)
        if _is_private_ip(ip):
            return False, f"Private / reserved IP: {ip}"
        return True, ""
    except ValueError:
        pass

    # Resolve hostname
    try:
        infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except socket.gaierror:
        return False, "Cannot resolve host"
    except OSError:
        return False, "Cannot resolve host"

    if not infos:
        return False, "Cannot resolve host"

    for info in infos:
        ip_str = info[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            continue
        if _is_private_ip(ip):
            return False, f"Host resolves to a non-public address: {ip}"

    return True, ""


def is_safe_external_url(url: str) -> tuple[bool, str]:
    """Full validation incl. SSRF check — call before any outbound HTTP."""
    ok, msg = validate_url(url)
    if not ok:
        return False, msg
    parsed = urlparse(url)
    return is_public_host(parsed.hostname or "")


# ---------------------------------------------------------------------
# Rate limiting (in-memory, per-process)
# ---------------------------------------------------------------------

class RateLimiter:
    def __init__(self, limit: int, window: int = 60) -> None:
        self.limit = limit
        self.window = window
        self._buckets: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str) -> bool:
        now = time.time()
        bucket = self._buckets[key]
        bucket[:] = [t for t in bucket if now - t < self.window]
        if len(bucket) >= self.limit:
            return False
        bucket.append(now)
        return True

    def reset(self) -> None:
        self._buckets.clear()


_single_limiter: RateLimiter | None = None
_bulk_limiter: RateLimiter | None = None


def get_single_limiter() -> RateLimiter:
    global _single_limiter
    if _single_limiter is None:
        _single_limiter = RateLimiter(settings.rate_limit_per_minute)
    return _single_limiter


def get_bulk_limiter() -> RateLimiter:
    global _bulk_limiter
    if _bulk_limiter is None:
        _bulk_limiter = RateLimiter(settings.bulk_rate_limit_per_minute)
    return _bulk_limiter


def reset_rate_limiters() -> None:
    global _single_limiter, _bulk_limiter
    _single_limiter = None
    _bulk_limiter = None


def client_key(request: Request, api_key_id: int | None = None) -> str:
    if api_key_id is not None:
        return f"key:{api_key_id}"
    host = request.client.host if request.client else "unknown"
    return f"ip:{host}"
