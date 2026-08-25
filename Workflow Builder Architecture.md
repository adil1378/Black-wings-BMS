# 7.2 — WORKFLOW BUILDER ARCHITECTURE

Document ID: EKB-P7-WORKFLOW-BUILDER-ARCHITECTURE-001

Parent Documents:
- EKB-P7-AUTOMATION-PLATFORM-ARCHITECTURE-INDEX-001
- EKB-P7-AUTOMATION-PLATFORM-ARCHITECTURE-OVERVIEW-001
- EKB-P7-WORKFLOW-ENGINE-ARCHITECTURE-001
- EKB-P4-AI-ARCHITECTURE-OVERVIEW-001
- EKB-P5-MODULE-CONTRACT-STANDARD-001

Version: 1.0

Status: Draft For Review

Decision Owner: Automation Architect / Frontend Architect / Product Architect / Security Architect / AI Architect

Classification: Workflow Authoring Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of the workflow builder.

This document explains how users and AI-assisted flows may create, edit, validate, and review workflow drafts without directly activating unsafe automation or bypassing governance rules.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

The workflow builder is an authoring surface, not an execution authority. Everything produced inside the builder is a draft until it passes validation, governance checks, and activation rules.

---

# 3. Scope

This document covers:
- builder responsibilities
- authoring boundaries
- AI-assisted drafting relationship
- validation and approval relationship
- tenant and permission rules
- failure and future expansion direction

---

# 4. Non-Scope

This document does not define builder UI implementation, drag-and-drop behavior, or frontend component structure.

Implementation comes later only after explicit approval.

---

# 5. Builder Responsibilities

The workflow builder is responsible for:
- allowing the creation of workflow drafts
- exposing registered trigger, condition, and action building blocks
- showing governance-relevant configuration choices
- preserving draft versions and changes for review
- supporting validation and simulation before activation

The builder is not responsible for runtime execution, runtime authorization, or direct provider or module action execution.

---

# 6. Authoring Boundaries

The builder must only allow authoring from approved automation primitives.

That means:
- triggers must come from registered trigger types
- actions must come from registered module or provider-backed actions
- conditions must use approved evaluation models
- approval-relevant actions must remain visibly marked
- integration-backed actions must preserve Part 6 constraints

The builder must not allow arbitrary executable logic that bypasses architecture rules.

---

# 7. Tenant Isolation And Permission Rules

Workflow drafts are tenant-scoped architecture artifacts.

The builder must preserve:
- tenant ownership of draft workflows
- role-based permissions for create, edit, review, duplicate, and archive actions
- protection against cross-tenant viewing or editing
- backend validation of draft mutations where policy requires

The builder UI may present authoring controls, but backend authorization remains authoritative.

---

# 8. AI Relationship

The builder may support AI-assisted workflow drafting.

AI may help by:
- proposing workflow structures
- mapping user intent to registered automation primitives
- explaining trigger and action relationships
- identifying missing approvals or risky patterns

AI must not:
- directly activate workflows
- invent unregistered actions
- silently remove safety constraints
- bypass provider or communication rules

AI-assisted output remains a draft subject to human review.

---

# 9. Validation And Approval Relationship

The builder should expose workflow safety before activation by surfacing:
- validation errors
- missing permissions
- approval requirements
- integration risks
- communication-send safety implications
- provider dependency requirements

The builder is the earliest review surface for governance, but it does not finalize governance decisions by itself.

---

# 10. Audit And Notification Relationship

Important builder actions may be auditable:
- draft created
- draft updated
- draft duplicated
- activation requested
- high-risk configuration introduced

Notifications may be relevant for:
- review requested
- approval needed for activation
- validation failures blocking activation

Builder-related visibility must remain useful without overwhelming routine drafting work.

---

# 11. Failure Behavior

Important builder failure cases include:
- stale draft editing conflicts
- removed actions or triggers breaking a draft
- AI-generated draft using disallowed patterns
- permission changes invalidating edit capability
- integration dependency becoming unavailable during drafting

The system must preserve durable draft safety and clear review signals rather than allowing half-valid automation to appear activation-ready.

---

# 12. Future Expansion

This architecture should support:
- template-driven authoring
- domain-specific builders
- richer AI drafting support
- enterprise workflow review patterns

Future expansion must preserve the builder as a governed authoring surface rather than an uncontrolled automation sandbox.

---

# 13. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

The workflow builder must create only reviewable draft automation from approved primitives and must never bypass validation, approval, or activation governance.

---

END OF DOCUMENT

Document Reference:
EKB-P7-WORKFLOW-BUILDER-ARCHITECTURE-001
