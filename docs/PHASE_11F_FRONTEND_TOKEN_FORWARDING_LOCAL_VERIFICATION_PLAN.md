# Phase 11F Frontend Token Forwarding Local Verification Plan

## 1. Phase 11F purpose

Phase 11F plans safe local verification for the frontend token forwarding foundation added in Phase 11E.

This phase is planning only. It does not start servers, inspect tokens, inspect browser storage, test real authenticated backend APIs, or modify code.

## 2. Current frontend token forwarding status

Phase 11E completed the frontend token forwarding foundation.

Current behavior:

- Dashboard retrieves the Supabase access token through the existing auth helper.
- Dashboard forwards the token to `/api/v1/me` only when a token exists.
- Dashboard forwards the token to `/api/v1/workspaces/current` only when a token exists.
- Dashboard does not create fake tokens.
- Missing-token behavior remains safe and unauthenticated.

## 3. Current backend JWT validation status

Phase 11C completed the backend JWT validation foundation.

Current backend behavior:

- Parses only `Authorization: Bearer <token>`.
- Prefers Supabase JWKS validation when configured.
- Supports JWT secret fallback for local development when configured.
- Fails closed with safe `401` behavior.
- Backend pytest passed with fake/mocked-token coverage.

Real-token backend API verification is still deferred.

## 4. What can be verified safely now

Safe verification can confirm:

- Frontend and backend start locally.
- Dashboard loads without crashing.
- Logged-out dashboard remains safe.
- Logged-in dashboard does not expose tokens.
- UI displays safe backend/profile/workspace states.
- Console has no blocking runtime errors.
- Expected missing profile/workspace or auth-safe states do not block the page.

## 5. What must not be verified yet

Do not verify yet:

- Raw token values.
- Authorization header contents.
- Browser local storage/session storage/cookies.
- JWT claims.
- Backend protected business APIs.
- Workspace membership success.
- Business module access.
- Service-role behavior.

## 6. Local server startup plan

When Phase 11G is approved, use the canonical target folder only.

Backend startup from:

`C:\Users\Adil\projects\black-wings\services\api`

Command:

`..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001`

If the relative venv command does not resolve in this folder, use the local venv path that previously worked:

`.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001`

Frontend startup from:

`C:\Users\Adil\projects\black-wings`

Command:

`cmd.exe /c "npm.cmd --prefix apps/web run dev"`

Stop both servers after verification.

## 7. Browser manual verification plan

Use the real browser for manual confirmation.

Routes to open:

- `http://localhost:3000`
- `http://localhost:3000/login`

Recommended flow:

1. Open dashboard while logged out.
2. Confirm safe logged-out state.
3. Open login page.
4. User manually logs in with existing test user credentials without sharing credentials.
5. Return to dashboard manually if needed.
6. Confirm dashboard does not expose tokens and handles authenticated-capable requests safely.

## 8. Logged-out dashboard expected behavior

Expected logged-out behavior:

- Dashboard loads.
- Backend Health may show online if backend is running.
- Current User shows unauthenticated.
- Current Workspace shows workspace missing.
- Login/signup links remain visible.
- No token, cookie, Authorization header, or secret is visible.
- No workspace selector or business modules appear.

## 9. Logged-in dashboard expected behavior

Expected logged-in behavior after manual browser login:

- Dashboard loads without crashing.
- Auth helper can retrieve session internally.
- Dashboard can attempt authenticated-capable backend context requests.
- Tokens are not visible.
- Backend may still return safe profile-missing, unauthenticated/auth-error, workspace-missing, or workspace-invalid states depending on JWT/profile/workspace readiness.
- Missing profile/workspace success is not a Phase 11F failure.

## 10. Safe backend response expectations

Safe acceptable backend/UI outcomes:

- `200` health response.
- `401` if token is missing, invalid, expired, or backend validation config is incomplete.
- `400` workspace missing when no workspace header is selected.
- `403` profile or workspace membership missing later.
- Safe network/offline state if backend is not running.

Do not treat profile/workspace missing as a blocking failure in this phase.

## 11. Console safety checklist

Console check should confirm:

- No blocking runtime crash.
- No token values printed.
- No Authorization headers printed.
- No cookies printed.
- No Supabase env values printed.
- No service-role key, JWT secret, or DB URL printed.

Expected non-blocking HTTP errors may appear and should be categorized safely.

## 12. Network tab safety restrictions

If using the browser Network tab, do not open or copy request headers, response tokens, cookies, JWTs, or storage values.

Allowed safe observations:

- Request path only.
- HTTP status only.
- Whether page still works.

Do not screenshot or paste headers.

## 13. Token/cookie/storage inspection restrictions

Do not inspect:

- Access tokens.
- Refresh tokens.
- Cookies.
- Local storage.
- Session storage.
- Supabase persisted session entries.
- JWT claims.

Do not report token fragments, masked tokens, token length, first/last characters, or cookie names/values.

## 14. Expected non-blocking errors

Expected non-blocking errors may include:

- `401` from `/api/v1/me` if backend validation config or profile flow is not ready.
- `400` from `/api/v1/workspaces/current` because workspace selector/header is deferred.
- Network/offline errors if backend is intentionally stopped.
- `/favicon.ico` 404.

These do not fail Phase 11F/11G unless they crash the page or expose sensitive data.

## 15. Blocking failure signs

Blocking failure signs:

- Blank page.
- Page crash.
- Repeated unhandled runtime error.
- Token or cookie visible in UI or console.
- Authorization header printed in console or report.
- Real secret or env value exposed.
- Login no longer works at all due to token-forwarding changes.
- Dashboard cannot render in logged-out mode.

## 16. Exact user-side steps

For Phase 11G execution, the user should:

1. Start backend locally.
2. Start frontend locally.
3. Open `http://localhost:3000` while logged out or after signing out if needed.
4. Confirm logged-out dashboard state is safe.
5. Open `http://localhost:3000/login`.
6. Type existing test user credentials directly in the browser.
7. Do not paste credentials into chat.
8. Confirm login result safely.
9. Return to dashboard.
10. Confirm no tokens, cookies, Authorization headers, or env values are visible.
11. Record only safe UI states and safe HTTP status categories if visible.
12. Stop servers after verification.

## 17. What user should report back

Safe report format:

- Backend started: yes/no.
- Frontend started: yes/no.
- Dashboard loaded logged out: yes/no.
- Login attempted: yes/no.
- Login result category: success/failure/safe error category.
- Dashboard loaded after login: yes/no.
- Current User visual state: safe label only.
- Current Workspace visual state: safe label only.
- Tokens shown: no.
- Cookies shown: no.
- Authorization headers shown: no.
- Env values shown: no.
- Blocking errors: yes/no, safe summary only.

## 18. What user must not share

The user must not share:

- Email/password credentials.
- Access tokens.
- Refresh tokens.
- Bearer tokens.
- Cookies.
- Authorization headers.
- JWT claims.
- Supabase env values.
- Service-role key.
- JWT secret.
- DB URL.
- Database password.
- Screenshots that expose any of the above.

## 19. Risks/open questions

- Backend JWT validation may need exact Supabase issuer/JWKS configuration before real-token backend success works.
- Valid token may still produce profile-missing behavior because profile resolution is deferred.
- Workspace request may still produce workspace-missing behavior because workspace selector/header is deferred.
- Post-login redirect/refresh flow is not implemented yet, so the user may need to navigate manually back to dashboard.
- Browser console/network checks must avoid exposing token-bearing headers.

## 20. Recommended Phase 11G gate

Recommended next gate:

`Phase 11G — Frontend token forwarding local verification execution only.`
