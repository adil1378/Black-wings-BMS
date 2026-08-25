# 5.22 — MODULE IMPLEMENTATION PHASING

Document ID: EKB-P5-MODULE-IMPLEMENTATION-PHASING-001

Parent Documents:
- EKB-P5-BUSINESS-MODULES-ARCHITECTURE-OVERVIEW-001
- EKB-P5-MODULE-CONTRACT-STANDARD-001
- EKB-P8-SCHEMA-IMPLEMENTATION-PHASING-001

Version: 1.0

Status: Draft For Review

Decision Owner: Product Architect / System Architect / Module Architect / Backend Architect / Frontend Architect

Classification: Module Delivery Architecture

Priority: High

---

# 1. Purpose

This document defines the high-level implementation phasing direction for business modules.

This document explains how later implementation should stage modules in a dependency-aware order so identity, governance, communication safety, workflow safety, and AI governance remain intact.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Module implementation should follow governance and dependency order, not only user-visible desirability. Foundational modules and governance surfaces must come before more advanced AI, workflow, and provider-heavy experiences.

---

# 3. Scope

This document covers:
- recommended module phasing direction
- foundational versus advanced module grouping
- workflow, integration, and governance dependencies

---

# 4. Non-Scope

This document does not define sprint planning or engineering estimates.

Implementation comes later only after explicit approval.

---

# 5. Phasing Direction

Recommended implementation direction should prioritize:
- tenant, team, permissions, and settings foundations
- documents, communication safety, approvals, audit, and notifications foundations
- CRM and Finance after governance foundations
- automation after workflow and approval safety foundations
- AI Workspace, Search And Knowledge, Brand Studio, and broader integrations after foundational safety and data layers are stable
- analytics and advanced dashboard experiences after source domains are reliable

This sequencing reduces the chance of building attractive surfaces on weak governance foundations.

---

# 6. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Business module implementation must proceed in governance-first, dependency-aware phases so later AI, workflow, provider, and analytics modules do not outpace the trust foundations they depend on.

---

END OF DOCUMENT

Document Reference:
EKB-P5-MODULE-IMPLEMENTATION-PHASING-001
