# 7.8 — WORKFLOW RUN AND STEP STATE ARCHITECTURE

Document ID: EKB-P7-WORKFLOW-RUN-STEP-STATE-ARCHITECTURE-001

Parent Documents:
- EKB-P7-AUTOMATION-PLATFORM-ARCHITECTURE-INDEX-001
- EKB-P7-WORKFLOW-ENGINE-ARCHITECTURE-001
- EKB-P7-WORKFLOW-EXECUTION-LIFECYCLE-ARCHITECTURE-001
- EKB-P3-BACKGROUND-JOB-RELATIONSHIP-001

Version: 1.0

Status: Draft For Review

Decision Owner: Automation Architect / Data Architect / Backend Architect / Security Architect

Classification: Workflow State Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of workflow run state and step state.

This document explains how the platform should preserve durable, reviewable execution truth for workflow runs and their individual steps so that retries, approvals, pauses, failures, and provider uncertainty remain visible and recoverable.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Run state and step state are durable business-operational truth. They must not exist only in queue memory, temporary worker context, or UI assumptions.

---

# 3. Scope

This document covers:
- run-level state direction
- step-level state direction
- relationships to retries, approvals, integrations, audit, and recovery
- future expansion direction

---

# 4. Non-Scope

This document does not define storage schema, indexes, or exact persistence implementation.

Implementation comes later only after explicit approval.

---

# 5. Run State Direction

Workflow run state should preserve:
- run identity
- owning tenant and workflow version
- current lifecycle phase
- trigger origin context
- current execution position
- completion, failure, or wait reason where relevant

Run state must support operational understanding without requiring reconstruction from ephemeral logs.

---

# 6. Step State Direction

Each step should preserve:
- step identity and type
- execution attempt context
- current status
- input and output references where safe
- approval wait or external wait markers where relevant
- retry and failure classification context

Step state is necessary because a workflow may partially complete, branch, or recover from the middle rather than from the beginning.

---

# 7. Tenant Isolation And Security Relationship

Run and step state must remain tenant-scoped and secret-safe.

The architecture must ensure:
- one tenant cannot inspect another tenant's workflow state
- secret values do not leak into step state
- provider-backed actions store references and outcomes safely, not raw secret payloads
- approval and communication context remain reviewable without revealing prohibited data

---

# 8. Approval And Integration Relationship

State architecture must explicitly support:
- approval waits and approval outcomes
- provider-confirmed pending states
- webhook or sync-driven resume conditions
- communication send lifecycle relationships

Without these distinctions, workflows that touch integrations or approvals become impossible to reason about safely.

---

# 9. Audit And Notification Relationship

Run and step state should be compatible with:
- durable audit trail generation
- selective notification triggers
- incident review
- operator troubleshooting

The architecture should preserve enough structured state to explain why a workflow reached its current condition.

---

# 10. Failure And Recovery Relationship

State architecture must support:
- idempotent retry
- recovery from worker crashes
- manual inspection and intervention
- explicit terminal failure
- explicit uncertain outcomes that remain unresolved

The platform must prefer durable clarity over minimal state.

---

# 11. Future Expansion

This architecture should support:
- richer progress views
- long-running human-in-the-loop workflows
- advanced recovery tooling
- enterprise workflow governance

Future expansion must preserve durable and explainable run and step truth.

---

# 12. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Workflow run and step state must remain durable, tenant-scoped, secret-safe, and sufficiently explicit to support approvals, retries, integration uncertainty, incident review, and safe recovery.

---

END OF DOCUMENT

Document Reference:
EKB-P7-WORKFLOW-RUN-STEP-STATE-ARCHITECTURE-001
