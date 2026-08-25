# Phase 3 Database Schema And Migration Plan

Project: AI Business Operating System / Black Wings

Status: Phase 3 planning only.

## Purpose

This document defines the planning boundary for database schema and migration work before any SQL, migrations, Supabase folders, database clients, schema models, or database queries are created.

## Architecture Basis

Phase 3 follows these rules:

- Supabase PostgreSQL is the accepted primary database direction.
- PostgreSQL is the source of truth for structured business data.
- The business workspace is the tenant boundary.
- Supabase Auth identifies users, but backend authorization decides business access.
- RLS is an additive safety layer, not the full authorization model.
- Schema evolution must be governed and reviewable.

## Phase 3 Planning Scope

Allowed now:

- Plan database boundaries.
- Plan schema sequence.
- Plan migration strategy.
- Plan RLS direction.
- Plan tenant/workspace foundation.
- Plan first migration scope.

Not allowed now:

- SQL files.
- Migration files.
- Supabase folders.
- Database tables.
- RLS policies.
- Seed files.
- Backend database clients.
- Schema/model files.
- Database queries.
- Database dependencies.

## Database Foundation Strategy

The database foundation should be planned in dependency order:

1. Workspace and tenant identity.
2. Supabase Auth identity mapping to internal user profile.
3. Workspace membership.
4. Role and permission foundations.
5. Role-permission relationships.
6. Audit-safe record standards.
7. Governance data foundations.
8. Later workflow, integration, document, AI, module, analytics, and billing data.

## First Migration Planning Direction

The first actual migration should not be created yet.

When separately approved, the first migration should be limited to foundational identity and tenant access structures. It should not include modules, workflow, RAG, memory, integrations, billing, analytics, or AI tables.

## Final Rule

Phase 3 planning does not authorize SQL or migration creation. Actual database migration creation requires separate explicit approval.

