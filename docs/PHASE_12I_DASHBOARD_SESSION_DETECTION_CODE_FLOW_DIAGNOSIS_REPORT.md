# Phase 12I Dashboard Session Detection Code-Flow Diagnosis Report

## 1. Files inspected

- `apps/web/src/app/page.tsx`
- `apps/web/src/lib/auth/auth-client.ts`
- `apps/web/src/lib/auth/supabase-client.ts`
- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/context.ts`
- `apps/web/src/lib/dashboard/context-state.ts`
- `apps/web/src/lib/api/types.ts`
- `docs/PHASE_11E_FRONTEND_TOKEN_FORWARDING_IMPLEMENTATION_REPORT.md`
- `docs/PHASE_12F_USER_SIDE_PROFILE_RESOLUTION_BROWSER_VERIFICATION_REPORT.md`

## 2. Dashboard session detection flow summary

The dashboard is a client component.

Current flow in `apps/web/src/app/page.tsx`:

1. Component mounts.
2. A single `useEffect` runs once because its dependency array is empty.
3. The effect calls `getHealth()` and `getCurrentAccessToken()` in parallel.
4. If an access token exists, dashboard calls:
   - `getCurrentUserContext(accessToken)`
   - `getCurrentWorkspaceContext({ token: accessToken })`
5. If no access token exists, dashboard uses synthetic local fallback results:
   - user: unauthenticated
   - workspace: workspace missing
6. The effect does not subscribe to auth state changes.
7. The effect does not re-check session on focus, visibility change, route return, or login completion.

## 3. Login/session helper flow summary

`apps/web/src/lib/auth/auth-client.ts` provides:

- `signInWithEmailPassword`
- `signUpWithEmailPassword`
- `requestPasswordReset`
- `getCurrentSessionSummary`
- `getCurrentAccessToken`

`signInWithEmailPassword` signs in through Supabase and returns `Signed in successfully.` when Supabase does not return an error.

`getCurrentSessionSummary` calls Supabase `auth.getSession()` and returns authenticated only when a session access token exists.

No token values are printed by the helper.

## 4. Token retrieval flow summary

`getCurrentAccessToken` is a safe wrapper around `getCurrentSessionSummary`.

Current behavior:

- Returns the access token when `getCurrentSessionSummary()` reports authenticated.
- Returns `null` when no session exists or session retrieval fails.
- Does not distinguish between:
  - auth client not configured
  - no session
  - session retrieval error
  - session not ready yet

This is safe, but the dashboard currently treats `null` as final unauthenticated state for that one load cycle.

## 5. API client token forwarding flow summary

`apps/web/src/lib/api/client.ts` already supports optional token forwarding.

Current behavior:

- `buildHeaders` sets `Authorization: Bearer <token>` only when `options.token` exists.
- `X-Workspace-Id` behavior remains separate.
- No Authorization header is logged.
- API errors map HTTP status into safe error codes.

`apps/web/src/lib/api/context.ts` passes the optional token through to `/api/v1/me` and `/api/v1/workspaces/current`.

Token forwarding is structurally implemented, but only triggers if the dashboard obtains a token during its one-shot load effect.

## 6. Dashboard state mapping summary

`apps/web/src/lib/dashboard/context-state.ts` currently supports:

- `loading`
- `unauthenticated`
- `authenticated_with_profile`
- `workspace_missing`
- `workspace_invalid`
- `workspace_verified`
- `error`

For `/api/v1/me`:

- Success maps to `authenticated_with_profile`.
- `unauthenticated` maps to `unauthenticated`.
- All other errors map to generic `error`.

The state model does not currently distinguish:

- no frontend session
- frontend session exists but backend rejected token
- frontend session exists but backend profile is missing
- frontend session exists but backend auth attempt failed

## 7. Backend response mapping summary

`apps/web/src/lib/api/client.ts` maps:

- `401` -> `unauthenticated`
- `403` -> `forbidden`
- `400` with required message -> `workspace_missing`
- `400` with valid UUID message -> `workspace_invalid`
- `404` -> `not_found`
- network failure -> `network_error`

Profile missing currently comes from backend as safe `403` with message `Active user profile was not found.`. The frontend maps all `403` responses to `forbidden`, and `mapMeResultToDashboardState` maps that to generic `error`.

This means profile missing would not show as unauthenticated if backend was reached and returned `403`; it would show as error. Since the user observed Unauthenticated, the more likely path is that the dashboard did not obtain a token and used the synthetic unauthenticated fallback, or backend returned `401`.

## 8. Most likely root cause

Most likely root cause:

The dashboard performs a one-shot session/token check on mount and has no auth-state listener, explicit refresh, or session re-check after successful login. After login, the dashboard can continue to show or re-enter the synthetic unauthenticated fallback when `getCurrentAccessToken()` returns `null` during that load cycle or when the dashboard route is restored without rerunning context loading.

Secondary issue:

The frontend state model does not yet distinguish session-present/profile-missing from no-session unauthenticated. Even after session detection is fixed, backend profile missing may map to generic error unless frontend mapping is extended.

## 9. Evidence from code

Evidence:

- `apps/web/src/app/page.tsx` uses `useEffect(..., [])`, so context loading runs only once per component mount.
- The dashboard does not call Supabase `onAuthStateChange`.
- The dashboard does not listen for window focus or visibility changes.
- The dashboard does not expose a manual refresh or post-login refresh path.
- If `accessToken` is falsy, dashboard does not call `/api/v1/me`; it directly uses `unauthenticatedResult`.
- `getCurrentAccessToken` returns `null` for any non-authenticated/session-error state without exposing a reason.
- API client token forwarding exists, but it depends entirely on receiving a token from the dashboard load flow.
- `403` profile missing maps to `forbidden` and then generic `error`, so observed `Unauthenticated` is more consistent with no token or `401` than with profile missing.

## 10. Minimum safe fix recommended for Phase 12J

Recommended minimal Phase 12J fix:

1. Refactor dashboard context loading into a reusable `loadContext` callback.
2. Add a safe Supabase auth-state subscription in the dashboard or auth helper using `onAuthStateChange`.
3. Re-run dashboard context loading when auth state changes.
4. Optionally re-check context on window focus or document visibility change.
5. Keep token retrieval internal through Supabase helper only.
6. Do not print tokens, cookies, Authorization headers, JWT claims, or env values.
7. Add a frontend state label for session-present/profile-missing only if needed and safe.
8. Preserve logged-out fallback behavior when no session exists.

The smallest first fix should be the auth-state refresh/listener. Profile-missing UI distinction can be a second small addition if the code change remains contained.

## 11. Files likely to modify in Phase 12J

Likely files:

- `apps/web/src/app/page.tsx`
- `apps/web/src/lib/auth/auth-client.ts`
- `apps/web/src/lib/dashboard/context-state.ts` if profile-missing state needs a new safe label.
- `apps/web/src/lib/api/types.ts` if a new API error code is added for profile missing.
- `docs/PHASE_12J_DASHBOARD_SESSION_DETECTION_FIX_REPORT.md`

Possibly inspect but avoid modifying unless necessary:

- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/context.ts`
- `apps/web/src/lib/auth/supabase-client.ts`

## 12. Tests/build checks needed after fix

Recommended checks after Phase 12J implementation:

- Frontend build: `npm.cmd --prefix apps/web run build`
- Frontend test command: `npm.cmd --prefix apps/web test`
- Backend pytest if backend code is untouched but regression confidence is desired: `.\.venv\Scripts\python.exe -m pytest` from `services/api`

Manual verification should follow with user-side browser checks only, without inspecting storage, cookies, headers, tokens, or JWT claims.

## 13. Deferred items

Deferred:

- Direct authenticated backend API tests with real token.
- Token/header/cookie/storage inspection.
- Remote database inspection.
- Profile row creation/linking.
- Workspace membership success flow.
- Workspace selector/list.
- Business modules.
- Supabase commands.
- SQL migrations.
- Seed data.
- AI/RAG/memory/workflow/integration/billing/deployment UI.

## 14. Risks/open questions

Risks/open questions:

- If Supabase session persistence is unavailable in the browser, auth-state listener alone may not resolve the issue.
- If login stays on `/login` without navigation, dashboard refresh still depends on user returning to `/` or a later redirect flow.
- If backend returns `403` profile missing after token forwarding works, frontend may need a safe profile-missing state instead of generic error.
- If no active profile row exists, profile found will remain unverified until profile creation/linking is planned.
- A fix must not turn frontend session state into business authority.

## 15. Safety confirmation

- Work was performed only in `C:\Users\Adil\projects\black-wings`.
- The OneDrive backup folder was not modified.
- No frontend code was modified.
- No backend code was modified.
- No env files were modified.
- No SQL migrations were modified.
- No package or lock files were modified.
- No packages were installed.
- No Supabase commands were run.
- No migrations were run.
- No seed data was added.
- No remote database action was performed.
- No credentials were requested.
- No real secrets were used or printed.
- No tokens or cookies were inspected or printed.
- No Authorization headers were inspected or printed.
- No JWT claims were printed.
- No env values were printed.
- No browser storage was inspected.
- No profile rows were created or edited.
- No workspace selector or business modules were implemented.
- No workspace membership success flow was implemented.

## 16. Recommended next prompt

Recommended next prompt:

`Start Phase 12J — Dashboard session detection minimal fix only.`
