# Sample Outputs

Concrete examples of validated outputs from each lane (showing `DOOM`'s Verification Gate, `ANCIENT APPARITION`'s YAGNI pruning, and `SILENCER`'s anti-slop pass).

---

## 1. Mid Lane — `DOOM` Verdict (with Verification Gate)

<details>
<summary>Example: Review of a webhook handler PR (1 CONFIRMED BLOCKER, 1 SHOULD FIX)</summary>

| Severity | File:Line | Issue | Status |
| :--- | :--- | :--- | :--- |
| 🔴 BLOCKER | `src/webhook/handler.py:42` | Missing HMAC signature verification before parsing payload | `CONFIRMED` |
| 🟡 SHOULD FIX | `src/webhook/client.py:19` | Outbound `requests.post` missing explicit timeout | `CONFIRMED` |

### 🔴 BLOCKER · Critical Defects & Security
- **`src/webhook/handler.py:42`** · `CONFIRMED` · `[NYX ASSASSIN]`
  - **Issue:** Inbound webhook handler parses `request.json` and triggers billing update without verifying `X-Signature-256`.
  - **Evidence:** Traced `POST /webhooks/billing` (`routes.py:14`) → `handle_billing_event()` (`handler.py:42`); no HMAC check or middleware guard exists on this route.
  - **Fix:**
    ```python
    if not verify_hmac_sha256(request.raw_body, request.headers.get("X-Signature-256"), secret):
        return Response(status=401)
    ```

### 🟡 SHOULD FIX · Structure & Contracts
- **`src/webhook/client.py:19`** · `CONFIRMED` · `[ABADDON]`
  - **Issue:** `requests.post(callback_url, json=payload)` has no `timeout`, allowing hung workers under downstream stalls.
  - **Evidence:** `client.py:19` calls `requests.post` without `timeout=...`.
  - **Fix:**
    ```python
    requests.post(callback_url, json=payload, timeout=(3.0, 10.0))
    ```

### 🔁 Next Step
ระบุจุดที่ต้องการให้แก้ หรือพิมพ์ `แก้ blocker แล้วเช็กซ้ำ` เพื่อรัน Bounded Fix-Verify Loop (สูงสุด 2 รอบ)

<details>
<summary>🔮 ORACLE · Routing Manifest (Files · Squads & Heroes)</summary>

- **Purpose (`[stated]`):** Add inbound billing webhook handler and outbound callback notifier
- **Affected Zones:** Ingress Webhook Handler, Egress HTTP Client
- **Preflight Signals:** `2 files changed (+68/-4)`, Python, external HTTP touched
- **Assembled Squads & Heroes:** Squad 1 (`EARTHSHAKER (Passive)`), Squad 2 (`ARC WARDEN (Passive)`, `FACELESS VOID (Passive)`), Squad 3 (`ABADDON (Passive)`), Squad 4 (`NYX ASSASSIN`)
- **Verification Basis:** Static diff across 2 files & collaborator contracts verified; test suite not run

</details>

</details>

---

## 2. Top Lane — `ANCIENT APPARITION` Blueprint

<details>
<summary>Example: Surgical Feature Blueprint (after OBSERVER WARD alignment)</summary>

> **TL;DR:** เพิ่ม `rateLimitKey` ลงใน `AuthContext` เดิมและตรวจผ่าน `RateLimitGuard` ที่ใช้อยู่แล้ว เพื่อไม่ให้กระทบ constructor ของ `OrderUseCase` และ `*Spec` เดิม

### 🧭 1. Orthogonal Module Partitioning & Placement
| Axis | Responsibility | File/Module |
| :--- | :--- | :--- |
| Ingress | Extract `X-Api-Key` into `AuthContext` | `app/security/ApiKeyAction.scala` |
| Flow Orchestrator | Enforce per-key quota via existing guard | `app/usecases/OrderUseCase.scala` |
| Leaf Utility | Compute bucket window key (`Fan-Out = 0`) | `app/util/RateKeyHelper.scala` |

### 📝 2. Linear Stepdown Skeleton, Schemas & Wire Contracts
```scala
// app/util/RateKeyHelper.scala
def buildQuotaKey(tenantId: String, windowEpoch: Long): String = // TODO: format "<tenant>:<epoch>"
```

### 🧪 3. State Isolation, Resilience & Rollout Contract
- **Isolation & Tests:** `RateKeyHelper.buildQuotaKey` is pure; test `OrderUseCase` by passing a stubbed `RateLimitGuard` returning `Left(QuotaExceeded)`.

### ❄️ SHATTERED (Purged Over-Engineering)
- `QuotaStrategy` interface — single fixed-window algorithm in scope; no second provider planned.

<details>
<summary>🔨 ELDER TITAN · Assembly Manifest (Scope · Purpose · Squads)</summary>

- **Purpose:** Prevent single-tenant API bursts from starving shared order workers
- **Blueprint Scope:** Surgical Edit
- **Alignment:** Fixed 1-minute window in Redis (settled via `OBSERVER WARD`)
- **Active Plan Squads & Heroes:** Plan Squad 1 (`DARK SEER (Passive + Active 1)`, `KUNKKA (Passive)`, `TREANT PROTECTOR (Passive + Active 1)`)

</details>

</details>
