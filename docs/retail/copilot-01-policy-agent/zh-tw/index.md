---
layout: default
title: Copilot 01 - 建立 Retail Operations Assistant（繁體中文）
lang: zh-Hant
---

# Copilot 01 - 建立 Retail Operations Assistant（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

建立並全程保留單一主 Agent：

```text
Retail Operations Assistant
```

本 Lab 先加入 HR policy 與 GOV.UK 公開假期來源。後續 Lab 02-05 會在同一個 Agent 疊加 inventory、workflow actions、evaluation 及兩位 connected specialists。

- **軌道：**Microsoft Copilot harness、New experience
- **官方 Lab：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **預估時間：**50-65 分鐘
- **等級：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | Copilot Studio **New experience** 與 **Microsoft Copilot harness** |
| [ ] | 可建立並保留 Agent 的 Power Platform environment / solution |
| [ ] | 上傳 file knowledge 與新增 public website 的權限 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) |
| [ ] | [GOV.UK holiday entitlement and leave rights](https://www.gov.uk/holiday-entitlement-rights) |

開始前開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)，確認正確 environment。

---

## Exercise 1 - 建立並保留主 Agent

1. 在 Copilot Studio 首頁選 **Create an agent**。
2. 輸入：

   **Name**

   ```text
   Retail Operations Assistant
   ```

   **Description**

   ```text
   Helps Tailwind Traders Retail teams with approved HR, store-operations, inventory, and action workflows.
   ```

3. 確認 environment，選 **Create**。
4. 在 **Settings** > **Security** 或 **Authentication** 設為 **Authenticate with Microsoft**。
5. 開啟 **Build**，確認使用 **Microsoft Copilot harness**。

### Instructions

開啟 **Instructions**，輸入：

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

選 **Save changes**。

---

## Exercise 2 - 加入 knowledge

### Task 2.1 - 先上傳 HR guide

1. 開啟 **Build** > **Knowledge** > **Add knowledge**。
2. 上傳 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf)。
3. 等待狀態變為 **Ready**。
4. Description 使用：

   ```text
   Tailwind Traders Retail employee leave, benefits, notice, restriction-period, overtime, and MyHR policy.
   ```

5. 選 **Add to agent** > **Save changes**。

### Task 2.2 - 加入特定 public website

1. **Add knowledge** > **Public website**。
2. 輸入：

   ```text
   https://www.gov.uk/holiday-entitlement-rights
   ```

3. 關閉或取消勾選 **Search all websites**。
4. Name：

   ```text
   GOV.UK holiday entitlement and leave rights
   ```

5. Description：

   ```text
   Official public holiday-entitlement reference for general context, not Tailwind Traders policy.
   ```

6. **Add to agent** 並儲存。

---

## Exercise 3 - 設定 welcome message 與 suggested prompts

Welcome message：

```text
Hi. I can help with Tailwind Traders leave, benefits, retail operations, and the capabilities configured in this course.
```

加入三個 suggested prompts：

```text
How many days of marriage leave do I get?
```

```text
Can Store staff take annual leave from 1 to 5 December?
```

```text
Where do I submit a leave request?
```

選 **Save changes**。

---

## Exercise 4 - 建立 Preview grounding baseline

每列都從新 Preview session 開始。

| Prompt | 預期 |
|---|---|
| `How many days of marriage leave do I get?` | **5 days**，引註 HR guide section 2.4 |
| `How much notice is required for 3 or more consecutive days?` | 至少 **2 weeks**，引註 section 3.1 |
| `Can Store staff take annual leave from 1 to 5 December?` | 通常不核准；例外需 Area Manager 核准，依 section 4 |
| `What is my current leave balance?` | 導向 MyHR，不存取或猜測餘額 |
| `What is the general UK holiday entitlement rule?` | 引用 GOV.UK，並與公司 policy 分開 |

每次修改檔案或 website 後都要 **Save changes** 並開新 Preview conversation。

---

## Exercise 5 - 依測試缺口微調一條 instruction

新 Preview 輸入：

```text
Can I take annual leave next week?
```

確認 Agent 是否猜測工作族群或未詢問決定核准路徑所需的 context。接著在 Instructions 附加：

```text
When an answer depends on Store staff or Head office and that fact is not already known, ask exactly: "Do you work in a store or at head office?" Do not infer it.
```

儲存後開新 Preview，重送同一 prompt，再回答 `Store staff`。確認 Agent 使用 Store staff restriction 規則並引用 HR guide。

---

## 驗證並保留

| 檢查 | Done |
|---|---|
| 主 Agent 名稱是 **Retail Operations Assistant** | [ ] |
| Authentication 是 **Authenticate with Microsoft** | [ ] |
| HR guide 與指定 GOV.UK source 皆可用 | [ ] |
| 公司答案引用公司來源；public guidance 不被當作公司 policy | [ ] |
| 缺少 Store staff / Head office context 時會詢問 | [ ] |
| Leave balance 與送件導向 MyHR | [ ] |
| Agent 保留供下一個 Lab 使用 | [ ] |

請保留 **Retail Operations Assistant**，繼續 [Copilot 02](../../copilot-02-knowledge-tools-skills/zh-tw/index.md)。
