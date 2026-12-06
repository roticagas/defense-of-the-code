# DIFFUSAL BLADE — Anti-Slop & High-Signal Catalog (Shared Item, bought by ANCIENT APPARITION for Blueprints, DOOM for Review Reports, and INVOKER for CRYSTAL MAIDEN and SILENCER)

One shared catalog of AI slop and padding patterns so all three lanes purge fluff, over-explaining, and robotic phrasing. **ANCIENT APPARITION** buys it when validating blueprints, **DOOM** when filtering review findings, and **INVOKER** for **CRYSTAL MAIDEN** and **SILENCER** on every technical document.

## 1. Slop Antipattern Catalog

| Antipattern | Signal / Bad Pattern (AI Slop) | Clean High-Signal Pattern (Unslopped) |
| :--- | :--- | :--- |
| **Dual-Language Echoes** | Translating a phrase or heading to Thai and immediately echoing the English term in parentheses (`ประกาศปลดระวาง (Sunset Notice)`, `ถูกยกเลิกการให้บริการ (Removed)`, `# 4. แนวทางการย้ายระบบ (Migration Guide)`). | Pick the single natural technical term or title without redundant translation echo: `⚠️ Sunset Notice: Endpoint ต่อไปนี้ถูกยกเลิกใน v2`, `# 4. v1 Sunset & Migration` or `# 4. การย้ายระบบสู่ v2`. |
| **Pedagogical Lecturing** | Tutoring basic CS/programming concepts engineers already know, explaining why a string cannot cast to an int, or pasting 36-character dummy UUIDs (`"a1b2c3d4-e5f6-7890-abcd-ef1234567890"`) into prose. | State the technical delta directly: `invoiceHdrId: int -> UUID (Breaking Change)`. |
| **Corporate Policy Fluff** | Empty administrative justifications and management buzzwords that carry zero technical constraints or caller actions (*"การรวมศูนย์มาตรฐาน API: ผลักดันการจัดการทั้งหมดเข้าสู่สถาปัตยกรรม v2"*, *"In order to provide enterprise-grade synergy..."*). | Delete completely. Document only observable behavior, technical constraints, and caller action items. |
| **Unnatural Literal Translation** | Translating established software terms into rigid, robotic Thai (*"เส้นทางบริการ"* for endpoint/route, *"สระการเชื่อมต่อ"* for connection pool, *"ลายเซ็นฟังก์ชัน"* for function signature). | Use industry-standard technical terms directly: `Endpoint`, `Connection Pool`, `Function Signature`. |
| **Throat-Clearing Intro/Outro** | Preamble paragraphs and summarizing conclusions (*"In modern distributed architectures, it is crucial to..."*, *"This document provides a comprehensive overview of..."*, *"In conclusion, these changes ensure..."*). | Delete completely. Start immediately with concrete system facts, tables, or architecture diagrams. |
| **Leaked Repository References** | Referencing internal git branch names, PR numbers, or local repository markdown paths (`[BREAKING_CHANGES.md](../BREAKING_CHANGES.md)`) in external deliverable or partner integration docs. | Link only to public specs or inline the relevant facts directly; keep internal repo paths in internal developer docs only. |

## 2. Structural AI Slop (Code Review Signals)

When reviewing fast-generated or AI-assisted code (`ORACLE` / `DOOM` in Mid Lane, especially on `[DIFF SHAPE / AI-WAVE SIGNAL]`), flag these concrete structural slop patterns when backed by code evidence:

| Structural Slop Signal | What It Looks Like | High-Signal Fix |
| :--- | :--- | :--- |
| **1-to-1 Redundant Wrapper** | Single-implementation interface or pass-through wrapper class/function added with no polymorphism or boundary isolation need. | Inline or call the concrete collaborator directly (YAGNI). |
| **Broad Error Swallowing** | Catching `Exception`/`Throwable`/bare `except` only to `return null`/`None`, empty list, or log without propagating or preserving failure context. | Narrow the caught exception or propagate/translate explicitly at the boundary. |
| **Duplicate Helper Ignoring Existing Code** | Re-implementing a utility, mapper, or service method that already exists in `util/` or a sibling collaborator. | Reuse or extend the existing helper/collaborator (Law 1 Brownfield Guard). |
| **Over-Mocked Self-Fulfilling Tests** | Unit tests mocking the unit under test or every collaborator until only mock wiring is asserted. | Test real domain logic/state transitions with minimal boundary doubles. |

## 3. How Each Lane Uses It

- **🔨 Top Lane (`ELDER TITAN` & `ANCIENT APPARITION`):** Keep architecture blueprints, ADR rationales, and schemas stripped of corporate buzzwords, throat-clearing preambles, and pedagogical tutorials. State module boundaries, contracts, and trade-offs directly.
- **🔮 Mid Lane (`DOOM`):** Keep review findings and blocker descriptions crisp, factual, and actionable (free of lecturing, filler, or dual-language echoes), and apply the Structural AI Slop signals above when pruning or highlighting AI-wave defects.
- **📖 Bot Lane (`INVOKER` → `CRYSTAL MAIDEN` & `SILENCER`):** `CRYSTAL MAIDEN` purges catalog antipatterns while polishing draft prose. `SILENCER` enforces the catalog under Rule 1 as the final gate before presenting or writing any documentation.

## 4. The Unslop Rule: Signal Over Story

If a sentence or phrase does not specify:
1. **Observable behavior or contract** (what the system guarantees)
2. **Technical delta** (what specifically changed)
3. **Actionable caller instructions** (what the engineer or caller must do)

...and instead explains basic theory, tells a narrative backstory, or justifies administrative policy $\rightarrow$ **PURGE IT**.
