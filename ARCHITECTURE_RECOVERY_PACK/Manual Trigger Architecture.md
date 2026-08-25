# 7.11 — MANUAL TRIGGER ARCHITECTURE

Document ID: EKB-P7-MANUAL-TRIGGER-ARCHITECTURE-001

Parent Documents:
- EKB-P7-TRIGGER-ARCHITECTURE-001
- EKB-P7-WORKFLOW-BUILDER-ARCHITECTURE-001
- EKB-P5-MODULE-CONTRACT-STANDARD-001

Version: 1.0

Status: Draft For Review

Decision Owner: Automation Architect / Product Architect / Backend Architect / Security Architect

Classification: Workflow Trigger Architecture / Manual Trigger Architecture

Priority: High

---

# 1. Purpose

This document defines the architecture of manual workflow triggers.

This document explains how authorized users may explicitly start workflows while preserving tenant safety, action authorization, approval requirements, and auditability.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Manual triggering is an explicit user request to begin workflow evaluation. It is not a blanket authorization for all actions inside the workflow. Runtime policy and approval checks still apply.

---

# 3. Scope

This document covers:
- manual trigger semantics
- actor and permission rules
- relationships to approvals, audit, notifications, and failures
- future expansion direction

---

# 4. Non-Scope

This document does not define UI buttons, forms, or API endpoint details for manual start actions.

Implementation comes later only after explicit approval.

---

# 5. Manual Trigger Model

Manual triggers allow an actor to intentionally start an eligible workflow.

The trigger should preserve:
- actor identity
- tenant context
- requested workflow version or active workflow reference
- optional user-supplied context within approved boundaries
- time and origin of the request

This information is important for auditability and downstream authorization.

---

# 6. Permission And Approval Rules

The architecture must ensure:
- only authorized actors can manually start a workflow
- starting a workflow does not grant missing action permissions
- some manual starts may themselves require approval depending on risk
- runtime approval remains required for approval-bound steps

Manual start authority and action execution authority may differ and must remain distinct.

---

# 7. Module And Integration Relationship

Manual triggers often relate to domain workflows such as:
- finance approval flows
- communication send preparations
- CRM follow-up processes
- document review routines

These workflows may touch modules and integrations, but manual triggering must still preserve module ownership and provider-governed execution.

---

# 8. Audit And Notification Relationship

Manual trigger events should be auditable:
- trigger requested
- trigger accepted
- trigger denied
- trigger requires approval

Notifications may be relevant for:
- approval-needed manual starts
- failed manual starts
- important run outcomes initiated manually

---

# 9. Failure Behavior

Important failure cases include:
- actor no longer has permission to start the workflow
- workflow is inactive or invalidated
- required context is missing
- manual start launches a run that immediately enters an approval wait or failure state

The system must preserve explicit outcomes for manual start attempts and avoid implying success when only initiation was requested.

---

# 10. Future Expansion

This architecture should support:
- role-specific manual workflow catalogs
- context-aware initiation guards
- enterprise approval policies for manual high-risk workflows

Future expansion must preserve the distinction between starting a workflow and authorizing all of its effects.

---

# 11. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Manual triggers may start workflow evaluation only for authorized actors in the correct tenant context, and they must never be treated as blanket permission for downstream workflow actions.

---

END OF DOCUMENT

Document Reference:
EKB-P7-MANUAL-TRIGGER-ARCHITECTURE-001
