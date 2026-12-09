"""In-memory history of checks.

A `deque` with `maxlen` is the fitting structure: O(1) appends and the oldest
entry is dropped automatically once the cap is reached, so a long-running
instance cannot grow without bound. No database, per the project's scope.

State lives for the lifetime of the process only: a restart or redeploy
clears the history.
"""

import asyncio
from collections import deque

from app.models import CheckResult

MAX_HISTORY = 200

_history: deque[CheckResult] = deque(maxlen=MAX_HISTORY)
_lock = asyncio.Lock()
_next_id = 1


async def add(result: CheckResult) -> CheckResult:
    """Assign the result an id, store it, and return it."""
    global _next_id
    async with _lock:
        result.id = _next_id
        _next_id += 1
        _history.append(result)
        return result


async def recent(limit: int) -> list[CheckResult]:
    """Return up to `limit` checks, newest first."""
    async with _lock:
        newest_first = list(reversed(_history))
    return newest_first[:limit]


async def count() -> int:
    """Number of checks currently held."""
    async with _lock:
        return len(_history)
