# Phase 13O - Frontend Local Visual State Verification Planning For Workspace Selection Required

## Scope

Phase 13O plans the local visual/state verification for the frontend dashboard handling of `workspace_selection_required` after:

- Phase 13C backend workspace membership implementation
- Phase 13L backend pytest verification
- Phase 13N frontend safe dashboard state alignment

This phase is planning only.

## Current Status

Confirmed current state:

- backend can safely return `Workspace selection is required.`
- frontend now types, maps, and renders `workspace_selection_required`
- backend pytest already passed in the canonical workspace
- frontend TypeScript verification already passed in the canonical workspace

What is not yet visually confirmed:

- the real dashboard browser rendering for the `workspace_selection_required` state
- the safe user-facing copy during an authenticated multiple-membership scenario

## Purpose

The purpose of this phase is to define a safe local verification plan that confirms:

1. the dashboard can load after login
2. the backend remains authority
3. multiple active memberships do not silently resolve to an arbitrary workspace
4. the frontend shows a safe deferred message instead of a generic error
5. no selector UI is incorrectly implied as implemented

## Preconditions

Visual verification of `workspace_selection_required` requires all of the following:

### 1. Canonical workspace only

Use only:

`C:\Users\Adil\projects\black-wings`

Do not run from:

`C:\Users\Adil\OneDrive\Documents\backup for project`

### 2. Local frontend auth is already configured by the user

For real login to occur, the user must already have approved local public auth values configured.

This phase does **not** inspect or print:

- auth env values
- tokens
- cookies
- Authorization headers
- browser storage

If auth is not configured locally, stop the visual verification safely and record that the selection-required scenario could not be reached.

### 3. Test user/account already exists with multiple active memberships

To reach `workspace_selection_required`, the authenticated user must already resolve to:

- an active backend profile
- more than one active workspace membership

This phase does not create data, seed data, or modify the database.

If that data state does not already exist, stop the visual verification safely and record that the scenario could not be reached.

## Files Relevant To This Verification

- `apps/web/src/app/page.tsx`
- `apps/web/src/lib/dashboard/context-state.ts`
- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/types.ts`
- `apps/web/src/lib/api/context.ts`
- `services/api/app/routers/v1/context.py`
- `services/api/app/dependencies/context.py`

## Startup Plan

### 1. Backend startup

From:

`C:\Users\Adil\projects\black-wings\services\api`

Run:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Expected:

- backend starts locally
- `/health` responds safely

### 2. Frontend startup

From:

`C:\Users\Adil\projects\black-wings`

Run:

```powershell
cmd.exe /c "set NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001&& npm.cmd --prefix apps/web run dev"
```

Expected:

- frontend starts locally
- a local URL is printed, typically `http://localhost:3000` or `http://127.0.0.1:3000`

## Visual Verification Route Plan

Routes to check:

- `/`
- `/login`

Primary dashboard route:

- `http://127.0.0.1:3000`

Alternative:

- `http://localhost:3000`

Use the actual URL printed by Next.js if it differs.

## Verification Flow

### Step 1. Confirm unauthenticated safe state

Before login, confirm:

- dashboard loads
- backend health panel behaves safely
- current user shows unauthenticated or equivalent safe state
- workspace panel does not show unauthorized private workspace data

### Step 2. Perform normal login manually in browser

The user performs login manually.

Rules:

- do not share credentials in chat
- do not inspect browser storage
- do not inspect cookies
- do not inspect request headers
- do not inspect Authorization headers

### Step 3. Return to dashboard after login

After login, the dashboard should attempt backend context resolution.

### Step 4. Confirm selection-required state

If the authenticated account has multiple active memberships, verify the workspace panel shows:

- safe warning/deferred status
- visible message equivalent to:
  - more than one workspace is available
  - workspace selector behavior is deferred until a later phase

The UI must **not**:

- pick an arbitrary workspace silently
- expose membership internals
- expose workspace lists
- expose role or permission internals
- expose tokens, headers, or secrets

## Visual Checklist

Confirm all of the following if the scenario is reached:

- dashboard loads without crash
- backend health remains safe
- current user remains safe
- current workspace panel shows `workspace_selection_required`
- warning tone is used, not a success tone
- message clearly says workspace selection is deferred
- no selector UI is shown
- no workspace list is shown
- no business module is shown
- no raw backend exception is shown
- no token/cookie/header/env/secret value is visible

## Safe Failure States

If the multiple-membership scenario is **not** reached, capture only the safe visible outcome:

- `workspace_verified`
- `workspace_missing`
- `workspace_invalid`
- auth not configured
- login could not proceed

Do not inspect hidden client state to force diagnosis.

## Stop Conditions

Stop the verification and record the blocker if any of the following occur:

- backend fails to start
- frontend fails to start
- auth is not configured locally
- user cannot log in
- account does not actually have multiple memberships
- dashboard crashes
- visible UI exposes unsafe data

## What Not To Implement In This Phase

Do not implement:

- workspace selector UI
- workspace list loading
- workspace switching
- backend role/permission UI
- business module routing
- DB changes
- seed data
- Supabase commands
- remote DB actions

## Safety Restrictions

- local verification only
- do not inspect or print tokens
- do not inspect or print cookies
- do not inspect or print Authorization headers
- do not inspect browser storage
- do not inspect or print JWT claims
- do not inspect or print env values
- do not inspect or print DB URLs
- do not inspect or print service-role keys
- do not inspect or print secrets

## Expected Outcome

If the scenario is available locally, Phase 13P should be able to confirm that:

- backend authority is preserved
- multiple memberships do not silently resolve
- frontend renders a safe deferred selection-required state

## Recommended Next Gate

Phase 13P - Frontend local visual/state verification execution for `workspace_selection_required`.
