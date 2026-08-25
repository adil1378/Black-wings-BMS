# 6.1 — INTEGRATION HUB ARCHITECTURE

Document ID: EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-OVERVIEW-001
- EKB-P2-ADR-018-INTEGRATION-ARCHITECTURE
- EKB-P3-MODULE-BOUNDARY-ARCHITECTURE-001
- EKB-P3-EVENT-INTERNAL-COMMUNICATION-001
- EKB-P3-AUDIT-APPROVAL-GOVERNANCE-001
- EKB-P4-AI-ARCHITECTURE-OVERVIEW-001
- EKB-P5-BUSINESS-MODULES-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / Integration Architect / Backend Architect / Security Architect / AI Architect

Classification: Shared Platform Architecture / Integration Hub Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of the Integration Hub as the central connectivity and provider-governance layer of the AI Business Operating System.

This document explains how the Integration Hub mediates provider definitions, tenant connections, secret references, inbound events, outbound actions, sync orchestration, workflow participation, and AI exposure.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

All external provider interactions must pass through the Integration Hub so that connectivity, permissions, secrets, auditability, failure handling, and approval rules remain consistent across the platform.

---

# 3. Scope

This document covers:
- the role and responsibilities of the Integration Hub
- its boundaries with business modules and shared services
- the capability surfaces it governs
- its relationship to communication, workflows, AI, and audit
- safety and future expansion rules

---

# 4. Non-Scope

This document does not define provider-specific connectors, transport libraries, exact webhook schemas, or deployment mechanics.

This document does not replace provider-specific documents later in Part 6.

Implementation comes later only after explicit approval.

---

# 5. Integration Hub Responsibility

The Integration Hub is responsible for the shared integration control plane of the platform.

Its responsibilities include:
- maintaining provider metadata and capability definitions
- governing tenant provider connections
- managing secret-reference relationships
- receiving and routing inbound provider events
- mediating provider-backed actions from modules, workflows, and AI tools
- coordinating sync and background execution patterns
- enforcing common security and audit rules across provider interactions

The Integration Hub is not responsible for owning all business outcomes produced by providers. Business modules remain owners of their domain-specific state.

---

# 6. Boundary With Business Modules

Business modules may request provider-backed behavior, but they must do so through explicit contracts with the Integration Hub.

The intended separation is:
- business modules own domain meaning
- Integration Hub owns provider connectivity and provider mediation
- audit services own durable activity traceability
- approval services own approval lifecycle decisions
- workflow systems own durable automation execution

This separation prevents provider concerns from being copied inconsistently into multiple modules.

---

# 7. Capability Surfaces Governed By The Hub

The Integration Hub should govern provider interactions across multiple surfaces:
- connection setup and teardown
- scope review and permission enforcement
- token and secret reference management
- webhook reception and verification
- event normalization and internal event emission
- sync and refresh operations
- outbound provider action execution
- AI tool exposure of provider capabilities
- workflow-triggered provider actions

The hub must expose clear capability classes so that downstream modules know what is allowed, what is approval-bound, and what is prohibited.

---

# 8. Tenant Isolation And Authorization Rules

The Integration Hub is a high-risk shared capability because it can touch external systems on behalf of tenants.

It must enforce:
- provider connection ownership per business workspace
- backend authorization for all connection and action requests
- prevention of cross-tenant connection reuse
- tenant-safe event routing from provider activity
- tenant-aware operator visibility for failures and approvals

The hub must fail closed when tenant identity or provider ownership is uncertain.

---

# 9. Communication Relationship

Communication providers are a special subset of integrations because external sends may affect customers, legal exposure, and trust.

The Integration Hub must support communication modules by:
- exposing provider-backed send capabilities without bypassing message lifecycle controls
- ensuring provider-confirmed sent status remains separate from draft or send request state
- preserving provider identifiers and delivery outcomes in a governed way
- preventing raw provider send shortcuts from the UI, workflows, or AI

Communication safety must remain stronger than ordinary sync convenience.

---

# 10. Workflow Relationship

The Integration Hub must support workflow-safe provider participation.

That requires:
- explicit registration of provider-triggered events
- explicit registration of workflow-callable provider actions
- idempotency and retry-aware coordination
- approval hooks for risky external actions
- clear separation between workflow intent and provider-confirmed completion

The hub must never assume that workflow invocation itself is sufficient authorization for external side effects.

---

# 11. AI Relationship

The Integration Hub is a major control point for AI-exposed external capabilities.

Its architecture must ensure:
- provider-backed AI tools are centrally governed
- AI can only use approved provider capabilities
- secrets never enter prompt, memory, audit, or notification surfaces
- approval-required provider actions remain approval-required even when AI initiates them
- AI cannot create or alter provider connections without backend-authorized flows

The Integration Hub protects the platform from AI-driven integration sprawl.

---

# 12. Audit And Notification Relationship

The Integration Hub should create strong governance visibility.

Important auditable actions include:
- provider registration changes
- connection creation, update, refresh, disconnect, and revocation
- scope changes
- provider-backed action requests
- webhook verification failures
- sync failures and recovery actions

Important notification cases include:
- expiring or invalid credentials
- approval requests
- repeated webhook failures
- provider health incidents
- high-impact sync or send failures

All audit and notification behavior must remain secret-safe.

---

# 13. Failure Behavior

The Integration Hub must assume:
- provider APIs are inconsistent
- webhooks may be duplicated, delayed, or malformed
- credentials may expire or be revoked unexpectedly
- sync processes may partially complete
- provider-backed actions may return uncertain state

The hub must handle these safely by:
- preserving pending and failure states durably
- separating requested actions from confirmed outcomes
- surfacing retry and review paths
- avoiding silent success assumptions
- routing high-risk unresolved states to operators or approvers where needed

---

# 14. Future Expansion

The Integration Hub should be ready for:
- broader provider catalogs
- per-tenant policy customization
- provider marketplace patterns
- enterprise compliance overlays
- partner integration onboarding standards
- future event-bus and agent-aware integrations

Future expansion must preserve central governance rather than distributing provider logic across business modules.

---

# 15. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

The Integration Hub must remain the mandatory control plane for all external provider interactions so that secrets, permissions, approvals, auditability, workflow participation, and AI exposure are governed consistently across the platform.

---

END OF DOCUMENT

Document Reference:
EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
