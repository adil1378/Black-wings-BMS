# Phase 7G Safe Project Move Out Of OneDrive Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No project files have been moved, copied, deleted, reinstalled, or modified as part of this document.

## 1. Phase Title And Purpose

Phase 7G - Safe Project Move Out Of OneDrive Planning

The purpose of this phase is to plan a safe copy of the working project from the current OneDrive-backed folder into a normal local development folder so frontend dependencies can run without OneDrive permission or sync interference.

## 2. Current OneDrive Permission Problem Summary

The frontend dependency install created `node_modules` and `pnpm-lock.yaml`, and the Next.js executable file exists.

However, the frontend cannot start because Windows denies read access to the Next executable inside pnpm's dependency tree:

```text
EPERM: operation not permitted, open ...\node_modules\.pnpm\next...\node_modules\next\dist\bin\next
```

Verified findings:

- Next executable file exists.
- File attributes appear normal.
- Harmless read test fails with access denied.
- `next.cmd` points to the expected pnpm path.
- `next.cmd --version` fails with the same EPERM error.
- The repository is inside OneDrive:

```text
C:\Users\Adil\OneDrive\Documents\backup for project
```

Likely causes include OneDrive sync/protection, Windows controlled folder access, antivirus interference, or corrupted file permissions inside the dependency tree.

## 3. Why OneDrive Is Risky For node_modules / .pnpm

OneDrive-backed folders are risky for JavaScript dependency trees because:

- `node_modules` contains many small files and deep nested paths.
- pnpm uses symlinks, hard links, and `.pnpm` store-style folders.
- Some package executable files have no Windows extension.
- Sync tools can lock files while scanning or uploading.
- Antivirus or controlled folder access may treat executable-like package files as suspicious.
- Permission metadata can become inconsistent during interrupted installs.

For development, dependency-heavy projects are safer in a normal local folder outside cloud sync.

## 4. Recommended Target Folder

Recommended target folder:

```text
C:\Users\Adil\Projects\black-wings
```

This path is outside OneDrive and is better suited for local development, dependency installation, and dev server startup.

## 5. Copy-vs-Move Recommendation

Recommendation: copy first, do not move.

Why copy is safer:

- The original OneDrive folder remains untouched as a fallback.
- The copied project can be verified before switching workflows.
- If the copy has issues, the original project context is still available.
- No destructive action is needed.

Do not delete or overwrite the OneDrive project until the copied project is fully verified.

## 6. What Should Be Copied

Copy project source and planning assets, including:

- frontend source under `apps/`
- backend source under `services/`
- documentation under `docs/`
- Supabase migration files under `supabase/`
- tests
- scripts
- infrastructure planning folders
- root README and planning files
- `.env.example`
- `.gitignore`
- `.editorconfig`
- `package.json`
- `pnpm-workspace.yaml`
- `pnpm-lock.yaml`
- backend `pyproject.toml`
- architecture and phase reports
- any committed project configuration files

The goal is to copy source, configuration, documentation, tests, and migrations, not generated dependency/cache output.

## 7. What Should Not Be Copied

Do not copy generated or machine-local artifacts:

- `node_modules`
- `.npm-cache`
- `.next`
- frontend build output
- Python cache folders such as `__pycache__`
- `.pytest_cache`
- temporary logs
- local process logs
- local-only cache folders
- generated dependency stores
- local secret files
- real `.env` files, if any exist

Do not copy secrets, tokens, service-role keys, production credentials, or local private configuration.

## 8. Dependency Reinstall Strategy After Copy

After copying to the non-OneDrive folder, reinstall frontend dependencies only in the new folder.

Recommended strategy:

1. Open a terminal in:

```text
C:\Users\Adil\Projects\black-wings
```

2. Use the same non-admin pnpm path:

```powershell
npm.cmd exec --cache .npm-cache --yes pnpm@9.15.0 -- install
```

3. Confirm:

```text
apps/web/node_modules/.bin/next.cmd
pnpm-lock.yaml
```

4. Run a brief frontend startup check only after install is complete.

Do not use Administrator permission, global pnpm install, `corepack enable`, `npm install`, or `yarn` unless separately approved.

## 9. Backend Virtual Environment Strategy After Copy

Preferred strategy: recreate the backend virtual environment after copy.

Reason:

- Virtual environments contain absolute paths and interpreter-specific metadata.
- Copying `.venv` can work sometimes, but recreating it is cleaner and safer in a new project location.

Recommended recreate steps after copy, only when approved:

```powershell
cd C:\Users\Adil\Projects\black-wings\services\api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Alternative:

- Copy `services/api/.venv` only if a quick local continuation is needed.
- If copied, verify imports carefully because path assumptions may break.

Recommendation remains to recreate `.venv`.

## 10. Environment Variable Strategy After Copy

Copy `.env.example` only.

Do not copy real `.env` files unless explicitly reviewed and approved.

For local frontend/backend verification, use placeholder/local values only:

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
```

Rules:

- Do not add real Supabase service-role keys.
- Do not add production tokens.
- Do not expose secrets in docs, logs, frontend payloads, workflow definitions, RAG, memory, or audit.
- Keep remote Supabase values deferred until explicitly approved.

## 11. Supabase / Local Database Safety Notes

Supabase safety rules:

- Do not touch remote Supabase.
- Do not run `supabase login`.
- Do not run `supabase link`.
- Do not run `supabase db push`.
- Do not apply migrations to remote databases.
- Do not add seed data.
- Do not use production credentials.

If local Supabase verification is needed after copy, it should be approved as a separate gated phase.

## 12. Git / Repo Safety Notes

If the project has a `.git` folder:

- Prefer preserving it only if the copied folder is intended to become the active working repo.
- Check git status after copy before making any edits.
- Do not delete the original repo.
- Do not commit generated dependency folders.
- Ensure `node_modules`, `.npm-cache`, `.next`, `.venv`, and cache folders remain ignored.

If the copy excludes `.git`:

- Treat the new folder as a working copy only.
- Reconnect version control later only with explicit approval.

Recommended default: preserve `.git` only if the user wants the new folder to replace the old OneDrive folder as the active development workspace.

## 13. Verification Plan After Copy

After copying, verify in this order:

1. Confirm the new folder exists:

```text
C:\Users\Adil\Projects\black-wings
```

2. Confirm source folders exist:

- `apps/`
- `services/`
- `docs/`
- `supabase/`
- `tests/`

3. Confirm excluded folders are not copied:

- `node_modules`
- `.npm-cache`
- `.next`
- cache folders

4. Install frontend dependencies in the new folder only.

5. Check:

```text
apps/web/node_modules/.bin/next.cmd
pnpm-lock.yaml
```

6. Run:

```powershell
npm.cmd --prefix apps/web run dev
```

7. Recreate backend `.venv` and verify backend imports/tests only after approval.

8. Run manual frontend/backend UI verification only after both local servers can start.

## 14. Rollback Plan

Rollback is simple because the recommendation is copy, not move.

If the copied project fails:

- Stop using the copied folder.
- Keep the original OneDrive folder unchanged.
- Do not delete either folder until the user decides.
- Diagnose the copied folder separately.

Do not delete the original project automatically.

## 15. Safety Restrictions

Safety restrictions:

- Do not move the project yet.
- Do not copy the project yet.
- Do not delete files.
- Do not reinstall packages yet.
- Do not run frontend or backend servers.
- Do not run Supabase commands.
- Do not run migrations.
- Do not add seed data.
- Do not connect to remote databases.
- Do not use real secrets.
- Do not run as Administrator.
- Do not change antivirus or OneDrive settings automatically.
- Do not modify source code.
- Do not modify SQL migrations.

## 16. Risks / Open Questions

Risks and open questions:

- Copying `.git` depends on whether the new folder should become the active repository.
- Recreating `.venv` requires package installation and may need network access.
- Reinstalling frontend dependencies may still need network access.
- If Windows controlled folder access or antivirus is also active outside OneDrive, further manual permission review may be needed.
- The old OneDrive folder will contain partial dependency artifacts until a cleanup phase is separately approved.

Open decision:

- Should the new folder preserve `.git`, or should it be a non-git working copy first?

Recommended answer:

- Preserve `.git` if the copied folder will become the active development workspace.

## 17. Recommended Next Gated Phase

Recommended next gated phase:

Phase 7G - Safe Project Copy Execution Planning

Recommended next prompt:

`Start Phase 7G safe project copy execution planning only`
