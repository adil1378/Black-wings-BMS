# 5.0 — BUSINESS MODULES ARCHITECTURE OVERVIEW

Document ID: EKB-P5-BUSINESS-MODULES-ARCHITECTURE-OVERVIEW-001

Parent Documents:
- EKB-P5-BUSINESS-MODULES-ARCHITECTURE-INDEX-001
- EKB-P3-MODULE-BOUNDARY-ARCHITECTURE-001
- EKB-P3-API-BOUNDARY-ARCHITECTURE-001
- EKB-P3-EVENT-INTERNAL-COMMUNICATION-001
- EKB-P3-AUDIT-APPROVAL-GOVERNANCE-001
- EKB-P3-NOTIFICATION-ARCHITECTURE-001
- EKB-P3-BACKGROUND-JOB-RELATIONSHIP-001
- EKB-P3-AI-SYSTEM-INTEGRATION-001
- EKB-P3-RAG-KNOWLEDGE-INTEGRATION-001
- EKB-P3-MEMORY-INTEGRATION-FOUNDATION-001
- EKB-P4-AI-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Module Architect / AI Architect / Security Architect / Data Architect

Classification: Business Module Architecture / Platform Capability Architecture

Priority: Critical

---

# 1. Purpose

This document defines the high-level architecture of the business modules layer for the AI Business Operating System.

This document explains how the major business modules fit together, how they depend on shared platform services, and how they expose governed capabilities to users, automation, integrations, and AI.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Business modules are governed capability boundaries, not disconnected feature pages. Each module must own its business responsibilities clearly while participating in a shared system of permissions, events, audit, approvals, notifications, AI, RAG, and integrations.

---

# 3. Scope

This document covers:
- the role of the business module layer in the total architecture
- the module categories included in Part 5
- common responsibilities shared across modules
- shared dependency and interaction patterns
- governance and safety rules that apply across modules
- the relationship between modules and AI, RAG, workflows, integrations, audit, and notifications
- future expansion direction for the module layer

---

# 4. Non-Scope

This document does not define final schemas, API payloads, frontend component trees, service classes, event payload definitions, or queue implementations.

This document does not replace individual module architecture documents.

Implementation comes later only after explicit approval.

---

# 5. Role Of The Business Module Layer

The business module layer is the operating surface of the platform.

It is where tenant-scoped business work becomes visible and actionable through structured module capabilities.

This layer must translate foundational architecture into business-facing capabilities such as:
- customer management
- financial tracking
- document management
- communication workflows
- analytics and reporting
- AI-assisted operating workflows
- approvals and governance operations
- knowledge retrieval and search
- subscription and billing management

The module layer depends on the platform foundation, but it must still define its own business contracts rather than acting as a loose collection of screens and endpoints.

---

# 6. Module Taxonomy

The module layer contains four broad module categories.

## 6.1 Core Business Work Modules

These modules manage direct business operations:
- AI Workspace
- CRM
- Finance
- Documents
- Communication Hub
- Automation
- Analytics
- Brand Studio
- Dashboard / Business Home

## 6.2 Platform Coordination Modules

These modules connect the platform to external and internal execution surfaces:
- Integrations
- Search And Knowledge

## 6.3 Governance And Control Modules

These modules enforce reviewability, safety, and accountability:
- Notifications
- Approvals
- Audit Logs
- Team And Permissions
- Settings And Admin

## 6.4 Commercial Control Modules

These modules govern commercial platform access and monetization:
- Billing And Subscription

Each category has a different risk profile, but every category must still follow the same tenant, authorization, audit, and AI safety rules.

---

# 7. Common Module Responsibilities

Regardless of function, each module must define:
- its owned business concepts
- its user-facing responsibilities
- its backend authority boundaries
- its permission model
- its input and output relationships with other modules
- its events and event subscriptions where applicable
- its audit obligations
- its notification obligations
- its AI assistant exposure rules
- its workflow participation rules
- its integration touchpoints

A module is incomplete architecturally if any of these responsibilities remain implicit where they materially affect system behavior.

---

# 8. Shared Dependency Model

All business modules depend on common platform capabilities.

The shared dependency model includes:
- identity from Supabase Auth
- business access through membership, role, and permission logic
- durable data storage in PostgreSQL
- files through governed storage metadata
- event-aware coordination
- durable audit and approval services
- targeted notification services
- background job execution for asynchronous work
- AI orchestration for governed intelligence features
- RAG and memory services for knowledge-enabled assistance
- integration services for external provider interactions

Modules may depend on shared services, but they must not duplicate those services privately in ways that break governance consistency.

---

# 9. Data And Permission Boundary Direction

Every module must obey the business workspace boundary as the primary tenant boundary.

Module architecture must assume:
- users are identified by auth but authorized by backend business logic
- cross-tenant reads and writes are forbidden
- module records are tenant-scoped where required
- module data ownership must be explicit
- shared entities must have clearly defined ownership and reference rules
- module permissions must not be inferred only from UI visibility

The module layer must remain consistent with future Part 8 data architecture so that module boundaries and data boundaries reinforce each other rather than conflict.

---

# 10. AI Relationship Across Modules

AI is a governed cross-module capability, not an unrestricted actor.

Within the module layer:
- AI Workspace is the primary interactive AI surface
- other modules may expose focused AI assistance relevant to their domain
- AI tool usage must pass through the central Tool Registry model
- AI cannot read or act across module boundaries without validated business context and permission checks
- AI-generated drafts must remain reviewable
- AI-generated automation or high-risk actions must remain approval-aware

Modules must define what AI may assist with, what AI may prepare, what AI may not do directly, and what always requires human confirmation.

---

# 11. RAG And Search Relationship

Search And Knowledge is not just a standalone module. It is a cross-cutting capability that informs multiple modules.

The module layer must assume:
- documents, records, and approved knowledge sources may become searchable assets
- permission inheritance must follow business and document rules
- citations and provenance matter for AI-assisted answers
- embeddings and retrieval cannot bypass module permissions
- each module must define which records are searchable, referenceable, or excluded

Modules with heavy knowledge interaction include AI Workspace, Documents, CRM, Communication Hub, and Analytics.

---

# 12. Workflow And Automation Relationship

Automation is both a standalone module and a cross-module coordination mechanism.

The module layer must support:
- module events that can trigger workflows
- module actions that can be invoked by approved workflows
- simulation and approval boundaries for risky automations
- durable workflow state and audit traceability
- module-specific safeguards against unsafe automation

No module may assume that an automation trigger itself authorizes an action. Backend policy remains authoritative.

---

# 13. Integration Relationship

External provider interaction must be mediated through the Integration Hub architecture.

The module layer must assume:
- provider credentials are never normal module data
- external sends, syncs, imports, and exports must follow explicit contracts
- communication providers require message lifecycle control
- payment providers require backend/provider truth verification
- imported external data must still become tenant-scoped platform data before operational use

Modules such as Communication Hub, Integrations, Billing And Subscription, Documents, CRM, and Automation have especially important integration relationships.

---

# 14. Audit, Approval, And Notification Relationship

Every module must declare its relationship to governance services.

At a minimum:
- important state changes must be auditable
- high-risk actions must be approval-aware where required
- user-visible state changes and operational exceptions may create notifications
- secrets and sensitive payloads must not leak into audit or notification channels

Governance modules are not optional add-ons. They are structural requirements across the module layer.

---

# 15. Failure Behavior And Safe Degradation

The module layer must fail in a controlled manner.

The architecture direction is:
- authorization uncertainty must fail closed
- provider uncertainty must not be reported as completed business success
- missing AI context must reduce assistant capability rather than widen access
- failed background execution must remain observable and retry-governed
- notification failure must not silently erase durable business truth
- partial workflow completion must remain visible

Each module document must define its own important failure cases and its safe degradation expectations.

---

# 16. Future Expansion Direction

The module layer must be ready for:
- deeper module specialization
- future enterprise controls
- marketplace-style extension patterns
- richer AI assistants per module
- multilingual operational behavior
- mobile-ready consumption of module capabilities

Future expansion is allowed only if it preserves module ownership clarity, tenant safety, and governance consistency.

---

# 17. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

The business module layer must operate as a governed system of explicit capability boundaries, with every module connected to shared platform authority, not as an unstructured collection of features.

---

END OF DOCUMENT

Document Reference:
EKB-P5-BUSINESS-MODULES-ARCHITECTURE-OVERVIEW-001
