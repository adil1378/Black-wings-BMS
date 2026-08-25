# Phase 11D Frontend Token Forwarding Implementation Plan

## 1. Phase 11D purpose

Phase 11D plans the frontend token forwarding implementation that will allow the browser session created by Supabase Auth to be sent to the backend as an `Authorization: Bearer <token>` header.

This phase is planning only. It does not implement token forwarding, does not inspect tokens, and does not test authenticated backend APIs.

## 2. Current backend JWT validation status

Phase 11C completed the backend JWT validation foundation.

Current backend capabilities:

- Safe `Authorization: Bearer <token>` parsing.
- Supabase JWKS validation path preferred when configured.
- JWT secret fallback path available for local development when configured.
- Fail-closed `401` behavior for missing, malformed, invalid, and expired tokens.
- Fake/mocked-token tests only.
- Backend tests passed: `41 passed`.

Current backend limitations:

- No real token backend verification has been performed yet.
- User profile resolution success is still deferred.
- Workspace membership verification success is still deferred.

## 3. Current frontend auth/session status

The frontend Auth UI foundation exists and has been manually verified.

Current frontend status:

- `/login`, `/signup`, and `/forgot-password` routes exist.
- Supabase frontend env values are present locally.
- Auth configured-state visual verification passed.
- A real frontend login test with an existing Supabase test user returned `SUCCESS_SESSION_CREATED`.
- Frontend token forwarding to backend is not implemented yet.
- Post-login dashboard authenticated flow is not implemented yet.

## 4. Why token forwarding is needed

Frontend Supabase login proves the browser can establish a Supabase session, but it does not prove backend authorization.

Token forwarding is needed so the backend can independently validate the user identity before returning authenticated context, profile data, workspace data, or protected business data.

The backend remains the authority. The frontend session is only an input to backend validation.

## 5. Approved planning scope

Phase 11D plans:

- How the frontend retrieves the Supabase access token safely.
- How the frontend API client attaches `Authorization: Bearer <token>` only when a token exists.
- How dashboard context calls should behave with and without a token.
- How to avoid token logging and browser-storage inspection.
- What files are likely to change in Phase 11E.
- What tests/checks should be run after implementation.

## 6. Deferred scope

Deferred beyond Phase 11D:

- Implementing token forwarding.
- Real authenticated backend API tests.
- Token inspection or token printing.
- Frontend post-login redirect flow.
- Backend profile success flow.
- Workspace selector/list.
- Workspace membership success flow.
- Business modules.
- AI/RAG/memory/workflow/integration/billing/deployment UI.

## 7. Supabase session access token retrieval plan

Phase 11E should retrieve the access token through the existing frontend Supabase client/session helper.

Planned approach:

- Use Supabase client session APIs, such as `auth.getSession()`.
- Read only whether an access token is available for request forwarding.
- Do not print the token.
- Do not inspect browser local storage, session storage, or cookies.
- Do not manually store tokens in `localStorage`.
- Do not create fake tokens.

If no session or token exists, the frontend should treat the user as safely unauthenticated.

## 8. Frontend API client Authorization header plan

Phase 11E should update the frontend API client so request helpers can attach an Authorization header only when a token is present.

Planned behavior:

- Existing public/unauthenticated calls should still work without a token when appropriate.
- Authenticated-capable calls should request the current session token through a helper.
- If a token is available, send:
  - `Authorization: Bearer <token>`
- If no token is available, omit the Authorization header.
- Never log the Authorization header.
- Never expose the token in UI state or errors.

## 9. Token forwarding lifecycle plan

Recommended lifecycle:

1. Page/dashboard loads.
2. Frontend reads current Supabase session through helper.
3. API context calls request a token if one exists.
4. API client attaches Authorization header only for that request.
5. Backend validates token independently.
6. Backend response determines frontend state.

Expected state outcomes:

- No token: unauthenticated state.
- Invalid/expired token: safe unauthenticated or auth error state.
- Valid token but missing profile: safe profile-missing state later.
- Valid token but missing workspace: safe workspace-missing or workspace-invalid state later.

## 10. Dashboard authenticated request plan

The dashboard should remain safe and display-oriented.

Phase 11E may update dashboard data loading so it can:

- Detect whether Supabase session exists through the auth helper.
- Call `/api/v1/me` with Authorization header if token exists.
- Continue calling backend health without requiring auth.
- Keep safe unauthenticated display when no token exists.
- Keep deferred messaging visible.

The dashboard should not become the authority for permissions.

## 11. /api/v1/me authenticated call plan

Planned `/api/v1/me` behavior after frontend token forwarding:

- With no token: backend returns safe `401`; frontend shows unauthenticated/auth-safe state.
- With invalid or expired token: backend returns safe `401`; frontend shows unauthenticated/auth-error state.
- With valid token but missing profile: backend may return safe profile-missing behavior in a later phase.
- With valid token and profile support later: backend returns authenticated profile context.

Phase 11E should not assume profile success is available.

## 12. /api/v1/workspaces/current authenticated call plan

Planned `/api/v1/workspaces/current` behavior after frontend token forwarding:

- With no token: safe unauthenticated/auth-error state.
- With token but no workspace header: safe workspace-missing state.
- With invalid workspace header: safe workspace-invalid state.
- With valid token and workspace header but no membership: safe unauthorized or missing-membership state later.

Workspace selector and workspace success flow remain deferred.

## 13. Safe unauthenticated fallback plan

Missing token should not be treated as an application crash.

Frontend should:

- Omit Authorization header when no token exists.
- Show safe unauthenticated state.
- Keep login/signup navigation available.
- Avoid raw backend error bodies in the UI.
- Avoid exposing implementation details.

## 14. Token redaction/logging rules

Strict rules:

- Do not print access tokens.
- Do not print refresh tokens.
- Do not print bearer headers.
- Do not print cookies.
- Do not print Supabase env values.
- Do not print masked token fragments.
- Do not print token first/last characters.
- Do not print token lengths.
- Do not include tokens in docs, reports, UI errors, console logs, or tests.

## 15. Browser storage/token inspection restrictions

Phase 11E and later verification must not inspect browser local storage, session storage, cookies, or Supabase storage entries for token values.

Allowed checks should be behavior-based:

- Was a request attempted?
- Did backend return safe status?
- Did UI show safe state?
- Were credentials/tokens/cookies not printed?

## 16. Error handling plan

Frontend error handling should map backend/auth states safely:

- `401`: unauthenticated or auth error.
- `403`: unauthorized or profile/workspace permission missing later.
- `400` workspace header errors: workspace missing or workspace invalid.
- Network failure: backend offline/error state.
- Unknown error: safe generic error state.

UI should not display raw sensitive error bodies.

## 17. Loading/session refresh plan

Phase 11E should handle loading states explicitly:

- Session loading.
- API request loading.
- Backend health loading.
- Current user loading.
- Workspace loading.

If Supabase refreshes a session internally, frontend should use Supabase client APIs and avoid manual token storage.

## 18. Files likely to modify in Phase 11E

Likely files:

- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/context.ts`
- `apps/web/src/lib/auth/auth-client.ts`
- `apps/web/src/lib/auth/supabase-client.ts`
- `apps/web/src/app/page.tsx`
- `apps/web/src/lib/dashboard/context-state.ts`
- `apps/web/src/lib/api/types.ts`
- `apps/web/README.md`

## 19. Files likely to create in Phase 11E

Possible files:

- `docs/PHASE_11E_FRONTEND_TOKEN_FORWARDING_IMPLEMENTATION_REPORT.md`

No new auth route is expected for Phase 11E unless implementation discovery proves a small helper file is cleaner.

## 20. Test/check strategy for Phase 11E

Recommended checks after implementation:

- Frontend build: `npm.cmd --prefix apps/web run build`
- Existing frontend test command if available: `npm.cmd --prefix apps/web test`
- Backend pytest to ensure no backend regression: `.\.venv\Scripts\python.exe -m pytest` from `services/api`

Testing should use safe behavior only.

Do not print tokens or inspect browser storage.

## 21. Manual verification plan for Phase 11F

Phase 11F should verify behavior manually after implementation:

- Start backend locally.
- Start frontend locally.
- Confirm logged-out dashboard remains safe.
- User logs in manually in browser without sharing credentials.
- Frontend calls backend with token implicitly.
- Backend response is observed only through safe UI/result categories.
- No token, cookie, Authorization header, or env value is printed.

Real-token backend verification should be behavior-based and explicitly approved.

## 22. Backend profile dependency notes

A successful backend JWT validation proves identity only.

It does not prove:

- A user profile row exists.
- The profile is active.
- The user has business permissions.

Profile resolution remains backend-owned and should be implemented in a later phase if current profile lookup is incomplete for real users.

## 23. Workspace dependency notes

Workspace state remains separate from login and token validation.

A valid token does not prove:

- Workspace selection.
- Workspace membership.
- Workspace authorization.
- Permission to access business data.

Workspace selector/list and membership success flow remain deferred.

## 24. Risks/open questions

- Whether the current frontend API client should retrieve token per request or receive token from a higher-level context.
- How to represent profile-missing UI once backend validates a real token.
- Whether `/api/v1/me` should distinguish invalid token from profile missing in the current response model.
- Whether current Supabase session helper needs a small no-throw wrapper for token retrieval.
- How post-login redirect should work after token forwarding is confirmed.

## 25. Recommended Phase 11E gate

Recommended next gate:

`Phase 11E — Frontend token forwarding implementation only.`
