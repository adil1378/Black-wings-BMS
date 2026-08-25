# Phase 9A Auth / Login UI Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No login UI, Supabase client, packages, real environment files, secrets, backend changes, frontend changes, database changes, or remote actions are part of this phase.

## 1. Phase 9A Purpose

Phase 9A plans the authentication and login UI direction for Black Wings after local frontend/backend connection has been confirmed.

The purpose is to define how the frontend will eventually support login, signup, password reset, session handling, token forwarding to the backend, and safe authenticated dashboard transitions without making the frontend an authority.

## 2. Current Auth Status

Current auth status:

- No login UI exists.
- No signup UI exists.
- No forgot password/reset UI exists.
- No frontend Supabase auth client exists.
- No frontend session persistence is implemented.
- Dashboard currently shows safe unauthenticated state.
- Backend auth/context foundation exists.
- Backend validates auth requirements for protected context APIs.

## 3. Current Frontend Status

Current frontend status:

- Dashboard/status shell is visible.
- Backend Health shows Online.
- Current User shows Unauthenticated.
- Current Workspace shows Workspace Missing.
- Deferred messaging is visible.
- Frontend API client supports optional token input.
- Frontend context wrappers exist.
- Dashboard state mapper exists.
- No real frontend tests are implemented yet.

## 4. Current Backend Auth / Context Status

Current backend auth/context status:

- Auth dependency exists.
- Request context dependency exists.
- Backend authorization helpers exist.
- `/api/v1/me` requires authentication.
- `/api/v1/workspaces/current` requires authentication and workspace context.
- Backend tests pass.
- Backend validates requests and returns safe errors.
- Backend remains authority for business actions and workspace membership.

## 5. Approved Planning Scope

Approved planning scope:

- login UI planning
- signup UI planning
- forgot password/reset UI planning
- session handling planning
- token storage planning
- Supabase frontend auth planning
- backend token validation relationship planning
- authenticated request planning
- dashboard unauthenticated-to-authenticated transition planning
- environment placeholder planning
- testing plan for the next phase

## 6. Deferred Scope

Deferred:

- implementing login UI
- implementing signup UI
- implementing password reset UI
- creating Supabase frontend client
- installing packages
- creating real `.env` files
- using real Supabase keys
- connecting to remote Supabase
- creating seed users
- creating workspace selector/list
- implementing business modules
- implementing AI/RAG/memory/workflow/integration/billing/deployment UI

## 7. Login UI Goals

Login UI goals for a future implementation phase:

- Provide a simple email/password login form.
- Show safe loading state.
- Show safe invalid credentials state.
- Show safe network/auth provider error state.
- Never display raw provider errors that may contain sensitive data.
- On successful login, store session safely according to approved session strategy.
- Send access token to backend through `Authorization: Bearer <token>` only.
- Refresh dashboard current user state after login.

## 8. Signup UI Goals

Signup UI goals for a future implementation phase:

- Provide a simple email/password signup form if signup is enabled.
- Clearly handle email confirmation requirements if Supabase Auth requires confirmation.
- Avoid creating app user profile records directly from frontend unless explicitly approved.
- Ensure backend remains responsible for application profile and workspace membership logic.
- Show safe success and error states.

## 9. Forgot Password / Reset UI Goals

Forgot password/reset UI goals:

- Provide a forgot-password request form.
- Provide a reset-password flow only after Supabase auth strategy is approved.
- Do not expose reset tokens in logs or UI.
- Do not store reset tokens outside approved auth flow.
- Use provider-supported flows rather than custom password handling.

## 10. Session Handling Strategy

Planned session strategy:

- Use Supabase frontend auth session only after explicit approval.
- Keep frontend session as identity/session state, not business authority.
- On page load, read the current auth session from the approved auth client.
- Pass the access token to backend API calls.
- Backend validates token before resolving profile and workspace membership.
- Dashboard should transition from `unauthenticated` to `authenticated_with_profile` only after backend confirms profile.

## 11. Token Storage Strategy

Token storage strategy:

- Prefer Supabase client-managed session storage once Supabase frontend auth is approved.
- Do not manually store tokens in custom localStorage keys unless explicitly approved.
- Do not store service-role keys in frontend.
- Do not log tokens.
- Do not expose tokens in UI.
- Do not put tokens in query strings.
- Send access token to backend only through `Authorization` header.

## 12. Supabase Frontend Auth Strategy

Future Supabase frontend auth strategy:

- Add Supabase frontend client only after approval.
- Use public anon key only in frontend.
- Keep service-role key backend-only.
- Use `NEXT_PUBLIC_SUPABASE_URL` as public frontend config.
- Use `NEXT_PUBLIC_SUPABASE_ANON_KEY` as public frontend config.
- Do not query protected business data directly from Supabase frontend client.
- Frontend Supabase usage should be limited to auth/session operations until broader access rules are approved.

## 13. Backend Token Validation Strategy

Backend token validation strategy:

- Backend must validate access tokens.
- Backend must not blindly trust frontend session state.
- Production validation should use the approved Supabase JWT/JWKS strategy.
- Local validation strategy may require a local Supabase auth token or a controlled test token strategy in a later phase.
- Backend resolves `user_profiles` and workspace membership after token validation.
- Backend authorization remains authority for business actions.

## 14. Frontend-To-Backend Authenticated Request Strategy

Authenticated request strategy:

- Frontend obtains access token from approved auth session.
- Frontend passes token to existing API client as optional token input.
- API client sets:

```text
Authorization: Bearer <access_token>
```

- Frontend passes workspace ID only as requested context when workspace selection exists.
- Backend validates token, profile, membership, and permissions.
- Frontend does not decide whether a business action is allowed.

## 15. Workspace Dependency Notes

Workspace selector/list should happen after authentication because:

- workspace list requires authenticated identity
- backend must resolve the user profile first
- backend must verify active workspace membership
- frontend should not guess accessible workspaces

Workspace success state should remain deferred until authenticated profile and membership data are available.

## 16. User Profile Dependency Notes

Authenticated dashboard success requires:

- valid auth user identity
- backend-resolved `user_profiles` row
- active user profile status
- safe backend response from `/api/v1/me`

If auth succeeds but profile is missing, UI should show a safe profile setup or account-not-ready state in a later approved phase.

## 17. Safe Unauthenticated State Transition Plan

Transition plan:

1. Initial dashboard state remains loading.
2. If no session exists, show unauthenticated state.
3. If session exists, call `/api/v1/me` with token.
4. If backend returns success, show authenticated profile state.
5. If backend returns missing profile or forbidden, show safe account-not-ready state later.
6. If backend returns token error, clear or refresh session according to approved auth strategy.

Do not fake authenticated state from frontend-only session data.

## 18. UI / UX Route Plan

Future route plan:

- `/login` for login UI
- `/signup` for signup UI if signup is enabled
- `/forgot-password` for password reset request
- `/reset-password` for reset handling if provider flow requires it
- `/` remains dashboard/status shell until product dashboard routing is approved

Keep routes simple and avoid business module routes in the auth phase.

## 19. Files Likely Needed In Phase 9B

Likely planning/implementation files for Phase 9B:

- `apps/web/src/lib/auth/supabase-client.ts` if Supabase frontend auth is approved
- `apps/web/src/lib/auth/session.ts`
- `apps/web/src/lib/auth/types.ts`
- `apps/web/src/app/login/page.tsx`
- `apps/web/src/app/signup/page.tsx` if signup is approved
- `apps/web/src/app/forgot-password/page.tsx`
- `apps/web/src/app/reset-password/page.tsx` if reset flow is approved
- `apps/web/src/lib/api/context.ts` may need token wiring updates
- `apps/web/src/app/page.tsx` may need session-aware dashboard state wiring
- `.env.example` may need placeholder review only
- `apps/web/README.md` may need local auth setup notes

Do not create these files until approved.

## 20. Tests Likely Needed In Phase 9B

Tests likely needed:

- login form rendering
- safe login validation errors
- session detection state
- API client token header behavior
- dashboard transition from unauthenticated to authenticated profile
- no token/secret exposure in UI
- forgot password safe error/success states
- auth route smoke tests

If frontend test tooling is still missing, Phase 9B should either plan tooling first or defer tests with explicit approval.

## 21. Environment Variable Strategy

Keep `.env.example` placeholder-only.

Future frontend placeholders:

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
NEXT_PUBLIC_SUPABASE_URL=<placeholder>
NEXT_PUBLIC_SUPABASE_ANON_KEY=<placeholder>
```

Future backend-only placeholders:

```text
SUPABASE_SERVICE_ROLE_KEY=<backend-only-placeholder>
SUPABASE_JWT_SECRET=<backend-only-placeholder>
SUPABASE_JWKS_URL=<backend-only-placeholder>
SUPABASE_DB_URL=<backend-only-placeholder>
```

Do not create real `.env` files yet.
Do not fill real keys yet.

## 22. Secret-Safety Rules

Secret-safety rules:

- Never expose service-role keys to frontend.
- Never log tokens.
- Never display raw tokens.
- Never put tokens in URLs.
- Never commit real `.env` files.
- Never place secrets in docs, RAG, memory, workflow definitions, workflow runs, audit, logs, or frontend payloads.
- Keep backend secrets backend-only.
- Treat frontend anon key as public but still avoid hardcoding real project values before approval.

## 23. Frontend Authority Boundary Rules

Frontend boundary rules:

- Frontend is not authority.
- Frontend may display auth state but cannot authorize business actions.
- Frontend may send access token to backend.
- Frontend may send workspace ID only as requested context.
- Backend validates token.
- Backend resolves profile.
- Backend verifies workspace membership.
- Backend authorizes business actions.
- AI is not a superuser.

## 24. Risks / Open Questions

Risks:

- Supabase frontend auth package may need to be added later.
- Real local Supabase auth token testing may require local Supabase auth setup.
- Current backend JWT validation strategy must be confirmed before production auth.
- Missing user profile after auth will require a safe onboarding/account setup decision.
- Frontend tests may require adding test tooling.

Open questions:

- Should signup be enabled immediately, or should accounts be invite/admin-created first?
- Should auth use Supabase hosted email confirmation locally, or defer email confirmation testing?
- Should Phase 9B include package installation planning for Supabase frontend auth?
- Should frontend test tooling be added before login UI implementation?

## 25. Recommended Phase 9B Gate

Recommended next gated phase:

Phase 9B - Auth/Login UI Implementation Planning

Recommended next prompt:

`Start Phase 9B Auth/Login UI implementation planning only`
