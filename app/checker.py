"""Performs the actual HTTP check against a user-supplied URL."""

import re
import time
from datetime import datetime, timezone

import httpx

from app.models import CheckResult

TIMEOUT_SECONDS = 10.0
MAX_SNIFF_BYTES = 65536
USER_AGENT = "uptime-checker/0.2 (+https://github.com/uptime-checker)"

_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)


class TargetUnreachable(Exception):
    """Raised when the target could not be contacted at all (DNS, refused, timeout)."""


def _extract_title(markup: str) -> str | None:
    """Pull the <title> text out of an HTML fragment, collapsing whitespace."""
    match = _TITLE_RE.search(markup)
    if not match:
        return None
    title = re.sub(r"\s+", " ", match.group(1)).strip()
    return title or None


def _header_int(response: httpx.Response, name: str) -> int | None:
    """Read a header as an int, ignoring absent or malformed values."""
    raw = response.headers.get(name)
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


async def run_check(url: str) -> CheckResult:
    """Fetch `url` and return the outcome.

    Only the first `MAX_SNIFF_BYTES` (64 KB) of an HTML body are read, so a large page
    never gets buffered in full just to find its title.

    Raises:
        TargetUnreachable: the request never produced an HTTP response.
    """
    started = time.perf_counter()
    try:
        async with httpx.AsyncClient(
            timeout=TIMEOUT_SECONDS,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
        ) as client:
            async with client.stream("GET", url) as response:
                content_type = response.headers.get("content-type")
                title: str | None = None
                if content_type and "html" in content_type.lower():
                    chunks: list[bytes] = []
                    size = 0
                    async for chunk in response.aiter_bytes():
                        chunks.append(chunk)
                        size += len(chunk)
                        if size >= MAX_SNIFF_BYTES:
                            break
                    head = b"".join(chunks)[:MAX_SNIFF_BYTES]
                    title = _extract_title(head.decode("utf-8", errors="replace"))
                latency_ms = (time.perf_counter() - started) * 1000

                return CheckResult(
                    url=url,
                    final_url=str(response.url),
                    up=response.status_code < 400,
                    status_code=response.status_code,
                    reason=response.reason_phrase or "",
                    latency_ms=round(latency_ms, 1),
                    content_type=content_type,
                    content_length=_header_int(response, "content-length"),
                    title=title,
                    redirected=bool(response.history),
                    checked_at=datetime.now(timezone.utc),
                )
    except httpx.TimeoutException as exc:
        raise TargetUnreachable(
            f"The target did not respond within {TIMEOUT_SECONDS:.0f} seconds."
        ) from exc
    except httpx.ConnectError as exc:
        raise TargetUnreachable(
            "Could not connect to the target. The host may not exist, may be "
            "refusing connections, or may have an invalid TLS certificate."
        ) from exc
    except httpx.TooManyRedirects as exc:
        raise TargetUnreachable("The target redirected too many times.") from exc
    except httpx.HTTPError as exc:
        raise TargetUnreachable(
            f"Could not reach the target: {type(exc).__name__}."
        ) from exc
