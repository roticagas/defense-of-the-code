# 🏰 Defense of the Code (`defense-of-the-code`)

> **3-Lane Multi-Commander & Squad Software Architecture, Code Review & Documentation Skill สำหรับ Google Antigravity และ Claude Code**  
> ดำเนินการภายใต้ปรัชญา **ทางสายกลาง (The Middle Path — Proportional Complexity)** ผสานหลัก **ทฤษฎีกราฟ การแยกส่วนโมดูลเชิงตั้งฉาก และการตัดตอนสถานะ (Graph Topology, Orthogonal Decomposition & State Isolation)** เข้ากับระบบ **3-Lane Multi-Commander & Squad Progressive Disclosure (`1 Squad = 1 File`)** ที่แบ่งแผนที่ออกเป็น **3 เลนหลัก (🔨 Top Lane: Plan / 🔮 Mid Lane: Review / 📖 Bot Lane: Doc)** รวม **14 Squads, 48 ฮีโร่ไม่ซ้ำกัน**

---

## 🎯 แนวคิดการออกแบบ (Symmetrical 3-Lane Multi-Squad Pipeline)

ปัญหาคลาสสิกของการใช้ AI ช่วยออกแบบระบบ รีวิวโค้ด หรือเขียนเอกสาร คือ:
1. **ถ้ายัดทุกกฎใส่ Prompt เดียวตลอดเวลา:** Context บวม เปลือง Token และ AI โฟกัสหลุด
2. **ถ้าซอย Subagent แยกทุกกฎย่อย:** เวลาตรวจโค้ดรอบนึงต้องแตก 15–20 Subagent เปลืองค่าอ่าน Diff ซ้ำซ้อน
3. **ถ้าปนบทบาทคนตรวจโค้ด (Read-only) กับคนเขียนเอกสาร (Writer):** คำสั่งในไฟล์เดียวกันตีกันเอง
4. **ถ้าไม่มีตัวกรองขั้นสุดท้าย:** AI มักเค้นหาเรื่องจุกจิกมาติ (Nitpicking), แนะนำท่ายากเกินความจำเป็น (YAGNI), หรือเขียนเอกสารน้ำท่วมทุ่ง

**`defense-of-the-code` (v2.1)** จึงจัดโครงสร้างแบบ **Symmetrical 3-Stage Squad Pipeline** ในทั้ง **3 Lanes**:
> **Stage 1 · Assemble — แม่ทัพประจำเลน (Lane Commander) $\rightarrow$ Stage 2 · Teamfight — หน่วยรบผู้เชี่ยวชาญเฉพาะทาง (`14 Squads`, `1 Squad = 1 File`) $\rightarrow$ Stage 3 · Deny — ผู้กรองปิดท้าย (Final Filter)**

> **🔭 Purpose First:** ก่อนเริ่มงานทุกเลน แม่ทัพจะซื้อไอเทม 💠 **`GEM OF TRUE SIGHT`** ([`gem-of-true-sight.md`](./references/items/gem-of-true-sight.md)) เพื่อระบุให้ชัดว่างานนี้ทำไปเพื่ออะไร (ดึงจากบทสนทนา, PR หรือ commit ก่อน ถามกลับเฉพาะเมื่อไม่มีที่ไหนบอก) เพราะถามคำถามเดียวตอนเริ่ม ใช้แรงน้อยกว่าต้องรื้อแผน รีวิว หรือเอกสารทีหลัง และผู้กรองปิดท้ายจะตัดสิ่งที่ไม่ตอบจุดประสงค์นั้นทิ้ง

```mermaid
flowchart TD
    USER["📥 ผู้ใช้เรียก /dotc + คำสั่งภาษาธรรมชาติ"] --> ANCIENTS["🏛️ THE ANCIENTS<br/>(00-ancient-laws.md)"]
    
    ANCIENTS -->|"🔨 Top Lane: ออกแบบโครงสร้าง"| TITAN["ELDER TITAN<br/>(Top Lane Commander)"]
    ANCIENTS -->|"🔮 Mid Lane: รีวิวโค้ด"| ORACLE["ORACLE<br/>(Mid Lane Triage Commander)"]
    ANCIENTS -->|"📖 Bot Lane: สร้าง/ซิงก์เอกสาร"| INVOKER["INVOKER<br/>(Bot Lane Commander)"]

    TITAN -->|"รวมพลตามขนาดงาน"| PS["🧭 4 Plan Squads (10 Heroes)<br/>1. Topology & Skeleton (Capt: Dark Seer + 2)<br/>2. Domain, Data & Contracts (Capt: Tiny + 2)<br/>3. Resilience & Concurrency (Capt: Disruptor + 1)<br/>4. Security & Rollout (Capt: Viper + 1)"]
    PS --> AA["❄️ ANCIENT APPARITION<br/>(Cold Pragmatism & YAGNI Filter)"]

    ORACLE -->|"รวมพล 3-4 Squads<br/>(1 Squad = 1 Subagent ในโหมด Deep)"| RS["⚔️ 6 Review Squads (23 Heroes)<br/>1. Topology & Style (Capt: Earthshaker + 4)<br/>2. State & Contract (Capt: Arc Warden + 3)<br/>3. Fault & Concurrency (Capt: Wraith King + 3)<br/>4. Security & Hygiene (Capt: Templar Assassin + 3)<br/>5. Scale & Telemetry (Capt: Tinker + 3)<br/>6. Spec & Drift Radar (Capt: Rubick + 1)"]
    RS --> DOOM["🔥 DOOM<br/>(Silence Filter & Verdict Arbiter)"]

    INVOKER -->|"รวมพลตามชนิดเอกสาร"| DS["📜 4 Doc Squads (9 Heroes)<br/>1. Architecture & Decisions (Capt: Keeper of the Light + 1)<br/>2. Contracts & Recipes (Capt: Warlock + 1)<br/>3. Operations & Release (Capt: Chen + 2)<br/>4. Language & Presentation (Capt: Crystal Maiden + 1)"]
    DS --> SILENCER["🤫 SILENCER<br/>(Global Silence Anti-Bloat Filter)"]
```

---

## 📜 THE ANCIENTS — 7 หลักการสถาปัตยกรรมและวิศวกรรมซอฟต์แวร์

รายละเอียดฉบับเต็มอยู่ใน [`references/00-ancient-laws.md`](./references/00-ancient-laws.md):

1. **🧭 Law 1 — Orthogonal Decomposition (4-Axis + Core & Brownfield Constructor Guard):** แยกส่วนรับผิดชอบออกเป็นแกนหน้าที่ที่ตั้งฉากกัน (ไม่เกิน 4 แกนรอบข้าง + 1 แกนกลาง) และเมื่อต่อเติมระบบเดิม (เช่น Guice `@Inject()` ใน Scala Play) ให้เพิ่มเมธอดใน Collaborator เดิมในแกนที่ตรงกันเพื่อไม่ให้ Constructor เปลี่ยนจน Unit Test (`*Spec`) พังทั้งระบบ
2. **🕸️ Law 2 — Acyclic Call Topology & Dominator Enforcement (Strict DAG & Envelope Adaptability):** ห้ามเกิด Circular Dependency (`A -> B -> A`), ห้ามลัดวงจรข้าม Dominator Gatekeeper, และหาก Dominator ดูแลหลาย API Version ต้องแยกการตรวจสิทธิ์ออกจากการจัด Format Error (ห้ามทำ Modern Error Envelope รั่วไหลใส่ Legacy Route)
3. **🪨 Law 3 — Leaf-Node Pure Utilities (`Fan-Out = 0` Invariant):** ฟังก์ชันใน `util/` หรือ `common/` ต้องไร้สถานะ 100% ทุกชั้นเรียกใช้ได้อิสระ (`Unrestricted Fan-In`) แต่ห้าม Import หรือเรียก Service, Controller หรือ Repository เด็ดขาด (`Out-Degree = 0`)
4. **🧪 Law 4 — Subgraph State Isolation & Explicit Context Injection:** ทุกคอมโพเนนต์ต้องรับ State Context เข้ามาอย่างชัดเจนที่อินเทอร์เฟซขาเข้า เพื่อให้ตัดโหนดที่ $N$ ออกมาเขียน Unit Test หรือรันแยกเดี่ยวได้โดยไม่ต้องรันขั้นตอนที่ `1..N-1`
5. **✂️ Law 5 — Lexical Conciseness (~2–3 Lexemes) & Idiomatic Casing Hierarchy:** ตั้งชื่อให้กระชับภายใน ~2–3 คำหลัก (ใช้เป็นตัวตรวจจับกลิ่น SRP) และยึดลำดับตัวอักษรตาม **(1) สไตล์เดิมของไฟล์นั้น $\rightarrow$ (2) มาตรฐานของภาษา $\rightarrow$ (3) `snake_case`**
6. **📝 Law 6 — Linear Execution Ordering (Stepdown Rule) & Structural Symmetry:** เรียงเมธอดที่เขียนใหม่จาก `public` ลงมา `private` (`1 -> 2 -> 3`) และเรียงฟิลด์ใน Type ที่สร้างใหม่ให้สมมาตรกันข้ามเลเยอร์ (**ห้ามสั่งสลับลำดับเมธอดเดิมหรือฟิลด์ของ `case class`/DTO เดิมในไฟล์เก่า**)
7. **🦎 Law 7 — Contextual Stylistic Homogeneity & Surgical Edits:** โค้ดที่แก้ในไฟล์เดิมต้องกลมกลืนกับเมธอดรอบข้าง และแก้เฉพาะจุดแบบ Surgical Edit

---

## ⚔️ ทำเนียบแม่ทัพและทีมฮีโร่ทั้ง 3 Lanes (`14 Squads`, `48 Heroes`, `1 Squad = 1 File`)

### 🔨 Top Lane: Architectural Blueprint (ออกแบบและวางแผนก่อนเขียนโค้ด — 4 Plan Squads, 10 Heroes)
- **แม่ทัพเปิดเลน (Stage 1 · Assemble):** 🔨 **`ELDER TITAN`** ([`plan-elder-titan.md`](./references/commanders/plan-elder-titan.md))
- **ผู้กรองแผนปิดท้าย (Stage 3 · Deny):** ❄️ **`ANCIENT APPARITION`** ([`plan-ancient-apparition.md`](./references/commanders/plan-ancient-apparition.md))

| Plan Squad (`plan-squads/`) | กัปตันทีม (Captain) | ลูกทีมในสังกัด (`1 Squad = 1 File`) |
| :--- | :--- | :--- |
| **1. Topology & Skeleton** (`squad-1-topology.md`) | 🌀 **DARK SEER** *(4-Axis, DAG & Leaf Utilities)* | • ⚓ **KUNKKA** *(Linear Stepdown Skeleton & ~2–3 Lexemes)*<br>• 🌳 **TREANT PROTECTOR** *(Brownfield Surgical Plan & `*Spec` Guard)* |
| **2. Domain, Data & Contracts** (`squad-2-domain.md`) | 🪨 **TINY** *(Schema-First & Field Symmetry)* | • 🌌 **ENIGMA** *(Subgraph State Isolation & Unit-Test Contract)*<br>• 🐻 **LONE DRUID** *(Dual-Stack Wire Contracts & Error Envelopes)* |
| **3. Resilience & Concurrency** (`squad-3-resilience.md`) | ⛈️ **DISRUPTOR** *(Failure Modes, Timeouts & Retries)* | • 🐎 **CHAOS KNIGHT** *(Multi-Instance Safety, Idempotency & Locking)* |
| **4. Security & Rollout** (`squad-4-rollout.md`) | 🧪 **VIPER** *(AuthN/AuthZ Scope Matrix & PII Redaction)* | • 🕳️ **UNDERLORD** *(Expand-Contract DB Migration & Rollout Sequence)* |

---

### 🔮 Mid Lane: Progressive Code Review (ตรวจโค้ด 3 ด่าน Read-Only — 6 Review Squads, 23 Heroes)
- **แม่ทัพคัดกรอง (Stage 1 · Assemble):** 🔮 **`ORACLE`** ([`review-oracle.md`](./references/commanders/review-oracle.md)) — รัน `preflight_scan.py` และรวมพล **2–4 Squads** (รองรับโหมด **Default**, **Spot-Check**, **Deep** และ **Bounded Fix-Verify Loop** สูงสุด 2 รอบ)
- **ผู้ตัดสินปิดท้าย (Stage 3 · Deny):** 🔥 **`DOOM`** ([`review-doom.md`](./references/commanders/review-doom.md)) — ตัด Nitpick, YAGNI และ High-Churn Brownfield Demands ทิ้ง แล้วผ่าน **Verification Gate**: ทุก finding ต้องมีหลักฐาน (trace หรือ read-only repro) และติดป้าย `CONFIRMED` / `PLAUSIBLE` พร้อมพับ Routing Manifest ไว้ท้ายรายงาน

| Review Squad (1 Squad = 1 Subagent ในโหมด Deep) | กัปตันทีม (Captain) | ลูกทีมในสังกัด (`1 Squad = 1 File`) |
| :--- | :--- | :--- |
| **1. Topology & Style** (`squad-1-topology.md`) | ⛰️ **EARTHSHAKER** *(4-Axis, DAG & Polymorphic Gate)* | • 🪚 **TIMBERSAW** *(Leaf Utility `Fan-Out = 0`)*<br>• 🦏 **MAGNUS** *(Stepdown & Symmetry)*<br>• 🗡️ **SVEN** *(~2–3 Lexeme Naming & Casing)*<br>• 🌊 **MORPHLING** *(Brownfield Guard & Style)* |
| **2. State & Contract** (`squad-2-state.md`) | ⚡ **ARC WARDEN** *(State Isolation)* | • 🐍 **MEDUSA** *(Immutability & Domain Model)*<br>• ⏳ **FACELESS VOID** *(Boundary & Null/Option Safety)*<br>• 🍺 **BREWMASTER** *(Backward Compatibility & Legacy Error Envelope)* |
| **3. Fault & Concurrency** (`squad-3-fault.md`) | 👑 **WRAITH KING** *(Fault & Atomicity)* | • 🪲 **WEAVER** *(Race Conditions, Async & Idempotency)*<br>• 🛡️ **ABADDON** *(Timeouts & Backpressure)*<br>• 🔥 **PHOENIX** *(Resource Lifecycle & Leak Prevention)* |
| **4. Security & Hygiene** (`squad-4-security.md`) | 🌸 **TEMPLAR ASSASSIN** *(Ingress & Injection)* | • 🎯 **BOUNTY HUNTER** *(AuthN/AuthZ & IDOR)*<br>• 👹 **SHADOW FIEND** *(Secrets & PII Sink Masking)*<br>• 🦂 **NYX ASSASSIN** *(SSRF & Deserialization)* |
| **5. Scale & Telemetry** (`squad-5-scale.md`) | 🚀 **TINKER** *(N+1 & Query Scale)* | • ⚙️ **CLOCKWERK** *(10s Triage Logs & Trace ID)*<br>• 🧪 **ALCHEMIST** *(Memory Footprint & Streaming)*<br>• 🚁 **GYROCOPTER** *(Pagination Caps & Cache Hygiene)* |
| **6. Spec & Drift Radar** (`squad-6-drift.md`) | 🧙‍♂️ **RUBICK** *(Spec/Config Drift)* | • 🖌️ **GRIMSTROKE** *(Stale Comment Purge & High-Signal Why)* |

---

### 📖 Bot Lane: Documentation & Knowledge Sync (สร้างและอัปเดตเอกสารทางเทคนิค — 4 Doc Squads, 9 Heroes)
- **แม่ทัพเปิดเลน (Stage 1 · Assemble):** 📖 **`INVOKER`** ([`doc-invoker.md`](./references/commanders/doc-invoker.md)) — ระบุผู้อ่าน (Audience) ทุกเอกสาร ว่าใครอ่านและเปิด repository ได้หรือไม่ จดไฟล์ทุกไฟล์ที่อ่านไว้ในบรรทัด **Sources** ให้ฮีโร่เขียนจากชุดเดียวกันและ SILENCER ใช้ตรวจความถูกต้อง แล้วเมื่อเป็นเอกสารหลายบทจะซื้อไอเทม 🔱 **`AGHANIM'S SCEPTER`** ([`aghanims-scepter.md`](./references/items/aghanims-scepter.md)) มาวางโครงเอกสาร (Document Outline) ก่อนฮีโร่ลงมือเขียน: แยกเนื้อหาหลัก/ภาคผนวก เรียงตามเส้นทางผู้อ่าน และหัวข้อย่อยสม่ำเสมอ (เอกสารเดิมจะรายงานจุดที่ผิดโครงแทนการรื้อ)
- **ผู้ตัดน้ำท่วมทุ่งปิดท้าย (Stage 3 · Deny):** 🤫 **`SILENCER`** ([`doc-silencer.md`](./references/commanders/doc-silencer.md)) — บังคับใช้ *Global Silence* ตัดเกริ่นนำขยะ เปลี่ยนข้อความยาวๆ เป็นตารางและไดอะแกรม Mermaid ตัดสิ่งที่ผู้อ่านใช้ไม่ได้ (path/ชื่อ class ภายใน เมื่อผู้อ่านไม่มี repository) ให้ข้อเท็จจริงหนึ่งเรื่องอยู่ที่เดียว และแทน secret/ข้อมูลส่วนตัว (token, เลขบัตร, อีเมล, hostname ภายใน) ด้วยค่าตัวอย่างปลอม

| Doc Squad (`doc-squads/`) | กัปตันทีม (Captain) | ลูกทีมในสังกัด (`1 Squad = 1 File`) |
| :--- | :--- | :--- |
| **1. Architecture & Decisions** (`squad-1-architecture.md`) | 💡 **KEEPER OF THE LIGHT** *(`ARCHITECTURE.md` & Mermaid Diagrams)* | • 🟣 **VOID SPIRIT** *(ADRs, RFC Rationales & High-Signal "Why" Comments)* |
| **2. Contracts & Recipes** (`squad-2-contracts.md`) | 📕 **WARLOCK** *(API Contracts, Schemas & `.env.example`)* | • 🐍 **SHADOW SHAMAN** *(Consumer Cookbooks, Bruno/Postman & `cURL` Recipes)* |
| **3. Operations & Release** (`squad-3-operations.md`) | 🦌 **CHEN** *(`README.md` & Developer Onboarding)* | • 🛡️ **OMNIKNIGHT** *(Operational Runbooks, Alert Triage & Incident SOPs)*<br>• ⚡ **ZEUS** *(PR Summaries, `CHANGELOG.md` & Migration Guides)* |
| **4. Language & Presentation** (`squad-4-polish.md`) | 💎 **CRYSTAL MAIDEN** *(Wording Polish: One Term per Concept, Language Mix & Meaning Lock)* | • 🦋 **ENCHANTRESS** *(Formatting: Heading Numbering, Tables, Code Blocks & Render Check)* |

---

### ⚔️ All-Lane: Whole-Repo Architecture & Health Audit (รัน 3 เลนต่อเนื่อง — [`audit-all-lanes.md`](./references/commanders/audit-all-lanes.md))
เมื่อผู้ใช้ต้องการ **"รีวิวทั้ง repo"** หรือสั่ง `/audit` ระบบจะรันแบบ **3-Phase Sequential Pipeline** เพื่อแก้ปัญหา *การรีวิวโดยไม่มีโจทย์*:
1. **Phase 1 · Top Lane (Architecture Discovery):** `ELDER TITAN` สกัดแผนผังสถาปัตยกรรม As-Is (4-Axis Partitioning, Dependency DAG, State Boundaries, Dominator Gatekeepers) ออกมาเป็น **System Invariants Baseline ("โจทย์ของระบบ")**
2. **Phase 2 · Mid Lane (Architecture & Code Audit):** `ORACLE` และ `DOOM` ตรวจจับโค้ดทั้ง repo เทียบกับ Invariants ของ Phase 1 (ปลดล็อกกฎ untouched-line ของ DOOM สำหรับข้อบกพร่องระดับสถาปัตยกรรม กฎ 1–7, ความปลอดภัย และความทนทานต่อ Fault)
3. **Phase 3 · Bot Lane (Doc & Drift Radar):** `INVOKER` และ `SILENCER` นำ Invariants และผลตรวจโค้ดไปเทียบกับเอกสารจริงใน repo เพื่อชี้เป้าเอกสารที่ล้าสมัย (Stale Docs), กฎสำคัญที่ยังไม่มีใครบันทึก (Undocumented Invariants), และจัดทำแผนอัปเดตเอกสาร (Action Plan)

---

## 🎒 ไอเทม (Items — `1 Item = 1 File`)

แม่ทัพและฮีโร่ผูกกับเลนเดียว ส่วน **ไอเทม** คือขั้นตอนที่แม่ทัพซื้อมาใช้เอง หรือส่งต่อให้ฮีโร่ที่เรียกมา ใช้เฉพาะงานที่ต้องการ หรือแชร์ข้ามเลนได้

**กติกาไอเทม**
1. **ทำเป็นไอเทมเมื่อ:** (ก) เลนนั้นใช้แค่บางงาน หรือ (ข) ใช้ร่วมกันตั้งแต่ 2 เลนขึ้นไป ถ้าเลนเดียวใช้ทุกครั้ง ให้เขียนไว้ในไฟล์แม่ทัพ ถ้าเป็นงานผู้เชี่ยวชาญที่เขียนเนื้อหาหรือหา finding ให้เป็นฮีโร่
2. **เงื่อนไขการซื้อ:** บรรทัดแรกของไฟล์ไอเทมต้องบอกว่าใครซื้อได้และซื้อเมื่อไหร่ อ่านไฟล์ไอเทมเฉพาะเมื่อเงื่อนไขตรงกับงานตรงหน้า
3. **ช่องเก็บของ 6 ช่อง:** แต่ละเลนถือไอเทมได้ไม่เกิน 6 ชิ้น (`AGHANIM'S SHARD` กินเป็น passive ไม่เปลืองช่อง) ถ้าจะเพิ่มชิ้นที่ 7 ต้องรวมหรือเลิกใช้ชิ้นเดิมก่อน
4. **ผลลัพธ์ลง manifest:** ไอเทมเติมบรรทัดใน manifest ของแม่ทัพ (`Purpose`, `Outline`) หรือเป็นกฎที่ผู้กรอง Stage 3 ใช้ ไม่เพิ่ม Stage ใหม่
5. **ไม่นับเป็นฮีโร่:** ไม่นับรวมในจำนวนฮีโร่/Squad และไม่อยู่ใต้กฎห้ามซ้ำข้ามเลน

| ไอเทม | ผู้ซื้อ | เงื่อนไข |
| :--- | :--- | :--- |
| 💠 **`GEM OF TRUE SIGHT`** ([`gem-of-true-sight.md`](./references/items/gem-of-true-sight.md)) | `ELDER TITAN`, `ORACLE`, `INVOKER` | ทุกงาน ตอนเริ่ม Stage 1 |
| 👁️ **`OBSERVER WARD`** ([`observer-ward.md`](./references/items/observer-ward.md)) | `ELDER TITAN` | งาน Blueprint ระดับ Standard/Multi-Axis ที่เจอทางแยกหรือสมมติฐานสำคัญ (หรือเมื่อสั่ง `คุยก่อน` / `discuss`) |
| 🔱 **`AGHANIM'S SCEPTER`** ([`aghanims-scepter.md`](./references/items/aghanims-scepter.md)) | `INVOKER` | เอกสารที่มีสารบัญหรือหัวข้อหลัก 3 หัวข้อขึ้นไป |
| 🧥 **`GLIMMER CAPE`** ([`glimmer-cape.md`](./references/items/glimmer-cape.md)) | `ELDER TITAN` → `VIPER`, `ORACLE` → `SHADOW FIEND`, `SILENCER` | เมื่อเรียก VIPER หรือ SHADOW FIEND และทุกเอกสารที่ SILENCER กรอง |
| 🗡️ **`DIFFUSAL BLADE`** ([`diffusal-blade.md`](./references/items/diffusal-blade.md)) | `ANCIENT APPARITION`, `DOOM`, `INVOKER` → `CRYSTAL MAIDEN`, `SILENCER` | ทุก Blueprint, ข้อความรีวิว, และเอกสารข้อความทั่วไป (Unslop Catalog) |
| 🪞 **`MANTA STYLE`** ([`manta-style.md`](./references/items/manta-style.md)) | `ELDER TITAN` → `KUNKKA`/`TINY`, `ORACLE` → `EARTHSHAKER`/`MAGNUS` | คลาสที่มีหลาย flow (`UseCase`/`Service`) หรือการ refactor pipeline |
| 📘 **`TOME OF KNOWLEDGE`** ([`tome-of-knowledge.md`](./references/items/tome-of-knowledge.md)) | `ANCIENT APPARITION`, `DOOM`, `SILENCER` | ท้าย Stage 3 ของงานที่ไม่ใช่การแก้จุดเล็ก เพื่อเปิดวงสนทนาเรื่อง Stress Point, Intent Check, Systemic Takeaway หรือ Knowledge Gap |
| 🔹 **`AGHANIM'S SHARD`** ([`aghanims-shard.md`](./references/items/aghanims-shard.md)) *(slot-free)* | `ELDER TITAN`, `ORACLE`, `INVOKER` | เมื่อ repo มี `.dotc/system-invariants.md` หรือระหว่าง All-Lane Audit |

---

## 🧙 ชุดสกิลฮีโร่ (Hero Kit — นำร่อง: Crystal Maiden, Enchantress, Shadow Fiend)

กฎของฮีโร่แต่ละตัวถูกแบ่งตาม **ว่าทำงานเมื่อไหร่** แม่ทัพจึงใช้แค่สกิลที่งานนั้นต้องการ

| ช่อง | จำนวน | ทำงานเมื่อ |
| :--- | :--- | :--- |
| 🟢 **Passive** | 1 | ทุกครั้งที่ฮีโร่ถูกเรียก |
| 🔵 **Active** | 1–3 | เมื่อเจอสัญญาณที่ระบุไว้ในงาน (รูปแบบใน diff, ลักษณะของเอกสาร) |
| 🟣 **Ultimate** | 0–1 | ท่าที่กินแรงที่สุด (รัน script, อ่านเกิน diff, แตะทั้งเอกสาร) ใช้เฉพาะเมื่อเข้าเงื่อนไข |

- **ไม่แต่งสกิลเติมช่อง:** ฮีโร่ที่ไม่มีท่าใหญ่จริง ไม่ต้องมี Ultimate
- **manifest ระบุสกิลที่ใช้:** เช่น `SHADOW FIEND (Passive + Active 2)`
- **Passive ที่ซ้ำกัน 2 ตัวขึ้นไป ย้ายไปเป็นไอเทม**
- ฮีโร่ที่ยังไม่แปลง ใช้รายการกฎเดิม และกฎทุกข้อใช้ทุกครั้งที่ถูกเรียก

---

## 📂 โครงสร้างไฟล์ใน Repository

```text
defense-of-the-code/
├── SKILL.md                                      # ไฟล์คำสั่งหลักและ 3-Lane Intent Router (Top / Mid / Bot Lane)
├── plugin.json                                   # Plugin Manifest สำหรับ Antigravity
├── install.sh                                    # สคริปต์ติดตั้งและอัปเดตอัตโนมัติ (Antigravity / `--claude`)
├── uninstall.sh                                  # สคริปต์ถอนการติดตั้ง
├── README.md                                     # เอกสารคู่มือการใช้งานฉบับเต็ม
├── templates/
│   └── claude-dotc-alias.md                      # แม่แบบ alias skill `/dotc` สำหรับ Claude Code (install.sh สร้างให้)
├── scripts/
│   ├── preflight_scan.py                         # สแกน git diff, Invariants Ledger, Cross-Version Hazards, Law 3 & Law 5 Hints
│   ├── doc_candidate_finder.py                   # กวาดหาไฟล์ Spec/Doc/Config ในโปรเจกต์
│   └── validate_skill.py                         # ตรวจ broken links, hero counts, item slots, cross-lane refs และ slash commands
├── tests/                                        # Unit tests (stdlib unittest) สำหรับ scripts/
└── references/
    ├── 00-ancient-laws.md                        # กฎเหล็กสูงสุด 7 ข้อ (The Ancients)
    ├── authoring.md                              # กฎสำหรับแก้ตัว skill เอง (เพิ่ม hero, item, Hero Kit) ไม่ถูกโหลดตอนใช้งานปกติ
    ├── commanders/                               # แม่ทัพเปิดเลน, ผู้กรองปิดท้าย (6 Heroes) และ All-Lane Orchestrator
    │   ├── plan-elder-titan.md
    │   ├── plan-ancient-apparition.md
    │   ├── review-oracle.md
    │   ├── review-doom.md
    │   ├── doc-invoker.md
    │   ├── doc-silencer.md
    │   └── audit-all-lanes.md
    ├── items/                                    # ไอเทมที่แม่ทัพซื้อมาถือ (ใช้เฉพาะงาน / แชร์ข้ามเลน)
    │   ├── gem-of-true-sight.md                  #    ทุกเลน: ถามจุดประสงค์ก่อนเริ่มงาน (Purpose First)
    │   ├── observer-ward.md                      #    🔨 Top Lane: คุยทางแยกและเช็กสมมติฐานก่อนออกแบบ (Pre-Flight Alignment)
    │   ├── aghanims-scepter.md                   #    📖 Bot Lane: โครงเอกสารหลายบท (Document Outline)
    │   ├── glimmer-cape.md                       #    ทุกเลน: นิยามข้อมูลอ่อนไหวและวิธีปิดบัง (PII & Secrets)
    │   ├── diffusal-blade.md                     #    ทุกเลน: แคตตาล็อกกำจัด AI Slop & วลีเยิ่นเย้อ (Unslop Purge)
    │   ├── manta-style.md                        #    🔨 Top + 🔮 Mid: Intra-Class Layering & Sibling Symmetry
    │   ├── tome-of-knowledge.md                  #    ทุกเลน: คุยหลังทำเสร็จ (Stress Point, Intent Check, Systemic Takeaway, Knowledge Gap)
    │   └── aghanims-shard.md                     #    ทุกเลน (slot-free): โหลด .dotc/system-invariants.md
    └── heroes/                                   # คลังฮีโร่ 14 Squads (1 Squad = 1 File, 42 Squad Heroes)
        ├── plan-squads/                          # 🔨 Top Lane: 4 Plan Squads (10 Heroes)
        │   ├── squad-1-topology.md               #    Dark Seer, Kunkka, Treant Protector
        │   ├── squad-2-domain.md                 #    Tiny, Enigma, Lone Druid
        │   ├── squad-3-resilience.md             #    Disruptor, Chaos Knight
        │   └── squad-4-rollout.md                #    Viper, Underlord
        ├── review-squads/                        # 🔮 Mid Lane: 6 Review Squads (23 Heroes)
        │   ├── squad-1-topology.md               #    Earthshaker, Timbersaw, Magnus, Sven, Morphling
        │   ├── squad-2-state.md                  #    Arc Warden, Medusa, Faceless Void, Brewmaster
        │   ├── squad-3-fault.md                  #    Wraith King, Weaver, Abaddon, Phoenix
        │   ├── squad-4-security.md               #    Templar Assassin, Bounty Hunter, Shadow Fiend, Nyx Assassin
        │   ├── squad-5-scale.md                  #    Tinker, Clockwerk, Alchemist, Gyrocopter
        │   └── squad-6-drift.md                  #    Rubick, Grimstroke
        └── doc-squads/                           # 📖 Bot Lane: 4 Doc Squads (9 Heroes)
            ├── squad-1-architecture.md           #    Keeper of the Light, Void Spirit
            ├── squad-2-contracts.md              #    Warlock, Shadow Shaman
            ├── squad-3-operations.md             #    Chen, Omniknight, Zeus
            └── squad-4-polish.md                 #    Crystal Maiden, Enchantress
```

---

## 📦 การติดตั้ง (Installation)

| แพลตฟอร์ม | ติดตั้งทุกโปรเจกต์ (Global) | ติดตั้งเฉพาะโปรเจกต์ (Workspace) |
| :--- | :--- | :--- |
| **Google Antigravity** | `./install.sh` $\rightarrow$ `~/.gemini/config/skills/` | `./install.sh --workspace [DIR]` $\rightarrow$ `[DIR]/.agents/skills/` |
| **Claude Code** | `./install.sh --claude` $\rightarrow$ `~/.claude/skills/` | `./install.sh --claude --workspace [DIR]` $\rightarrow$ `[DIR]/.claude/skills/` |

ติดตั้งจาก GitHub โดยไม่ต้อง clone:

```bash
curl -fsSL https://raw.githubusercontent.com/roticagas/defense-of-the-code/main/install.sh | bash -s -- --claude
```

- รันจาก repo ที่ clone ไว้จะสร้างเป็น **symlink** (แก้ไฟล์ใน repo แล้วมีผลทันที) ส่วนรันผ่าน `curl` จะ `git clone` ลงปลายทาง
- **Claude Code:** สร้าง alias skill `/dotc` ให้อัตโนมัติ (ถ้ามี skill ชื่อ `dotc` ของคนอื่นอยู่แล้วจะข้าม ไม่เขียนทับ) และเปิด session ใหม่เพื่อให้โหลด skill
- `--plugin` ใช้ได้เฉพาะ Antigravity
- ถอนการติดตั้งด้วย `./uninstall.sh` พร้อม flag ชุดเดียวกัน (เช่น `./uninstall.sh --claude`)

---

## 💡 วิธีเรียกใช้งาน (Usage)

สามารถเรียก `/defense-of-the-code` (หรือพิมพ์ย่อ `/dotc`) ตามด้วยคำสั่งภาษาธรรมชาติได้ทันที:

```text
# 🔨 Top Lane: ออกแบบและวางแผนโครงสร้างโค้ด (ELDER TITAN -> 4 Plan Squads -> ANCIENT APPARITION)
/dotc ช่วยออกแบบฟีเจอร์คำนวณภาษีต่อจากที่คุยกันเมื่อกี้หน่อย
/blueprint

# 🔮 Mid Lane: รีวิวโค้ด (ORACLE -> 6 Review Squads -> DOOM)
/dotc รีวิวโค้ดที่เพิ่งแก้ให้หน่อย                        (⚡ Standard In-Context)
/dotc ตรงนี้แปลกไหม command เรียกกันเองได้ไหม              (🔍 Spot-Check Design Query)
/dotc รีวิวละเอียดแบบเข้มๆ ขอ fresh eyes                 (🔬 Deep Parallel Squad Subagents)
/review
/review deep

# 📖 Bot Lane: สร้างและอัปเดตเอกสาร (INVOKER -> 4 Doc Squads -> SILENCER)
/dotc ช่วยวาด Mermaid diagram สรุป architecture ของโมดูลนี้ให้หน่อย
/dotc ช่วยเขียน Runbook สำหรับ triage error กับขั้นตอน rotate key
/dotc ช่วยสรุป PR description จาก branch นี้ให้ที
/doc

# ⚔️ All-Lane: วิเคราะห์สถาปัตยกรรมและสุขภาพทั้ง repo (Top -> Mid -> Bot)
/dotc รีวิวทั้ง repo 3 เลน
/audit
```

> **Claude Code:** ใช้ได้เฉพาะ `/defense-of-the-code` และ `/dotc` ตามด้วยภาษาธรรมชาติ — `/blueprint`, `/review`, `/doc`, `/audit` เป็นคำสั่งของ Antigravity เท่านั้น (ระบบจะแยก Lane จากข้อความที่พิมพ์ตามหลังแทน)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

