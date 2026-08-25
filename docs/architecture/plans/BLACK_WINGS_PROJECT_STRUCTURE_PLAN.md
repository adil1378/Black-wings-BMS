# BLACK WINGS PROJECT STRUCTURE PLAN

Project: AI Business Operating System / Black Wings

Purpose: Convert the full architecture archive into a clear product structure, system structure, module map, technology map, and future implementation order.

Status: Documentation-only planning artifact.

Implementation remains locked until the project owner explicitly says: `Start implementation`.

---

# 1. What We Are Creating

Black Wings is an AI-native Business Operating System.

It should become one governed business workspace where a company can manage operations, knowledge, communication, automation, documents, finance, CRM, approvals, analytics, and AI assistance.

It is not a normal chatbot, CRM, dashboard, document manager, or workflow clone. It is a modular SaaS platform where every business capability is connected through tenant context, permissions, backend authorization, durable state, audit, approvals, RAG, memory, and safe integrations.

The product should feel like one connected business command center:

- business workspace
- AI assistant
- knowledge and document system
- CRM
- finance
- communication hub
- workflow automation
- approvals
- audit logs
- analytics
- integrations
- team and permissions
- billing and subscription
- deployment and operations readiness

---

# 2. Core Architecture Shape

The platform should be understood as layered architecture:

1. Client Layer
   - Next.js web app
   - responsive UI
   - module pages
   - AI workspace UI
   - workflow builder UI
   - dashboards, tables, forms, notifications, approvals

2. API / Backend Layer
   - FastAPI backend
   - REST-first APIs
   - OpenAPI contracts
   - authentication middleware
   - tenant resolver
   - backend authorization policy layer
   - module services
   - AI orchestration services
   - workflow services
   - integration services

3. Data / Storage Layer
   - Supabase PostgreSQL
   - Supabase Auth
   - Supabase Storage
   - pgvector
   - tenant-scoped data
   - durable workflow, audit, approval, notification, AI, RAG, and integration records

4. Async / Background Layer
   - Redis
   - Celery
   - background processing
   - document processing
   - provider sync
   - workflow execution helpers
   - AI long-running jobs

5. AI Layer
   - GPT-5.4 through hosted provider
   - custom AI Orchestrator
   - model provider abstraction
   - prompt management
   - business context builder
   - central AI Tool Registry
   - Enterprise Business RAG++
   - Enterprise Multi-Layer Memory

6. Workflow / Automation Layer
   - workflow engine
   - workflow builder
   - triggers
   - conditions
   - registered actions
   - validation and simulation
   - approvals
   - run and step state
   - retry and idempotency
   - workflow audit and notifications

7. Integration / Communication Layer
   - Integration Hub
   - provider registry
   - provider connections
   - OAuth and API key connection models
   - token and secret safety
   - webhook verification
   - provider event normalization
   - provider sync and health
   - Razorpay Phase 1
   - Stripe Phase 2
   - Gmail future
   - WhatsApp Business future
   - Google Drive future

8. Security / Governance Layer
   - authentication
   - backend authorization
   - tenant isolation
   - RLS as supporting safety layer
   - secret management
   - AI safety
   - RAG and memory privacy
   - audit logging
   - approval governance
   - retention and deletion
   - incident response
   - compliance readiness

9. Operations Layer
   - AWS
   - Docker
   - Nginx
   - GitHub Actions CI/CD
   - environment strategy
   - migrations
   - testing
   - observability
   - metrics
   - error tracking
   - backup and disaster recovery
   - release, rollback, hotfix

---

# 3. Accepted Stack

Frontend:
- Next.js
- TypeScript
- Tailwind CSS
- Shadcn/UI
- Zustand
- Recharts
- Framer Motion
- selective Three.js / React Three Fiber for premium UI only

Backend:
- FastAPI
- Python
- REST-first APIs
- OpenAPI documentation
- Pydantic models
- SQLAlchemy and Alembic where appropriate

Database / Auth / Storage:
- Supabase PostgreSQL
- Supabase Auth
- Supabase Storage
- pgvector

Background / Queue / Cache:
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
- responsive web first
- React Native Phase 2

---

# 4. Product Modules

The platform should be structured around explicit business modules:

1. Dashboard / Business Home
   - main workspace home
   - tenant-safe summaries
   - urgent work, approvals, failures, notifications, and navigation into source modules

2. AI Workspace
   - main user-facing AI surface
   - permission-aware assistant
   - evidence-backed answers
   - RAG and memory-aware conversations
   - governed tool use
   - approval-aware action preparation

3. CRM
   - tenant-owned customer relationship truth
   - contacts, companies, leads, opportunities, notes, activity, and future communication links

4. Finance
   - tenant business finance module
   - invoices, payments, expenses, financial records, payment visibility, and future finance workflows

5. Documents
   - uploaded business documents
   - metadata
   - storage references
   - processing status
   - chunking and indexing
   - RAG source material

6. Communication Hub
   - external communication lifecycle owner
   - drafts
   - send requests
   - approvals
   - provider-confirmed sent outcomes
   - future Gmail and WhatsApp support

7. Automation
   - workflow authoring and visibility module
   - builder, definitions, runs, logs, failures, approvals, and templates

8. Analytics
   - derived insight layer
   - charts, aggregates, performance, workflow metrics, finance/CRM summaries
   - must route users back to source truth

9. Brand Studio
   - tenant-owned brand assets and brand rules
   - AI and communication may consume approved brand context safely

10. Integrations
   - tenant-facing provider connection surface
   - provider status, scopes, failures, sync health, and settings

11. Notifications
   - targeted permission-aware notifications
   - work alerts, approval requests, workflow failures, provider errors

12. Approvals
   - human review control surface
   - exact snapshot-bound approvals
   - workflow, communication, and high-risk action approvals

13. Audit Logs
   - durable accountability surface
   - secret-safe, tenant-safe records of important actions

14. Settings And Admin
   - workspace configuration
   - safe administrative controls
   - no hidden authority bypasses

15. Team And Permissions
   - users, memberships, roles, permissions
   - tenant-facing access governance

16. Billing And Subscription
   - platform commercial relationship
   - plans, subscription lifecycle, Razorpay Phase 1, Stripe Phase 2

17. Search And Knowledge
   - permission-aware search and RAG surface
   - citations, source provenance, document and business knowledge discovery

---

# 5. Authority And Trust Rules

These rules shape every future file, API, schema, UI, workflow, and AI behavior:

- AI is not a superuser.
- Future agents are not superusers.
- Frontend is not authority.
- Supabase Auth identifies users.
- Backend authorizes business actions.
- Business workspace is the tenant boundary.
- Cross-tenant access is forbidden.
- Module ownership must be explicit.
- RLS supports safety but does not replace backend policy.
- RAG and embeddings inherit source permissions.
- AI memory must be scoped, reviewable, correctable, and deletable.
- Secrets never appear in frontend payloads, logs, memory, RAG, audit, workflow definitions, or normal module tables.
- Provider tokens live behind a secret boundary.
- Workflow state must be durable.
- Redis is not durable truth.
- Background jobs are not source of truth.
- High-risk actions require approval.
- Approval binds to an exact snapshot.
- AI-generated workflows remain drafts.
- External communication follows draft -> send request -> approval where needed -> provider-confirmed sent.
- Payment truth must be backend/provider verified.
- Webhooks are untrusted until verified and normalized.
- Notifications must be targeted and permission-aware.
- Audit must be durable and secret-safe.
- Testing must verify architecture meaning, not only happy paths.
- Operations must preserve the trust model.

---

# 6. Future Repository Structure

When implementation is explicitly unlocked, the project should likely use a structure like this:

```text
black-wings/
  apps/
    web/
      Next.js frontend application
    api/
      FastAPI backend application

  packages/
    shared-contracts/
      shared OpenAPI-generated or manually shared API/client types where appropriate
    ui/
      optional shared UI primitives if separated later

  infra/
    docker/
    nginx/
    github-actions/
    deployment/

  docs/
    architecture/
    adr/
    implementation-plans/
    runbooks/

  scripts/
    development and maintenance scripts only where needed
```

This structure is only a future proposal. It must not be created until implementation is unlocked.

---

# 7. Future Backend Structure

The FastAPI backend should eventually be organized around platform foundations, shared services, and modules:

```text
apps/api/
  app/
    main.py
    core/
      config
      security
      logging
      errors
      middleware
    auth/
      Supabase auth integration
      identity context
    tenancy/
      workspace resolver
      request context
    authorization/
      policy engine
      role/permission checks
      action authorization
    db/
      session
      models
      migrations
      repositories
    modules/
      dashboard
      ai_workspace
      crm
      finance
      documents
      communication
      automation
      analytics
      brand_studio
      integrations
      notifications
      approvals
      audit_logs
      settings_admin
      team_permissions
      billing
      search_knowledge
    ai/
      orchestrator
      model_provider
      prompt_management
      business_context
      tool_registry
      rag
      memory
      evaluation
    workflows/
      engine
      definitions
      triggers
      actions
      validation
      approvals
      runs
      retries
    integrations/
      provider_registry
      connection_lifecycle
      secrets
      webhooks
      sync_jobs
      provider_health
    background/
      celery_app
      tasks
      job_state
    observability/
      metrics
      tracing
      audit_helpers
```

Core rule: backend services must preserve module ownership and authorization boundaries. Avoid building a generic route layer that bypasses domain meaning.

---

# 8. Future Frontend Structure

The Next.js frontend should eventually be organized around app routes, modules, shared UI, and API contracts:

```text
apps/web/
  app/
    auth/
    onboarding/
    workspace/
      dashboard/
      ai/
      crm/
      finance/
      documents/
      communication/
      automation/
      analytics/
      brand/
      integrations/
      notifications/
      approvals/
      audit/
      settings/
      team/
      billing/
      search/
  components/
    ui/
    layout/
    navigation/
    data-table/
    forms/
    charts/
    approval/
    notifications/
    ai/
    workflow-builder/
  lib/
    api-client/
    auth/
    permissions/
    tenant-context/
    errors/
    formatting/
  stores/
    workspace-store
    ui-store
    module-navigation-store
  styles/
    globals
    theme tokens
```

Core rule: frontend state supports user experience only. It must not become business truth, permission truth, workflow truth, approval truth, provider truth, or AI authority.

---

# 9. Future Data Domains

The durable data design should eventually be phased around these domains:

1. Foundation data
   - users
   - profiles
   - business workspaces
   - memberships
   - roles
   - permissions
   - tenant context

2. Governance data
   - audit logs
   - approvals
   - notifications
   - settings
   - policy references

3. Module data
   - CRM
   - finance
   - documents
   - communication
   - brand
   - billing
   - analytics source references

4. Workflow data
   - workflow definitions
   - workflow versions
   - workflow runs
   - workflow steps
   - retries
   - workflow approvals
   - workflow audit

5. Integration data
   - providers
   - tenant connections
   - secret references
   - webhook events
   - sync jobs
   - provider health

6. AI / RAG / memory data
   - AI requests
   - tool executions
   - cost and usage
   - documents and chunks
   - embeddings
   - RAG citations
   - scoped memory

7. Operational data
   - background job durable state
   - metrics references
   - error tracking references
   - backup/recovery evidence

---

# 10. Implementation Phasing After Approval

Implementation should happen only after the exact phrase `Start implementation`.

Recommended future sequence:

1. Skeleton phase
   - repository skeleton
   - frontend/backend folder boundaries
   - environment templates
   - dependency setup
   - no business features yet

2. Foundation phase
   - Supabase connection
   - FastAPI base
   - Next.js base
   - auth identity integration
   - tenant/workspace model foundation
   - request context
   - backend authorization foundation

3. Governance foundation phase
   - team and permissions
   - settings/admin basics
   - audit log foundation
   - notification foundation
   - approval foundation

4. Data and document foundation phase
   - storage metadata
   - file upload/download contracts
   - document processing status
   - chunking/indexing direction
   - pgvector foundation
   - permission-aware RAG base

5. Core business modules phase
   - dashboard/business home
   - CRM
   - finance
   - documents
   - basic analytics from reliable source data

6. Communication and integration phase
   - Integration Hub
   - provider registry
   - secret references
   - webhook verification
   - Razorpay Phase 1
   - communication draft/send/approval/provider-confirmed lifecycle

7. Automation phase
   - workflow definitions
   - workflow builder
   - triggers/actions/conditions
   - validation/simulation
   - run and step state
   - approvals
   - retry/idempotency

8. AI workspace phase
   - AI Orchestrator
   - model provider layer
   - prompt management
   - business context builder
   - RAG integration
   - memory controls
   - AI Tool Registry
   - AI workflow drafting as drafts only

9. Advanced modules phase
   - Brand Studio
   - Search And Knowledge full UX
   - richer analytics
   - advanced dashboard
   - future Gmail, WhatsApp, Google Drive, Stripe

10. Production readiness phase
   - tests
   - observability
   - metrics
   - error tracking
   - backups
   - release flow
   - rollback and hotfix procedures
   - final production readiness checklist

---

# 11. First Build Scope Recommendation

When implementation is later unlocked, the safest first build scope should not be the whole product.

Recommended first build:

- project skeleton
- frontend shell
- backend shell
- environment structure
- Supabase connection
- authentication foundation
- business workspace onboarding foundation
- tenant request context
- backend authorization foundation
- dashboard placeholder connected to real workspace context

Do not start with:

- full AI assistant
- full workflow engine
- provider integrations
- payments
- advanced analytics
- native mobile
- marketplace

Reason: AI, workflows, integrations, payments, and analytics depend on identity, tenancy, authorization, audit, approvals, durable state, and source-domain truth.

---

# 12. Documentation Cleanup Structure

Before implementation, the docs should eventually be organized into a cleaner canonical structure:

```text
docs/
  00-recovery/
    BLACK_WINGS_MASTER_RECOVERY_GUIDE.md
    PROJECT_UNDERSTANDING_REPORT.md
    BLACK_WINGS_PROJECT_STRUCTURE_PLAN.md
  01-constitution-vision/
  02-adrs/
  03-core-system/
  04-ai-architecture/
  05-business-modules/
  06-communication-integrations/
  07-automation/
  08-data-database-storage-schema/
  09-api-backend-contracts/
  10-frontend-ui-client/
  11-security-governance-compliance/
  12-deployment-devops-testing-release/
```

This is only a proposed documentation organization. Do not move or delete existing files without explicit approval.

---

# 13. Current Canonical Source

For now, use this source order:

1. `BLACK_WINGS_MASTER_RECOVERY_GUIDE.md`
2. `PROJECT_UNDERSTANDING_REPORT.md`
3. `BLACK_WINGS_PROJECT_STRUCTURE_PLAN.md`
4. Part-specific indexes and completion summaries
5. Individual architecture documents
6. `ARCHITECTURE_RECOVERY_PACK/` as backup only

The folder `C:\Users\Adil\OneDrive\Documents\backup for project` currently contains one extra documentation report compared with `C:\Users\Adil\OneDrive\Documents\black^wings`, so it is the better current working folder.

---

# 14. Implementation Lock

No implementation should start from this file.

Do not create:

- frontend app files
- backend app files
- SQL
- migrations
- APIs
- UI components
- environment files
- deployment files
- application folders

Implementation begins only when the project owner explicitly says:

`Start implementation`

Until then, this project remains in architecture understanding, documentation organization, structure planning, and implementation-readiness review mode.

