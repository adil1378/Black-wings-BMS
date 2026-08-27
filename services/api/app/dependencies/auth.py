"""Authentication dependencies for FastAPI routes."""

from uuid import UUID

import jwt
from fastapi import Depends, Header
from fastapi import HTTPException
from jwt import PyJWKClient

from app.core.auth_context import AuthContext
from app.core.config import Settings, get_settings
from app.core.errors import invalid_token, unauthenticated

SUPABASE_JWKS_PATH = "/auth/v1/.well-known/jwks.json"
JWT_DECODE_OPTIONS = {
    "require": ["exp", "sub"],
    "verify_aud": False,
    "verify_iss": False,
}


def parse_authorization_header(authorization: str | None) -> str:
    """Extract a bearer token without echoing user-supplied header content."""

    if authorization is None:
        raise unauthenticated()

    parts = authorization.strip().split()
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
        raise unauthenticated()

    return parts[1]


def _get_expected_issuer(settings: Settings) -> str | None:
    if settings.supabase_jwt_issuer:
        return settings.supabase_jwt_issuer.rstrip("/")
    if settings.supabase_url:
        return f"{settings.supabase_url.rstrip('/')}/auth/v1"
    return None


def _issuer_kwargs(settings: Settings) -> dict[str, str]:
    expected_issuer = _get_expected_issuer(settings)
    if expected_issuer:
        return {"issuer": expected_issuer}
    return {}


def _get_decode_options(settings: Settings) -> dict[str, object]:
    expected_issuer = _get_expected_issuer(settings)
    return {
        "require": ["exp", "sub"],
        "verify_aud": False,
        "verify_iss": bool(expected_issuer),
    }


def _token_looks_like_jwt(token: str) -> bool:
    return token.count(".") == 2


def get_safe_auth_diagnostics(
    authorization: str | None,
    settings: Settings,
) -> dict[str, bool | str]:
    """Return non-secret auth diagnostics for local debugging and tests."""

    authorization_header_present = authorization is not None
    bearer_token_present = False
    token_looks_like_jwt = False
    auth_subject_present = False

    try:
        token = parse_authorization_header(authorization)
        bearer_token_present = True
    except HTTPException:
        return {
            "authorizationHeaderPresent": authorization_header_present,
            "bearerTokenPresent": bearer_token_present,
            "tokenLooksLikeJwt": token_looks_like_jwt,
            "jwtDecodeStage": (
                "missing_header"
                if not authorization_header_present
                else "malformed_header"
            ),
            "authSubjectPresent": auth_subject_present,
        }

    token_looks_like_jwt = _token_looks_like_jwt(token)
    if not token_looks_like_jwt:
        return {
            "authorizationHeaderPresent": authorization_header_present,
            "bearerTokenPresent": bearer_token_present,
            "tokenLooksLikeJwt": token_looks_like_jwt,
            "jwtDecodeStage": "token_not_jwt",
            "authSubjectPresent": auth_subject_present,
        }

    try:
        claims = _decode_claims(token, settings)
        auth_subject_present = isinstance(claims.get("sub"), str)
        return {
            "authorizationHeaderPresent": authorization_header_present,
            "bearerTokenPresent": bearer_token_present,
            "tokenLooksLikeJwt": token_looks_like_jwt,
            "jwtDecodeStage": "success" if auth_subject_present else "missing_sub",
            "authSubjectPresent": auth_subject_present,
        }
    except jwt.ExpiredSignatureError:
        stage = "expired"
    except jwt.InvalidSignatureError:
        stage = "signature_invalid"
    except jwt.InvalidIssuerError:
        stage = "issuer_invalid"
    except jwt.InvalidAudienceError:
        stage = "audience_invalid"
    except jwt.DecodeError:
        stage = "token_not_jwt"
    except Exception:
        stage = "unknown_error"

    return {
        "authorizationHeaderPresent": authorization_header_present,
        "bearerTokenPresent": bearer_token_present,
        "tokenLooksLikeJwt": token_looks_like_jwt,
        "jwtDecodeStage": stage,
        "authSubjectPresent": auth_subject_present,
    }


def _decode_with_local_secret(token: str, settings: Settings) -> dict[str, object]:
    if settings.supabase_jwt_secret is None:
        raise invalid_token()

    return jwt.decode(
        token,
        settings.supabase_jwt_secret.get_secret_value(),
        algorithms=["HS256"],
        options=_get_decode_options(settings),
        **_issuer_kwargs(settings),
    )


def _derive_jwks_url(settings: Settings) -> str | None:
    if not settings.supabase_url:
        return None

    return f"{settings.supabase_url.rstrip('/')}{SUPABASE_JWKS_PATH}"


def _jwks_candidates(settings: Settings) -> list[str]:
    candidates: list[str] = []

    if settings.supabase_jwks_url:
        candidates.append(settings.supabase_jwks_url)

    derived = _derive_jwks_url(settings)
    if derived and derived not in candidates:
        candidates.append(derived)

    return candidates


def _decode_with_jwks_url(
    token: str,
    jwks_url: str,
    settings: Settings,
) -> dict[str, object]:
    signing_key = PyJWKClient(jwks_url).get_signing_key_from_jwt(token)
    return jwt.decode(
        token,
        signing_key.key,
        algorithms=["RS256", "ES256"],
        options=_get_decode_options(settings),
        **_issuer_kwargs(settings),
    )


def _decode_with_jwks(token: str, settings: Settings) -> dict[str, object]:
    candidates = _jwks_candidates(settings)
    if not candidates:
        raise invalid_token()

    last_error: Exception | None = None
    for jwks_url in candidates:
        try:
            return _decode_with_jwks_url(token, jwks_url, settings)
        except Exception as exc:  # noqa: PERF203 - keep sequential local fallback
            last_error = exc

    if last_error is not None:
        raise last_error

    raise invalid_token()


def _decode_claims(token: str, settings: Settings) -> dict[str, object]:
    if not _jwks_candidates(settings):
        return _decode_with_local_secret(token, settings)

    try:
        return _decode_with_jwks(token, settings)
    except HTTPException:
        raise
    except Exception:
        if settings.is_local and settings.supabase_jwt_secret is not None:
            return _decode_with_local_secret(token, settings)
        raise


def validate_jwt(token: str, settings: Settings) -> AuthContext:
    """Validate a Supabase Auth JWT and return identity-only context."""

    try:
        claims = _decode_claims(token, settings)
        subject = claims.get("sub")
        if not isinstance(subject, str):
            raise invalid_token()
        return AuthContext(auth_user_id=UUID(subject))
    except HTTPException:
        raise
    except Exception as exc:
        raise invalid_token() from exc


async def get_auth_context(
    authorization: str | None = Header(default=None, alias="Authorization"),
    settings: Settings = Depends(get_settings),
) -> AuthContext:
    """Resolve authenticated identity from an Authorization bearer token."""

    token = parse_authorization_header(authorization)
    return validate_jwt(token, settings)
