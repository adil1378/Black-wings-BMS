# Phase 4C RLS Policy SQL Implementation Plan

Project: AI Business Operating System / Black Wings

Status: Implementation planning only. No SQL migration or RLS policy is created by this document.

## 1. Phase 4C Purpose

Phase 4C prepares the exact SQL migration approach for adding minimal authenticated read-only RLS policies to the existing identity and workspace foundation tables.

The purpose is to make the next SQL migration safe, reviewable, locally testable, and aligned with the architecture rule that backend authorization remains the business authority.

Phase 4C does not create SQL, migrations, backend code, frontend code, seed data, Supabase commands, or remote database changes.

## 2. Inputs From Phase 4A And Phase 4B

Input documents:

- `docs/PHASE_4A_RLS_POLICY_DESIGN_PLAN.md`
- `docs/PHASE_4B_RLS_POLICY_MIGRATION_PLAN.md`

Input decisions:

- Business workspace is the tenant boundary.
- RLS must protect tenant data.
- RLS must not expose deleted records by default.
- Authenticated user access should use `auth.uid()` mapped through `user_profiles.auth_user_id`.
- Workspace access should require active, non-deleted membership.
- Sensitive writes should remain backend-only.
- Frontend is not authority.
- Backend authorization remains the business authority.
- AI is not a superuser.
- Service-role/backend access is separate from normal user access.

## 3. Approved SQL Migration Scope

The next SQL migration should add only minimal authenticated read-only policies for the existing 7 tables:

- `business_workspaces`
- `user_profiles`
- `workspace_memberships`
- `roles`
- `permissions`
- `role_permissions`
- `membership_roles`

Approved:

- Read policies for authenticated users.
- Policy expressions that exclude soft-deleted records.
- Policy expressions that require active status where relevant.
- Policy expressions that enforce workspace membership boundaries.
- Optional helper functions only if they reduce recursion risk and improve reviewability.

Not approved:

- Anonymous/public policies.
- Normal-user insert policies.
- Normal-user update policies.
- Normal-user delete policies.
- Policies for unapproved tables.
- Remote database apply.
- Seed data.

## 4. Proposed Migration File Name

Recommended migration filename:

`YYYYMMDDHHMMSS_add_identity_workspace_read_rls_policies.sql`

The timestamp should be generated only during the approved Phase 4D SQL migration creation step.

The Phase 3 migration should not be edited for this work.

## 5. Required Helper Functions, If Any

Recommended helper function:

- `public.current_user_profile_id()`

Purpose:

- Return the current authenticated user's active, non-deleted `user_profiles.id`.
- Centralize `auth.uid()` to profile lookup.
- Reduce repeated subqueries.

Possible helper function:

- `public.is_active_workspace_member(target_workspace_id uuid)`

Purpose:

- Return whether the current authenticated user has an active, non-deleted membership in a given workspace.
- Reduce duplicated membership checks.

Recommendation:

- Use both helper functions in Phase 4D if they can be written safely with stable behavior and explicit `search_path`.
- Keep helpers read-only.
- Do not create helper functions that grant business authority.

Security notes:

- Helper functions must not expose secrets.
- Helper functions must not bypass tenant rules.
- Helper functions must not treat AI, frontend state, or client claims as authority.
- If `security definer` is used to avoid RLS recursion, lock the `search_path` and keep function behavior minimal.

## 6. Policy Recursion Risk Analysis

Potential recursion risks:

- `business_workspaces` policy checking `workspace_memberships`.
- `workspace_memberships` policy checking `user_profiles`.
- `roles` policy checking `workspace_memberships`.
- `role_permissions` policy checking `roles`.
- `membership_roles` policy checking `workspace_memberships`.

Main risk:

- Policies that query tables with their own RLS policies may trigger recursive evaluation or unexpected denials.

Recommended mitigation:

- Use small helper functions for current user profile resolution and active membership checks.
- Keep helper functions focused on read-only identity and membership lookups.
- Set a safe `search_path` inside helper functions if `security definer` is used.
- Avoid helper functions that perform writes.
- Avoid helper functions that contain business-action authorization.
- Locally test every policy after creation.

Alternative:

- Use explicit `exists` subqueries without helper functions.

Risk of alternative:

- More duplicated SQL and higher risk of accidental recursion or inconsistent filtering.

Recommended Phase 4D approach:

- Create helper functions first, then create policies using those helpers.

## 7. Exact Policy Naming Convention

Policy names should be clear, stable, and table-specific.

Recommended pattern:

`<table>_<access>_<scope>_policy`

Examples:

- `user_profiles_select_own_policy`
- `business_workspaces_select_member_policy`
- `workspace_memberships_select_own_policy`
- `roles_select_visible_policy`
- `permissions_select_authenticated_policy`
- `role_permissions_select_visible_policy`
- `membership_roles_select_own_policy`

Use `select` for read-only policies.

Do not create insert/update/delete policy names in Phase 4D.

## 8. Table-By-Table SQL Policy Plan

### business_workspaces

Policy:

- `business_workspaces_select_member_policy`

Access:

- `select` for authenticated users.

Logic:

- Workspace `deleted_at is null`.
- Current user has active, non-deleted membership in `business_workspaces.id`.

### user_profiles

Policy:

- `user_profiles_select_own_policy`

Access:

- `select` for authenticated users.

Logic:

- `auth_user_id = auth.uid()`.
- `deleted_at is null`.
- Status is active unless disabled profile visibility is explicitly needed later.

### workspace_memberships

Policy:

- `workspace_memberships_select_own_policy`

Access:

- `select` for authenticated users.

Logic:

- Membership belongs to current user's active, non-deleted profile.
- Membership `deleted_at is null`.
- Membership status is active.

### roles

Policy:

- `roles_select_visible_policy`

Access:

- `select` for authenticated users.

Logic:

- Role `deleted_at is null`.
- Role status is active.
- Allow global roles where `workspace_id is null`.
- Allow workspace roles where current user has active, non-deleted membership in the role workspace.

Open decision:

- Whether global roles should require the user to have at least one active membership.

Recommended Phase 4D decision:

- Require authenticated user with active profile.
- Consider requiring at least one active membership if global role visibility is considered sensitive.

### permissions

Policy:

- `permissions_select_authenticated_policy`

Access:

- Optional `select` for authenticated users.

Logic:

- Permission `deleted_at is null`.
- Permission status is active.
- Current user has active profile.

Open decision:

- Whether permissions are safe for direct client visibility.

Recommended Phase 4D decision:

- Defer direct permission read policy unless explicitly approved.

### role_permissions

Policy:

- `role_permissions_select_visible_policy`

Access:

- `select` for authenticated users.

Logic:

- Mapping `deleted_at is null`.
- Related role is visible to the current user.
- Related permission is active and non-deleted.

Open dependency:

- If permission direct visibility is deferred, this policy should also be deferred or limited to backend-only.

### membership_roles

Policy:

- `membership_roles_select_own_policy`

Access:

- `select` for authenticated users.

Logic:

- Mapping `deleted_at is null`.
- Related membership belongs to current user's active, non-deleted profile.
- Related membership is active and non-deleted.

## 9. Read-Only Authenticated Access Strategy

Read policies should:

- Target `to authenticated`.
- Use `for select`.
- Require `deleted_at is null`.
- Require active status where applicable.
- Use `auth.uid()` only through current profile and membership boundary logic.
- Avoid allowing users to inspect unrelated workspaces.

No public, anonymous, or unauthenticated read access should be created.

## 10. Write Policy Deferral Strategy

Do not create insert, update, or delete policies for normal authenticated users in Phase 4D.

Writes remain backend-only for:

- Workspace creation and lifecycle.
- Profile lifecycle and identity mapping.
- Membership invitation, acceptance, suspension, revocation, and deletion.
- Role management.
- Permission management.
- Role-permission mapping.
- Membership-role assignment.

Reason:

These are business-significant access-control actions and require backend authorization, audit, and later admin workflow design.

## 11. Soft-Delete Filtering Strategy

Every normal authenticated read policy must exclude soft-deleted records.

Policy filters should include:

- Target record `deleted_at is null`.
- Related membership `deleted_at is null` where membership grants access.
- Related role or permission `deleted_at is null` where visibility depends on related access-control records.

Deleted-record access remains backend-only and deferred.

## 12. Service-Role / Backend-Only Behavior

Service-role access is separate from normal authenticated access.

The SQL migration should not create policies that grant service-role-like behavior to normal users.

Backend must remain responsible for:

- Business authorization.
- Tenant context validation.
- Role and permission checks.
- High-risk approvals.
- Audit and logging.
- Secret redaction.
- Future AI/RAG/memory/workflow/integration/billing authorization.

Service-role credentials must never be exposed to frontend code, logs, RAG, memory, workflow definitions, workflow runs, audit records, or generated output.

## 13. Auth.uid() And user_profiles Relationship

RLS policies should treat `auth.uid()` as identity only.

Mapping:

- `auth.uid()` maps to `user_profiles.auth_user_id`.
- `user_profiles.id` is the internal application profile identifier.
- Workspace membership should reference `user_profiles.id`, not raw auth identity.

Rules:

- Auth identity alone does not grant business access.
- Active profile alone does not grant workspace access.
- Active membership is required for workspace-scoped access.

## 14. Workspace Membership Boundary Logic

Workspace-scoped reads should require:

- active authenticated user
- active, non-deleted user profile
- active, non-deleted workspace membership
- target workspace match
- target record not soft-deleted

This logic should protect:

- workspace visibility
- workspace-scoped roles
- derived mapping visibility where role or membership determines access

## 15. Permission / Role Read Exposure Decision

Recommended Phase 4D exposure:

- Roles: allow limited read visibility.
- Global roles: visible to authenticated active profiles, with optional active-membership requirement.
- Workspace roles: visible to active members of that workspace.
- Permissions: defer direct client read policy unless explicitly approved.
- Role-permission mappings: defer if permission direct read is deferred.
- Membership-role mappings: allow users to read assignments for their own active memberships.

Reason:

Role visibility is often needed for permission-aware UX, but permission vocabulary may reveal internal capability structure. Safer exposure can come later through backend-safe summaries.

## 16. Local Migration Test Plan

After Phase 4D creates the SQL migration, test locally only.

Planned local test steps:

- Confirm local Supabase is running.
- Confirm Phase 3 schema exists locally.
- Apply/reset local migrations.
- Confirm policy helper functions exist if created.
- Confirm select policies exist on intended tables.
- Confirm no insert/update/delete policies exist for normal authenticated users.
- Confirm no public/anonymous policies exist.
- Confirm RLS remains enabled on all 7 tables.
- Confirm no remote project is linked or touched.
- Confirm no seed data is applied.

Remote apply remains deferred.

## 17. Verification SQL Commands Plan

Verification commands should be planned for local execution only after Phase 4D approval.

Planned checks:

```sql
select schemaname, tablename, policyname, permissive, roles, cmd
from pg_policies
where schemaname = 'public'
  and tablename in (
    'business_workspaces',
    'user_profiles',
    'workspace_memberships',
    'roles',
    'permissions',
    'role_permissions',
    'membership_roles'
  )
order by tablename, policyname;
```

```sql
select relname, relrowsecurity
from pg_class
where relname in (
  'business_workspaces',
  'user_profiles',
  'workspace_memberships',
  'roles',
  'permissions',
  'role_permissions',
  'membership_roles'
)
order by relname;
```

```sql
select routine_schema, routine_name
from information_schema.routines
where routine_schema = 'public'
  and routine_name in (
    'current_user_profile_id',
    'is_active_workspace_member'
  )
order by routine_name;
```

## 18. Rollback / Safety Plan

The Phase 4D migration should include clear comments listing policy names.

Rollback planning should include:

- Drop policy statements for each created policy.
- Drop helper functions only if no later migration depends on them.
- Never disable RLS as a rollback shortcut.
- Never add broad public policies to work around blocked access.

If local testing fails:

- Stop immediately.
- Capture exact SQL error.
- Do not apply remotely.
- Plan a reviewed fix before editing SQL.

## 19. Final Pre-Implementation Checklist

Before Phase 4D SQL migration creation:

- Confirm whether `permissions` direct read policy is approved or deferred.
- Confirm whether `role_permissions` read policy is approved or deferred.
- Confirm whether global roles require at least one active workspace membership.
- Confirm helper functions are approved.
- Confirm migration will be local-tested before any remote apply.
- Confirm no write policies will be created.
- Confirm no anonymous/public policies will be created.
- Confirm no existing migration will be edited.

## 20. Recommended Phase 4D Gate For Actual SQL Migration Creation

Recommended next gated phase:

Phase 4D - Actual RLS SQL Migration Creation

Phase 4D should:

- Create one new SQL migration file only.
- Add approved helper functions if confirmed.
- Add minimal read-only authenticated policies.
- Defer all normal-user write policies.
- Defer remote database apply.
- Require local syntax/schema/policy verification after creation.

Recommended next prompt:

`Start Phase 4D actual RLS SQL migration creation`

