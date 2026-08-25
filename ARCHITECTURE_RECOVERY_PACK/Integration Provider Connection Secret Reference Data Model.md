# 8.13 — INTEGRATION PROVIDER / CONNECTION / SECRET REFERENCE DATA MODEL

Document ID: EKB-P8-INTEGRATION-PROVIDER-CONNECTION-SECRET-REFERENCE-DATA-MODEL-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-COMPLETION-SUMMARY-001
- EKB-P6-TOKEN-STORAGE-SECRET-SAFETY-ARCHITECTURE-001
- EKB-P6-PROVIDER-CONNECTION-LIFECYCLE-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Data Architect / Integration Architect / Security Architect / Backend Architect

Classification: Integration Data Architecture

Priority: Critical

---

# 1. Purpose

This document defines the data model direction for provider definitions, tenant connections, and secret references.

This document explains how the platform should separate provider metadata, tenant-owned connection metadata, and secret references so that provider lifecycle and capability governance remain durable without exposing raw secret material.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Provider metadata, connection metadata, and secret material must be conceptually separated. The durable data model must never turn raw provider credentials into normal business data.

---

# 3. Scope

This document covers:
- provider catalog direction
- connection metadata direction
- secret-reference direction
- relationships to workflows, approvals, communication, audit, and failure handling

---

# 4. Non-Scope

This document does not define encryption implementation, secret vault tooling, or exact schema fields.

Implementation comes later only after explicit approval.

---

# 5. Provider Metadata Direction

The architecture should support durable representation of:
- provider identity
- provider category
- connection method type
- capability classification
- risk and governance classification

This metadata allows the platform to reason about what a provider is before any tenant connection exists.

---

# 6. Connection Metadata Direction

Tenant-owned connection data should conceptually capture:
- owning workspace
- provider reference
- connection lifecycle state
- granted or effective scope context where relevant
- health and reconnect-related metadata
- communication and workflow eligibility context where needed

Connection data should describe the relationship, not embed raw secret material.

---

# 7. Secret Reference Direction

The architecture must preserve:
- indirect secret-reference linkage
- no raw secret duplication in normal records
- rotation and revocation traceability
- support for token refresh or API key replacement patterns

The secret reference must be enough to support trusted backend resolution without becoming a leakage surface itself.

---

# 8. Workflow, Communication, And Audit Relationship

This model must support:
- provider-backed workflow action resolution
- communication provider lifecycle relationships
- approval-sensitive provider action tracking
- audit traceability for connection changes
- health and failure visibility

The data model must support safe execution without conflating provider capability, connection state, and secret access.

---

# 9. Future Expansion

This architecture should support:
- more providers
- more connection methods
- enterprise secret governance
- provider-marketplace growth

Future expansion must preserve strict separation between provider metadata, connection metadata, and secret material.

---

# 10. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

The data model must separate provider definitions, tenant-owned connection metadata, and secret references so that provider governance remains durable without exposing raw credential material to normal application data flows.

---

END OF DOCUMENT

Document Reference:
EKB-P8-INTEGRATION-PROVIDER-CONNECTION-SECRET-REFERENCE-DATA-MODEL-001
