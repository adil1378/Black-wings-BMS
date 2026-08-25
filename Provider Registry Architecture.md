# 6.2 — PROVIDER REGISTRY ARCHITECTURE

Document ID: EKB-P6-PROVIDER-REGISTRY-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-OVERVIEW-001
- EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
- EKB-P2-ADR-018-INTEGRATION-ARCHITECTURE
- EKB-P4-AI-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: Integration Architect / Product Architect / Backend Architect / Security Architect

Classification: Shared Platform Architecture / Provider Registry Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture of the Provider Registry within the Integration Hub.

This document explains how providers are cataloged, classified, exposed, and controlled before any tenant connection or provider-backed action is allowed.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

No provider may be used implicitly. Every provider must be explicitly registered with a defined capability model, connection model, risk profile, scope model, and governance classification before any tenant or AI surface can interact with it.

---

# 3. Scope

This document covers:
- the role of the Provider Registry
- required provider metadata classes
- provider classification and capability direction
- relationships to security, workflows, AI, audit, and communication safety
- future extension rules for new providers

---

# 4. Non-Scope

This document does not define tenant connection instances, raw token storage, webhook handling, or sync execution.

This document does not define final provider onboarding procedures for operations teams.

Implementation comes later only after explicit approval.

---

# 5. Role Of The Provider Registry

The Provider Registry is the authoritative catalog of supported external providers.

Its purpose is to answer:
- what providers the platform supports
- what each provider can do
- what connection method each provider requires
- what scopes or permissions it may request
- what workflows and AI tools may use it
- what risk class and governance rules apply

Without this registry, provider behavior becomes inconsistent and unsafe.

---

# 6. Required Provider Definition Areas

Each provider entry should define, at the architecture level:
- provider identity
- provider category
- supported capability surfaces
- required connection method
- secret and token model
- webhook behavior, if any
- sync behavior, if any
- approval risk profile
- AI exposure eligibility
- workflow trigger eligibility
- audit and notification expectations

This definition is conceptual architecture, not final schema.

---

# 7. Provider Classification Model

Providers should be classified by risk and behavior, for example:
- communication providers
- payment providers
- document or storage providers
- data sync providers
- future operational system providers

They should also be classified by governance sensitivity:
- low-risk informational providers
- medium-risk operational providers
- high-risk financial or external-send providers

Classification determines what extra controls are required.

---

# 8. Capability Declaration Rules

A provider must declare the actions and events it supports.

The declaration should include:
- read capabilities
- write capabilities
- send capabilities
- sync capabilities
- webhook capabilities
- background processing needs
- workflow compatibility
- AI tool eligibility

Undeclared capabilities must not be assumed. Capability sprawl must be prevented at the registry level.

---

# 9. Security And Permission Relationship

The Provider Registry informs, but does not replace, runtime authorization.

Its relationship to security is:
- it defines the outer limit of what a provider type can ever do
- it identifies which scopes are sensitive
- it marks which actions may require approval
- it identifies whether AI exposure is forbidden, restricted, or allowed with constraints
- it identifies what secret-handling model must be used

Runtime permission checks must still occur per tenant, per user, and per action.

---

# 10. Workflow And AI Relationship

The registry must explicitly state:
- whether the provider can emit workflow triggers
- whether workflows can call provider-backed actions
- whether AI tools may expose provider-backed capabilities
- what risk boundaries apply to those uses

Providers not explicitly marked for workflow or AI participation must not be surfaced to those systems.

---

# 11. Audit And Notification Relationship

Provider metadata should define whether a provider requires elevated operational visibility.

Examples include:
- payment providers needing high-audit visibility
- communication providers needing send-failure notifications
- storage providers needing import-failure visibility
- providers with expiring credentials needing credential-expiry notifications

The registry helps determine which operational events matter before runtime behavior is implemented.

---

# 12. Future Provider Onboarding Direction

New providers must not be added casually.

They should be reviewed for:
- tenant isolation impact
- secret model compatibility
- workflow implications
- AI exposure risk
- communication safety impact
- audit obligations
- data retention and privacy implications

The registry should be the formal entry point for future provider expansion.

---

# 13. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Every external provider must be explicitly registered, classified, and governance-scoped before the platform allows any tenant connection, workflow use, or AI exposure for that provider.

---

END OF DOCUMENT

Document Reference:
EKB-P6-PROVIDER-REGISTRY-ARCHITECTURE-001
