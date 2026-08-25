# Phase 5F Focused Backend Tests Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No test files, code changes, pytest runs, server runs, Supabase commands, SQL changes, seed data, or remote database actions are created by this document.

## 1. Phase 5F Purpose

Phase 5F plans focused backend tests for the current FastAPI auth/database foundation before adding new APIs.

The goal is to verify the backend foundation with small unit tests and mocks first, without requiring remote Supabase, production secrets, migrations, seed data, frontend code, or business APIs.

## 2. Current Backend Verification Status

Current verified status:

- Phase 5C backend auth/database foundation is implemented.
- Phase 5D local backend verification plan exists.
- Phase 5E backend verification report exists.
- Backend dependencies are installed in `services/api/.venv`.
- Import checks passed.
- FastAPI started successfully on `http://127.0.0.1:8001`.
- Pytest is installed.
- No focused test files exist yet.
- No business APIs exist yet.
- No remote Supabase database has been touched.

## 3. Testing Goals

Testing should verify:

- Configuration loading is safe and predictable.
- Database helpers do not connect until explicitly called.
- Missing database configuration is handled safely.
- Auth dependency rejects missing and invalid tokens safely.
- Auth context and request context objects behave as expected.
- Request context lookup functions use safe query patterns.
- Authorization helpers allow/reject expected context states.
- API errors do not expose secrets.
- FastAPI app imports successfully.

## 4. Approved Test Scope

Approved Phase 5G test scope should include:

- Unit tests only.
- Mocked database connection behavior.
- Mocked JWT validation behavior where needed.
- No remote network calls.
- No real Supabase calls.
- No real database mutation.
- No seed data.
- No business API tests.

## 5. Files Likely To Create

Likely Phase 5G test files:

- `services/api/tests/test_config.py`
- `services/api/tests/test_database.py`
- `services/api/tests/test_auth_dependency.py`
- `services/api/tests/test_request_context.py`
- `services/api/tests/test_authorization.py`
- `services/api/tests/test_errors.py`
- `services/api/tests/test_app_import.py`

Optional:

- `services/api/tests/conftest.py`

Create optional fixtures only if they reduce duplication and stay simple.

## 6. Files Likely To Modify

Likely files to modify in Phase 5G:

- `services/api/tests/README.md`

Only modify backend implementation files if tests expose a confirmed defect and a separate fix is approved.

## 7. Files Not To Touch

Do not touch:

- `apps/web/`
- `supabase/migrations/`
- SQL migration files
- Supabase seed folders
- frontend files
- business module files
- AI, RAG, memory, workflow, integration, billing, or deployment files
- remote database configuration

## 8. Config Tests Plan

Test:

- `get_settings()` imports and returns settings.
- Defaults are safe for local development.
- Secret fields are not plain string representations in assertions.
- Placeholder environment values can be loaded through monkeypatch.

Do not:

- use real secrets
- print settings containing secret values
- require production env vars

## 9. Database Helper Tests Plan

Test:

- `get_database_pool()` raises `DatabaseNotConfiguredError` when `SUPABASE_DB_URL` is absent.
- `close_database_pool()` is safe when no pool exists.
- `acquire_connection()` can be tested with mocked pool behavior later if needed.

Do not:

- connect to real local Supabase in first focused test batch
- run migrations
- mutate database state

## 10. Auth Dependency Tests Plan

Test:

- Missing credentials returns safe 401.
- Non-bearer or malformed credentials return safe 401.
- Invalid JWT returns safe 401.
- Valid mocked JWT claims produce `AuthContext`.
- Raw tokens are not returned in context.

Mock:

- JWT decode behavior.
- JWKS client behavior if needed.

Do not:

- call remote JWKS endpoints
- use production tokens
- print tokens

## 11. Request Context Tests Plan

Test:

- `resolve_user_profile()` returns `UserProfileContext` for mocked active profile row.
- `resolve_user_profile()` raises safe missing profile error when no row exists.
- `resolve_workspace_membership()` returns `WorkspaceMembershipContext` for mocked active membership row.
- `resolve_workspace_membership()` raises safe inactive membership error when no row exists.
- `build_workspace_request_context()` combines auth, profile, and membership using mocked database calls.

Mock:

- asyncpg connection and `fetchrow()`.

Do not:

- use real database rows
- create seed data
- connect to remote database

## 12. Authorization Helper Tests Plan

Test:

- `require_authenticated_context()` returns a valid context.
- `require_workspace_context()` accepts matching workspace membership.
- `require_workspace_context()` rejects missing membership.
- `require_workspace_context()` rejects mismatched workspace ID.
- `deny_business_action()` returns safe forbidden error.

Do not:

- implement full RBAC tests yet
- test business permissions that do not exist

## 13. Error Handling Tests Plan

Test:

- safe status codes
- safe detail messages
- no raw token or secret exposure
- forbidden and unauthenticated helpers return expected HTTP exceptions

Do not:

- include real secrets in test strings
- snapshot sensitive payloads

## 14. FastAPI App Import / Startup Tests Plan

Test:

- `from app.main import app` succeeds.
- `/health` route exists as a non-business route if using FastAPI test client later.

Optional:

- Use FastAPI `TestClient` only if already available through FastAPI dependencies.

Do not:

- start a long-running server from pytest
- create business endpoints
- call remote services

## 15. Tests That Should Use Mocks Only

Mock-only tests:

- JWT decode and JWKS behavior.
- Database `fetchrow()` behavior.
- Database pool behavior.
- Request context resolution.
- Error handling paths.

Reason:

The first focused tests should validate local code behavior without external systems.

## 16. Tests That May Require Local Database Later

Later local integration tests may cover:

- asyncpg connection to local Supabase/PostgreSQL.
- profile lookup against real local rows.
- workspace membership lookup against real local rows.
- RLS behavior through local database roles.

These require separate approval because they may need local data setup.

## 17. Tests Explicitly Deferred

Deferred:

- Remote Supabase tests.
- Production JWT tests.
- Real Supabase JWKS integration tests.
- Seed data creation.
- Migration tests.
- Business API tests.
- Frontend tests.
- AI, RAG, memory, workflow, integration, billing, deployment tests.
- Full RBAC/permission engine tests.
- Audit/approval tests.

## 18. Safety Restrictions

Phase 5G tests must not:

- connect to remote Supabase
- run Supabase commands
- run migrations
- add seed data
- use production secrets
- print tokens
- print service-role keys
- modify frontend code
- create business APIs
- add unapproved packages
- rely on frontend authority
- bypass tenant isolation

## 19. Local Pytest Command Plan

Planned command for Phase 5G after test files are created:

```powershell
cd "C:\Users\Adil\OneDrive\Documents\backup for project\services\api"
```

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Optional lint command if approved:

```powershell
.\.venv\Scripts\python.exe -m ruff check .
```

Do not run these during Phase 5F planning.

## 20. Risks / Open Questions

Risks:

- Tests may reveal small naming or structure mismatches.
- Async dependency tests need careful mocking to avoid accidental real database calls.
- JWT tests should avoid testing real production security until issuer/JWKS strategy is finalized.
- Too much test scope could accidentally become business API implementation.

Open questions:

- Should Phase 5G include FastAPI `TestClient` health route test?
- Should Phase 5G include `ruff check .` after pytest?
- Should tests use only built-in `unittest.mock`, or is pytest monkeypatch enough?
- Should local database integration tests be a separate later phase?

## 21. Recommended Phase 5G Implementation Gate

Recommended next gated phase:

Phase 5G - Focused Backend Tests Implementation

Phase 5G should:

- Create focused backend unit tests.
- Use mocks for JWT and database behavior.
- Run local pytest.
- Avoid Supabase commands and remote database access.
- Avoid business API implementation.

Recommended next prompt:

`Start Phase 5G focused backend tests implementation`

