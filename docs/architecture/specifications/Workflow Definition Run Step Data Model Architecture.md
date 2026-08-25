# 8.12 — WORKFLOW DEFINITION / RUN / STEP DATA MODEL ARCHITECTURE

Document ID: EKB-P8-WORKFLOW-DEFINITION-RUN-STEP-DATA-MODEL-001

Parent Documents:
- EKB-P7-AUTOMATION-PLATFORM-COMPLETION-SUMMARY-001
- EKB-P7-WORKFLOW-VERSIONING-ARCHITECTURE-001
- EKB-P7-WORKFLOW-RUN-STEP-STATE-ARCHITECTURE-001
- EKB-P7-WORKFLOW-RETRY-IDEMPOTENCY-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Data Architect / Automation Architect / Backend Architect / Security Architect

Classification: Workflow Data Architecture

Priority: Critical

---

# 1. Purpose

This document defines the data model direction for workflow definitions, versions, runs, and steps.

This document explains how the platform should durably represent workflow authoring state, activation state, version binding, run lifecycle, step lifecycle, retry support, approval pauses, and provider uncertainty without relying on transient infrastructure state.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Workflow durability depends on explicit data separation between definitions, versions, runs, and steps. The model must preserve exact run-to-version binding, explicit step states, and recoverable execution truth.

---

# 3. Scope

This document covers:
- conceptual workflow-definition and execution data direction
- version binding
- run and step state
- retry, approval, and provider-uncertainty relationships

---

# 4. Non-Scope

This document does not define final schemas, step payload formats, or execution engine implementation.

Implementation comes later only after explicit approval.

---

# 5. Definition And Version Direction

The data architecture should support:
- workflow draft identity
- workflow version identity
- activation and archival state
- linkage to validation and approval outcomes
- AI-draft provenance where relevant

Draft and active versions must remain distinguishable durably.

---

# 6. Run And Step Direction

The architecture should support:
- run identity and tenant context
- exact workflow-version reference
- trigger origin context
- run lifecycle state
- step-level lifecycle state
- pause, wait, retry, and terminal-failure representation

This is necessary for safe recovery, audit review, and analytics.

---

# 7. Approval And Integration Relationship

Workflow data must support:
- step-level approval waits
- exact approval snapshot linkage
- provider-backed action pending and uncertain states
- communication lifecycle-sensitive step outcomes

Flattening these into generic success/failure flags would destroy automation safety.

---

# 8. Retry And Background Job Relationship

The architecture must support:
- retry context
- idempotency-related references
- handoff to background execution without losing durable truth
- explicit attempt and terminal-state meaning

Transient workers may process runs, but durable run and step truth must live in the data model.

---

# 9. Future Expansion

This architecture should support:
- richer branching
- long-running workflows
- compensation and resume patterns
- enterprise change-control overlays

Future expansion must preserve exact version binding and recoverable run truth.

---

# 10. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Workflow definitions, versions, runs, and steps must be represented as distinct durable data concepts so that automation remains version-bound, approval-aware, retry-safe, and recoverable under provider and runtime uncertainty.

---

END OF DOCUMENT

Document Reference:
EKB-P8-WORKFLOW-DEFINITION-RUN-STEP-DATA-MODEL-001
