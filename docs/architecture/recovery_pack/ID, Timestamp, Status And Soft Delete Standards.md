# 8.6 — ID, TIMESTAMP, STATUS AND SOFT DELETE STANDARDS

Document ID: EKB-P8-ID-TIMESTAMP-STATUS-SOFT-DELETE-STANDARDS-001

Parent Documents:
- EKB-P8-DATA-ARCHITECTURE-OVERVIEW-001
- EKB-P8-POSTGRESQL-SCHEMA-BOUNDARY-ARCHITECTURE-001
- EKB-P7-AUTOMATION-PLATFORM-COMPLETION-SUMMARY-001

Version: 1.0

Status: Draft For Review

Decision Owner: Data Architect / Backend Architect / Security Architect

Classification: Data Standards Architecture

Priority: High

---

# 1. Purpose

This document defines the architecture standards for identifiers, timestamps, status modeling, and soft delete behavior.

This document explains how shared record-lifecycle conventions should remain consistent enough to support auditability, retention, recovery, workflow durability, and integration reconciliation without forcing every domain into artificial sameness.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

Durable records need consistent lifecycle vocabulary. Shared standards for identity, time, status, and deletion improve traceability and recovery, but they must still respect domain-specific meaning.

---

# 3. Scope

This document covers:
- identifier direction
- timestamp expectations
- status-modeling direction
- soft delete principles
- relationships to workflows, approvals, integrations, and audit

---

# 4. Non-Scope

This document does not define exact data types, enum lists, or SQL defaults.

Implementation comes later only after explicit approval.

---

# 5. Identifier Direction

Identifiers should support:
- durable record identity
- safe cross-record referencing
- workflow and audit traceability
- reconciliation with external provider identifiers where needed

The architecture should avoid designs where critical relationships depend only on mutable natural keys or provider-origin values.

---

# 6. Timestamp Direction

Important durable records should preserve meaningful time markers such as:
- created time
- updated time
- lifecycle transition times
- approval and workflow step times
- provider event or sync observation times where relevant

Time tracking is especially important when distinguishing request, approval, provider confirmation, retry, and retention behavior.

---

# 7. Status Direction

Status fields should be explicit enough to represent domain truth without collapsing nuanced lifecycles into simplistic booleans.

This is especially important for:
- workflows
- approvals
- communication sends
- provider connections
- payments
- document processing

The architecture should avoid binary status models where pending, uncertain, failed, and completed states are materially different.

---

# 8. Soft Delete Direction

Soft delete should be used deliberately where records require:
- audit traceability
- recovery options
- referential stability
- retention-policy coordination

Soft delete should not be used blindly for every record if domain semantics require explicit archival, terminal lifecycle states, or true deletion after policy conditions are met.

---

# 9. Governance And Failure Relationship

These standards affect:
- audit visibility
- notification routing
- workflow recovery
- provider reconciliation
- privacy deletion workflows

Inconsistent lifecycle conventions make incident review and retention governance far harder than necessary.

---

# 10. Future Expansion

This architecture should support:
- richer lifecycle conventions for enterprise governance
- consistent analytics and operational reporting
- safer archival and deletion workflows

Future expansion must preserve explicit lifecycle meaning.

---

# 11. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

Identifiers, timestamps, statuses, and deletion markers must make durable lifecycle truth explicit enough to support audit, workflows, provider reconciliation, and privacy governance across the platform.

---

END OF DOCUMENT

Document Reference:
EKB-P8-ID-TIMESTAMP-STATUS-SOFT-DELETE-STANDARDS-001
