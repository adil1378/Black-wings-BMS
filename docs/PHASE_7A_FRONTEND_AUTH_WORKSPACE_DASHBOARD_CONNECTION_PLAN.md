# Phase 7A Frontend Auth / Workspace Dashboard Connection Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No frontend code, backend code, tests, packages, SQL, Supabase commands, migrations, server runs, or remote database actions are created by this document.

## 1. Phase 7A Purpose

Phase 7A plans how the frontend will connect to the existing backend current-user/workspace context APIs.

The goal is to define a safe frontend connection strategy for backend health, current user context, current workspace context, and basic dashboard shell states before implementing frontend code.

## 2. Current Frontend State

Current frontend state:

- Minimal Next.js/TypeScript foundation exists.
- No frontend auth integration exists.
- No login UI exists.
- No dashboard connection to backend exists.
- No workspace selector exists.
- No business dashboard modules exist.

Frontend must remain a client experience layer, not an authorization authority.

## 3. Current Backend API State

Verified backend endpoints:

- `GET /health`
- `GET /api/v1/me`
- `GET /api/v1/workspaces/current`

Deferred backend endpoint:

- `GET /api/v1/workspaces`

Verified local backend base URL:

- `http://127.0.0.1:8001`

Backend behavior already confirmed:

- `/api/v1/me` without token returns safe `401`.
- `/api/v1/workspaces/current` missing/invalid `X-Workspace-Id` returns safe `400`.
- Swagger/OpenAPI docs load locally.

## 4. Approved Frontend Planning Scope

Plan frontend connection for:

- backend health/status check
- current user context display from `GET /api/v1/me`
- current workspace context display from `GET /api/v1/workspaces/current`
- basic dashboard shell state model

Planning only. No frontend implementation is approved in Phase 7A.

## 5. Deferred Frontend Scope

Deferred:

- login UI
- signup UI
- Supabase frontend client integration
- workspace list
- workspace selector
- business dashboard modules
- role/permission UI
- AI/RAG/memory/workflow/integration/billing UI
- production auth/session handling
- direct database access

## 6. API Client Strategy

Frontend should use a small API client layer.

Recommended approach:

- Centralize backend fetch behavior in one module.
- Do not hardcode backend URL.
- Read backend base URL from public local env placeholder.
- Attach bearer token only when auth phase provides a safe token source.
- Attach `X-Workspace-Id` only as requested workspace context.
- Normalize safe API errors for UI states.

Do not:

- call database directly
- call service-role endpoints
- embed secrets
- treat client-side state as authorization

## 7. Environment Variable Strategy

Recommended placeholder:

- `NEXT_PUBLIC_API_BASE_URL`

Local default concept:

- `http://127.0.0.1:8001`

Rules:

- Public frontend env vars may contain public URLs only.
- Public frontend env vars must not contain service-role keys.
- Do not commit real secrets.
- Do not store backend database URLs in frontend env vars.

## 8. Auth Token Handling Strategy

Token source is deferred until frontend auth phase.

Phase 7B may plan placeholder behavior:

- no token available state
- manually injected dev token only if separately approved
- future Supabase session token source

Rules:

- Do not hardcode tokens.
- Do not print tokens.
- Do not store service-role keys.
- Do not treat token presence as business authorization.
- Backend still validates identity and workspace membership.

## 9. Workspace ID Handling Strategy

Workspace ID is requested context only.

Initial planning strategy:

- Use placeholder/dev workspace ID state until workspace selection exists.
- Send workspace ID to backend as `X-Workspace-Id`.
- Backend verifies active membership.

Frontend must not:

- assume workspace access because an ID is selected
- hide UI as a replacement for backend checks
- expose cross-workspace data

## 10. Dashboard State Model

Planned dashboard states:

- `loading`
- `unauthenticated`
- `authenticated_with_profile`
- `workspace_missing`
- `workspace_invalid`
- `workspace_verified`
- `error`

State meaning:

- `loading`: frontend is checking backend/user/workspace context.
- `unauthenticated`: backend returned safe `401`.
- `authenticated_with_profile`: `/me` returned safe profile context.
- `workspace_missing`: no workspace ID has been selected/provided.
- `workspace_invalid`: backend rejected workspace ID as invalid.
- `workspace_verified`: backend confirmed current workspace context.
- `error`: unexpected safe error state.

## 11. UI / UX Behavior Plan

UI should:

- show loading while context checks run
- show unauthenticated state when `/me` returns `401`
- show profile context only after backend response
- show workspace missing state when no workspace ID exists
- show workspace invalid state when backend rejects the workspace ID
- show workspace verified state only after backend confirms membership
- avoid displaying permissions or role mappings

Do not add business module UI in this phase.

## 12. Error Handling Plan

Frontend should map backend errors safely:

- `401`: unauthenticated
- `400` missing workspace header: workspace missing
- `400` invalid workspace header: workspace invalid
- `403`: forbidden or inactive membership/profile
- `500`: generic error

Do not expose:

- raw error stacks
- raw JWT
- authorization header
- database URL
- service-role key
- provider secrets
- permission internals

## 13. Secret-Safety Rules

Frontend must never store or expose:

- service-role key
- database URL
- provider secrets
- raw backend secrets
- payment secrets
- AI provider keys
- workflow secrets
- RAG/memory private data outside backend-approved responses

Secrets must not appear in:

- frontend payloads
- browser storage
- logs
- test snapshots
- generated docs with real values

## 14. Frontend Authority Boundaries

Rules:

- Frontend is not authority.
- Backend authorizes business actions.
- Backend verifies workspace membership.
- Frontend-selected workspace ID is only requested context.
- Permission-aware UI is experience only.
- Backend response is the source of truth for current context.
- AI is not a superuser.

Frontend must not:

- decide access by itself
- directly query database
- bypass backend APIs
- infer permission from hidden buttons
- expose service-role credentials

## 15. Files Likely Needed In Phase 7B

Likely files to create:

- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/context.ts`
- `apps/web/src/lib/api/types.ts`
- `apps/web/src/lib/dashboard/context-state.ts`

Likely files to modify:

- `apps/web/README.md`
- `.env.example`

Only if a minimal visible dashboard shell is approved:

- `apps/web/src/app/page.tsx`

Do not create login UI unless explicitly approved.

## 16. Tests Likely Needed In Phase 7B

Likely tests:

- API client builds backend URLs from environment.
- API client sends bearer token only when provided.
- API client sends `X-Workspace-Id` only when provided.
- `/me` response maps to authenticated state.
- `401` maps to unauthenticated state.
- missing workspace maps to workspace missing state.
- invalid workspace maps to workspace invalid state.
- verified workspace maps to workspace verified state.
- errors do not expose tokens or secrets.

Testing should use mocks.

Do not require real backend, real Supabase, or real tokens in first frontend tests.

## 17. Local Verification Plan

Future local verification may include:

- start backend on `127.0.0.1:8001`
- start frontend locally
- confirm frontend can reach backend health endpoint
- confirm frontend handles unauthenticated `/me`
- confirm frontend handles missing/invalid workspace context

Do not connect to remote Supabase.

## 18. Risks / Open Questions

Risks:

- Token source is not implemented yet.
- Workspace selection is not implemented yet.
- API client can accidentally become too broad if not kept small.
- Frontend state may be mistaken for authority if not clearly named.

Open questions:

- Should Phase 7B create only API client utilities, or also a minimal dashboard shell display?
- Should `NEXT_PUBLIC_API_BASE_URL` be added in Phase 7B?
- Should manual dev token input remain fully deferred?
- Should workspace ID be held in local dev state, route state, or future workspace selector state?

Recommended Phase 7B answer:

- Start with API client utilities and state mapping.
- Add `.env.example` placeholder for `NEXT_PUBLIC_API_BASE_URL`.
- Keep login, token acquisition, and workspace selector deferred.

## 19. Recommended Phase 7B Implementation Gate

Recommended next gated phase:

Phase 7B - Frontend Connection Implementation Planning Only

Phase 7B should decide:

- exact frontend files to create or modify
- whether to add API client utilities only
- whether to add a minimal dashboard shell display
- test strategy
- environment placeholder strategy

Recommended next prompt:

`Start Phase 7B frontend connection implementation planning only`

