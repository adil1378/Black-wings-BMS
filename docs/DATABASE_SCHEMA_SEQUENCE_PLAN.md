# Database Schema Sequence Plan

Project: AI Business Operating System / Black Wings

Status: Phase 3 planning only.

## Purpose

This document records the planned schema implementation sequence before any SQL or migrations are created.

## Sequence Principles

- Build tenant and identity foundations first.
- Keep backend authorization as the business authority.
- Keep all workspace-scoped data visibly tied to the business workspace boundary.
- Add governance and audit foundations before complex automation or AI data.
- Defer high-risk and derived domains until their foundations exist.

## Planned Schema Sequence

### 1. Tenant And Workspace Foundation

Plan durable workspace identity and lifecycle direction first.

Later migration scope may include workspace identity, lifecycle state, owner relationship direction, and timestamps, but exact fields are not approved yet.

### 2. User Profile Foundation

Plan the internal application profile linked to Supabase Auth identity.

Supabase Auth remains identity provider. Application data must not treat auth identity alone as authorization.

### 3. Membership Foundation

Plan workspace membership as the bridge between user identity and tenant-scoped business access.

Membership must support lifecycle state and future multi-workspace relationships.

### 4. Role Foundation

Plan role records as baseline access structures.

Roles must not become the only authorization layer. Backend policy must still evaluate action context.

### 5. Permission Foundation

Plan permission vocabulary and role-permission relationships.

Permissions should prepare for module, workflow, approval, integration, and AI tool constraints later.

### 6. Audit-Safe Record Standards

Plan shared standards for identifiers, timestamps, lifecycle status, and soft-delete direction.

These standards should support audit, recovery, privacy, and future workflow durability.

### 7. Governance Foundation

Plan audit, approval, and notification foundations after tenant and identity foundations.

No governance tables are approved yet.

### 8. Deferred Operational Domains

Defer workflow, integration, background job, communication lifecycle, document, RAG, AI, memory, billing, module-specific, analytics, and reporting schemas.

## Explicit Deferrals

- No pgvector tables yet.
- No RAG/document processing tables yet.
- No workflow tables yet.
- No integration/provider tables yet.
- No billing/payment tables yet.
- No CRM/finance/module tables yet.
- No seed data yet.

## Final Rule

This plan defines sequence only. It does not approve any SQL, migration, schema, table, index, policy, seed, or database dependency.

