# 6.18 — MESSAGE DRAFT / SEND REQUEST / SENT MESSAGE ARCHITECTURE

Document ID: EKB-P6-MESSAGE-DRAFT-SEND-REQUEST-SENT-MESSAGE-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-EXTERNAL-COMMUNICATION-SAFETY-ARCHITECTURE-001
- EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
- EKB-P6-WEBHOOK-EVENT-NORMALIZATION-ARCHITECTURE-001
- EKB-P5-BUSINESS-MODULES-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: Communication Architect / Product Architect / Backend Architect / Security Architect / Data Architect

Classification: Communication Lifecycle Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of the external message lifecycle from draft to send request to provider-confirmed sent message.

This document explains how communication state must remain durable, reviewable, and semantically distinct across preparation, authorization, execution, and outcome stages.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Draft, send request, and sent message are not the same thing. The platform must model them separately so that communication intent, approval state, provider execution, and provider-confirmed outcome are never collapsed into one ambiguous status.

---

# 3. Scope

This document covers:
- the message lifecycle stages
- relationships to approval, provider execution, audit, notifications, AI, and workflows
- failure and reconciliation behavior

---

# 4. Non-Scope

This document does not define final message schemas, transport payloads, or UI composition behavior.

Implementation comes later only after explicit approval.

---

# 5. Draft Stage Direction

The draft stage represents content that is prepared but not yet authorized for external send.

Drafts may originate from:
- manual user creation
- AI-assisted drafting
- workflow-assisted preparation
- CRM or operational context generation

Draft status must preserve:
- author or source context
- tenant ownership
- channel intent
- recipient intent
- content versioning direction

Draft existence does not imply permission to send.

---

# 6. Send Request Stage Direction

A send request represents a governed request to execute an external communication action.

The send request stage should preserve:
- the exact draft snapshot being requested for send
- the actor or system requesting execution
- channel and provider intent
- approval state where required
- pre-send validation status

A send request is still not the same as a sent message. It is a controlled transition request.

---

# 7. Sent Message Stage Direction

A sent message state should exist only when the provider execution outcome has reached the threshold of provider-confirmed sent semantics defined by the platform.

This distinction is critical because:
- provider acceptance may differ from delivery
- provider receipt may differ from final customer visibility
- provider uncertainty may still exist after request execution

The platform should preserve additional outcome detail where needed, but it must not claim "sent" prematurely.

---

# 8. Approval And Snapshot Binding

If approval is required, approval must bind to the exact send-request snapshot.

That means:
- recipient context cannot change silently
- content cannot change silently
- provider or channel cannot change silently
- attachment set or linked content cannot change silently

If the snapshot changes materially, the approval relationship must be reevaluated.

---

# 9. AI And Workflow Relationship

AI may help generate drafts, and workflows may generate or request sends, but:
- AI-generated drafts remain drafts
- workflow-generated send requests remain send requests
- neither AI nor workflows can redefine "sent" status
- approval requirements remain active
- provider-confirmed outcome remains authoritative

This protects the communication lifecycle from automation shortcuts.

---

# 10. Audit And Notification Relationship

Important message lifecycle transitions should be auditable:
- draft created
- draft revised
- send requested
- approval requested
- approval granted or denied
- provider-confirmed sent
- provider failure or uncertain state

Notifications may be relevant for:
- approval requests
- failed sends
- message outcome changes
- inbound replies linked to prior outbound communication

---

# 11. Failure Behavior

Important failure cases include:
- invalid send request
- approval denied
- provider accepted request but final status uncertain
- duplicate send attempt
- provider outage after send request
- content mutated after approval

The system must preserve durable message state and avoid collapsing failures or uncertainties into false sent status.

---

# 12. Future Expansion

This lifecycle architecture should support:
- multi-channel messaging
- advanced delivery-state tracking
- communication analytics
- conversation threading

Future expansion must preserve the semantic separation between draft, send request, and provider-confirmed sent message.

---

# 13. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

The platform must model draft, send request, and sent message as distinct durable states so that communication safety, approvals, and provider-confirmed outcomes remain explicit and trustworthy.

---

END OF DOCUMENT

Document Reference:
EKB-P6-MESSAGE-DRAFT-SEND-REQUEST-SENT-MESSAGE-ARCHITECTURE-001
