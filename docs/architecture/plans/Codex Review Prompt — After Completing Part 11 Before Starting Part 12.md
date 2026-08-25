# CODEX REVIEW PROMPT — AFTER COMPLETING PART 11 / BEFORE STARTING PART 12

Document ID: EKB-P11-CODEX-REVIEW-PROMPT-BEFORE-PART-12-001

Parent Documents:
- EKB-P11-SECURITY-PRIVACY-GOVERNANCE-COMPLIANCE-COMPLETION-SUMMARY-001
- EKB-P11-SECURITY-PRIVACY-GOVERNANCE-COMPLIANCE-ARCHITECTURE-INDEX-001
- EKB-P10-FRONTEND-UI-UX-CLIENT-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Operations Architect / Security Architect

Classification: Architecture Review Prompt / Transition Control Document

Priority: High

---

# 1. Purpose

This document defines the Codex review prompt to be used after completing Part 11 and before starting Part 12.

This document captures what Codex must verify, preserve, and carry forward from the Security, Privacy, Governance & Compliance Architecture into the Deployment, DevOps, Testing, Observability & Release Architecture.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Part 12 must operationalize the controls defined in earlier parts rather than weakening them for convenience. Deployment and release architecture must preserve tenant isolation, secret management, workflow durability, provider safety, API semantics, and observability for governed state.

---

# 3. Scope

This document covers:
- the required review focus after Part 11
- the security and governance rules that must carry into Part 12
- cross-part risks Codex must watch for
- the transition rule before continuing

---

# 4. Non-Scope

This document does not define Part 12 documents or implementation details.

Implementation comes later only after explicit approval.

---

# 5. Required Codex Review Focus

Before starting Part 12, Codex should confirm:
- secret management remains outside normal app and log surfaces
- deployment and runtime design must preserve tenant and provider safety
- workflow durability and approval traces require reliable backup and observability
- AI, RAG, and memory controls require operational support for testing and monitoring
- compliance readiness depends on release, logging, and recovery practices matching architecture

These checks are required so that Part 12 does not erode the governance and security model during operationalization.

---

# 6. Cross-Part Risks To Watch

Codex should explicitly watch for:
- deployment shortcuts that leak secrets
- observability designs that capture unsafe payloads
- release processes that ignore migration and rollback impact on workflow and provider state
- testing strategies that ignore lifecycle and approval semantics
- backup strategies that ignore deletion governance and privacy controls

These are architecture drift risks and must be prevented during Part 12 generation.

---

# 7. Transition Rule Into Part 12

When Part 12 begins, Codex must preserve the following:
- operational systems must reinforce security boundaries
- observability must be useful without leaking secrets or private derived data
- release and rollback plans must preserve workflow and provider state integrity
- testing must verify security and lifecycle semantics, not only happy paths
- backup and recovery design must remain aligned with deletion and retention governance

Part 12 must extend these rules into deployment and operations architecture rather than treating them as optional implementation details.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Before generating Part 12, Codex must carry forward every Part 11 rule that protects identity, tenant isolation, secret safety, provider trust, workflow governance, AI privacy, and compliance evidence so operational architecture strengthens rather than weakens the platform.

---

END OF DOCUMENT

Document Reference:
EKB-P11-CODEX-REVIEW-PROMPT-BEFORE-PART-12-001
