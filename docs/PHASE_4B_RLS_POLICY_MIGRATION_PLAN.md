# Phase 4B RLS Policy Migration Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No SQL migration or RLS policy is created by this document.

## 1. Phase 4B Purpose

Phase 4B translates the Phase 4A RLS policy design into a safe SQL migration plan for the existing identity and workspace foundation tables.

The purpose is to define exactly which policies should be created next, which policies must be deferred, how the migration should be named and tested, and what safety rules must remain in place.

Phase 4B does not create SQL, migrations, backend code, frontend code, seed data, Supabase commands, or remote database changes.

## 2. Inputs From Phase 4A

Input document:

- `docs/PHASE_4A_RLS_POLICY_DESIGN_PLAN.md`

Phase 4A decisions:

- RLS must protect tenant data by default.
- Business workspace is the tenant boundary.
- Authenticated user access should be scoped through `auth.uid()` and `user_profiles.auth_user_id`.
- Workspace access should require active, non-deleted membership.
- Soft-deleted records should not be visible by default.
- Sensitive writes should remain backend-only.
- Backend authorization remains the business authority.
- Frontend state is not authority.
- AI is not a superuser.

## 3. Approved Policy Scope

The next RLS policy migration should create only minimal safe authenticated read policies for the existing 7 tables:

- `business_workspaces`
- `user_profiles`
- `workspace_memberships`
- `roles`
- `permissions`
- `role_permissions`
- `membership_roles`

Approved policy posture:

- Read policies only for authenticated users.
- No anonymous/public policies.
- No broad `using (true)` policies.
- No normal-user write policies.
- No deleted-record visibility for normal authenticated users.
- No AI/RAG/memory/workflow/integration/billing/module policies.

## 4. Policies To Create In The Next SQL Migration

The next migration should create read policies for authenticated users only.

Planned policies:

- Users can read their own non-deleted profile.
- Users can read active, non-deleted workspaces where they have an active, non-deleted membership.
- Users can read their own active, non-deleted memberships.
- Users can read active, non-deleted global roles.
- Users can read active, non-deleted workspace roles for workspaces where they have active membership.
- Users can read active, non-deleted permissions only if permission vocabulary client visibility is approved in Phase 4C.
- Users can read active, non-deleted role-permission mappings only for roles visible to them.
- Users can read active, non-deleted membership-role mappings for their own memberships.

## 5. Policies To Defer

Defer policies for:

- Anonymous/public access.
- Workspace creation from the client.
- Profile creation from the client.
- Membership creation, update, revoke, suspend, or delete from the client.
- Role creation, update, or delete from the client.
- Permission creation, update, or delete from the client.
- Role-permission assignment from the client.
- Membership-role assignment from the client.
- Deleted-record visibility.
- Same-workspace member directory visibility.
- Workspace admin/team management visibility.
- Audit, approval, AI, RAG, memory, workflow, integration, billing, CRM, finance, analytics, notification, communication, document, or module policies.

## 6. Table-By-Table Policy List

### business_workspaces

Create:

- Authenticated read policy allowing a user to read a non-deleted workspace when they have an active, non-deleted membership in that workspace.

Defer:

- Insert, update, delete.
- Deleted workspace visibility.
- Workspace owner/admin expansion.

### user_profiles

Create:

- Authenticated read policy allowing a user to read their own non-deleted profile where `auth_user_id = auth.uid()`.

Defer:

- Same-workspace profile reads.
- Profile inserts.
- Profile status/lifecycle updates.
- Deleted profile visibility.

### workspace_memberships

Create:

- Authenticated read policy allowing a user to read their own active, non-deleted memberships.

Defer:

- Same-workspace membership reads.
- Invite, accept, suspend, revoke, update, delete.
- Admin membership management.

### roles

Create:

- Authenticated read policy allowing active, non-deleted global roles where `workspace_id is null`.
- Authenticated read policy allowing active, non-deleted workspace roles where the user has active, non-deleted membership in the role workspace.

Defer:

- Role inserts, updates, deletes.
- Workspace admin role management.
- Deleted role visibility.

### permissions

Create:

- Optional authenticated read policy for active, non-deleted permissions.

Decision needed:

- If permission vocabulary is considered safe for client visibility, create the read policy.
- If not, keep permissions backend-only and expose safe summaries later through backend APIs.

Defer:

- Permission inserts, updates, deletes.
- Deleted permission visibility.

### role_permissions

Create:

- Authenticated read policy for active, non-deleted mappings where the related role is visible to the current user.

Defer:

- Inserts, updates, deletes.
- Deleted mapping visibility.

### membership_roles

Create:

- Authenticated read policy allowing users to read active, non-deleted role assignments for their own active, non-deleted memberships.

Defer:

- Same-workspace/admin role assignment visibility.
- Inserts, updates, deletes.
- Deleted assignment visibility.

## 7. Read Policy Strategy

Read policies should:

- Require `auth.role() = 'authenticated'` or equivalent authenticated context.
- Use `auth.uid()` to map to `user_profiles.auth_user_id`.
- Require `deleted_at is null`.
- Require active lifecycle status where relevant.
- Use active, non-deleted workspace membership for tenant-scoped records.
- Avoid recursive policy traps where possible.

Recommended structure:

- Keep policy expressions explicit.
- Prefer `exists` checks for membership validation.
- Avoid policies that grant access only because a record exists without tenant context.
- Keep same-workspace directory/admin visibility deferred.

## 8. Insert / Update / Delete Policy Strategy

Normal authenticated users should not receive broad write policies in Phase 4C.

Defer:

- Inserts.
- Updates.
- Deletes.
- Soft deletes.
- Role assignment writes.
- Permission assignment writes.
- Membership lifecycle writes.

Reason:

These are business-significant actions and must be handled by backend authorization, audit, and later admin workflows.

## 9. Service-Role / Backend-Only Strategy

Backend/service-role operations should remain separate from normal user RLS policies.

The service role may bypass RLS at the database level, but backend code must still:

- Resolve request context.
- Verify active user profile.
- Verify workspace membership.
- Check roles and permissions.
- Enforce business action authorization.
- Redact secrets.
- Avoid exposing service-role credentials.
- Add audit records once audit tables exist.

No policy should be written to expose service-role-like power to normal authenticated users.

## 10. Soft-Delete Policy Behavior

All normal authenticated read policies should exclude soft-deleted records with:

- `deleted_at is null`

Where a related record controls access, the related record should also be non-deleted.

Examples:

- A workspace read should require a non-deleted workspace and non-deleted membership.
- A role read should require a non-deleted role.
- A role-permission read should require a non-deleted mapping and visible non-deleted role.

Deleted-record access should be backend-only and designed later for audit/recovery/compliance needs.

## 11. Auth.uid() Assumptions

Phase 4C policy SQL may assume:

- Supabase Auth is available.
- `auth.uid()` returns the current authenticated user's `auth.users.id`.
- `user_profiles.auth_user_id` maps application profile records to Supabase Auth users.

Risks:

- Policies relying on `user_profiles` must avoid accidental recursion.
- A user without a profile will not receive workspace access.
- Profile creation remains backend-managed or deferred.

## 12. Helper Function Needs, If Any

Possible helper functions:

- `current_user_profile_id()`
- `is_active_workspace_member(workspace_id uuid)`

Recommendation:

- Defer helper functions unless the SQL becomes hard to review.
- Start Phase 4C with explicit policy expressions for clarity.
- Introduce helper functions later only if they reduce duplication without hiding authorization behavior.

Helper functions, if created later, must be carefully reviewed for:

- security definer behavior
- search path safety
- recursion
- tenant boundary correctness

## 13. Migration File Naming Recommendation

Recommended migration filename:

`YYYYMMDDHHMMSS_add_identity_workspace_rls_policies.sql`

The timestamp should be generated at creation time in the approved Phase 4C implementation step.

The migration should be a new migration file. The already locally tested Phase 3 migration should not be edited unless a separate fix is approved.

## 14. Local Test Plan

Phase 4C migration must be tested locally before any remote apply.

Local test plan:

- Confirm local Supabase is running.
- Confirm the Phase 3 schema exists locally.
- Create the Phase 4C RLS policy migration only after approval.
- Apply/reset locally.
- Verify policies exist.
- Verify no anonymous/public policies exist.
- Verify normal authenticated policies are read-only.
- Verify no write policies exist for normal users.
- Verify RLS remains enabled on all 7 tables.
- Verify no unapproved tables, seed data, backend code, or frontend code were added.

Remote apply remains deferred.

## 15. Rollback / Safety Notes

The Phase 4C policy migration should be reviewable and reversible in concept.

Rollback notes should identify:

- Policy names.
- Tables affected.
- How to drop policies if local testing fails.

Safety rules:

- Do not disable RLS.
- Do not create broad `using (true)` policies.
- Do not create anonymous policies.
- Do not create write policies for normal authenticated users.
- Do not apply remotely until local tests pass and remote apply is explicitly approved.

## 16. Risks And Open Questions

Risks:

- Policy recursion between profiles, memberships, roles, and mappings.
- Overly broad role or permission visibility.
- Blocking legitimate future UI due to intentionally strict early policies.
- Permission vocabulary exposure if permissions are directly readable.
- Service-role misuse if backend code later bypasses authorization discipline.

Open questions:

- Should `permissions` be readable directly by authenticated users in Phase 4C?
- Should `role_permissions` be readable if permission vocabulary remains backend-only?
- Should global roles be visible to every authenticated user or only users with at least one active membership?
- Should users be allowed to read all roles in their workspace or only roles assigned to them?
- Should same-workspace member/profile visibility remain deferred until team UI is approved?

Recommended Phase 4C answers:

- Keep `permissions` direct read deferred unless explicitly approved.
- Keep same-workspace member/profile visibility deferred.
- Allow workspace role reads for active workspace members.
- Allow membership role reads only for the user's own memberships.
- Keep all writes backend-only.

## 17. Recommended Phase 4C Implementation Gate

Recommended next gated phase:

Phase 4C - RLS Policy SQL Migration Implementation

Phase 4C should:

- Create one new SQL migration file only.
- Implement minimal authenticated read policies.
- Defer all normal-user write policies.
- Keep remote apply deferred.
- Test locally before any remote database action.

Recommended next prompt:

`Start Phase 4C RLS policy SQL migration implementation planning only`

