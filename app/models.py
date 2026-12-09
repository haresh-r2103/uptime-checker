"""Request and response schemas for the uptime checker API."""

from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class CheckRequest(BaseModel):
    """A URL submitted by the user. `HttpUrl` rejects anything that is not http(s)."""

    url: HttpUrl = Field(description="The URL to check, e.g. https://example.com")


class CheckResult(BaseModel):
    """The recorded outcome of a single check."""

    id: int = Field(default=0, description="Sequence number assigned when stored")
    url: str = Field(description="The URL as submitted")
    final_url: str = Field(description="URL actually reached, after any redirects")
    up: bool = Field(description="True when the target answered with a 2xx or 3xx status")
    status_code: int = Field(description="HTTP status returned by the target")
    reason: str = Field(description="HTTP reason phrase, e.g. 'OK' or 'Not Found'")
    latency_ms: float = Field(description="Round-trip time to the target, milliseconds")
    content_type: str | None = Field(default=None, description="Content-Type header")
    content_length: int | None = Field(default=None, description="Content-Length header")
    title: str | None = Field(default=None, description="Page <title>, for HTML responses")
    redirected: bool = Field(description="True when the request followed a redirect")
    checked_at: datetime = Field(description="UTC timestamp of the check")


class ApiError(BaseModel):
    """Error envelope returned for every non-2xx API response."""

    code: str = Field(description="Stable machine-readable error code")
    message: str = Field(description="Human-readable explanation")


class ApiErrorResponse(BaseModel):
    """Top-level error body: `{"error": {"code": ..., "message": ...}}`."""

    error: ApiError


class CheckHistory(BaseModel):
    """History response: the stored checks plus how many are held in total."""

    total: int = Field(description="Number of checks currently in the history")
    checks: list[CheckResult] = Field(description="Checks, newest first")
