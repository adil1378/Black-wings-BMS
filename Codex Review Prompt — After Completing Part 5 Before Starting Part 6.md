# CODEX REVIEW PROMPT — AFTER COMPLETING PART 5 / BEFORE STARTING PART 6

Document ID: EKB-P5-CODEX-REVIEW-PROMPT-BEFORE-PART-6-001

Parent Documents:
- EKB-P5-BUSINESS-MODULES-COMPLETION-SUMMARY-001
- EKB-P5-BUSINESS-MODULES-ARCHITECTURE-INDEX-001
- EKB-P4-AI-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Integration Architect / Module Architect

Classification: Architecture Review Prompt / Transition Control Document

Priority: High

---

# 1. Purpose

This document defines the Codex review prompt to be used after completing Part 5 and before starting Part 6.

This document captures what Codex must verify, preserve, and carry forward from the Business Modules Architecture into the Communication & Integrations Architecture.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Part 6 must preserve module ownership. Integration and communication architecture must enable modules safely without turning providers or communication channels into hidden cross-module authority paths.

---

# 3. Scope

This document covers:
- required review focus after Part 5
- rules to carry into Part 6
- cross-part risks to watch

---

# 4. Non-Scope

This document does not define Part 6 documents or implementation details.

Implementation comes later only after explicit approval.

---

# 5. Required Codex Review Focus

Before starting Part 6, Codex should confirm:
- module ownership remains explicit
- communication actions remain module-aware and approval-aware
- provider actions will not bypass module or workflow rules
- AI tool exposure remains explicit and minimal
- notifications and audit remain cross-module but governance-owned

These checks are required so Part 6 extends module boundaries safely.

---

# 6. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Before generating Part 6, Codex must carry forward Part 5 module ownership, approval, AI, and tenant-isolation rules so communication and integrations never become hidden authority bypasses.

---

END OF DOCUMENT

Document Reference:
EKB-P5-CODEX-REVIEW-PROMPT-BEFORE-PART-6-001
