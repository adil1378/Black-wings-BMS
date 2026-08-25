# Phase 12D User Profile Resolution Local Verification Plan

## 1. Phase 12D purpose

Phase 12D plans safe local verification for backend user profile resolution through the existing frontend/backend app flow.

This phase is planning only. It does not start servers, run tests, inspect tokens, inspect browser storage, connect to a database, or modify code.

## 2. Current Phase 12C implementation status

Phase 12C is complete.

Current status:

- Existing backend resolver maps `AuthContext.auth_user_id` to `user_profiles.auth_user_id`.
- Existing backend resolver requires active/non-deleted profile rows.
- Route-level tests confirm `/api/v1/me` returns safe profile data when a profile is found.
- Route-level tests confirm `/api/v1/me` returns safe `403` profile-missing behavior when no profile exists.
- Backend pytest passed: `43 passed`.

## 3. What profile resolution can verify safely now

A later execution phase can safely verify:

- Backend starts.
- Frontend starts.
- Dashboard loads.
- Login page loads.
- User can log in manually in browser without sharing credentials.
- Dashboard loads after login.
- `/api/v1/me` behavior remains safe through app flow.
- Profile found or profile missing is handled safely.
- No token/cookie/header/env value is exposed in UI.

## 4. What must remain deferred

Deferred:

- Direct authenticated backend API testing outside app flow.
- Browser storage inspection.
- Request header inspection.
- Token/cookie/JWT claim inspection.
- Remote database inspection.
- Profile row creation/linking.
- Workspace membership success flow.
- Workspace selector/list.
- Business modules.
- Supabase commands, migrations, or seed data.

## 5. Local backend startup plan

For the later Phase 12E execution gate, start backend from:

`C:\Users\Adil\projects\black-wings\services\api`

Command:

```powershell
..venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

If that relative path does not resolve, use the local venv path:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

## 6. Local frontend startup plan

For the later Phase 12E execution gate, start frontend from:

`C:\Users\Adil\projects\black-wings`

Command:

```powershell
npm.cmd --prefix apps/web run dev
```

Open:

- `http://localhost:3000`
- `http://localhost:3000/login`

## 7. Browser logged-out verification plan

Logged-out dashboard verification should confirm:

- Dashboard loads.
- No blank page.
- No crash.
- Current User shows unauthenticated or safe equivalent.
- Current Workspace shows missing/deferred or safe equivalent.
- Backend Health shows online if backend is running.
- No token/cookie/header/env value appears in UI.

## 8. Browser logged-in verification plan

Logged-in verification should be user-side only.

The user may enter existing Supabase test user credentials directly in the browser.

After login:

- Return manually to `http://localhost:3000` if needed.
- Confirm dashboard loads.
- Confirm user/profile state is safe.
- Confirm workspace remains deferred if no workspace is selected.
- Confirm no token/cookie/header/env value is visible.

Do not share credentials, tokens, cookies, headers, storage, JWT claims, or screenshots with sensitive data.

## 9. /api/v1/me expected safe behavior

Expected safe outcomes through app flow:

- Missing token: safe unauthenticated state.
- Invalid/expired token: safe unauthenticated/auth-error state.
- Valid token with matching profile: safe profile found state.
- Valid token without matching profile: safe profile missing state.

Do not test `/api/v1/me` directly with copied tokens.

## 10. Profile found expected behavior

If an active profile row exists for the logged-in Supabase user:

- Dashboard may show authenticated/profile-safe state.
- Profile id may be visible if already part of the safe UI contract.
- No token, cookie, Authorization header, JWT claim, permission internals, or secret should be visible.

Safe label:

- `PROFILE_FOUND_SAFE`

## 11. Profile missing expected behavior

If no active profile row exists for the logged-in Supabase user:

- Dashboard should remain safe.
- Profile missing/deferred behavior is acceptable.
- No crash should occur.
- No SQL/database/internal details should be exposed.

Safe label:

- `PROFILE_MISSING_SAFE`

## 12. Workspace deferred expected behavior

Workspace membership success remains deferred.

Acceptable outcomes:

- Workspace missing/deferred state.
- Workspace invalid/deferred state if applicable.
- No workspace selector.
- No business modules.
- No protected business data.

Safe label:

- `WORKSPACE_DEFERRED`

## 13. Console safety checklist

Console verification should remain high-level.

Allowed:

- Confirm no blocking runtime error.
- Report safe error category only.

Not allowed:

- Copy tokens.
- Copy cookies.
- Copy Authorization headers.
- Copy JWT claims.
- Copy env values.
- Copy request headers.
- Copy sensitive backend response bodies.

## 14. Network safety restrictions

Do not inspect or copy:

- Request headers.
- Authorization header.
- Cookies.
- Payloads that may contain tokens.
- JWT claims.
- Sensitive response bodies.

If Network tab is used at all, report only safe status categories such as:

- request attempted
- `200`
- `400`
- `401`
- `403`
- `404`
- failed

## 15. Token/cookie/header/storage inspection restrictions

Do not inspect:

- localStorage.
- sessionStorage.
- cookies.
- Authorization headers.
- access tokens.
- refresh tokens.
- bearer tokens.
- JWT claims.
- Supabase persisted session entries.

Do not report token fragments, masked tokens, first/last characters, token lengths, cookie values, or header values.

## 16. Expected acceptable result labels

Use safe labels only:

- `LOGGED_OUT_SAFE`
- `LOGIN_SUCCESS_UI_ONLY`
- `DASHBOARD_LOGGED_IN_SAFE`
- `BACKEND_AUTH_ATTEMPT_SAFE`
- `PROFILE_FOUND_SAFE`
- `PROFILE_MISSING_SAFE`
- `WORKSPACE_DEFERRED`
- `NO_TOKEN_EXPOSURE`
- `NO_BLOCKING_RUNTIME_ERROR`
- `BLOCKED_BY_STARTUP_ERROR`
- `BLOCKED_BY_RUNTIME_ERROR`

## 17. Blocking failure signs

Blocking failures:

- Backend cannot start.
- Frontend cannot start.
- Dashboard is blank.
- Login page is blank.
- Page crashes.
- Token appears in UI or console.
- Cookie appears in UI or console.
- Authorization header appears in UI or console.
- Env value or secret appears in UI or console.
- SQL/database internals appear in UI.
- Repeated blocking runtime error prevents dashboard load.

## 18. Exact user-side manual steps

For Phase 12E execution, the user should:

1. Start backend locally.
2. Start frontend locally.
3. Open `http://localhost:3000`.
4. Confirm logged-out dashboard is safe.
5. Open `http://localhost:3000/login`.
6. Enter existing test user credentials directly in browser only.
7. Confirm login success UI.
8. Return manually to `http://localhost:3000`.
9. Confirm dashboard loads after login.
10. Confirm profile found or profile missing state is safe.
11. Confirm workspace remains deferred.
12. Confirm no token/cookie/header/env value is visible.
13. Stop backend and frontend after verification.

## 19. What user should report back

User should report only:

1. Did backend start? yes/no
2. Did frontend start? yes/no
3. Did dashboard load logged out? yes/no
4. Did login page load? yes/no
5. Did login show success? yes/no
6. Did dashboard load after login? yes/no
7. Profile result label: `PROFILE_FOUND_SAFE` or `PROFILE_MISSING_SAFE`
8. Workspace result label: `WORKSPACE_DEFERRED` or safe equivalent
9. Was any token/cookie/header visible in UI? yes/no
10. Any blocking runtime error? yes/no with safe summary only
11. Final safe labels observed

## 20. What user must not share

Do not share:

- Credentials.
- Passwords.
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
- Request headers.
- Browser storage contents.
- Screenshots containing sensitive data.

## 21. Risks/open questions

- Profile found may not appear unless the database already has a matching active profile row for the logged-in Supabase user.
- Profile missing is acceptable and likely if no profile row exists yet.
- Real profile row creation/linking remains deferred.
- Workspace membership remains deferred even if profile is found.
- Browser verification must stay behavior-level and avoid token/header/storage inspection.

## 22. Recommended Phase 12E gate

Recommended next gate:

`Phase 12E — User profile resolution local verification execution only.`
