"""Uptime Checker — application entrypoint.

Module 2: adds the check endpoint and a single error envelope for the whole API.
"""

from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.checker import TargetUnreachable, run_check
from app.models import ApiErrorResponse, CheckRequest, CheckResult

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(
    title="Uptime Checker",
    description="Submit a URL, see whether it responds, and review the check history.",
    version="0.2.0",
)


def error_response(code: str, message: str, http_status: int) -> JSONResponse:
    """Build the API's one and only error shape."""
    return JSONResponse(
        status_code=http_status,
        content={"error": {"code": code, "message": message}},
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Return rejected input in the same envelope as every other error."""
    detail = exc.errors()[0].get("msg", "Request body is not valid.")
    return error_response(
        "invalid_url",
        f"The submitted URL is not valid: {detail}",
        status.HTTP_422_UNPROCESSABLE_CONTENT,
    )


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
    return await run_check(str(payload.url))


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
