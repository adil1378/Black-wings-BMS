from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import json

from app.core.config import get_settings
from app.routers.v1.ai import router as ai_router
from app.routers.v1.ai_assets import router as ai_assets_router
from app.routers.v1.catalog import router as catalog_router
from app.routers.v1.client_hub import router as client_hub_router
from app.routers.v1.context import router as context_router
from app.routers.v1.crm import router as crm_router
from app.routers.v1.documents import router as documents_router
from app.routers.v1.money import router as money_router
from app.routers.v1.settings import router as settings_router
from app.routers.v1.staff import router as staff_router

LOCAL_FRONTEND_ORIGIN_REGEX = r"^http://(?:localhost|127\.0\.0\.1):300[0-3]$"


def parse_frontend_origins(value: str) -> list[str]:
    """Parse comma-separated or JSON-array frontend origins."""

    raw_value = value.strip()
    if not raw_value:
        return []

    origins: list[str]
    if raw_value.startswith("["):
        try:
            parsed_value = json.loads(raw_value)
        except json.JSONDecodeError:
            origins = raw_value.split(",")
        else:
            origins = (
                parsed_value
                if isinstance(parsed_value, list)
                and all(isinstance(origin, str) for origin in parsed_value)
                else []
            )
    else:
        origins = raw_value.split(",")

    normalized_origins: list[str] = []
    for origin in origins:
        normalized_origin = origin.strip().rstrip("/")
        if normalized_origin and normalized_origin not in normalized_origins:
            normalized_origins.append(normalized_origin)
    return normalized_origins


def get_allowed_frontend_origins() -> list[str]:
    """Return explicitly configured deployment frontend origins."""

    settings = get_settings()
    return parse_frontend_origins(settings.frontend_origins)


def get_local_frontend_origin_regex() -> str | None:
    """Allow known Next.js development ports only in local mode."""

    return LOCAL_FRONTEND_ORIGIN_REGEX if get_settings().is_local else None

app = FastAPI(
    title="Black Wings API",
    version="0.1.0",
    description="Backend foundation shell for Black Wings.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_frontend_origins(),
    allow_origin_regex=get_local_frontend_origin_regex(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Accept", "Authorization", "Content-Type", "X-Workspace-Id"],
)

app.include_router(context_router)
app.include_router(ai_router)
app.include_router(ai_assets_router)
app.include_router(crm_router)
app.include_router(catalog_router)
app.include_router(client_hub_router)
app.include_router(documents_router)
app.include_router(money_router)
app.include_router(settings_router)
app.include_router(staff_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Return a minimal non-business health response."""
    return {"status": "ok", "phase": "1-core-foundation"}
