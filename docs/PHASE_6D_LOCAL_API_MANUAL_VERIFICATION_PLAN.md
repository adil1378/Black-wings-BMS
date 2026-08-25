# Phase 6D Local API Manual Verification Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No server is started, no tests are run, and no remote systems are touched by this document.

## 1. Phase 6D Purpose

Phase 6D plans local manual verification for the current FastAPI backend and the newly implemented context endpoints.

The goal is to confirm that the API starts locally, Swagger/OpenAPI docs are visible, approved endpoints appear, and unauthenticated or malformed requests fail safely.

## 2. Current API Implementation Status

Implemented:

- `GET /api/v1/me`
- `GET /api/v1/workspaces/current`

Existing:

- `GET /health`

Deferred:

- `GET /api/v1/workspaces`

Test status:

```text
33 passed in 0.67s
```

## 3. Manual Verification Goals

Manual verification should confirm:

- Local API server starts on `127.0.0.1:8001`.
- Swagger docs open locally.
- Approved endpoints are visible.
- Deferred workspace list endpoint is not present.
- Unauthenticated requests fail safely.
- Missing workspace header fails safely.
- Invalid workspace header fails safely.
- No secrets, raw JWTs, permissions, or `role_permissions` are exposed.

## 4. Pre-Checks

Before Phase 6E execution:

- Confirm current folder is `services/api`.
- Confirm `.venv` exists.
- Confirm tests already passed.
- Confirm port `8001` is free or choose another approved local port.
- Confirm no remote Supabase project is linked or needed.
- Confirm no real secrets will be used.

## 5. Local Server Startup Command

Planned command:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Use local server only.

Stop the server after manual verification is complete.

## 6. Swagger / OpenAPI Docs Verification

Open locally:

```text
http://127.0.0.1:8001/docs
```

Verify:

- Swagger UI loads.
- API title appears.
- Existing health endpoint appears.
- `GET /api/v1/me` appears.
- `GET /api/v1/workspaces/current` appears.
- `GET /api/v1/workspaces` does not appear.

## 7. Endpoint Visibility Checklist

Expected visible endpoints:

- `GET /health`
- `GET /api/v1/me`
- `GET /api/v1/workspaces/current`

Expected absent endpoint:

- `GET /api/v1/workspaces`

## 8. GET /api/v1/me Manual Verification Plan

Manual check:

- Call without token.

Expected:

- Safe `401` response.
- No raw JWT.
- No secret values.
- No permissions.
- No `role_permissions`.

Do not use production tokens.

Authenticated success-path manual testing remains deferred until local token strategy is approved.

## 9. GET /api/v1/workspaces/current Manual Verification Plan

Manual checks:

- Call without token.
- Call without `X-Workspace-Id`.
- Call with invalid `X-Workspace-Id`.

Expected:

- Missing auth should fail safely.
- Missing workspace header should fail safely.
- Invalid workspace header should fail safely.
- No database URL or secret should appear.
- No permission vocabulary should appear.
- No `role_permissions` should appear.

Authenticated success-path manual testing remains deferred until local token and local database row strategy is approved.

## 10. Expected Unauthenticated Behavior

Unauthenticated requests should return safe authentication errors.

Expected:

- `GET /api/v1/me` returns `401`.
- `GET /api/v1/workspaces/current` returns safe auth or header validation behavior depending dependency order.

No response should expose:

- raw authorization header
- token value
- service-role key
- database URL
- SQL detail

## 11. Expected Missing Workspace Header Behavior

For `GET /api/v1/workspaces/current` without `X-Workspace-Id`:

Expected:

- safe `400`
- detail: `X-Workspace-Id header is required.`
- no database connection required
- no secret exposure

## 12. Expected Invalid Workspace Header Behavior

For `GET /api/v1/workspaces/current` with invalid `X-Workspace-Id`:

Expected:

- safe `400`
- detail: `X-Workspace-Id header must be a valid UUID.`
- no database connection required
- no secret exposure

## 13. What Not To Verify Yet

Do not verify yet:

- real authenticated success flow
- real Supabase JWT validation
- real database-backed profile lookup
- real workspace membership lookup
- workspace list endpoint
- business APIs
- frontend integration
- role/permission APIs
- AI, RAG, memory, workflow, integration, billing, deployment behavior
- remote Supabase behavior

## 14. Safety Restrictions

Do not:

- use production tokens
- use real secrets
- connect to remote Supabase
- run Supabase commands
- run migrations
- add seed data
- modify SQL migrations
- modify frontend code
- implement new APIs
- implement `GET /api/v1/workspaces`
- test business APIs
- call external services

## 15. Local-Only Commands

Planned local command:

```powershell
cd "C:\Users\Adil\OneDrive\Documents\backup for project\services\api"
```

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Planned local browser URL:

```text
http://127.0.0.1:8001/docs
```

Optional local endpoint URLs:

```text
http://127.0.0.1:8001/health
http://127.0.0.1:8001/api/v1/me
http://127.0.0.1:8001/api/v1/workspaces/current
```

## 16. Risks / Open Questions

Risks:

- Port `8001` may be occupied.
- Browser may show stale connection if server is not running.
- Unauthenticated behavior for `/workspaces/current` may depend on dependency order.
- Success-path manual testing needs a local token/database row strategy and remains deferred.

Open questions:

- Should Phase 6E include only Swagger/manual browser checks?
- Should Phase 6E call unauthenticated endpoints manually?
- Should authenticated local success testing be a separate later phase?

## 17. Recommended Phase 6E Manual Verification Execution Gate

Recommended next gated phase:

Phase 6E - Local API Manual Verification Execution

Phase 6E should:

- start the local API server on `127.0.0.1:8001`
- open Swagger docs
- verify endpoint visibility
- verify safe unauthenticated and malformed request behavior
- avoid real secrets and remote systems

Recommended next prompt:

`Start Phase 6E local API manual verification execution`

