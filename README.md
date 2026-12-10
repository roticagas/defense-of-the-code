<div align="center">
  <h1>Defense of the Code</h1>
  <p><strong>Progressive 3-Lane Skill for Software Architecture, Code Review &amp; Technical Documentation</strong></p>
  <p>Stop stuffing 500-line checklists into one prompt. Load only the specialist rules your task triggers—with deterministic preflight scanning, evidence-backed review verdicts, and built-in anti-slop filtering.</p>
</div>

<p align="center">
  <a href="https://github.com/roticagas/defense-of-the-code/actions/workflows/validate.yml"><img src="https://github.com/roticagas/defense-of-the-code/actions/workflows/validate.yml/badge.svg?branch=main" alt="Validate Skill"></a>
  <img src="https://img.shields.io/badge/version-2.1.0-blue" alt="Version 2.1.0">
  <img src="https://img.shields.io/badge/platforms-Antigravity%20%7C%20Claude%20Code-black" alt="Platforms: Antigravity | Claude Code">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"></a>
</p>

<p align="center">
  <strong>English</strong> | <a href="README.th.md">ภาษาไทย</a>
</p>

---

## Quickstart

### 1. Install

```bash
# Google Antigravity (Global: ~/.gemini/config/skills/)
curl -fsSL https://raw.githubusercontent.com/roticagas/defense-of-the-code/main/install.sh | bash

# Claude Code (Global: ~/.claude/skills/ + /dotc alias)
curl -fsSL https://raw.githubusercontent.com/roticagas/defense-of-the-code/main/install.sh | bash -s -- --claude
```

<details>
<summary>More installation options (Workspace, Antigravity Plugin, Uninstall)</summary>

| Platform | Global Install | Workspace Install |
| :--- | :--- | :--- |
| **Google Antigravity** | `./install.sh` → `~/.gemini/config/skills/` | `./install.sh --workspace [DIR]` → `[DIR]/.agents/skills/` |
| **Claude Code** | `./install.sh --claude` → `~/.claude/skills/` | `./install.sh --claude --workspace [DIR]` → `[DIR]/.claude/skills/` |

- Running `./install.sh` from a local clone creates a **symlink** (edits take effect immediately); running via `curl` clones the repo.
- **Claude Code:** automatically installs the `/dotc` alias skill (skips if a non-DotC `dotc` skill already exists). Restart your session to load it.
- `--plugin` is Antigravity-only (`~/.gemini/config/plugins/`).
- Uninstall with `./uninstall.sh` using the same flags (e.g., `./uninstall.sh --claude`).

</details>

### 2. Invoke

Call `/defense-of-the-code` (or `/dotc`) followed by natural language in English or Thai:

| Task | Command | Mode / Behavior |
| :--- | :--- | :--- |
| **Architecture Blueprint** | `/dotc design a webhook retry service` *(or `/blueprint`)* | Top Lane — aligns forks first, outputs stubbed blueprint, waits before coding |
| **Standard Code Review** | `/dotc review my latest changes` *(or `/review`)* | Mid Lane — runs `preflight_scan.py`, read-only review, `CONFIRMED` / `PLAUSIBLE` tags |
| **Spot-Check / Deep Review** | `/dotc is this service-to-controller call ok?` · `/review deep` | Mid Lane — targeted 1–3 hero Q&A, or parallel read-only squad subagents |
| **Technical Docs & Sync** | `/dotc write a runbook for key rotation` *(or `/doc`)* | Bot Lane — grounded in real files (`Sources`), anti-slop & PII-masked output |
| **Whole-Repo Audit** | `/dotc audit the entire repo` *(or `/audit`)* | All-Lane — sequential Top (Invariants) → Mid (Audit) → Bot (Doc Drift) |

> **Claude Code:** use `/defense-of-the-code` or `/dotc` with natural language (`/blueprint`, `/review`, `/doc`, `/audit` are Antigravity shortcuts).

---

## Why Defense of the Code?

| Generic AI Prompt | Defense of the Code (`v2.1`) |
| :--- | :--- |
| Dumps every rule into one massive prompt, diluting focus | **Progressive Disclosure (`1 Squad = 1 File` + Hero Kits):** loads ~95 lines at entry, then pulls only the 2–4 squads and trigger-gated abilities your diff actually needs |
| Hallucinates bugs or floods PRs with style nitpicks | **Preflight + Verification Gate (`preflight_scan.py` + `DOOM`):** scans diff shape & AI-wave signals first, then requires line-level trace or read-only repro (`CONFIRMED` vs `PLAUSIBLE`) |
| Hijacks normal chat or silently rewrites your files | **Explicit-Only & Read-Only Guard:** never auto-activates (`disable-model-invocation: true`), never edits files during review, and caps fix-verify loops at 2 rounds |
| Generates verbose docs, dual-language echoes, and 1-to-1 wrappers | **Built-In Anti-Slop (`DIFFUSAL BLADE` + `SILENCER`):** strips throat-clearing fluff, lecturing, and speculative YAGNI abstractions across all 3 lanes |

---

## See It In Action

<details open>
<summary>Sample Mid-Lane Review Verdict (read-only, evidence-backed)</summary>

> ### 🔴 BLOCKER · Critical Defects & Security
> - **`src/webhook/handler.py:42`** · `CONFIRMED` · `[NYX ASSASSIN]`
>   - **Issue:** Inbound webhook handler parses `request.json` and mutates billing state without verifying `X-Signature-256`.
>   - **Evidence:** Traced `POST /webhooks/billing` (`routes.py:14`) → `handle_billing_event()` (`handler.py:42`); no HMAC guard on route or middleware.
>   - **Fix:**
>     ```python
>     if not verify_hmac_sha256(request.raw_body, request.headers.get("X-Signature-256"), secret):
>         return Response(status=401)
>     ```
>
> ### 🟡 SHOULD FIX · Structure & Contracts
> - **`src/webhook/client.py:19`** · `CONFIRMED` · `[ABADDON]`
>   - **Issue:** Outbound `requests.post()` has no `timeout`, allowing hung workers when downstream stalls.
>   - **Evidence:** `client.py:19` invokes `requests.post(callback_url, json=payload)` without `timeout=...`.
>   - **Fix:** `requests.post(callback_url, json=payload, timeout=(3.0, 10.0))`
>
> <details>
> <summary>🔮 ORACLE · Routing Manifest (collapsed at footer)</summary>
>
> - **Purpose (`[stated]`):** Add inbound billing webhook handler and outbound callback notifier
> - **Preflight Signals:** `2 files changed (+68/-4)`, Python, external HTTP touched
> - **Assembled Squads:** Squad 1 (`EARTHSHAKER (Passive)`), Squad 2 (`ARC WARDEN (Passive)`), Squad 3 (`ABADDON (Passive)`), Squad 4 (`NYX ASSASSIN`)
> - **Verification Basis:** Static diff across 2 files verified; test suite not run
>
> </details>

</details>

More examples and routing test cases: [examples/sample-outputs.md](./examples/sample-outputs.md) · [examples/routing-evals.md](./examples/routing-evals.md)

---

## How It Works

Modeled after Dota 2's 3-lane map so **Planner**, **Reviewer**, and **Doc Writer** never collide in the same prompt. Every lane follows a symmetrical 3-stage pipeline under **Proportional Engineering** (The Middle Path—rejecting both spaghetti code and speculative YAGNI abstractions):

```mermaid
flowchart LR
    U["/dotc + request"] --> S1["Stage 1 · Assemble<br/>Commander + Purpose + Preflight"]
    S1 --> S2["Stage 2 · Teamfight<br/>Load 2–4 Triggered Squads"]
    S2 --> S3["Stage 3 · Deny<br/>Verify, Prune Slop & Arbitrate"]
```

| Lane | Stage 1 · Assemble | Stage 2 · Teamfight | Stage 3 · Deny |
| :--- | :--- | :--- | :--- |
| 🔨 **Top Lane — Plan** | `ELDER TITAN` | 4 Plan Squads (10 Heroes) | `ANCIENT APPARITION` *(YAGNI Filter)* |
| 🔮 **Mid Lane — Review** | `ORACLE` + `preflight_scan.py` | 6 Review Squads (23 Heroes) | `DOOM` *(Verification Gate)* |
| 📖 **Bot Lane — Docs** | `INVOKER` + `doc_candidate_finder.py` | 4 Doc Squads (9 Heroes) | `SILENCER` *(Anti-Bloat Filter)* |
| ⚔️ **All-Lane — Audit** | `audit-all-lanes.md` | Sequential Top → Mid → Bot | `DOOM` + `SILENCER` |

---

## Compatibility & Requirements

- **Platforms:** Google Antigravity (`~/.gemini/config/skills/` or `--plugin`) and Claude Code (`~/.claude/skills/`).
- **Runtime Dependencies:** `git` (for diff scanning) and `Python 3.10+` (standard library only, zero `pip` packages) for `scripts/preflight_scan.py` and `scripts/doc_candidate_finder.py`.
- **Graceful Fallback:** if Python is unavailable, `ORACLE` and `INVOKER` fall back to direct `git diff` and file inspection automatically.

---

## Reference Details

<details>
<summary>The Ancients — 7 Core Architectural Laws (ancient-laws.md)</summary>

1. **Orthogonal Decomposition (Multi-Axis + Core & Brownfield Constructor Guard):** partition responsibilities across orthogonal axes and extend existing DI collaborators rather than breaking `*Spec` constructors.
2. **Acyclic Call Topology & Dominator Enforcement:** strict DAG (no `A -> B -> A`), no bypassing gatekeepers, and version-specific error envelopes for legacy routes.
3. **Leaf-Node Pure Utilities (`Fan-Out = 0`):** `util/` and `common/` are 100% stateless with zero imports of services, controllers, or repositories.
4. **Subgraph State Isolation:** explicit context injection so any node `N` can run and be unit-tested in isolation without steps `1..N-1`.
5. **Lexical Conciseness & Casing Hierarchy:** ~2–3 core lexemes as an SRP smell detector; casing follows local file → language idiom → `snake_case`.
6. **Linear Stepdown Ordering & Structural Symmetry:** new code reads top-down (`public` → `1 -> 2 -> 3` helpers) with aligned cross-layer fields (never reorder untouched brownfield code).
7. **Contextual Homogeneity & Surgical Edits:** match surrounding idioms and keep brownfield diffs minimal.

Full specification: [references/ancient-laws.md](./references/ancient-laws.md)

</details>

<details>
<summary>Full Roster (`14 Squads`, `48 Heroes` — zero overlap across lanes)</summary>

### Top Lane: Architectural Blueprint (4 Plan Squads, 10 Heroes)
- **Commanders:** `ELDER TITAN` ([plan-elder-titan.md](./references/commanders/plan-elder-titan.md)) → `ANCIENT APPARITION` ([plan-ancient-apparition.md](./references/commanders/plan-ancient-apparition.md))

| Plan Squad (`plan-squads/`) | Captain | Specialists |
| :--- | :--- | :--- |
| **1. Topology & Skeleton** (`squad-1-topology.md`) | **DARK SEER** *(Multi-Axis, DAG, Leaf Utils, Test Layout)* | **KUNKKA** *(Stepdown, Naming)* · **TREANT PROTECTOR** *(Brownfield Guard)* |
| **2. Domain, Data & Contracts** (`squad-2-domain.md`) | **TINY** *(Schema-First, Symmetry)* | **ENIGMA** *(State Isolation)* · **LONE DRUID** *(Dual-Stack Wire Envelopes)* |
| **3. Resilience & Concurrency** (`squad-3-resilience.md`) | **DISRUPTOR** *(Timeouts, Retries)* | **CHAOS KNIGHT** *(Idempotency, Locking)* |
| **4. Security & Rollout** (`squad-4-rollout.md`) | **VIPER** *(AuthN/AuthZ, PII)* | **UNDERLORD** *(Expand-Contract Migrations)* |

### Mid Lane: Progressive Code Review (6 Review Squads, 23 Heroes)
- **Commanders:** `ORACLE` ([review-oracle.md](./references/commanders/review-oracle.md)) → `DOOM` ([review-doom.md](./references/commanders/review-doom.md))

| Review Squad (`review-squads/`) | Captain | Specialists |
| :--- | :--- | :--- |
| **1. Topology & Style** (`squad-1-topology.md`) | **EARTHSHAKER** *(DAG, Boundaries, Test Topology)* | **TIMBERSAW** *(Fan-Out=0)* · **MAGNUS** *(Stepdown)* · **SVEN** *(Naming)* · **MORPHLING** *(Brownfield)* |
| **2. State & Contract** (`squad-2-state.md`) | **ARC WARDEN** *(State & Harness Isolation)* | **MEDUSA** *(Immutability)* · **FACELESS VOID** *(Boundaries, Tests)* · **BREWMASTER** *(Wire Compat)* |
| **3. Fault & Concurrency** (`squad-3-fault.md`) | **WRAITH KING** *(Atomicity, Faults)* | **WEAVER** *(Races, Async)* · **ABADDON** *(Timeouts, Backpressure)* · **PHOENIX** *(Resource Leaks)* |
| **4. Security & Hygiene** (`squad-4-security.md`) | **TEMPLAR ASSASSIN** *(Injection)* | **BOUNTY HUNTER** *(Auth/IDOR)* · **SHADOW FIEND** *(Secrets/PII)* · **NYX ASSASSIN** *(SSRF/Supply Chain)* |
| **5. Scale & Telemetry** (`squad-5-scale.md`) | **TINKER** *(N+1, Complexity)* | **CLOCKWERK** *(Triage Logs)* · **ALCHEMIST** *(Memory)* · **GYROCOPTER** *(Pagination/Cache)* |
| **6. Spec & Drift Radar** (`squad-6-drift.md`) | **RUBICK** *(Spec/Config Drift)* | **GRIMSTROKE** *(Stale Comments)* |

### Bot Lane: Documentation & Knowledge Sync (4 Doc Squads, 9 Heroes)
- **Commanders:** `INVOKER` ([doc-invoker.md](./references/commanders/doc-invoker.md)) → `SILENCER` ([doc-silencer.md](./references/commanders/doc-silencer.md))

| Doc Squad (`doc-squads/`) | Captain | Specialists |
| :--- | :--- | :--- |
| **1. Architecture & Decisions** (`squad-1-architecture.md`) | **KEEPER OF THE LIGHT** *(Diagrams)* | **VOID SPIRIT** *(ADRs, RFCs)* |
| **2. Contracts & Recipes** (`squad-2-contracts.md`) | **WARLOCK** *(API/Env Contracts)* | **SHADOW SHAMAN** *(Cookbooks, cURL)* |
| **3. Operations & Release** (`squad-3-operations.md`) | **CHEN** *(README, Onboarding)* | **OMNIKNIGHT** *(Runbooks)* · **ZEUS** *(PRs, CHANGELOG)* |
| **4. Language & Presentation** (`squad-4-polish.md`) | **CRYSTAL MAIDEN** *(Wording, Unslop)* | **ENCHANTRESS** *(Formatting, Render)* |

</details>

<details>
<summary>Items, Hero Kit & Repository Layout</summary>

- **Items (`references/items/`):** conditional or cross-lane procedures (capped at 6 slotted items per lane + slot-free `AGHANIM'S SHARD`). See the full table in [SKILL.md](./SKILL.md#items-referencesitems-1-item--1-file).
- **Hero Kit (`Passive / Active / Ultimate`):** trigger-gated abilities documented in [CONTRIBUTING.md](./CONTRIBUTING.md).

```text
defense-of-the-code/
├── SKILL.md                        # Entrypoint & 3-Lane Intent Router
├── CONTRIBUTING.md                 # Skill authoring rules (heroes, items, Hero Kits)
├── plugin.json                     # Antigravity Plugin Manifest
├── install.sh / uninstall.sh       # Installer (Antigravity / --claude)
├── templates/claude-dotc-alias.md  # Claude Code /dotc alias template
├── examples/                       # Golden sample outputs & routing evals
├── scripts/
│   ├── preflight_scan.py           # Diff shape, Invariants Ledger, Law 3 & 5 hints
│   ├── doc_candidate_finder.py     # Spec/Doc/Config discovery
│   └── validate_skill.py           # Consistency validator (links, counts, Hero Kits, hygiene)
├── tests/                          # stdlib unittest suite
└── references/
    ├── ancient-laws.md             # 7 architectural laws
    ├── commanders/                 # 6 Lane Commanders + All-Lane Orchestrator
    ├── items/                      # 8 shared/conditional items
    └── heroes/                     # 14 Squads (1 Squad = 1 File)
```

</details>

---

## License

MIT — see [LICENSE](LICENSE).

## Disclaimer

*Defense of the Code* is an independent, unofficial open-source project inspired by *Dota 2* terminology and map structure as a conceptual metaphor. **Dota 2**, hero names, item names, and related terminology are trademarks or registered trademarks of **Valve Corporation**. This project is not affiliated with, endorsed by, or sponsored by Valve Corporation, and contains no game assets or proprietary material from Valve.
