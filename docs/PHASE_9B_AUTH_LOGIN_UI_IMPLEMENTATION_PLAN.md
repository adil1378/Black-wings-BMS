# Phase 9B Auth / Login UI Implementation Plan

Project: AI Business Operating System / Black Wings

Status: Implementation planning only. No login UI, code changes, package installs, real environment files, secrets, Supabase commands, migrations, remote database actions, or server starts are part of this phase.

## 1. Phase 9B Purpose

Phase 9B converts the Phase 9A auth/login UI direction into a concrete implementation plan for a future Phase 9C.

The purpose is to define the minimum safe auth UI implementation path, including planned routes, files, package needs, session flow, token forwarding, error states, and verification steps while preserving the core architecture rule that frontend is not authority.

## 2. Current Project Status

Current stable project folder:

```text
C:\Users\Adil\projects\black-wings
```

Current status:

- Phase 7 is closed.
- Phase 8 visual confirmation is complete.
- Frontend dashboard opens locally.
- Backend health shows Online.
- Current User shows Unauthenticated.
- Current Workspace shows Workspace Missing.
- CORS is working.
- Backend tests pass: `33 passed`.
- No real environment files exist.
- No real keys or secrets have been used.

## 3. Current Frontend Auth Status

Current frontend auth status:

- No login UI exists.
- No signup UI exists.
- No forgot-password UI exists.
- No reset-password UI exists.
- No Supabase frontend client exists.
- No auth session provider exists.
- No token persistence is implemented by project code.
- Existing API client supports optional token input.
- Dashboard currently displays safe unauthenticated state.

## 4. Current Backend Auth / Context Status

Current backend auth/context status:

- Backend auth dependency exists.
- Backend request context dependency exists.
- Backend authorization helpers exist.
- `/api/v1/me` requires auth and returns safe 401 without token.
- `/api/v1/workspaces/current` requires auth and workspace context.
- Backend remains responsible for token validation, profile resolution, workspace membership resolution, and business authorization.
- Backend tests pass.

## 5. Approved Implementation Scope For Phase 9C

Planned Phase 9C implementation scope should be minimal:

- Add auth route structure.
- Add login page UI.
- Add signup page UI only if explicitly approved in Phase 9C.
- Add forgot-password page UI.
- Add reset-password page UI only if provider flow is approved.
- Add lightweight auth/session client utilities.
- Add Supabase frontend client only if package addition is approved.
- Wire login success to token-aware backend `/api/v1/me` request.
- Update dashboard to use authenticated session state only after backend confirmation.
- Keep workspace selector deferred.

## 6. Deferred Scope

Deferred:

- workspace selector/list
- business modules
- profile auto-creation
- workspace auto-creation
- role/permission UI
- AI/RAG/memory/workflow/integration/billing/deployment UI
- production Supabase auth configuration
- remote Supabase connection
- seed users
- real env file creation
- service-role usage in frontend

## 7. Login Page Route Plan

Planned route:

```text
/login
```

Login page should include:

- email input
- password input
- submit button
- loading state
- safe invalid credentials state
- safe provider/network error state
- link to forgot-password flow
- optional link to signup only if signup is approved

Login page should not include:

- workspace selector
- business module navigation
- raw token display
- raw provider error dumps
- service-role keys

## 8. Signup Page Route Plan

Potential route:

```text
/signup
```

Signup should be included only if account creation is approved.

Signup page should include:

- email input
- password input
- confirm password input if useful
- safe validation messages
- safe success message if email confirmation is required

Signup page must not create application workspace or profile records directly unless a later backend-approved profile/workspace onboarding flow exists.

## 9. Forgot / Reset Password Route Plan

Planned forgot-password route:

```text
/forgot-password
```

Potential reset-password route:

```text
/reset-password
```

Forgot/reset flow should:

- rely on provider-supported Supabase Auth behavior after approval
- avoid custom password reset token handling
- avoid logging reset tokens
- avoid showing raw reset tokens or URLs
- show safe success/error states

## 10. Auth Layout / UI Structure Plan

Auth UI should be simple and restrained:

- centered form layout
- Black Wings product title
- concise state copy
- email/password form controls
- clear submit button
- safe error text
- no marketing page
- no business module panels
- no workspace controls

Auth pages should use existing app styling and avoid new component libraries.

## 11. Supabase Frontend Client Plan

Phase 9C likely needs Supabase frontend auth support.

Planned utility if approved:

```text
apps/web/src/lib/auth/supabase-client.ts
```

Rules:

- Use only public frontend values.
- Use `NEXT_PUBLIC_SUPABASE_URL`.
- Use `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
- Never include service-role key in frontend.
- Do not query protected business data directly from frontend Supabase client.
- Use Supabase frontend client only for auth/session operations in this phase.

## 12. Package Dependency Plan

Likely package needed in Phase 9C:

```text
@supabase/supabase-js
```

Package install should be separately approved before implementation.

Do not install during Phase 9B.

If approved later, install from target project root using the selected package manager path:

```powershell
npm.cmd exec --cache .npm-cache --yes pnpm@9.15.0 -- add @supabase/supabase-js --filter @black-wings/web
```

This command is a plan only and should not be run until approved.

## 13. Environment Placeholder Plan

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

Do not create real `.env` or `.env.local` files yet.
Do not fill real Supabase keys yet.

## 14. Session / Token Flow Plan

Planned future session flow:

1. User submits login form.
2. Supabase frontend auth returns a session if credentials are valid.
3. Frontend keeps session through approved Supabase-managed session storage.
4. Frontend reads access token from current session.
5. Frontend calls backend `/api/v1/me` with token.
6. Backend validates token.
7. Backend resolves user profile.
8. Dashboard shows authenticated profile state only after backend success.

Frontend session state alone must not authorize business access.

## 15. Backend Authorization Header Flow Plan

Authenticated backend requests should use:

```text
Authorization: Bearer <access_token>
```

The existing API client already supports optional token input.

Phase 9C should wire the session access token into calls such as:

- `GET /api/v1/me`
- future workspace endpoints
- future protected business endpoints

Tokens must never be logged or shown in UI.

## 16. Dashboard Authenticated-State Update Plan

Dashboard update plan:

- On load, auth/session utility checks whether a session exists.
- If no session exists, dashboard remains unauthenticated.
- If session exists, dashboard calls `/api/v1/me` with the access token.
- If backend returns profile success, dashboard shows `authenticated_with_profile`.
- If backend returns missing profile or forbidden, dashboard shows safe account-not-ready/profile-missing state later.
- Workspace remains missing until workspace selector/list is implemented.

## 17. Safe Unauthenticated Handling Plan

Safe unauthenticated behavior:

- Show unauthenticated state without alarming error copy.
- Provide link or button to login page only after login UI is implemented.
- Do not show protected dashboard data.
- Do not show workspace selector.
- Do not fake profile data.
- Do not expose raw backend errors.

## 18. Missing User Profile Handling Plan

Missing profile handling should be planned but not fully implemented yet.

Future behavior:

- If auth succeeds but backend cannot resolve `user_profiles`, show safe account-not-ready state.
- Do not auto-create profile from frontend.
- Profile creation or repair should be backend-owned and separately approved.
- Do not create workspace membership from frontend.

## 19. Workspace Dependency Handling Plan

Workspace handling remains deferred until after auth.

Rules:

- No workspace selector in Phase 9C unless separately approved.
- No workspace list in Phase 9C unless separately approved.
- Frontend may send workspace ID only as requested context later.
- Backend verifies membership.
- Workspace success state should not be faked.

## 20. Error / Loading UI Plan

Auth UI should include:

- form idle state
- submit loading state
- validation error state
- provider/auth error state
- network error state
- success/redirect state

Errors must be safe:

- no raw provider dumps
- no token values
- no stack traces
- no secrets
- no database URLs

## 21. Files Likely To Create In Phase 9C

Likely files:

- `apps/web/src/app/login/page.tsx`
- `apps/web/src/app/forgot-password/page.tsx`
- `apps/web/src/lib/auth/supabase-client.ts`
- `apps/web/src/lib/auth/session.ts`
- `apps/web/src/lib/auth/types.ts`
- `apps/web/src/lib/auth/errors.ts`

Conditional files if approved:

- `apps/web/src/app/signup/page.tsx`
- `apps/web/src/app/reset-password/page.tsx`

Do not create these files until Phase 9C is approved.

## 22. Files Likely To Modify In Phase 9C

Likely modifications:

- `apps/web/src/app/page.tsx` for session-aware dashboard state
- `apps/web/src/lib/api/context.ts` for token-aware wrapper usage if needed
- `apps/web/README.md` for local auth notes
- `.env.example` for placeholder review only if needed
- `apps/web/package.json` if `@supabase/supabase-js` is approved
- `pnpm-lock.yaml` if package installation is approved

Do not modify these files during Phase 9B.

## 23. Tests / Checks Likely Needed In Phase 9C

Likely checks:

- frontend type/build check if available
- frontend placeholder test command
- backend tests remain passing
- auth utility import checks
- login page route loads
- forgot password route loads
- API client still sends token only through Authorization header
- no secrets are present in rendered UI

If no real frontend test tooling exists, document test deferral or plan adding test tooling as a separate gate.

## 24. Local Verification Plan

Future local verification plan:

1. Start backend locally.
2. Start frontend locally.
3. Open `/login`.
4. Confirm login page renders.
5. Confirm invalid/missing form values show safe errors.
6. If real Supabase auth local/remote values are not approved, do not attempt real login.
7. Confirm dashboard still shows safe unauthenticated state without session.
8. Confirm no secrets or raw tokens appear.

## 25. Security And Secret-Safety Rules

Rules:

- Frontend is not authority.
- Backend validates tokens.
- Backend resolves profile.
- Backend verifies workspace membership.
- Backend authorizes business actions.
- Frontend must not store service-role keys.
- Frontend must not expose secrets.
- Frontend must not directly query protected business data.
- Tokens must not be logged.
- Tokens must not appear in URLs.
- Tokens must not be displayed in UI.
- Service role remains backend-only.
- AI is not a superuser.

## 26. Risks / Open Questions

Risks:

- `@supabase/supabase-js` package addition is needed for real Supabase frontend auth.
- Real login cannot be verified until Supabase public values and auth environment are approved.
- Backend token validation production strategy must be confirmed before production use.
- Missing profile flow may block authenticated dashboard success.
- Frontend test tooling is still limited.

Open questions:

- Should signup be enabled in Phase 9C or deferred?
- Should forgot password be implemented now or after login works?
- Should Phase 9C include package installation, or should package install be Phase 9C-1 and UI be Phase 9C-2?
- Should frontend testing tooling be added before auth UI implementation?

## 27. Recommended Phase 9C Implementation Gate

Recommended next gated phase:

Phase 9C - Auth/Login UI Implementation

Recommended next prompt:

`Start Phase 9C Auth/Login UI implementation`
