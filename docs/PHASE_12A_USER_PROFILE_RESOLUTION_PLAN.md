# Phase 12A User Profile Resolution Plan

## 1. Phase 12A purpose

Phase 12A plans backend user profile resolution after successful frontend login, frontend token forwarding, and backend JWT validation.

This phase is planning only. It does not implement profile resolution, modify migrations, create users, inspect tokens, or connect to a remote database.

## 2. Current auth/token forwarding status

Current completed status:

- Backend JWT validation foundation is complete.
- Frontend token forwarding foundation is complete.
- User-side browser verification passed at safe visible-behavior level.
- Login succeeded in the browser UI.
- Token/cookie/header exposure was not observed.

Current deferred status:

- Backend profile success flow is not complete.
- Workspace membership success flow is not complete.
- Workspace selector and business modules remain deferred.

## 3. Why user profile resolution is needed

A validated JWT proves a Supabase Auth identity, but it does not by itself prove application profile state, workspace membership, or business permissions.

User profile resolution is needed so the backend can map a validated auth identity to an application-owned `user_profiles` record and return safe profile context to the frontend.

## 4. Current backend profile status

The backend already has a profile-resolution dependency shape that expects an authenticated identity and database connection.

Current behavior likely includes:

- Validated auth identity is represented as `AuthContext`.
- Profile lookup should use the auth user id from validated JWT identity.
- Missing profile currently maps to a safe backend error style.

Phase 12B should inspect the current implementation before changing anything.

## 5. Current database/profile table assumptions

Planning assumptions based on current architecture:

- Application profiles are stored in a `user_profiles` table or equivalent.
- `user_profiles.auth_user_id` maps to the Supabase Auth user id from JWT `sub`.
- Active profiles should be filtered by active status and non-deleted state.
- Sensitive profile columns should not be returned to the frontend.

These assumptions must be confirmed locally from existing code and migrations in Phase 12B before implementation.

## 6. Approved planning scope

Phase 12A plans:

- Profile identity source from validated JWT.
- Server-side profile lookup strategy.
- Safe profile-missing behavior.
- Safe profile-found response behavior.
- `/api/v1/me` authenticated response expectations.
- Tests needed for implementation.
- Manual verification approach after implementation.

## 7. Deferred scope

Deferred beyond Phase 12A:

- Implementing profile resolution changes.
- Creating profile records.
- Modifying migrations.
- Running Supabase commands.
- Running migrations or seed data.
- Inspecting remote database state.
- Workspace membership success flow.
- Workspace selector/list.
- Business modules.
- AI/RAG/memory/workflow/integration/billing/deployment UI.

## 8. Profile identity source from validated JWT

The backend should use the validated JWT subject as the profile lookup identity.

Identity source:

- Backend validates `Authorization: Bearer <token>`.
- Backend creates internal auth context from validated token subject.
- Profile lookup uses internal auth context only.

The frontend must not provide profile ids, role ids, permission ids, or business authorization claims as authority.

## 9. Server-side profile lookup strategy

Recommended lookup strategy:

1. Validate bearer token.
2. Extract internal auth user id from validated JWT subject.
3. Query application profile table by `auth_user_id`.
4. Require active, non-deleted profile.
5. Return only safe profile summary fields.
6. Fail safely if profile does not exist.

The backend should not trust frontend-provided profile data.

## 10. Supabase Auth user id to profile mapping plan

Recommended mapping:

- Supabase Auth user id from JWT `sub` maps to `user_profiles.auth_user_id`.

The profile row should be application-owned and should represent the user's Black Wings profile state.

Do not infer workspace permissions directly from Supabase Auth metadata in this phase.

## 11. Profile missing behavior plan

If the token is valid but no active profile exists, return a safe profile-missing state or safe backend error according to existing API style.

Recommended behavior:

- Do not crash.
- Do not expose database details.
- Do not expose JWT claims.
- Do not expose auth provider internals.
- Let frontend show a safe profile-deferred/profile-missing state.

Current `403` profile-missing behavior may be acceptable if it matches existing backend error style.

## 12. Profile found behavior plan

If an active profile exists, return only safe fields needed by the frontend.

Safe fields may include:

- Profile id.
- Profile status.
- Authenticated state.
- Backend-resolved auth user id only if already part of existing response contract.

Do not include:

- Tokens.
- Cookies.
- JWT claims.
- Service-role data.
- Internal permissions.
- Secret fields.
- Raw database connection details.

## 13. /api/v1/me authenticated response plan

Planned `/api/v1/me` behavior:

- Missing token: safe `401`.
- Invalid/expired token: safe `401`.
- Valid token with missing profile: safe profile-missing behavior.
- Valid token with active profile: safe authenticated profile response.

The existing response model should be preserved where possible to avoid unnecessary frontend churn.

## 14. Error handling plan

Safe error handling:

- `401` for missing, malformed, invalid, or expired token.
- `403` or current existing style for valid token but missing/inactive profile.
- Generic safe error for unexpected server failure.

Errors should not include:

- Token values.
- Authorization header values.
- JWT claims.
- Env values.
- Database URLs.
- SQL internals.
- Service-role key material.

## 15. Security and redaction rules

Strict rules:

- Do not print tokens.
- Do not print cookies.
- Do not print Authorization headers.
- Do not print JWT claims.
- Do not print env values.
- Do not print service-role key.
- Do not print JWT secret.
- Do not print DB URL.
- Do not expose raw profile database rows.
- Do not trust frontend-provided profile fields.
- AI is not a superuser.

## 16. Backend env dependency plan

Profile resolution may depend on backend database configuration already planned in prior phases.

Possible backend-only values:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY` if using Supabase service APIs later.
- `SUPABASE_DB_URL` if using direct database access.
- `SUPABASE_JWKS_URL` or `SUPABASE_JWT_SECRET` for token validation.

Do not print values in reports or logs.

## 17. Service-role key usage decision

Recommendation:

- Do not use service-role key for JWT validation itself.
- Use service-role key only if a later backend-only database/profile access strategy requires it.
- Prefer existing backend database access if already established.
- Never expose service-role key to frontend.

Phase 12B should inspect the existing backend database access pattern before deciding whether service-role usage is needed.

## 18. Database access strategy options

Possible strategies:

1. Existing direct database connection via configured DB URL.
2. Backend-only Supabase service client, if introduced later and approved.
3. Existing repository/dependency layer if already present.

Recommended near-term approach:

- Reuse existing backend database access patterns and test with mocked/fake connections first.
- Avoid introducing new packages or service-role behavior unless clearly required.

## 19. Tests needed for implementation phase

Phase 12B/12C tests should cover:

- Valid mocked auth context with found profile returns safe `/api/v1/me` response.
- Valid mocked auth context with missing profile returns safe profile-missing behavior.
- Inactive/deleted profile is rejected safely if current schema supports it.
- Missing/invalid token still returns safe `401`.
- Response does not include tokens, secrets, JWT claims, service-role data, or permission internals.
- Existing workspace missing behavior remains unchanged.
- `/health` remains unaffected.

Use fake/mocked data first. Real-token/profile testing should happen only after explicit approval.

## 20. Manual verification plan after implementation

After implementation and tests pass, manual verification should confirm:

- Logged-in browser flow still works.
- Dashboard loads after login.
- `/api/v1/me` can return safe profile-found or profile-missing state.
- No token/cookie/header/env value is visible.
- Workspace remains deferred unless explicitly implemented later.

Do not inspect browser storage, cookies, Authorization headers, or JWT claims.

## 21. Workspace dependency notes

Workspace membership is separate from profile resolution.

A resolved profile does not prove:

- Workspace membership.
- Workspace selection.
- Business permissions.
- Protected business data access.

Workspace selector and membership verification should be handled in later dedicated phases.

## 22. Risks/open questions

- Does the existing copied target database/env setup support local profile lookup without remote database inspection?
- Should missing profile remain `403`, or should the frontend receive a more explicit profile-missing state later?
- Is the current `/api/v1/me` response model sufficient for profile resolution success?
- Does a test user profile already exist, or will profile creation/linking need a later approved phase?
- Should profile auto-creation be avoided until workspace onboarding rules are planned?

## 23. Recommended Phase 12B gate

Recommended next gate:

`Phase 12B — User profile resolution implementation planning only.`
