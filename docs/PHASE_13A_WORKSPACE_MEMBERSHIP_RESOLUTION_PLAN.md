# Phase 13A — Workspace Membership Resolution Plan

## 1. Purpose

Phase 13A plans how the backend should resolve the current workspace after JWT validation and user profile resolution.

The goal is to keep workspace access server-authoritative, safe, and ready for later workspace-scoped business data without implementing the workspace selector or business modules yet.

## 2. Current Status

Phase 12 is complete for the approved scope:

- backend JWT validation foundation exists
- frontend token forwarding exists
- backend profile resolver tests passed with 43 passing tests
- dashboard session detection fix is complete
- `/login` stale dev-server issue was resolved by clean restart
- no token, cookie, or Authorization header exposure was observed

Workspace membership resolution remains deferred.

## 3. Backend Authority Rule

The backend remains the authority for workspace access.

The frontend session proves only that the browser has a Supabase auth session. It does not prove profile ownership, workspace membership, role, permission, or business data access.

For any protected business action, the backend must verify:

1. the bearer token is valid
2. the authenticated user has a resolved backend profile
3. the profile has valid workspace membership
4. the requested business data belongs to the authorized workspace

## 4. Workspace Membership Table Assumptions

Expected membership model:

- a `workspaces` table stores workspace records
- a `workspace_memberships` table links user profiles to workspaces
- membership rows likely include `workspace_id`, `user_profile_id` or equivalent, and a role field
- active/deleted/disabled flags may exist and should be respected if present

Implementation should inspect existing schema and migrations in a later phase before assuming final column names.

## 5. Workspace ID Source Strategy

Initial current-workspace strategy should stay conservative.

Preferred order for future implementation:

1. If the backend already has a single active membership for the profile, resolve that workspace as current.
2. If multiple memberships exist and no current workspace preference exists, return a safe `workspace_selection_required` or `workspace_missing` state.
3. If a workspace id is supplied later by the frontend, treat it only as a request and verify membership server-side before using it.
4. Do not trust a frontend-provided workspace id without backend membership verification.

Workspace selector behavior remains deferred.

## 6. Current Workspace Endpoint Behavior

`/api/v1/workspaces/current` should eventually follow this flow:

1. validate `Authorization: Bearer <token>`
2. resolve backend user profile from validated JWT subject
3. resolve workspace membership for that profile
4. return safe current workspace summary if exactly one valid current workspace is available
5. return safe missing/selection-required response if no unambiguous workspace can be resolved
6. return safe unauthorized response if a requested workspace is not a valid membership

The endpoint should not expose internal membership rows, raw permissions internals, database errors, tokens, JWT claims, or env values.

## 7. Safe Workspace Missing Behavior

Workspace missing should be safe and non-crashing.

Expected safe cases:

- authenticated user has a profile but no workspace membership
- authenticated user has inactive/deleted memberships only
- authenticated user has multiple memberships but no current workspace selection strategy yet
- current workspace preference points to a missing or inactive workspace

Suggested safe labels:

- `workspace_missing`
- `workspace_selection_required`
- `workspace_deferred`

HTTP status should follow existing backend style. A safe `403` may be appropriate when the user is authenticated but has no usable workspace membership. A safe `404` or structured missing state may be appropriate if the project already uses that style.

## 8. Safe Unauthorized Workspace Behavior

Unauthorized workspace behavior should distinguish valid authentication from invalid membership.

Expected safe cases:

- user is authenticated and profile exists
- requested workspace id exists but user is not a member
- requested workspace id belongs to another account or tenant
- membership exists but is inactive, deleted, or disabled

Recommended response:

- safe `403` authorization failure
- no database details
- no membership internals
- no token/JWT details
- no indication that would leak another workspace's private data

## 9. Role And Permission Basics

Phase 13 should only establish minimal role-aware membership resolution.

Possible role fields:

- owner
- admin
- member
- viewer

Initial implementation should only return safe role information if already part of the existing public workspace context contract.

Permission checks for business modules should remain deferred until workspace membership resolution is stable.

## 10. Business Data Workspace Scope Rule

All future protected business data must be workspace-scoped.

Backend services and queries should require a verified workspace context before returning or mutating business data.

Frontend-provided workspace identifiers are hints only. The backend must verify membership before using them.

## 11. Tests Needed Later

Future implementation tests should cover:

- `/health` remains unaffected
- missing token remains safe `401`
- invalid token remains safe `401`
- valid token with missing profile remains safe profile-missing behavior
- valid profile with one active workspace membership returns safe workspace summary
- valid profile with no membership returns safe workspace-missing behavior
- valid profile with inactive/deleted membership is rejected safely
- requested workspace without membership returns safe `403`
- response does not expose tokens, cookies, Authorization headers, JWT claims, env values, DB URLs, service-role keys, or raw membership rows
- business data access remains deferred or blocked without verified workspace context

Use mocked/fake data only unless a later phase explicitly approves local/remote verification.

## 12. Manual Verification Plan Later

Later manual verification should check visible UI state only:

- backend starts
- frontend starts
- dashboard loads logged out safely
- user logs in manually in browser without sharing credentials
- dashboard loads after login
- current workspace shows found, missing, or selection-required safely
- no token/cookie/header appears in UI
- no blocking runtime error appears

Do not inspect browser storage, cookies, request headers, Authorization headers, JWT claims, or env values.

## 13. Deferred Scope

Deferred beyond Phase 13A:

- implementation of workspace membership resolver
- workspace selector/list UI
- workspace switching
- workspace creation
- business dashboard modules
- protected business data queries
- fine-grained permission enforcement beyond basic membership planning
- AI/RAG/memory/workflow/integration/billing/deployment UI

## 14. Security And Redaction Rules

Do not expose or print:

- tokens
- cookies
- Authorization headers
- JWT claims
- browser storage
- env values
- service-role key
- JWT secret
- DB URLs
- database passwords
- raw membership rows
- internal permission implementation details

Reports should use safe labels and variable names only.

## 15. Risks And Open Questions

Open questions for Phase 13B/13C:

- What are the exact existing workspace and membership table names and columns?
- Is there already a current workspace preference field?
- Should multiple memberships return selection-required or first-created workspace?
- What existing API error style should workspace missing use?
- Which safe workspace fields should the dashboard display first?
- Are inactive/deleted membership flags already present in schema?

## 16. Recommended Next Gate

Start Phase 13B — Workspace Membership Resolution Implementation Planning only.
