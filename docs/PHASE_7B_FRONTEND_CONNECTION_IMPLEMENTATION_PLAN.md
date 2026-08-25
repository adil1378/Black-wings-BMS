# Phase 7B Frontend Connection Implementation Plan

Project: AI Business Operating System / Black Wings

Status: Implementation planning only. No frontend code, backend code, tests, packages, SQL, Supabase commands, migrations, server runs, or remote database actions are created by this document.

## 1. Phase 7B Purpose

Phase 7B converts the Phase 7A frontend connection plan into a precise implementation plan.

The goal is to define the exact frontend files, API client shape, typed context wrappers, dashboard state mapping, environment placeholder, tests, and safety boundaries before implementation begins.

## 2. Current Frontend State Audit Plan

Before Phase 7C implementation, inspect:

- `apps/web/package.json`
- `apps/web/src/`
- existing app router/page structure
- existing test setup, if any
- existing TypeScript config
- existing environment usage
- existing README notes

Expected current state:

- minimal Next.js/TypeScript foundation
- no auth UI
- no backend API client
- no dashboard connection
- no workspace selector
- no business modules

## 3. Current Backend API State

Verified backend endpoints:

- `GET /health`
- `GET /api/v1/me`
- `GET /api/v1/workspaces/current`

Deferred backend endpoint:

- `GET /api/v1/workspaces`

Verified behavior:

- `/api/v1/me` without token returns safe `401`.
- `/api/v1/workspaces/current` missing/invalid `X-Workspace-Id` returns safe `400`.
- Swagger/OpenAPI docs load locally.
- Backend tests pass.

## 4. Approved Frontend Implementation Scope

Approved to plan for Phase 7C:

- small frontend API client layer
- health check function
- current user context function
- current workspace context function
- typed API response models
- dashboard state mapping helper
- public API base URL placeholder
- tests for client headers, state mapping, and safe errors

Not approved in Phase 7B:

- implementation
- login UI
- workspace selector
- business dashboard modules
- frontend Supabase client

## 5. Deferred Frontend Scope

Deferred:

- real auth/session acquisition
- login/signup UI
- workspace list
- workspace selector
- business dashboard widgets
- role/permission UI
- permission-aware navigation
- direct Supabase frontend calls
- AI, RAG, memory, workflow, integration, billing, deployment UI

## 6. API Client File Plan

Planned file:

- `apps/web/src/lib/api/client.ts`

Responsibilities:

- construct backend URLs from `NEXT_PUBLIC_API_BASE_URL`
- perform JSON fetch requests
- attach `Authorization: Bearer <token>` only when token is provided
- attach `X-Workspace-Id` only when workspace ID is provided
- normalize HTTP responses into typed success/error results
- avoid logging tokens or response secrets

Do not:

- hardcode backend URL
- store service-role keys
- call database directly
- call Supabase directly

## 7. API Types File Plan

Planned file:

- `apps/web/src/lib/api/types.ts`

Types:

- `ApiResult<T>`
- `ApiError`
- `HealthResponse`
- `MeResponse`
- `CurrentWorkspaceResponse`
- `AuthSummary`
- `ProfileSummary`
- `WorkspaceSummary`

Types should not include:

- raw JWT
- service-role key
- database URL
- permissions
- `role_permissions`

## 8. Context API Wrapper Plan

Planned file:

- `apps/web/src/lib/api/context.ts`

Functions:

- `getHealth()`
- `getCurrentUserContext(token?: string)`
- `getCurrentWorkspaceContext(options: { token?: string; workspaceId?: string })`

Rules:

- no token means request still runs and backend may return `401`
- no workspace ID means workspace context request should allow backend to return safe error, or the frontend state mapper can classify as missing before call
- no secrets are logged or returned

## 9. Dashboard State Model Implementation Plan

Planned file:

- `apps/web/src/lib/dashboard/context-state.ts`

States:

- `loading`
- `unauthenticated`
- `authenticated_with_profile`
- `workspace_missing`
- `workspace_invalid`
- `workspace_verified`
- `error`

Responsibilities:

- map API responses/errors to dashboard state
- avoid treating frontend state as authorization
- keep workspace verified state dependent on backend response
- keep permission/role expansion deferred

## 10. Environment Variable Implementation Plan

Add placeholder if needed:

- `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001`

Rules:

- public URL only
- no secrets
- no database URL
- no service-role key
- no production credential values

Likely file to modify:

- `.env.example`

## 11. Token Handling Placeholder Strategy

Token source remains deferred.

Phase 7C should:

- accept token as optional function argument
- attach bearer header only when token is provided
- never hardcode token
- never print token
- never store service-role key

Future auth phase may replace placeholder token argument with real session integration.

## 12. Workspace ID Placeholder Strategy

Workspace ID source remains deferred.

Phase 7C should:

- accept workspace ID as optional function argument
- attach `X-Workspace-Id` only when workspace ID is provided
- treat workspace ID as requested context only
- rely on backend verification

Future workspace selector phase may provide workspace ID from backend-approved workspace list.

## 13. Error Handling And State Mapping Plan

Map:

- `401` to `unauthenticated`
- `400` missing workspace header to `workspace_missing`
- `400` invalid workspace header to `workspace_invalid`
- `403` to `error` or forbidden state if later approved
- successful `/me` to `authenticated_with_profile`
- successful current workspace to `workspace_verified`

Do not expose:

- raw error stack
- token
- authorization header
- service-role key
- database URL
- permission internals

## 14. Secret-Safety Rules

Frontend must never contain:

- service-role key
- database URL
- provider secrets
- payment secrets
- AI provider keys
- raw backend secrets
- production tokens

Frontend must not expose secrets in:

- browser storage
- logs
- test snapshots
- UI
- generated docs with real values

## 15. Frontend Authority Boundary Rules

Rules:

- Frontend is not authority.
- Backend authorizes business actions.
- Frontend only sends requested workspace context.
- Backend verifies workspace membership.
- Frontend does not directly query the database.
- Frontend does not call remote Supabase in this phase.
- AI is not a superuser.

Frontend state may guide UI only. It must not grant access.

## 16. Files To Create In Phase 7C

Create:

- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/context.ts`
- `apps/web/src/lib/api/types.ts`
- `apps/web/src/lib/dashboard/context-state.ts`

Optional if useful:

- `apps/web/src/lib/api/README.md`

## 17. Files To Modify In Phase 7C

Modify:

- `.env.example`
- `apps/web/README.md`

Only if minimal dashboard shell display is explicitly approved:

- `apps/web/src/app/page.tsx`

Recommendation:

- Keep Phase 7C to client utilities and tests unless dashboard shell UI is explicitly included.

## 18. Files Not To Touch

Do not touch:

- backend application code
- SQL migrations
- Supabase files
- database schema
- AI/RAG/memory/workflow/integration/billing files
- deployment files
- business module UI
- login UI
- workspace selector UI

## 19. Tests To Create / Update In Phase 7C

Likely tests:

- API base URL construction.
- bearer token header only when token is provided.
- `X-Workspace-Id` header only when workspace ID is provided.
- `/health` wrapper parses safe response.
- `/me` wrapper maps success response.
- current workspace wrapper maps success response.
- `401` maps to unauthenticated state.
- missing workspace maps to workspace missing state.
- invalid workspace maps to workspace invalid state.
- errors do not expose token/secret values.

Use mocked `fetch`.

Do not require:

- real backend server
- real Supabase
- real token
- remote network

## 20. Local Verification Commands

After Phase 7C implementation, planned checks may include:

```powershell
cd "C:\Users\Adil\OneDrive\Documents\backup for project\apps\web"
```

```powershell
npm test
```

or the existing project test command if different.

Optional only if approved:

```powershell
npm run build
```

Do not run dev server in Phase 7B planning.

## 21. Risks / Open Questions

Risks:

- Existing frontend test tooling may not be installed.
- Token source is deferred, so success-path auth integration cannot be fully verified yet.
- Workspace ID source is deferred, so workspace selection UX remains incomplete.
- API client can accidentally leak implementation details if response types are too broad.

Open questions:

- Should Phase 7C include tests only for utility functions, or also a minimal dashboard shell?
- What test runner is already configured for `apps/web`?
- Should `NEXT_PUBLIC_API_BASE_URL` be added to `.env.example` in Phase 7C?
- Should the API client return discriminated unions or throw typed errors?

Recommended Phase 7C answer:

- Implement utility functions and mocked tests first.
- Add `NEXT_PUBLIC_API_BASE_URL` placeholder.
- Keep dashboard shell UI deferred unless explicitly approved.
- Use typed `ApiResult<T>` rather than throwing by default.

## 22. Recommended Phase 7C Implementation Gate

Recommended next gated phase:

Phase 7C - Actual Frontend Connection Implementation

Phase 7C should:

- create API client utilities
- create typed context wrappers
- create dashboard state mapper
- add frontend tests if test tooling exists or is approved
- avoid login UI and workspace selector
- avoid business module UI

Recommended next prompt:

`Start Phase 7C actual frontend connection implementation`

