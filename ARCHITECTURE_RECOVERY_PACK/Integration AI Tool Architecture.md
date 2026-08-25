# 6.21 — INTEGRATION AI TOOL ARCHITECTURE

Document ID: EKB-P6-INTEGRATION-AI-TOOL-ARCHITECTURE-001

Parent Documents:
- EKB-P6-COMMUNICATION-INTEGRATIONS-ARCHITECTURE-INDEX-001
- EKB-P6-INTEGRATION-HUB-ARCHITECTURE-001
- EKB-P6-PROVIDER-SCOPE-PERMISSION-ARCHITECTURE-001
- EKB-P6-EXTERNAL-COMMUNICATION-SAFETY-ARCHITECTURE-001
- EKB-P4-AI-ARCHITECTURE-OVERVIEW-001

Version: 1.0

Status: Draft For Review

Decision Owner: AI Architect / Integration Architect / Security Architect / Backend Architect / Product Architect

Classification: AI Tool Governance Architecture / Integration Tool Architecture

Priority: Critical

---

# 1. Purpose

This document defines the architecture for AI-exposed integration tools.

This document explains how provider-backed capabilities may be surfaced to AI in a governed way without exposing secrets, bypassing module ownership, skipping approval rules, or allowing AI to become an uncontrolled external actor.

This document is architecture only.

No implementation is allowed yet.

---

# 2. Core Principle

AI may use provider-backed tools only as explicitly registered, permission-aware capability contracts. AI never receives direct provider access, raw tokens, or unrestricted authority over external communication or provider operations.

---

# 3. Scope

This document covers:
- AI eligibility for provider-backed tools
- tool boundary and capability direction
- relationships to permissions, approvals, workflows, audit, and failures
- future expansion direction

---

# 4. Non-Scope

This document does not define prompt templates, tool-call payloads, or model-specific execution logic.

Implementation comes later only after explicit approval.

---

# 5. AI Tool Exposure Rules

A provider-backed capability may be exposed to AI only when:
- the provider is registered and approved for AI use
- the connection exists and is valid for the tenant
- the user has permission for the underlying business action
- the action is explicitly registered in the Tool Registry
- approval requirements are respected

Anything outside these conditions must remain unavailable to AI.

---

# 6. Tool Boundary Direction

Integration AI tools should expose:
- clear action intent
- limited scope
- explicit preconditions
- safe output interpretation rules
- approval or confirmation flags where necessary

They should not expose:
- raw provider APIs
- raw tokens or secret references
- unconstrained provider browsing
- provider-specific privileged operations that the platform cannot govern safely

---

# 7. Communication-Specific Safety

If AI tools touch communication providers, the architecture must preserve:
- draft-first behavior
- no direct send bypass
- no silent recipient expansion
- approval-aware transitions
- provider-confirmed sent semantics after execution

AI can assist communication. It must not become an uncontrolled outbound sender.

---

# 8. Workflow And Module Ownership Relationship

AI tools do not override workflow or module ownership.

The architecture must ensure:
- AI tool use still invokes module-owned business actions
- AI tool outputs do not redefine domain truth
- workflow-related provider actions remain bound by workflow governance
- domain modules interpret provider outcomes through their own contracts

AI is a requesting actor within policy, not a new authority layer.

---

# 9. Audit And Notification Relationship

Important AI integration-tool events should be auditable:
- tool planned
- tool invocation attempted
- invocation denied
- approval required
- provider outcome returned
- unsafe or suspicious tool pattern detected

Notifications may be relevant for:
- approval requests
- repeated denied attempts
- provider failures affecting requested AI actions

Audit records must remain secret-safe and policy-aware.

---

# 10. Failure Behavior

Important failure cases include:
- AI selecting a tool it is not permitted to use
- provider connection degraded
- approval missing
- provider outcome uncertain
- requested action outside granted scope

The system must fail safely by:
- denying the tool call
- offering reviewable alternatives where appropriate
- preventing secret exposure
- preventing AI from claiming an external action completed when provider status is uncertain

---

# 11. Future Expansion

This architecture should support:
- richer provider-backed AI assistance
- role-specific AI tool exposure
- enterprise policy control over AI-integrated providers
- future agent capabilities under the same governance model

Future expansion must preserve explicit tool contracts and approval-aware external action control.

---

# 12. Codex Guidance

Codex must treat this document as architecture only.

Codex must not implement code, schemas, migrations, APIs, UI, backend services, or repository changes.

Implementation remains locked until the project owner explicitly says:

"Start implementation"

---

# Final Rule

AI may access provider-backed capabilities only through explicit, permission-aware, approval-aware integration tool contracts that never expose secrets or bypass module and communication governance.

---

END OF DOCUMENT

Document Reference:
EKB-P6-INTEGRATION-AI-TOOL-ARCHITECTURE-001
