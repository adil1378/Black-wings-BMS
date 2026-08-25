# 9.1 — REST API DESIGN PRINCIPLES

Document ID: EKB-P9-REST-API-DESIGN-PRINCIPLES-001

Parent Documents:
- EKB-P9-API-ARCHITECTURE-OVERVIEW-001
- EKB-P2-ADR-027-API-STYLE
- EKB-P8-DATA-DATABASE-STORAGE-SCHEMA-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: API Architect / Backend Architect / Product Architect / Security Architect

Classification: API Design Standard

Priority: High

---

# 1. Purpose

This document defines the architecture principles for REST API design in the platform.

This document explains how resource and action contracts should be structured so that lifecycle-sensitive domains, workflow operations, provider-backed actions, and approval-governed behavior remain explicit and understandable.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

REST contracts should expose stable, explainable resource and action semantics. They must not hide lifecycle complexity behind misleading route names or oversimplified mutable resource models.

---

# 3. Scope

This document covers:
- REST design direction
- action-versus-resource distinction
- lifecycle and state semantics
- security and future expansion considerations

---

# 4. Non-Scope

This document does not define final endpoint lists or naming dictionaries.

Implementation comes later only after explicit approval.

---

# 5. Resource Versus Action Direction

The architecture should distinguish:
- resource-oriented endpoints for durable entities
- action-oriented endpoints for governed transitions or requests

This distinction is especially important for:
- workflow activation
- communication send requests
- approval decisions
- provider-backed action requests

Forcing all high-governance operations into generic CRUD patterns can make semantics unsafe and misleading.

---

# 6. Lifecycle-Sensitive Contract Direction

REST contracts must preserve states such as:
- draft versus active
- pending versus confirmed
- approval-requested versus approved
- uncertain versus failed versus completed

The API should expose these distinctions clearly so clients and operators do not infer unsafe shortcuts.

---

# 7. Tenant And Authorization Relationship

REST design must assume:
- resources are tenant-scoped where required
- action eligibility depends on backend authorization
- the same resource may have different allowable actions for different actors

Resource visibility and action permissibility must not be conflated.

---

# 8. Workflow, Integration, And AI Relationship

REST contract design must preserve:
- workflow action semantics
- communication lifecycle safety
- provider uncertainty representation
- AI request versus tool-result distinction

The route style should reflect governance meaning rather than hide it.

---

# 9. Future Expansion

This architecture should support:
- future public APIs under separate review
- partner integration surfaces
- consistent client SDK generation later

Future expansion must preserve semantic clarity and policy fidelity.

---

# 10. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

REST API design must expose durable resources and governed actions in a way that preserves workflow, approval, provider, and communication lifecycle meaning rather than collapsing them into misleading generic CRUD behavior.

---

END OF DOCUMENT

Document Reference:
EKB-P9-REST-API-DESIGN-PRINCIPLES-001
