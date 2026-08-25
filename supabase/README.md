# Supabase Migration Boundary

Project: AI Business Operating System / Black Wings

Status: Phase 3B first migration creation.

## Scope

This folder is reserved for approved Supabase PostgreSQL migrations.

Current approved scope:

- Tenant/workspace foundation.
- Supabase Auth user profile mapping.
- Workspace membership foundation.
- Role foundation.
- Permission foundation.
- Role-permission mapping.
- Membership-role mapping.

## Rules

- Do not add seed files unless separately approved.
- Do not add module, AI, RAG, memory, workflow, integration, billing, CRM, finance, document, communication, analytics, notification, or approval tables until their phase is approved.
- Do not store secrets in migrations.
- RLS may be enabled before concrete policies, but concrete RLS policies require separate review.
- Backend authorization remains the business authority.

