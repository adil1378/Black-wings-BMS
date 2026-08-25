# Phase 13M - Dashboard Safe Workspace State Handling Review And Next Phase Planning

## Scope

Phase 13M reviewed how the current dashboard should safely handle backend workspace states after Phase 13C backend implementation and Phase 13L backend verification.

Included:

- review of Phase 13 source-of-truth docs
- review of current frontend dashboard state mapping
- identification of the safe UI gap for `workspace_selection_required`
- next-phase planning only

Not included:

- backend code changes
- frontend code changes
- test execution
- server startup
- env changes

## Current Status

Confirmed:

- Phase 13C backend workspace membership behavior is implemented
- Phase 13L backend pytest verification passed in the canonical workspace
- backend can now safely distinguish:
  - verified current workspace
  - missing workspace membership
  - invalid requested workspace
  - multiple memberships requiring selection

## Files Reviewed

- `docs/PHASE_13A_WORKSPACE_MEMBERSHIP_RESOLUTION_PLAN.md`
- `docs/PHASE_13B_WORKSPACE_MEMBERSHIP_RESOLUTION_IMPLEMENTATION_PLAN.md`
- `docs/PHASE_13C_WORKSPACE_MEMBERSHIP_RESOLUTION_IMPLEMENTATION_REPORT.md`
- `docs/PHASE_13L_BACKEND_PYTEST_EXECUTION_AFTER_CONFIRMED_CANONICAL_BACKEND_PACKAGE_ALIGNMENT_REPORT.md`
- `apps/web/src/app/page.tsx`
- `apps/web/src/lib/dashboard/context-state.ts`
- `apps/web/src/lib/api/client.ts`
- `apps/web/src/lib/api/types.ts`
- `apps/web/src/lib/api/context.ts`
- `apps/web/README.md`

## Review Findings

### 1. Backend-safe selection-required state exists

The backend now supports safe behavior for multiple active memberships by returning:

- `Workspace selection is required.`

This is consistent with the Phase 13A/13B intent that the backend should not silently choose an arbitrary workspace when multiple valid memberships exist.

### 2. Frontend API error typing does not model selection-required yet

Current frontend API error codes include:

- `unauthenticated`
- `profile_missing`
- `workspace_missing`
- `workspace_invalid`
- `forbidden`
- `not_found`
- `network_error`
- `unexpected_error`

There is no dedicated frontend API error code yet for:

- `workspace_selection_required`

### 3. Frontend dashboard state mapping does not model selection-required yet

Current dashboard workspace states include:

- `workspace_missing`
- `workspace_invalid`
- `workspace_verified`
- generic `error`

There is no dedicated display state yet for:

- `workspace_selection_required`

That means the current frontend would likely collapse the safe backend selection-required case into a generic error state instead of a purposeful deferred workspace-selection state.

### 4. Current dashboard UI copy is partially ready but incomplete

The current dashboard already treats workspace resolution as deferred and explicitly says workspace selector behavior is deferred.

That is compatible with a new safe non-error UI label such as:

- `workspace_selection_required`

But the current UI does not yet render that state explicitly.

## Planning Decision

The next frontend-safe phase should not implement workspace selection UI itself yet.

Instead, it should do the minimal safe state-alignment work:

1. add a typed frontend API error code for `workspace_selection_required`
2. map the backend safe message into that code
3. add a dashboard display state for `workspace_selection_required`
4. render a safe deferred message explaining that more than one workspace exists and selector flow is not implemented yet
5. keep backend authority unchanged
6. keep actual workspace selector/list workflow deferred

## Recommended Next Phase Scope

Recommended next implementation phase:

- align frontend dashboard state handling with the already-verified backend workspace states

Allowed next-phase scope:

- frontend type update for workspace selection-required
- frontend API error mapping update
- dashboard state mapper update
- dashboard copy update for safe deferred selection-required state
- focused frontend-safe verification if approved

Deferred beyond that next phase:

- workspace selector UI
- workspace list loading
- workspace switching
- business module routing
- permission-aware workspace actions

## Safety Rules For Next Phase

- backend remains authority
- frontend workspace id remains a hint only
- do not expose membership internals
- do not expose tokens, cookies, Authorization headers, JWT claims, env values, or secrets
- do not implement selector behavior beyond safe messaging unless separately approved

## Recommended Next Gate

Phase 13N - Frontend dashboard safe state alignment for `workspace_selection_required`.
