"""Settings and app preference routes."""

from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.dependencies.context import build_workspace_request_context
from app.routers.v1.context import get_workspace_id_header
from app.services.permissions import require_permission

router = APIRouter(prefix="/api/v1/settings", tags=["settings"])

LANGUAGES = {"english", "hinglish", "hindi", "urdu"}
THEMES = {"dark"}
DATE_FORMATS = {"dd_mmm_yyyy", "dd_mm_yyyy", "mm_dd_yyyy", "yyyy_mm_dd"}
DASHBOARD_VIEWS = {"overview", "modules", "reports"}


class UserPreferences(BaseModel):
    language: str = "english"
    theme: str = "dark"
    date_format: str = "dd_mmm_yyyy"
    default_dashboard_view: str = "overview"


class WorkspacePreferences(BaseModel):
    currency: str = "INR"


class PreferencesResponse(BaseModel):
    user: UserPreferences
    workspace: WorkspacePreferences


class UserPreferencesPatch(BaseModel):
    language: str | None = None
    theme: str | None = None
    date_format: str | None = None
    default_dashboard_view: str | None = None


class WorkspacePreferencesPatch(BaseModel):
    currency: str | None = None


class PreferencesPatchRequest(BaseModel):
    user: UserPreferencesPatch | None = None
    workspace: WorkspacePreferencesPatch | None = None


def _validate_choice(value: str | None, allowed: set[str], field_name: str) -> str | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    if normalized not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {field_name}.",
        )
    return normalized


def _validate_currency(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().upper()
    if len(normalized) != 3 or not normalized.isalpha():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid currency.",
        )
    return normalized


async def _ensure_user_preferences(
    connection: asyncpg.Connection,
    user_profile_id: UUID,
):
    return await connection.fetchrow(
        """
        insert into user_app_preferences (user_profile_id)
        values ($1)
        on conflict (user_profile_id) do update
        set user_profile_id = excluded.user_profile_id
        returning language, theme, date_format, default_dashboard_view
        """,
        user_profile_id,
    )


async def _ensure_workspace_preferences(
    connection: asyncpg.Connection,
    workspace_id: UUID,
):
    return await connection.fetchrow(
        """
        insert into workspace_app_preferences (workspace_id)
        values ($1)
        on conflict (workspace_id) do update
        set workspace_id = excluded.workspace_id
        returning currency
        """,
        workspace_id,
    )


def _preferences_response(user_row, workspace_row) -> PreferencesResponse:
    return PreferencesResponse(
        user=UserPreferences(
            language=user_row["language"],
            theme=user_row["theme"],
            date_format=user_row["date_format"],
            default_dashboard_view=user_row["default_dashboard_view"],
        ),
        workspace=WorkspacePreferences(currency=workspace_row["currency"]),
    )


@router.get("/preferences", response_model=PreferencesResponse)
async def get_preferences(
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> PreferencesResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()

    try:
        user_row = await _ensure_user_preferences(connection, context.user_profile.id)
        workspace_row = await _ensure_workspace_preferences(
            connection,
            context.workspace_membership.workspace_id,
        )
    except asyncpg.PostgresError as exc:
        raise errors.internal_safe_error() from exc

    return _preferences_response(user_row, workspace_row)


@router.patch("/preferences", response_model=PreferencesResponse)
async def update_preferences(
    payload: PreferencesPatchRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> PreferencesResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()

    workspace_preference_patch = payload.workspace
    currency = _validate_currency(
        workspace_preference_patch.currency if workspace_preference_patch else None,
    )
    if currency is not None:
        await require_permission(
            connection=connection,
            workspace_id=context.workspace_membership.workspace_id,
            user_profile_id=context.user_profile.id,
            key="settings",
            action="manage",
        )

    user_preference_patch = payload.user
    language = _validate_choice(
        user_preference_patch.language if user_preference_patch else None,
        LANGUAGES,
        "language",
    )
    theme = _validate_choice(
        user_preference_patch.theme if user_preference_patch else None,
        THEMES,
        "theme",
    )
    date_format = _validate_choice(
        user_preference_patch.date_format if user_preference_patch else None,
        DATE_FORMATS,
        "date format",
    )
    default_dashboard_view = _validate_choice(
        user_preference_patch.default_dashboard_view if user_preference_patch else None,
        DASHBOARD_VIEWS,
        "default dashboard view",
    )

    try:
        user_row = await connection.fetchrow(
            """
            insert into user_app_preferences (
              user_profile_id,
              language,
              theme,
              date_format,
              default_dashboard_view
            )
            values (
              $1,
              coalesce($2, 'english'),
              coalesce($3, 'dark'),
              coalesce($4, 'dd_mmm_yyyy'),
              coalesce($5, 'overview')
            )
            on conflict (user_profile_id) do update
            set
              language = coalesce($2, user_app_preferences.language),
              theme = coalesce($3, user_app_preferences.theme),
              date_format = coalesce($4, user_app_preferences.date_format),
              default_dashboard_view = coalesce($5, user_app_preferences.default_dashboard_view)
            returning language, theme, date_format, default_dashboard_view
            """,
            context.user_profile.id,
            language,
            theme,
            date_format,
            default_dashboard_view,
        )
        workspace_row = await connection.fetchrow(
            """
            insert into workspace_app_preferences (workspace_id, currency)
            values ($1, coalesce($2, 'INR'))
            on conflict (workspace_id) do update
            set currency = coalesce($2, workspace_app_preferences.currency)
            returning currency
            """,
            context.workspace_membership.workspace_id,
            currency,
        )
    except asyncpg.PostgresError as exc:
        raise errors.internal_safe_error() from exc

    return _preferences_response(user_row, workspace_row)
