# CODEX REVIEW PROMPT — AFTER COMPLETING PART 7 / BEFORE STARTING PART 8

Document ID: EKB-P7-CODEX-REVIEW-PROMPT-BEFORE-PART-8-001

Parent Documents:
- EKB-P7-AUTOMATION-PLATFORM-COMPLETION-SUMMARY-001
- EKB-P7-AUTOMATION-PLATFORM-ARCHITECTURE-INDEX-001
- EKB-P6-COMMUNICATION-INTEGRATIONS-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Automation Architect / Data Architect

Classification: Architecture Review Prompt / Transition Control Document

Priority: High

---

# 1. Purpose

This document defines the Codex review prompt to be used after completing Part 7 and before starting Part 8.

This document captures what Codex must verify, preserve, and carry forward from the Automation Platform Architecture into the Data, Database, Storage & Schema Architecture.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Part 8 must model workflow and integration data in a way that preserves the governance already defined in Parts 6 and 7. Data architecture must reinforce workflow durability, approval integrity, provider safety, and tenant isolation rather than weaken them.

---

# 3. Scope

This document covers:
- the required review focus after Part 7
- the workflow-related rules that must carry into Part 8
- cross-part risks Codex must watch for
- the transition rule before continuing

---

# 4. Non-Scope

This document does not define Part 8 documents or implementation details.

Implementation comes later only after explicit approval.

---

# 5. Required Codex Review Focus

Before starting Part 8, Codex should confirm:
- workflow definitions, versions, runs, and steps require durable data models
- approval state must bind to exact workflow or action snapshots
- secret values must not enter workflow definition or run state
- provider-backed action outcomes must preserve pending, uncertain, and confirmed states
- retry and idempotency need durable supporting data
- event and trigger trust must remain tenant-scoped and reviewable
- AI-drafted workflows remain distinguishable from active approved workflows

These checks are required so that Part 8 data architecture does not flatten automation governance into weak generic storage.

---

# 6. Cross-Part Risks To Watch

Codex should explicitly watch for:
- storing secrets inside workflow definitions or run records
- collapsing draft, active, versioned, and archived workflow states
- losing exact run-to-version binding
- flattening provider uncertainty into boolean success fields
- failing to preserve approval binding and audit traceability
- treating retries or background job attempts as the durable source of workflow truth

These are architecture drift risks and must be prevented during Part 8 generation.

---

# 7. Transition Rule Into Part 8

When Part 8 begins, Codex must preserve the following:
- durable truth belongs in PostgreSQL, not transient worker state
- workflow state requires explicit lifecycle representation
- provider-backed workflow steps require explicit uncertain-state representation
- communication send lifecycle must remain distinct in data modeling
- idempotency and recovery need explicit durable support

Part 8 must extend these rules into data architecture rather than treating them as optional implementation details.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Before generating Part 8, Codex must carry forward every Part 7 rule that requires durable workflow, approval, retry, provider, and audit state so that the data architecture becomes the trust foundation for automation rather than a weak afterthought.

---

END OF DOCUMENT

Document Reference:
EKB-P7-CODEX-REVIEW-PROMPT-BEFORE-PART-8-001
