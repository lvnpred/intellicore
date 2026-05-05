from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.configs.log_config import configure_logging
from app.constants.settings import settings
from app.errors.error import InvalidPayloadError, NotFoundError, ServiceError
from app.modules import all_routers
from app.modules.core_dep import get_core


# ── Lifespan ────────────────────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    configure_logging(level=settings.LOG_LEVEL)
    logger.info("IntelliCore API starting  log_level={}", settings.LOG_LEVEL)
    get_core()  # warm up the IntelliCore singleton at startup
    logger.info("IntelliCore core initialised")
    yield
    logger.info("IntelliCore API shutting down")


# ── App ───────────────────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="IntelliCore API",
    description=(
        "JSON Intelligence Platform — structural diff, schema validation, "
        "schema evolution, structural coverage, and A2A agent card comparison."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ── Middleware ─────────────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global exception handlers ──────────────────────────────────────────────────────────────

@app.exception_handler(ServiceError)
def service_error_handler(_request: Request, exc: ServiceError) -> JSONResponse:
    logger.error("ServiceError: {}", exc.message)
    return JSONResponse(
        content={"detail": exc.message},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


@app.exception_handler(NotFoundError)
def not_found_handler(_request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(
        content={"detail": exc.message},
        status_code=status.HTTP_404_NOT_FOUND,
    )


@app.exception_handler(InvalidPayloadError)
def invalid_payload_handler(_request: Request, exc: InvalidPayloadError) -> JSONResponse:
    return JSONResponse(
        content={"detail": exc.message},
        status_code=status.HTTP_400_BAD_REQUEST,
    )

# ── Health ───────────────────────────────────────────────────────────────────────────────

@app.get(f"{settings.API_PREFIX}/health", tags=["Health"])
async def health() -> dict:
    return {"status": "ok"}

# ── Routers ───────────────────────────────────────────────────────────────────────────────

for _router in all_routers:
    app.include_router(_router, prefix=settings.API_PREFIX)
