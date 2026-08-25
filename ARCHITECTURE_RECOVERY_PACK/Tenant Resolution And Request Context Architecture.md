# 9.6 — TENANT RESOLUTION AND REQUEST CONTEXT ARCHITECTURE

Document ID: EKB-P9-TENANT-RESOLUTION-REQUEST-CONTEXT-ARCHITECTURE-001

Parent Documents:
- EKB-P9-AUTHENTICATION-MIDDLEWARE-ARCHITECTURE-001
- EKB-P9-AUTHORIZATION-POLICY-ENFORCEMENT-ARCHITECTURE-001
- EKB-P8-TENANT-BUSINESS-WORKSPACE-DATA-MODEL-001

Version: 1.0

Status: Draft For Review

Decision Owner: Backend Architect / Security Architect / API Architect / Data Architect

Classification: Backend Context Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of tenant resolution and request context handling.

This document explains how backend services should resolve the active business workspace, membership context, workflow context, and integration context for a request so that tenant scoping and authorization remain structurally consistent.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Every meaningful request must operate inside explicit request context. If tenant or workspace resolution is ambiguous, the platform must fail safely rather than guessing and risking cross-tenant or mis-scoped behavior.

---

# 3. Scope

This document covers:
- request-context composition
- tenant-resolution direction
- relationships to modules, workflows, integrations, and AI
- failure and future expansion behavior

---

# 4. Non-Scope

This document does not define header names, routing middleware code, or framework-specific request objects.

Implementation comes later only after explicit approval.

---

# 5. Request Context Direction

Request context should be able to represent:
- authenticated identity
- active workspace or tenant context
- membership and role context
- module or domain intent
- workflow or approval context where relevant
- provider-connection context where relevant

This context is necessary because policy and response semantics depend on more than identity alone.

---

# 6. Tenant Resolution Relationship

Tenant resolution must be safe for:
- ordinary module requests
- workflow-related operations
- communication-send operations
- provider-backed actions
- AI and RAG requests

The architecture must avoid designs where the active tenant is inferred implicitly from fragile client assumptions or mutable UI state alone.

---

# 7. Failure And Future Expansion

The platform must handle:
- missing workspace context
- invalid workspace selection
- stale membership context
- provider connection mismatch with tenant context

Future expansion should support:
- richer enterprise context models
- administrative override models under separate review

Future growth must preserve explicit context resolution.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Tenant and request context must be resolved explicitly and safely for every governed action so that module, workflow, provider, and AI operations cannot drift across workspace boundaries or stale assumptions.

---

END OF DOCUMENT

Document Reference:
EKB-P9-TENANT-RESOLUTION-REQUEST-CONTEXT-ARCHITECTURE-001
