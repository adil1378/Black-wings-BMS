# Phase 11B Backend JWT Validation Implementation Plan

## 1. Phase 11B purpose

Phase 11B converts the Phase 11A backend JWT validation plan into an implementation plan for Phase 11C.

This is planning only. No backend code, frontend code, env files, packages, tests, servers, Supabase commands, database actions, real tokens, or secrets are used in this phase.

## 2. Current auth/JWT status

Current status:

- Frontend real login test passed with `SUCCESS_SESSION_CREATED`.
- Supabase browser session works on the frontend.
- Backend JWT validation is not implemented yet.
- Frontend token forwarding to backend is not implemented yet.
- User profile resolution is deferred.
- Workspace membership verification is deferred.

## 3. Current backend structure to inspect in Phase 11C

Phase 11C should inspect these backend areas before editing:

- `services/api/app/core/config.py`
- `services/api/app/core/errors.py`
- `services/api/app/core/auth_context.py`
- `services/api/app/core/request_context.py`
- `services/api/app/core/authorization.py`
- `services/api/app/dependencies/auth.py`
- `services/api/app/dependencies/context.py`
- `services/api/app/dependencies/init.py`
- `services/api/app/main.py`
- `services/api/app/routers/v1/context.py`
- `services/api/tests/*`
- `services/api/pyproject.toml`

## 4. Approved implementation scope for Phase 11C

Planned Phase 11C scope:

- Add backend JWT validation foundation.
- Parse `Authorization: Bearer <token>` safely.
- Validate missing/malformed/invalid/expired token behavior.
- Add a token validation service/helper.
- Keep real-token testing deferred.
- Add focused tests with fake/invalid tokens and mocked validation paths.

## 5. Deferred scope

Deferred:

- Real token testing
- Frontend token forwarding implementation
- Authenticated `/api/v1/me` real success test
- Workspace success flow
- User profile creation/linking
- Workspace membership setup
- Workspace selector/list
- Business modules
- Service role operations
- Supabase CLI commands
- Migrations and seed data

## 6. JWT validation strategy chosen for Phase 11C

Recommended Phase 11C strategy:

- Implement a validation abstraction that supports JWKS as the preferred production-oriented strategy.
- Include a local JWT-secret fallback path only if configured.
- Choose active strategy from backend env/config without printing values.

Rationale:

- JWKS is better aligned with key rotation and hosted auth validation where available.
- JWT secret fallback can support local development if a shared secret is the configured local mode.
- A small abstraction avoids hard-coding one strategy into route dependencies.

## 7. JWKS validation design

Design:

- Read `SUPABASE_JWKS_URL` from backend settings.
- Fetch JWKS using an approved HTTP client if needed.
- Cache JWKS keys to avoid network fetch on every request.
- Validate token signature, algorithm, expiration, and relevant claims.
- Fail safely if JWKS is unavailable or token key ID is unknown.

Important:

- Do not print token.
- Do not print decoded claims unless fully redacted and explicitly approved.
- Do not print JWKS response contents.

## 8. JWT secret fallback design

Design:

- Read `SUPABASE_JWT_SECRET` from backend settings.
- Use PyJWT to validate token if JWT secret strategy is selected.
- Validate signature, algorithm, expiration, and required subject/auth identity.
- Treat missing secret as configuration error only when the fallback strategy is selected.

Important:

- JWT secret is backend-only.
- Never print it.
- Never expose it to frontend.

## 9. Backend env dependency plan

Potential backend env variables:

- `SUPABASE_URL`
- `SUPABASE_JWKS_URL`
- `SUPABASE_JWT_SECRET`
- `SUPABASE_AUTH_JWT_STRATEGY` if an explicit strategy selector is needed

Later profile/database resolution may use:

- `SUPABASE_DB_URL`
- `SUPABASE_SERVICE_ROLE_KEY` only for carefully approved server-side operations

Phase 11C should avoid requiring service role key for token validation itself.

## 10. Package dependency plan

Current backend already includes PyJWT from earlier phases.

Phase 11C should inspect `services/api/pyproject.toml` before adding anything.

Potential package needs:

- PyJWT already present for JWT decode/validation.
- Existing HTTP client may be enough for JWKS fetching if `httpx` is available.
- Avoid adding packages unless JWKS support cannot be implemented safely with current dependencies.

No package installation is approved in Phase 11B.

## 11. Authorization header parser plan

Parser behavior:

- Missing header → safe `401`.
- Header without `Bearer` scheme → safe `401`.
- Empty token → safe `401`.
- Extra malformed parts → safe `401`.
- Valid-looking bearer token string passes to validator.

Parser must not:

- Log header value.
- Echo token in errors.
- Include token in exceptions returned to client.

## 12. Token validation service plan

Create or update a focused backend service/helper for token validation.

Responsibilities:

- Accept token string.
- Choose validation strategy from config.
- Validate token.
- Return safe auth identity object.
- Raise safe auth error on failure.

The service should not:

- Resolve user profile.
- Resolve workspace membership.
- Perform business authorization.
- Log sensitive token data.

## 13. Current user dependency update plan

Update auth dependency flow in Phase 11C:

1. Parse Authorization header.
2. Validate token.
3. Build `AuthContext` from validated identity.
4. Preserve safe unauthenticated behavior for missing/invalid token.

Profile resolution should remain in request context dependency, not token validation itself.

## 14. /api/v1/me authenticated behavior plan

Planned behavior after JWT validation foundation:

- Missing/invalid token → safe `401`.
- Valid token but missing profile → safe profile-missing response according to existing error strategy.
- Valid token and profile found → safe `auth` and `profile` summary.

Do not expose raw JWT claims.

## 15. /api/v1/workspaces/current behavior plan

Planned behavior after JWT validation foundation:

- Missing/invalid token → safe `401`.
- Missing/invalid `X-Workspace-Id` → safe `400` before DB lookup.
- Valid token but missing profile → safe profile-missing response.
- Valid token but no membership → safe `403`.
- Valid token and membership → safe workspace summary.

Workspace ID remains requested context only.

## 16. Missing token behavior

Expected behavior:

- Return safe `401`.
- Response should not say whether a user exists.
- Response should not mention token internals.

Safe category:

- authentication_required

## 17. Invalid token behavior

Expected behavior:

- Return safe `401`.
- Do not expose validation internals.
- Do not expose decoded payload.
- Do not expose token fragments.

Safe category:

- invalid_authentication_token

## 18. Expired token behavior

Expected behavior:

- Return safe `401`.
- Do not expose token expiry timestamp or token content.

Safe category:

- expired_or_invalid_authentication_token

For clients, generic invalid-token messaging is acceptable.

## 19. Valid token but missing profile behavior

Expected behavior:

- Token validation succeeds.
- Profile lookup fails.
- Return safe profile-missing behavior.

Potential statuses:

- `403` if authenticated but not provisioned.
- `404` if hiding profile existence is preferred.

Phase 11C should follow existing backend error strategy.

## 20. Valid token but missing workspace behavior

Expected behavior:

- Token validation succeeds.
- Profile exists.
- Workspace ID is missing or invalid → safe `400`.
- Workspace membership missing/inactive → safe `403`.

Do not expose membership internals or tenant data.

## 21. Logging/redaction rules

Rules:

- Never log Authorization header.
- Never log token.
- Never log cookies.
- Never log decoded claims unless explicitly redacted and approved.
- Never log service role key, JWT secret, DB URL, or env values.
- Log only safe categories and request IDs if available.

## 22. Error response rules

Rules:

- `401` for missing/invalid/expired token.
- `400` for missing/invalid workspace header.
- `403` for valid identity without required profile/workspace permission.
- No stack traces in client responses.
- No token or claim details in client responses.
- No database/service internals in client responses.

## 23. Test plan for Phase 11C

Phase 11C tests should cover:

- Missing Authorization header returns `401`.
- Wrong auth scheme returns `401`.
- Empty bearer token returns `401`.
- Malformed fake token returns `401`.
- Validator raises safe invalid-token error.
- Validator returns identity for mocked valid token.
- `/api/v1/me` handles mocked valid token with missing profile safely.
- Workspace endpoint preserves header validation order.
- No token/secret appears in error output.

Use mocks/fakes first. Real token tests require later approval.

## 24. Manual verification plan for Phase 11D

After implementation and tests:

- Start backend locally.
- Verify missing token returns safe `401`.
- Verify fake token returns safe `401`.
- Do not use real token until explicitly approved.
- Do not print tokens.
- Do not test protected success flow until profile/workspace dependencies are ready or mocked.

## 25. Risks/open questions

Risks:

- Choosing the wrong validation strategy.
- Accidentally logging token or decoded claims.
- Requiring network JWKS fetch on every request.
- Treating frontend session as authority.
- Confusing profile missing with invalid token.

Open questions:

- Should Phase 11C choose JWKS only, JWT secret only, or config-driven both?
- Is `httpx` already available for JWKS fetch?
- Should JWKS caching be in-memory for now?
- Which claim maps to backend auth user ID?
- What status should missing profile use?

## 26. Recommended Phase 11C gate

Recommended next gate:

`Start Phase 11C Backend JWT validation implementation only.`

Phase 11C should inspect the backend files and dependency manifest first, then implement the smallest safe JWT validation foundation with focused tests and no real token usage.
