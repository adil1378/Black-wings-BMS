# 5.20 — MODULE PERMISSION MATRIX

Document ID: EKB-P5-MODULE-PERMISSION-MATRIX-001

Parent Documents:
- EKB-P5-MODULE-CONTRACT-STANDARD-001
- EKB-P5-TEAM-PERMISSIONS-MODULE-ARCHITECTURE-001
- EKB-P3-USER-MEMBERSHIP-ROLE-PERMISSION-ARCHITECTURE-001

Version: 1.0

Status: Draft For Review

Decision Owner: Security Architect / Module Architect / Product Architect / Backend Architect

Classification: Cross-Module Authorization Architecture

Priority: Critical

---

# 1. Purpose

This document defines the high-level permission matrix direction across business modules.

This document explains how module-level capability classes should be compared consistently so future implementation can distinguish visibility, creation, editing, approval, activation, export, and provider-sensitive actions by module.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Permission meaning must be comparable across modules without pretending every module has identical risk. The matrix exists to make differences explicit, not to flatten them.

---

# 3. Scope

This document covers:
- common permission classes
- module-specific risk distinctions
- workflow, provider, approval, and AI-sensitive action classes

---

# 4. Non-Scope

This document does not define final RBAC rows, UI toggles, or policy-engine implementation.

Implementation comes later only after explicit approval.

---

# 5. Matrix Direction

The high-level matrix should compare, per module:
- read visibility
- create or draft authority
- update authority
- approval authority
- export or external-send authority
- workflow authoring or activation authority
- provider-sensitive action authority
- AI-assisted but non-executing authority

This provides a planning map for later policy implementation.

---

# 6. Governance Rules

The matrix must preserve:
- backend-authoritative permission enforcement
- tenant scoping
- module ownership
- no trigger-based or UI-based permission assumptions

---

# 7. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

The module permission matrix must make cross-module capability classes explicit while preserving the fact that backend policy and module-specific risk still determine final action authority.

---

END OF DOCUMENT

Document Reference:
EKB-P5-MODULE-PERMISSION-MATRIX-001
