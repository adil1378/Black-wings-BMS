# 7.5 — ACTION ARCHITECTURE

Document ID: EKB-P7-ACTION-ARCHITECTURE-001

Parent Documents:
- EKB-P7-AUTOMATION-PLATFORM-ARCHITECTURE-INDEX-001
- EKB-P7-WORKFLOW-DEFINITION-MODEL-ARCHITECTURE-001
- EKB-P5-MODULE-CONTRACT-STANDARD-001
- EKB-P6-COMMUNICATION-INTEGRATIONS-COMPLETION-SUMMARY-001
- EKB-P3-AUDIT-APPROVAL-GOVERNANCE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Automation Architect / Backend Architect / Module Architect / Security Architect / Integration Architect

Classification: Workflow Action Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of workflow actions.

This document explains how workflow-executable actions are registered, owned, constrained, and executed so that automation can request business work without bypassing module authority, provider governance, or approval rules.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Workflow actions must be explicit, registered, and owner-controlled. The workflow system may invoke only actions that domain modules or integration systems have deliberately exposed under governed contracts.

---

# 3. Scope

This document covers:
- workflow action classes
- action ownership and registration boundaries
- relationships to permissions, approvals, integrations, AI, and failures
- future expansion direction

---

# 4. Non-Scope

This document does not define action payload schemas, service implementation, or provider-specific runtime code.

Implementation comes later only after explicit approval.

---

# 5. Action Classes

Workflow actions may include:
- module-owned read or update actions
- notification actions
- approval-request actions
- integration-backed actions
- wait or pause actions
- future analytical or reporting actions under governance

Each action class must declare its risk level, dependencies, and eligibility for automation.

---

# 6. Ownership And Registration Rules

Every workflow action must have explicit:
- owning module or shared platform owner
- declared inputs and expected outcome type
- authorization requirements
- approval requirements where applicable
- audit expectations
- retry and idempotency expectations

Actions without ownership must not be workflow-callable.

---

# 7. Tenant Isolation And Backend Authorization

Action execution must remain tenant-scoped and backend-authorized.

The workflow engine must not assume a workflow definition's existence is enough to authorize action execution.

Each action must still respect:
- actor and workflow policy context
- tenant ownership
- module permissions
- provider connection ownership where relevant

---

# 8. Integration And Communication Relationship

Integration-backed actions must preserve Part 6 rules:
- provider-backed actions go through the Integration Hub
- communication actions preserve draft, send request, approval, and provider-confirmed semantics
- provider scope does not equal workflow permission
- provider uncertainty does not equal action success

Workflow actions must not hide these distinctions behind generic action labels.

---

# 9. Approval And AI Relationship

Some actions may be:
- safe for direct workflow execution
- safe only after approval
- never safe for automation
- allowed for AI drafting but not for AI execution

These distinctions must be explicit.

AI-assisted workflow authoring must not create action classes that do not exist in the registered action model.

---

# 10. Audit And Failure Relationship

Important action events should be auditable:
- action requested
- action started
- action paused for approval
- action denied
- action succeeded
- action failed
- action uncertain or partially complete

Failure handling must preserve explicit status and avoid double-executing unsafe side effects.

---

# 11. Future Expansion

This architecture should support:
- broader action catalogs
- enterprise action policy overlays
- richer integration-backed action types
- future agent-aware action planning under the same action governance model

Future expansion must preserve explicit action ownership and registration boundaries.

---

# 12. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Workflows may invoke only explicit registered actions whose owner, authorization rules, approval needs, provider constraints, and failure semantics are defined and governable.

---

END OF DOCUMENT

Document Reference:
EKB-P7-ACTION-ARCHITECTURE-001
