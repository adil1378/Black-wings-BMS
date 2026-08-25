# Phase 12B User Profile Resolution Implementation Plan

## 1. Phase 12B purpose

Phase 12B plans the concrete implementation steps for backend user profile resolution after validated JWT identity is available.

This phase is planning only. It does not implement code, create records, modify migrations, run tests, start servers, or inspect remote data.

## 2. Current auth/JWT/token-forwarding status

Current completed status:

- Frontend login works in the browser.
- Backend JWT validation foundation works.
- Frontend token forwarding foundation works.
- Manual browser verification passed.
- No token, cookie, Authorization header, or env value was exposed.

Current deferred status:

- User profile success flow is not implemented/verified with real user profile data.
- Workspace membership success flow is deferred.
- Workspace selector and business modules are deferred.

## 3. Current Phase 12A decisions

Phase 12A established:

- Backend should map validated JWT subject to `user_profiles.auth_user_id`.
- Backend must resolve user profile server-side.
- Backend must return only safe profile fields.
- Profile missing behavior must remain safe and non-crashing.
- Workspace membership remains separate and deferred.

## 4. Approved implementation scope for Phase 12C

Phase 12C should implement or confirm the minimal backend profile resolution path for `/api/v1/me`.

Allowed implementation scope for Phase 12C should be limited to:

- Inspecting existing backend profile resolution code.
- Confirming existing `auth_user_id` lookup behavior.
- Adjusting response/error handling only if needed.
- Adding focused tests for profile found and profile missing behavior.
- Preserving current JWT validation behavior.

Do not implement workspace success flow in Phase 12C.

## 5. Deferred scope

Deferred beyond Phase 12C:

- Creating profile rows.
- Modifying migrations.
- Running Supabase commands.
- Running migrations or seed data.
- Connecting to remote database manually.
- Workspace selector/list.
- Workspace membership success flow.
- Business modules.
- AI/RAG/memory/workflow/integration/billing/deployment UI.

## 6. Files likely to inspect in Phase 12C

Likely files to inspect:

- `services/api/app/dependencies/auth.py`
- `services/api/app/dependencies/context.py`
- `services/api/app/routers/v1/context.py`
- `services/api/app/core/config.py`
- `services/api/app/core/errors.py`
- `services/api/app/core/auth_context.py`
- `services/api/app/core/request_context.py`
- `services/api/app/core/database.py`
- `services/api/tests/*`
- Existing migration files for understanding only.

Note: the actual route path in the current backend is `app/routers/v1/context.py`, not `app/api/routes/v1/context.py`.

## 7. Files likely to modify in Phase 12C

Possible files to modify:

- `services/api/app/dependencies/context.py`
- `services/api/app/routers/v1/context.py`
- `services/api/app/core/errors.py` only if a clearer safe profile-missing response is needed.
- `services/api/tests/test_context_api.py`
- `services/api/tests/test_request_context.py`
- `docs/PHASE_12C_USER_PROFILE_RESOLUTION_IMPLEMENTATION_REPORT.md`

Avoid modifying production config, frontend code, migrations, or package files unless Phase 12C inspection proves a narrow need and the user approves.

## 8. User profile schema/table assumptions

Current planning assumptions:

- A `user_profiles` table exists or is planned.
- `user_profiles.auth_user_id` maps to Supabase Auth user id from JWT `sub`.
- Active profiles are filtered by active status and non-deleted state.
- Profile lookup should return a single active profile.
- Sensitive internal profile columns should not be returned.

Phase 12C should verify these assumptions from existing code and local migration files only.

## 9. Validated JWT identity input plan

Input source:

- `get_auth_context` validates the bearer token.
- `AuthContext.auth_user_id` stores the validated Supabase auth user id.
- Profile resolution should consume `AuthContext.auth_user_id` only.

The frontend must not provide profile id, profile status, role, permission, or workspace authority.

## 10. auth_user_id to profile lookup plan

Recommended lookup:

1. Receive `AuthContext` from JWT validation dependency.
2. Query `user_profiles` where `auth_user_id` equals `AuthContext.auth_user_id`.
3. Require active profile status.
4. Require `deleted_at is null` if soft delete exists.
5. Return safe `UserProfileContext` internally.
6. Fail safely if no row exists.

## 11. Profile found response plan

If profile is found, `/api/v1/me` should return a safe response matching or minimally extending the existing response contract.

Safe fields:

- Authenticated: true.
- Backend-resolved auth user id if already in contract.
- Profile id.
- Profile status.

Do not return:

- Tokens.
- Cookies.
- JWT claims.
- Service-role data.
- Internal permissions.
- Raw database rows.
- Sensitive profile attributes.

## 12. Profile missing response plan

If token is valid but no active profile exists, return safe profile-missing behavior.

Recommended behavior:

- Do not crash.
- Do not expose SQL/database internals.
- Do not expose JWT claims.
- Do not expose Supabase internals.
- Use current safe `missing_profile` behavior unless Phase 12C identifies a better existing pattern.

The frontend can later map this to a safe profile-missing/deferred state.

## 13. /api/v1/me behavior update plan

Planned `/api/v1/me` behavior:

- Missing token: safe `401`.
- Invalid or expired token: safe `401`.
- Valid token with missing profile: safe profile-missing response.
- Valid token with active profile: safe profile summary.

The endpoint should remain backend-authoritative.

## 14. Service-role key usage decision

Recommendation for Phase 12C:

- Do not introduce service-role key usage unless existing backend database strategy already requires it.
- Prefer current backend database access pattern if it already exists.
- Do not expose service role key to frontend.
- Do not print service role key.

Service-role usage should remain a later explicit decision if profile/database access cannot be handled by existing backend connection patterns.

## 15. Database access strategy

Recommended strategy:

- Reuse existing backend database dependency and connection approach.
- Test profile found/missing behavior using fake/mocked connections first.
- Avoid connecting to remote Supabase manually in implementation tests.
- Avoid new packages unless clearly required and separately approved.

## 16. Config/env dependency plan

Expected backend env dependencies may include:

- Existing DB connection configuration for backend database access.
- JWT validation config from Phase 11C.

Do not print env values.

Phase 12C should not modify env files. If missing config blocks local runtime verification, stop and report the needed variable names only.

## 17. Error handling plan

Safe error behavior:

- `401` for missing/invalid/expired token.
- Existing safe profile-missing response for valid token but no profile.
- Generic safe internal error for unexpected server failures.

Error responses must not include:

- Tokens.
- Cookies.
- Authorization headers.
- JWT claims.
- SQL details.
- Env values.
- Service-role key.
- DB URL.

## 18. Security/redaction rules

Rules for Phase 12C and later verification:

- Do not inspect or print real tokens.
- Do not inspect or print cookies.
- Do not print Authorization headers.
- Do not print JWT claims.
- Do not print env values.
- Do not print service-role key.
- Do not print JWT secret.
- Do not print DB URL.
- Do not trust frontend profile data.
- Backend remains profile authority.
- AI is not a superuser.

## 19. Tests needed for Phase 12C

Recommended tests:

- `/api/v1/me` with mocked valid auth and found profile returns safe response.
- `/api/v1/me` with mocked valid auth and missing profile returns safe profile-missing behavior.
- Inactive/deleted profile is rejected safely if schema supports those fields.
- Missing token still returns safe `401`.
- Invalid token still returns safe `401`.
- Response does not include token, cookie, Authorization header, JWT claims, service-role data, permission internals, or secrets.
- Workspace current behavior remains deferred/safe.
- `/health` remains unaffected.

Use fake/mocked data first.

## 20. Local verification plan for Phase 12D

After Phase 12C implementation and tests pass:

- Start backend locally.
- Start frontend locally if needed.
- Verify `/health` still works.
- Verify dashboard does not crash.
- Verify `/api/v1/me` behavior through app flow only.
- Confirm profile-missing or profile-found state is safe.
- Do not inspect tokens, cookies, headers, storage, or JWT claims.

## 21. Manual browser verification plan

Manual browser verification after implementation should record only safe visible states:

- Login success UI if user chooses to test with existing test user.
- Dashboard loads after login.
- Current User state is safe.
- Profile found or profile missing is safe.
- No token/cookie/header/env value is visible.
- Workspace remains deferred unless later implemented.

Do not share credentials, tokens, cookies, headers, JWT claims, or screenshots with sensitive data.

## 22. Workspace dependency notes

Workspace remains a separate authorization layer.

Profile resolution does not prove:

- Workspace membership.
- Workspace selection.
- Business permissions.
- Access to protected business data.

Workspace selector and workspace membership success flow should happen in later dedicated phases.

## 23. Risks/open questions

- Does the current test user have a matching `user_profiles` row?
- Should missing profile remain `403`, or should the API expose a more explicit profile-missing response contract?
- Is the current `/api/v1/me` response sufficient for frontend profile states?
- Should profile creation/linking be manual, admin-only, or part of onboarding later?
- Can local verification use mocked/fake DB only, or is a later user-approved local/remote DB verification needed?

## 24. Recommended Phase 12C gate

Recommended next gate:

`Phase 12C — User profile resolution implementation only.`
