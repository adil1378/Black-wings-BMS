# 8.3 — SUPABASE AUTH AND BACKEND AUTHORIZATION RELATIONSHIP

Document ID: EKB-P8-SUPABASE-AUTH-BACKEND-AUTHORIZATION-RELATIONSHIP-001

Parent Documents:
- EKB-P8-USER-PROFILE-MEMBERSHIP-ROLE-PERMISSION-DATA-MODEL-001
- EKB-P2-ADR-005-AUTH
- EKB-P3-BACKEND-CORE-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Security Architect / Backend Architect / Data Architect / Product Architect

Classification: Identity And Authorization Data Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture relationship between Supabase Auth identity and backend business authorization.

This document explains how auth-issued user identity participates in the data model without being mistaken for the final authority on business permissions, module actions, workflow rights, provider usage, or AI tool access.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Supabase Auth identifies the user. Backend business authorization decides what that user may do in a business workspace. The data model must preserve that distinction at every layer.

---

# 3. Scope

This document covers:
- auth identity relationship to application data
- backend-authorization dependency on membership and permission data
- implications for modules, workflows, integrations, approvals, and AI

---

# 4. Non-Scope

This document does not define JWT validation implementation, session middleware, or token refresh mechanisms.

Implementation comes later only after explicit approval.

---

# 5. Identity Versus Authorization Direction

The platform must conceptually separate:
- provider-issued auth identity
- internal user profile
- workspace membership
- role and permission context
- runtime business action authorization

This separation matters because an authenticated person may still be unauthorized for a specific workspace or action.

---

# 6. Data Model Relationship

The data architecture should support:
- linking auth identities to internal user profiles
- linking users to workspace memberships
- linking memberships to role and permission context
- allowing backend services to evaluate actions against that data

The database should help make these relationships explicit, but authorization logic still belongs to governed backend policy.

---

# 7. Relationship To Modules, Workflows, And Integrations

The backend authorization layer must be able to interpret:
- module action permissions
- workflow create, activate, and approve permissions
- provider connection and communication permissions
- approval authority
- AI tool visibility rules

Auth identity alone is insufficient to decide any of these business actions safely.

---

# 8. Failure And Future Expansion

The architecture should support:
- revoked memberships while auth identity still exists
- multiple workspace relationships per user
- future SSO or enterprise auth evolution

Future expansion must preserve the rule that auth identity is necessary but not sufficient for business access.

---

# 9. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Supabase Auth may identify users, but durable membership and permission data plus backend policy must determine all business authorization for modules, workflows, integrations, approvals, and AI actions.

---

END OF DOCUMENT

Document Reference:
EKB-P8-SUPABASE-AUTH-BACKEND-AUTHORIZATION-RELATIONSHIP-001
