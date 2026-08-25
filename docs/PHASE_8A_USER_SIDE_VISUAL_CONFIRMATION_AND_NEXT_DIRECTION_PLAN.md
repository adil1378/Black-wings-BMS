# Phase 8A User-Side Visual Confirmation And Next Direction Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No code changes, server starts, tests, package installs, Supabase commands, migrations, remote database actions, real environment files, or secrets are part of this phase.

## 1. Phase 8A Purpose

Phase 8A plans the user-side visual confirmation of the local dashboard/status UI and defines the next product direction options after Phase 7 completion.

The goal is to let the user confirm the dashboard visually in their own browser because Codex in-app browser automation failed with a local Windows sandbox process error.

## 2. Current Stable Project Folder

Stable active project folder:

```text
C:\Users\Adil\projects\black-wings
```

The old OneDrive source folder should not be used for active development unless explicitly needed for reference.

## 3. Current Completed Status

Completed:

- Project copied out of OneDrive.
- Target project cleanup completed.
- `.env.example` restored.
- Frontend dependencies installed in target.
- Backend `.venv` recreated in target.
- Backend tests passed: `33 passed`.
- Frontend startup verified by HTTP.
- Backend startup verified by HTTP.
- Local backend CORS fix added and verified.
- Phase 7 reports created.

Remaining caveat:

- User-side visual browser confirmation is still needed.

## 4. User-Side Visual Confirmation Goal

The visual confirmation goal is to verify in the user's browser that the dashboard/status shell appears correctly and reflects the safe local frontend/backend state.

The user should confirm:

- The page loads.
- Backend health no longer shows network error.
- Safe unauthenticated and workspace missing/invalid states appear.
- Deferred feature messaging is clear.
- No secrets, raw tokens, login UI, workspace selector, or business modules are visible.

## 5. Backend Startup Command For User

From:

```text
C:\Users\Adil\projects\black-wings\services\api
```

Run:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Expected backend URL:

```text
http://127.0.0.1:8001
```

## 6. Frontend Startup Command For User

From:

```text
C:\Users\Adil\projects\black-wings
```

Run:

```powershell
cmd.exe /c "set NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001&& npm.cmd --prefix apps/web run dev"
```

Expected frontend URL:

```text
http://127.0.0.1:3000
```

If Next.js chooses a different port, use the URL printed in the frontend terminal.

## 7. Browser URL To Open

Open:

```text
http://127.0.0.1:3000
```

Alternative:

```text
http://localhost:3000
```

## 8. Visual Checklist

Confirm visually:

- Black Wings dashboard/status shell appears.
- Backend Health shows online/success.
- Current User shows unauthenticated safely.
- Current Workspace shows `workspace_missing` or `workspace_invalid` safely.
- Deferred scope message is visible.
- No raw tokens are shown.
- No secrets are shown.
- No raw sensitive error body is shown.
- No login UI appears.
- No workspace selector appears.
- No business modules appear.
- No AI/RAG/memory/workflow/integration/billing/deployment UI appears.

## 9. Expected Backend Health UI Result

Expected result:

```text
Backend Health: online / success
```

The backend health panel should not show:

```text
Network request failed
```

If it still shows offline, check the backend command, frontend API base URL, and CORS status.

## 10. Expected Current User UI Result

Expected result without login/session:

```text
Current User: unauthenticated
```

This is correct for now because login/session handling is deferred.

The UI should not show raw authorization headers, tokens, JWT claims, or secret values.

## 11. Expected Workspace UI Result

Expected result without a workspace selector or verified workspace ID:

```text
Current Workspace: workspace_missing
```

or:

```text
Current Workspace: workspace_invalid
```

This is correct for now because workspace selector/list and authenticated membership context are deferred.

## 12. Expected Deferred Messaging Result

Expected deferred messaging should clearly state that these are not implemented yet:

- login/session handling
- workspace selector/list
- business dashboard modules
- frontend Supabase auth integration
- AI/RAG/memory/workflow/integration/billing UI
- frontend permission authority

## 13. What Should Not Be Visible Yet

The page should not show:

- login form
- signup form
- workspace selector
- workspace list
- CRM module
- finance module
- documents module
- communication module
- automation builder
- AI assistant module
- RAG/memory UI
- billing UI
- integration UI
- production settings
- raw token values
- service-role keys
- database URLs
- raw exception bodies

## 14. What To Do If Backend Health Still Shows Offline

If Backend Health still shows offline or network error:

1. Confirm backend is running at:

```text
http://127.0.0.1:8001/health
```

2. Confirm `/health` returns:

```json
{"status":"ok","phase":"1-core-foundation"}
```

3. Stop and restart frontend with:

```powershell
cmd.exe /c "set NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001&& npm.cmd --prefix apps/web run dev"
```

4. Confirm frontend is opened after restart.

5. If still offline, report the exact UI text and browser console/network error before any code changes.

## 15. What To Do If Frontend Does Not Open

If frontend does not open:

1. Confirm the frontend terminal printed a local URL.
2. Try:

```text
http://127.0.0.1:3000
```

3. Try:

```text
http://localhost:3000
```

4. If port `3000` is occupied, use the URL printed by Next.js.
5. Do not reinstall packages or change code without approval.
6. Report the exact terminal error if startup fails.

## 16. What To Do After User Confirms The Page Visually

After user-side visual confirmation:

1. Stop frontend server with `Ctrl+C`.
2. Stop backend server with `Ctrl+C`.
3. Report the observed UI states.
4. Create a Phase 8B confirmation/report document if approved.
5. Decide the next product direction.

## 17. Next Product Direction Options

Options:

A. Build proper login/session flow.

B. Build workspace selector/list.

C. Build first real business dashboard shell.

D. Add frontend testing tooling.

E. Start one core module, such as CRM.

## 18. Recommended Next Direction

Recommended sequence:

1. Phase 8B - user-side visual confirmation execution/report first.
2. Then choose one of:

```text
Phase 9A Auth/Login UI Planning
```

or:

```text
Phase 9A Workspace Selection Planning
```

Recommendation after visual confirmation:

- Prefer Auth/Login UI planning first if the project needs real user sessions before workspace selection.
- Prefer Workspace Selection planning first only if a temporary authenticated/session strategy is already available.

## 19. Safety Restrictions

Restrictions:

- Do not modify frontend code.
- Do not modify backend code.
- Do not modify SQL migrations.
- Do not install packages.
- Do not run Supabase commands.
- Do not run migrations.
- Do not add seed data.
- Do not connect to remote databases.
- Do not create real `.env` files.
- Do not use secrets.
- Do not implement login UI.
- Do not implement workspace selector.
- Do not implement business modules.
- Do not implement AI/RAG/memory/workflow/integration/billing/deployment UI.

## 20. Recommended Phase 8B Gate

Recommended next gated phase:

Phase 8B - User-Side Visual Confirmation Execution And Report

Recommended next prompt:

`Start Phase 8B user-side visual confirmation execution/report only`
