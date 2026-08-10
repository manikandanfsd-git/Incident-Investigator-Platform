"""FastAPI application entrypoint."""

import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.deps import get_http_client
from app.api.routes.communications import router as communications_router
from app.api.routes.health import router as health_router
from app.api.routes.investigate import router as investigate_router
from app.core.config import get_settings
from app.core.exceptions import (
    AIClientError,
    AITimeoutError,
    FileTooLargeError,
    IIPError,
    NoValidLogEntriesError,
    RateLimitExceededError,
    RequestTooLargeError,
    UnsupportedFileTypeError,
)
from app.core.logging_config import configure_logging
from app.schemas.api_models import ErrorResponse

configure_logging()
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await get_http_client().aclose()


app = FastAPI(
    title="Incident Investigator Platform",
    description="AI-powered production incident investigation using Claude Sonnet.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id_and_enforce_body_size(request: Request, call_next):
    """Combined into one middleware (rather than two separately-registered
    ones) so the body-size rejection can always rely on request_id already
    being set, without depending on Starlette's middleware ordering."""
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            declared_size = int(content_length)
        except ValueError:
            declared_size = None

        if declared_size is not None and declared_size > settings.max_request_body_size_bytes:
            exc = RequestTooLargeError(declared_size, settings.max_request_body_size_bytes)
            logger.warning("Rejected oversized request [%s]: %s", request_id, exc)
            response = JSONResponse(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                content=ErrorResponse(
                    error=type(exc).__name__,
                    detail=str(exc),
                    request_id=request_id,
                ).model_dump(by_alias=True),
            )
            response.headers["X-Request-ID"] = request_id
            return response

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


_DOCS_PATHS = {"/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"}


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    # Skip the strict CSP on FastAPI's own Swagger/ReDoc pages — they load
    # their JS/CSS from a CDN and would otherwise render blank. Every real
    # API response (everything else) is pure JSON and gets the strict policy.
    if request.url.path not in _DOCS_PATHS:
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    return response


_ERROR_STATUS_MAP: dict[type[Exception], int] = {
    UnsupportedFileTypeError: status.HTTP_400_BAD_REQUEST,
    FileTooLargeError: status.HTTP_413_CONTENT_TOO_LARGE,
    NoValidLogEntriesError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    RateLimitExceededError: status.HTTP_429_TOO_MANY_REQUESTS,
    AITimeoutError: status.HTTP_504_GATEWAY_TIMEOUT,
    AIClientError: status.HTTP_502_BAD_GATEWAY,
}


@app.exception_handler(IIPError)
async def handle_iip_error(request: Request, exc: IIPError) -> JSONResponse:
    status_code = status.HTTP_400_BAD_REQUEST
    for exc_type, mapped_status in _ERROR_STATUS_MAP.items():
        if isinstance(exc, exc_type):
            status_code = mapped_status
            break

    request_id = getattr(request.state, "request_id", None)
    logger.warning("Handled application error [%s]: %s", request_id, exc)
    return JSONResponse(
        status_code=status_code,
        content=ErrorResponse(
            error=type(exc).__name__,
            detail=str(exc),
            request_id=request_id,
        ).model_dump(by_alias=True),
    )


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None)
    logger.exception("Unhandled server error [%s]", request_id)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error="InternalServerError",
            detail="An unexpected error occurred while processing the request.",
            request_id=request_id,
        ).model_dump(by_alias=True),
    )


app.include_router(health_router, prefix="/api")
app.include_router(investigate_router, prefix="/api")
app.include_router(communications_router, prefix="/api")


if __name__ == "__main__":
    # `python -m app.main` (run from backend/) — the host/port this actually binds to
    # come from Settings (BACKEND_HOST/BACKEND_PORT), unlike `uvicorn app.main:app`
    # invoked directly, which has no way to see those and always falls back to 8000.
    import uvicorn

    uvicorn.run("app.main:app", host=settings.backend_host, port=settings.backend_port, reload=True)
