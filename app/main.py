"""Uptime Checker — application entrypoint.

Module 3: checks are recorded in the in-memory store and exposed as history.
"""

from pathlib import Path

from fastapi import FastAPI, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import store
from app.checker import TargetUnreachable, run_check
from app.models import ApiErrorResponse, CheckHistory, CheckRequest, CheckResult

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(
    title="Uptime Checker",
    description="Submit a URL, see whether it responds, and review the check history.",
    version="0.3.0",
)


def error_response(code: str, message: str, http_status: int) -> JSONResponse:
    """Build the API's one and only error shape."""
    return JSONResponse(
        status_code=http_status,
        content={"error": {"code": code, "message": message}},
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Return rejected input in the same envelope as every other error.

    The offending field decides the error code, so a caller can tell a bad URL
    apart from a bad `limit` without parsing prose.
    """
    first = exc.errors()[0]
    detail = first.get("msg", "The request is not valid.")
    if "limit" in first.get("loc", ()):
        code, message = "invalid_limit", (
            f"The limit must be between 1 and {store.MAX_HISTORY}: {detail}"
        )
    else:
        code, message = "invalid_url", f"The submitted URL is not valid: {detail}"
    return error_response(code, message, status.HTTP_422_UNPROCESSABLE_CONTENT)


@app.post(
    "/api/checks",
    response_model=CheckResult,
    status_code=status.HTTP_201_CREATED,
    responses={
        422: {"model": ApiErrorResponse, "description": "The submitted URL is not valid"},
        502: {"model": ApiErrorResponse, "description": "The target could not be reached"},
    },
    tags=["checks"],
)
async def create_check(payload: CheckRequest) -> CheckResult:
    """Check whether a URL is responding and return what it served.

    A target that answers with an error status is still a successful check:
    the response carries `up: false` alongside its real status code.
    An unreachable target is surfaced as 502 by `handle_unreachable`.
    """
    result = await run_check(str(payload.url))
    return await store.add(result)


@app.get(
    "/api/checks",
    response_model=CheckHistory,
    responses={
        422: {"model": ApiErrorResponse, "description": "The limit is out of range"},
    },
    tags=["checks"],
)
async def list_checks(
    limit: int = Query(
        default=50,
        ge=1,
        le=store.MAX_HISTORY,
        description="How many checks to return, newest first",
    ),
) -> CheckHistory:
    """Return the history of checks that have been run, newest first."""
    return CheckHistory(total=await store.count(), checks=await store.recent(limit))


@app.exception_handler(TargetUnreachable)
async def handle_unreachable(_: Request, exc: TargetUnreachable) -> JSONResponse:
    """Map a target that never answered onto 502 Bad Gateway."""
    return error_response("unreachable", str(exc), status.HTTP_502_BAD_GATEWAY)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Liveness probe used by Render and by the frontend to confirm the API is up."""
    return {"status": "ok", "service": "uptime-checker", "version": app.version}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    """Serve the single-page frontend."""
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
