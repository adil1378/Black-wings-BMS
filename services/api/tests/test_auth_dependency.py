import asyncio
from uuid import uuid4

import jwt
from datetime import datetime, timedelta, timezone
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.core.auth_context import AuthContext
from app.core.config import Settings
from app.dependencies import auth as auth_dependency
from app.main import app


def test_validate_jwt_without_configured_secret_fails_safely():
    with pytest.raises(HTTPException) as exc:
        auth_dependency.validate_jwt("not-a-real-token", Settings())

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid authentication token."
    assert "not-a-real-token" not in exc.value.detail


def test_parse_authorization_header_without_header_fails_safely():
    with pytest.raises(HTTPException) as exc:
        auth_dependency.parse_authorization_header(None)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Authentication required."


def test_parse_authorization_header_with_malformed_header_fails_safely():
    with pytest.raises(HTTPException) as exc:
        auth_dependency.parse_authorization_header("Bearer")

    assert exc.value.status_code == 401
    assert "Bearer" not in exc.value.detail


def test_parse_authorization_header_with_non_bearer_scheme_fails_safely():
    with pytest.raises(HTTPException) as exc:
        auth_dependency.parse_authorization_header("Basic not-a-real-token")

    assert exc.value.status_code == 401
    assert "not-a-real-token" not in exc.value.detail


def test_parse_authorization_header_with_empty_bearer_token_fails_safely():
    with pytest.raises(HTTPException) as exc:
        auth_dependency.parse_authorization_header("Bearer   ")

    assert exc.value.status_code == 401
    assert exc.value.detail == "Authentication required."


def test_parse_authorization_header_accepts_bearer_token():
    token = auth_dependency.parse_authorization_header("Bearer opaque-test-token")

    assert token == "opaque-test-token"


def test_validate_jwt_with_expired_token_fails_safely(monkeypatch):
    def fake_decode(*args, **kwargs):
        raise jwt.ExpiredSignatureError("expired test token")

    monkeypatch.setattr(auth_dependency.jwt, "decode", fake_decode)
    settings = Settings(SUPABASE_JWT_SECRET="test-secret-placeholder")

    with pytest.raises(HTTPException) as exc:
        auth_dependency.validate_jwt("expired-test-token", settings)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid authentication token."
    assert "expired-test-token" not in exc.value.detail
    assert "expired test token" not in exc.value.detail


def test_validate_jwt_accepts_supabase_token_with_audience_claim():
    auth_user_id = uuid4()
    secret = "test-secret-placeholder-with-safe-length"
    token = jwt.encode(
        {
            "sub": str(auth_user_id),
            "aud": "authenticated",
            "iss": "https://issuer.example/auth/v1",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        secret,
        algorithm="HS256",
    )

    context = auth_dependency.validate_jwt(
        token,
        Settings(
            SUPABASE_JWT_SECRET=secret,
            SUPABASE_JWT_ISSUER="https://issuer.example/auth/v1",
        ),
    )

    assert context.auth_user_id == auth_user_id


def test_validate_jwt_local_development_without_issuer_succeeds():
    auth_user_id = uuid4()
    secret = "test-secret-placeholder-with-safe-length"
    token = jwt.encode(
        {
            "sub": str(auth_user_id),
            "aud": "authenticated",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        secret,
        algorithm="HS256",
    )

    context = auth_dependency.validate_jwt(
        token,
        Settings(
            SUPABASE_JWT_SECRET=secret,
            SUPABASE_URL="",
            SUPABASE_JWT_ISSUER="",
        ),
    )

    assert context.auth_user_id == auth_user_id


def test_validate_jwt_rejects_unmatched_issuer_claim():
    auth_user_id = uuid4()
    secret = "test-secret-placeholder-with-safe-length"
    token = jwt.encode(
        {
            "sub": str(auth_user_id),
            "aud": "authenticated",
            "iss": "https://issuer.example/auth/v1",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        secret,
        algorithm="HS256",
    )

    with pytest.raises(HTTPException) as exc:
        auth_dependency.validate_jwt(
            token,
            Settings(
                SUPABASE_JWT_SECRET=secret,
                SUPABASE_JWT_ISSUER="https://different-issuer.example/auth/v1",
            ),
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid authentication token."


def test_validate_jwt_accepts_matching_issuer_claim():
    auth_user_id = uuid4()
    secret = "test-secret-placeholder-with-safe-length"
    token = jwt.encode(
        {
            "sub": str(auth_user_id),
            "aud": "authenticated",
            "iss": "https://issuer.example/auth/v1",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        secret,
        algorithm="HS256",
    )

    context = auth_dependency.validate_jwt(
        token,
        Settings(
            SUPABASE_JWT_SECRET=secret,
            SUPABASE_JWT_ISSUER="https://issuer.example/auth/v1",
        ),
    )

    assert context.auth_user_id == auth_user_id


def test_validate_jwt_rejects_invalid_signature_safely():
    auth_user_id = uuid4()
    token = jwt.encode(
        {
            "sub": str(auth_user_id),
            "aud": "authenticated",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        "signing-secret-placeholder-with-safe-length",
        algorithm="HS256",
    )

    with pytest.raises(HTTPException) as exc:
        auth_dependency.validate_jwt(
            token,
            Settings(
                SUPABASE_JWT_SECRET="different-secret-placeholder-with-safe-length",
            ),
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid authentication token."


def test_safe_auth_diagnostics_classifies_missing_header():
    diagnostics = auth_dependency.get_safe_auth_diagnostics(None, Settings())

    assert diagnostics == {
        "authorizationHeaderPresent": False,
        "bearerTokenPresent": False,
        "tokenLooksLikeJwt": False,
        "jwtDecodeStage": "missing_header",
        "authSubjectPresent": False,
    }


def test_safe_auth_diagnostics_classifies_malformed_header():
    diagnostics = auth_dependency.get_safe_auth_diagnostics("Bearer", Settings())

    assert diagnostics == {
        "authorizationHeaderPresent": True,
        "bearerTokenPresent": False,
        "tokenLooksLikeJwt": False,
        "jwtDecodeStage": "malformed_header",
        "authSubjectPresent": False,
    }


def test_safe_auth_diagnostics_classifies_valid_token_success():
    auth_user_id = uuid4()
    secret = "test-secret-placeholder-with-safe-length"
    token = jwt.encode(
        {
            "sub": str(auth_user_id),
            "aud": "authenticated",
            "iss": "https://issuer.example/auth/v1",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        secret,
        algorithm="HS256",
    )

    diagnostics = auth_dependency.get_safe_auth_diagnostics(
        f"Bearer {token}",
        Settings(
            SUPABASE_JWT_SECRET=secret,
            SUPABASE_JWT_ISSUER="https://issuer.example/auth/v1",
        ),
    )

    assert diagnostics == {
        "authorizationHeaderPresent": True,
        "bearerTokenPresent": True,
        "tokenLooksLikeJwt": True,
        "jwtDecodeStage": "success",
        "authSubjectPresent": True,
    }


def test_safe_auth_diagnostics_classifies_invalid_signature():
    auth_user_id = uuid4()
    token = jwt.encode(
        {
            "sub": str(auth_user_id),
            "aud": "authenticated",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        "signing-secret-placeholder-with-safe-length",
        algorithm="HS256",
    )

    diagnostics = auth_dependency.get_safe_auth_diagnostics(
        f"Bearer {token}",
        Settings(
            SUPABASE_JWT_SECRET="different-secret-placeholder-with-safe-length",
        ),
    )

    assert diagnostics == {
        "authorizationHeaderPresent": True,
        "bearerTokenPresent": True,
        "tokenLooksLikeJwt": True,
        "jwtDecodeStage": "signature_invalid",
        "authSubjectPresent": False,
    }


def test_validate_jwt_falls_back_to_local_secret_when_jwks_fails_locally(monkeypatch):
    auth_user_id = uuid4()

    def fake_decode_with_jwks(token, settings):
        raise RuntimeError("jwks unavailable")

    def fake_decode_with_local_secret(token, settings):
        return {"sub": str(auth_user_id)}

    monkeypatch.setattr(auth_dependency, "_decode_with_jwks", fake_decode_with_jwks)
    monkeypatch.setattr(
        auth_dependency,
        "_decode_with_local_secret",
        fake_decode_with_local_secret,
    )

    context = auth_dependency.validate_jwt(
        "opaque-test-token",
        Settings(
            APP_ENV="local",
            SUPABASE_JWKS_URL="https://example.invalid/jwks.json",
            SUPABASE_JWT_SECRET="test-secret-placeholder",
        ),
    )

    assert context.auth_user_id == auth_user_id


def test_validate_jwt_uses_derived_jwks_url_when_configured_url_missing(monkeypatch):
    auth_user_id = uuid4()

    def fake_decode_with_jwks_url(token, jwks_url, settings):
        assert jwks_url == "https://project.example/auth/v1/.well-known/jwks.json"
        return {"sub": str(auth_user_id)}

    monkeypatch.setattr(
        auth_dependency,
        "_decode_with_jwks_url",
        fake_decode_with_jwks_url,
    )

    context = auth_dependency.validate_jwt(
        "opaque-test-token",
        Settings(
            APP_ENV="local",
            SUPABASE_URL="https://project.example",
        ),
    )

    assert context.auth_user_id == auth_user_id


def test_validate_jwt_tries_derived_jwks_after_configured_jwks_failure(monkeypatch):
    auth_user_id = uuid4()
    attempted_urls = []

    def fake_decode_with_jwks_url(token, jwks_url, settings):
        attempted_urls.append(jwks_url)
        if jwks_url == "https://bad.example/jwks.json":
            raise RuntimeError("configured jwks failed")
        return {"sub": str(auth_user_id)}

    monkeypatch.setattr(
        auth_dependency,
        "_decode_with_jwks_url",
        fake_decode_with_jwks_url,
    )

    context = auth_dependency.validate_jwt(
        "opaque-test-token",
        Settings(
            APP_ENV="local",
            SUPABASE_URL="https://project.example",
            SUPABASE_JWKS_URL="https://bad.example/jwks.json",
        ),
    )

    assert context.auth_user_id == auth_user_id
    assert attempted_urls == [
        "https://bad.example/jwks.json",
        "https://project.example/auth/v1/.well-known/jwks.json",
    ]


def test_validate_jwt_does_not_fall_back_to_local_secret_outside_local_env(monkeypatch):
    def fake_decode_with_jwks(token, settings):
        raise RuntimeError("jwks unavailable")

    def fake_decode_with_local_secret(token, settings):
        return {"sub": str(uuid4())}

    monkeypatch.setattr(auth_dependency, "_decode_with_jwks", fake_decode_with_jwks)
    monkeypatch.setattr(
        auth_dependency,
        "_decode_with_local_secret",
        fake_decode_with_local_secret,
    )

    with pytest.raises(HTTPException) as exc:
        auth_dependency.validate_jwt(
            "opaque-test-token",
            Settings(
                APP_ENV="production",
                SUPABASE_JWKS_URL="https://example.invalid/jwks.json",
                SUPABASE_JWT_SECRET="test-secret-placeholder",
            ),
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid authentication token."


def test_get_auth_context_without_credentials_fails_safely():
    with pytest.raises(HTTPException) as exc:
        asyncio.run(auth_dependency.get_auth_context(authorization=None))

    assert exc.value.status_code == 401
    assert exc.value.detail == "Authentication required."


def test_get_auth_context_with_non_bearer_scheme_fails_safely():
    with pytest.raises(HTTPException) as exc:
        asyncio.run(
            auth_dependency.get_auth_context(
                authorization="Basic not-a-real-token",
            ),
        )

    assert exc.value.status_code == 401
    assert "not-a-real-token" not in exc.value.detail


def test_get_auth_context_uses_validated_identity(monkeypatch):
    auth_user_id = uuid4()

    def fake_validate_jwt(token, settings):
        assert token == "opaque-test-token"
        return AuthContext(auth_user_id=auth_user_id)

    monkeypatch.setattr(auth_dependency, "validate_jwt", fake_validate_jwt)

    context = asyncio.run(
        auth_dependency.get_auth_context(
            authorization="Bearer opaque-test-token",
        ),
    )

    assert context.auth_user_id == auth_user_id


def test_me_rejects_malformed_authorization_header_safely():
    app.dependency_overrides.clear()
    client = TestClient(app)

    response = client.get("/api/v1/me", headers={"Authorization": "Bearer"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required."


def test_health_still_works_without_authorization_header():
    app.dependency_overrides.clear()
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "phase": "1-core-foundation"}
