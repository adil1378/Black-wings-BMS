# 6.12 — RAZORPAY INTEGRATION ARCHITECTURE

Document ID: EKB-P6-RAZORPAY-INTEGRATION-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
- EKB-P6-API-KEY-PROVIDER-CONNECTION-ARCHITECTURE-001
- EKB-P6-WEBHOOK-VERIFICATION-ARCHITECTURE-001
- EKB-P6-WEBHOOK-EVENT-NORMALIZATION-ARCHITECTURE-001
- EKB-P6-PROVIDER-HEALTH-FAILURE-HANDLING-ARCHITECTURE-001
- EKB-P2-ADR-023-PAYMENTS
- EKB-P5-FINANCE-MODULE-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / Integration Architect / Finance Domain Architect / Security Architect / Backend Architect

Classification: Provider-Specific Integration Architecture / Payment Integration Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture for the Razorpay integration as the Phase 1 payment provider direction for the platform.

This document explains how Razorpay should be integrated through the Integration Hub for payment-related workflows while preserving provider-verified truth, tenant isolation, financial safety, auditability, and secret protection.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Razorpay events and payment responses may inform platform state, but they do not bypass the platform's finance and billing governance. Payment truth must remain backend-verified and provider-confirmed before it is treated as settled business truth.

---

# 3. Scope

This document covers:
- the role of Razorpay in the platform
- connection and credential direction
- webhook and payment-event handling direction
- relationships to Billing, Finance, approvals, audit, and failure handling
- future evolution constraints

---

# 4. Non-Scope

This document does not define checkout implementation, exact provider API fields, taxation rules, or production payment flows.

Implementation comes later only after explicit approval.

---

# 5. Role Of Razorpay

Razorpay is the Phase 1 payment provider for the platform's current market direction.

Its architecture role may include:
- payment collection for platform billing flows
- payment-state confirmation for approved finance-related processes where applicable
- provider-backed transaction identifiers for reconciliation
- webhook-based payment status signaling

Razorpay is a payment truth source for provider-confirmed payment events, but it does not own the internal business interpretation of those events.

---

# 6. Connection And Secret Direction

Razorpay connectivity should be governed as a high-risk provider connection.

The architecture must preserve:
- dedicated credential safety
- no raw key exposure to frontend or AI
- explicit tenant or platform ownership depending on use case
- revocation and rotation support
- strong audit visibility for connection changes

Payment provider credentials require elevated care because they may authorize financial operations.

---

# 7. Webhook And Verification Relationship

Razorpay webhook input must follow strict verification and normalization rules.

The platform must ensure:
- provider authenticity is verified
- payment events are normalized into internal meanings
- duplicate or delayed callbacks do not create duplicate financial effects
- pending, failed, and confirmed payment states remain distinguishable

Provider callbacks must not directly mutate finance or billing state without backend-governed reconciliation.

---

# 8. Relationship To Billing And Finance

Razorpay primarily affects:
- Billing And Subscription for platform-commercial payment truth
- Finance for finance-aware visibility and reconciliation where required

The architecture must preserve:
- separation between provider signals and internal billing or finance business state
- clear mapping from provider events to internal status changes
- approval and audit visibility for high-risk follow-up actions

Razorpay should provide confirmed payment evidence, not uncontrolled business authority.

---

# 9. Approval, Audit, And Notification Relationship

Important Razorpay-related events should be auditable:
- payment initiation requests
- provider callback verification outcomes
- payment success or failure normalization
- refund or dispute-relevant events where in scope
- credential and connection changes

Notifications may be relevant for:
- payment success or failure visibility
- repeated provider verification failures
- credential problems
- finance review requirements

Approval may be relevant for certain refund or sensitive operational actions in later phases.

---

# 10. Failure Behavior

Important failure cases include:
- payment initiated but provider confirmation delayed
- webhook delivery failure
- duplicate callback
- provider availability issue
- mismatch between internal expected amount and provider event meaning
- credential invalidation

The architecture must fail safely by:
- preserving explicit pending or uncertain payment state
- preventing duplicate financial effects
- requiring review for mismatched provider signals
- surfacing unresolved payment issues to the right module owners

---

# 11. Future Expansion

This architecture should support:
- more advanced reconciliation
- refund and dispute workflows
- subscription lifecycle coordination
- broader finance analytics

Future expansion must preserve provider-confirmed payment truth and strict financial safety.

---

# 12. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Razorpay integration must be governed as a high-risk payment boundary where provider-confirmed events inform internal finance and billing state only through verified, normalized, idempotent, and auditable backend-controlled processes.

---

END OF DOCUMENT

Document Reference:
EKB-P6-RAZORPAY-INTEGRATION-ARCHITECTURE-001
