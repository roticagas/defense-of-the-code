<div align="center">
  <h1>Defense of the Code</h1>
  <p><strong>Progressive 3-Lane Skill สำหรับออกแบบสถาปัตยกรรม รีวิวโค้ด และเขียนเอกสารทางเทคนิค</strong></p>
  <p>เลิกยัด checklist ยาว 500 บรรทัดใส่ prompt เดียว — โหลดเฉพาะกฎที่งานนั้น trigger จริง พร้อม preflight scanner, การตรวจหลักฐานก่อนรายงาน และระบบตัด AI slop ในตัว</p>
</div>

<p align="center">
  <a href="https://github.com/roticagas/defense-of-the-code/actions/workflows/validate.yml"><img src="https://github.com/roticagas/defense-of-the-code/actions/workflows/validate.yml/badge.svg?branch=main" alt="Validate Skill"></a>
  <img src="https://img.shields.io/badge/version-2.1.0-blue" alt="Version 2.1.0">
  <img src="https://img.shields.io/badge/platforms-Antigravity%20%7C%20Claude%20Code-black" alt="Platforms: Antigravity | Claude Code">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"></a>
</p>

<p align="center">
  <a href="README.md">English</a> | <strong>ภาษาไทย</strong>
</p>

---

## Quickstart

### 1. ติดตั้ง

```bash
# Google Antigravity (Global: ~/.gemini/config/skills/)
curl -fsSL https://raw.githubusercontent.com/roticagas/defense-of-the-code/main/install.sh | bash

# Claude Code (Global: ~/.claude/skills/ + /dotc alias)
curl -fsSL https://raw.githubusercontent.com/roticagas/defense-of-the-code/main/install.sh | bash -s -- --claude
```

<details>
<summary>ตัวเลือกการติดตั้งเพิ่มเติม (Workspace / Plugin / ถอนการติดตั้ง)</summary>

| แพลตฟอร์ม | ติดตั้งทุกโปรเจกต์ | ติดตั้งเฉพาะโปรเจกต์ |
| :--- | :--- | :--- |
| **Google Antigravity** | `./install.sh` → `~/.gemini/config/skills/` | `./install.sh --workspace [DIR]` → `[DIR]/.agents/skills/` |
| **Claude Code** | `./install.sh --claude` → `~/.claude/skills/` | `./install.sh --claude --workspace [DIR]` → `[DIR]/.claude/skills/` |

- รันจาก repo ที่ clone ไว้จะสร้าง **symlink** (แก้ไฟล์แล้วมีผลทันที) ส่วนรันผ่าน `curl` จะ clone ลงปลายทาง
- **Claude Code:** สร้าง alias `/dotc` ให้อัตโนมัติ (ข้ามถ้ามี `dotc` เดิมอยู่แล้ว) และเปิด session ใหม่เพื่อโหลด skill
- `--plugin` ใช้ได้เฉพาะ Antigravity (`~/.gemini/config/plugins/`)
- ถอนการติดตั้งด้วย `./uninstall.sh` พร้อม flag ชุดเดียวกัน (เช่น `./uninstall.sh --claude`)

</details>

### 2. เรียกใช้งาน

เรียก `/defense-of-the-code` (หรือ `/dotc`) ตามด้วยภาษาธรรมชาติ:

| งาน | ตัวอย่างคำสั่ง | โหมดและการทำงาน |
| :--- | :--- | :--- |
| **ออกแบบโครงสร้าง** | `/dotc ช่วยออกแบบระบบ webhook retry` *(หรือ `/blueprint`)* | Top Lane — คุยทางแยกก่อน, ออกแบบเป็น stub, รอคอนเฟิร์มก่อนเขียนโค้ดจริง |
| **รีวิวโค้ด (Read-Only)** | `/dotc รีวิวโค้ดที่เพิ่งแก้ให้หน่อย` *(หรือ `/review`)* | Mid Lane — รัน `preflight_scan.py`, ติดป้าย `CONFIRMED` / `PLAUSIBLE` |
| **Spot-Check / Deep** | `/dotc ตรงนี้แปลกไหม service เรียก controller ได้ไหม` · `/review deep` | Mid Lane — ถามจุดเดียวแบบเจาะจง หรือแตก parallel read-only subagents |
| **เขียนและซิงก์เอกสาร** | `/dotc ช่วยเขียน runbook สำหรับ rotate key` *(หรือ `/doc`)* | Bot Lane — อ้างอิงไฟล์จริง (`Sources`), ตัด slop และ mask PII อัตโนมัติ |
| **ตรวจสุขภาพทั้ง Repo** | `/dotc รีวิวทั้ง repo 3 เลน` *(หรือ `/audit`)* | All-Lane — รันต่อเนื่อง Top (Invariants) → Mid (Audit) → Bot (Doc Drift) |

> **Claude Code:** ใช้ `/defense-of-the-code` หรือ `/dotc` ตามด้วยภาษาธรรมชาติ (`/blueprint`, `/review`, `/doc`, `/audit` เป็นทางลัดเฉพาะ Antigravity)

---

## จุดต่างจาก Prompt ทั่วไป

| Generic AI Prompt | Defense of the Code (`v2.1`) |
| :--- | :--- |
| ยัดทุกกฎใส่ prompt เดียว ทำให้ context บวมและโฟกัสหลุด | **Progressive Disclosure (`1 Squad = 1 File` + Hero Kit):** โหลด ~95 บรรทัดตอนเรียก แล้วดึงเฉพาะ 2–4 Squad และสกิลที่ diff นั้น trigger จริง |
| เดาบั๊กมั่ว หรือถม PR ด้วย nitpick จุกจิก | **Preflight + Verification Gate (`preflight_scan.py` + `DOOM`):** สแกน diff/AI-wave ก่อน แล้วบังคับแสดง trace หรือ read-only repro (`CONFIRMED` vs `PLAUSIBLE`) |
| แทรกแชทปกติ หรือแอบแก้โค้ดเองตอนรีวิว | **Explicit-Only & Read-Only Guard:** ไม่ทำงานเองในแชทปกติ (`disable-model-invocation: true`), ไม่แก้ไฟล์ตอนรีวิว, จำกัด Fix-Verify Loop ไม่เกิน 2 รอบ |
| เขียนเอกสารน้ำท่วมทุ่ง มีคำแปลซ้ำซ้อน หรือสร้าง wrapper เกินจำเป็น | **Anti-Slop Built In (`DIFFUSAL BLADE` + `SILENCER`):** ตัดเกริ่นนำขยะ, dual-language echoes และ YAGNI abstractions อัตโนมัติทั้ง 3 เลน |

---

## ตัวอย่างผลลัพธ์จริง

<details open>
<summary>ตัวอย่าง Mid-Lane Review Verdict (Read-Only พร้อมหลักฐาน)</summary>

> ### 🔴 BLOCKER · Critical Defects & Security
> - **`src/webhook/handler.py:42`** · `CONFIRMED` · `[NYX ASSASSIN]`
>   - **Issue:** Inbound webhook handler แกะ `request.json` และแก้ billing state โดยไม่ตรวจ `X-Signature-256`
>   - **Evidence:** ไล่จาก `POST /webhooks/billing` (`routes.py:14`) → `handle_billing_event()` (`handler.py:42`) ไม่พบ HMAC guard ทั้งที่ route และ middleware
>   - **Fix:**
>     ```python
>     if not verify_hmac_sha256(request.raw_body, request.headers.get("X-Signature-256"), secret):
>         return Response(status=401)
>     ```
>
> ### 🟡 SHOULD FIX · Structure & Contracts
> - **`src/webhook/client.py:19`** · `CONFIRMED` · `[ABADDON]`
>   - **Issue:** `requests.post()` ขาออกไม่กำหนด `timeout` ทำให้ worker ค้างได้เมื่อปลายทางช้า
>   - **Evidence:** `client.py:19` เรียก `requests.post(callback_url, json=payload)` โดยไม่มี `timeout=...`
>   - **Fix:** `requests.post(callback_url, json=payload, timeout=(3.0, 10.0))`
>
> <details>
> <summary>🔮 ORACLE · Routing Manifest (พับไว้ท้ายรายงาน)</summary>
>
> - **Purpose (`[stated]`):** Add inbound billing webhook handler and outbound callback notifier
> - **Preflight Signals:** `2 files changed (+68/-4)`, Python, external HTTP touched
> - **Assembled Squads:** Squad 1 (`EARTHSHAKER (Passive)`), Squad 2 (`ARC WARDEN (Passive)`), Squad 3 (`ABADDON (Passive)`), Squad 4 (`NYX ASSASSIN`)
> - **Verification Basis:** ตรวจ static diff ครบ 2 ไฟล์ (ไม่ได้รัน test suite)
>
> </details>

</details>

ดูตัวอย่างเพิ่มเติมและชุดทดสอบ routing ได้ที่ [examples/sample-outputs.md](./examples/sample-outputs.md) · [examples/routing-evals.md](./examples/routing-evals.md)

---

## โครงสร้างการทำงาน

ออกแบบตามแผนที่ 3 เลนของ Dota 2 เพื่อแยกบทบาท **Planner**, **Reviewer**, และ **Doc Writer** ไม่ให้ตีกันใน prompt เดียว ทุกเลนเดินตามท่อ 3 ขั้นตอนภายใต้ปรัชญา **Proportional Engineering** (The Middle Path — สเกลความซับซ้อนให้พอดีกับปัญหาจริง):

```mermaid
flowchart LR
    U["/dotc + คำสั่ง"] --> S1["Stage 1 · Assemble<br/>แม่ทัพ + Purpose + Preflight"]
    S1 --> S2["Stage 2 · Teamfight<br/>โหลด 2–4 Squad ที่ตรงงาน"]
    S2 --> S3["Stage 3 · Deny<br/>ตรวจหลักฐาน ตัด slop และตัดสิน"]
```

| เลน | Stage 1 · Assemble | Stage 2 · Teamfight | Stage 3 · Deny |
| :--- | :--- | :--- | :--- |
| 🔨 **Top Lane — Plan** | `ELDER TITAN` | 4 Plan Squads (10 Heroes) | `ANCIENT APPARITION` *(กรอง YAGNI)* |
| 🔮 **Mid Lane — Review** | `ORACLE` + `preflight_scan.py` | 6 Review Squads (23 Heroes) | `DOOM` *(Verification Gate)* |
| 📖 **Bot Lane — Docs** | `INVOKER` + `doc_candidate_finder.py` | 4 Doc Squads (9 Heroes) | `SILENCER` *(กรองน้ำท่วมทุ่ง)* |
| ⚔️ **All-Lane — Audit** | `audit-all-lanes.md` | รันต่อเนื่อง Top → Mid → Bot | `DOOM` + `SILENCER` |

---

## ความเข้ากันได้และสิ่งที่ต้องมี

- **แพลตฟอร์ม:** Google Antigravity (`~/.gemini/config/skills/` หรือ `--plugin`) และ Claude Code (`~/.claude/skills/`)
- **Dependencies:** `git` และ `Python 3.10+` (ใช้ stdlib ล้วน ไม่ต้อง `pip install`) สำหรับ `scripts/preflight_scan.py` และ `scripts/doc_candidate_finder.py`
- **Fallback:** หากไม่มี Python ตัว `ORACLE` และ `INVOKER` จะสลับไปใช้ `git diff` และอ่านไฟล์ตรงอัตโนมัติ

---

## รายละเอียดอ้างอิง

<details>
<summary>The Ancients — กฎสถาปัตยกรรม 7 ข้อ (ancient-laws.md)</summary>

1. **Orthogonal Decomposition:** แยกแกนความรับผิดชอบให้ตั้งฉากกัน และต่อเติมใน DI Collaborator เดิมเพื่อไม่ให้ `*Spec` พังทั้งระบบ
2. **Acyclic Call Topology & Dominator Enforcement:** ห้าม circular dependency (`A -> B -> A`), ห้ามลัดข้าม gatekeeper และแยก error envelope ให้ legacy route
3. **Leaf-Node Pure Utilities (`Fan-Out = 0`):** `util/` และ `common/` ต้องไร้สถานะ 100% ห้าม import service/controller/repository
4. **Subgraph State Isolation:** ส่ง state context เข้าชัดเจนที่อินเทอร์เฟซ เพื่อให้เทสต์โหนด `N` แยกเดี่ยวได้โดยไม่ต้องรันขั้น `1..N-1`
5. **Lexical Conciseness & Casing Hierarchy:** ชื่อ ~2–3 คำหลักเป็นตัวจับกลิ่น SRP; ยึด casing ตามไฟล์เดิม → มาตรฐานภาษา → `snake_case`
6. **Linear Stepdown Ordering & Structural Symmetry:** โค้ดใหม่อ่านจากบนลงล่าง (`public` → `1 -> 2 -> 3` helpers) และเรียงฟิลด์ตรงกันข้ามเลเยอร์ (ห้ามสลับของเดิมในไฟล์เก่า)
7. **Contextual Homogeneity & Surgical Edits:** กลมกลืนกับโค้ดรอบข้างและแก้เฉพาะจุด

อ่านฉบับเต็ม: [references/ancient-laws.md](./references/ancient-laws.md)

</details>

<details>
<summary>ทำเนียบทั้งหมด (`14 Squads`, `48 Heroes` — ไม่ซ้ำข้ามเลน)</summary>

ดูตารางทำเนียบฮีโร่เต็มรูปแบบและลิงก์ทุกไฟล์ได้ใน [README.md](./README.md#reference-details) หรือ [SKILL.md](./SKILL.md)

</details>

<details>
<summary>Items, Hero Kit และโครงสร้างโฟลเดอร์</summary>

- **Items (`references/items/`):** ขั้นตอนที่ใช้เฉพาะบางงานหรือแชร์ข้ามเลน (เลนละไม่เกิน 6 ชิ้น + `AGHANIM'S SHARD` แบบ slot-free) ดูตารางเงื่อนไขใน [SKILL.md](./SKILL.md#items-referencesitems-1-item--1-file)
- **Hero Kit (`Passive / Active / Ultimate`):** กฎแบบ trigger-gated ดูรายละเอียดใน [CONTRIBUTING.md](./CONTRIBUTING.md)

```text
defense-of-the-code/
├── SKILL.md                        # Entrypoint & 3-Lane Intent Router
├── CONTRIBUTING.md                 # กฎสำหรับแก้ไขตัว skill เอง
├── plugin.json                     # Antigravity Plugin Manifest
├── install.sh / uninstall.sh       # สคริปต์ติดตั้ง (Antigravity / --claude)
├── templates/claude-dotc-alias.md  # แม่แบบ /dotc alias สำหรับ Claude Code
├── examples/                       # ตัวอย่างผลลัพธ์จริง & Routing Evals
├── scripts/
│   ├── preflight_scan.py           # สแกน diff, Invariants Ledger, Law 3 & 5 hints
│   ├── doc_candidate_finder.py     # ค้นหา Spec/Doc/Config
│   └── validate_skill.py           # ตรวจ links, hero counts, Hero Kits, prompt hygiene
├── tests/                          # Unit tests (stdlib unittest)
└── references/
    ├── ancient-laws.md             # กฎสถาปัตยกรรม 7 ข้อ
    ├── commanders/                 # 6 Lane Commanders + All-Lane Orchestrator
    ├── items/                      # 8 shared/conditional items
    └── heroes/                     # 14 Squads (1 Squad = 1 File)
```

</details>

---

## License

MIT — ดูรายละเอียดใน [LICENSE](LICENSE)

## Disclaimer

*Defense of the Code* เป็นโปรเจกต์โอเพนซอร์สอิสระ (ไม่เป็นทางการ) ที่ยืมโครงสร้างแผนที่และคำศัพท์จาก *Dota 2* มาใช้เป็นอุปมาเชิงแนวคิดเท่านั้น **Dota 2** รวมถึงชื่อฮีโร่ ชื่อไอเทม และคำเฉพาะที่เกี่ยวข้อง เป็นเครื่องหมายการค้าหรือเครื่องหมายการค้าจดทะเบียนของ **Valve Corporation** โปรเจกต์นี้ไม่มีส่วนเกี่ยวข้อง ไม่ได้รับการรับรอง และไม่ได้รับการสนับสนุนจาก Valve Corporation รวมถึงไม่มีไฟล์ asset หรือทรัพย์สินทางปัญญาจากตัวเกมอยู่ใน repository นี้
