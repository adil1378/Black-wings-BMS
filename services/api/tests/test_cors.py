from types import SimpleNamespace

from fastapi.testclient import TestClient

from app import main


def test_frontend_origins_accept_comma_separated_values() -> None:
    assert main.parse_frontend_origins(
        "http://localhost:3003, https://app.example.com/"
    ) == ["http://localhost:3003", "https://app.example.com"]


def test_frontend_origins_accept_json_array_values() -> None:
    assert main.parse_frontend_origins(
        '["http://localhost:3003", "http://127.0.0.1:3003"]'
    ) == ["http://localhost:3003", "http://127.0.0.1:3003"]


def test_local_mode_uses_restricted_nextjs_origin_regex(monkeypatch) -> None:
    monkeypatch.setattr(
        main,
        "get_settings",
        lambda: SimpleNamespace(is_local=True, frontend_origins=""),
    )

    assert main.get_local_frontend_origin_regex() == (
        r"^http://(?:localhost|127\.0\.0\.1):300[0-3]$"
    )


def test_production_mode_has_no_local_origin_regex(monkeypatch) -> None:
    monkeypatch.setattr(
        main,
        "get_settings",
        lambda: SimpleNamespace(
            is_local=False,
            frontend_origins="https://app.example.com",
        ),
    )

    assert main.get_local_frontend_origin_regex() is None
    assert main.get_allowed_frontend_origins() == ["https://app.example.com"]


def test_local_port_3003_preflight_accepts_auth_and_workspace_headers() -> None:
    response = TestClient(main.app).options(
        "/api/v1/me",
        headers={
            "Origin": "http://localhost:3003",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization,x-workspace-id",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:3003"
    )
    allowed_headers = response.headers["access-control-allow-headers"].lower()
    assert "authorization" in allowed_headers
    assert "x-workspace-id" in allowed_headers


def test_local_127_port_3003_preflight_is_allowed() -> None:
    response = TestClient(main.app).options(
        "/api/v1/workspaces/current",
        headers={
            "Origin": "http://127.0.0.1:3003",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization,x-workspace-id",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://127.0.0.1:3003"
    )


def test_untrusted_origin_preflight_is_rejected() -> None:
    response = TestClient(main.app).options(
        "/api/v1/me",
        headers={
            "Origin": "https://untrusted.example.com",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization,x-workspace-id",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers
