# CODEX REVIEW PROMPT — AFTER COMPLETING PART 6 / BEFORE STARTING PART 7

Document ID: EKB-P6-CODEX-REVIEW-PROMPT-BEFORE-PART-7-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-COMPLETION-SUMMARY-001
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-OVERVIEW-001
- EKB-P5-BUSINESS-MODULES-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Automation Architect / Integration Architect

Classification: Architecture Review Prompt / Transition Control Document

Priority: High

---

# 1. Purpose

This document defines the Codex review prompt to be used after completing Part 6 and before starting Part 7.

This document captures what Codex must verify, preserve, and carry forward from the Communication & Integrations Architecture into the Automation Platform Architecture.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Part 7 must build on Part 6, not bypass it. Automation architecture must treat integrations and communication as governed external-action boundaries, not as simple triggers and actions without trust, approval, or provider-confirmation rules.

---

# 3. Scope

This document covers:
- the required review focus after Part 6
- the architecture rules that must carry into Part 7
- cross-part risks Codex must watch for
- the transition rule before continuing

---

# 4. Non-Scope

This document does not define Part 7 documents or implementation details.

Implementation comes later only after explicit approval.

---

# 5. Required Codex Review Focus

Before starting Part 7, Codex should confirm:
- Integration Hub remains the mandatory path for provider-backed actions
- workflow triggers from providers require verification and normalization first
- approval-aware communication rules remain intact
- provider scope is not confused with workflow authorization
- AI tool exposure for providers remains constrained
- uncertain provider state is not treated as successful workflow completion
- secret references remain outside workflow definitions and run state

These checks are required so that Part 7 does not accidentally weaken Part 6 governance.

---

# 6. Cross-Part Risks To Watch

Codex should explicitly watch for:
- treating webhook payloads as direct workflow triggers without verification
- allowing workflows to send external communication without draft and approval controls
- allowing workflow actions to access provider secrets directly
- assuming provider connection validity without lifecycle checks
- allowing AI-generated workflows to bypass provider safety
- flattening provider uncertainty into workflow success status

These are architecture drift risks and must be prevented during Part 7 generation.

---

# 7. Transition Rule Into Part 7

When Part 7 begins, Codex must preserve the following:
- triggers are not authorization
- provider-backed actions remain module-owned and integration-governed
- high-risk external side effects remain approval-aware
- retry and idempotency rules must account for provider-side duplication risk
- workflow failure architecture must include provider uncertainty and reconciliation behavior

Part 7 must extend these rules, not restate them weakly or ignore them.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Before generating Part 7, Codex must carry forward every Part 6 rule that protects provider trust, secret safety, communication approvals, and provider-confirmed truth so that automation architecture cannot bypass integration governance.

---

END OF DOCUMENT

Document Reference:
EKB-P6-CODEX-REVIEW-PROMPT-BEFORE-PART-7-001
