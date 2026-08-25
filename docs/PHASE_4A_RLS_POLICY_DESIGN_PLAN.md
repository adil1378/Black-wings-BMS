# Phase 4A RLS Policy Design Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. No RLS policies are implemented by this document.

## 1. Phase 4A Purpose

Phase 4A designs the Row Level Security policy strategy for the existing identity and workspace foundation tables.

The goal is to decide what RLS should protect, what access patterns should be allowed later, what must remain backend-only, and what should be deferred until backend authorization and service integration are ready.

Phase 4A does not create SQL, migrations, backend code, frontend code, seed data, or remote database changes.

## 2. Current Database State

Phase 3 created and locally verified the first database foundation migration:

- `supabase/migrations/20260612000000_initial_identity_and_workspace_foundation.sql`

Approved tables:

- `business_workspaces`
- `user_profiles`
- `workspace_memberships`
- `roles`
- `permissions`
- `role_permissions`
- `membership_roles`

Current RLS state:

- RLS is enabled on all 7 approved tables.
- No concrete RLS policies exist yet.
- The migration passed local Supabase syntax/schema verification.
- No remote Supabase database has been touched.

## 3. RLS Design Principles

RLS must:

- Protect tenant data by default.
- Treat the business workspace as the tenant boundary.
- Prevent users from reading or mutating other workspaces.
- Hide soft-deleted records from normal authenticated access.
- Support backend authorization, not replace it.
- Avoid broad public or anonymous access.
- Keep service-role/backend access separate from normal user access.
- Remain simple enough to review and test before production use.

RLS must not:

- Treat AI as a superuser.
- Treat frontend state as authority.
- Replace backend business authorization.
- Encode complex business workflows, approvals, billing, AI, RAG, memory, or integration permission logic.
- Expose deleted records by default.
- Grant cross-tenant visibility.

## 4. Tenant Isolation Rules

The tenant boundary is `business_workspaces.id`.

Tenant-scoped access should be based on active workspace membership:

- A user may access workspace-scoped records only when they have an active, non-deleted membership in that workspace.
- Cross-workspace reads must be denied by default.
- Cross-workspace writes must be denied by default.
- Deleted workspaces and deleted memberships must not grant access.

Derived tenant access:

- `workspace_memberships` is directly tenant-scoped through `workspace_id`.
- `roles` may be global when `workspace_id is null`, or workspace-scoped when `workspace_id is not null`.
- `membership_roles` inherits tenant context through `workspace_memberships`.
- `role_permissions` inherits role scope through `roles`.

## 5. Authenticated User Access Assumptions

Supabase Auth identifies the user through `auth.uid()`.

Application identity mapping:

- `user_profiles.auth_user_id` references `auth.users(id)`.
- RLS policies may map `auth.uid()` to `user_profiles.auth_user_id`.

Normal authenticated users should be able to:

- Read their own non-deleted profile.
- Read workspaces where they have an active, non-deleted membership.
- Read their own active, non-deleted memberships.
- Read role and permission data only as needed for their active workspace context.

Normal authenticated users should not be able to:

- Read all user profiles.
- Read memberships from unrelated workspaces.
- Read deleted records by default.
- Create, update, or delete roles and permissions directly from the client.
- Grant themselves roles or permissions.
- Bypass backend authorization.

## 6. Workspace Membership Access Rules

Workspace membership is the bridge between user identity and workspace access.

Planned access behavior:

- Users may read their own active memberships.
- Users may read workspace records only when an active membership exists.
- Users may read other memberships in the same workspace only if backend-approved policies later require it.
- Membership mutation should be backend-only until invitation, admin, and audit rules are designed.

Important rule:

Membership existence alone should not authorize every business action. Backend authorization must still evaluate the action, role, permission, target, and risk level.

## 7. Role And Permission Access Rules

Roles and permissions are authorization vocabulary, not the full authorization engine.

Planned access behavior:

- Global roles may be readable only when needed by authenticated users with valid workspace context.
- Workspace roles may be readable only by active members of that workspace.
- Permissions may be readable only when needed to understand assigned capabilities.
- `role_permissions` should be readable through assigned or workspace-visible roles only when safe.
- `membership_roles` should be readable only for memberships visible to the current user or backend-approved workspace admin contexts.

Direct client mutation should not be allowed yet for:

- `roles`
- `permissions`
- `role_permissions`
- `membership_roles`

These mutations should remain backend-only until admin workflows, audit, approval, and permission checks are implemented.

## 8. Service-Role / Backend-Only Access Rules

Backend service-role access is separate from normal authenticated user access.

Backend/service-role responsibilities:

- Create workspaces.
- Create and update user profiles when authorized.
- Manage memberships.
- Manage roles and permissions.
- Assign roles to memberships.
- Enforce business authorization before state changes.
- Write audit records once audit foundations exist.

RLS policy design should assume:

- Normal users receive limited authenticated access.
- Backend service-role operations bypass RLS at the database level but must be protected by backend authorization.
- Service-role keys must never be exposed to frontend payloads, logs, RAG, memory, workflow definitions, workflow runs, or client storage.

## 9. Soft-Delete Behavior

Normal authenticated RLS policies should include:

- `deleted_at is null`

Soft-deleted records should not be visible by default.

Deleted records may require backend-only access later for:

- audit review
- recovery workflows
- compliance review
- administrative investigation

Those paths must be explicitly designed and must not be available through broad client policies.

## 10. Table-By-Table RLS Policy Design

### business_workspaces

Planned authenticated read:

- Allow read only when the current user has an active, non-deleted membership in the workspace.
- Exclude deleted workspaces.

Planned writes:

- Defer direct authenticated insert/update/delete.
- Backend-only until workspace creation, ownership, audit, and admin rules are implemented.

### user_profiles

Planned authenticated read:

- Allow users to read their own non-deleted profile.
- Consider same-workspace profile visibility later only if required by team/member UI.

Planned writes:

- Allowing users to update limited profile fields may be considered later.
- Backend-only for status, identity mapping, deletion, and sensitive lifecycle changes.

### workspace_memberships

Planned authenticated read:

- Allow users to read their own active, non-deleted memberships.
- Consider same-workspace membership reads later for approved team/admin views.

Planned writes:

- Backend-only for invite, accept, suspend, revoke, and delete flows until workflow and audit rules exist.

### roles

Planned authenticated read:

- Global roles may be readable if active and non-deleted.
- Workspace roles may be readable only by active members of that workspace.

Planned writes:

- Backend-only.

### permissions

Planned authenticated read:

- Permission vocabulary may be readable to authenticated users only if needed for permission-aware UI.
- Consider stricter backend-only access if permission vocabulary reveals sensitive operational capability.

Planned writes:

- Backend-only.

### role_permissions

Planned authenticated read:

- Allow read only where the related role is visible to the user under role visibility rules.
- Exclude deleted mappings.

Planned writes:

- Backend-only.

### membership_roles

Planned authenticated read:

- Allow users to read role assignments for their own memberships.
- Consider workspace admin visibility later after admin authorization design.
- Exclude deleted mappings and deleted memberships.

Planned writes:

- Backend-only.

## 11. Policies That Should Not Be Created Yet

Do not create policies yet for:

- Anonymous/public access.
- Direct client inserts for workspaces.
- Direct client membership creation.
- Direct client role or permission creation.
- Direct client role assignment.
- Direct client role-permission assignment.
- Deleted-record visibility.
- Admin/team-wide membership visibility until backend admin permission rules are approved.
- AI, RAG, memory, workflow, integration, billing, audit, approval, or module data access.

Do not create broad policies such as:

- `using (true)`
- workspace access without membership verification
- role or permission access without tenant context
- write policies that trust frontend state

## 12. Backend Authorization Responsibilities

Backend authorization must remain responsible for:

- Resolving request context.
- Resolving active user profile.
- Resolving active workspace membership.
- Checking roles and permissions for the requested action.
- Enforcing business workflow approvals.
- Enforcing payment/provider truth.
- Enforcing AI tool permissions.
- Enforcing RAG and memory permission boundaries.
- Validating high-risk operations.
- Redacting secrets.
- Writing audit records when audit foundations exist.

RLS is a database safety layer. It is not the business authorization system.

## 13. What RLS Should Enforce Vs What Backend Should Enforce

RLS should enforce:

- No anonymous broad access.
- No cross-tenant reads by normal authenticated users.
- No deleted records by default.
- Workspace membership-based read boundaries.
- Backend-only mutation posture for sensitive identity and access-control records.

Backend should enforce:

- Business action authorization.
- Admin privileges.
- Role assignment rules.
- Invitation flows.
- Membership lifecycle transitions.
- Workflow approvals.
- AI action authorization.
- RAG and memory visibility rules.
- Payment verification.
- Integration consent and provider scopes.
- Audit and compliance behavior.

## 14. Risks And Open Questions

Risks:

- RLS policies that are too broad could leak tenant data.
- RLS policies that are too strict could block legitimate app behavior.
- Permission vocabulary visibility may reveal system capabilities if exposed too broadly.
- Same-workspace profile and membership visibility requires product/UI decision.
- Backend service-role usage must be carefully protected to avoid bypassing application authorization.

Open questions:

- Should users see only their own profile, or profiles of all members in their active workspace?
- Should users see all memberships in their workspace, or only their own memberships until admin/team UI is approved?
- Should global roles be visible to all authenticated users, or only through backend-provided permission summaries?
- Should permissions be directly readable by clients, or exposed later through backend-safe summaries?
- Should Phase 4B implement read-only policies first and defer all write policies?

Recommended answer for Phase 4B:

- Implement read-only authenticated policies first.
- Keep all sensitive writes backend-only.
- Defer admin/team-wide visibility until backend authorization and UI requirements are approved.

## 15. Recommended Phase 4B Implementation Plan

Phase 4B should be RLS policy migration planning only before implementation.

Recommended Phase 4B scope:

- Plan one RLS policy migration.
- Include read-only authenticated policies for the minimum safe access paths.
- Keep writes backend-only.
- Exclude anonymous/public access.
- Exclude deleted records from normal policies.
- Confirm no remote database apply.
- Test locally before any remote migration.

Recommended next prompt:

`Start Phase 4B RLS policy migration planning only`

