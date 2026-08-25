from app.core.config import Settings, get_settings


def test_settings_import_and_defaults_are_local_safe():
    settings = Settings(_env_file=None)

    assert settings.app_env == "local"
    assert settings.is_local is True
    assert settings.supabase_url == ""
    assert settings.supabase_jwks_url == ""
    assert settings.supabase_db_url is None
    assert settings.supabase_jwt_secret is None
    assert settings.supabase_service_role_key is None
    assert settings.openai_base_url == "https://api.openai.com/"
    assert settings.openai_wire_api == "chat_completions"


def test_settings_secret_repr_does_not_expose_value(monkeypatch):
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "test-service-role-placeholder")

    settings = Settings(_env_file=None)

    assert "test-service-role-placeholder" not in repr(settings)
    assert settings.supabase_service_role_key is not None
    assert (
        settings.supabase_service_role_key.get_secret_value()
        == "test-service-role-placeholder"
    )


def test_settings_reads_supabase_url_from_bom_encoded_env_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "\ufeffSUPABASE_URL=https://example.supabase.co\n"
        "SUPABASE_SERVICE_ROLE_KEY=test-service-role-placeholder\n",
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.supabase_url == "https://example.supabase.co"
    assert settings.supabase_service_role_key is not None
    assert (
        settings.supabase_service_role_key.get_secret_value()
        == "test-service-role-placeholder"
    )


def test_settings_reads_project_ai_provider_env_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "OPENAI_API_KEY=test-openai-placeholder\n"
        "OPENAI_MODEL=gpt-5.4\n"
        "OPENAI_BASE_URL=https://codex-everywhere.in/\n"
        "OPENAI_WIRE_API=responses\n",
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.openai_api_key is not None
    assert settings.openai_api_key.get_secret_value() == "test-openai-placeholder"
    assert settings.openai_model == "gpt-5.4"
    assert settings.openai_base_url == "https://codex-everywhere.in/"
    assert settings.openai_wire_api == "responses"


def test_get_settings_returns_cached_settings():
    get_settings.cache_clear()

    first = get_settings()
    second = get_settings()

    assert first is second
