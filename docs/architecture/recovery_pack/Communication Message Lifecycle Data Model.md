# 8.23 — COMMUNICATION MESSAGE LIFECYCLE DATA MODEL

Document ID: EKB-P8-COMMUNICATION-MESSAGE-LIFECYCLE-DATA-MODEL-001

Parent Documents:
- EKB-P6-MESSAGE-DRAFT-SEND-REQUEST-SENT-MESSAGE-ARCHITECTURE-001
- EKB-P6-EXTERNAL-COMMUNICATION-SAFETY-ARCHITECTURE-001
- EKB-P6-COMMUNICATION-APPROVAL-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Data Architect / Communication Architect / Security Architect / Product Architect

Classification: Communication Data Architecture

Priority: Critical

---

# 1. Purpose

This document defines the data model direction for external communication lifecycle state.

This document explains how drafts, send requests, approvals, provider execution references, sent-state confirmation, and follow-on delivery or failure context should be represented durably and distinctly.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Communication data must preserve the semantic distinction between drafted content, approved send intent, provider execution request, and provider-confirmed sent outcome. Those states must never collapse into one ambiguous message record.

---

# 3. Scope

This document covers:
- message lifecycle data direction
- approval and provider relationships
- workflow, AI, audit, and failure implications

---

# 4. Non-Scope

This document does not define message rendering storage, provider payload shape, or UI thread design.

Implementation comes later only after explicit approval.

---

# 5. Lifecycle Data Direction

The architecture should support distinct durable representation of:
- message draft state
- send request state
- approval linkage
- provider execution reference
- provider-confirmed sent or uncertain outcome
- failure or retry-related communication state

This is necessary for trustworthy communication governance.

---

# 6. Tenant, Provider, And Approval Relationship

The model must preserve:
- tenant ownership
- communication channel or provider relationship
- exact approved snapshot relationships
- prevention of stale-approval reuse
- explicit provider uncertainty and duplicate-send risk awareness

Communication state is high-risk and must remain reviewable.

---

# 7. Workflow, AI, And Audit Relationship

The data model should support:
- workflow-driven communication state
- AI-drafted communication references
- audit traceability for send lifecycle
- notification and analytics relationships

The platform must be able to explain what was drafted, what was approved, what was sent, and what the provider actually confirmed.

---

# 8. Future Expansion

This architecture should support:
- multi-channel messaging
- richer thread linkage
- delivery-state analytics
- enterprise compliance review

Future expansion must preserve distinct lifecycle states and provider-confirmed truth.

---

# 9. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Communication data must durably distinguish draft, send request, approval, provider execution, and provider-confirmed sent outcome so that external messaging remains reviewable, auditable, and safe.

---

END OF DOCUMENT

Document Reference:
EKB-P8-COMMUNICATION-MESSAGE-LIFECYCLE-DATA-MODEL-001
