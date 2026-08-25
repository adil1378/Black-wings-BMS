# Phase 12H Dashboard Session Detection Diagnosis Plan

## 1. Phase 12H purpose

Phase 12H plans a safe diagnosis for why the dashboard still shows Current User as Unauthenticated after a successful browser login.

This phase is planning only. It does not implement fixes, start servers, inspect browser storage, inspect tokens, or test authenticated backend APIs.

## 2. Current observed issue

User-side manual verification showed:

- Login page loaded.
- Login showed `Signed in successfully`.
- Dashboard after login loaded.
- Dashboard after login still showed Current User as Unauthenticated.
- No token/cookie/header was visible in UI.
- No blocking crash or blank page was observed.

Current issue:

- Dashboard session/authenticated state is not confirmed after login.

## 3. What is already working

Already working:

- Backend startup.
- Frontend startup.
- Dashboard page load.
- Login page load.
- Supabase browser login UI flow.
- Backend JWT validation foundation tests.
- Frontend token forwarding foundation implementation.
- Backend profile resolution route-level tests with mocked/fake data.
- No observed token/cookie/header UI exposure.

## 4. What is not yet confirmed

Not yet confirmed:

- Whether dashboard re-checks Supabase session after login.
- Whether dashboard obtains an access token after login.
- Whether dashboard sends authenticated-capable requests after login.
- Whether backend receives/validates a real token from the app flow.
- Whether `/api/v1/me` returns profile missing or profile found for the logged-in user.
- Whether the logged-in Supabase user has a matching active `user_profiles` row.

## 5. Likely cause categories

Possible causes:

- Dashboard reads session only once before login state is ready.
- Login page creates Supabase session but dashboard does not refresh or re-check session.
- Auth helper returns null because session retrieval is async and dashboard state initializes too early.
- Dashboard uses stale unauthenticated state after navigation.
- Dashboard API calls are made before token is available.
- Dashboard catches backend `401`/`403` and converts it to Unauthenticated without distinguishing profile-missing behavior.
- Frontend token forwarding is implemented but not triggered after login.
- Profile missing may still be valid, but Current User should not remain simply Unauthenticated if a session exists.

## 6. Frontend session detection flow to inspect

Phase 12I should inspect how the dashboard determines session state.

Questions:

- Does dashboard call the session helper on mount only?
- Does dashboard listen to Supabase auth state changes?
- Does dashboard reload/re-run context after login navigation?
- Does dashboard know the difference between no frontend session and backend `401`?
- Does dashboard represent session-present/profile-missing distinctly?

## 7. Auth helper flow to inspect

Phase 12I should inspect auth helpers for:

- `getCurrentSessionSummary` behavior.
- `getCurrentAccessToken` behavior.
- How Supabase client is initialized.
- Whether auth errors are swallowed as unauthenticated.
- Whether session retrieval safely returns null before the session is available.
- Whether login flow redirects or leaves the user on login page only.

No token values should be logged, inspected, or printed.

## 8. Dashboard data loading flow to inspect

Phase 12I should inspect dashboard loading flow for:

- Initial state setup.
- `useEffect` timing.
- Whether token lookup happens before API calls.
- Whether no-token fallback is used too eagerly.
- Whether state updates after login/navigation.
- Whether unauthenticated result is synthetic or backend-derived.
- Whether workspace call depends on the same token path.

## 9. Token forwarding flow to inspect safely

Safe inspection should remain code-flow based.

Inspect:

- Whether token is passed to `getCurrentUserContext` when present.
- Whether token is passed to `getCurrentWorkspaceContext` when present.
- Whether API client accepts token and sets Authorization header internally.

Do not inspect or print actual tokens or Authorization headers.

## 10. API client behavior to inspect safely

Phase 12I should inspect:

- Existing API result mapping for `401`, `403`, and network errors.
- Whether backend `403` profile-missing is mapped too generically.
- Whether safe error detail is displayed.
- Whether token forwarding preserves unauthenticated behavior when no token exists.

Do not log request headers or response bodies containing sensitive data.

## 11. Backend /api/v1/me dependency notes

Backend `/api/v1/me` currently depends on authenticated request context.

Expected backend behavior:

- Missing/invalid token: safe `401`.
- Valid token with profile found: safe profile response.
- Valid token with missing profile: safe `403` profile-missing behavior.

The current UI showing Unauthenticated after login may occur before backend profile behavior is reached, or it may be the result of response mapping.

## 12. Profile resolver dependency notes

Profile resolver depends on:

- Validated backend `AuthContext.auth_user_id`.
- Matching active `user_profiles.auth_user_id` row.
- Active profile status.
- Non-deleted profile row.

Profile missing remains acceptable if no matching active row exists. It should be distinguishable from no frontend session or invalid token in later UI state if practical.

## 13. Safe diagnosis scope

Phase 12I should be code-flow diagnosis first.

Allowed diagnostic approach:

- Inspect frontend auth helper code.
- Inspect dashboard data loading code.
- Inspect API client result mapping.
- Inspect relevant reports.
- Optionally run build/tests only if explicitly approved in Phase 12I.

Not allowed in Phase 12H:

- Code changes.
- Server startup.
- Real login tests.
- Token/header/storage inspection.

## 14. Deferred scope

Deferred:

- Implementing dashboard session refresh/listener.
- Testing real authenticated backend API directly.
- Inspecting browser storage/cookies/headers.
- Profile row creation/linking.
- Workspace membership success flow.
- Workspace selector/list.
- Business modules.
- Supabase commands.
- SQL migrations.
- Seed data.

## 15. Files likely to inspect in Phase 12I

Likely files:

- `apps/web/src/app/page.tsx`
- `apps/web/src/lib/auth/auth-client.ts`
- `apps/web/src/lib/auth/supabase-client.ts`
- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/context.ts`
- `apps/web/src/lib/dashboard/context-state.ts`
- `apps/web/src/lib/api/types.ts`
- `docs/PHASE_11E_FRONTEND_TOKEN_FORWARDING_IMPLEMENTATION_REPORT.md`
- `docs/PHASE_12F_USER_SIDE_PROFILE_RESOLUTION_BROWSER_VERIFICATION_REPORT.md`

## 16. Files possibly modified in Phase 12I only if approved

Possible files for a later approved implementation phase:

- `apps/web/src/app/page.tsx`
- `apps/web/src/lib/auth/auth-client.ts`
- `apps/web/src/lib/dashboard/context-state.ts`
- `apps/web/src/lib/api/types.ts`
- `apps/web/README.md`
- A Phase 12I/12J diagnosis or implementation report document.

No file should be modified during Phase 12H.

## 17. Safe verification strategy after diagnosis

After diagnosis and any later approved minimal fix:

- Run frontend build.
- Run frontend placeholder/test command if available.
- Run backend pytest if backend behavior is relevant.
- Perform user-side browser verification with safe labels only.
- Do not inspect storage/cookies/headers/tokens.
- Do not share credentials.

Expected safe outcomes after a fix may include:

- Session-present but profile-missing state.
- Profile-found state if matching profile exists.
- Workspace-deferred state.

## 18. Token/cookie/header redaction rules

Strict rules:

- Do not print tokens.
- Do not print cookies.
- Do not print Authorization headers.
- Do not print JWT claims.
- Do not print env values.
- Do not print token fragments.
- Do not print masked tokens.
- Do not print token lengths.
- Do not inspect browser storage.
- Do not copy request headers.

## 19. Risks/open questions

Risks/open questions:

- Dashboard may need an auth state listener or explicit refresh after login.
- Existing UI state model may not distinguish no-session from profile-missing.
- Backend may return `403` profile-missing, but frontend currently maps `403` to generic forbidden/error.
- There may be no matching active profile row for the logged-in user.
- Post-login navigation may not re-trigger dashboard context loading.
- Fix should remain minimal and avoid turning frontend into authority.

## 20. Recommended Phase 12I gate

Recommended next gate:

`Phase 12I — Dashboard session detection code-flow diagnosis only.`
