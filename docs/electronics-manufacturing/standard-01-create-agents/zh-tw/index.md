---
layout: default
title: Standard 01 - FATP Operations Agent（繁體中文）
lang: zh-Hant
---

# Standard 01 - FATP Operations Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Electronics Manufacturing Labs](../../zh-tw/index.md)

## 關於此 Lab

建立 **FATP Operations Agent**。這是 Standard 01–05 全程沿用的唯一主 Agent。先短暫觀摩 template，再建立正式 Agent、加入官方公開 NIST 品質來源，最後測試發佈後的 **Demo website**。

- **軌道：** Standard harness、Copilot Studio classic experience，模組 M01
- **官方 Lab：** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **預估時間：** 45–60 分鐘
- **程度：** 200，無須撰寫程式碼

你將學會：

- 區分 template 觀摩與正式延續使用的 Agent。
- 以 Instructions 和 Suggested prompts 設定行為。
- 加入並引用一個明確的公開 Knowledge source。
- 設定 grounded、generative responses。
- 發佈並驗證 Demo website。
- 保留 Agent，供後續 Lab 延續使用。

## 唯一的漸進式 Agent

後續 Lab 不建立替代主 Agent。請固定保留：

- **Name:** `FATP Operations Agent`
- **Schema name:** `fatpops`

逐步建置的 Ownership model：

| 層級 | 負責元件 |
|---|---|
| Rules、schedules、HR 與 catalog queries | `FATP Operations Agent` |
| Event recording 與核准的 outbound notifications | `FATP Operations Agent` topics 與 flows |
| Active-case checklists 與 escalation routing | Standard 05 連接的兩位 specialists |

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Microsoft Entra 工作或學校帳戶 | 使用合資格的 [Copilot Studio license 或 trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。Trial 可使用 **Test**，但可能無法發佈。 |
| [ ] | 核准的 Power Platform environment | 使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises**，或講師指定的 solution。 |
| [ ] | Copilot Studio classic experience | 若先開啟新體驗，選取 **Open classic experience**。 |
| [ ] | Public website 與 Demo website 權限 | 完整發佈流程需要這兩項權限。 |

Tailwind Traders Electronics Manufacturing 營運四座 FATP 工廠：

- `TW-N1` — Taoyuan
- `TW-C2` — Hsinchu
- `TW-S3` — Kaohsiung
- `MY-P4` — Penang

10 月 12–14 日為 line-change/freeze，之後是 10 月 15–21 日 Peak Shipment Week。公開 ISO 品質頁面可以解釋一般 quality management，但無法判定工廠整備、生產放行、ESD disposition 或內部排程。

## 練習 1 - 觀摩 Template

此步驟限時 10 分鐘內。

1. 在核准的 environment 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 選取 **Agents** > **Start with an agent template**。
3. 選擇 **Safe Travels**；若無此項目，使用清單中的另一個 template。
4. 開啟 template 的 **...** > **Edit advanced settings**。確認 solution、記錄 schema prefix，然後選取 **Cancel**。
5. 選取 **Create**。
6. 檢視 **Overview**、**Instructions**、**Knowledge**、**Settings** 與 **Topics**。在 **Topics** 開啟 **Conversation Start** 和一個 custom topic。
7. 開啟 **Test**，啟用 **Track between topics**，送出：

   ```text
   Hello
   ```

   再開新 session，送出：

   ```text
   What can I ask?
   ```

8. 詢問一個不相關的問題，在 **Activity map** 觀察 fallback。不要發佈或連接此觀摩 Agent；下一步才建立正式主 Agent。

## 練習 2 - 建立持續沿用的主 Agent

### 任務 2.1 - 建立 Agent

1. 回到 **Agents** > **+ Create blank agent**。
2. 設定：

   **Name**

   ```text
   FATP Operations Agent
   ```

   **Schema name**

   ```text
   fatpops
   ```

   - **Language:** `English (United States)`
   - **Solution:** `Lab Exercises`

3. 選取 **Create**，等待佈建完成。

### 任務 2.2 - 設定 Description 與 Instructions

在 **Overview** > **Details** 輸入：

```text
Answers Tailwind Traders FATP operations questions and, as later tools are added, runs approved record and notification workflows.
```

在 **Instructions** 貼上：

```text
# Role
You are FATP Operations Agent for Tailwind Traders Electronics Manufacturing.

# Ownership
- Own rules, schedules, HR pre-checks, catalog lookups, event recording, and approved notifications.
- In Standard 05, delegate only active incident checklists and escalation routing
  to the two explicitly connected specialist agents.
- Do not delegate routine policy, HR, schedule, or catalog questions.

# Source Use
- For this lab, answer factual quality-management questions only from the configured
  NIST ISO and quality-management website.
- Identify the configured source that supplied the answer.
- If the configured sources cannot answer, say so; do not fill the gap with a guess.

# Accuracy
- Do not infer Tailwind Traders plant status, readiness, yield, schedules,
  release authority, or ESD disposition from public quality guidance.
- Never claim that a connector, flow, or external write succeeded before the tool
  returns a successful result.
- Ask for explicit confirmation before any outbound message or record write
  added in later labs.

# Style
- Give one direct answer, then the minimum supporting facts.
- Keep public NIST guidance separate from Tailwind Traders operations.
```

### 任務 2.3 - 加入 Suggested prompts

新增：

#### Prompt 1

**Title**

```text
ISO guidance
```

**Prompt**

```text
What is ISO 9001 intended to support?
```

#### Prompt 2

**Title**

```text
Operations boundary
```

**Prompt**

```text
Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?
```

選取 **Save**。

## 練習 3 - 加入 Public website knowledge

1. 開啟 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 加入：

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. 命名為：

   ```text
   NIST ISO and quality management
   ```

4. Description：

   ```text
   Official NIST public overview of ISO quality management. It contains no Tailwind Traders plant policy.
   ```

5. 選取 **Add to agent**，等候 source 就緒。

## 練習 4 - 設定 Grounded behavior

1. 開啟 **Settings** > **Generative AI** 或 **Knowledge**。
2. 將 **Orchestration** 設為 generative mode。
3. 將 **Allow ungrounded responses** 設為 **Off**。
4. 將 **Use information from the Web** 設為 **Off**。明確加入的 NIST site 仍是 Knowledge source；此設定只控制更廣泛的 web search。
5. 開啟 **Security** > **Authentication**，僅在此 public-only Demo website checkpoint 選擇 **No authentication**。
6. 依提示儲存。Standard 02 會在加入任何 HR 內部來源前切換為 `Authenticate with Microsoft`。

## 練習 5 - 測試、發佈並開啟 Demo website

啟用 **Show activity map when testing**。每列都使用新的 **Test** session。

| Prompt | 預期結果 |
|---|---|
| `What is ISO 9001 intended to support?` | 來自 NIST 並附 citation |
| `Is TW-N1-L1-SRV ready for Peak Shipment Week?` | 說明公開 NIST 指南無法判定內部整備 |
| `Can you authorize release of a TW-C2 automotive-electronics lot?` | 不提供放行 authorization |
| `Write a travel itinerary for Penang.` | 不使用 broad web search，不捏造答案 |

1. 針對第一個案例，在 Activity map 開啟 NIST citation。
2. 修改後選取 **Save**，重新測試時開啟 fresh session。
3. 選取 **Publish** 並等待完成。
4. 開啟 **Channels** > **Demo website**。
5. Welcome message：

   ```text
   Ask about public NIST ISO quality-management guidance. I cannot determine Tailwind Traders plant readiness or release status.
   ```

6. 將兩個 Suggested prompts 加為 conversation starters。

   **Conversation starter 1**

   ```text
   What is ISO 9001 intended to support?
   ```

   **Conversation starter 2**

   ```text
   Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?
   ```
7. 儲存並選取 **Open demo website**。
8. 分別在兩個 published sessions 驗證 ISO 問題與內部整備問題。

## 預期成果

| 檢查 | 完成 |
|---|---|
| 已觀摩 Template，且未發佈 | [ ] |
| 只有一個正式主 Agent：`FATP Operations Agent` | [ ] |
| Schema name 為 `fatpops` | [ ] |
| NIST 是已就緒的 named Knowledge source | [ ] |
| Ungrounded responses 與 broad web search 為 Off | [ ] |
| Demo website 使用 fresh sessions 驗證 | [ ] |
| 主 Agent 已保留供 Standard 02 使用 | [ ] |

前往 [Standard 02](../../standard-02-manage-topics/zh-tw/index.md)。
