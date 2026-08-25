# 9.4 — AUTHENTICATION MIDDLEWARE ARCHITECTURE

Document ID: EKB-P9-AUTHENTICATION-MIDDLEWARE-ARCHITECTURE-001

Parent Documents:
- EKB-P9-API-ARCHITECTURE-OVERVIEW-001
- EKB-P8-SUPABASE-AUTH-BACKEND-AUTHORIZATION-RELATIONSHIP-001
- EKB-P2-ADR-005-AUTH

Version: 1.0

Status: Draft For Review

Decision Owner: Security Architect / Backend Architect / API Architect

Classification: Backend Security Architecture / Authentication Middleware

Priority: Critical

---

# 1. Purpose

This document defines the architecture of authentication middleware.

This document explains how API and service entry points should establish identity context from Supabase Auth or equivalent identity material without confusing authentication success with business authorization success.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Authentication middleware establishes who is calling. It does not decide everything the caller may do. It must create reliable identity context for later authorization and tenant resolution layers.

---

# 3. Scope

This document covers:
- identity-establishment responsibilities
- relationships to authorization and tenant resolution
- security and failure expectations
- future expansion direction

---

# 4. Non-Scope

This document does not define token-validation libraries, HTTP framework hooks, or implementation order in code.

Implementation comes later only after explicit approval.

---

# 5. Middleware Responsibility

Authentication middleware should:
- verify or establish caller identity context
- reject clearly unauthenticated requests for protected surfaces
- expose identity claims safely to downstream authorization logic
- avoid embedding business permission decisions directly

It is the identity gate, not the business decision engine.

---

# 6. Relationship To Tenant Resolution And Authorization

After authentication, downstream layers must still determine:
- which business workspace is being accessed
- whether the authenticated actor is a valid member
- which module or workflow actions are permitted
- whether approval or provider-related restrictions apply

Authentication must be designed to hand off safely to those layers rather than replace them.

---

# 7. Failure And Future Expansion

The architecture should support:
- clear unauthenticated failure semantics
- safe handling of expired or malformed identity material
- future enterprise auth expansion

Future expansion must preserve the distinction between identity and business authorization.

---

# 8. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Authentication middleware must establish caller identity reliably and safely, but it must always hand off business permission decisions to downstream tenant and authorization policy layers.

---

END OF DOCUMENT

Document Reference:
EKB-P9-AUTHENTICATION-MIDDLEWARE-ARCHITECTURE-001
