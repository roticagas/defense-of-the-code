# AGHANIM'S SHARD — Repo Invariants & Architecture Graph Ledger (Shared Item, bought by `ELDER TITAN`, `ORACLE`, `INVOKER` when `.dotc/system-invariants.md` exists or during All-Lane Audit)

**ELDER TITAN**, **ORACLE**, and **INVOKER** buy this item at Stage 1 when the target repository has `.dotc/system-invariants.md` (or when `audit-all-lanes.md` produces a System Invariants Baseline). Carrying a lightweight, repo-local invariants ledger avoids reverse-engineering the Multi-Axis topology and Dominator gatekeepers from scratch on every task.

## 1. Load & Ground at Stage 1
1. Read `.dotc/system-invariants.md` (if present in the target repository root) before assembling Stage 2 squads.
2. Extract only the sections relevant to the current task:
   - **Multi-Axis Topology Map** (Ingress, Domain Core, Flow Orchestrator, Egress, Leaf Utilities).
   - **Dominator Gatekeepers** (choke points for AuthN/AuthZ, policy enforcement, or legacy/v1 envelopes).
   - **Core Invariants ("โจทย์ของระบบ")** that changed or planned modules must preserve.
3. Pass the relevant invariants to Stage 2 squads (and Deep-Mode subagents) as part of the context summary.

## 2. Carry It Through
- **Manifest:** Add `Invariants Ledger: .dotc/system-invariants.md (loaded | stale — <reason>)` when the file exists.
- **Drift Check:** If the current code or diff contradicts `.dotc/system-invariants.md`, flag it as a `🗺️ MAP SYNC` item (Mid Lane) or update target (Bot Lane) rather than silently trusting stale entries.

## 3. Persist / Update (Opt-In Only)
- Never create or overwrite `.dotc/system-invariants.md` silently during a review or blueprint.
- Offer to save or update `.dotc/system-invariants.md` only after an All-Lane Audit (`audit-all-lanes.md`) or when the user explicitly asks to record/sync the architecture baseline.
