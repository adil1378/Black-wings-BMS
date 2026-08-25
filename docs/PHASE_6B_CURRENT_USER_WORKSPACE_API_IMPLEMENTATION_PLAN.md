# Phase 6B Current User / Workspace API Implementation Plan

Project: AI Business Operating System / Black Wings

Status: Implementation planning only. No API code, tests, backend code changes, frontend code, SQL, Supabase commands, migrations, package installs, server runs, or remote database actions are created by this document.

## 1. Phase 6B Purpose

Phase 6B converts the Phase 6A current-user/workspace API plan into a precise implementation plan.

The goal is to define the exact endpoint scope, route structure, dependency usage, response shapes, files, tests, verification commands, and safety boundaries before actual API code is created.

## 2. Current Backend Foundation Summary

Current backend foundation:

- FastAPI application exists.
- Config module exists.
- Database helper module exists.
- Auth dependency exists.
- Request context dependency exists.
- Authorization helpers exist.
- Safe errors exist.
- Focused backend tests pass.

Current database/RLS foundation:

- Identity/workspace migration passed local testing.
- RLS read policy migration passed local testing.
- No normal-user write policies exist.
- No public/anonymous policies exist.
- Direct permissions and role-permission visibility remain deferred.

## 3. Approved Endpoint Scope

Approved for Phase 6C planning/implementation:

- `GET /api/v1/me`
- `GET /api/v1/workspaces/current`

Both endpoints are context APIs only. They must not mutate state or implement business modules.

## 4. Deferred Endpoint Scope

Deferred:

- `GET /api/v1/workspaces`
- workspace creation
- membership invitation
- role/permission APIs
- profile update APIs
- business module APIs
- frontend integration

`GET /api/v1/workspaces` should remain planning-only until explicitly approved.

## 5. Workspace ID Input Decision

Decision:

- Use `X-Workspace-Id` header for `GET /api/v1/workspaces/current`.

Rules:

- `GET /api/v1/me` does not require `X-Workspace-Id`.
- `GET /api/v1/workspaces/current` requires `X-Workspace-Id`.
- Header value must parse as UUID.
- Header value must be verified server-side against active workspace membership.
- Frontend-provided workspace ID is not authority.

Expected error behavior:

- Missing header: safe 400.
- Invalid UUID: safe 400 or FastAPI validation 422.
- No active membership: safe 403.

## 6. GET /api/v1/me Implementation Plan

Purpose:

Return the authenticated user's backend-resolved profile and safe auth context.

Dependency:

- `get_request_context`

Response:

```json
{
  "auth": {
    "auth_user_id": "uuid"
  },
  "profile": {
    "id": "uuid",
    "auth_user_id": "uuid"
  }
}
```

Do not include:

- raw JWT
- full JWT claims
- service-role key
- database URL
- permissions
- role assignments
- deleted fields
- secrets

## 7. GET /api/v1/workspaces/current Implementation Plan

Purpose:

Return the current verified workspace context for the authenticated user.

Input:

- Required `X-Workspace-Id` header.

Dependencies:

- `get_auth_context`
- database connection dependency
- `build_workspace_request_context`

Response:

```json
{
  "workspace": {
    "id": "uuid"
  },
  "membership": {
    "id": "uuid",
    "workspace_id": "uuid",
    "user_profile_id": "uuid"
  },
  "profile": {
    "id": "uuid"
  }
}
```

Do not include:

- permission vocabulary
- `role_permissions`
- global role detail
- raw JWT claims
- secrets
- deleted records

## 8. Response Schemas / Data Shape Plan

Recommended schema style:

- Use Pydantic response models in the route module.
- Keep schemas local to the context router for now.
- Promote to shared schema modules later only when reuse is clear.

Planned models:

- `AuthSummary`
- `ProfileSummary`
- `MeResponse`
- `WorkspaceSummary`
- `MembershipSummary`
- `CurrentWorkspaceResponse`

All IDs should be UUID values serialized safely by FastAPI/Pydantic.

## 9. Router Structure Plan

Create:

- `services/api/app/routers/v1/__init__.py`
- `services/api/app/routers/v1/context.py`

Router:

- prefix: `/api/v1`
- tags: `context`

Routes:

- `GET /me`
- `GET /workspaces/current`

Full paths:

- `/api/v1/me`
- `/api/v1/workspaces/current`

## 10. Main App Router Registration Plan

Modify:

- `services/api/app/main.py`

Plan:

- Import the v1 context router.
- Register it with the FastAPI app.
- Keep `/health` unchanged.
- Do not add business routes.

## 11. Dependency Usage Plan

`GET /api/v1/me`:

- Use `RequestContext = Depends(get_request_context)`.

`GET /api/v1/workspaces/current`:

- Read `X-Workspace-Id` header.
- Parse as UUID.
- Use `AuthContext = Depends(get_auth_context)`.
- Use database connection dependency.
- Call `build_workspace_request_context`.

The route must not trust the workspace ID until backend membership lookup succeeds.

## 12. Backend Verification Rules

Backend must verify:

- authenticated identity
- active user profile
- active workspace
- active workspace membership
- non-deleted records

Backend must not verify by:

- frontend state
- hidden UI controls
- client-side permission flags
- raw workspace ID without lookup

## 13. Error Behavior Plan

Expected errors:

- missing auth: 401
- invalid auth: 401
- missing profile: 403
- missing `X-Workspace-Id`: 400
- invalid workspace ID: 400
- missing/inactive membership: 403
- unexpected internal error: safe 500

Errors must not reveal:

- raw JWT
- service-role key
- database URL
- SQL details
- cross-tenant existence details
- secrets

## 14. Secret-Safety And Response-Safety Plan

Responses must not include:

- raw JWT
- authorization header
- service-role key
- Supabase database URL
- provider credentials
- direct permission vocabulary
- `role_permissions`
- secrets

Logs must not include:

- raw tokens
- service-role keys
- database URLs
- production secrets

## 15. Files To Create In Phase 6C

Create:

- `services/api/app/routers/v1/__init__.py`
- `services/api/app/routers/v1/context.py`
- `services/api/tests/test_context_api.py`

## 16. Files To Modify In Phase 6C

Modify:

- `services/api/app/main.py`
- `services/api/tests/README.md`

Modify only if needed for route dependency composition:

- `services/api/app/dependencies/context.py`

No other backend files should be changed unless a clear issue is found and approved.

## 17. Files Not To Touch

Do not touch:

- `apps/web/`
- `supabase/migrations/`
- SQL migration files
- Supabase seed files
- deployment files
- AI/RAG/memory/workflow/integration/billing files
- remote Supabase configuration

## 18. Tests To Create / Update In Phase 6C

Create:

- `services/api/tests/test_context_api.py`

Test cases:

- `/api/v1/me` requires authentication.
- `/api/v1/me` returns safe profile/auth response with mocked context.
- `/api/v1/me` does not expose raw JWT, secrets, permissions, or roles.
- `/api/v1/workspaces/current` requires `X-Workspace-Id`.
- `/api/v1/workspaces/current` rejects invalid workspace ID.
- `/api/v1/workspaces/current` returns safe workspace/membership/profile response with mocked valid context.
- `/api/v1/workspaces/current` does not expose permissions or secrets.
- Optional `/api/v1/workspaces` is not implemented.

Use mocks and dependency overrides.

Do not require real Supabase or remote database.

## 19. Local Verification Commands

After Phase 6C implementation:

```powershell
cd "C:\Users\Adil\OneDrive\Documents\backup for project\services\api"
```

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Optional local startup check if tests pass:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Do not run Supabase commands.

## 20. Risks / Open Questions

Risks:

- Header-based workspace context may need future refinement.
- `auth_user_id` exposure in `/me` should be reviewed before production.
- Route dependency overrides must be used carefully in tests.
- Current response shapes are minimal and may need frontend-driven refinement later.

Open questions:

- Should `/me` include `auth_user_id`, or only internal profile ID?
- Should current workspace response include workspace name/slug now or defer?
- Should invalid workspace ID return custom 400 or FastAPI validation 422?
- Should `GET /api/v1/workspaces` remain deferred through Phase 6C?

Recommended Phase 6C answers:

- Keep `/me` minimal.
- Include `auth_user_id` for now because it is already part of backend identity context.
- Keep current workspace response ID-only.
- Use custom safe 400 for missing/invalid `X-Workspace-Id`.
- Keep workspace list deferred.

## 21. Recommended Phase 6C Implementation Gate

Recommended next gated phase:

Phase 6C - Actual Current User / Workspace API Implementation

Phase 6C should:

- Create the context router.
- Register the router.
- Add focused API tests.
- Run pytest.
- Avoid frontend integration.
- Avoid Supabase commands.
- Avoid business modules.

Recommended next prompt:

`Start Phase 6C actual current-user/workspace API implementation`

