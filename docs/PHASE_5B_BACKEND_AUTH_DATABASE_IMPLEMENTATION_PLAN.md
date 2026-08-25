# Phase 5B Backend Auth/Database Implementation Plan

Project: AI Business Operating System / Black Wings

Status: Implementation planning only. No backend code, frontend code, package install, SQL, Supabase command, test run, seed data, or remote database action is created by this document.

## 1. Phase 5B Purpose

Phase 5B converts the Phase 5A backend auth/database integration plan into a concrete implementation plan for the FastAPI backend.

The goal is to define exactly what files, packages, environment variables, dependencies, and local verification steps should be used in the next gated implementation phase.

Phase 5B does not implement code.

## 2. Current Backend File Audit Plan

Current backend files inspected:

- `services/api/pyproject.toml`
- `services/api/app/main.py`
- `services/api/app/core/auth_context.py`
- `services/api/app/core/request_context.py`
- `services/api/app/core/authorization.py`

Current backend structure:

- `services/api/app/`
- `services/api/app/core/`
- `services/api/app/routers/`
- `services/api/tests/`

Current backend dependency state:

- Runtime dependencies:
  - `fastapi>=0.111.0`
  - `uvicorn[standard]>=0.30.0`
- Development dependencies:
  - `pytest>=8.2.0`
  - `ruff>=0.5.0`

Current backend implementation state:

- `main.py` has a minimal health endpoint only.
- `auth_context.py` is a Phase 2 boundary stub.
- `request_context.py` is a Phase 2 boundary stub.
- `authorization.py` is a Phase 2 boundary stub.
- No real JWT validation exists.
- No database client exists.
- No Supabase integration exists.
- No business APIs exist.

## 3. Approved Implementation Scope

Recommended Phase 5C scope:

- Add backend configuration loading.
- Add local-safe environment variable placeholders.
- Add database connection foundation.
- Add JWT validation foundation.
- Add auth context model.
- Add request context model.
- Add FastAPI dependencies for authenticated user and workspace context.
- Add minimal authorization helper boundaries.
- Add safe error types.
- Add focused local tests if dependencies and test approach are approved.

Phase 5C should remain foundation-only. It should not create business APIs or frontend auth flows.

## 4. Files To Create

Likely files to create in Phase 5C:

- `services/api/app/core/config.py`
- `services/api/app/core/database.py`
- `services/api/app/core/errors.py`
- `services/api/app/dependencies/__init__.py`
- `services/api/app/dependencies/auth.py`
- `services/api/app/dependencies/context.py`
- `services/api/tests/test_auth_context.py`
- `services/api/tests/test_request_context.py`

Optional only if approved:

- `services/api/app/core/security.py`
- `services/api/app/core/jwt.py`

Recommendation:

- Keep JWT validation in `dependencies/auth.py` or `core/security.py`, not scattered across route code.
- Keep database access in `core/database.py`.

## 5. Files To Modify

Likely files to modify in Phase 5C:

- `services/api/pyproject.toml`
- `services/api/app/core/auth_context.py`
- `services/api/app/core/request_context.py`
- `services/api/app/core/authorization.py`
- `.env.example`
- `services/api/README.md`

Possible file to modify only if a safe diagnostic endpoint is approved:

- `services/api/app/main.py`

Recommendation:

- Avoid adding real business routes in Phase 5C.
- Keep `/health` unchanged unless a non-sensitive readiness check is explicitly approved.

## 6. Files Not To Touch

Do not touch in Phase 5C unless separately approved:

- `apps/web/`
- `supabase/migrations/`
- existing SQL migration files
- `supabase/README.md`
- architecture documents except Phase 5C report/planning docs if requested
- deployment files
- Docker files
- GitHub Actions files
- seed files
- frontend auth files

## 7. Required Packages / Dependencies Decision

Current runtime dependencies are only FastAPI and Uvicorn.

Recommended Phase 5C packages:

- `pydantic-settings`: configuration loading from environment variables.
- `httpx`: retrieving Supabase JWKS and future safe HTTP calls.
- `PyJWT[crypto]`: JWT signature and claim validation.
- `asyncpg`: minimal async PostgreSQL access.

Packages to defer:

- `supabase`: defer unless Supabase client features are specifically needed.
- `python-jose`: not recommended if using `PyJWT[crypto]` for focused JWT validation.
- `psycopg`: defer if choosing async-first database access with `asyncpg`.
- ORM packages such as SQLAlchemy/SQLModel: defer until data access patterns are broader.

Recommendation:

- Use `pydantic-settings`, `httpx`, `PyJWT[crypto]`, and `asyncpg` in Phase 5C if package installation is approved.
- Do not add `supabase-py` yet.

## 8. Supabase Environment Variable Plan

Local development placeholders:

- `SUPABASE_URL`
- `SUPABASE_JWT_ISSUER`
- `SUPABASE_JWKS_URL`
- `SUPABASE_DB_URL`

Secret placeholders:

- `SUPABASE_SERVICE_ROLE_KEY`

Frontend public placeholders remain separate:

- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

Rules:

- Local values may be stored only in local ignored environment files.
- Production values must never be committed.
- Service-role key must never reach frontend code.
- Service-role key must never be logged, echoed, serialized, included in errors, or stored in docs with real values.

## 9. Config Module Plan

Create `services/api/app/core/config.py`.

Responsibilities:

- Load backend settings from environment.
- Validate required settings.
- Keep public and secret values separate.
- Provide one cached settings accessor.
- Avoid printing settings.
- Redact secrets in any debug representation.

Recommended settings:

- app environment
- Supabase URL
- Supabase JWT issuer
- Supabase JWKS URL
- Supabase database URL
- optional service-role key placeholder

## 10. Database Client Module Plan

Create `services/api/app/core/database.py`.

Responsibilities:

- Own database connection pool creation.
- Use backend-only database URL.
- Provide query helpers for auth/context lookup.
- Avoid exposing raw connection details.
- Avoid logging SQL parameters that may contain secrets.

Recommended first implementation:

- Use `asyncpg` pool.
- Keep query functions explicit.
- Do not introduce ORM models yet.

## 11. JWT Validation Plan

JWT validation should:

- Read `Authorization: Bearer <token>`.
- Reject missing or malformed headers.
- Fetch or cache Supabase JWKS using `httpx`.
- Validate signature using `PyJWT[crypto]`.
- Validate issuer.
- Validate expiry.
- Extract `sub` as Supabase Auth user ID.

JWT validation should not:

- Trust frontend state.
- Trust unverified claims.
- Treat token claims as business permissions.
- Log tokens.
- Accept tokens from query strings.

Local strategy:

- Use local Supabase JWKS/issuer values from local environment placeholders.

Production strategy:

- Use production Supabase issuer and JWKS URL only after remote environment approval.

## 12. Auth Dependency Plan

Create `services/api/app/dependencies/auth.py`.

Responsibilities:

- Extract and validate bearer token.
- Return an `AuthContext`.
- Keep raw token out of logs and returned objects.

`AuthContext` should include:

- `auth_user_id`
- optional token metadata needed for validation

It should not include:

- raw JWT
- service-role key
- frontend permissions
- business authorization decisions

## 13. Request Context Dependency Plan

Create `services/api/app/dependencies/context.py`.

Responsibilities:

- Resolve active `user_profiles` record from authenticated user.
- Resolve workspace membership when workspace context is required.
- Return trusted `RequestContext`.

`RequestContext` should include:

- `auth_user_id`
- `user_profile_id`
- optional `workspace_id`
- optional `workspace_membership_id`
- request/correlation ID if available

It should not trust frontend workspace IDs without database verification.

## 14. User Profile Lookup Plan

Lookup rule:

- Find `user_profiles` where `auth_user_id` equals authenticated user ID.
- Require `status = 'active'`.
- Require `deleted_at is null`.

Failure handling:

- Missing profile: return safe profile setup/auth error.
- Disabled/deleted profile: return safe forbidden error.

Do not auto-create profiles in Phase 5C unless separately approved.

## 15. Workspace Membership Lookup Plan

Lookup rule:

- Verify requested `workspace_id`.
- Verify workspace exists, is active, and not deleted.
- Verify membership exists for active profile.
- Require membership `status = 'active'`.
- Require membership `deleted_at is null`.

Failure handling:

- Missing/inactive/deleted membership: return safe forbidden/not-found style error.
- Avoid revealing whether another tenant's workspace exists.

## 16. Backend Authorization Helper Plan

Modify `services/api/app/core/authorization.py`.

Foundation helpers should:

- Require authenticated context.
- Require workspace context where needed.
- Prepare future permission checks.
- Return explicit allow/deny outcomes or raise safe errors.

Do not implement:

- full RBAC engine
- AI tool authorization
- workflow approval logic
- billing entitlement checks
- integration scope checks

## 17. Error Handling Plan

Create `services/api/app/core/errors.py`.

Recommended error categories:

- `AuthenticationRequired`
- `InvalidAuthenticationToken`
- `ProfileNotFound`
- `ProfileInactive`
- `WorkspaceAccessDenied`
- `PermissionDenied`
- `ConfigurationError`

Rules:

- No raw JWTs in errors.
- No secrets in errors.
- No raw database details in errors.
- Avoid cross-tenant existence leaks.
- Use consistent HTTP status mapping.

## 18. Logging And Secret-Safety Plan

Logging rules:

- Log event type and safe correlation metadata only.
- Do not log raw tokens.
- Do not log service-role keys.
- Do not log database URLs.
- Do not log full authorization headers.
- Do not log sensitive profile or membership details unnecessarily.

Secret-safety rules:

- Service role remains server-side only.
- Secrets must never enter frontend payloads, docs with real values, RAG, memory, workflows, audit records, or test snapshots.
- `.env.example` must contain placeholders only.

## 19. Local Testing Plan

Recommended Phase 5C tests:

- Config loads required placeholders.
- Missing JWT is rejected.
- Malformed bearer header is rejected.
- Invalid JWT is rejected.
- Valid JWT produces `AuthContext`.
- Missing profile is rejected safely.
- Inactive/deleted profile is rejected safely.
- Active profile resolves correctly.
- Workspace membership lookup rejects missing/inactive/deleted membership.
- Active membership resolves request context.
- Errors do not contain secrets or raw tokens.

Testing should remain local-only.

## 20. Manual Verification Plan

Manual verification after Phase 5C should include:

- Run backend lint if configured.
- Run backend tests if package installation and test setup are approved.
- Start API locally only if approved.
- Verify `/health` still works.
- Verify auth/context helpers do not expose secrets.
- Verify no remote Supabase project is used.
- Verify no frontend files changed unless approved.

## 21. Deferred Items

Deferred:

- Business APIs.
- Frontend login/signup.
- Frontend protected pages.
- Profile auto-creation.
- Workspace creation APIs.
- Membership invitation flows.
- Role/permission management APIs.
- Full RBAC engine.
- Permission summary APIs.
- Audit tables and audit writes.
- RLS expansion.
- New SQL migrations.
- Seed data.
- Remote Supabase connection.
- AI, RAG, memory, workflows, integrations, billing, deployment.

## 22. Risks / Open Questions

Risks:

- JWT validation may be misconfigured if issuer/JWKS values are wrong.
- Service-role usage can bypass RLS if backend authorization is incomplete.
- Direct database access requires careful connection pooling.
- Error handling may leak tenant existence if not designed carefully.
- Adding too many packages now could create unnecessary complexity.

Open questions:

- Should Phase 5C use `asyncpg` directly or wait for ORM planning?
- Should Supabase local JWT verification use JWKS only, or is a local JWT secret needed for tests?
- Should `.env.example` be updated in Phase 5C with backend placeholders?
- Should Phase 5C include tests, or first create backend modules only?
- Should profile auto-creation remain fully deferred?

## 23. Recommended Phase 5C Implementation Gate

Recommended next gated phase:

Phase 5C - Actual Backend Auth/Database Foundation Implementation

Recommended Phase 5C approval should explicitly decide:

- packages to add
- files to create
- files to modify
- environment placeholders to add
- whether tests should be created
- whether local-only dependency installation is approved

Recommended next prompt:

`Start Phase 5C actual backend auth/database foundation implementation`

