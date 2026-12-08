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

在同一 environment 创建两位 **Microsoft Copilot harness** specialists：

| Specialist | Active-case ownership |
|---|---|
| **Mega Sale Pricing & Promo Specialist** | checkout pricing、coupon、price label、lower price |
| **VIP & Customer Care Specialist** | active VIP、missing points、service recovery |

Parent 拥有 rules / catalog、inventory、record、confirmed send；specialists 只负责 active-case intake 和 actionable escalation summary。

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | Labs 01-04 的 **Retail Operations Assistant** |
| [ ] | 已保存 `Retail main behavior` 与 `Retail inventory capability` |
| [ ] | knowledge、Skill、inventory tool、Workflow、Dataverse connection |
| [ ] | 创建、Publish、Connect Microsoft Copilot agents 权限 |
| [ ] | Evaluate + General quality + Classification + Capability use |

Parent 保持 **Authenticate with Microsoft**、ungrounded Off、Web Off。

---

## Catch-up

最多 5 步：

1. 打开 **Retail Operations Assistant**，确认 Labs 01-03 sources/tools。
2. 确认 1,500-row table、`Get store equipment inventory`、Skill、Workflow。
3. 分别运行 S101 / S102 Preview。
4. 恢复 Lab 04 inventory instruction，Publish parent。
5. 创建两组同名 Lab 04 test sets。

---

## 练习 1 - Pricing Specialist

创建：

**Name**

```text
Mega Sale Pricing & Promo Specialist
```

**Description**

```text
Handles active Mega Sale checkout-pricing, coupon, price-label, and lower-price cases; returns immediate checks and an actionable escalation handoff.
```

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

Settings：Authenticate with Microsoft；**Allow other agents to connect = On**；ungrounded On；Web Off。

测试：

```text
At S104, an eligible item scans at full price after one valid Tailwind Rewards e-coupon is applied. Give the active-case checks and an escalation handoff.
```

确认 re-scan、supervisor approval code、Area Manager → project team、`mega-sale-project@tailwindtraders.com` / `6401`。先 **Publish**。

---

## 练习 2 - VIP Specialist

创建：

**Name**

```text
VIP & Customer Care Specialist
```

**Description**

```text
Handles active VIP, missing-points, and customer-care cases; guides the 48-hour process and returns an actionable service-recovery handoff.
```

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

使用相同 settings，测试：

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are missing. Guide the reporting step and draft a customer-care handoff.
```

确认 48 hours、Tailwind Rewards app、`vip-care@tailwindtraders.com` / `6200`，然后 **Publish**。

---

## 练习 3 - Connect

1. Parent > **Build** > **Connected agents** > **+ Add agent**。
2. 只添加已 Publish 的两位 specialists。
3. Parent Instructions 通过 `/` 插入实际 references，追加：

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

预期 parent only，Activity 无 specialist。

#### 4B - Inventory query

```text
Recommend an Accessible Checkout Stand at S101.
```

预期 parent 调用 actual `Get store equipment inventory` 并返回 `EQ-0003`；Activity 无任何 specialist。

#### 4C - Parent-owned alert Workflow

第一次发送时省略 `Destination`；Parent 必须追问，不能猜。Agent 询问时，在 Preview
输入 Copilot 03 记录的唯一 literal `Approved Destination`；不得使用 specialist 联系地址。

```text
Send a Mega Sale action alert. Subject: S104 display check overdue. Action Message: Please confirm the Mega Sale display check by 4 PM.
```

预期 Activity：

- Parent Agent 先询问缺少的 Destination，只接受 Copilot 03 Literal，再调用
  `Send Mega Sale Action Alert`、显示完整 Inputs 并询问 confirmation。
- 在 Preview 回答 **Yes**；只有之后 main-agent Workflow 才运行并返回实际 `Status` / `Confirmation`。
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
4. Activity 仍显示 exact S101 / S102 OData 与 actual `Get store equipment inventory`。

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

不配置 Capability use；运行后用 Activity 确认两位 specialists 均未调用。

---

## 练习 7 - Publish 与 A2A comparison

1. **Publish agent** parent。
2. Teams 保持 Teams + Microsoft 365。
3. 重跑 Prompt 1、2，以及 Prompt 4 的三个 main-only cases。

| Connected Agents | External/open A2A |
|---|---|
| 同一 environment 的 published agents | 独立 hosted agents 的 protocol endpoint |
| **Build > Connected agents > + Add agent** | Endpoint、protocol contract、authentication、app registration / credentials、network / governance |
| Activity / Capability use 验证 routing | 取决于 external implementations |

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
| 2 positive capability + 1 no-delegation Classification/Activity | [ ] |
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
