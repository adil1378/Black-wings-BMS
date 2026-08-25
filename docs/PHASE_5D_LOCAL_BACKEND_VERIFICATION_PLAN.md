# Phase 5D Local Backend Verification Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No packages are installed, no tests are run, no backend server is started, and no Supabase commands are run by this document.

## 1. Phase 5D Purpose

Phase 5D plans how to verify the Phase 5C backend auth/database foundation locally before moving to the next implementation step.

The purpose is to validate imports, dependency installation, FastAPI startup, configuration loading, database pool creation, auth/JWT structure, request context lookup, authorization helpers, and safe error behavior without touching a remote database.

## 2. Current Backend Implementation Summary

Phase 5C created:

- `services/api/app/core/config.py`
- `services/api/app/core/database.py`
- `services/api/app/core/errors.py`
- `services/api/app/dependencies/init.py`
- `services/api/app/dependencies/auth.py`
- `services/api/app/dependencies/context.py`

Phase 5C modified:

- `services/api/pyproject.toml`
- `services/api/app/core/auth_context.py`
- `services/api/app/core/request_context.py`
- `services/api/app/core/authorization.py`
- `.env.example`
- `services/api/README.md`

Packages declared but not installed:

- `pydantic-settings`
- `PyJWT[crypto]`
- `asyncpg`

## 3. Verification Goals

Phase 5D verification should confirm:

- Dependencies can install locally.
- Backend modules import correctly.
- Configuration loads placeholder/local values safely.
- FastAPI app can start locally.
- Database pool code can connect only to local Supabase/PostgreSQL when local values are provided.
- Auth dependency rejects missing or invalid tokens safely.
- Request context lookup functions are structurally callable.
- Authorization helpers behave safely.
- Errors do not expose secrets.
- No remote Supabase database is touched.

## 4. Pre-Checks

Before Phase 5E execution, confirm:

- Current directory is the project root.
- `services/api/pyproject.toml` exists.
- Local Python 3.11+ is available.
- Local Supabase is running only if database connection verification is approved.
- Docker/local Supabase access works in normal Windows PowerShell if needed.
- No remote Supabase project is linked.
- No real secrets are committed.

## 5. Dependency Install Strategy

Phase 5E should install only the dependencies already approved in Phase 5C:

- `pydantic-settings`
- `PyJWT[crypto]`
- `asyncpg`

No extra packages should be installed.

Recommended strategy:

- Use the project backend environment only.
- Do not install global Python packages.
- Do not add unapproved packages.
- Do not install `supabase-py`, `python-jose`, `psycopg`, SQLAlchemy, SQLModel, or ORM packages.

## 6. Environment Variable Strategy

Use local-only values.

Required for import/startup checks:

- `APP_ENV=local`

Required for database connection checks only:

- `SUPABASE_DB_URL`

Required for JWT validation checks only:

- `SUPABASE_JWT_ISSUER`
- `SUPABASE_JWKS_URL` or `SUPABASE_JWT_SECRET`

Rules:

- Do not put real secrets into docs.
- Do not paste real tokens into reports.
- Do not commit `.env` with real values.
- Use placeholders in `.env.example` only.
- Use local Supabase values only for local tests.

## 7. Local Supabase / Database Dependency Check

Database verification should target local Supabase/PostgreSQL only.

If Docker/local Supabase access is needed, run Docker and Supabase commands from normal Windows PowerShell as the normal Windows user, not from a restricted sandbox session.

Do not:

- run `supabase login`
- run `supabase link`
- run `supabase db push`
- connect to production
- connect to remote Supabase

## 8. Python Import Verification Plan

Verify imports before starting the server.

Planned checks:

- Import `app.main`.
- Import `app.core.config`.
- Import `app.core.database`.
- Import `app.core.errors`.
- Import `app.core.auth_context`.
- Import `app.core.request_context`.
- Import `app.core.authorization`.
- Import `app.dependencies.auth`.
- Import `app.dependencies.context`.

Imports should not connect to the database.

## 9. FastAPI Startup Verification Plan

After dependency installation and import checks:

- Start FastAPI locally.
- Verify `/health`.
- Confirm no business APIs were added.
- Confirm startup does not require remote Supabase.
- Confirm startup does not log secrets.

FastAPI startup should happen only after dependencies are installed.

## 10. Database Pool Verification Plan

Database pool verification should be local-only.

Planned checks:

- Set local `SUPABASE_DB_URL`.
- Create an asyncpg pool.
- Run a minimal safe read query such as `select 1`.
- Close the pool.

Do not:

- run migrations from backend code
- modify data
- seed data
- touch remote database

## 11. Auth / JWT Verification Plan

JWT verification should be treated as structured but not production-final.

Planned local checks:

- Missing token returns safe 401.
- Malformed bearer header returns safe 401.
- Invalid token returns safe 401.
- Raw token is not logged or returned.

Full production JWT verification remains deferred until the final Supabase JWKS/issuer strategy is confirmed.

## 12. Request Context Verification Plan

Request context verification should check:

- `resolve_user_profile` rejects missing profile safely.
- Active profile lookup works when local test data exists.
- `resolve_workspace_membership` rejects missing or inactive membership safely.
- Active membership lookup works when local test data exists.
- Frontend workspace IDs are treated only as requested context and verified against the database.

Do not create seed data unless separately approved.

## 13. Authorization Helper Verification Plan

Verify:

- `require_authenticated_context` accepts a resolved context.
- `require_workspace_context` accepts matching workspace membership.
- `require_workspace_context` rejects mismatched or missing workspace membership.
- `deny_business_action` returns a safe forbidden error.

Full RBAC and permission checks remain deferred.

## 14. Error Handling Verification Plan

Verify safe errors for:

- unauthenticated
- invalid token
- forbidden
- missing profile
- inactive membership
- invalid workspace
- internal safe error

Confirm errors do not expose:

- raw JWTs
- service-role keys
- database URLs
- SQL details
- cross-tenant record details

## 15. Lint / Test Strategy

Phase 5E should run lint/tests only after dependency installation is approved.

Recommended checks:

- Python import checks first.
- Ruff lint if available.
- Pytest if focused tests exist or are approved.
- FastAPI local startup only after import checks pass.

If tests do not exist yet, report that tests were skipped rather than inventing unapproved test scope.

## 16. Manual Verification Commands

Planned commands for Phase 5E only:

```powershell
cd "C:\Users\Adil\OneDrive\Documents\backup for project\services\api"
```

```powershell
python --version
```

```powershell
python -m pip install -e .
```

```powershell
python -c "import app.main; import app.core.config; import app.core.database; import app.dependencies.auth; import app.dependencies.context; print('imports ok')"
```

```powershell
python -m pytest
```

```powershell
python -m uvicorn app.main:app --reload
```

For local Docker/Supabase access, run from normal Windows PowerShell if needed:

```powershell
docker info
```

```powershell
npx.cmd --yes supabase status
```

Do not run these until Phase 5E is explicitly approved.

## 17. What Not To Test Yet

Do not test yet:

- Business APIs.
- Frontend auth flow.
- Remote Supabase connection.
- Production JWT validation.
- Profile auto-creation.
- Workspace creation.
- Membership invitation.
- Role/permission assignment.
- AI, RAG, memory, workflow, integration, billing, deployment, or module behavior.
- Seed data.
- New migrations.

## 18. Safety Restrictions

Phase 5E must not:

- connect to remote Supabase
- run `supabase login`
- run `supabase link`
- run `supabase db push`
- run migrations
- add seed data
- use real secrets in committed files
- modify frontend code
- modify SQL migrations
- add unapproved packages
- expose service-role keys

## 19. Risks / Open Questions

Risks:

- Dependency installation may reveal import or package naming issues.
- JWT validation may need local Supabase issuer/JWKS details before full validation can pass.
- Database pool verification requires a local database URL.
- Restricted sandbox sessions may not access Docker/local Supabase even when normal Windows PowerShell can.
- Tests may be absent or insufficient.

Open questions:

- Should Phase 5E install packages with `pip install -e .` or another local environment strategy?
- Should Phase 5E create focused tests if none exist, or only run import/startup checks?
- Should database connection verification be included in Phase 5E, or deferred until local env values are confirmed?
- Should JWT validation be tested only for missing/invalid tokens now?

## 20. Recommended Phase 5E Verification Execution Gate

Recommended next gated phase:

Phase 5E - Local Backend Verification Execution

Phase 5E should:

- install approved backend dependencies locally
- verify imports
- run lint/tests if available
- verify FastAPI startup locally
- optionally verify local database pool only with local Supabase values
- avoid all remote Supabase actions

Recommended next prompt:

`Start Phase 5E local backend verification execution`

