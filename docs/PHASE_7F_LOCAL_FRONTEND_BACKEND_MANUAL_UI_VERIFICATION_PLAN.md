# Phase 7F Local Frontend / Backend Manual UI Verification Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No frontend server, backend server, Supabase command, migration, package installation, or remote database action has been run as part of this phase.

## 1. Phase 7F Purpose

Phase 7F plans a local-only manual verification pass for the frontend dashboard/status UI against the local FastAPI backend.

The purpose is to confirm that the Phase 7E dashboard shell can display backend health, current user state, and current workspace state safely without introducing login, workspace selection, business modules, remote Supabase access, or production secrets.

## 2. Current Frontend Status

Current frontend status:

- The frontend dashboard/status shell exists.
- The frontend API client exists.
- The frontend context API wrappers exist.
- The dashboard state mapper exists.
- `NEXT_PUBLIC_API_BASE_URL` is documented as the local backend URL placeholder.
- Real frontend tests remain deferred because no frontend test tooling has been approved.
- No login UI exists.
- No workspace selector exists.
- No business modules exist.
- No frontend Supabase auth integration exists.

## 3. Current Backend Status

Current backend status:

- `GET /health` is implemented and manually verified.
- `GET /api/v1/me` is implemented and manually verified.
- `GET /api/v1/workspaces/current` is implemented and manually verified.
- Backend tests pass with `33 passed`.
- The backend has previously started successfully on `http://127.0.0.1:8001`.
- No remote Supabase database has been touched.

## 4. Manual Verification Goals

Manual verification should confirm:

- The local backend starts successfully.
- The local frontend starts successfully.
- The frontend page loads in a browser.
- The Black Wings dashboard/status shell appears.
- Backend health state is displayed.
- The unauthenticated user state is displayed safely when no token exists.
- Workspace missing or invalid state is displayed safely when no verified workspace context exists.
- Deferred scope messaging is visible.
- No raw tokens, secrets, service-role keys, database URLs, or unsafe raw errors are exposed.
- No login UI, workspace selector, workspace list, business modules, or AI/RAG/memory/workflow/integration/billing/deployment UI appear.

## 5. Required Local Environment Variables

Required frontend environment variable:

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
```

Rules:

- This is a public local backend URL placeholder.
- Do not add real secrets.
- Do not add Supabase service-role keys.
- Do not add production tokens.
- Do not commit local secret values.

## 6. Backend Startup Plan

From `services/api`, start the local backend with:

```powershell
..venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Expected result:

- Uvicorn starts successfully.
- The backend listens on `http://127.0.0.1:8001`.
- The backend remains local-only.

Do not run Supabase commands, migrations, seed data, remote login, remote link, or database push.

## 7. Frontend Startup Plan

The existing frontend `apps/web/package.json` includes:

```json
"dev": "next dev"
```

From the repository root, the planned frontend command is:

```powershell
npm.cmd --prefix apps/web run dev
```

Expected result:

- Next.js starts locally.
- The terminal output shows the local frontend URL, commonly `http://localhost:3000` unless another port is selected by Next.js.

Do not install packages. Do not invent a new frontend command.

## 8. Browser Verification URL Plan

Open the frontend URL shown by the Next.js dev server.

Likely local URL:

```text
http://localhost:3000
```

If Next.js selects a different port, use the URL printed in the frontend terminal output.

Backend URL expected by the frontend:

```text
http://127.0.0.1:8001
```

## 9. Dashboard UI Checklist

Verify the dashboard page shows:

- Black Wings project/dashboard title.
- Backend health/status panel.
- Current user context panel.
- Current workspace context panel.
- Deferred scope section.
- Clear messaging that login is deferred.
- Clear messaging that workspace selector is deferred.
- Clear messaging that business modules are deferred.
- No secrets or raw token values.
- No service-role values.
- No database URLs.

## 10. Backend Health UI Verification Plan

With the backend running:

- The backend health panel should show an online/success state.
- The panel should not expose raw backend internals or secrets.

With the backend stopped or unavailable:

- The backend health panel should show an offline/error state safely.
- The UI should not crash.
- The UI should not expose raw response bodies that could contain sensitive detail.

## 11. Current User UI Verification Plan

Because login/session handling is deferred:

- The frontend should call `GET /api/v1/me` without a real token.
- The backend should return safe unauthenticated behavior.
- The UI should map this to the safe `unauthenticated` state.

The UI should not show:

- raw JWT claims
- authorization headers
- token values
- service-role keys
- database URLs
- permissions or role permissions

## 12. Workspace UI Verification Plan

Because workspace selector and workspace ID source are deferred:

- The frontend should call `GET /api/v1/workspaces/current` without a verified workspace context.
- The backend should return safe missing or invalid workspace behavior.
- The UI should map this to `workspace_missing` or `workspace_invalid`.

The UI should not show:

- unverified workspace access
- direct permissions
- role permissions
- broad workspace lists
- business module data

## 13. Expected Unauthenticated UI Behavior

Expected unauthenticated behavior:

- The current user panel shows the safe unauthenticated state.
- The UI explains that login/session handling is deferred.
- No login form appears.
- No fake authenticated user appears.
- No token input is required for this manual pass.

## 14. Expected Workspace Missing / Invalid UI Behavior

Expected workspace behavior:

- Without a workspace selector or verified workspace ID, the workspace panel should show `workspace_missing` or `workspace_invalid`.
- The UI should explain that workspace selection is deferred.
- The UI must not imply that the frontend can authorize workspace access.
- The UI must not display business workspace data unless the backend verifies it.

## 15. Expected Backend Offline / Error UI Behavior

If the backend is offline:

- The health panel should show an offline/error state.
- Current user and workspace panels may show safe error or unavailable states.
- The UI should remain usable.
- The UI should not expose raw sensitive error details.

## 16. What Not To Verify Yet

Do not verify yet:

- real login/session flow
- Supabase frontend auth
- workspace selector
- workspace list
- authenticated success state with production tokens
- business modules
- AI/RAG/memory/workflow/integration/billing/deployment UI
- remote Supabase behavior
- production deployment behavior

## 17. Safety Restrictions

Safety restrictions:

- Local-only verification.
- Do not use real production tokens.
- Do not use real secrets.
- Do not use service-role keys.
- Do not run Supabase commands.
- Do not run migrations.
- Do not add seed data.
- Do not connect to remote Supabase.
- Do not modify frontend code.
- Do not modify backend code.
- Do not modify SQL migrations.
- Do not install packages.
- Do not implement new UI.
- Do not implement new APIs.

## 18. Local-Only Commands

Backend command from `services/api`:

```powershell
..venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Frontend command from repository root:

```powershell
npm.cmd --prefix apps/web run dev
```

Browser URL:

```text
http://localhost:3000
```

Use the actual URL printed by Next.js if it differs.

## 19. Stop-Server / Cleanup Plan

After manual verification:

- Stop the frontend dev server with `Ctrl+C` in its terminal.
- Stop the backend server with `Ctrl+C` in its terminal.
- Confirm no long-running local server is left active unless explicitly needed.
- Do not run cleanup commands that delete files.
- Do not change Docker, Supabase, database, or project configuration.

## 20. Risks / Open Questions

Risks and open questions:

- The frontend UI has not yet been manually inspected in a browser.
- The health panel depends on the backend being available at `NEXT_PUBLIC_API_BASE_URL`.
- Authenticated success state cannot be fully verified until login/session handling is approved.
- Workspace verified state cannot be fully verified until a safe workspace ID source or selector is approved.
- Real frontend tests remain deferred because frontend test tooling has not been approved.

## 21. Recommended Phase 7G Execution Gate

Recommended next gated phase:

Phase 7G - Local Frontend / Backend Manual UI Verification Execution

Recommended next prompt:

`Start Phase 7G local frontend/backend manual UI verification execution`
