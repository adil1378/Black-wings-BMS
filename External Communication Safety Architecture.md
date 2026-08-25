# 6.17 — EXTERNAL COMMUNICATION SAFETY ARCHITECTURE

Document ID: EKB-P6-EXTERNAL-COMMUNICATION-SAFETY-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-OVERVIEW-001
- EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
- EKB-P6-PROVIDER-SCOPE-PERMISSION-ARCHITECTURE-001
- EKB-P5-BUSINESS-MODULES-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / Communication Architect / Security Architect / Backend Architect / AI Architect

Classification: Communication Governance Architecture

Priority: Critical

---

# 1. Purpose

This document defines the safety architecture for external communication across integrated providers.

This document explains how the platform protects users, customers, tenants, and provider relationships by governing what may be sent externally, who may authorize it, how it is reviewed, and how provider-confirmed outcomes are represented.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

External communication is a high-risk business action. It must never be treated as a casual provider call. Every outbound communication path must preserve tenant isolation, backend authorization, policy-aware content handling, approval requirements where needed, and provider-confirmed delivery truth.

---

# 3. Scope

This document covers:
- communication safety rules
- actor and permission boundaries
- relationships to message lifecycle, approvals, AI, workflows, audit, and notifications
- failure and safe-degradation behavior

---

# 4. Non-Scope

This document does not define provider-specific content formats, campaign features, or UI composition flows.

Implementation comes later only after explicit approval.

---

# 5. Communication Risk Model

External messages can create legal, financial, reputational, operational, and privacy risk.

The architecture must therefore assume that outbound communication may:
- expose sensitive content
- create contractual or reputational commitments
- trigger customer-visible consequences
- be impossible to recall once sent
- require regulatory or business policy review

Because of this, communication safety must be explicit at the architecture level, not added later as a patch.

---

# 6. Safety Stages

External communication safety should be modeled through stages such as:
- content preparation
- draft persistence
- policy and permission evaluation
- approval or review where required
- send request execution
- provider-confirmed sent or delivery outcome
- post-send audit and notification behavior

Separating these stages prevents the platform from confusing drafting with sending or sending intent with provider-confirmed result.

---

# 7. Tenant Isolation And Authorization

External communication must remain tenant-scoped from origin to outcome.

The architecture must ensure:
- only authorized users or approved workflows may request sends
- messages are tied to the correct tenant communication context
- one tenant cannot access another tenant's communication providers, drafts, or outcomes
- backend authorization remains mandatory even if the UI appears to allow a send action

Authorization uncertainty must fail closed.

---

# 8. Approval Relationship

Certain communication actions may require approval based on:
- risk level
- recipient type
- content class
- volume
- channel
- role of the initiating actor

Approval must bind to the exact communication snapshot under review, including the intended recipient context, channel, content version, and requested send action.

AI-generated or workflow-generated communication does not bypass approval requirements.

---

# 9. AI Relationship

AI may assist with communication by:
- drafting messages
- suggesting edits
- summarizing conversation context
- proposing recipient-specific variants

AI must not:
- send messages directly
- silently modify approved content after approval
- expose restricted context through suggested content
- infer permission to use a provider because a connection exists

AI is an assistant to communication safety, not an exception to it.

---

# 10. Workflow Relationship

Workflows may prepare or request communication actions, but they must remain subordinate to communication safety rules.

The architecture must ensure:
- workflows use registered communication actions
- approval-required sends remain approval-required
- retries do not create duplicate unsafe sends without idempotency controls
- workflow status does not claim send success until provider-confirmed outcome exists

---

# 11. Audit And Notification Relationship

Important communication safety events should be auditable:
- draft creation for high-risk communication
- approval requests
- approval decisions
- send request execution
- provider outcome normalization
- failed or blocked sends

Notifications may be relevant for:
- pending approvals
- send failures
- provider degradation affecting communication
- important inbound communication requiring response

Audit and notification channels must not leak unnecessary message secrets or sensitive attachments.

---

# 12. Failure Behavior

Important failure cases include:
- unauthorized send attempt
- approval mismatch
- provider outage
- duplicate send attempt
- content changed after approval
- uncertain provider status

The system must handle these by:
- blocking the send
- preserving durable state for review
- surfacing explicit pending or failed outcomes
- requiring reapproval when the approved snapshot no longer matches

---

# 13. Future Expansion

This architecture should support:
- multi-channel communication governance
- richer policy-based approvals
- compliance overlays
- enterprise communication controls

Future expansion must preserve the rule that external communication is a governed business action.

---

# 14. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

No external communication may bypass the platform's tenant-scoped, backend-authorized, approval-aware, provider-confirmed communication safety model.

---

END OF DOCUMENT

Document Reference:
EKB-P6-EXTERNAL-COMMUNICATION-SAFETY-ARCHITECTURE-001
