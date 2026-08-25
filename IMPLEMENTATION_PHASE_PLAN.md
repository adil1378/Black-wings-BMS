# IMPLEMENTATION PHASE PLAN

Project: AI Business Operating System / Black Wings

Purpose: Define the implementation sequence that should be followed only after the project owner explicitly says: "Start implementation".

Implementation status: Locked.

---

## Phase 0 - Repository And Environment Preparation

Goal: Prepare the repository, local environment, branch strategy, and non-secret configuration foundation.

Required architecture references: Part 1, Part 2, Part 12.

Deliverables:
- Repository structure decision.
- Development environment setup.
- Branching and ownership rules.
- Environment variable naming plan without real secrets.
- Toolchain alignment with accepted stack.

Dependencies:
- Owner approval to start implementation.
- Source-of-truth documentation confirmation.

Risks:
- Starting with wrong stack or folder structure.
- Accidentally committing secrets.

Approval requirement: Explicit owner phrase required: "Start implementation".

---

## Phase 1 - Core Foundation

Goal: Establish the minimum application foundation without business-module complexity.

Required architecture references: Part 1, Part 2, Part 3, Part 9, Part 10, Part 12.

Deliverables:
- Core app boundaries.
- Backend service foundation.
- Frontend shell foundation.
- Shared configuration discipline.
- Initial health and diagnostics boundaries.

Dependencies:
- Phase 0 complete.

Risks:
- Letting frontend become authority.
- Creating backend routes without authorization pattern.

Approval requirement: Owner review after Phase 0.

---

## Phase 2 - Authentication, Tenant, Roles, Permissions

Goal: Build identity, workspace tenancy, membership, roles, and permission enforcement.

Required architecture references: Part 1, Part 2, Part 3, Part 8, Part 9, Part 10, Part 11.

Deliverables:
- Authentication flow.
- Tenant/workspace context model.
- Membership and role model.
- Backend authorization middleware.
- Permission-aware UI display rules.

Dependencies:
- Core foundation.
- Supabase/auth provider readiness.

Risks:
- Cross-tenant leakage.
- UI-only authorization.
- Weak session handling.

Approval requirement: Security-focused review required before moving to business modules.

---

## Phase 3 - Database Schema And Migrations

Goal: Create database foundations and migration discipline according to architecture.

Required architecture references: Part 3, Part 8, Part 11, Part 12.

Deliverables:
- Initial schema plan.
- Migration workflow.
- Tenant isolation structures.
- Audit-supporting tables.
- Data lifecycle foundations.

Dependencies:
- Auth, tenant, and permission decisions.
- Migration governance approval.

Risks:
- Schema drift.
- Missing tenant columns.
- Unsafe migrations.

Approval requirement: Owner approval before creating real migrations.

---

## Phase 4 - Backend Service Foundation

Goal: Implement backend API foundations with authority, validation, errors, observability, and rate limiting.

Required architecture references: Part 3, Part 8, Part 9, Part 11, Part 12.

Deliverables:
- API contract structure.
- Validation pattern.
- Error response pattern.
- Tenant context enforcement.
- Audit/logging redaction rules.

Dependencies:
- Database and auth foundations.

Risks:
- Business actions without authorization.
- Sensitive data in logs.

Approval requirement: Backend authority review required.

---

## Phase 5 - Frontend Shell And Dashboard Foundation

Goal: Build the frontend shell, navigation, layout, dashboard base, and permission-aware UI behavior.

Required architecture references: Part 3, Part 5, Part 9, Part 10, Part 11.

Deliverables:
- App shell.
- Routing/navigation.
- Layout system.
- Dashboard foundation.
- API client pattern.
- Permission-aware UI states.

Dependencies:
- Backend API contract pattern.
- Auth/session foundation.

Risks:
- Treating hidden UI as security.
- Building UI ahead of backend contracts.

Approval requirement: UI must preserve frontend non-authority rule.

---

## Phase 6 - Business Modules MVP

Goal: Implement the initial business module set according to Part 5 phasing.

Required architecture references: Part 5, Part 8, Part 9, Part 10, Part 11.

Deliverables:
- MVP module boundaries.
- Module contracts.
- CRM/finance/documents/dashboard foundations as approved.
- Module permissions.
- Module events and audit hooks.

Dependencies:
- Core backend, frontend, auth, tenant, and schema foundations.

Risks:
- Module coupling.
- Missing audit hooks.
- Inconsistent permission checks.

Approval requirement: Owner must approve MVP module scope before coding.

---

## Phase 7 - AI Orchestrator Foundation

Goal: Build the governed AI orchestration foundation without unsafe autonomous action.

Required architecture references: Part 1, Part 2, Part 3, Part 4, Part 5, Part 9, Part 11.

Deliverables:
- AI provider abstraction.
- Prompt management foundation.
- Business context builder.
- Tool registry skeleton.
- AI execution audit model.

Dependencies:
- Tenant, permission, audit, backend API foundation.

Risks:
- AI acting as superuser.
- Prompt/context leakage.
- Unregistered tool execution.

Approval requirement: AI safety review required.

---

## Phase 8 - RAG And Document Processing

Goal: Implement permission-aware document ingestion, indexing, retrieval, and citations.

Required architecture references: Part 3, Part 4, Part 5, Part 8, Part 9, Part 10, Part 11, Part 12.

Deliverables:
- Document metadata model.
- Ingestion pipeline.
- Embedding workflow.
- Permission-aware retrieval.
- Citation and source visibility.

Dependencies:
- File storage, document module, tenant permissions, audit, AI foundation.

Risks:
- Unauthorized retrieval.
- Sensitive document leakage.
- Missing deletion lifecycle.

Approval requirement: Security and permission review required before enabling retrieval.

---

## Phase 9 - Memory System

Goal: Implement scoped, reviewable, correctable, and deletable AI memory.

Required architecture references: Part 1, Part 3, Part 4, Part 8, Part 9, Part 10, Part 11.

Deliverables:
- Memory schema.
- Memory creation rules.
- Review/correction/deletion UI.
- Permission and scope enforcement.
- Memory audit behavior.

Dependencies:
- AI orchestrator, tenant permissions, privacy controls.

Risks:
- Storing secrets.
- Cross-tenant or cross-user memory leakage.
- Memory becoming unreviewable.

Approval requirement: Privacy review required.

---

## Phase 10 - Workflow Automation Foundation

Goal: Build governed workflow definitions, triggers, actions, runs, approvals, and audit.

Required architecture references: Part 1, Part 2, Part 5, Part 7, Part 8, Part 9, Part 10, Part 11, Part 12.

Deliverables:
- Workflow definition model.
- Trigger/condition/action model.
- Execution run model.
- Approval integration.
- Retry and failure handling.
- Safety boundaries.

Dependencies:
- Background jobs, audit, permissions, approvals, module contracts.

Risks:
- Unsafe mutation.
- Missing high-risk approvals.
- Secret exposure in workflow definitions or runs.

Approval requirement: High-risk automation review required.

---

## Phase 11 - Integration Hub Foundation

Goal: Implement external provider registry, OAuth, credentials, webhooks, retries, and integration audit.

Required architecture references: Part 2, Part 5, Part 6, Part 8, Part 9, Part 10, Part 11, Part 12.

Deliverables:
- Provider registry.
- OAuth flow pattern.
- Credential vault interface.
- Webhook ingestion boundary.
- Integration audit and retry behavior.

Dependencies:
- Secrets management, tenant permissions, backend API foundation, audit.

Risks:
- Credential leakage.
- Webhook spoofing.
- External provider failure handling gaps.

Approval requirement: Security review required before connecting real providers.

---

## Phase 12 - Billing And Subscription

Goal: Implement subscription, entitlements, payment-provider verification, and billing UI.

Required architecture references: Part 2, Part 5, Part 8, Part 9, Part 10, Part 11.

Deliverables:
- Subscription model.
- Entitlement enforcement.
- Provider webhook verification.
- Billing UI.
- Payment audit records.

Dependencies:
- Backend authorization, integration/webhook security, audit, environment configuration.

Risks:
- Frontend claiming payment truth.
- Incorrect entitlements.
- Financial data leakage.

Approval requirement: Payment/security review required.

---

## Phase 13 - Security Hardening

Goal: Harden the system before broader release.

Required architecture references: Part 1, Part 11, Part 12.

Deliverables:
- Threat-model review.
- Authorization test coverage.
- Secret redaction verification.
- Audit evidence review.
- Incident response readiness.
- Compliance readiness checklist.

Dependencies:
- Core features implemented.
- Test and observability foundations.

Risks:
- Late discovery of authorization flaws.
- Insufficient audit evidence.

Approval requirement: Owner/security signoff required.

---

## Phase 14 - Testing And QA

Goal: Validate frontend, backend, AI, RAG, workflow, integrations, billing, security, and performance.

Required architecture references: Part 11, Part 12.

Deliverables:
- Unit tests.
- Integration tests.
- Contract tests.
- Permission and tenant isolation tests.
- AI/RAG/workflow safety tests.
- Performance/load checks.
- Regression checklist.

Dependencies:
- Implemented features and stable contracts.

Risks:
- Insufficient tenant/security coverage.
- False confidence from UI-only tests.

Approval requirement: Test coverage review required before production deployment.

---

## Phase 15 - Deployment And Production Readiness

Goal: Prepare production deployment, observability, rollback, backups, and release governance.

Required architecture references: Part 11, Part 12.

Deliverables:
- Production environment setup.
- CI/CD release workflow.
- Observability dashboards.
- Error monitoring and alerting.
- Backup/restore verification.
- Rollback plan.
- Production readiness checklist.

Dependencies:
- Security hardening.
- QA completion.
- Environment and secret readiness.

Risks:
- Secret exposure.
- Weak rollback.
- Incomplete monitoring.
- Unverified backups.

Approval requirement: Final production readiness approval required.

---

## Final Phase Rule

Implementation can begin only after the owner explicitly says: "Start implementation".

