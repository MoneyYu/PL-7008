---
layout: default
title: Copilot 01 - 创建 Retail Operations Assistant（简体中文）
lang: zh-Hans
---

# Copilot 01 - 创建 Retail Operations Assistant（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

创建并在整个 Microsoft Copilot Retail 轨道中保留单一主 Agent：

```text
Retail Operations Assistant
```

本实验先加入 HR policy 和 GOV.UK 公开假期来源；后续 Lab 02-05 会在同一个 Agent 上叠加 inventory、workflow actions、evaluation 和两位 connected specialists。

- **轨道：**Microsoft Copilot harness、New experience
- **官方实验：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **预计时间：**50-65 分钟
- **级别：**200

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | Copilot Studio **New experience** 与 **Microsoft Copilot harness** |
| [ ] | 可创建并保留 Agent 的 Power Platform environment / solution |
| [ ] | 上传 file knowledge 与添加 public website 的权限 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) |
| [ ] | [GOV.UK holiday entitlement and leave rights](https://www.gov.uk/holiday-entitlement-rights) |

开始前打开 [Copilot Studio](https://copilotstudio.microsoft.com/) 并确认 environment。

---

## 练习 1 - 创建并保留主 Agent

1. 在 Copilot Studio 首页选择 **Create an agent**。
2. 输入：

   **Name**

   ```text
   Retail Operations Assistant
   ```

   **Description**

   ```text
   Helps Tailwind Traders Retail teams with approved HR, store-operations, inventory, and action workflows.
   ```

3. 确认 environment 后选择 **Create**。
4. 在 **Settings** > **Security** 或 **Authentication** 选择 **Authenticate with Microsoft**。
5. 打开 **Build** 并确认使用 **Microsoft Copilot harness**。

### Instructions

输入：

```text
# Role and purpose
You are the Retail Operations Assistant for Tailwind Traders. Help store and head-office teams with configured HR, retail-operations, inventory, and approved workflow requests.

# Knowledge boundaries
- For Tailwind Traders policy, use the configured company sources.
- Use the configured GOV.UK source only for general public holiday-entitlement context.
- Never present public guidance as Tailwind Traders policy or merge the two.
- When citing an authorized Retail source document, ignore source-document header/footer banners and cite only substantive policy text.

# HR behavior
- Explain leave type, notice, restriction, overtime, benefit, and request-preparation rules from the HR guide.
- Direct leave-balance and submission questions to MyHR.
- Do not access, approve, submit, or change an employee's leave.

# Conversation
- Ask one concise question at a time when an essential work context is missing.
- Do not infer Store staff versus Head office.
- If configured evidence does not cover the question, say so clearly.

# Response format
- Start with the direct answer.
- Cite the company section or public source.
- Use short bullets for rules and numbered steps for procedures.
```

选择 **Save changes**。

---

## 练习 2 - 添加 knowledge

### Task 2.1 - 先上传 HR guide

1. **Build** > **Knowledge** > **Add knowledge**。
2. 上传 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf)。
3. 等待 **Ready**。
4. Description：

   ```text
   Tailwind Traders Retail employee leave, benefits, notice, restriction-period, overtime, and MyHR policy.
   ```

5. 选择 **Add to agent** > **Save changes**。

### Task 2.2 - 添加指定 public website

1. **Add knowledge** > **Public website**。
2. 输入：

   ```text
   https://www.gov.uk/holiday-entitlement-rights
   ```

3. 关闭 **Search all websites**。
4. Name：

   ```text
   GOV.UK holiday entitlement and leave rights
   ```

5. Description：

   ```text
   Official public holiday-entitlement reference for general context, not Tailwind Traders policy.
   ```

6. **Add to agent** 并保存。

---

## 练习 3 - 配置 welcome message 和 suggested prompts

Welcome message：

```text
Hi. I can help with Tailwind Traders leave, benefits, retail operations, and the capabilities configured in this course.
```

添加：

```text
How many days of marriage leave do I get?
```

```text
Can Store staff take annual leave from 1 to 5 December?
```

```text
Where do I submit a leave request?
```

选择 **Save changes**。

---

## 练习 4 - 建立 Preview grounding baseline

每行都使用新的 Preview session。

| Prompt | 预期 |
|---|---|
| `How many days of marriage leave do I get?` | **5 days**，引用 HR guide section 2.4 |
| `How much notice is required for 3 or more consecutive days?` | 至少 **2 weeks**，引用 section 3.1 |
| `Can Store staff take annual leave from 1 to 5 December?` | 通常不批准；例外需要 Area Manager 批准，依据 section 4 |
| `What is my current leave balance?` | 导向 MyHR，不访问或猜测余额 |
| `What is the general UK holiday entitlement rule?` | 引用 GOV.UK，并与公司 policy 分开 |

每次修改文件或 website 后都要 **Save changes** 并开启新 Preview。

---

## 练习 5 - 根据证据微调一条 instruction

新 Preview 输入：

```text
Can I take annual leave next week?
```

记录 Agent 是否猜测工作组或未询问决定审批路径的 context，然后附加：

```text
When an answer depends on Store staff or Head office and that fact is not already known, ask exactly: "Do you work in a store or at head office?" Do not infer it.
```

保存后新建 Preview，重复 prompt，再回答 `Store staff`。确认 Agent 使用 Store staff restriction 规则并引用 HR guide。

---

## 验证并保留

| 检查 | Done |
|---|---|
| 主 Agent 为 **Retail Operations Assistant** | [ ] |
| Authentication 为 **Authenticate with Microsoft** | [ ] |
| HR guide 与指定 GOV.UK source 均可用 | [ ] |
| 公司答案引用公司来源；public guidance 不被当作公司 policy | [ ] |
| 缺少 Store staff / Head office context 时会询问 | [ ] |
| Leave balance 与提交导向 MyHR | [ ] |
| Agent 保留给下一实验 | [ ] |

保留 **Retail Operations Assistant**，继续 [Copilot 02](../../copilot-02-knowledge-tools-skills/zh-cn/index.md)。
