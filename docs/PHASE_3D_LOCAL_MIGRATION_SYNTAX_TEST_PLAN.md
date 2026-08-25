# Phase 3D Local Migration Syntax Test Plan

Project: AI Business Operating System / Black Wings

Status: Planning only. Local syntax test execution is not approved yet.

## 1. Purpose Of Local Syntax Testing

The purpose of local syntax testing is to verify that the first database migration can be parsed and applied successfully in a local Supabase/PostgreSQL environment before it is considered for any remote database.

This test is only for migration safety and syntax validation. It must not be treated as production deployment, remote database apply, schema completion, or approval for later product features.

## 2. Migration To Be Tested

The migration planned for local syntax testing is:

`supabase/migrations/20260612000000_initial_identity_and_workspace_foundation.sql`

This migration contains only the approved identity, workspace, membership, role, permission, role-permission, and membership-role foundation tables.

## 3. Requirements

Local syntax testing requires:

- Supabase CLI.
- Docker.
- Local Supabase environment.

These tools are requirements for a later test step only. This document does not approve installing, starting, or running them.

## 4. Safety Rules

- Test locally only.
- Do not apply to a remote Supabase project.
- Do not use a production database.
- Do not run seed data.
- Do not create or expose secrets.
- Do not modify the migration during test execution unless a later fix phase is explicitly approved.
- Do not add new migrations during this test.
- Do not modify backend or frontend code.
- Do not add dependencies.

## 5. Pre-Test Checklist

Before any local syntax test is approved and run, confirm:

- The target is local Supabase only.
- Docker is available for local services.
- Supabase CLI is available or separately approved for setup.
- No remote Supabase project is linked for this test.
- No production environment variables are loaded.
- No real secrets are present in `.env`, `.env.example`, shell history, command output, logs, or migration files.
- `supabase/seed/` does not exist and seed execution is not planned.
- The only migration intended for this test is `20260612000000_initial_identity_and_workspace_foundation.sql`.
- The migration still contains only approved Phase 3B tables.
- RLS policies are still deferred.

## 6. Commands To Run Later

These commands are listed as a future plan only. Do not run them until local syntax test execution is explicitly approved.

Planned local setup check:

```powershell
supabase --version
docker --version
```

Planned local Supabase initialization check:

```powershell
supabase status
```

Planned local Supabase start:

```powershell
supabase start
```

Planned local database reset/apply for migration syntax testing:

```powershell
supabase db reset
```

Planned local verification commands:

```powershell
supabase status
```

Optional local database inspection may be planned later, but should remain local-only and must not expose secrets.

## 7. Expected Success Result

The local syntax test is successful if:

- Local Supabase starts successfully.
- The migration applies without PostgreSQL syntax errors.
- `pgcrypto` extension creation succeeds.
- `auth.users(id)` reference is compatible in local Supabase.
- All approved tables are created.
- Primary keys, foreign keys, indexes, comments, triggers, and RLS enablement are created successfully.
- No concrete RLS policies are created.
- No seed data is applied.
- No remote database is touched.

## 8. Expected Failure Handling

If the local syntax test fails:

- Stop immediately.
- Do not apply the migration remotely.
- Capture the exact error message.
- Identify whether the failure is syntax, Supabase compatibility, extension, auth schema, FK, trigger, index, or RLS related.
- Create a separate reviewed fix plan before editing the migration.
- Do not create a second migration unless explicitly approved.
- Do not guess a fix silently.

## 9. Verification Checklist After Local Migration Apply

After a later approved local test run, verify:

- Only the approved migration was applied.
- Only approved tables exist from this migration:
  - `business_workspaces`
  - `user_profiles`
  - `workspace_memberships`
  - `roles`
  - `permissions`
  - `role_permissions`
  - `membership_roles`
- No AI, RAG, memory, workflow, integration, billing, CRM, finance, analytics, notification, approval, or module tables were created.
- UUID primary keys use `gen_random_uuid()`.
- `set_updated_at()` function exists.
- Each approved table has an `updated_at` trigger.
- Soft-delete-aware partial unique indexes exist.
- Global and workspace role uniqueness indexes exist separately.
- RLS is enabled on approved tables.
- No concrete RLS policies exist yet.
- No seed data was applied.
- No remote database was touched.

## 10. What Must Not Be Done Yet

- Do not apply the migration to a remote Supabase project.
- Do not apply the migration to production.
- Do not create RLS policies.
- Do not create seed files.
- Do not add new migrations.
- Do not add database dependencies.
- Do not create backend database client code.
- Do not create frontend database or auth wiring.
- Do not implement authentication.
- Do not implement tenant lookup.
- Do not implement roles or permissions persistence in backend code.
- Do not implement AI, RAG, memory, workflows, integrations, billing, deployment, or business modules.
- Do not store or expose real secrets.

## 11. Next Approval Gate

Local Supabase syntax test execution must not start until the project owner explicitly approves it.

Next gate:

`Approve Phase 3D local syntax test execution`

