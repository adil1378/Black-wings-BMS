# Phase 7G Target Project Dependency Install Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No dependencies have been installed, no backend virtual environment has been recreated, no real environment files have been created, and no servers have been started as part of this document.

## 1. Phase Title And Purpose

Phase 7G - Target Project Dependency Install Planning

The purpose of this phase is to plan safe frontend dependency installation and backend virtual environment recreation in the copied non-OneDrive target project folder.

The goal is to make the copied project runnable locally without using the old OneDrive folder, without using Administrator permission, without global package manager installation, and without introducing secrets or remote service access.

## 2. Target Folder Status

Target folder:

```text
C:\Users\Adil\projects\black-wings
```

Current target status:

- The project was copied out of OneDrive.
- Cleanup was completed successfully in the target.
- `.env.example` was restored in the target.
- Real environment files are absent.
- Generated Python cache folders were removed.
- Supabase temporary folders were removed.
- Important project files and folders exist.

Original OneDrive source folder:

```text
C:\Users\Adil\OneDrive\Documents\backup for project
```

The original OneDrive source folder must remain untouched.

## 3. Current Dependency Status

Current dependency status in the target:

- Frontend dependencies have not been installed in the target folder yet.
- Backend `.venv` has not been recreated in the target folder yet.
- No frontend server has been started from the target.
- No backend server has been started from the target.
- No Supabase command has been run from the target.
- No migrations have been run from the target.

## 4. Frontend Dependency Install Plan

Frontend dependencies should be installed from the target project root only:

```text
C:\Users\Adil\projects\black-wings
```

Use pnpm through `npm.cmd exec` with a workspace-local npm cache:

```powershell
npm.cmd exec --cache .npm-cache --yes pnpm@9.15.0 -- install
```

Rules:

- Do not use `corepack enable`.
- Do not install pnpm globally.
- Do not use Administrator permission.
- Do not run `npm install`.
- Do not run `yarn`.
- Do not change the package manager.
- Do not modify `package.json` manually.

## 5. Backend Virtual Environment Recreation Plan

Backend virtual environment should be recreated in the target folder rather than copied from the old OneDrive folder.

Target backend folder:

```text
C:\Users\Adil\projects\black-wings\services\api
```

Planned venv recreation commands for a later approved execution phase:

```powershell
cd C:\Users\Adil\projects\black-wings\services\api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Rules:

- Do not copy the old `.venv`.
- Do not use real backend secrets.
- Do not connect to remote Supabase.
- Do not run migrations.
- Do not run backend server until separately approved.

## 6. Environment File Strategy

Environment strategy:

- Keep `.env.example` as placeholder documentation only.
- Do not create real `.env` files yet.
- Do not copy real `.env` files from the OneDrive source folder.
- Do not fill secrets in docs, source, logs, frontend payloads, RAG, memory, workflows, or audit.

Real local runtime environment files should be created only in a later explicitly approved local runtime phase if needed.

## 7. What Values Should Remain Placeholders

The following should remain placeholders in `.env.example`:

- Supabase URL
- Supabase anon key
- Supabase service-role key
- database URL
- JWT secret
- JWKS URL
- OpenAI or GPT keys
- billing keys
- Stripe/Razorpay keys
- email provider keys
- SMS/WhatsApp provider keys
- Redis URL
- storage credentials
- integration provider credentials
- webhook secrets

## 8. What Values Should Not Be Filled Yet

Do not fill these values yet:

- production Supabase URL
- production Supabase anon key
- Supabase service-role key
- JWT secret
- remote database URL
- OpenAI/GPT API key
- billing/payment provider keys
- email/SMS/WhatsApp keys
- Redis credentials
- storage keys
- OAuth client secrets
- webhook signing secrets
- any user token or production token

These values should remain deferred until the relevant approved phase.

## 9. Safe Local Frontend Env Value

For local frontend UI verification only, the safe non-secret value is:

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
```

This is a public local URL placeholder and is not a secret.

Do not create a real `.env` file for it until explicitly approved in a local runtime verification phase.

## 10. Install Command Plan

Planned frontend/workspace install command:

```powershell
cd C:\Users\Adil\projects\black-wings
npm.cmd exec --cache .npm-cache --yes pnpm@9.15.0 -- install
```

Expected artifacts after successful install:

- `.npm-cache`
- `node_modules`
- `apps/web/node_modules`
- `apps/web/node_modules/.bin/next.cmd`
- `pnpm-lock.yaml` remains present

Do not run this command until the execution phase is approved.

## 11. Backend Venv Command Plan

Planned backend venv commands:

```powershell
cd C:\Users\Adil\projects\black-wings\services\api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Expected artifacts after successful backend setup:

- `services/api/.venv`
- installed backend runtime dependencies
- installed backend dev/test dependencies

Do not run these commands until approved.

## 12. Verification Checks After Frontend Install

After frontend dependency install, verify:

```text
C:\Users\Adil\projects\black-wings\pnpm-lock.yaml
C:\Users\Adil\projects\black-wings\node_modules
C:\Users\Adil\projects\black-wings\apps\web\node_modules
C:\Users\Adil\projects\black-wings\apps\web\node_modules\.bin\next.cmd
```

Then run only a brief frontend startup check after local env is set, if approved:

```powershell
cmd.exe /c "set NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001&& npm.cmd --prefix apps/web run dev"
```

Stop the frontend after confirming startup. Do not do browser/manual UI verification during dependency setup unless separately approved.

## 13. Verification Checks After Backend Venv Setup

After backend venv recreation, verify:

```powershell
.\.venv\Scripts\python.exe -c "from app.main import app; print('main import ok')"
.\.venv\Scripts\python.exe -c "from app.core.config import get_settings; print('config import ok')"
.\.venv\Scripts\python.exe -c "from app.core.database import get_database_pool; print('database helpers import ok')"
.\.venv\Scripts\python.exe -m pytest
```

Do not connect to remote Supabase.
Do not run migrations.
Do not use real secrets.

## 14. What Not To Run Yet

Do not run yet:

- frontend dependency install
- backend venv creation
- backend dependency install
- frontend dev server
- backend server
- browser/manual UI verification
- Supabase commands
- migrations
- seed data
- remote database actions
- production commands

## 15. Safety Restrictions

Safety restrictions:

- Work only in `C:\Users\Adil\projects\black-wings` for future execution.
- Do not touch the old OneDrive folder.
- Do not modify source code.
- Do not modify frontend code.
- Do not modify backend code.
- Do not modify SQL migrations.
- Do not create real `.env` files.
- Do not install packages until approved.
- Do not create backend `.venv` until approved.
- Do not start servers until approved.
- Do not run Supabase commands.
- Do not run migrations.
- Do not add seed data.
- Do not connect to remote databases.
- Do not use secrets.
- Do not run as Administrator.

## 16. Risks / Open Questions

Risks:

- Package installation may still require network access.
- Node.js v24 is newer than many Next.js projects commonly target, so runtime compatibility should be watched.
- Backend venv recreation may need network access for pip packages.
- Real frontend tests remain deferred because frontend test tooling has not been approved.

Open questions:

- Should frontend dependency installation and backend venv recreation happen in one execution phase or two separate gates?

Recommendation:

- Run frontend dependency install first, verify `next.cmd`, then recreate backend `.venv` as a separate or clearly staged step.

## 17. Recommended Next Gated Phase

Recommended next gated phase:

Phase 7G - Target Project Frontend Dependency Install Execution

Recommended next prompt:

`Approve Phase 7G target frontend dependency install execution`
