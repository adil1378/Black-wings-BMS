# 6.5 — API KEY PROVIDER CONNECTION ARCHITECTURE

Document ID: EKB-P6-API-KEY-PROVIDER-CONNECTION-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
- EKB-P6-PROVIDER-REGISTRY-ARCHITECTURE-001
- EKB-P6-PROVIDER-CONNECTION-LIFECYCLE-ARCHITECTURE-001
- EKB-P6-TOKEN-STORAGE-SECRET-SAFETY-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Integration Architect / Security Architect / Backend Architect / Product Architect

Classification: Integration Connection Architecture / API Key Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture for API key based provider connections.

This document explains how the platform should handle user-supplied or tenant-supplied API credentials, validate their use, associate them with provider capabilities, and protect them throughout the connection lifecycle.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

API keys are static high-risk credentials. They must be treated as secret references with strict tenant binding, constrained capability exposure, explicit rotation paths, and stronger compromise assumptions than refreshable delegated tokens.

---

# 3. Scope

This document covers:
- the API key connection model
- validation and activation direction
- secret storage relationship
- capability scoping and authorization relationship
- audit, notification, and failure behavior

---

# 4. Non-Scope

This document does not define exact provider key formats, validation endpoints, encryption implementation, or UI flows.

Implementation comes later only after explicit approval.

---

# 5. API Key Connection Model

API key connections differ from OAuth in important ways:
- the tenant or operator often supplies a long-lived credential directly
- provider-side scope introspection may be weaker or absent
- key rotation is often manual or semi-manual
- compromise impact may be high if secret handling is weak

Because of this, API key connections require explicit architectural conservatism.

---

# 6. Activation And Validation Rules

Before an API key connection is considered active, the platform should establish:
- the provider definition is valid
- the key belongs to the intended tenant connection request
- the key is stored only through secret-safe channels
- the platform has enough evidence to classify the key as usable, limited, or invalid

If provider-side validation is partial or ambiguous, the connection should remain limited or pending rather than being treated as fully trusted.

---

# 7. Secret Safety Relationship

API keys must never be stored in ordinary module records, logs, memory, AI prompts, audit payloads, or notifications.

The architecture must preserve:
- secret reference separation
- non-retrievability through normal application surfaces
- controlled rotation and revocation handling
- explicit failure response if compromise is suspected

API keys are one of the clearest cases where secret exposure can immediately become cross-system damage.

---

# 8. Capability And Scope Direction

Some API key providers expose broad access with limited internal scoping.

The platform must therefore distinguish:
- provider-declared capability limits
- platform-enforced action limits
- tenant-approved use cases
- AI and workflow exposure eligibility

Even if a provider key can technically do more, the platform must not expose all of that capability to users, workflows, or AI tools.

---

# 9. Audit, Approval, And Notification Relationship

Important API key lifecycle events include:
- connection creation
- validation result
- rotation
- revocation
- suspected compromise
- repeated authentication failures

Notifications may be required for:
- invalid key detection
- expiring or rotated credentials where applicable
- repeated provider denial
- security incidents

Sensitive provider classes may require approval before an API key connection becomes active.

---

# 10. Workflow And AI Relationship

API key backed providers may participate in workflows and AI tools only under explicit registration and policy.

The architecture must ensure:
- workflow actions use scoped registered capabilities, not raw key access
- AI tools never expose raw key material
- risky external actions remain approval-aware where required
- disabled or degraded key connections are not treated as available capabilities

---

# 11. Failure Behavior

Important failure cases include:
- invalid credentials
- revoked credentials
- provider-side silent capability changes
- compromised credentials
- partial provider validation
- repeated rate-limit or abuse responses

The system must handle these by:
- degrading or disabling the connection safely
- surfacing review requirements
- blocking unsafe downstream use
- preserving audit traceability

---

# 12. Future Expansion

This architecture should support:
- multiple key classes per provider
- rotation policy enforcement
- enterprise-managed credentials
- stronger provider policy overlays

Future expansion must preserve the assumption that API keys are high-risk long-lived secrets.

---

# 13. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

API key provider connections must be handled as high-risk secret-bound capabilities whose usable actions are constrained by platform policy, not merely by what the raw credential can technically access.

---

END OF DOCUMENT

Document Reference:
EKB-P6-API-KEY-PROVIDER-CONNECTION-ARCHITECTURE-001
