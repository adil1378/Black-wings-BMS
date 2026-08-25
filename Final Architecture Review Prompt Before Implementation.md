# FINAL ARCHITECTURE REVIEW PROMPT BEFORE IMPLEMENTATION

Document ID: EKB-P12-FINAL-ARCHITECTURE-REVIEW-PROMPT-BEFORE-IMPLEMENTATION-001

Parent Documents:
- EKB-P12-DEPLOYMENT-DEVOPS-TESTING-OBSERVABILITY-RELEASE-COMPLETION-SUMMARY-001
- EKB-P12-DEPLOYMENT-DEVOPS-TESTING-OBSERVABILITY-RELEASE-ARCHITECTURE-INDEX-001
- EKB-P11-SECURITY-PRIVACY-GOVERNANCE-COMPLIANCE-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Security Architect / Operations Architect / Data Architect / API Architect / Frontend Architect

Classification: Final Architecture Review Prompt / Implementation Gate Document

Priority: Critical

---

# 1. Purpose

This document defines the final Codex review prompt to be used after completing Part 12 and before any implementation begins.

This document captures what Codex must verify, preserve, and challenge across the full architecture set before the project owner explicitly authorizes implementation.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Implementation must begin only after the full architecture set is internally coherent and the non-negotiable trust boundaries remain intact across product, data, workflow, provider, AI, client, security, and operations layers.

---

# 3. Scope

This document covers:
- the final review focus before implementation
- the cross-part rules that must remain intact
- architecture drift risks to watch
- the final implementation gate reminder

---

# 4. Non-Scope

This document does not define implementation tasks, coding order details, or technical tickets.

Implementation comes later only after explicit approval.

---

# 5. Required Final Review Focus

Before implementation begins, Codex should confirm:
- tenant isolation remains consistent across frontend, APIs, data, workflows, providers, files, RAG, and AI memory
- backend authorization remains authoritative across every action surface
- workflow, communication, approval, and provider lifecycle states remain semantically explicit across data, APIs, and UI
- secrets remain isolated across build, runtime, logs, workflows, AI, and providers
- AI remains governed, evidence-aware, and non-authoritative
- release, backup, rollback, and observability architecture reinforce rather than weaken the trust model

These checks are required so implementation starts from a stable architecture rather than from scattered good intentions.

---

# 6. Cross-Part Risks To Watch

Codex should explicitly watch for:
- implementation shortcuts that collapse lifecycle meaning
- thin API or UI layers that bypass policy or reveal unsafe state
- provider integrations that blur requested versus confirmed outcome
- workflow implementations that treat retries or triggers as authority
- deletion and retention implementations that ignore derived data such as embeddings or memory
- observability or debugging practices that leak secrets or private content

These are the main drift paths from architecture into unsafe implementation.

---

# 7. Final Implementation Gate

Implementation remains locked until the project owner explicitly says:

"Start implementation"

Even after that phrase is given, Codex should still begin implementation in a controlled order that respects:
- architecture review completeness
- dependency-aware phasing
- skeleton-first and foundation-first delivery
- migration and environment safety
- module-by-module and workflow-safe rollout

The architecture set is the implementation guardrail, not optional background reading.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

No implementation may begin safely until the full architecture set is reviewed as one connected system and the project owner explicitly authorizes implementation with the exact phrase "Start implementation."

---

END OF DOCUMENT

Document Reference:
EKB-P12-FINAL-ARCHITECTURE-REVIEW-PROMPT-BEFORE-IMPLEMENTATION-001
