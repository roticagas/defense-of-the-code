# 🏰 Defense of the Code (`defense-of-the-code`)

> **3-Lane Architecture Blueprint, Progressive Code Review & Technical Documentation Skill สำหรับ Google Antigravity และ Claude Code**
> ออกแบบและตรวจโค้ดตามปรัชญา **The Middle Path** — สเกลความซับซ้อนให้สมดุลกับปัญหาจริง ผ่านระบบ **3 Lanes (`14 Squads`, `48 Heroes`, `1 Squad = 1 File`)** ที่แยกบทบาท Planner, Reviewer, และ Doc Writer ออกจากกันชัดเจน พร้อมด่านกรองท้ายเลนที่ตัด nitpick และ AI slop ทิ้งก่อนถึงมือคุณ

---

## ⚡ Quickstart

### 1. ติดตั้ง

```bash
# Google Antigravity (Global: ~/.gemini/config/skills/)
curl -fsSL https://raw.githubusercontent.com/roticagas/defense-of-the-code/main/install.sh | bash

# Claude Code (Global: ~/.claude/skills/ + /dotc alias)
curl -fsSL https://raw.githubusercontent.com/roticagas/defense-of-the-code/main/install.sh | bash -s -- --claude
```

<details>
<summary>ตัวเลือกการติดตั้งเพิ่มเติม (Workspace / Plugin / Uninstall)</summary>

| แพลตฟอร์ม | ติดตั้งทุกโปรเจกต์ | ติดตั้งเฉพาะโปรเจกต์ |
| :--- | :--- | :--- |
| **Google Antigravity** | `./install.sh` → `~/.gemini/config/skills/` | `./install.sh --workspace [DIR]` → `[DIR]/.agents/skills/` |
| **Claude Code** | `./install.sh --claude` → `~/.claude/skills/` | `./install.sh --claude --workspace [DIR]` → `[DIR]/.claude/skills/` |

- รันจาก repo ที่ clone ไว้จะสร้างเป็น **symlink** (แก้ไฟล์ใน repo แล้วมีผลทันที) ส่วนรันผ่าน `curl` จะ `git clone` ลงปลายทาง
- **Claude Code:** สร้าง alias skill `/dotc` ให้อัตโนมัติ (ข้ามถ้ามี `dotc` เดิมอยู่แล้ว) และต้องเปิด session ใหม่เพื่อให้โหลด skill
- `--plugin` ใช้ได้เฉพาะ Antigravity (`~/.gemini/config/plugins/`)
- ถอนการติดตั้งด้วย `./uninstall.sh` พร้อม flag ชุดเดียวกัน (เช่น `./uninstall.sh --claude`)

</details>

### 2. เรียกใช้งาน

เรียก `/defense-of-the-code` (หรือ `/dotc`) ตามด้วยภาษาธรรมชาติ:

```text
# 🔨 Top Lane — ออกแบบโครงสร้างก่อนเขียนโค้ด
/dotc ช่วยออกแบบฟีเจอร์คำนวณภาษีต่อจากที่คุยกันเมื่อกี้หน่อย
/blueprint

# 🔮 Mid Lane — รีวิวโค้ด (Read-Only)
/dotc รีวิวโค้ดที่เพิ่งแก้ให้หน่อย                        # ⚡ Standard In-Context
/dotc ตรงนี้แปลกไหม command เรียกกันเองได้ไหม              # 🔍 Spot-Check Design Query
/dotc รีวิวละเอียดแบบเข้มๆ ขอ fresh eyes                 # 🔬 Deep Parallel Squad Subagents
/review | /review deep

# 📖 Bot Lane — เขียนและซิงก์เอกสาร
/dotc ช่วยวาด Mermaid diagram สรุป architecture ของโมดูลนี้ให้หน่อย
/dotc ช่วยเขียน Runbook สำหรับ triage error กับขั้นตอน rotate key
/dotc ช่วยสรุป PR description จาก branch นี้ให้ที
/doc

# ⚔️ All-Lane — ตรวจสถาปัตยกรรมและสุขภาพทั้ง repo (Top → Mid → Bot)
/dotc รีวิวทั้ง repo 3 เลน
/audit
```

> **Claude Code:** ใช้ได้เฉพาะ `/defense-of-the-code` และ `/dotc` ตามด้วยภาษาธรรมชาติ — `/blueprint`, `/review`, `/doc`, `/audit` เป็นคำสั่งเฉพาะ Antigravity (ระบบจะเลือกเลนให้จากข้อความที่พิมพ์ตามหลังแทน)

### 3. ตัวอย่างผลลัพธ์ (Sample Outputs & Evals)

ดูตัวอย่างผลลัพธ์จริงทั้ง 3 เลนและชุดทดสอบ routing ได้ที่ [examples/sample-outputs.md](./examples/sample-outputs.md) และ [examples/routing-evals.md](./examples/routing-evals.md)

---

## 🎯 แนวคิดการออกแบบ

ปัญหาคลาสสิกของการใช้ AI ช่วยออกแบบ รีวิว หรือเขียนเอกสาร คือ:
1. **ยัดทุกกฎใส่ Prompt เดียวตลอดเวลา:** Context บวม เปลือง Token และ AI โฟกัสหลุด
2. **ซอย Subagent แยกทุกกฎย่อย:** รีวิวหนึ่งรอบต้องแตก 15–20 Subagent เปลืองค่าอ่าน Diff ซ้ำซ้อน
3. **ปนบทบาท Read-only Reviewer กับ Writer:** คำสั่งในไฟล์เดียวกันตีกันเอง
4. **ไม่มีตัวกรองท้ายท่อ:** AI มักเค้น nitpick, แนะนำท่ายากเกินจำเป็น (YAGNI), หรือเขียนเอกสารน้ำท่วมทุ่ง

**`defense-of-the-code` (v2.1)** จึงแบ่งงานเป็น **Symmetrical 3-Stage Pipeline** ในทั้ง 3 เลน:

> **Stage 1 · Assemble — แม่ทัพประจำเลน → Stage 2 · Teamfight — Squad เฉพาะทาง (`1 Squad = 1 File`) → Stage 3 · Deny — ผู้กรองปิดท้าย**

> **🔭 Purpose First:** ก่อนเริ่มงานทุกเลน แม่ทัพจะใช้ **`GEM OF TRUE SIGHT`** ([gem-of-true-sight.md](./references/items/gem-of-true-sight.md)) ระบุจุดประสงค์ของงานก่อน (ดึงจากบทสนทนา, PR หรือ commit ก่อน ถามกลับเฉพาะเมื่อไม่มีที่ไหนบอก) และผู้กรอง Stage 3 จะตัดสิ่งที่ไม่ตอบจุดประสงค์นั้นทิ้ง

```mermaid
flowchart TD
    USER["📥 /dotc + คำสั่งภาษาธรรมชาติ"] --> ANCIENTS["🏛️ THE ANCIENTS<br/>(00-ancient-laws.md)"]
    
    ANCIENTS -->|"🔨 Top Lane: ออกแบบโครงสร้าง"| TITAN["ELDER TITAN<br/>(Top Lane Commander)"]
    ANCIENTS -->|"🔮 Mid Lane: รีวิวโค้ด"| ORACLE["ORACLE<br/>(Mid Lane Triage Commander)"]
    ANCIENTS -->|"📖 Bot Lane: สร้าง/ซิงก์เอกสาร"| INVOKER["INVOKER<br/>(Bot Lane Commander)"]

    TITAN -->|"รวมพลตามขนาดงาน"| PS["🧭 4 Plan Squads (10 Heroes)<br/>1. Topology & Skeleton<br/>2. Domain, Data & Contracts<br/>3. Resilience & Concurrency<br/>4. Security & Rollout"]
    PS --> AA["❄️ ANCIENT APPARITION<br/>(Cold Pragmatism & YAGNI Filter)"]

    ORACLE -->|"รวมพล 2–4 Squads<br/>(1 Squad = 1 Subagent ในโหมด Deep)"| RS["⚔️ 6 Review Squads (23 Heroes)<br/>1. Topology & Style · 2. State & Contract<br/>3. Fault & Concurrency · 4. Security & Hygiene<br/>5. Scale & Telemetry · 6. Spec & Drift Radar"]
    RS --> DOOM["🔥 DOOM<br/>(Silence Filter & Verification Gate)"]

    INVOKER -->|"รวมพลตามชนิดเอกสาร"| DS["📜 4 Doc Squads (9 Heroes)<br/>1. Architecture & Decisions<br/>2. Contracts & Recipes<br/>3. Operations & Release<br/>4. Language & Presentation"]
    DS --> SILENCER["🤫 SILENCER<br/>(Global Silence Anti-Bloat Filter)"]
```

---

## 📜 THE ANCIENTS — กฎสถาปัตยกรรม 7 ข้อ

รายละเอียดฉบับเต็มอยู่ใน [`references/00-ancient-laws.md`](./references/00-ancient-laws.md):

1. **🧭 Orthogonal Decomposition:** แยกส่วนรับผิดชอบเป็นแกนที่ตั้งฉากกัน (ไม่เกิน 4 แกนรอบข้าง + 1 แกนกลาง) และเมื่อต่อเติมระบบเดิม (เช่น Guice `@Inject()` ใน Scala Play) ให้เพิ่มเมธอดใน Collaborator เดิมเพื่อไม่ให้ Constructor เปลี่ยนจน Unit Test (`*Spec`) พังทั้งระบบ
2. **🕸️ Acyclic Call Topology & Dominator Enforcement:** ห้ามเกิด Circular Dependency (`A -> B -> A`), ห้ามลัดข้าม Dominator Gatekeeper, และหาก Dominator ดูแลหลาย API Version ต้องแยกการตรวจสิทธิ์ออกจากการจัด Format Error (ห้ามทำ Modern Error Envelope รั่วใส่ Legacy Route)
3. **🪨 Leaf-Node Pure Utilities (`Fan-Out = 0`):** ฟังก์ชันใน `util/` หรือ `common/` ต้องไร้สถานะ 100% ทุกชั้นเรียกใช้ได้อิสระ แต่ห้าม Import หรือเรียก Service, Controller หรือ Repository เด็ดขาด
4. **🧪 Subgraph State Isolation:** ทุกคอมโพเนนต์ต้องรับ State Context ผ่านอินเทอร์เฟซขาเข้าอย่างชัดเจน เพื่อให้ตัดโหนด `N` ออกมาเขียน Unit Test หรือรันแยกเดี่ยวได้โดยไม่ต้องรันขั้นตอน `1..N-1`
5. **✂️ Lexical Conciseness & Casing Hierarchy:** ตั้งชื่อให้กระชับภายใน ~2–3 คำหลัก (ใช้เป็นตัวจับกลิ่น SRP) และยึดลำดับตัวอักษรตาม **(1) สไตล์เดิมของไฟล์ → (2) มาตรฐานของภาษา → (3) `snake_case`**
6. **📝 Linear Stepdown Ordering & Structural Symmetry:** เรียงเมธอดใหม่จาก `public` ลงมา `private` (`1 -> 2 -> 3`) และเรียงฟิลด์ใน Type ใหม่ให้สมมาตรกันข้ามเลเยอร์ (ห้ามสลับลำดับเมธอดหรือฟิลด์ของ `case class`/DTO เดิมในไฟล์เก่า)
7. **🦎 Contextual Homogeneity & Surgical Edits:** โค้ดที่แก้ในไฟล์เดิมต้องกลมกลืนกับเมธอดรอบข้าง และแก้เฉพาะจุดแบบ Surgical Edit

---

## ⚔️ ทำเนียบแม่ทัพและ Squads (`14 Squads`, `48 Heroes`)

### 🔨 Top Lane: Architectural Blueprint (4 Plan Squads, 10 Heroes)
- **Stage 1 · Assemble:** 🔨 **`ELDER TITAN`** ([`plan-elder-titan.md`](./references/commanders/plan-elder-titan.md))
- **Stage 3 · Deny:** ❄️ **`ANCIENT APPARITION`** ([`plan-ancient-apparition.md`](./references/commanders/plan-ancient-apparition.md))

| Plan Squad (`plan-squads/`) | Captain | Specialists |
| :--- | :--- | :--- |
| **1. Topology & Skeleton** (`squad-1-topology.md`) | 🌀 **DARK SEER** *(4-Axis, DAG & Leaf Utilities)* | • ⚓ **KUNKKA** *(Stepdown Skeleton & Naming)*<br>• 🌳 **TREANT PROTECTOR** *(Brownfield Surgical Plan & `*Spec` Guard)* |
| **2. Domain, Data & Contracts** (`squad-2-domain.md`) | 🪨 **TINY** *(Schema-First & Field Symmetry)* | • 🌌 **ENIGMA** *(State Isolation & Unit-Test Contract)*<br>• 🐻 **LONE DRUID** *(Dual-Stack Wire Contracts & Error Envelopes)* |
| **3. Resilience & Concurrency** (`squad-3-resilience.md`) | ⛈️ **DISRUPTOR** *(Failure Modes, Timeouts & Retries)* | • 🐎 **CHAOS KNIGHT** *(Multi-Instance Safety, Idempotency & Locking)* |
| **4. Security & Rollout** (`squad-4-rollout.md`) | 🧪 **VIPER** *(AuthN/AuthZ Matrix & PII Redaction)* | • 🕳️ **UNDERLORD** *(Expand-Contract DB Migration & Rollout)* |

### 🔮 Mid Lane: Progressive Code Review (6 Review Squads, 23 Heroes)
- **Stage 1 · Assemble:** 🔮 **`ORACLE`** ([`review-oracle.md`](./references/commanders/review-oracle.md)) — รัน `preflight_scan.py` และเลือก **2–4 Squads** (รองรับ **Default**, **Spot-Check**, **Deep**, และ **Bounded Fix-Verify Loop** สูงสุด 2 รอบ)
- **Stage 3 · Deny:** 🔥 **`DOOM`** ([`review-doom.md`](./references/commanders/review-doom.md)) — ตัด Nitpick และ YAGNI ทิ้ง แล้วรัน **Verification Gate**: ทุก finding ต้องมีหลักฐาน (trace หรือ read-only repro) พร้อมป้าย `CONFIRMED` / `PLAUSIBLE`

| Review Squad (`review-squads/`) | Captain | Specialists |
| :--- | :--- | :--- |
| **1. Topology & Style** (`squad-1-topology.md`) | ⛰️ **EARTHSHAKER** *(4-Axis, DAG & Polymorphic Gate)* | • 🪚 **TIMBERSAW** *(Leaf Utility `Fan-Out = 0`)*<br>• 🦏 **MAGNUS** *(Stepdown & Symmetry)*<br>• 🗡️ **SVEN** *(Naming & Casing)*<br>• 🌊 **MORPHLING** *(Brownfield Guard & Style)* |
| **2. State & Contract** (`squad-2-state.md`) | ⚡ **ARC WARDEN** *(State Isolation)* | • 🐍 **MEDUSA** *(Immutability & Domain Model)*<br>• ⏳ **FACELESS VOID** *(Boundary & Null/Option Safety)*<br>• 🍺 **BREWMASTER** *(Backward Compatibility & Legacy Envelope)* |
| **3. Fault & Concurrency** (`squad-3-fault.md`) | 👑 **WRAITH KING** *(Fault & Atomicity)* | • 🪲 **WEAVER** *(Race Conditions, Async & Idempotency)*<br>• 🛡️ **ABADDON** *(Timeouts & Backpressure)*<br>• 🔥 **PHOENIX** *(Resource Lifecycle & Leak Prevention)* |
| **4. Security & Hygiene** (`squad-4-security.md`) | 🌸 **TEMPLAR ASSASSIN** *(Ingress & Injection)* | • 🎯 **BOUNTY HUNTER** *(AuthN/AuthZ & IDOR)*<br>• 👹 **SHADOW FIEND** *(Secrets & PII Masking)*<br>• 🦂 **NYX ASSASSIN** *(SSRF & Deserialization)* |
| **5. Scale & Telemetry** (`squad-5-scale.md`) | 🚀 **TINKER** *(N+1 & Query Scale)* | • ⚙️ **CLOCKWERK** *(Triage Logs & Trace ID)*<br>• 🧪 **ALCHEMIST** *(Memory & Streaming)*<br>• 🚁 **GYROCOPTER** *(Pagination & Cache Hygiene)* |
| **6. Spec & Drift Radar** (`squad-6-drift.md`) | 🧙‍♂️ **RUBICK** *(Spec/Config Drift)* | • 🖌️ **GRIMSTROKE** *(Stale Comment Purge & Why Comments)* |

### 📖 Bot Lane: Documentation & Knowledge Sync (4 Doc Squads, 9 Heroes)
- **Stage 1 · Assemble:** 📖 **`INVOKER`** ([`doc-invoker.md`](./references/commanders/doc-invoker.md)) — ระบุ Audience, บันทึก **Sources** และวางโครงเอกสารด้วย `AGHANIM'S SCEPTER` เมื่อมี 3+ หัวข้อหลัก
- **Stage 3 · Deny:** 🤫 **`SILENCER`** ([`doc-silencer.md`](./references/commanders/doc-silencer.md)) — บังคับใช้ *Global Silence* ตัดเกริ่นนำขยะ, แปลงข้อความยาวเป็นตาราง/Mermaid, บังคับ One Fact One Place, และแทน secret/PII ด้วยค่าตัวอย่างปลอม

| Doc Squad (`doc-squads/`) | Captain | Specialists |
| :--- | :--- | :--- |
| **1. Architecture & Decisions** (`squad-1-architecture.md`) | 💡 **KEEPER OF THE LIGHT** *(`ARCHITECTURE.md` & Mermaid)* | • 🟣 **VOID SPIRIT** *(ADRs, RFCs & Why Comments)* |
| **2. Contracts & Recipes** (`squad-2-contracts.md`) | 📕 **WARLOCK** *(API Contracts, Schemas & `.env.example`)* | • 🐍 **SHADOW SHAMAN** *(Cookbooks, Bruno/Postman & `cURL`)* |
| **3. Operations & Release** (`squad-3-operations.md`) | 🦌 **CHEN** *(`README.md` & Onboarding)* | • 🛡️ **OMNIKNIGHT** *(Runbooks, Triage & Incident SOPs)*<br>• ⚡ **ZEUS** *(PR Summaries, `CHANGELOG.md` & Migration Guides)* |
| **4. Language & Presentation** (`squad-4-polish.md`) | 💎 **CRYSTAL MAIDEN** *(Wording Polish & Unslop)* | • 🦋 **ENCHANTRESS** *(Heading Numbering, Tables & Render Check)* |

### ⚔️ All-Lane: Whole-Repo Health Audit ([`audit-all-lanes.md`](./references/commanders/audit-all-lanes.md))
รันแบบ **3-Phase Sequential Pipeline** เมื่อสั่ง `/audit` เพื่อแก้ปัญหา *การรีวิวโดยไม่มีโจทย์*:
1. **Phase 1 · Top Lane:** `ELDER TITAN` สกัดแผนผัง As-Is ออกมาเป็น **System Invariants Baseline**
2. **Phase 2 · Mid Lane:** `ORACLE` และ `DOOM` ตรวจทั้ง repo เทียบกับ Invariants จาก Phase 1
3. **Phase 3 · Bot Lane:** `INVOKER` และ `SILENCER` เทียบผลกับเอกสารใน repo เพื่อชี้เป้า Stale Docs และ Undocumented Invariants

---

## 🎒 Items & Hero Kit

- **Items (`references/items/`):** ขั้นตอนที่ใช้เฉพาะบางงานหรือแชร์ข้ามเลน (จำกัดเลนละไม่เกิน 6 ชิ้น + `AGHANIM'S SHARD` แบบ slot-free) ดูตารางเงื่อนไขทั้งหมดใน [SKILL.md](./SKILL.md#items-referencesitems-1-item--1-file)
- **Hero Kit (`Passive / Active / Ultimate`):** ฮีโร่ที่แปลงแล้วจะทำงานเฉพาะสกิลที่ตรงกับสัญญาณใน input และแสดงชื่อสกิลที่ใช้ใน manifest เช่น `SHADOW FIEND (Passive + Active 2)` ดูรายละเอียดการออกแบบใน [authoring.md](./references/authoring.md)

---

## 📂 โครงสร้างไฟล์ใน Repository

```text
defense-of-the-code/
├── SKILL.md                        # Entrypoint & 3-Lane Intent Router
├── plugin.json                     # Plugin Manifest สำหรับ Antigravity
├── install.sh / uninstall.sh       # สคริปต์ติดตั้งและถอนการติดตั้ง (Antigravity / --claude)
├── templates/claude-dotc-alias.md  # แม่แบบ /dotc alias สำหรับ Claude Code
├── examples/                       # ตัวอย่างผลลัพธ์จริงและ Routing Evals (ไม่โหลดตอน runtime)
├── scripts/
│   ├── preflight_scan.py           # สแกน git diff, Invariants Ledger, Law 3 & Law 5 Hints
│   ├── doc_candidate_finder.py     # กวาดหาไฟล์ Spec/Doc/Config ในโปรเจกต์
│   └── validate_skill.py           # ตรวจ links, hero counts, item slots, Hero Kits, cross-lane refs
├── tests/                          # Unit tests (stdlib unittest)
└── references/
    ├── 00-ancient-laws.md          # กฎสถาปัตยกรรม 7 ข้อ
    ├── authoring.md                # กฎสำหรับแก้ไขตัว skill เอง
    ├── commanders/                 # แม่ทัพเปิดเลน, ผู้กรองปิดท้าย และ All-Lane Orchestrator
    ├── items/                      # Shared & conditional items (8 files)
    └── heroes/                     # 14 Squads (1 Squad = 1 File, 42 Squad Heroes)
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
