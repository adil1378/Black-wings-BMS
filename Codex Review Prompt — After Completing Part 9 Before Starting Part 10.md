# CODEX REVIEW PROMPT — AFTER COMPLETING PART 9 / BEFORE STARTING PART 10

Document ID: EKB-P9-CODEX-REVIEW-PROMPT-BEFORE-PART-10-001

Parent Documents:
- EKB-P9-API-BACKEND-SERVICE-CONTRACT-COMPLETION-SUMMARY-001
- EKB-P9-API-BACKEND-SERVICE-CONTRACT-ARCHITECTURE-INDEX-001
- EKB-P8-DATA-DATABASE-STORAGE-SCHEMA-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Frontend Architect / API Architect

Classification: Architecture Review Prompt / Transition Control Document

Priority: High

---

# 1. Purpose

This document defines the Codex review prompt to be used after completing Part 9 and before starting Part 10.

This document captures what Codex must verify, preserve, and carry forward from the API, Backend Service & Contract Architecture into the Frontend, UI/UX & Client Architecture.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Part 10 must consume the governed contracts defined in Part 9 rather than inventing client-side authority. Frontend architecture must reflect backend lifecycle semantics, tenant context, approval state, provider uncertainty, and response safety accurately.

---

# 3. Scope

This document covers:
- the required review focus after Part 9
- the contract rules that must carry into Part 10
- cross-part risks Codex must watch for
- the transition rule before continuing

---

# 4. Non-Scope

This document does not define Part 10 documents or implementation details.

Implementation comes later only after explicit approval.

---

# 5. Required Codex Review Focus

Before starting Part 10, Codex should confirm:
- frontend is not authority
- APIs preserve lifecycle meaning for workflows, communications, approvals, and provider uncertainty
- clients must consume exact workflow and approval state rather than infer it loosely
- secret-bearing or unsafe internal fields are not part of client contracts
- file, AI, RAG, and integration contracts remain scoped and response-safe
- asynchronous and pending work is represented accurately to the client

These checks are required so that Part 10 UX and state management do not weaken the backend contract model.

---

# 6. Cross-Part Risks To Watch

Codex should explicitly watch for:
- frontend behavior assuming provider request equals confirmed outcome
- UI treating workflow draft and active state as interchangeable
- client-side logic becoming a hidden authorization layer
- approval interfaces that fail to respect exact reviewed-snapshot semantics
- AI and search surfaces exposing more than backend contracts allow

These are architecture drift risks and must be prevented during Part 10 generation.

---

# 7. Transition Rule Into Part 10

When Part 10 begins, Codex must preserve the following:
- client architecture consumes backend contracts, not raw data assumptions
- UI states must reflect workflow, communication, and payment lifecycle meaning
- error handling must respect contract error semantics
- provider and approval uncertainty must remain visible where contractually relevant
- permission-aware UI must remain subordinate to backend authorization

Part 10 must extend these rules into frontend and client architecture rather than inventing client-side authority or semantic shortcuts.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Before generating Part 10, Codex must carry forward every Part 9 rule that makes backend and API contracts tenant-safe, lifecycle-accurate, provider-safe, approval-aware, and response-safe so that the frontend architecture consumes truth rather than inventing it.

---

END OF DOCUMENT

Document Reference:
EKB-P9-CODEX-REVIEW-PROMPT-BEFORE-PART-10-001
