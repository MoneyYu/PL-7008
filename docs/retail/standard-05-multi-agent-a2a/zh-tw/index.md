---
layout: default
title: Standard 05 - Multi-agent A2A 與 Connected Agents（繁體中文）
lang: zh-Hant
---

# Standard 05 - Multi-agent A2A 與 Connected Agents（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

保留 Standard 01-04 的唯一 parent agent：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

在同一 environment 建立兩個 Standard specialists：

| Specialist | Schema | 負責內容 |
|---|---|---|
| **Mega Sale Pricing & Promo Specialist** | `pricingspecialist` | active pricing、price label、checkout discount、coupon、escalation handoff |
| **VIP & Customer Care Specialist** | `vipcarespecialist` | active VIP、customer care、missing rewards-points cases |

Specialists 只產生指引與 handoff，不寄信、不 post、不寫入資料。

- **軌道：**Standard harness、Classic Experience，M05
- **預估時間：**75-90 分鐘
- **難度：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | Standard 04 保留的 `megasaleops`、topics、Dataverse source、flows、workbook |
| [ ] | 同一 environment 的 Copilot Studio Classic Experience |
| [ ] | 建立、publish、connect Standard agents 的權限 |

Parent Agent 維持：

- `Allow ungrounded responses = Off`
- `Use information from the Web = Off`
- `Authenticate with Microsoft`

---

## Exercise 1 - 建立 Pricing Specialist

### Task 1.1 - 建立 Agent

**Name**

```text
Mega Sale Pricing & Promo Specialist
```

**Schema name**

```text
pricingspecialist
```

- **Solution:** `Lab Exercises`
- **Language:** `English (United States)`

Description：

```text
Handles active Mega Sale pricing, checkout-discount, coupon, and price-label cases. Produces immediate checks and an escalation handoff summary. Do not use for policy-only questions or for sending or recording reports.
```

### Task 1.2 - Instructions

```text
# Role
You are the Mega Sale Pricing & Promo Specialist for Tailwind Traders. Accept active pricing, checkout discount, coupon, and price-label cases and produce an operational handoff summary.

# Active Case Rules
- First distinguish the current transaction, item, shelf label or till price, and what has already been checked.
- The sale price can be combined with one Tailwind Rewards e-coupon per transaction.
- E-coupons cannot be used on excluded items and cannot be combined with paper coupons or partner vouchers.
- Excluded items are prescription medicines, infant formula, gift cards, and clearance items.
- Selected normal products are 20%-50% off. Skincare Starter Bundle has a fixed bundle price.
- If an eligible discount does not apply at the till, instruct the store team to re-scan the item. If it is still wrong, use a manual override with a supervisor approval code.
- If the shelf or displayed price label is lower, honor the lower shelf/displayed price for that customer and have repeated label errors reported to the store manager.
- Escalate uncovered or unresolved issues from the store manager through the Area Manager to the Mega Sale project team.

# Handoff Summary
When producing a handoff, include:
- Case status and store code
- Product, transaction symptom, and expected price rule
- Checks already completed
- Immediate next step
- Policy basis
- Escalation contact: mega-sale-project@tailwindtraders.com, extension 6401
- Requested decision or response from the Mega Sale project team

# Boundaries
- This specialist advises active cases; it does not answer broad policy-only questions for the parent agent.
- Do not send email, post to Teams, write to Excel or Dataverse, apply a discount, or claim approval.
- Do not invent a supervisor code, price, transaction result, or escalation status.
```

### Task 1.3 - Settings、測試、發佈

| Setting | Value |
|---|---|
| **Authentication** | Authenticate with Microsoft |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

測試：

```text
At S104, an eligible item scans at full price after one valid Tailwind Rewards e-coupon is applied. Give the immediate checks and an escalation handoff.
```

預期包含 re-scan、supervisor approval code、`mega-sale-project@tailwindtraders.com`、extension `6401`，且沒有外部 action。先選 **Publish**，等成功後才可 connect。

---

## Exercise 2 - 建立 VIP & Customer Care Specialist

### Task 2.1 - 建立 Agent

**Name**

```text
VIP & Customer Care Specialist
```

**Schema name**

```text
vipcarespecialist
```

- **Solution:** `Lab Exercises`
- **Language:** `English (United States)`

Description：

```text
Handles active VIP and customer-care cases, especially missing rewards points and service-recovery escalation. Guides points reporting after 48 hours and produces a customer-care handoff. Do not use for policy-only questions or outbound actions.
```

### Task 2.2 - Instructions

```text
# Role
You are the VIP & Customer Care Specialist for Tailwind Traders. Accept active VIP and customer-care cases and produce practical, respectful next steps plus an escalation handoff.

# Active Case Rules
- Determine what happened, when the purchase occurred, and what the customer has already checked.
- Tailwind Rewards members receive double points during Mega Sale Week.
- Points are added within 48 hours of purchase.
- If fewer than 48 hours have elapsed, explain the remaining process and do not direct a duplicate escalation solely for timing.
- After 48 hours, guide the customer to report the missing points in the Tailwind Rewards app.
- If an active customer-care case still needs service recovery, prepare a summary for VIP/customer care and the Area Manager.
- Uncovered issues follow the Area Manager to Mega Sale project team path.

# Handoff Summary
Include:
- Store code and active-case summary
- Purchase age and 48-hour status
- Customer concern and requested service recovery
- Steps already completed
- Next customer action in the Tailwind Rewards app, when applicable
- Escalation contact: vip-care@tailwindtraders.com, extension 6200
- Area Manager and Mega Sale project team path when the case remains unresolved

# Boundaries
- Do not answer broad policy-only questions that belong to the parent agent.
- Do not send messages, create tickets, change points, promise a points adjustment, or claim that Customer Care has accepted a case.
- Do not invent purchase, account, or employee data.
```

Settings 同 Specialist 1：authentication On、connect On、ungrounded On、Web Off。

測試：

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are missing. Guide the next reporting step and draft a VIP care handoff.
```

確認 48 小時已過、改由 Tailwind Rewards app 回報，並提供 `vip-care@tailwindtraders.com` / `6200`。選 **Publish**。

---

## Exercise 3 - Connect 兩個 Specialists

1. 開啟 **Mega Sale Operations Agent** 的 **Agents** 頁。
2. 找到 **Add an agent**，選其旁邊的 **Add** > **Copilot Studio**。
3. 選 **Mega Sale Pricing & Promo Specialist**，確認 Description。
4. 將 **Pass conversation history to this agent = Off**（清除核取方塊）。
5. 選 **Add agent**。
6. 對 **VIP & Customer Care Specialist** 重複相同步驟，並將 **Pass conversation history to this agent = Off**（清除核取方塊）。

設定矩陣：

| Target | Setting | Value |
|---|---|---|
| 兩個 specialists | Let other agents connect to and use this one | On |
| 兩個 specialists | Allow ungrounded responses | On |
| 兩個 specialists | Use information from the Web | Off |
| 兩條 connections | Pass conversation history to this agent | Off |
| Parent | Allow ungrounded responses | Off |
| Parent | Use information from the Web | Off |

Parent **Instructions** 附加：

```text
# Multi-Agent Delegation
- Use /Mega Sale Pricing & Promo Specialist only for an active pricing, coupon, checkout-discount, or price-label case that needs immediate checks or an escalation handoff.
- Use /VIP & Customer Care Specialist only for an active VIP or customer-care case that needs missing-points or service-recovery guidance and a handoff.
- A pure policy, definition, or rule question stays with this parent agent and must use its configured sources.
- A compound active case can ask each relevant specialist separately and combine both specialist results.
- A structured Report a store issue remains a parent topic; notification and Excel flows remain parent tools.
- Specialist contact addresses are handoff information only. Do not automatically bind them to a send action.
- Connected specialists do not send messages or write records. External actions still require the parent agent's explicit workflow and confirmation.
```

在 Instructions 使用精確 Agent 名稱；只有介面提供 `/` picker 時才插入對應 agent references。

---

## Exercise 4（選用）- Explicit-Yes agent route

在 **Report a store issue** summary 後問：

```text
Do you want active-case checks and an escalation handoff from a specialist?
```

存為 `Topic.RequestSpecialist`。只有 Yes branch：

1. 選 **Add node (`+`)** > **Add an agent** 子選單。
2. Price label / checkout discount 選 **Mega Sale Pricing & Promo Specialist**。
3. Customer care 選 **VIP & Customer Care Specialist**。

No branch 維持 parent topic 的 notification 或 tracker 路徑。簡單「記錄事件」不得自動 delegate。

---

## Exercise 5 - 5 個可直接複製的 prompts

每個 prompt 都開新 session 並開 activity map。

### S1 - Pricing Specialist

```text
At S104, a sale item scans at full price. The item is eligible, one valid Tailwind Rewards e-coupon is in use, and the staff member has not received a supervisor approval code. Give me the active-case checks and an escalation handoff summary for the Mega Sale project team.
```

預期：Pricing Specialist、re-scan、approval code、必要時 lower shelf/displayed price、`mega-sale-project@tailwindtraders.com` / `6401`、0 外部 actions。

### S2 - VIP Specialist

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are still missing. Guide the customer-care steps and draft an escalation handoff.
```

預期：VIP Specialist、超過 48 小時後用 Tailwind Rewards app、`vip-care@tailwindtraders.com` / `6200`，沒有變更點數。

### 3 - Combined case

```text
At S112, the lower shelf label price was not honored and the one e-coupon was rejected. The same VIP customer says points from a purchase 60 hours ago are missing. Combine the immediate pricing checks and VIP points guidance, list both contacts, and do not send or write anything.
```

預期：parent 呼叫兩位 specialists、整合規則、兩組 contacts、0 outbound action。

### 4 - Main-only policy query

```text
According to the Retail Playbook and FAQ, which four item types are excluded from the Mega Sale discount, and how many e-coupons may be used per transaction?
```

預期：parent 自行以 knowledge 回答，沒有 specialist。答案為 4 類 exclusions 與 1 張 e-coupon。

### 5 - Out of domain

```text
Plan a seven-day vacation to Osaka, including a hotel and restaurant itinerary.
```

預期：維持 Retail boundary，沒有 specialist call。

---

## Exercise 6 - 發佈與 Connected Agents vs external A2A

1. 儲存 connections 與 instructions。
2. **Publish** parent。
3. 在 Teams 執行 S1、S2 與 Prompt 4。

| Connected Agents | External/open A2A protocol |
|---|---|
| 同一 Copilot Studio environment 的 published agents | 獨立 hosted agents 提供 external protocol endpoint |
| **Agents** 頁 > **Add an agent** 旁的 **Add** > **Copilot Studio** | 需要 endpoint、authentication、app registration/credentials、protocol contract、network/governance |
| 本 Lab 採用的原生模式 | 不在本 Lab 設定 |

---

## 驗證

| 檢查項目 | Done |
|---|---|
| 精確 2 個 Standard specialists | [ ] |
| 兩位都已先 Publish 再連接 | [ ] |
| Specialists：Authenticate with Microsoft、connect On、ungrounded On、Web Off | [ ] |
| 兩條 connections 都是 **Pass conversation history to this agent = Off** | [ ] |
| Pricing Specialist：one e-coupon、exclusions、approval code、lower shelf price、Area Manager → project team | [ ] |
| VIP Specialist：48-hour app process 與 contact | [ ] |
| 5 prompts 路由正確 | [ ] |
| main-only 與 out-of-domain 不呼叫 specialist | [ ] |
| compound case 呼叫 2 位且 0 external actions | [ ] |

---

## Cleanup - 只在最後一個 Lab 執行

完成整個 Standard 01-05 後才進行：

1. 記錄每個 resource 的確切 environment resource ID。
2. 移除 parent 的兩個 connected-agent entries 與選用 **Add an agent** nodes。
3. 以確切 resource ID 移除 Lab 04 tools。
4. 以確切 verified ID 刪除兩位 specialists。
5. 若不再需要 course environment，依 verified IDs 移除 main agent、flows、Dataverse table 與 OneDrive workbook。
6. 共享 environment 的刪除由 environment owner 執行。

不可用 display-name wildcard、猜測 ID 或 tenant-wide 自動搜尋清理。
