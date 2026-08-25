# Phase 5A Backend Auth/Database Integration Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No backend code, frontend code, SQL, packages, Supabase commands, or remote database actions are created by this document.

## 1. Phase 5A Purpose

Phase 5A plans how the FastAPI backend will integrate safely with Supabase Auth and Supabase PostgreSQL.

The goal is to define the backend authentication, request context, user profile resolution, workspace membership resolution, database client, and authorization boundary before implementation begins.

Phase 5A does not implement backend integration.

## 2. Current Backend State

The backend currently has a minimal FastAPI foundation and Phase 2 structural boundary files.

Current backend intent:

- FastAPI is the backend service foundation.
- Backend authorization is the authority for business actions.
- Request context, auth context, and authorization boundaries exist as planning-safe structures.
- No real JWT validation exists yet.
- No real database client exists yet.
- No production APIs exist yet.
- No tenant database lookup exists yet.

## 3. Current Database / RLS State

Current database foundation:

- `business_workspaces`
- `user_profiles`
- `workspace_memberships`
- `roles`
- `permissions`
- `role_permissions`
- `membership_roles`

Current RLS foundation:

- RLS is enabled on all 7 tables.
- `public.current_user_profile_id()` exists locally.
- `public.is_active_workspace_member(uuid)` exists locally.
- 5 authenticated SELECT policies exist locally:
  - `user_profiles_select_own_policy`
  - `business_workspaces_select_member_policy`
  - `workspace_memberships_select_own_policy`
  - `roles_select_workspace_member_policy`
  - `membership_roles_select_own_policy`
- No normal-user INSERT/UPDATE/DELETE policies exist.
- No public/anonymous policies exist.
- Direct `permissions` and `role_permissions` visibility remains deferred.

Remote Supabase database has not been touched.

## 4. Backend Integration Goals

Backend integration should:

- Validate authenticated user identity server-side.
- Resolve the internal `user_profiles` record.
- Resolve active workspace membership server-side.
- Build a trusted request context.
- Enforce backend authorization for business actions.
- Use RLS as a database safety layer, not the full authorization system.
- Keep service-role access server-side only.
- Avoid trusting frontend workspace IDs without verification.
- Avoid exposing secrets.
- Prepare for later APIs without implementing business modules early.

## 5. Supabase Connection Strategy

The backend should support local development first.

Connection strategy:

- Use placeholder-only environment variables.
- Use a server-side database connection for backend operations.
- Keep frontend Supabase public variables separate from backend secret variables.
- Do not connect to remote Supabase until separately approved.

Potential backend connection modes:

- Direct PostgreSQL connection for backend database queries.
- Supabase client/server SDK for auth-related operations only if approved.
- JWKS/token validation endpoint for JWT validation if using Supabase Auth JWT verification.

Recommendation:

- Phase 5B should plan exact package choices before installing anything.
- Prefer direct database access for backend persistence and authorization reads.
- Use Supabase Auth JWT verification for identity, not business authorization.

## 6. Environment Variable Strategy

Environment variables should be placeholder-only until real secrets are approved.

Likely backend environment variables later:

- `SUPABASE_URL`
- `SUPABASE_JWT_ISSUER`
- `SUPABASE_JWKS_URL`
- `SUPABASE_DB_URL`
- `SUPABASE_SERVICE_ROLE_KEY`

Rules:

- Do not add real values to source control.
- Do not expose service-role keys to frontend code.
- Do not log secret values.
- Do not include secrets in RAG, memory, workflow definitions, workflow runs, audit records, or error responses.
- Do not use production values in local tests.

Phase 5B should decide whether `.env.example` needs placeholder updates before implementation.

## 7. JWT / Auth Token Validation Strategy

Backend must validate auth tokens server-side.

JWT validation should:

- Read `Authorization: Bearer <token>` from requests.
- Reject missing, malformed, expired, or invalid tokens.
- Validate issuer and signature using Supabase Auth configuration.
- Extract the Supabase Auth user ID from the token subject.
- Treat the auth user ID as identity only.

JWT validation must not:

- Treat frontend state as authority.
- Treat token claims as full business permissions.
- Allow AI or automation to bypass normal user authorization.
- Log raw tokens.

## 8. Request Context Strategy

Backend request context should include:

- Authenticated Supabase user ID.
- Internal `user_profile_id`.
- Requested workspace ID, if applicable.
- Active workspace membership ID, if applicable.
- Role/permission summary, if approved later.
- Request correlation ID.

Request context must be built server-side.

Frontend-provided workspace IDs may be accepted only as requested target context and must be verified against active membership before use.

## 9. User Profile Resolution Strategy

After JWT validation, the backend should resolve:

- `user_profiles.id`
- `user_profiles.auth_user_id`
- profile status
- profile deletion state

Rules:

- Profile must match the authenticated Supabase user ID.
- Profile must be active.
- Profile must not be soft-deleted.
- Missing profile should return a clear authentication/profile setup error.
- Disabled or deleted profile should be rejected.

Profile creation remains deferred unless separately approved.

## 10. Workspace Membership Resolution Strategy

For workspace-scoped requests, backend should resolve:

- `workspace_memberships.id`
- `workspace_memberships.workspace_id`
- `workspace_memberships.user_profile_id`
- membership status
- membership deletion state

Rules:

- Membership must belong to the authenticated user's active profile.
- Membership must match the requested workspace.
- Membership must be active.
- Membership must not be soft-deleted.
- Workspace must be active and not soft-deleted.

No workspace-scoped business action should proceed without verified active membership.

## 11. Backend Authorization Responsibility

Backend remains responsible for:

- Authenticating the user.
- Resolving request context.
- Verifying tenant/workspace access.
- Checking action-level authorization.
- Enforcing role/permission rules.
- Enforcing approval requirements.
- Enforcing payment/provider truth later.
- Enforcing AI/RAG/memory/workflow/integration/billing rules later.
- Redacting secrets.
- Returning safe errors.

RLS is not enough for business authorization.

## 12. RLS Responsibility Vs Backend Responsibility

RLS should:

- Prevent broad cross-tenant reads.
- Block public/anonymous database access.
- Hide soft-deleted records by default.
- Provide database-level defense in depth.

Backend should:

- Decide whether a business action is allowed.
- Validate workspace and membership context.
- Decide which role/permission checks apply.
- Control writes through server-side logic.
- Prevent high-risk actions without approval.
- Avoid exposing service-role power.

## 13. Service-Role Usage Rules

Service role must be treated as highly sensitive.

Rules:

- Server-side only.
- Never exposed to frontend.
- Never logged.
- Never included in API responses.
- Never included in docs with real values.
- Never stored in RAG, memory, workflow definitions, workflow runs, audit records, or test snapshots.
- Used only by backend code paths that enforce authorization first.

Service role can bypass RLS at the database level, so backend authorization discipline is mandatory.

## 14. Database Client Strategy

Phase 5B should decide the database client before installing packages.

Possible options:

- SQLAlchemy/SQLModel with PostgreSQL driver.
- Async SQLAlchemy with async PostgreSQL driver.
- Supabase Python client for selected Supabase operations.

Recommendation:

- Use an explicit backend database client for PostgreSQL reads needed by auth context.
- Keep the first implementation minimal.
- Do not add ORM models for all future modules yet.
- Do not create business APIs before auth/database foundation is ready.

## 15. API Dependency / Middleware Plan

FastAPI should use dependency or middleware boundaries for:

- JWT extraction.
- JWT validation.
- Current user profile resolution.
- Workspace membership resolution.
- Request context creation.
- Authorization checks.

Likely dependency layers later:

- `get_auth_context`
- `get_request_context`
- `require_workspace_membership`
- `require_permission`

Phase 5B should implement only the minimum foundation approved for backend auth/database integration.

## 16. Error Handling Strategy

Errors should be safe and consistent.

Recommended error types:

- Missing authentication token.
- Invalid authentication token.
- Profile not found.
- Profile disabled or deleted.
- Workspace not found.
- Membership not found.
- Membership inactive.
- Permission denied.

Rules:

- Do not leak secrets.
- Do not leak raw JWTs.
- Do not expose internal database details.
- Do not reveal cross-tenant record existence unnecessarily.
- Use clear status codes and safe messages.

## 17. Security And Secret-Safety Rules

Security rules:

- AI is not a superuser.
- Frontend is not authority.
- Backend authorizes business actions.
- Business workspace is the tenant boundary.
- Backend must not trust frontend workspace IDs blindly.
- Backend must validate authenticated user identity.
- Backend must resolve user profile and membership safely.
- Service role must never reach frontend code.
- Secrets must never be logged or stored in generated content.
- Remote Supabase actions require separate approval.

## 18. Local Testing Strategy

Phase 5B local tests should verify:

- Missing token is rejected.
- Invalid token is rejected.
- Valid token resolves expected auth identity.
- Missing profile is rejected safely.
- Disabled/deleted profile is rejected.
- Active profile resolves correctly.
- Missing workspace membership is rejected.
- Inactive/deleted membership is rejected.
- Active membership resolves request context.
- No secrets appear in logs or errors.

Tests should remain local-only until remote database use is separately approved.

## 19. Files Likely Needed In Phase 5B

Likely backend files:

- `services/api/app/core/config.py`
- `services/api/app/core/database.py`
- `services/api/app/core/auth_context.py`
- `services/api/app/core/request_context.py`
- `services/api/app/core/authorization.py`
- `services/api/app/core/errors.py`
- `services/api/app/dependencies/auth.py`
- `services/api/app/dependencies/context.py`

Likely test files:

- `services/api/tests/`
- focused tests for auth/context resolution if the backend test setup is approved

Likely config/docs updates:

- `.env.example` placeholder updates, if approved
- `services/api/README.md` implementation notes, if approved

Package additions may be needed later, but no packages are approved in Phase 5A.

## 20. What Must Remain Deferred

Deferred:

- Real backend implementation.
- Package installation.
- Remote Supabase connection.
- Production database access.
- Business APIs.
- Frontend auth flow.
- Frontend protected pages.
- Database schema changes.
- New migrations.
- Seed data.
- RLS expansion.
- Permission summary APIs.
- Admin/team management.
- AI Orchestrator.
- RAG.
- Memory.
- Workflows.
- Integrations.
- Billing.
- Deployment.

## 21. Risks / Open Questions

Risks:

- Choosing the wrong database client could create churn.
- Service-role usage can bypass RLS if backend authorization is incomplete.
- JWT validation must be implemented carefully to avoid accepting invalid tokens.
- Local-only assumptions must not leak into production configuration.
- Error messages may accidentally reveal cross-tenant existence.

Open questions:

- Should Phase 5B use direct PostgreSQL access, Supabase Python client, or both?
- Should JWT validation use JWKS directly or a Supabase-supported helper?
- Should the first backend integration use sync or async database access?
- Should profile auto-creation remain deferred or be planned soon?
- Should `.env.example` receive backend placeholders in Phase 5B?

## 22. Recommended Phase 5B Implementation Gate

Recommended next gated phase:

Phase 5B - Backend Auth/Database Integration Implementation Planning Only

Phase 5B should decide:

- exact package/dependency strategy
- exact files to create or modify
- exact environment placeholders
- local test approach
- whether implementation should remain planning-only or begin after approval

Recommended next prompt:

`Start Phase 5B backend auth/database integration implementation planning only`

