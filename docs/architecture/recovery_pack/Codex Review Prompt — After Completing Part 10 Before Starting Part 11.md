# CODEX REVIEW PROMPT — AFTER COMPLETING PART 10 / BEFORE STARTING PART 11

Document ID: EKB-P10-CODEX-REVIEW-PROMPT-BEFORE-PART-11-001

Parent Documents:
- EKB-P10-FRONTEND-UI-UX-CLIENT-COMPLETION-SUMMARY-001
- EKB-P10-FRONTEND-UI-UX-CLIENT-ARCHITECTURE-INDEX-001
- EKB-P9-API-BACKEND-SERVICE-CONTRACT-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Security Architect / Frontend Architect

Classification: Architecture Review Prompt / Transition Control Document

Priority: High

---

# 1. Purpose

This document defines the Codex review prompt to be used after completing Part 10 and before starting Part 11.

This document captures what Codex must verify, preserve, and carry forward from the Frontend, UI/UX & Client Architecture into the Security, Privacy, Governance & Compliance Architecture.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Part 11 must secure the experiences defined in Part 10 without weakening usability or misidentifying the frontend as authority. Security and privacy architecture must reinforce the governance already present across the UI, APIs, workflows, providers, and AI surfaces.

---

# 3. Scope

This document covers:
- the required review focus after Part 10
- the client-architecture rules that must carry into Part 11
- cross-part risks Codex must watch for
- the transition rule before continuing

---

# 4. Non-Scope

This document does not define Part 11 documents or implementation details.

Implementation comes later only after explicit approval.

---

# 5. Required Codex Review Focus

Before starting Part 11, Codex should confirm:
- frontend remains a presentation layer, not authority
- permission-aware UI remains subordinate to backend policy
- client-visible lifecycle states preserve approval and provider uncertainty correctly
- AI Workspace UX does not overexpose memory, RAG, or provider-linked capability
- notifications, approvals, and file experiences remain privacy-aware
- accessibility and responsive patterns are preserved while adding stronger security controls

These checks are required so that Part 11 strengthens the platform without rewriting the client architecture into fear-driven or usability-breaking patterns.

---

# 6. Cross-Part Risks To Watch

Codex should explicitly watch for:
- security rules that assume the frontend can enforce critical authority
- privacy controls that ignore AI and file-derived data paths
- governance models that fail to account for approval UI and workflow visibility
- client experiences leaking restricted context through convenience summaries
- motion, charts, or dashboards exposing more than they should under weak role filters

These are architecture drift risks and must be prevented during Part 11 generation.

---

# 7. Transition Rule Into Part 11

When Part 11 begins, Codex must preserve the following:
- backend remains the authority boundary
- frontend must remain permission-aware but non-authoritative
- workflow, approval, provider, and AI semantics must remain visible and secure
- privacy and compliance rules must include source and derived data, not only database rows
- usability and security must reinforce rather than sabotage each other

Part 11 must extend these rules into security, privacy, and compliance architecture rather than treating the client as an afterthought or as the enforcement layer.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Before generating Part 11, Codex must carry forward every Part 10 rule that preserves lifecycle accuracy, permission-aware presentation, AI transparency, responsive usability, and accessibility so security and compliance architecture strengthens the product without corrupting the client truth model.

---

END OF DOCUMENT

Document Reference:
EKB-P10-CODEX-REVIEW-PROMPT-BEFORE-PART-11-001
