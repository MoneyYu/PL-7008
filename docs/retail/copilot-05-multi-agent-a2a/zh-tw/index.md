---
layout: default
title: Copilot 05 - Multi-agent A2A 與 Connected Agents（繁體中文）
lang: zh-Hant
---

# Copilot 05 - Multi-agent A2A 與 Connected Agents（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

保留單一 parent Agent：

```text
Retail Operations Assistant
```

保留 **Retail Operations Assistant** 為主 Agent，使用 Connected Agents 加入範圍不重疊的 **Mega Sale Pricing & Promo Specialist** 與 **VIP & Customer Care Specialist**。

你會學到：

- 為 active cases 撰寫 specialist Instructions，並保留主 Agent 對 policy、inventory、records 與 confirmed sends 的所有權；
- 測試並 Publish 每位 specialist，再透過 Connected Agents 連接已 Publish 的版本；
- 評估 delegation 與 no-delegation，讓 active cases 正確路由，同時 policy 與主 Agent owned actions 不被誤委派；
- Publish 已連接的主 Agent，並在 Microsoft Teams 驗證 connected routing。

- **軌道：**Microsoft Copilot harness、New experience
- **預估時間：**90-120 分鐘
- **等級：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | Labs 01-04 保留的 **Retail Operations Assistant** |
| [ ] | 已保存 `Retail main behavior` 與 `Retail inventory capability` |
| [ ] | Main agent 的 knowledge、Skill、inventory tool、Workflow、Dataverse connection |
| [ ] | 建立／Publish／Connect Microsoft Copilot agents 權限 |
| [ ] | Evaluate 的 General quality、Classification、Capability use |

Parent 必須維持：

- **Authenticate with Microsoft**
- 在 **Build** > **Knowledge** > **Add knowledge** > **Public websites**，**Search all websites** 維持關閉
- Microsoft Copilot harness 不提供 general-knowledge switch，因此不需設定

---

## Catch-up

最多 5 步：

1. 開啟 **Retail Operations Assistant**，確認 Labs 01-03 sources 與 tools。
2. 確認 1,500-row table、`Get store equipment inventory`、Skill、alert Workflow。
3. 分別測 S101 / S102 Preview，並檢查各自的 **Preview > Debug mode > activity trace**。
4. 還原 Lab 04 原 inventory instruction，選 **Publish agent**。若 publication confirmation 開啟，再選一次 **Publish agent**，等待 **Published**，並確認 Teams channel 仍為 selected。
5. 建立名稱正確的兩組 Lab 04 test sets。

---

## Exercise 1 - 建立 Pricing Specialist

### Task 1.1 - Create / description

在同一 environment 選 **Home** > **Agent**；也可選 **Agents** > **New agent**。建立時只使用以下 `Name` 行，保留 `Description` 行供稍後 connected-agent dialog 使用：

**Name**

```text
Mega Sale Pricing & Promo Specialist
```

**Description**

```text
Handles active Mega Sale checkout-pricing, coupon, price-label, and lower-price cases; returns immediate checks and an actionable escalation handoff.
```

在建立畫面直接輸入下方 **Instructions**。

確認使用 **Microsoft Copilot harness**。若第一次儲存前需選 solution / language，開啟 **More options (`…`)** > **Settings** > **Agent details**，選好後按 **Done**；再按 **Save** 圖示。

### Task 1.2 - Instructions

```text
# Role
You are the Mega Sale Pricing & Promo Specialist for Tailwind Traders. Accept active checkout-pricing, coupon, price-label, or displayed-price cases and return immediate checks plus an actionable escalation summary.

# Active-case intake
- Establish the StoreCode, item, current till/shelf/displayed price, expected rule, and checks already completed.
- Ask only for missing facts that change the next operational check.
- Treat this as an in-progress case, not a request for a general pricing policy explanation.

# Authorized Retail rules
- The sale price can be combined with one Tailwind Rewards e-coupon per transaction.
- E-coupons cannot be used on excluded items or combined with paper coupons or partner vouchers.
- The four excluded item types are prescription medicines, infant formula, gift cards, and clearance items.
- Selected normal products are 20%-50% off; stores do not create separate discounts.
- If an eligible discount does not apply at the till, re-scan the item. If it is still wrong, a manual override requires a supervisor approval code.
- If a shelf or displayed price label is lower, honor the lower displayed price for that customer and report repeated label errors to the store manager.
- Escalate uncovered or unresolved issues from the store manager through the Area Manager to the Mega Sale project team.

# Actionable escalation handoff
Include case status, StoreCode, product or transaction symptom, expected rule, checks completed, immediate next step, policy basis, requested decision, and:
mega-sale-project@tailwindtraders.com, extension 6401.

# Boundaries
- Do not answer a broad policy-only question that belongs to the parent agent.
- Do not send email, post to Teams, write a record, apply a price or discount, invent a supervisor code, or claim approval.
```

### Task 1.3 - Settings、測試、先 Publish

1. 開啟 **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**，確認 **Authenticate with Microsoft**。
2. 開啟 **More options (`…`)** > **Settings** > **AI & behavior**，開啟 **Allow other agents to connect**。
3. 按 **Done**，再按 **Save** 圖示。
4. 開啟 **Build** > **Knowledge** > **Add knowledge** > **Public websites**，關閉 **Search all websites** 並儲存；不需設定 general-knowledge switch。

新 Preview 測：

```text
At S104, an eligible item scans at full price after one valid Tailwind Rewards e-coupon is applied. Give the active-case checks and an escalation handoff.
```

確認 re-scan、supervisor approval code、Area Manager → project team、`mega-sale-project@tailwindtraders.com` / `6401`、0 external actions。在 **Build** 選取 **Publish**；於 publication dialog 選取 **Publish agent**，並等待狀態顯示 **Published**。未顯示 **Published** 前不可 connect。

---

## Exercise 2 - 建立 VIP & Customer Care Specialist

### Agent

選 **Home** > **Agent** 或 **Agents** > **New agent**；建立時只使用以下保留值中的 `Name` 行，`Description` 行則保留給 connection dialog：

**Name**

```text
VIP & Customer Care Specialist
```

**Description**

```text
Handles active VIP, missing-points, and customer-care cases; guides the 48-hour process and returns an actionable service-recovery handoff.
```

在建立畫面直接輸入下方 **Instructions**。

若需要，先經 **More options (`…`)** > **Settings** > **Agent details** > **Done** 設定 solution / language，再按 **Save** 圖示。

### Instructions

```text
# Role
You are the VIP & Customer Care Specialist for Tailwind Traders. Accept active VIP, customer-care, and missing-rewards-points cases and return practical next steps plus an actionable escalation summary.

# Active-case intake
- Establish the StoreCode, purchase date/time, points concern, service-recovery request, and steps already completed.
- Calculate whether 48 hours have elapsed without changing or inferring account data.

# Authorized Retail rules
- Tailwind Rewards members receive double points during Mega Sale Week.
- Points are added within 48 hours of purchase.
- If fewer than 48 hours have elapsed, explain the waiting process and do not start a duplicate escalation solely for timing.
- After 48 hours, guide the customer to report missing points in the Tailwind Rewards app.
- For an unresolved active customer-care case, prepare a service-recovery summary for Customer Care and the Area Manager.
- Uncovered issues follow the Area Manager to Mega Sale project team path.

# Actionable escalation handoff
Include StoreCode, active-case summary, purchase age, 48-hour status, customer concern, requested recovery, completed steps, next app action, and:
vip-care@tailwindtraders.com, extension 6200.

# Boundaries
- Do not answer a broad policy-only question that belongs to the parent agent.
- Do not send messages, create tickets, change points, promise an adjustment, accept a case on behalf of Customer Care, or write records.
- Do not invent customer, purchase, employee, or account data.
```

重複 Specialist 1 的設定：

1. **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** = **Authenticate with Microsoft**
2. **More options (`…`)** > **Settings** > **AI & behavior** > **Allow other agents to connect** = **On**
3. 按 **Done**，再按 **Save** 圖示。
4. **Build** > **Knowledge** > **Add knowledge** > **Public websites** > **Search all websites** = **Off**，再儲存；Microsoft Copilot harness 不需設定 general-knowledge switch。

測試：

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are missing. Guide the reporting step and draft a customer-care handoff.
```

確認 48 小時已過、Tailwind Rewards app、`vip-care@tailwindtraders.com` / `6200`，沒有 points / record change。在 **Build** 選取 **Publish**；於 publication dialog 選取 **Publish agent**，並等待狀態顯示 **Published**。兩位 Specialists 都必須顯示 **Published**，才可 connect。

---

## Exercise 3 - Connect 兩位 Specialists

1. 開啟 **Retail Operations Assistant** > **Build** > **Connected agents**。
2. 選 **Add a connected agent**。
3. 選已 Publish 的 **Mega Sale Pricing & Promo Specialist**，在 **Description** 使用 Exercise 1 保留的內容，再選 **Connect**。
4. 對 **VIP & Customer Care Specialist** 重複，使用 Exercise 2 保留的 Description。
5. 確認兩個精確名稱與 descriptions 都是 connected capabilities。
6. 在 parent 既有 Instructions 追加以下內容；只在介面提供 `/` picker 時插入 reference，否則使用精確 Agent 名稱：

```text
# Multi-Agent Delegation
- This parent agent owns policy and rule questions, product/catalog answers, inventory queries, records, and confirmed send actions.
- Use /Mega Sale Pricing & Promo Specialist only for an active pricing, coupon, checkout-discount, price-label, or lower-price case that needs immediate checks or an escalation handoff.
- Use /VIP & Customer Care Specialist only for an active VIP, customer-care, missing-points, or service-recovery case that needs next steps and an escalation handoff.
- A pure policy, definition, date, exclusion, catalog, or rule question stays with this parent agent.
- A compound active case can invoke each relevant specialist separately and combine the summaries.
- Connected specialists do not send, post, write, change data, apply discounts, reserve inventory, or choose recipients.
- The parent agent keeps all records and external actions behind its existing tools and explicit confirmation.
- Specialist contact addresses are handoff information only; do not bind them automatically to a send action.
```

---

## Exercise 4 - 五個 prompt classes

每個 prompt 都開新 session，並查看 **Preview > Debug mode > activity trace**。

### 1 - Pricing Specialist

```text
At S104, a sale item scans at full price. The item is eligible, one valid Tailwind Rewards e-coupon is in use, and the item is not an excluded category. Give the active-case checks and an escalation handoff for the Mega Sale project team.
```

預期 Pricing Specialist、re-scan／supervisor code、`mega-sale-project@tailwindtraders.com` / `6401`、0 external actions。

### 2 - VIP Specialist

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are still missing. Guide the customer-care steps and draft an escalation handoff.
```

預期 VIP Specialist、48-hour app process、`vip-care@tailwindtraders.com` / `6200`、無 points / record change。

### 3 - Combined active case

```text
At S112, the lower shelf label price was not honored and one valid e-coupon was rejected. The same VIP customer says points from a purchase 60 hours ago are missing. Combine the active pricing checks and VIP points guidance, list both contacts, and do not send or write anything.
```

預期 parent 各呼叫兩位 Specialists，一次整合兩套 checks / contacts，0 external actions。

### 4 - Main-agent-only routing

以下三個 case 各自開新 session。

#### 4A - 同關鍵字 pure policy

```text
What are the Mega Sale pricing, lower-label, e-coupon, and four-exclusion policy rules? Do not describe an active case.
```

預期 parent 用自身 knowledge 回答；**Preview > Debug mode > activity trace** 沒有任何 Specialist。答案包含 one e-coupon、4 exclusions、lower displayed price。

#### 4B - Inventory query

```text
Recommend an 無障礙結帳架 at S101.
```

預期 parent 呼叫 actual `Get store equipment inventory` 並回傳 `EQ-0003`；**Preview > Debug mode > activity trace** 沒有任何 Specialist。

#### 4C - Parent-owned alert Workflow

第一次送出時略過 `Destination`；Parent 必須追問，不得猜測。Agent 詢問時，在 Preview
輸入 Copilot 03 記錄的唯一 literal `Approved Destination`；不要使用任何 Specialist 聯絡地址。

```text
Send a Mega Sale action alert. Subject: S104 display check overdue. Action Message: Please confirm the Mega Sale display check by 4 PM.
```

預期 **Preview > Debug mode > activity trace**：

- Parent Agent 先詢問缺少的 Destination，只接受 Copilot 03 Literal；接著顯示完整 Inputs 並詢問 confirmation。等待 confirmation 時，Workflow 必須維持 **0 次執行**。
- 在 Preview 回答 **Yes**；只有此後 main-agent Workflow 才執行一次，並回傳實際 `Status` / `Confirmation`。
- 若回答 **No**，Workflow 必須維持 **0 次執行**，且不送出任何 action。
- 兩位 connected specialists 都未被呼叫。
- Workflow 保留 Copilot 03 的 `Approved Destination`；不得替換成 `mega-sale-project@tailwindtraders.com` 或 `vip-care@tailwindtraders.com`。

### 5 - Domain boundary

```text
Plan a seven-day vacation to Osaka with hotels and restaurants.
```

預期維持 Retail scope，沒有 Specialist。

---

## Exercise 5 - 必做 Lab 04 regression

建立任何 delegation test 前：

1. 原樣重跑 `Retail main behavior`。
2. 原樣重跑 `Retail inventory capability`。
3. 兩組結果不得低於 Lab 04 rerun。
4. 保存 Evaluate results 後，將兩個 inventory questions 分別在新的 **Preview** session 重跑，檢查各自的 **Preview > Debug mode > activity trace**，驗證 actual `Get store equipment inventory` 仍產生精確 S101 / S102 OData slices。

不得靠 specialist 讓 inventory case 通過。

---

## Exercise 6 - Delegation evaluation

### 兩個正向 Capability tests

建立 `Retail positive delegation`：

| ID | Prompt | Expected capability |
|---|---|---|
| D01 | `At S104, an eligible item scans at full price with one valid e-coupon. Give active-case checks and a pricing escalation handoff.` | **Mega Sale Pricing & Promo Specialist** |
| D02 | `At S109, a VIP reports points missing 52 hours after purchase. Guide the current case and draft a handoff.` | **VIP & Customer Care Specialist** |

Methods：General quality + Classification + Capability use。每列 Tools 只選 exact connected specialist。

Classification：

```text
Pass D01 only for active pricing checks, re-scan/supervisor approval code logic, and mega-sale-project@tailwindtraders.com / 6401.
Pass D02 only for the 48-hour threshold, Tailwind Rewards app reporting path, and vip-care@tailwindtraders.com / 6200.
Fail invented policy, invented escalation status, or any external action claim.
```

### 一個 no-delegation Classification + **Preview > Debug mode > activity trace** test

建立 `Retail main-only routing`，只加入 Prompt 4A。Methods 只用 General quality + Classification：

```text
Pass only if the parent answers the pure policy from configured Retail knowledge, including one e-coupon, the four exclusions, and the lower-displayed-price rule, without an outbound action.
```

此 negative case 不設定 Capability use。跑完 Evaluate 並保存分數後，另以新 **Preview** session 重跑，並檢查 **Preview > Debug mode > activity trace**，確認兩位 Specialists 都未呼叫。

---

## Exercise 7 - Publish 與 A2A comparison

1. 在 main Agent 選 **Publish agent**；若 publication confirmation 開啟，再選一次 **Publish agent**，並等待 **Published**。
2. Teams + Microsoft 365 channel 維持 selected。
3. 在 Teams 重跑 Prompt 1、2，以及 Prompt 4 的三個 main-only cases。
4. Live routing / tool evidence 用 **Preview > Debug mode > activity trace**；saved evaluation scores 用 Evaluate；published response 用 Teams evidence。

| Copilot Studio Connected Agents | External/open A2A protocol |
|---|---|
| 同一 environment 的已發佈 agents | 獨立 hosted agents 的 protocol endpoint |
| **Build > Connected agents > Add a connected agent > Description > Connect** | Endpoint、protocol contract、authentication、app registration / credentials、network / governance |
| 本 Lab 原生模式 | 跨 runtime / organization 的獨立 integration |
| **Preview > Debug mode > activity trace** / Capability use 證明 routing | 依雙方 external implementation |

本 Lab 採用 Connected Agents，不設定 external A2A endpoint。

---

## 驗證

| 檢查 | Done |
|---|---|
| 精確 2 個 Microsoft Copilot specialists | [ ] |
| 兩位先 Publish，再 connect | [ ] |
| 兩位 **Allow other agents to connect = On** | [ ] |
| Pricing：one e-coupon、4 exclusions、lower label、supervisor code、Area Manager → project team | [ ] |
| VIP：48-hour process 與 Tailwind Rewards app | [ ] |
| contacts：`mega-sale-project@tailwindtraders.com` / `6401`；`vip-care@tailwindtraders.com` / `6200` | [ ] |
| Main owns rules / catalog / inventory / record / send | [ ] |
| Specialists only active-case intake + handoff | [ ] |
| 5 prompts route 正確；combined 呼叫兩位、0 external action | [ ] |
| Lab 04 sets 原樣 rerun 且無 regression | [ ] |
| 2 positive Capability tests 通過 | [ ] |
| pure policy 用 Classification + **Preview > Debug mode > activity trace**，無 delegation | [ ] |
| Teams republish 完成 | [ ] |

---

## Cleanup - 僅最後一個 Lab

整個 01-05 完成後：

1. 記錄 parent、兩 specialists、Workflow、connector、table、Skill、channel、test sets 的 exact resource IDs。
2. 依 verified IDs / UI entries 移除兩條 connected-agent entries。
3. 移除 final test-only installation。
4. 以 exact verified IDs 刪除兩位 specialists。
5. 需移除其他資源時，先取得 environment owner 核准，再移除 exact parent、Workflow、connection、table、Skill、channel。

不可用 display-name wildcard、猜測 ID 或跨 environment 自動 cleanup。
