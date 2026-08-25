# Phase 13B — Workspace Membership Resolution Implementation Plan

## 1. Purpose

Phase 13B plans the implementation path for backend workspace membership resolution.

The implementation goal for Phase 13C is to let the backend resolve a safe current workspace after JWT validation and profile resolution, while keeping the workspace selector, workspace list, business modules, and protected business data access deferred.

## 2. Current Status

Relevant completed context:

- Phase 12 final closure summary exists.
- Backend JWT validation foundation is complete.
- Frontend token forwarding is complete.
- Backend profile resolver tests passed with 43 passing tests.
- Dashboard session detection fix is complete.
- `/login` stale dev-server issue was resolved after clean restart.
- No token, cookie, Authorization header, env value, or secret exposure was observed.

From Phase 13A:

- backend remains authority for workspace access
- frontend session is not business authority
- workspace membership must be verified server-side
- frontend-provided workspace ids are hints only
- all future business data must be workspace-scoped

## 3. Approved Phase 13C Implementation Scope

Phase 13C should implement only the backend workspace membership foundation:

- inspect current workspace/context resolver structure
- resolve current workspace from an already-resolved authenticated profile
- query or mock `workspace_memberships` using the resolved profile id
- return safe current workspace context when membership is found
- return safe workspace-missing behavior when no usable membership exists
- return safe unauthorized behavior for invalid requested workspace membership if request support already exists
- add focused backend tests with mocked/fake data

Phase 13C should not implement workspace selector UI, workspace list UI, workspace switching UI, workspace creation, or business modules.

## 4. Deferred Scope

Deferred beyond Phase 13C:

- workspace selector/list UI
- workspace switching workflow
- workspace creation/invitation flow
- user-facing workspace administration
- protected business module queries
- full fine-grained permission model
- AI/RAG/memory/workflow/integration/billing/deployment UI
- direct remote database verification unless separately approved

## 5. Files To Inspect In Phase 13C

Likely backend files to inspect:

- `services/api/app/api/routes/v1/context.py`
- `services/api/app/dependencies/auth.py`
- `services/api/app/core/config.py`
- `services/api/app/core/errors.py`
- `services/api/app/models/*`
- `services/api/app/schemas/*`
- `services/api/app/db/*`
- `services/api/tests/*`
- existing migration files for understanding only

Likely docs to keep nearby:

- `docs/PHASE_12_FINAL_CLOSURE_SUMMARY.md`
- `docs/PHASE_13A_WORKSPACE_MEMBERSHIP_RESOLUTION_PLAN.md`

## 6. Files Likely To Modify In Phase 13C

Likely backend files to modify if the existing project structure supports them:

- `services/api/app/api/routes/v1/context.py`
- `services/api/app/core/errors.py` only if a shared safe error label is needed
- `services/api/app/models/*` only if existing project patterns require model updates
- `services/api/app/schemas/*` only if existing project patterns require response schema updates
- `services/api/app/db/*` only if existing project patterns require query helper updates
- `services/api/tests/*`
- `docs/PHASE_13C_WORKSPACE_MEMBERSHIP_RESOLUTION_IMPLEMENTATION_REPORT.md`

Avoid modifying:

- frontend code
- env files
- SQL migrations
- package/lock files

## 7. Workspace Membership Lookup Strategy

The backend should use the resolved authenticated profile id as the membership lookup identity.

Planned flow:

1. validate `Authorization: Bearer <token>` through the existing JWT dependency
2. resolve backend profile using the existing profile resolver
3. use the resolved profile id to query `workspace_memberships`
4. require active/non-deleted membership if the schema supports those fields
5. resolve the linked workspace record if needed for safe display fields
6. return only a safe workspace summary

The backend must not trust frontend-provided profile id, user id, role, membership id, or workspace access claims.

## 8. Workspace ID Source Strategy

Initial strategy should be conservative:

- If the profile has exactly one active usable workspace membership, treat it as the current workspace.
- If the profile has zero usable memberships, return safe `workspace_missing` behavior.
- If the profile has multiple usable memberships and there is no existing current-workspace preference, return safe `workspace_selection_required` or equivalent deferred state.
- If a workspace id is provided in the future, verify membership server-side before accepting it.

Frontend-provided workspace ids must never be treated as authorization.

## 9. /api/v1/workspaces/current Behavior Plan

Future `/api/v1/workspaces/current` behavior should be:

- missing/invalid/expired token -> safe `401`
- valid token but missing profile -> existing safe profile-missing behavior
- valid profile but no usable membership -> safe workspace-missing behavior
- valid profile with exactly one usable current workspace -> safe workspace summary
- valid profile but requested unauthorized workspace -> safe `403`
- multiple workspaces with no selector/current preference -> safe selection-required/deferred state

Response should avoid raw database rows and return only safe fields needed by the dashboard.

## 10. Safe Workspace Missing Behavior

Workspace missing is acceptable and non-crashing when:

- no membership exists for the resolved profile
- only inactive/deleted memberships exist
- linked workspace is inactive/deleted if the schema supports that state
- multiple memberships exist but current selection is not implemented yet

Recommended safe labels:

- `workspace_missing`
- `workspace_selection_required`
- `workspace_deferred`

The dashboard should be able to show Workspace Missing or Workspace Deferred safely.

## 11. Safe 403 Unauthorized Behavior

Unauthorized workspace access should return a safe `403` when:

- a requested workspace id is not linked to the resolved profile
- membership exists but is inactive, deleted, disabled, or insufficient
- user attempts to access a workspace outside their membership scope

The response must not reveal private workspace data, membership internals, raw SQL/database errors, token details, JWT claims, env values, or service-role information.

## 12. Role Basics

Phase 13C should support only minimal role awareness if the schema already has role data.

Possible role values:

- owner
- admin
- member
- viewer

Initial response may include a safe role label only if that is already part of the intended public workspace context. Fine-grained permission enforcement should remain deferred until workspace membership resolution is stable.

## 13. Business Data Workspace Scope Rule

All future protected business data must require verified workspace context.

Business queries and mutations should eventually receive a backend-verified workspace id, not a raw frontend-provided workspace id.

Phase 13C should not add business data access. It should only prepare the backend context foundation.

## 14. Tests Needed For Phase 13C

Focused backend tests should cover:

- `/health` remains unaffected
- missing token remains safe `401`
- invalid token remains safe `401`
- valid authenticated profile with one active membership returns safe workspace context
- valid authenticated profile with no membership returns safe workspace-missing behavior
- inactive/deleted membership is ignored or rejected safely if supported by schema
- multiple memberships without current selection returns safe selection-required/deferred behavior if applicable
- requested workspace without membership returns safe `403` if request support exists
- response does not include tokens, cookies, Authorization headers, JWT claims, env values, DB URLs, service-role keys, or raw membership rows
- existing profile resolver tests still pass

Use mocked/fake data only unless later explicitly approved.

## 15. Verification Plan

Local verification after Phase 13C should start with backend tests only:

- run backend pytest from `services/api`
- confirm existing JWT/profile tests still pass
- confirm new workspace membership tests pass

Manual browser verification should be a later phase and should report only visible safe labels:

- dashboard loads
- user can login manually without sharing credentials
- current workspace shows found, missing, or deferred safely
- no token/cookie/header is visible
- no blocking runtime error appears

Do not inspect browser storage, cookies, request headers, Authorization headers, JWT claims, or env values.

## 16. Security And Redaction Rules

Do not expose or print:

- tokens
- cookies
- Authorization headers
- JWT claims
- browser storage
- env values
- service-role key
- JWT secret
- DB URL
- database passwords
- raw workspace rows
- raw membership rows
- internal permission implementation details

Reports should use safe labels and variable names only.

## 17. Risks And Open Questions

Open questions for Phase 13C:

- What exact table and column names exist for workspace memberships?
- Does the schema link memberships to profile id, auth user id, or both?
- Does membership have active/deleted/disabled flags?
- Does workspace have active/deleted flags?
- Is there an existing current workspace preference?
- Should multiple memberships return selection-required immediately?
- Which safe workspace fields should be returned to the dashboard?
- Should missing workspace be `403`, `404`, or a structured safe state according to existing API style?

## 18. Recommended Phase 13C Gate

Start Phase 13C — Workspace Membership Resolution Implementation only.
