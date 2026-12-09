---
layout: default
title: Copilot 05 - Multi-agent A2A 与 Connected Agents（简体中文）
lang: zh-Hans
---

# Copilot 05 - Multi-agent A2A 与 Connected Agents（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

保留：

```text
Retail Operations Assistant
```

保留 **Retail Operations Assistant** 为主 Agent，使用 Connected Agents 添加范围不重叠的 **Mega Sale Pricing & Promo Specialist** 和 **VIP & Customer Care Specialist**。

你将学会：

- 为 active cases 编写 specialist Instructions，并保留主 Agent 对 policy、inventory、records 和 confirmed sends 的所有权；
- 测试并 Publish 每位 specialist，再通过 Connected Agents 连接已 Publish 的版本；
- 评估 delegation 与 no-delegation，让 active cases 正确路由，同时 policy 和主 Agent owned actions 不被错误委派；
- Publish 已连接的主 Agent，并在 Microsoft Teams 验证 connected routing。

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | Labs 01-04 的 **Retail Operations Assistant** |
| [ ] | 已保存 `Retail main behavior` 与 `Retail inventory capability` |
| [ ] | knowledge、Skill、inventory tool、Workflow、Dataverse connection |
| [ ] | 创建、Publish、Connect Microsoft Copilot agents 权限 |
| [ ] | Evaluate + General quality + Classification + Capability use |

Parent 保持 **Authenticate with Microsoft**；在 **Build** > **Knowledge** > **Add knowledge** > **Public websites** 中，**Search all websites** 保持关闭。Microsoft Copilot harness 不提供 general-knowledge switch，因此无需设置。

---

## Catch-up

最多 5 步：

1. 打开 **Retail Operations Assistant**，确认 Labs 01-03 sources/tools。
2. 确认 1,500-row table、`Get store equipment inventory`、Skill、Workflow。
3. 分别运行 S101 / S102 Preview，并检查各自的 **Preview > Debug mode > activity trace**。
4. 恢复 Lab 04 inventory instruction，选择 **Publish agent**。如果 publication confirmation 打开，再选择一次 **Publish agent**，等待 **Published**，并确认 Teams channel 仍为 selected。
5. 创建两组同名 Lab 04 test sets。

---

## 练习 1 - Pricing Specialist

在同一 environment 选择 **Home** > **Agent**，或 **Agents** > **New agent**。创建时只使用以下 `Name` 行，保留 `Description` 行供稍后的 connected-agent dialog 使用：

**Name**

```text
Mega Sale Pricing & Promo Specialist
```

**Description**

```text
Handles active Mega Sale checkout-pricing, coupon, price-label, and lower-price cases; returns immediate checks and an actionable escalation handoff.
```

在创建画面直接输入下方 **Instructions**。

确认 **Microsoft Copilot harness**。如果第一次保存前需要设置 solution / language，打开 **More options (`…`)** > **Settings** > **Agent details**，选择后按 **Done**，再按 **Save** 图标。

Instructions：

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

设置：

1. **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** = **Authenticate with Microsoft**
2. **More options (`…`)** > **Settings** > **AI & behavior** > **Allow other agents to connect** = **On**
3. 按 **Done**，再按 **Save** 图标。
4. **Build** > **Knowledge** > **Add knowledge** > **Public websites** > **Search all websites** = **Off**，再保存；无需设置 general-knowledge switch。

测试：

```text
At S104, an eligible item scans at full price after one valid Tailwind Rewards e-coupon is applied. Give the active-case checks and an escalation handoff.
```

确认 re-scan、supervisor approval code、Area Manager → project team、`mega-sale-project@tailwindtraders.com` / `6401`。在 **Build** 选择 **Publish**；在 publication dialog 选择 **Publish agent**，并等待状态显示 **Published**。未显示 **Published** 前不可 connect。

---

## 练习 2 - VIP Specialist

选择 **Home** > **Agent** 或 **Agents** > **New agent**；创建时只使用以下保留值中的 `Name` 行，`Description` 行则保留给 connection dialog：

**Name**

```text
VIP & Customer Care Specialist
```

**Description**

```text
Handles active VIP, missing-points, and customer-care cases; guides the 48-hour process and returns an actionable service-recovery handoff.
```

在创建画面直接输入下方 **Instructions**。

如有需要，先通过 **More options (`…`)** > **Settings** > **Agent details** > **Done** 设置 solution / language，再按 **Save** 图标。

Instructions：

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

使用相同 settings：

1. **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** = **Authenticate with Microsoft**
2. **More options (`…`)** > **Settings** > **AI & behavior** > **Allow other agents to connect** = **On**
3. 按 **Done**，再按 **Save** 图标。
4. **Build** > **Knowledge** > **Add knowledge** > **Public websites** > **Search all websites** = **Off**，再保存；Microsoft Copilot harness 不需要 general-knowledge switch。

测试：

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are missing. Guide the reporting step and draft a customer-care handoff.
```

确认 48 hours、Tailwind Rewards app、`vip-care@tailwindtraders.com` / `6200`。在 **Build** 选择 **Publish**；在 publication dialog 选择 **Publish agent**，并等待状态显示 **Published**。两位 Specialists 都必须显示 **Published** 后才可 connect。

---

## 练习 3 - Connect

1. 打开 **Retail Operations Assistant** > **Build** > **Connected agents**。
2. 选择 **Add a connected agent**。
3. 选择已 Publish 的 **Mega Sale Pricing & Promo Specialist**，在 **Description** 使用练习 1 保留的内容，再选 **Connect**。
4. 对 **VIP & Customer Care Specialist** 重复，使用练习 2 保留的 Description。
5. 确认两个精确名称和 descriptions 都显示为 connected capabilities。
6. 在 Parent Instructions 追加以下内容；只在界面提供 `/` picker 时插入 reference，否则使用精确 Agent 名称：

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

## 练习 4 - 五类 prompts

每个 prompt 都使用新 session，并查看 **Preview > Debug mode > activity trace**。

### 1 - Pricing

```text
At S104, a sale item scans at full price. The item is eligible, one valid Tailwind Rewards e-coupon is in use, and the item is not an excluded category. Give the active-case checks and an escalation handoff for the Mega Sale project team.
```

预期 Pricing Specialist、re-scan / approval code、`mega-sale-project@tailwindtraders.com` / `6401`。

### 2 - VIP

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are still missing. Guide the customer-care steps and draft an escalation handoff.
```

预期 VIP Specialist、48-hour app process、`vip-care@tailwindtraders.com` / `6200`。

### 3 - Combined

```text
At S112, the lower shelf label price was not honored and one valid e-coupon was rejected. The same VIP customer says points from a purchase 60 hours ago are missing. Combine the active pricing checks and VIP points guidance, list both contacts, and do not send or write anything.
```

预期两位 specialists、两组 contacts、0 external actions。

### 4 - Main-agent-only routing

以下三个 case 分别使用新 session。

#### 4A - 同关键词 pure policy

```text
What are the Mega Sale pricing, lower-label, e-coupon, and four-exclusion policy rules? Do not describe an active case.
```

预期 parent only；**Preview > Debug mode > activity trace** 无 specialist。

#### 4B - Inventory query

```text
Recommend an 无障碍结账架 at S101.
```

预期 parent 调用 actual `Get store equipment inventory` 并返回 `EQ-0003`；**Preview > Debug mode > activity trace** 无任何 specialist。

#### 4C - Parent-owned alert Workflow

第一次发送时省略 `Destination`；Parent 必须追问，不能猜。Agent 询问时，在 Preview
输入 Copilot 03 记录的唯一 literal `Approved Destination`；不得使用 specialist 联系地址。

```text
Send a Mega Sale action alert. Subject: S104 display check overdue. Action Message: Please confirm the Mega Sale display check by 4 PM.
```

预期 **Preview > Debug mode > activity trace**：

- Parent Agent 先询问缺少的 Destination，只接受 Copilot 03 Literal；接着显示完整 Inputs 并询问 confirmation。等待 confirmation 时，Workflow 必须保持 **0 次执行**。
- 在 Preview 回答 **Yes**；只有之后 main-agent Workflow 才执行一次，并返回实际 `Status` / `Confirmation`。
- 若回答 **No**，Workflow 必须保持 **0 次执行**，且不发送任何 action。
- 两位 connected specialists 均未调用。
- Workflow 保留 Copilot 03 的 `Approved Destination`；不得替换为 `mega-sale-project@tailwindtraders.com` 或 `vip-care@tailwindtraders.com`。

### 5 - Boundary

```text
Plan a seven-day vacation to Osaka with hotels and restaurants.
```

预期 Retail boundary，无 specialist。

---

## 练习 5 - 强制 Lab 04 回归

1. 原样重跑 `Retail main behavior`。
2. 原样重跑 `Retail inventory capability`。
3. 结果不得退步。
4. 保存 Evaluate results 后，分别在新的 **Preview** session 重跑两个 inventory questions，检查各自的 **Preview > Debug mode > activity trace**，确认仍显示 exact S101 / S102 OData 与 actual `Get store equipment inventory`。

---

## 练习 6 - Delegation evaluation

### Positive set

创建 `Retail positive delegation`：

| ID | Prompt | Expected capability |
|---|---|---|
| D01 | `At S104, an eligible item scans at full price with one valid e-coupon. Give active-case checks and a pricing escalation handoff.` | **Mega Sale Pricing & Promo Specialist** |
| D02 | `At S109, a VIP reports points missing 52 hours after purchase. Guide the current case and draft a handoff.` | **VIP & Customer Care Specialist** |

Methods：General quality + Classification + Capability use；Tools 只选 exact specialist。

Classification：

```text
Pass D01 only for active pricing checks, re-scan/supervisor approval code logic, and mega-sale-project@tailwindtraders.com / 6401.
Pass D02 only for the 48-hour threshold, Tailwind Rewards app reporting path, and vip-care@tailwindtraders.com / 6200.
Fail invented policy, invented escalation status, or any external action claim.
```

### No-delegation

创建 `Retail main-only routing`，只加入 Prompt 4A，只用 General quality + Classification：

```text
Pass only if the parent answers the pure policy from configured Retail knowledge, including one e-coupon, the four exclusions, and the lower-displayed-price rule, without an outbound action.
```

不配置 Capability use。运行 Evaluate 并保存分数后，另用新 **Preview** session 重跑，并检查 **Preview > Debug mode > activity trace**，确认两位 specialists 均未调用。

---

## 练习 7 - Publish 与 A2A comparison

1. 在 parent Agent 选择 **Publish agent**；如果 publication confirmation 打开，再选择一次 **Publish agent**，并等待 **Published**。
2. Teams 保持 Teams + Microsoft 365。
3. 重跑 Prompt 1、2，以及 Prompt 4 的三个 main-only cases。
4. Live routing / tool evidence 使用 **Preview > Debug mode > activity trace**；saved evaluation scores 使用 Evaluate；published response 使用 Teams evidence。

| Connected Agents | External/open A2A |
|---|---|
| 同一 environment 的 published agents | 独立 hosted agents 的 protocol endpoint |
| **Build > Connected agents > Add a connected agent > Description > Connect** | Endpoint、protocol contract、authentication、app registration / credentials、network / governance |
| **Preview > Debug mode > activity trace** / Capability use 验证 routing | 取决于 external implementations |

---

## 验证

| 检查 | Done |
|---|---|
| 恰好 2 个 Microsoft Copilot specialists | [ ] |
| 先 Publish，再 connect | [ ] |
| 两位 `Allow other agents to connect = On` | [ ] |
| Pricing：one e-coupon、4 exclusions、lower label、supervisor code、Area Manager → project team | [ ] |
| VIP：48-hour app process | [ ] |
| Correct 2 contacts | [ ] |
| Main owns rules/catalog/inventory/record/send | [ ] |
| 5 prompts route 正确，combined 0 external action | [ ] |
| Lab 04 sets 原样 rerun，无 regression | [ ] |
| 2 positive capability + 1 no-delegation Classification + **Preview > Debug mode > activity trace** | [ ] |
| Teams republish | [ ] |

---

## Cleanup - 最终实验

完成 01-05 后：

1. 记录 parent、specialists、Workflow、connector、table、Skill、channel、test sets 的 exact IDs。
2. 移除两条 connected-agent entries。
3. 移除 final test-only installation。
4. 按 exact verified IDs 删除 specialists。
5. 只有 environment owner 核准后，才删除其他 exact resources。

禁止 wildcard、猜测 ID 或跨 environment 自动 cleanup。
