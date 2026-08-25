# 6.6 — TOKEN STORAGE AND SECRET SAFETY ARCHITECTURE

Document ID: EKB-P6-TOKEN-STORAGE-SECRET-SAFETY-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
- EKB-P6-PROVIDER-CONNECTION-LIFECYCLE-ARCHITECTURE-001
- EKB-P6-OAUTH-PROVIDER-CONNECTION-ARCHITECTURE-001
- EKB-P6-API-KEY-PROVIDER-CONNECTION-ARCHITECTURE-001
- EKB-P1-SECURITY-PHILOSOPHY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Security Architect / Integration Architect / Backend Architect / Product Architect

Classification: Security Architecture / Secret Safety Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture for storage, reference, protection, and safe handling of provider tokens and secrets.

This document explains how secret material is isolated from normal business data, how it is referenced by integrations, and how the platform prevents leakage into logs, audit payloads, AI systems, workflows, and user-facing surfaces.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Provider tokens and secrets must never become ordinary application data. They must live behind a dedicated secret-safety boundary and be referenced indirectly wherever the rest of the platform needs to know that a secret-backed connection exists.

---

# 3. Scope

This document covers:
- secret boundary principles
- secret reference direction
- non-exposure rules
- lifecycle and rotation considerations
- relationships to AI, workflows, audit, notifications, and failures

---

# 4. Non-Scope

This document does not define encryption implementation details, vendor-specific secret management products, or final schema design.

Implementation comes later only after explicit approval.

---

# 5. Secret Boundary Direction

The platform must distinguish clearly between:
- business records
- connection metadata
- secret references
- secret material

Only secret-safe systems should ever access raw tokens or keys.

Business modules, AI prompts, workflow definitions, audit logs, notifications, and standard frontend payloads must deal only with derived metadata or secret references where necessary.

---

# 6. Reference-Based Access Model

The architecture should use a reference-based access model in which:
- the platform stores connection metadata separately from secret material
- downstream systems reference a connection or secret handle, not raw secret values
- provider action execution resolves secret material only inside trusted backend boundaries
- logs, events, and AI contexts never receive raw secret content

Reference-only design reduces the blast radius of mistakes across the platform.

---

# 7. Non-Exposure Rules

The following are prohibited:
- storing raw provider secrets in normal module tables
- returning provider secrets to frontend clients
- including secrets in audit payloads
- including secrets in workflow definitions or workflow run payloads
- including secrets in AI prompts, memory records, RAG chunks, or notifications
- exposing secrets through error messages

These rules are non-negotiable because secret leakage can compromise both tenant trust and external provider accounts.

---

# 8. Lifecycle And Rotation Direction

Secret handling must support:
- initial capture
- active use
- refresh or renewal where applicable
- rotation after policy or incident
- revocation after disconnect or compromise
- secure historical traceability without secret retention in unsafe places

Rotation and revocation are architecture concerns, not just operational scripts.

---

# 9. Tenant Isolation And Authorization

Secret references must remain tenant-scoped and tightly bound to connection ownership.

The architecture must ensure:
- one tenant cannot resolve another tenant's secret path
- backend authorization is required before any action that could use a tenant secret
- internal tools or operators do not gain uncontrolled secret visibility through convenience paths

The system should assume that secret misuse is a high-severity event.

---

# 10. AI, Workflow, And Integration Relationship

AI and workflows may indirectly invoke provider-backed actions, but they must never receive raw secret material.

The architecture must preserve:
- AI tools call capability contracts, not secrets
- workflow actions reference approved provider actions, not secret values
- provider execution components resolve secret references internally
- failures involving secrets are surfaced without leakage

Secret safety must remain intact even when automation layers become more advanced.

---

# 11. Audit And Notification Relationship

Secret lifecycle activity should be auditable at the metadata level, such as:
- secret created
- secret rotated
- secret revoked
- secret resolution attempted
- secret resolution failed
- suspected compromise incident opened

Notifications may be required for:
- credential expiry
- rotation needed
- repeated authentication failures
- suspected compromise

The audit record must describe the event without exposing the secret.

---

# 12. Failure Behavior

Important failure cases include:
- missing secret reference
- corrupted or unusable secret material
- expired credentials
- provider-side revocation
- accidental attempted exposure through logs or debugging paths
- stale secret references after disconnect

The system must fail safely by:
- blocking execution when secret resolution is invalid
- preserving explicit connection degradation state
- alerting the right operators or tenant users
- preventing fallback to unsafe cached or copied secret values

---

# 13. Future Expansion

This architecture should support:
- stronger enterprise secret management policies
- environment-specific secret handling controls
- key rotation automation
- break-glass incident procedures under governance

Future expansion must preserve the rule that secrets are not ordinary data.

---

# 14. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Provider tokens and secrets must remain isolated behind a dedicated secret-safety boundary and may only be used through trusted backend resolution paths that never expose raw secret material to normal application surfaces.

---

END OF DOCUMENT

Document Reference:
EKB-P6-TOKEN-STORAGE-SECRET-SAFETY-ARCHITECTURE-001
