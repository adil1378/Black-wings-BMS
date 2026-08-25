# 10.17 — APPROVAL UI ARCHITECTURE

Document ID: EKB-P10-APPROVAL-UI-ARCHITECTURE-001

Parent Documents:
- EKB-P10-PERMISSION-AWARE-UI-ARCHITECTURE-001
- EKB-P9-APPROVAL-API-ARCHITECTURE-001
- EKB-P7-WORKFLOW-APPROVAL-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: UX Architect / Frontend Architect / Governance Architect / Product Architect

Classification: Approval Experience Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of approval UI.

This document explains how approval requests, reviewed snapshots, decision options, invalidation states, and workflow or communication context should be presented so users can make informed and accountable decisions.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Approval UI must make exact reviewed context visible. Users must understand what they are approving, what risk or side effect it carries, and whether the approval is still valid before they act.

---

# 3. Scope

This document covers:
- approval review surface direction
- workflow and communication approval differences
- invalidation and failure visibility
- future expansion direction

---

# 4. Non-Scope

This document does not define detailed interaction code or visual layout specifics.

Implementation comes later only after explicit approval.

---

# 5. Review Surface Direction

Approval UI should support:
- clear request context
- exact reviewed snapshot visibility
- visible implications of approval or denial
- indication when a request is stale, invalidated, or already resolved

Approval decisions should feel governed and accountable, not like generic toggle actions.

---

# 6. Workflow And Communication Relationship

Approval UX must distinguish:
- workflow activation approval
- workflow runtime approval
- communication send approval
- future provider-sensitive operational approval

Different approval types may share visual patterns, but they must not hide the different lifecycle and risk semantics.

---

# 7. Future Expansion

This architecture should support:
- multi-step approvals
- richer policy disclosures
- enterprise review chains

Future expansion must preserve exact reviewed-snapshot clarity.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Approval UI must show exact review context, risk, and validity state clearly enough that users can make accountable decisions without guessing what action or workflow snapshot they are approving.

---

END OF DOCUMENT

Document Reference:
EKB-P10-APPROVAL-UI-ARCHITECTURE-001
