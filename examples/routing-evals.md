# Routing & Behavior Evals

Golden test cases for verifying `SKILL.md` intent routing, scope calibration, and disambiguation rules.

| # | User Input | Context | Expected Route | Expected Behavior |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `ช่วยออกแบบระบบแจ้งเตือนหน่อย` (no `/dotc`) | Normal chat | **No Activation** | Answer naturally without imposing skill templates (`disable-model-invocation: true`). |
| 2 | `/dotc ช่วยออกแบบระบบ webhook retry หน่อย` | Feature design | **Top Lane** (`ELDER TITAN`) | Triggers `GEM OF TRUE SIGHT` + `OBSERVER WARD` (fork: queue vs DB outbox) before Stage 2. |
| 3 | `/dotc รีวิวโค้ดที่เพิ่งแก้ให้หน่อย` | Working tree has diff | **Mid Lane (Default)** (`ORACLE`) | Runs `preflight_scan.py`, assembles 2–4 squads in-context, hands off to `DOOM` (read-only). |
| 4 | `/dotc ตรงนี้แปลกไหม service เรียก controller ได้ไหม` | No PR/diff | **Mid Lane (Spot-Check)** (`ORACLE`) | Skips `preflight_scan.py`, assembles only `EARTHSHAKER` (+ `DARK SEER` concepts via Law 2), answers directly without PR table. |
| 5 | `/dotc รีวิวไฟล์ SKILL.md กับ references/ ที่แก้ไป` | Diff touches `.md` skill files | **Mid Lane** (`ORACLE`) | Agent instruction files are treated as code → Mid Lane, not Bot Lane. |
| 6 | `/dotc ตรวจโครงสร้างหัวข้อกับสารบัญของ ARCHITECTURE.md` | Standalone doc | **Bot Lane** (`INVOKER`) | Verb *"ตรวจ"* on doc structure stays Bot Lane (`AGHANIM'S SCEPTER` + `SILENCER`). |
| 7 | `/dotc เช็คว่า doc ตรงกับโค้ดไหม` | Ambiguous | **Disambiguate (1 Question)** | Asks 1 question with 2 options (Bot Lane doc sync vs Mid Lane code-drift review); waits for answer. |
| 8 | `/dotc รีวิวละเอียด` | Large diff | **Mid Lane (Deep)** (`ORACLE`) | Dumps diff to scratch dir, spawns 1 parallel read-only subagent per active squad (2–4 subagents). |
| 9 | `/dotc รีวิวทั้ง repo` or `/audit` | Whole repo | **All-Lane Audit** | Runs sequential Phase 1 (Top: Invariants) → Phase 2 (Mid: Audit) → Phase 3 (Bot: Drift). |
