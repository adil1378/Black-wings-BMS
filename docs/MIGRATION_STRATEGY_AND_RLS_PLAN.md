# Migration Strategy And RLS Plan

Project: AI Business Operating System / Black Wings

Status: Phase 3 planning only.

## Purpose

This document records the planned migration and RLS direction before any Supabase folders, SQL files, migrations, or RLS policies are created.

## Migration Strategy Direction

Migrations must be:

- Explicit.
- Reviewable.
- Ordered.
- Tenant-safe.
- Compatible with rollback planning where practical.
- Clear about data ownership and lifecycle meaning.

Migrations must not silently alter tenant boundaries, workflow durability, provider references, audit history, or privacy semantics.

## Proposed Future Folder Strategy

No folders are approved in this planning step.

When separately approved, a future Supabase structure may be:

- `supabase/README.md`
- `supabase/migrations/`
- `supabase/seed/`

That structure must not be created until explicitly approved.

## RLS Strategy Direction

RLS should:

- Reinforce tenant isolation.
- Reduce accidental broad database access.
- Align with workspace and membership boundaries where appropriate.
- Stay subordinate to backend business authorization.

RLS should not:

- Replace backend authorization.
- Encode full workflow approval logic.
- Become the only provider, AI, RAG, or module security layer.
- Create false confidence that frontend or database policy alone is enough.

## Seed Data Strategy Direction

Seed data should be deferred.

Later seed data may be considered only for controlled baseline reference needs such as approved role/permission foundations or provider registry baselines. Seed data must not become hidden business data or bypass migration review.

## Verification Strategy Direction

Before any future migration is accepted, verification should check:

- No missing workspace boundary on tenant-scoped records.
- No accidental frontend authority path.
- No secrets in SQL, seeds, logs, snapshots, or examples.
- No broad RLS policy that leaks cross-tenant data.
- No module, workflow, RAG, AI, integration, or billing tables added before their approved phase.

## Final Rule

This document is planning-only. Actual migration files, RLS policies, seed files, Supabase folders, and database dependencies require separate explicit approval.

