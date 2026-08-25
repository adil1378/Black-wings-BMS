# CODEX REVIEW PROMPT — AFTER COMPLETING PART 8 / BEFORE STARTING PART 9

Document ID: EKB-P8-CODEX-REVIEW-PROMPT-BEFORE-PART-9-001

Parent Documents:
- EKB-P8-DATA-DATABASE-STORAGE-SCHEMA-COMPLETION-SUMMARY-001
- EKB-P8-DATA-DATABASE-STORAGE-SCHEMA-ARCHITECTURE-INDEX-001
- EKB-P7-AUTOMATION-PLATFORM-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Backend Architect / Data Architect

Classification: Architecture Review Prompt / Transition Control Document

Priority: High

---

# 1. Purpose

This document defines the Codex review prompt to be used after completing Part 8 and before starting Part 9.

This document captures what Codex must verify, preserve, and carry forward from the Data, Database, Storage & Schema Architecture into the API, Backend Service & Contract Architecture.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Part 9 must use the data trust foundation defined in Part 8 rather than bypassing it. API and backend service contracts must expose governed access to durable truth without weakening tenant isolation, workflow durability, provider uncertainty, or secret separation.

---

# 3. Scope

This document covers:
- the required review focus after Part 8
- the data-architecture rules that must carry into Part 9
- cross-part risks Codex must watch for
- the transition rule before continuing

---

# 4. Non-Scope

This document does not define Part 9 documents or implementation details.

Implementation comes later only after explicit approval.

---

# 5. Required Codex Review Focus

Before starting Part 9, Codex should confirm:
- business workspace remains the primary tenant boundary
- backend authorization remains distinct from auth identity
- workflow definitions, versions, runs, and steps require exact API-safe representations
- provider secrets remain references and never cross service or client boundaries directly
- communication lifecycle and provider uncertainty require explicit API semantics
- AI request, memory, and RAG structures require scoped and reviewable service contracts
- analytics remains derivative rather than authoritative

These checks are required so that Part 9 service and API design does not flatten the governance built into Part 8.

---

# 6. Cross-Part Risks To Watch

Codex should explicitly watch for:
- exposing raw secret-bearing integration structures through APIs
- collapsing draft, approval, pending, uncertain, and confirmed states into oversimplified response models
- allowing frontend-visible fields to become de facto authority
- failing to preserve exact workflow version and approval linkage in service contracts
- exposing AI memory or RAG artifacts without scope and provenance controls

These are architecture drift risks and must be prevented during Part 9 generation.

---

# 7. Transition Rule Into Part 9

When Part 9 begins, Codex must preserve the following:
- API and backend services expose governed views of durable truth
- service boundaries must respect module ownership and provider safety
- workflow and communication APIs must preserve lifecycle meaning
- integration service contracts must preserve secret isolation and provider-confirmed truth
- request validation and response safety must reinforce the durable governance model

Part 9 must extend these rules into service and API architecture rather than treating them as optional implementation concerns.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Before generating Part 9, Codex must carry forward every Part 8 rule that makes durable data, workflow state, approval integrity, provider references, AI governance, and privacy lifecycle enforceable so that service contracts do not weaken the platform's trust foundation.

---

END OF DOCUMENT

Document Reference:
EKB-P8-CODEX-REVIEW-PROMPT-BEFORE-PART-9-001
