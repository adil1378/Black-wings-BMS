# CODEX IMPLEMENTATION RULES

Project: AI Business Operating System / Black Wings

Purpose: Define how Codex must behave during implementation after the owner explicitly unlocks implementation.

Current status: Implementation is locked.

---

## 1. Implementation Start Rule

Codex must not implement anything until the project owner explicitly says:

"Start implementation"

Before that phrase is given, Codex may only inspect, review, organize, plan, and write documentation requested by the owner.

---

## 2. General Codex Behavior During Implementation

Codex must:

- Read relevant architecture documents before changing files.
- Follow the implementation phase plan.
- Keep changes scoped to the approved phase.
- Preserve existing user work.
- Explain significant changes briefly.
- Verify work with tests or checks where available.
- Stop and ask for approval before high-risk or ambiguous changes.
- Never bypass architecture rules for speed.

Codex must not:

- Treat AI as a superuser.
- Treat frontend state as authority.
- Create hidden business behavior outside documented modules.
- Introduce secrets into files, logs, examples, memory, or generated outputs.
- Create destructive scripts or migrations without explicit approval.

---

## 3. Rules For Changing Files

Codex must:

- Prefer small, reviewable changes.
- Use existing project patterns.
- Avoid unrelated refactors.
- Avoid renaming files unless requested.
- Avoid deleting files unless explicitly approved.
- Keep documentation and implementation changes separate when possible.

Codex must preserve:

- Architecture document sequence.
- Tenant boundary rules.
- Backend authority.
- Auditability.
- Permission enforcement.

---

## 4. Rules For Migrations

Codex must:

- Create migrations only after migration work is approved.
- Make migrations deterministic and reversible where practical.
- Preserve tenant isolation.
- Include audit-supporting structures where required.
- Avoid destructive schema changes without explicit approval.
- Never include real secrets or credentials in migrations.

Codex must not:

- Create SQL before implementation is unlocked.
- Alter production data directly.
- Rely on frontend behavior for database security.

---

## 5. Rules For API Creation

Codex must:

- Follow backend service boundary architecture.
- Use backend authorization middleware.
- Resolve tenant context server-side.
- Validate all inputs.
- Return consistent error responses.
- Redact secrets and sensitive fields.
- Add audit hooks for business-significant actions.
- Keep API contracts compatible and versioned where required.

Codex must not:

- Create APIs that trust frontend permissions.
- Expose provider secrets.
- Expose cross-tenant data.
- Let AI tool calls bypass API authorization.

---

## 6. Rules For Frontend Creation

Codex must:

- Use the accepted frontend stack.
- Build permission-aware UI as an experience layer only.
- Use backend APIs as the source of business truth.
- Handle loading, empty, and error states.
- Keep accessibility and responsive behavior in scope.
- Avoid exposing secrets or privileged provider data in frontend payloads.

Codex must not:

- Implement frontend-only authorization.
- Store payment truth in client state.
- Store secrets in browser storage.
- Let hidden buttons replace backend enforcement.

---

## 7. Rules For Testing

Codex must:

- Add tests proportional to risk.
- Prioritize tenant isolation, authorization, backend contracts, and audit behavior.
- Test high-risk workflow approvals.
- Test RAG permission filtering.
- Test memory review/correction/deletion behavior.
- Test payment provider verification logic.
- Test secret redaction in logs and responses.

Codex must report when tests cannot be run.

---

## 8. Rules For Secrets

Secrets must never appear in:

- Logs.
- Audit records.
- AI memory.
- RAG chunks or embeddings.
- Workflow definitions.
- Workflow runs.
- Frontend payloads.
- Source-controlled files.
- Test snapshots.
- Error messages.

Codex must use placeholders only in examples and must clearly mark them as placeholders.

---

## 9. Rules For Audit And Logging

Codex must:

- Log important business actions.
- Preserve actor, workspace, target, action, and result where appropriate.
- Redact secrets and sensitive content.
- Avoid logging raw prompts, documents, credentials, or payment payloads unless explicitly approved and safely redacted.
- Keep audit evidence immutable where required by architecture.

---

## 10. Rules For AI Tools

Codex must:

- Use a registered AI tool model.
- Scope AI tools by tenant, user, permission, and module.
- Require backend authorization before tool execution.
- Require approval for high-risk AI actions.
- Record AI action intent, outcome, and relevant audit metadata.
- Keep AI explainable to the user where required.

Codex must not:

- Let AI bypass permissions.
- Let AI directly mutate business state without registered tool contracts.
- Let AI access secrets.
- Let AI call integrations outside consent and provider rules.

---

## 11. Rules For RAG And Memory

RAG must:

- Be permission-aware.
- Filter by business workspace.
- Respect document visibility and classification.
- Support deletion/lifecycle rules.
- Provide source/citation behavior where required.

Memory must:

- Be scoped.
- Be reviewable.
- Be correctable.
- Be deletable.
- Avoid secrets and unauthorized sensitive data.

Codex must not implement RAG or memory before tenant, permission, document metadata, audit, and deletion foundations exist.

---

## 12. Rules For Workflow Automation

Codex must:

- Keep workflow definitions tenant-owned.
- Validate triggers, conditions, and actions.
- Use registered actions only.
- Require approval for high-risk actions.
- Preserve run history and audit records.
- Prevent secrets from being embedded in definitions or runs.
- Respect module permissions.

Codex must not:

- Build unsafe autonomous mutation.
- Bypass human approvals.
- Let AI-generated workflows execute without validation.

---

## 13. Rules For Approvals

Approval is required for:

- High-risk workflow actions.
- Financial/payment-impacting changes.
- External communication actions that affect customers.
- Bulk destructive actions.
- Integration credential changes.
- Production deployment.
- Security-sensitive changes.
- Migration changes with destructive potential.

Codex must make approval requirements visible in implementation notes.

---

## 14. Rules For Deployment

Codex must:

- Follow environment separation.
- Keep secrets outside source control.
- Use CI/CD checks.
- Preserve rollback strategy.
- Verify backup/restore requirements.
- Ensure observability is in place.
- Redact logs and alerts.

Codex must not:

- Deploy to production without explicit approval.
- Create pipelines that expose secrets.
- Skip production readiness checks.

---

## 15. Final Rule

Implementation remains locked until the owner explicitly says:

"Start implementation"

After implementation is unlocked, Codex must still follow the architecture, phase plan, security rules, approval model, and tenant boundary rules without exception.

