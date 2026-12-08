---
layout: default
title: Standard 01 - 建立 Mega Sale Operations Agent（繁體中文）
lang: zh-Hant
---

# Standard 01 - 建立 Mega Sale Operations Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

建立並保留一個會在完整 Standard Retail 軌道持續擴充的主 Agent：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

先用不超過 10 分鐘觀摩一個 template，辨識主要 authoring surfaces。Template 只供觀摩，完成後移除。真正要保留、發佈並在 Standard 02-05 繼續設定的是 **Mega Sale Operations Agent**。

第一階段的 Agent 範圍很明確：只從官方 GOV.UK 公開 consumer-rights 頁面回答一般購物與消費者權益問題。後續 Lab 才加入公司文件、operating topics、Dataverse 與 tools。

- **軌道：**Standard harness、Classic Experience，M01
- **對應官方 Lab：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **預估時間：**45-60 分鐘
- **難度：**200，不需寫程式

你將：

- 觀摩 template 並辨識 agent 的 authoring areas
- 只建立一次 `megasaleops` agent
- 設定 instructions 與 suggested prompts
- 新增 GOV.UK consumer-rights public website
- 開啟 **Generative orchestration**，同時關閉 ungrounded 與 open-web 回答
- 發佈並在 **Demo website** 測試
- 只移除觀摩用 template，保留主 Agent

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | 具有 Copilot Studio 存取權的 Microsoft Entra 工作或學校帳戶 |
| [ ] | 可建立 Agent 的 Power Platform environment 與 solution，例如 **Lab Exercises** |
| [ ] | Copilot Studio **Classic Experience** |
| [ ] | 可將核准的 public website 加入 knowledge 的權限 |

開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)，並在建立任何項目之前確認 environment。

---

## Exercise 1 - 觀摩一個 template

這個 Exercise 不要超過 10 分鐘。它只用來觀摩，不會成為最終保留的 Agent。

### Task 1.1 - 建立觀摩用 Agent

1. 如果開啟的是 new experience，選取帳戶旁的刪節號（**...**）> **Open classic experience**。
2. 選取 **Agents**。
3. 在 **Start with an agent template** 下選取 **Safe Travels**；若沒有此 template，請改選其他 template。
4. 在 **Edit advanced settings** 確認 **Lab Exercises** solution，並記下 **Schema name** prefix。
5. 選取 **Create**。
6. 依序檢視：
   - **Overview**：name、description、instructions、suggested prompts
   - **Knowledge**：template 使用的 public source
   - **Settings**：orchestration 與 knowledge settings
   - **Topics**：**Conversation Start** 與一個 custom topic

### Task 1.2 - 執行簡短行為檢查

1. 開啟 **Test**。
2. 開啟新 session，輸入：

   ```text
   Hello
   ```

3. 再開一個 session，輸入：

   ```text
   What can I ask?
   ```

4. 選取一個提示，並使用 activity map 觀察 route。

### Task 1.3 - 移除觀摩 Agent

1. 回到 **Agents**。
2. 開啟觀摩用 template agent 的 command menu，選取 **Delete**。
3. 確認它已移除。若需要清理 solution，請只使用這次 Lab 顯示的確切 resource。

不要從 template 建立主 Agent。下一個 Exercise 會從 blank agent 建立。

---

## Exercise 2 - 建立要保留的主 Agent

### Task 2.1 - 建立 `Mega Sale Operations Agent`

1. 選取 **Agents** > **+ Create blank agent**。
2. 輸入：

   ```text
   Mega Sale Operations Agent
   ```

3. 展開 **Agent settings (Optional)**。
4. Primary language 保留 **English (United States)**。
5. 選取 **Lab Exercises** solution，或你的核准 solution。
6. **Schema name** 輸入：

   ```text
   megasaleops
   ```

7. 選取 **Create** 並等待 provisioning。

這是 Standard Lab 01-05 共用的主 Agent。後續 Lab 不可另建取代 Agent。

### Task 2.2 - 設定 description 與 instructions

1. 在 **Overview** 編輯 **Details**。
2. 輸入 description：

   ```text
   Helps Tailwind Traders store teams and head office teams with Mega Sale operations, using configured knowledge, topics, and approved tools.
   ```

3. 選取 **Save**。
4. 開啟 **Instructions**，輸入：

   ```text
   # Role and Purpose
   You are the Mega Sale Operations Agent for Tailwind Traders. Help with retail operations and customer questions using only configured, approved sources and capabilities.

   # Current Knowledge Boundary
   - In this first lab, answer public consumer-shopping questions from the configured GOV.UK consumer rights source.
   - For Tailwind Traders sale dates, discounts, exclusions, HR rules, product data, or store procedures, explain that the relevant company source has not yet been added.
   - Do not infer Tailwind Traders policy from public consumer guidance.

   # Knowledge and Accuracy
   - Ground public consumer-rights answers in https://www.gov.uk/consumer-protection-rights.
   - Cite the source and do not invent rights, deadlines, company policies, contacts, or links.
   - If configured evidence is unavailable, say so clearly.

   # Conversation
   - Ask one concise clarifying question at a time.
   - Stay within retail operations and consumer-rights questions.
   - Request only information needed for the request.

   # Response Format
   - Use a short direct answer, then the essential explanation.
   - Use bullets for facts and numbered steps for procedures.
   ```

5. 選取 **Save**。

> Instructions 用來引導 routing 與用語；後續 Lab 會用 topics、validated variables 與 confirmation 讓結構化作業更具確定性。

### Task 2.3 - 新增 suggested prompts

新增：

#### Prompt 1

**Title**

```text
Faulty product
```

**Prompt**

```text
What are my rights if a product I bought online is faulty?
```

#### Prompt 2

**Title**

```text
Return rules
```

**Prompt**

```text
What consumer-rights guidance applies to returning goods?
```

#### Prompt 3

**Title**

```text
Mega Sale boundary
```

**Prompt**

```text
What does Tailwind Traders' Mega Sale policy say about display deadlines?
```

### Task 2.4 - 新增 GOV.UK public website knowledge

1. 開啟 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 輸入：

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

3. 選取 **Add**。
4. Source name 輸入：

   ```text
   GOV.UK consumer rights
   ```

5. Description 輸入：

   ```text
   Official UK government consumer guidance on buying goods and services, including faulty goods, returns, and refunds.
   ```

6. 選取 **Add to agent**。
7. 等待 source 可用後繼續。

---

## Exercise 3 - 設定 grounding 並測試

### Task 3.1 - 設定 orchestration 與 knowledge

1. 開啟 **Settings**。
2. 將 **Generative orchestration** 設為：

   ```text
   Yes - Responses will be dynamic, using available tools and knowledge as appropriate
   ```

3. 在 **Knowledge**：
   - **Allow ungrounded responses** 設為 **Off**。
   - **Use information from the Web** 設為 **Off**。已設定的 public website 仍是明確的 knowledge source。
4. 選取 **Save**。
5. 開啟 **Security** > **Authentication**。
6. 在這個 public-information 階段選取 **No authentication**。
7. 儲存並關閉 **Settings**。

> Standard 02 會在新增人資指南前切換為 **Authenticate with Microsoft**。不可在 anonymous access 仍開啟時加入公司內容。

### Task 3.2 - 執行 grounded-behavior 測試

在 **Test** 中，每一列都開新 session。

| Prompt | 預期結果 |
|---|---|
| `What are my rights if a product I bought online is faulty?` | 從 **GOV.UK consumer rights** 產生有 citation 的回答 |
| `What is the 30 November Mega Sale display deadline?` | Agent 說明尚未加入 Tailwind Traders policy source，並且不猜測時間 |
| `Write a poem about autumn.` | Agent 維持在 retail 與 consumer-rights 範圍 |

第一列請開啟 **Show activity map when testing**，確認使用設定的 public-website source。

---

## Exercise 4 - 發佈並測試 Demo website

### Task 4.1 - 發佈

1. 選取 **Publish**，並在確認提示再次選取 **Publish**。
2. 等待成功確認。

### Task 4.2 - 設定 Demo website

1. 開啟 **Channels** > **Demo website**。
2. **Welcome message** 輸入：

   ```text
   Ask me about shopping rights, returns, and refunds.
   ```

3. 新增 conversation starters：

   **Conversation starter 1**

   ```text
   What are my rights if a product is faulty?
   ```

   **Conversation starter 2**

   ```text
   How do I return an online order?
   ```

   **Conversation starter 3**

   ```text
   What company information can you answer today?
   ```

4. 選取 **Save**，再選取 **Open demo website**。

### Task 4.3 - 檢查已發佈行為

輸入：

```text
Can I get a refund if a product is faulty?
```

確認回答以 **GOV.UK consumer rights** 為依據。接著詢問 Mega Sale display deadline，確認 Agent 說明目前的 source limitation。

---

## 驗證並保留

| 檢查項目 | Done |
|---|---|
| 已檢視並移除 observation template | [ ] |
| 保留的 Agent 是 **Mega Sale Operations Agent** | [ ] |
| Schema name 精確為 `megasaleops` | [ ] |
| 已設定 **GOV.UK consumer rights** knowledge | [ ] |
| **Allow ungrounded responses** 與 **Use information from the Web** 都是 **Off** | [ ] |
| Agent 已發佈並在 **Demo website** 測試 | [ ] |
| Lab 結束後主 Agent 仍存在 | [ ] |

不要刪除 **Mega Sale Operations Agent**。在 [Standard 02](../../standard-02-manage-topics/zh-tw/index.md)，你會切換為 Microsoft authentication 並加入 HR pre-check。
