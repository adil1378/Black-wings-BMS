# Phase 6A Current User / Workspace API Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No API code, backend code changes, frontend code, SQL, Supabase commands, tests, package installs, or remote database actions are created by this document.

## 1. Phase 6A Purpose

Phase 6A plans the first useful backend APIs for authenticated user and workspace context.

The goal is to design safe, minimal endpoints that expose backend-resolved identity and workspace context without exposing secrets, trusting frontend authority, or implementing business modules.

## 2. Current Backend / Database / RLS State

Backend foundation:

- Config module exists.
- Database helper module exists.
- Auth dependency exists.
- Request context dependency exists.
- Authorization helpers exist.
- Safe errors exist.
- Focused backend tests pass.

Database foundation:

- `business_workspaces`
- `user_profiles`
- `workspace_memberships`
- `roles`
- `permissions`
- `role_permissions`
- `membership_roles`

RLS foundation:

- RLS is enabled on all 7 tables.
- Read policies exist for the approved minimum access paths.
- No normal-user write policies exist.
- No public/anonymous policies exist.
- Direct `permissions` and `role_permissions` visibility remains deferred.

Remote Supabase has not been touched.

## 3. Approved API Planning Scope

Plan these endpoints:

- `GET /api/v1/me`
- `GET /api/v1/workspaces/current`
- optional planning only: `GET /api/v1/workspaces`

Phase 6A does not approve implementation.

## 4. Endpoint Design Overview

The first API layer should:

- Use existing backend auth dependency.
- Resolve profile server-side.
- Resolve workspace membership server-side where workspace context is requested.
- Return safe response shapes.
- Avoid raw JWT claims.
- Avoid permissions exposure.
- Avoid service-role exposure.
- Avoid business actions.

Recommended router boundary:

- `services/api/app/routers/v1/context.py`

Recommended route prefix:

- `/api/v1`

## 5. GET /api/v1/me Response Shape

Purpose:

Return the authenticated user's backend-resolved profile and safe auth context.

Auth:

- Requires valid authenticated user.
- Requires active, non-deleted `user_profiles` row.

Response shape:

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
- service-role key
- database URL
- full JWT claims
- provider tokens
- permissions
- role assignments
- deleted profile fields

## 6. GET /api/v1/workspaces/current Response Shape

Purpose:

Return the current verified workspace context for the authenticated user.

Input:

- A workspace ID must be supplied in a controlled way.

Recommended initial strategy:

- Use a required request header: `X-Workspace-Id`.

Reason:

- A header keeps workspace context separate from URL route design and can later map cleanly to frontend workspace switching.

Response shape:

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
- role-permission mappings
- service-role data
- raw JWT claims
- secrets
- deleted records

## 7. Optional GET /api/v1/workspaces Response Shape

Purpose:

Return active workspaces where the authenticated user is an active member.

Status:

- Planning only.
- Do not implement until explicitly approved.

Possible response shape:

```json
{
  "workspaces": [
    {
      "id": "uuid",
      "name": "Workspace name",
      "slug": "workspace-slug",
      "membership_id": "uuid"
    }
  ]
}
```

Notes:

- Must exclude deleted workspaces.
- Must include only active memberships.
- Must not include all workspace memberships.
- Must not expose role/permission detail yet.

## 8. Auth Dependency Usage

Endpoints should use:

- `get_auth_context`
- `get_request_context`

Rules:

- Missing token returns safe 401.
- Invalid token returns safe 401.
- Auth identity is identity only.
- Auth identity does not grant workspace access by itself.

## 9. Request Context Dependency Usage

`GET /api/v1/me` should use:

- `get_request_context`

`GET /api/v1/workspaces/current` should use:

- `get_auth_context`
- database connection dependency
- `build_workspace_request_context`

The workspace endpoint must verify active profile and active membership before returning workspace context.

## 10. Workspace ID Input Strategy

Recommended initial input:

- `X-Workspace-Id` header.

Validation:

- Must be present.
- Must parse as UUID.
- Must be verified server-side against active membership.
- Must not be trusted because frontend sent it.

Rejected:

- Missing workspace ID.
- Invalid UUID.
- Workspace without active membership.
- Deleted/inactive workspace.

## 11. Backend Verification Rules

Backend must verify:

- JWT identity.
- Active profile.
- Active workspace.
- Active workspace membership.
- Non-deleted records.

Backend must not verify by:

- trusting frontend state
- trusting client-side permissions
- trusting hidden UI controls
- trusting raw workspace IDs without database lookup

## 12. RLS Responsibility Vs Backend Responsibility

RLS responsibility:

- Provide database-level defense in depth.
- Prevent broad cross-tenant reads.
- Hide soft-deleted records by default.
- Deny public/anonymous direct table access.

Backend responsibility:

- Authenticate request.
- Resolve profile.
- Resolve membership.
- Enforce route-level and business authorization.
- Shape safe responses.
- Prevent secret exposure.
- Keep service-role usage server-only.

## 13. Error Behavior

Expected errors:

- Missing token: 401.
- Invalid token: 401.
- Missing profile: 403.
- Missing workspace ID: 400.
- Invalid workspace ID: 400.
- Missing/inactive membership: 403.
- Unexpected internal error: safe 500.

Error responses must not expose:

- raw JWT
- secret values
- database URL
- SQL details
- service-role key
- cross-tenant record existence

## 14. Security And Secret-Safety Rules

Rules:

- Frontend is not authority.
- Backend authorizes business actions.
- Business workspace is tenant boundary.
- Backend must not trust frontend workspace IDs blindly.
- RLS protects tenant data at database level.
- Service-role key must never be exposed.
- No secrets in logs or responses.
- AI is not a superuser.
- Permissions visibility remains deferred.

## 15. Files Likely Needed In Phase 6B

Likely files to create:

- `services/api/app/routers/v1/__init__.py`
- `services/api/app/routers/v1/context.py`
- `services/api/tests/test_context_api.py`

Likely files to modify:

- `services/api/app/main.py`
- `services/api/app/dependencies/context.py`
- `services/api/tests/README.md`

Only modify dependency/context code if needed for safe route dependency composition.

## 16. Tests Likely Needed In Phase 6B

Likely tests:

- `/api/v1/me` requires auth.
- `/api/v1/me` returns safe profile response with mocked context.
- `/api/v1/me` does not expose raw JWT or secrets.
- `/api/v1/workspaces/current` requires `X-Workspace-Id`.
- `/api/v1/workspaces/current` rejects invalid UUID.
- `/api/v1/workspaces/current` returns safe context when membership is mocked as valid.
- `/api/v1/workspaces/current` does not expose permissions.
- Optional workspace list remains unimplemented unless approved.

Use mocks first.

Do not require real Supabase or remote database.

## 17. What Must Remain Deferred

Deferred:

- Business APIs.
- Frontend integration.
- Role/permission expansion.
- Direct permissions endpoint.
- `role_permissions` exposure.
- Workspace creation.
- Membership invitation.
- Team/member directory.
- Admin APIs.
- Profile update APIs.
- Seed data.
- New SQL migrations.
- Remote Supabase apply.
- AI, RAG, memory, workflows, integrations, billing, deployment.

## 18. Risks / Open Questions

Risks:

- Header-based workspace context may need refinement later.
- Returning `auth_user_id` in `/me` may be useful for debugging but should be reviewed before production.
- Current database context dependencies may need small composition helpers for route use.
- API response schemas should remain minimal until frontend needs are approved.

Open questions:

- Should `GET /api/v1/workspaces/current` use `X-Workspace-Id`, query parameter, or path parameter?
- Should `/me` return `auth_user_id`, or only internal profile ID?
- Should workspace name/slug be included in current workspace response now or deferred?
- Should `GET /api/v1/workspaces` be implemented in Phase 6B or remain deferred?

Recommended Phase 6B answer:

- Use `X-Workspace-Id`.
- Keep `/me` minimal.
- Keep current workspace response minimal.
- Defer workspace list unless explicitly approved.

## 19. Recommended Phase 6B Implementation Gate

Recommended next gated phase:

Phase 6B - Current User / Workspace API Implementation Planning Only

Phase 6B should decide:

- exact files to create or modify
- final response shapes
- final workspace ID input method
- route tests to create
- whether optional `GET /api/v1/workspaces` remains deferred

Recommended next prompt:

`Start Phase 6B current-user/workspace API implementation planning only`

