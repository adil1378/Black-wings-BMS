# 7.22 — WORKFLOW TEMPLATE ARCHITECTURE

Document ID: EKB-P7-WORKFLOW-TEMPLATE-ARCHITECTURE-001

Parent Documents:
- EKB-P7-WORKFLOW-BUILDER-ARCHITECTURE-001
- EKB-P7-WORKFLOW-VERSIONING-ARCHITECTURE-001
- EKB-P7-WORKFLOW-VALIDATION-SIMULATION-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / Automation Architect / Security Architect / AI Architect

Classification: Workflow Authoring Architecture / Template Architecture

Priority: High

---

# 1. Purpose

This document defines the architecture for workflow templates.

This document explains how reusable workflow patterns may be offered to tenants and users without weakening validation, approval, tenant policy, module ownership, or integration safety.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Templates are starting points, not trusted live automation. A template may accelerate authoring, but it must still be instantiated, reviewed, validated, and approved as a tenant-owned workflow before activation.

---

# 3. Scope

This document covers:
- template role and boundaries
- relationships to builder, validation, versioning, AI, and governance
- future expansion direction

---

# 4. Non-Scope

This document does not define template library UI, marketplace design, or packaging implementation.

Implementation comes later only after explicit approval.

---

# 5. Template Role

Workflow templates may provide:
- common operational patterns
- module-specific automation starters
- integration-assisted workflow examples
- policy-aware draft scaffolding

Templates are useful for standardization, but they must not be mistaken for universally safe automation.

---

# 6. Tenant And Governance Relationship

When a template is used:
- the resulting workflow becomes tenant-owned
- tenant policy and permissions apply
- provider and communication safety rules must be reevaluated
- approval requirements must be reevaluated

The platform must not assume a template validated in one context is safe in every tenant context.

---

# 7. AI Relationship

AI may recommend templates or adapt templates, but:
- AI must not silently activate a template-derived workflow
- template adaptation must remain explicit and reviewable
- integration and communication safety rules must still be preserved

Templates do not reduce governance requirements for AI-assisted automation.

---

# 8. Validation And Versioning Relationship

Template-derived workflows must still go through:
- validation
- simulation
- version creation
- approval where required
- activation review

Template provenance may be useful for auditability, but it does not change runtime governance.

---

# 9. Future Expansion

This architecture should support:
- curated template libraries
- industry-specific templates
- enterprise internal templates
- future marketplace patterns

Future expansion must preserve tenant-specific validation and approval.

---

# 10. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Workflow templates may accelerate authoring but must never bypass tenant-specific validation, approval, versioning, and activation governance.

---

END OF DOCUMENT

Document Reference:
EKB-P7-WORKFLOW-TEMPLATE-ARCHITECTURE-001
