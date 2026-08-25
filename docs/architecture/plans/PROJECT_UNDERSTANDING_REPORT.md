# PROJECT UNDERSTANDING REPORT

Project: AI Business Operating System / Black Wings

Report scope: documentation inspection, architecture organization, source-of-truth identification, gap review, and implementation-lock confirmation.

No implementation was started.

---

# 1. Project Summary

AI Business Operating System / Black Wings is an AI-native, multi-tenant business operating platform intended to unify business work, knowledge, AI assistance, automation, communication, analytics, documents, billing, governance, and integrations inside one governed workspace.

The project is explicitly not a simple chatbot, CRM, dashboard, document tool, automation clone, or ordinary SaaS app. The documents describe it as a modular business workspace where AI participates through permission-aware context, governed tools, RAG, memory, workflow drafting, and approval-aware action preparation.

The main product vision is to create a future-ready Business OS for startups, small businesses, teams, freelancers, service companies, and later enterprise use. The platform must preserve tenant isolation, backend authority, auditability, approval gates, provider verification, secret safety, and controlled AI behavior across every module and workflow.

Implementation is intentionally locked. The current folder is an architecture and recovery knowledge base, not an application codebase.

---

# 2. Folder Scan Summary

Important top-level items found:

- `BLACK_WINGS_MASTER_RECOVERY_GUIDE.md`
  - Most important recovery/source-of-truth guide.
  - Defines project identity, accepted stack, implementation gate, non-negotiable rules, Parts 1-12 document sets, and safe resume order.

- `1.0.pdf` through `1.19.pdf`
  - Part 1: Constitution & Vision.
  - Foundational approved PDFs covering introduction, vision, mission, product philosophy, core values, architecture constitution, user/AI/knowledge/security/scalability/integration/automation/multilingual philosophy, governance, non-negotiable rules, success metrics, risk principles, future evolution, and architecture review process.

- `2.0.pdf`, `2.1.pdf`, `2.2.pdf`, plus ADR PDFs
  - Part 2: Architecture Decision Records.
  - Includes accepted decisions for frontend framework, UI system, backend framework, database, auth, storage, vector search, cache/queue, AI model, AI orchestrator, tool registry, RAG, memory, modules, events, automation, integrations, multilingual direction, state management, animation/3D, payments, deployment, CI/CD, mobile, API style, and development method.

- Part 3 PDFs
  - `Core System Architecture Index.pdf`, `Core System Architecture Overview.pdf`, `Platform Layer Architecture.pdf`, `Tenant and Business Workspace Architecture.pdf`, `User Membership Role and Permission Architecture.pdf`, `Frontend Core Architecture.pdf`, `Backend Core Architecture.pdf`, `Database Ownership Architecture.pdf`, `Shared Platform Services Architecture.pdf`, `Module Boundary Architecture.pdf`, `API Boundary Architecture.pdf`, `Event and Internal Communication Architecture.pdf`, `Audit, Approval, and Governance Architecture.pdf`, `Notification Architecture Foundation.pdf`, `Background Job Relationship Architecture.pdf`, `AI System Integration Architecture.pdf`, `RAG and Knowledge Integration Foundation.pdf`, `Memory Integration Foundation.pdf`.
  - Defines the core system skeleton and shared platform foundations.

- Part 4 PDFs
  - `AI Architecture Index.pdf`, `AI Architecture Overview.pdf`, `AI Orchestrator Architecture.pdf`, `Model Provider Abstraction Architecture.pdf`, `Prompt Management Architecture.pdf`, `Business Context Builder Architecture.pdf`, `AI Architecture Document Set.pdf`, plus overlapping AI/RAG/memory integration PDFs.
  - Defines the AI layer as governed, backend-mediated, permission-aware, RAG-aware, memory-aware, tool-registry-controlled, and approval-aware.

- Part 5 markdown set
  - Business module architecture documents for AI Workspace, CRM, Finance, Documents, Communication Hub, Automation, Analytics, Brand Studio, Integrations, Notifications, Approvals, Audit Logs, Settings/Admin, Team/Permissions, Billing/Subscription, Search/Knowledge, Dashboard/Home, module event map, permission matrix, AI tool catalog, and implementation phasing.

- Part 6 markdown set
  - Communication and integrations architecture, including provider registry, connection lifecycle, OAuth/API key handling, token/secret safety, webhooks, provider sync/health, Razorpay, Stripe future, Gmail future, WhatsApp future, Google Drive future, communication approval, external communication safety, and failure scenarios.

- Part 7 markdown set
  - Automation platform architecture, including workflow engine, builder, definitions, triggers, actions, conditions, lifecycle, state, AI drafting, validation, approvals, audit, notifications, analytics, retry/idempotency, recovery, versioning, templates, permissions, background jobs, future agents, and failure scenarios.

- Part 8 markdown set
  - Data, database, storage, and schema architecture, including tenant/workspace data, users/memberships/roles/permissions, Supabase Auth relationship, PostgreSQL boundaries, RLS direction, IDs/status/soft delete, module ownership, events, audit, notifications, approvals, workflows, integrations/secret references, documents, chunking/indexing, pgvector, RAG citations, AI requests/memory, billing, CRM, finance, communication lifecycle, analytics, background jobs, retention/deletion, migrations, and schema phasing.

- Part 9 markdown set
  - API, backend service, and contract architecture, including REST principles, OpenAPI, service boundaries, auth middleware, authorization enforcement, tenant context, module/AI/workflow/integration/file/search/notification/approval/billing APIs, error responses, pagination, rate limiting, validation, versioning, webhooks, background-job API relationship, and API contract testing.

- Part 10 markdown set
  - Frontend, UI/UX, and client architecture, including Next.js app architecture, routing/layout, design system, Shadcn/UI, Tailwind tokens, responsive web, dashboard UX, module pages, AI workspace UX, workflow builder UX, tables/forms, Zustand, API client behavior, auth UI, permission-aware UI, notifications, approvals, analytics/charts, uploads, multilingual UI, selective animation/3D, accessibility, and frontend testing.

- Part 11 markdown set
  - Security, privacy, governance, and compliance architecture, including authentication, authorization/RBAC, tenant isolation, RLS governance, secret management, API security, AI safety, RAG privacy, memory privacy, audit/compliance logging, approval governance, integration/payment/file security, rate limiting, retention/deletion, incident response, backup/recovery, and compliance readiness.

- Part 12 markdown set
  - Deployment, DevOps, testing, observability, and release architecture, including deployment overview, environments, Docker, Nginx, AWS EC2, Supabase environments, Redis/Celery, GitHub Actions CI/CD, secrets/env vars, migrations, frontend/backend build and release, testing strategy, AI/workflow/security testing, observability, metrics, error tracking, backup/disaster recovery, release management, rollback/hotfix, and production readiness.

- `Part 5 Completion Summary.md` through `Part 12 Completion Summary.md`
  - Summaries declaring Parts 5-12 architecture-ready for later implementation planning while implementation remains locked.

- `Codex Review Prompt ...` files and `Final Architecture Review Prompt Before Implementation.md`
  - Transition/review prompts between parts and the final pre-implementation review prompt.

- `prompt1.txt` and `prompt2.txt`
  - Earlier instruction/context prompts that reinforce documentation-review mode, architecture-first behavior, and the implementation gate.

- `ARCHITECTURE_RECOVERY_PACK/`
  - Backup copy of most top-level architecture documents.
  - Mostly duplicate backup material, but not fully current compared with the top-level folder.

---

# 3. Architecture Parts Found

| Part | Name | Status |
|---|---|---|
| Part 1 | Constitution & Vision | Found. Preserved as PDFs `1.0.pdf` to `1.19.pdf`. Also duplicated in recovery pack. |
| Part 2 | Architecture Decision Records | Found. Mostly PDFs. Needs review because some ADRs use numbered/descriptive filenames rather than uniform `ADR ###` names. |
| Part 3 | Core System Architecture | Found. Preserved primarily as PDFs. Duplicate copies exist in recovery pack. |
| Part 4 | AI Architecture | Found. Preserved primarily as PDFs, including an AI Architecture Document Set. Some concepts overlap with Part 3 AI/RAG/memory foundation PDFs. |
| Part 5 | Business Modules Architecture | Found. Markdown set appears complete at top level. Partial/needs review in backup pack because several Part 5 files exist only at top level. |
| Part 6 | Communication & Integrations Architecture | Found. Markdown set complete, with completion summary and review prompt. Duplicate in recovery pack. |
| Part 7 | Automation Platform Architecture | Found. Markdown set complete, with completion summary and review prompt. Duplicate in recovery pack. |
| Part 8 | Data, Database, Storage & Schema Architecture | Found. Markdown set complete, with completion summary and review prompt. Duplicate in recovery pack. |
| Part 9 | API, Backend Service & Contract Architecture | Found. Markdown set complete, with completion summary and review prompt. Duplicate in recovery pack. |
| Part 10 | Frontend, UI/UX & Client Architecture | Found. Markdown set complete, with completion summary and review prompt. Duplicate in recovery pack. |
| Part 11 | Security, Privacy, Governance & Compliance Architecture | Found. Markdown set complete, with completion summary and review prompt. Duplicate in recovery pack. |
| Part 12 | Deployment, DevOps, Testing, Observability & Release Architecture | Found. Markdown set complete, with completion summary and final architecture review prompt. Duplicate in recovery pack. |

Overall sequence from Part 1 onward is preserved and understandable.

---

# 4. Accepted Technical Stack

Accepted stack from `BLACK_WINGS_MASTER_RECOVERY_GUIDE.md` and ADRs:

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
- Pydantic models
- SQLAlchemy/Alembic where appropriate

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

# 5. Non-Negotiable Architecture Rules

Strict rules repeatedly confirmed across the documents:

- AI is not a superuser.
- Future agents are not superusers.
- AI must never bypass permissions, tenant boundaries, backend authorization, approval rules, or auditability.
- AI-generated workflows remain drafts until validated, reviewed, and approved.
- AI cannot silently activate workflows.
- AI cannot execute unsafe actions directly.
- AI access must go through backend AI APIs, AI Orchestrator, Business Context Builder, RAG filters, memory scope controls, Tool Registry, approvals, and audit.
- Frontend is not authority.
- Frontend may guide, hide, or display capabilities, but backend must authorize all business actions.
- Supabase Auth identifies users; it does not decide business permission.
- Backend authorizes business actions using tenant, membership, role, permission, module, workflow, provider, and approval context.
- Business workspace is the primary tenant boundary.
- Every business record must be tenant-scoped where required.
- Cross-tenant access is forbidden.
- Module ownership must be explicit.
- Module-to-module behavior must not bypass governance.
- Database schema must not become a permission bypass.
- Row Level Security is a supporting safety layer, not the whole authorization model.
- RAG chunks inherit document/business permissions.
- Embeddings are derived retrieval assets and must not bypass permissions.
- RAG must be permission-aware, source-aware, citation-aware, tenant-scoped, and deletion-aware.
- AI memory must be scoped, reviewable, correctable, and deletable.
- Memory is not durable business truth and must not store secrets or uncontrolled sensitive content.
- Secrets must never appear in logs, audit records, memory, RAG, workflow definitions, workflow runs, frontend payloads, or normal module tables.
- Provider tokens and secrets must live behind a dedicated secret-safety boundary and be referenced indirectly.
- Integration credentials must not be exposed.
- Webhooks are not trusted by default; they must be verified and normalized before affecting business state.
- Payment truth must be backend/provider verified.
- Razorpay is Phase 1 and Stripe is Phase 2; payment state must distinguish requested, pending, uncertain, confirmed, failed, and reconciled states.
- External communication must follow draft -> send request -> approval where needed -> provider-confirmed sent.
- High-risk actions require approval.
- Approval binds to an exact reviewable snapshot and must be invalidated when material context changes.
- Workflow state must be durable.
- Redis is not durable truth.
- Background jobs are not source of truth.
- Workflow definitions, versions, runs, and steps must remain distinct.
- Workflow retries require idempotency or explicit manual-review boundaries.
- Audit records must be durable, tenant-scoped, context-rich, and secret-safe.
- Notifications must be targeted, permission-aware, and not a substitute for durable truth.
- Operations, deployment, testing, observability, backup, rollback, and release must preserve the trust model.
- Implementation remains locked until the owner explicitly says: `Start implementation`.

---

# 6. Current Documentation Status

Complete / available:

- Full architecture sequence from Part 1 to Part 12 exists in the folder.
- Parts 1-4 are preserved primarily as PDFs.
- Parts 5-12 are preserved as markdown architecture documents.
- Parts 5-12 include indexes, detailed documents, completion summaries, and transition/review prompts.
- Final architecture review prompt before implementation is present.
- Master recovery guide is present and strongly identifies this folder as the saved architecture knowledge base.
- Accepted stack and non-negotiable rules are explicitly recorded.

Needs review / cleanup:

- Many markdown files show mojibake encoding for em dashes, for example `â€”`. The filenames are readable, but document content should eventually be encoding-cleaned if these files become long-term canonical docs.
- Top-level folder is newer than `ARCHITECTURE_RECOVERY_PACK` for several Part 5 files and prompts.
- `BLACK_WINGS_MASTER_RECOVERY_GUIDE.md` differs between top level and backup pack.
- Individual markdown documents generally say `Status: Draft For Review`, while completion summaries say parts are complete and architecture-ready for later implementation planning. That may be acceptable, but it should be clarified before implementation.
- Some ADR numbering is not uniform by filename. ADR 001-003 are stored as `2.0.pdf`, `2.1.pdf`, `2.2.pdf`; ADR 012, 013, and 026 use descriptive filenames; expected standalone ADR 009 and ADR 021 files were not found by obvious filename, though their subjects are referenced in the guide/architecture.

Implementation status:

- Not started.
- No application codebase structure was identified as the current focus.
- Documentation says coding, schemas, migrations, APIs, UI, backend services, and repository implementation changes are unsafe until explicit approval.

---

# 7. Missing Documents / Gaps

Potential gaps or inconsistencies found:

- No single `MASTER_ARCHITECTURE_INDEX.md` exists. The recovery guide acts as the practical master index, but a dedicated canonical index may still be useful later.
- `ARCHITECTURE_RECOVERY_PACK/` is not fully synchronized with the top-level folder. Top-level-only files include several Part 5 module docs, Part 5 summary, module catalogs/maps, and prompt files.
- The backup copy of `BLACK_WINGS_MASTER_RECOVERY_GUIDE.md` differs from the top-level copy.
- ADR filename consistency needs review:
  - ADR 001 is `2.0.pdf`.
  - ADR 002 is `2.1.pdf`.
  - ADR 003 is `2.2.pdf`.
  - ADR 012 is `AI Tool Registry Decision.pdf`.
  - ADR 013 is `RAG Architecture Direction.pdf`.
  - ADR 026 is `Mobile Strategy Decision.pdf`.
  - ADR 009 Background Jobs and ADR 021 Charts/Analytics Visualization are referenced/covered conceptually, but no obvious standalone files with those ADR names were found.
- Part 1 and Part 2 PDFs are approved/accepted, while Parts 3-12 mostly say `Draft For Review`. Completion summaries mark Parts 5-12 complete. This should be reconciled before implementation.
- Some Part 4 deep AI subdocuments appear bundled in `AI Architecture Document Set.pdf` rather than split into separate files. That is not necessarily wrong, but it should be documented as the canonical structure.
- Encoding cleanup is needed before using markdown docs as polished human-facing references.
- Implementation phasing exists at architecture level, but no actual implementation plan should be created until the owner authorizes it or asks for planning.

---

# 8. Recommended Next Step

Recommended order:

1. Continue documentation review by resolving source-of-truth questions:
   - confirm top-level files are canonical over `ARCHITECTURE_RECOVERY_PACK/`
   - decide whether the recovery pack should be refreshed later
   - clarify whether `Draft For Review` documents are accepted or still need owner review

2. Clean duplicate docs later:
   - only after explicit permission, reconcile backup duplicates and top-level-only files
   - do not delete anything until owner approval

3. Create a master index later:
   - a dedicated `MASTER_ARCHITECTURE_INDEX.md` would make Parts 1-12, ADRs, summaries, and source-of-truth rules easier to navigate
   - this should be documentation-only and should not rewrite the architecture

4. Prepare an implementation-readiness plan only after the owner asks for it:
   - use `Part 12 Completion Summary.md`
   - use `Final Architecture Review Prompt Before Implementation.md`
   - preserve dependency-aware, skeleton-first, foundation-first implementation order

5. Start implementation only after explicit approval:
   - exact phrase required: `Start implementation`

---

# 9. Implementation Lock Confirmation

Implementation must not start now.

No code, frontend files, backend files, SQL, migrations, APIs, UI components, or application scaffolding should be created until the project owner explicitly says:

`Start implementation`

Until that phrase is given, safe work is limited to architecture reading, documentation organization, source-of-truth review, gap analysis, and planning discussions.

