"""Backend configuration loading.

Settings are loaded from environment variables only. Real secrets must stay in
local ignored env files or deployment secret stores, never in source control.
"""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Backend runtime settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8-sig",
        extra="ignore",
    )

    app_env: str = Field(default="local", alias="APP_ENV")
    frontend_origins: str = Field(default="", alias="FRONTEND_ORIGINS")
    supabase_url: str = Field(default="", alias="SUPABASE_URL")
    supabase_jwt_issuer: str = Field(default="", alias="SUPABASE_JWT_ISSUER")
    supabase_jwks_url: str = Field(default="", alias="SUPABASE_JWKS_URL")
    supabase_db_url: SecretStr | None = Field(default=None, alias="SUPABASE_DB_URL")
    supabase_jwt_secret: SecretStr | None = Field(
        default=None,
        alias="SUPABASE_JWT_SECRET",
    )
    supabase_service_role_key: SecretStr | None = Field(
        default=None,
        alias="SUPABASE_SERVICE_ROLE_KEY",
    )
    openai_api_key: SecretStr | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    openai_base_url: str = Field(
        default="https://api.openai.com/",
        alias="OPENAI_BASE_URL",
    )
    openai_wire_api: str = Field(default="chat_completions", alias="OPENAI_WIRE_API")
    openai_image_endpoint_path: str = Field(
        default="/v1/images/generations",
        alias="OPENAI_IMAGE_ENDPOINT_PATH",
    )
    openai_voice_endpoint_path: str = Field(
        default="/v1/audio/speech",
        alias="OPENAI_VOICE_ENDPOINT_PATH",
    )
    openai_video_endpoint_path: str = Field(
        default="/v1/videos/generations",
        alias="OPENAI_VIDEO_ENDPOINT_PATH",
    )
    openai_image_model: str = Field(default="", alias="OPENAI_IMAGE_MODEL")
    openai_voice_model: str = Field(default="", alias="OPENAI_VOICE_MODEL")
    openai_video_model: str = Field(default="", alias="OPENAI_VIDEO_MODEL")
    ai_studio_image_provider_name: str = Field(
        default="Image Generator",
        alias="AI_STUDIO_IMAGE_PROVIDER_NAME",
    )
    ai_studio_image_provider_url: str = Field(
        default="",
        alias="AI_STUDIO_IMAGE_PROVIDER_URL",
    )
    ai_studio_image_provider_api_key: SecretStr | None = Field(
        default=None,
        alias="AI_STUDIO_IMAGE_PROVIDER_API_KEY",
    )
    ai_studio_voice_provider_name: str = Field(
        default="Voice Generator",
        alias="AI_STUDIO_VOICE_PROVIDER_NAME",
    )
    ai_studio_voice_provider_url: str = Field(
        default="",
        alias="AI_STUDIO_VOICE_PROVIDER_URL",
    )
    ai_studio_voice_provider_api_key: SecretStr | None = Field(
        default=None,
        alias="AI_STUDIO_VOICE_PROVIDER_API_KEY",
    )

    @property
    def is_local(self) -> bool:
        return self.app_env == "local"


@lru_cache
def get_settings() -> Settings:
    """Return cached backend settings."""

    return Settings()
