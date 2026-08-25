# Phase 7D Frontend Dashboard UI Connection Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No frontend code, backend code, tests, packages, SQL, Supabase commands, migrations, server runs, or remote database actions are created by this document.

## 1. Phase 7D Purpose

Phase 7D plans how the dashboard page will use the existing frontend API client and dashboard state mapper.

The goal is to define a simple, safe dashboard/status UI that can display backend health, current user state, current workspace state, loading states, safe errors, and placeholder/deferred auth/workspace behavior.

Phase 7D does not implement dashboard UI.

## 2. Current Frontend Connection Status

Current frontend connection foundation:

- typed frontend API client exists
- context API wrappers exist
- dashboard state mapper exists
- `NEXT_PUBLIC_API_BASE_URL` placeholder exists
- no login UI exists
- no workspace selector exists
- no business dashboard modules exist
- no frontend Supabase auth integration exists

Current frontend test status:

- placeholder frontend test command passes
- real focused frontend tests remain deferred because frontend test tooling is not installed

## 3. Current Backend API Status

Verified backend endpoints:

- `GET /health`
- `GET /api/v1/me`
- `GET /api/v1/workspaces/current`

Deferred backend endpoint:

- `GET /api/v1/workspaces`

Verified behavior:

- backend tests pass
- manual Swagger/OpenAPI verification passed
- `/api/v1/me` without token returns safe `401`
- `/api/v1/workspaces/current` missing/invalid `X-Workspace-Id` returns safe `400`

## 4. Approved Dashboard UI Planning Scope

Plan for Phase 7E:

- add simple dashboard/status UI
- show backend health status
- show current user state
- show current workspace state
- show safe loading/error/unauthenticated/workspace states
- use existing API client and dashboard state mapper
- use placeholder token/workspace ID only if needed for local testing

Planning only. No UI implementation is approved in Phase 7D.

## 5. Deferred Dashboard UI Scope

Deferred:

- real login UI
- real signup UI
- Supabase frontend auth integration
- workspace selector
- workspace list
- business dashboard modules
- role/permission UI
- AI, RAG, memory, workflow, integration, billing, deployment UI
- production session handling

## 6. Dashboard Page / Location Audit Plan

Before Phase 7E implementation, inspect:

- `apps/web/src/app/page.tsx`
- `apps/web/src/app/layout.tsx`
- `apps/web/src/styles/globals.css`
- existing components under `apps/web/src/components`
- existing frontend styling conventions

If an existing dashboard/foundation page exists:

- modify it carefully
- keep the current app shell intact
- avoid unrelated redesign

If no dashboard page exists:

- use `apps/web/src/app/page.tsx` as the minimal local dashboard/status page

## 7. UI State Display Plan

Dashboard UI should display these states:

- `loading`
- `unauthenticated`
- `authenticated_with_profile`
- `workspace_missing`
- `workspace_invalid`
- `workspace_verified`
- `error`

The UI should make clear that frontend state is informational only. Backend verification remains authoritative.

## 8. Backend Health Display Plan

Display:

- backend health loading state
- backend health success state
- backend health error state

Source:

- `getHealth()`

Do not use health status as authorization.

## 9. Current User Context Display Plan

Display:

- unauthenticated state when `/api/v1/me` returns `401`
- authenticated profile state when `/api/v1/me` succeeds
- generic safe error state for unexpected failures

Source:

- `getCurrentUserContext(token?)`
- `mapMeResultToDashboardState`

Do not display:

- raw JWT
- full JWT claims
- secrets
- service-role key
- direct permissions
- `role_permissions`

## 10. Current Workspace Context Display Plan

Display:

- workspace missing state when workspace ID is absent
- workspace invalid state when backend rejects invalid workspace ID
- workspace verified state when backend verifies membership
- safe error state for unexpected failures

Source:

- `getCurrentWorkspaceContext({ token, workspaceId })`
- `mapWorkspaceResultToDashboardState`

Do not display:

- permission vocabulary
- role-permission mappings
- service-role data
- cross-tenant data

## 11. Loading State UI Plan

Loading state should appear while:

- health request is pending
- current user request is pending
- current workspace request is pending

UI should be simple and restrained.

Do not add large loaders, animation systems, or new UI libraries.

## 12. Unauthenticated State UI Plan

Unauthenticated state should:

- explain that no authenticated session is available yet
- avoid showing login form
- avoid implying frontend can authorize access
- note that real auth flow is deferred

No login UI should be implemented in Phase 7E.

## 13. Workspace Missing / Invalid State UI Plan

Workspace missing state should:

- explain that no workspace ID has been selected/provided
- avoid implementing workspace selector

Workspace invalid state should:

- explain that the provided workspace ID was rejected as invalid
- avoid exposing backend details

Workspace ID is requested context only. Backend verifies access.

## 14. Workspace Verified State UI Plan

Workspace verified state should show only safe fields returned by backend:

- workspace ID
- membership ID
- membership status

Do not show:

- permissions
- `role_permissions`
- global roles
- workspace member directory
- business module data

## 15. Error State UI Plan

Error state should show:

- safe generic message
- safe mapped error details if available

Do not show:

- stack traces
- raw response bodies
- raw tokens
- authorization headers
- database URLs
- service-role keys
- SQL errors

## 16. Token Placeholder UI Strategy

Token source remains deferred.

Phase 7E options:

- no token by default, showing unauthenticated state
- local placeholder variable in component state only if needed for manual local testing

Do not:

- hardcode token
- store token in browser storage
- print token
- create login form
- call Supabase frontend auth

## 17. Workspace ID Placeholder UI Strategy

Workspace ID source remains deferred.

Phase 7E options:

- no workspace ID by default, showing workspace missing state
- local placeholder variable in component state only if needed for manual local testing

Do not:

- implement workspace selector
- call `GET /api/v1/workspaces`
- assume workspace access because an ID exists

## 18. Secret-Safety Rules

Frontend must never expose:

- service-role key
- database URL
- provider secrets
- payment secrets
- AI provider keys
- raw backend secrets
- production tokens

Secrets must not appear in:

- UI
- logs
- browser storage
- test snapshots
- generated docs with real values

## 19. Frontend Authority Boundary Rules

Rules:

- Frontend is not authority.
- Backend authorizes business actions.
- Frontend only displays backend-approved context.
- Frontend may send `X-Workspace-Id` as requested context only.
- Backend verifies workspace membership.
- Frontend must not directly query the database.
- Frontend must not call remote Supabase in this phase.
- AI is not a superuser.

## 20. Files Likely Needed In Phase 7E

Likely files to inspect:

- `apps/web/src/app/page.tsx`
- `apps/web/src/app/layout.tsx`
- `apps/web/src/styles/globals.css`

Likely files to modify:

- `apps/web/src/app/page.tsx`
- `apps/web/README.md`

Only if needed:

- `apps/web/src/components/README.md`

Do not add new component libraries.

## 21. Tests / Checks Likely Needed In Phase 7E

Likely checks:

- existing frontend test command
- TypeScript check if available without installing packages
- build/lint only if existing dependencies are installed and command is safe

If no test tooling exists:

- report tests deferred
- do not install packages automatically

Potential future tests:

- dashboard state rendering
- API client mocked behavior
- no secrets displayed
- workspace states displayed correctly

## 22. Local Verification Plan

Phase 7E local verification may include:

- inspect frontend page manually if dev server is approved
- verify page compiles if build/check command is available
- verify UI shows unauthenticated and workspace missing states by default
- verify no secrets are rendered

Do not:

- connect to remote Supabase
- run migrations
- call external services
- require real token
- require real workspace ID

## 23. Risks / Open Questions

Risks:

- Dashboard UI can accidentally become larger than approved scope.
- No real auth token source exists yet.
- No workspace selector exists yet.
- Frontend checks may be limited by missing test tooling.
- API success states may not be manually testable without safe local token/database data.

Open questions:

- Should Phase 7E modify `apps/web/src/app/page.tsx` only?
- Should Phase 7E show static placeholder state by default or call backend immediately?
- Should local placeholder token/workspace ID inputs be omitted to avoid accidental token handling?
- Should Phase 7E run build, lint, or only the existing placeholder test command?

Recommended Phase 7E answer:

- Modify `apps/web/src/app/page.tsx` only.
- Call backend health and `/me`.
- Show workspace missing by default unless a workspace ID constant is explicitly approved.
- Do not add token input UI.
- Do not add workspace ID input UI.

## 24. Recommended Phase 7E Implementation Gate

Recommended next gated phase:

Phase 7E - Frontend Dashboard UI Connection Implementation

Phase 7E should:

- add minimal dashboard/status UI
- use existing API client and state mapper
- show backend health/user/workspace states
- avoid login UI and workspace selector
- avoid business modules
- run only approved local checks

Recommended next prompt:

`Start Phase 7E frontend dashboard UI connection implementation`

