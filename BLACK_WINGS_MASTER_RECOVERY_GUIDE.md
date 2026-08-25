# BLACK WINGS MASTER RECOVERY GUIDE

Project: AI Business Operating System / Black Wings

Status: Architecture Documentation Preserved

Purpose:
This file is the single recovery guide for restoring project context after reinstalling Codex or reopening the project later.

This guide records:
- project identity
- implementation gate
- architecture completion state
- exact document structure from Part 1 through Part 12
- where the saved documents already exist in this folder
- how to resume safely

This guide is architecture and recovery guidance only.

No implementation is authorized from this file alone.

---

# 1. Implementation Gate

Implementation remains locked until the project owner explicitly says:

"Start implementation"

Until that exact phrase is given:
- do not implement code
- do not create frontend files
- do not create backend files
- do not create SQL
- do not create migrations
- do not create API endpoints
- do not create UI components
- do not modify repository implementation code

---

# 2. Project Identity

Project Name:
AI Business Operating System / Black Wings

Product Type:
AI-native Business Operating System for startups, small businesses, teams, freelancers, service companies, and future enterprise use.

This product is not:
- a simple chatbot
- a simple CRM
- a simple dashboard
- a simple automation clone
- a simple document manager

This product is:
- a multi-module AI business workspace
- a permission-aware AI assistant
- a business knowledge / RAG platform
- a workflow automation platform
- a communication / integration hub
- a modular SaaS operating system
- a future agent-ready business platform

---

# 3. Accepted Technology Stack

Frontend:
- Next.js
- TypeScript
- Tailwind CSS
- Shadcn/UI
- Zustand
- Recharts
- Framer Motion
- Selective Three.js / React Three Fiber for premium UI only

Backend:
- FastAPI
- Python
- REST-first APIs
- OpenAPI documentation

Database / Auth / Storage:
- Supabase PostgreSQL
- Supabase Auth
- Supabase Storage
- pgvector

Queue / Cache / Background:
- Redis
- Celery

AI:
- GPT-5.4 through hosted provider
- Custom AI Orchestrator
- LangGraph where useful
- Central AI Tool Registry
- Enterprise Business RAG++
- Enterprise Multi-Layer Memory

Integrations:
- Razorpay Phase 1
- Stripe Phase 2
- Gmail future
- WhatsApp Business future
- Google Drive future

Deployment:
- AWS
- Docker
- Nginx
- GitHub Actions CI/CD

Mobile:
- Responsive web first
- React Native Phase 2

---

# 4. Non-Negotiable Architecture Rules

1. AI is not a superuser.
2. Frontend is not authority.
3. Supabase Auth identifies users.
4. Backend authorizes business actions.
5. Business workspace is the primary tenant boundary.
6. Every business record must be tenant-scoped where required.
7. Cross-tenant data access is forbidden.
8. Module ownership must be explicit.
9. Database schema must not become a permission bypass.
10. Row Level Security must be designed carefully.
11. RAG chunks inherit document/business permissions.
12. Embeddings must not bypass permissions.
13. AI memory must be scoped, reviewable, correctable, and deletable.
14. Workflow state must be durable.
15. Redis is not durable truth.
16. Background jobs are not source of truth.
17. Audit records must be durable and secret-safe.
18. Notifications must be targeted and permission-aware.
19. Integration credentials must not be exposed.
20. Provider tokens must not be stored in normal module tables.
21. Secrets must not appear in logs, audit, memory, RAG, workflow definitions, workflow runs, or frontend payloads.
22. Payment truth must be backend/provider verified.
23. External communication must follow draft -> send request -> approval where needed -> provider-confirmed sent.
24. High-risk actions require approval.
25. Approval binds to exact snapshot.
26. AI-generated workflows remain drafts.
27. AI cannot silently activate workflows.
28. AI cannot execute unsafe actions directly.
29. Future agents are not superusers.
30. Implementation remains locked until explicit owner approval.

---

# 5. Current Architecture State

Architecture parts completed and preserved in this folder:
- Part 1 — Constitution & Vision
- Part 2 — Architecture Decisions / ADRs
- Part 3 — Core System Architecture
- Part 4 — AI Architecture
- Part 5 — Business Modules Architecture
- Part 6 — Communication & Integrations Architecture
- Part 7 — Automation Platform Architecture
- Part 8 — Data, Database, Storage & Schema Architecture
- Part 9 — API, Backend Service & Contract Architecture
- Part 10 — Frontend, UI/UX & Client Architecture
- Part 11 — Security, Privacy, Governance & Compliance Architecture
- Part 12 — Deployment, DevOps, Testing, Observability & Release Architecture

Architecture generation status:
- Parts 1 to 4 are preserved primarily as existing PDF documents in this folder.
- Parts 5 to 12 are preserved as markdown documents in this folder.
- Part completion summaries and Codex review prompts are also preserved for every generated later part.
- Final architecture review prompt before implementation is preserved.

Implementation status:
- not started
- still locked

---

# 6. Folder Preservation Summary

This folder already contains:
- early architecture PDFs from Parts 1 to 4 and ADR work
- the generated markdown architecture set for Parts 5 to 12
- the part completion summaries
- the review prompts between parts
- the final architecture review prompt before implementation

Nothing needs to be downloaded from Codex to resume architecture context.

This workspace folder is the recovery source of truth.

---

# 7. Part 1 Document Set

Saved files in this folder:
- `1.0.pdf`
- `1.1.pdf`
- `1.2.pdf`
- `1.3.pdf`
- `1.4.pdf`
- `1.5.pdf`
- `1.6.pdf`
- `1.7.pdf`
- `1.8.pdf`
- `1.9.pdf`
- `1.10.pdf`
- `1.11.pdf`
- `1.12.pdf`
- `1.13.pdf`
- `1.14.pdf`
- `1.15.pdf`
- `1.16.pdf`
- `1.17.pdf`
- `1.18.pdf`
- `1.19.pdf`

Part 1 coverage:
- Introduction
- Vision
- Mission
- Product Philosophy
- Core Values
- Architecture Constitution
- User Philosophy
- AI Philosophy
- Knowledge Philosophy
- Security Philosophy
- Scalability Philosophy
- Integration Philosophy
- Automation Philosophy
- Multilingual Philosophy
- Governance Model
- Non-Negotiable Rules
- Success Metrics
- Risk Principles
- Future Evolution Principles
- Architecture Review Process

---

# 8. Part 2 Document Set

Saved files in this folder:
- `2.0.pdf`
- `2.1.pdf`
- `2.2.pdf`
- `ADR 004 — DATABASE DECISION.pdf`
- `ADR 005 — Authentication Decision.pdf`
- `ADR 006 — File Storage Decision.pdf`
- `ADR 007 — VECTOR SEARCH DECISION.pdf`
- `ADR 008 — CACHE AND QUEUE DECISION.pdf`
- `ADR 010 — PRIMARY AI MODEL DECISION.pdf`
- `ADR 011 — AI Orchestrator Decision.pdf`
- `ADR 014 — MEMORY ARCHITECTURE DIRECTION.pdf`
- `ADR 015 — MODULE ARCHITECTURE DECISION.pdf`
- `ADR 016 — Event Bus Decision.pdf`
- `ADR 017 — Automation Architecture Decision.pdf`
- `ADR 018 — INTEGRATION ARCHITECTURE DECISION.pdf`
- `ADR 019 — Multilingual Architecture Direction.pdf`
- `ADR 020 — Frontend State Management Decision.pdf`
- `ADR 022 — 3D AND ANIMATION DECISION.pdf`
- `ADR 023 — PAYMENTS DECISION.pdf`
- `ADR 024 — Deployment Decision.pdf`
- `ADR 025 — CI-CD Decision.pdf`
- `ADR 027 — API STYLE DECISION.pdf`
- `ADR 028 — DEVELOPMENT METHOD DECISION.pdf`
- `AI Tool Registry Decision.pdf`
- `RAG Architecture Direction.pdf`
- `Mobile Strategy Decision.pdf`

Part 2 coverage includes accepted decisions for:
- frontend
- backend
- database
- auth
- storage
- vector search
- cache and queue
- background jobs
- AI model
- AI orchestrator
- Tool Registry
- RAG
- memory
- modules
- events
- automation
- integrations
- multilingual support
- state management
- charts
- motion and 3D
- payments
- deployment
- CI/CD
- mobile strategy
- API style
- development method

---

# 9. Part 3 Document Set

Saved files in this folder:
- `Core System Architecture Index.pdf`
- `Core System Architecture Overview.pdf`
- `Platform Layer Architecture.pdf`
- `Tenant and Business Workspace Architecture.pdf`
- `User Membership Role and Permission Architecture.pdf`
- `Frontend Core Architecture.pdf`
- `Backend Core Architecture.pdf`
- `Database Ownership Architecture.pdf`
- `Shared Platform Services Architecture.pdf`
- `Module Boundary Architecture.pdf`
- `API Boundary Architecture.pdf`
- `Event and Internal Communication Architecture.pdf`
- `Audit, Approval, and Governance Architecture.pdf`
- `Notification Architecture Foundation.pdf`
- `Background Job Relationship Architecture.pdf`
- `AI System Integration Architecture.pdf`
- `RAG and Knowledge Integration Foundation.pdf`
- `Memory Integration Foundation.pdf`

Part 3 coverage:
- platform structure
- tenant model
- roles and permissions
- frontend/backend foundations
- database ownership
- shared services
- module and API boundaries
- events
- approvals
- audit
- notifications
- background jobs
- AI / RAG / memory integration foundations

---

# 10. Part 4 Document Set

Saved files in this folder:
- `AI Architecture Index.pdf`
- `AI Architecture Overview.pdf`
- `AI Orchestrator Architecture.pdf`
- `Model Provider Abstraction Architecture.pdf`
- `Prompt Management Architecture.pdf`
- `Business Context Builder Architecture.pdf`
- `AI System Integration Architecture.pdf`
- `RAG and Knowledge Integration Foundation.pdf`
- `Memory Integration Foundation.pdf`
- `AI Architecture Document Set.pdf`

Part 4 coverage:
- AI orchestrator
- model abstraction
- prompt management
- business context builder
- retrieval / RAG
- memory
- tool behavior
- approvals
- audit
- multilingual AI
- AI workflow drafting
- future agents

Note:
Some Part 4 concepts are also represented across the broader existing PDF set in this folder.

---

# 11. Part 5 Document Set

Saved markdown files in this folder:
- `Business Modules Architecture Index.md`
- `Business Modules Architecture Overview.md`
- `Module Contract Standard.md`
- `AI Workspace Module Architecture.md`
- `CRM Module Architecture.md`
- `Finance Module Architecture.md`
- `Documents Module Architecture.md`
- `Communication Hub Module Architecture.md`
- `Automation Module Architecture.md`
- `Analytics Module Architecture.md`
- `Brand Studio Module Architecture.md`
- `Integrations Module Architecture.md`
- `Notifications Module Architecture.md`
- `Approvals Module Architecture.md`
- `Audit Logs Module Architecture.md`
- `Settings And Admin Module Architecture.md`
- `Team And Permissions Module Architecture.md`
- `Billing And Subscription Module Architecture.md`
- `Search And Knowledge Module Architecture.md`
- `Dashboard Business Home Module Architecture.md`
- `Module Event Map.md`
- `Module Permission Matrix.md`
- `Module AI Tool Catalog.md`
- `Module Implementation Phasing.md`
- `Part 5 Completion Summary.md`
- `Codex Review Prompt — After Completing Part 5 Before Starting Part 6.md`

---

# 12. Part 6 Document Set

Saved markdown files in this folder:
- `Communication & Integrations Architecture Index.md`
- `Communication & Integrations Architecture Overview.md`
- `Integration Hub Architecture.md`
- `Provider Registry Architecture.md`
- `Provider Connection Lifecycle Architecture.md`
- `OAuth Provider Connection Architecture.md`
- `API Key Provider Connection Architecture.md`
- `Token Storage And Secret Safety Architecture.md`
- `Provider Scope And Permission Architecture.md`
- `Webhook Verification Architecture.md`
- `Webhook Event Normalization Architecture.md`
- `Provider Sync Job Architecture.md`
- `Provider Health And Failure Handling Architecture.md`
- `Razorpay Integration Architecture.md`
- `Stripe Future Integration Architecture.md`
- `Gmail Future Integration Architecture.md`
- `WhatsApp Business Future Integration Architecture.md`
- `Google Drive Future Integration Architecture.md`
- `External Communication Safety Architecture.md`
- `Message Draft Send Request Sent Message Architecture.md`
- `Communication Approval Architecture.md`
- `Integration Workflow Trigger Architecture.md`
- `Integration AI Tool Architecture.md`
- `Integration Audit And Notification Architecture.md`
- `Integration Analytics Architecture.md`
- `Communication & Integration Failure Scenarios.md`
- `Part 6 Completion Summary.md`
- `Codex Review Prompt — After Completing Part 6 Before Starting Part 7.md`

---

# 13. Part 7 Document Set

Saved markdown files in this folder:
- `Automation Platform Architecture Index.md`
- `Automation Platform Architecture Overview.md`
- `Workflow Engine Architecture.md`
- `Workflow Builder Architecture.md`
- `Workflow Definition Model Architecture.md`
- `Trigger Architecture.md`
- `Action Architecture.md`
- `Condition And Filter Architecture.md`
- `Workflow Execution Lifecycle Architecture.md`
- `Workflow Run And Step State Architecture.md`
- `Event-Driven Trigger Architecture.md`
- `Schedule-Based Trigger Architecture.md`
- `Manual Trigger Architecture.md`
- `Integration Trigger Architecture.md`
- `AI Workflow Drafting Architecture.md`
- `Workflow Validation And Simulation Architecture.md`
- `Workflow Approval Architecture.md`
- `Workflow Audit Architecture.md`
- `Workflow Notification Architecture.md`
- `Workflow Analytics Architecture.md`
- `Workflow Retry And Idempotency Architecture.md`
- `Workflow Error Handling And Recovery Architecture.md`
- `Workflow Versioning Architecture.md`
- `Workflow Template Architecture.md`
- `Workflow Permission And Security Architecture.md`
- `Workflow Background Job Architecture.md`
- `Future Agent Automation Architecture.md`
- `Automation Failure Scenarios.md`
- `Part 7 Completion Summary.md`
- `Codex Review Prompt — After Completing Part 7 Before Starting Part 8.md`

---

# 14. Part 8 Document Set

Saved markdown files in this folder:
- `Data, Database, Storage & Schema Architecture Index.md`
- `Data Architecture Overview.md`
- `Tenant And Business Workspace Data Model.md`
- `User, Profile, Membership, Role And Permission Data Model.md`
- `Supabase Auth And Backend Authorization Relationship.md`
- `PostgreSQL Schema Boundary Architecture.md`
- `Row Level Security Strategy Direction.md`
- `ID, Timestamp, Status And Soft Delete Standards.md`
- `Module Data Ownership Architecture.md`
- `Event Data Model Architecture.md`
- `Audit Log Data Model Architecture.md`
- `Notification Data Model Architecture.md`
- `Approval Data Model Architecture.md`
- `Workflow Definition Run Step Data Model Architecture.md`
- `Integration Provider Connection Secret Reference Data Model.md`
- `Document And File Storage Data Model.md`
- `Document Processing, Chunking And Indexing Data Model.md`
- `pgvector Embedding And Vector Search Data Model.md`
- `RAG Permission And Citation Data Model.md`
- `AI Request, Tool Execution, Cost And Usage Data Model.md`
- `AI Memory Data Model.md`
- `Billing, Subscription And Payment Data Model.md`
- `CRM Data Model Architecture.md`
- `Finance Data Model Architecture.md`
- `Communication Message Lifecycle Data Model.md`
- `Analytics Aggregation Data Model.md`
- `Background Job Durable State Data Model.md`
- `Data Retention, Deletion And Privacy Architecture.md`
- `Migration, Schema Versioning And Seed Data Architecture.md`
- `Schema Implementation Phasing.md`
- `Part 8 Completion Summary.md`
- `Codex Review Prompt — After Completing Part 8 Before Starting Part 9.md`

---

# 15. Part 9 Document Set

Saved markdown files in this folder:
- `API, Backend Service & Contract Architecture Index.md`
- `API Architecture Overview.md`
- `REST API Design Principles.md`
- `OpenAPI Documentation Standard.md`
- `Backend Service Boundary Architecture.md`
- `Authentication Middleware Architecture.md`
- `Authorization Policy Enforcement Architecture.md`
- `Tenant Resolution And Request Context Architecture.md`
- `Module API Contract Architecture.md`
- `AI Service Contract Architecture.md`
- `Workflow Service Contract Architecture.md`
- `Integration Service Contract Architecture.md`
- `File Upload And Download API Architecture.md`
- `Search And RAG API Architecture.md`
- `Notification API Architecture.md`
- `Approval API Architecture.md`
- `Billing API Architecture.md`
- `Error Response Standard.md`
- `Pagination, Filtering And Sorting Standard.md`
- `Rate Limiting And Abuse Protection Architecture.md`
- `Request Validation And Response Safety Architecture.md`
- `API Versioning Architecture.md`
- `Webhook Endpoint Architecture.md`
- `Background Job API Relationship.md`
- `API Testing Contract Architecture.md`
- `Part 9 Completion Summary.md`
- `Codex Review Prompt — After Completing Part 9 Before Starting Part 10.md`

---

# 16. Part 10 Document Set

Saved markdown files in this folder:
- `Frontend, UI-UX & Client Architecture Index.md`
- `Frontend Architecture Overview.md`
- `Next.js App Architecture.md`
- `Routing And Layout Architecture.md`
- `Design System Architecture.md`
- `Shadcn UI Component Standard.md`
- `Tailwind Theme And Token Architecture.md`
- `Responsive Web Architecture.md`
- `Dashboard UX Architecture.md`
- `Module Page Architecture.md`
- `AI Workspace UX Architecture.md`
- `Workflow Builder UX Architecture.md`
- `Data Table And Forms Architecture.md`
- `Client State Management With Zustand.md`
- `API Client And Error Handling Architecture.md`
- `Authentication UI Flow Architecture.md`
- `Permission-Aware UI Architecture.md`
- `Notification UI Architecture.md`
- `Approval UI Architecture.md`
- `Analytics And Chart UI Architecture.md`
- `File Upload UI Architecture.md`
- `Multilingual UI Architecture.md`
- `Premium Animation And 3D Usage Architecture.md`
- `Accessibility Architecture.md`
- `Frontend Testing Architecture.md`
- `Part 10 Completion Summary.md`
- `Codex Review Prompt — After Completing Part 10 Before Starting Part 11.md`

---

# 17. Part 11 Document Set

Saved markdown files in this folder:
- `Security, Privacy, Governance & Compliance Architecture Index.md`
- `Security Architecture Overview.md`
- `Authentication Security Architecture.md`
- `Authorization And RBAC Security Architecture.md`
- `Tenant Isolation Security Architecture.md`
- `Row Level Security Governance.md`
- `Secret Management Architecture.md`
- `API Security Architecture.md`
- `AI Safety And Governance Architecture.md`
- `RAG Privacy And Data Leakage Prevention.md`
- `Memory Privacy And User Control Architecture.md`
- `Audit And Compliance Logging Architecture.md`
- `Approval Governance Architecture.md`
- `Integration Security Architecture.md`
- `Payment Security Architecture.md`
- `File And Storage Security Architecture.md`
- `Rate Limiting And Abuse Prevention.md`
- `Data Retention And Deletion Governance.md`
- `Incident Response Architecture.md`
- `Backup And Recovery Governance.md`
- `Compliance Readiness Architecture.md`
- `Part 11 Completion Summary.md`
- `Codex Review Prompt — After Completing Part 11 Before Starting Part 12.md`

---

# 18. Part 12 Document Set

Saved markdown files in this folder:
- `Deployment, DevOps, Testing, Observability & Release Architecture Index.md`
- `Deployment Architecture Overview.md`
- `Environment Strategy Architecture.md`
- `Docker Architecture.md`
- `Nginx Reverse Proxy Architecture.md`
- `AWS EC2 Deployment Architecture.md`
- `Supabase Environment Architecture.md`
- `Redis And Celery Deployment Architecture.md`
- `GitHub Actions CI-CD Architecture.md`
- `Secrets And Environment Variable Deployment Architecture.md`
- `Database Migration Deployment Architecture.md`
- `Frontend Build And Release Architecture.md`
- `Backend Build And Release Architecture.md`
- `Testing Strategy Architecture.md`
- `Unit, Integration And E2E Testing Architecture.md`
- `AI Testing And Evaluation Architecture.md`
- `Workflow Testing Architecture.md`
- `Security Testing Architecture.md`
- `Observability And Logging Architecture.md`
- `Metrics And Monitoring Architecture.md`
- `Error Tracking Architecture.md`
- `Backup And Disaster Recovery Deployment Architecture.md`
- `Release Management Architecture.md`
- `Rollback And Hotfix Architecture.md`
- `Production Readiness Checklist Architecture.md`
- `Part 12 Completion Summary.md`
- `Final Architecture Review Prompt Before Implementation.md`

---

# 19. Architecture Resume Instructions After Reinstall

If Codex is reinstalled and you want to resume safely:

1. Open this file first:
- `BLACK_WINGS_MASTER_RECOVERY_GUIDE.md`

2. Tell Codex:
- this folder already contains the full saved architecture context
- implementation is still locked unless you explicitly say `Start implementation`

3. If you want architecture review only:
- ask Codex to read the relevant part summary and the related part documents from this folder

4. If you want implementation later:
- explicitly say `Start implementation`
- then instruct Codex to begin from the architecture set already saved here

5. If you want Codex to audit readiness first:
- ask it to review:
  - `Part 12 Completion Summary.md`
  - `Final Architecture Review Prompt Before Implementation.md`
  - and any specific part documents you want rechecked

---

# 20. Recommended Resume Order

If resuming architecture understanding:
- read this recovery guide
- read Part 12 completion summary
- read final architecture review prompt
- then read the part-specific documents relevant to the next task

If resuming implementation later:
- read this recovery guide
- read final architecture review prompt
- confirm implementation gate with exact phrase `Start implementation`
- implement in dependency-aware phases, not random feature order

---

# 21. Important Reality Check

This guide reflects the documents physically present in this folder.

That means:
- Parts 1 to 4 are preserved primarily as PDFs and earlier architecture artifacts.
- Parts 5 to 12 are preserved in this folder as saved markdown architecture documents.

---

# 22. Current Safe Next Step

Safe next actions after reinstall:
- architecture review
- implementation-readiness review
- Part 5 completion if you want the missing later module docs
- implementation only after exact approval phrase

Unsafe next actions without explicit approval:
- coding
- schema creation
- migrations
- API building
- frontend or backend implementation

---

# 23. Final Rule

Treat this folder as the saved architecture knowledge base for Black Wings.

Do not start implementation from memory alone.

Use this guide plus the saved documents in this folder as the recovery source of truth.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

END OF DOCUMENT
