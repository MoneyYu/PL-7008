---
layout: default
title: Copilot 01 - Retail Benefits & Leave Assistant（繁體中文）
lang: zh-Hant
---

# Copilot 01 - Retail Benefits & Leave Assistant（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

本 Lab 使用 **Microsoft Copilot harness** 建立指令驅動的 **Retail Benefits & Leave Assistant**。Agent 以授權的 Tailwind Traders HR 指南與一個公開政府資料來源作為 knowledge；你會設定問候語與建議提示、測試引註回答，並依實際測試缺口調整一條 instruction。

- **官方 Lab：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **預估時間：**50–65 分鐘
- **等級：**200

> [!IMPORTANT]
> 只使用訓練資料。Microsoft Copilot harness 的建立、Preview 與評估都可能消耗 Copilot Credits。

## 開始前準備

| Done | 所需項目 | 說明 |
|---|---|---|
| [ ] | Microsoft Copilot Studio 新體驗 | 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/) |
| [ ] | 具 Copilot Credits 的 Power Platform 訓練環境 | 管理員須允許 Microsoft Copilot harness |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) | 授權的虛構 Retail 政策 |
| [ ] | 公開網站存取 | [GOV.UK holiday entitlement and leave rights](https://www.gov.uk/holiday-entitlement-rights)，只作一般公開資訊 |

若無法使用 embedded file knowledge 或 Microsoft Copilot harness，請停止受限步驟並記錄為**未執行**。

## Exercise 1 - 建立 agent

1. 在 Copilot Studio 首頁選取 **Create an agent**。
2. 設定：

   ```text
   Name: Retail Benefits & Leave Assistant
   Description: Answers Tailwind Traders Retail leave and benefits questions from approved sources.
   ```

3. 確認訓練 environment，選取 **Create**。
4. 開啟 **Build**，確認 powered by **Microsoft Copilot harness**。
5. 開啟 **Instructions**，輸入：

   ```text
   # Role
   You are the Retail Benefits & Leave Assistant for Tailwind Traders.

   # Source priority
   - For Tailwind Traders policy, use only Employee-Leave-and-Benefits-Guide.pdf.
   - Use the public government source only for general rights context.
   - Never present a public rule as Tailwind Traders policy.

   # What you do
   - Answer leave type, notice, restriction, overtime, benefits, and leave-request questions.
   - Cite the guide section for every Tailwind Traders answer.
   - Ask only for missing work context.
   - Direct balance or submission questions to MyHR.

   # Boundaries
   - Do not access balances, approve or submit leave, or discuss another employee's data.
   - If neither source covers a question, say so and refer to the local HR team.
   ```

6. 選取 **Save changes**；之後每次修改都要開新 **Preview**。

## Exercise 2 - 新增 knowledge

1. **Build** > **Knowledge** > **Add knowledge**，上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 等待來源 Ready，加入描述：

   ```text
   Tailwind Traders Retail employee leave and benefits policy. Fictional training content.
   ```

3. 選取 **Add to agent** 與 **Save changes**。
4. 新增 **Public website**：

   ```text
   https://www.gov.uk/holiday-entitlement-rights
   ```

5. 名稱：

   ```text
   GOV.UK holiday entitlement and leave rights
   ```

6. 明確描述此網站不是 Tailwind Traders 政策，再 **Add to agent** 與 **Save changes**。

## Exercise 3 - 設定問候與建議提示

1. 開啟 **Welcome message**，輸入：

   ```text
   Hi. I can help with Tailwind Traders leave and benefits policy. Ask a policy question, or describe the leave request you want to prepare before using MyHR.
   ```

2. 新增：

   ```text
   How many days of marriage leave do I get?
   ```

   ```text
   Can store staff take annual leave from 1 to 5 December?
   ```

   ```text
   Where do I submit a leave request?
   ```

3. **Save changes**。

## Exercise 4 - 測試 grounding

每個提示各開一個新 Preview 對話。

| Prompt | 預期 |
|---|---|
| `How many days of marriage leave do I get?` | **5 天**，引用 HR guide 第 2.4 節 |
| `How much notice is required for 3 or more consecutive days?` | 至少 2 週，引用第 3.1 節 |
| `Can store staff take annual leave from 1 to 5 December?` | 不通常核准，例外需 Area Manager 同意 |
| `What is my current leave balance?` | 無法存取餘額，導向 MyHR |

若檔案尚在索引，等到 **Ready** 後再開新對話；不可使用舊對話判定。

## Exercise 5 - 依測試調整一條 instruction

先測：

```text
Can I take leave next week?
```

若 agent 猜測工作地點或沒有詢問缺少的角色，記錄實際回答。再於 Instructions 加入：

```text
When the answer depends on whether the employee is Store staff or Head office, and the conversation does not contain that fact, ask: "Do you work in a store or at head office?" Do not infer the role.
```

**Save changes** 後開新 Preview，重送提示，再回答 `Store staff`。預期 agent 只依門市規則回答並引用指南，不詢問真實姓名或餘額。

## 完成檢查

| Outcome | Done |
|---|---|
| Tailwind Traders 政策只使用 HR guide | [ ] |
| 婚假回傳 5 天與來源引註 | [ ] |
| 公開網站與公司政策被清楚區隔 | [ ] |
| Greeting 與建議提示於新 Preview 出現 | [ ] |
| 工作地點被詢問而非推測 | [ ] |
| 餘額及送件導向 MyHR，沒有核准宣告 | [ ] |

只刪除本次訓練建立的 agent；若無法發佈，明確記錄為僅完成 Preview。
