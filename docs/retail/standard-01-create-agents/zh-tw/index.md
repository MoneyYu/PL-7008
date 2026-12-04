---
layout: default
title: Standard 01 - Mega Sale Info Agent（繁體中文）
lang: zh-Hant
---

# Standard 01 - Mega Sale Info Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本實驗

你在虛構的健康與美容零售商 **Tailwind Traders**（擁有實體門市與線上商店）工作。**Mega Sale Week（12 月 1–7 日）** 之前，Store Operations 團隊想先建立一個低風險的 agent，只根據官方公開來源回答一般購物問題。你將在 Copilot Studio classic experience 中，以 **Standard harness** 建立這個 agent：**Mega Sale Info Agent**。

> Tailwind Traders 是虛構公司。請閱讀[公司簡介](../../zh-tw/index.md)。

- **軌道：**Standard harness（classic experience），模組 M01
- **對應的官方 Lab：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **預估時間：**45–60 分鐘
- **難度：**200，不需要寫程式

你將學會：

- 探索 agent 範本，了解一個完成的 agent 包含哪些部分
- 在 Copilot Studio 以自然語言建立 agent
- 使用 **instructions** 調整 agent 的行為
- 將公開網站新增為 **knowledge source**，並確認回答有所依據
- 發佈 agent，並在 **Demo website** 測試

---

## 開始前準備

開始前請逐項確認。本實驗只使用公開資訊，因此不需要下載檔案。

| Done | 你需要準備 | 說明 |
|---|---|---|
| [ ] | Microsoft Entra 工作或學校帳戶，且可使用 Copilot Studio | 需要授權或試用。請參閱 [Copilot Studio 需求與授權](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions) |
| [ ] | Power Platform **environment**，以及可建立 agent 的 solution | 使用 [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 建立的 environment 與 **Lab Exercises** solution，或使用你自己的訓練環境 |
| [ ] | Copilot Studio **classic experience** | 本實驗的步驟都使用 classic experience。Task 1.1 的步驟 2 說明如何切換 |
| [ ] | 可將公開網站新增為 knowledge 的權限 | 若管理員封鎖此功能，請使用本頁最後的備援方案 |

> [!IMPORTANT]
> 請使用訓練或開發環境。本實驗只使用公開資訊。請勿把真實的顧客、員工或訂單資料貼到 agent 或 Demo website 中。

---

## 情境

購物者與門市團隊常詢問退貨、退款與網路購物權益等一般問題。Tailwind Traders 希望有一個安全的起點，能夠：

1. 只根據官方公開來源回答
2. 清楚說明哪些問題不知道答案
3. 方便分享，可快速示範

本實驗中的 agent 只知道公開的消費者資訊，還沒有 Tailwind Traders 的特賣政策。你會在 [Standard 03](../../standard-03-manage-knowledge/zh-tw/index.md) 加入公司的 knowledge。

---

## Exercise 1 - 探索 agent 範本

先檢視一個完成的範本，這樣你就知道 Exercise 2 要設定哪些部分。

### Task 1.1 - 從 Safe Travels 範本建立 agent

1. 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/) 並登入。
2. 確認你使用的是 **classic experience**。如果看到新的體驗，請選取左下角帳戶旁的刪節號（**...**），再選取 **Open classic experience**。如果出現 **Share feedback before opening the previous experience?** 對話方塊，請選取 **Skip feedback**。如果出現 **Welcome to Microsoft Copilot Studio** 對話方塊，請選取 **Get Started**。
3. 在頁面頂端確認你使用的是要用於本實驗的 environment。
4. 在左側導覽選取 **Agents**。
5. 在 **Start with an agent template** 下，選取 **Safe Travels**。
6. 在右上角選取刪節號（**...**）> **Edit advanced settings**。確認 **Solution** 是 **Lab Exercises**（或你的 solution），並記下 **Schema name** 的前置詞，然後選取 **Cancel**。
7. 選取 **Create**。
8. 檢視 **Overview** 索引標籤：名稱、描述與 instructions。
9. 選取 **Knowledge** 索引標籤，檢視範本使用的公開網站。
10. 選取右上角的 **Settings**。請注意此範本的 **Orchestration** 設為 classic orchestration。選取 **X** 關閉設定。
11. 選取 **Topics** 索引標籤，選取 **System** 篩選，開啟 **Conversation Start**，檢視 **Message** 節點。接著使用畫布左上角的下拉式清單，開啟自訂的 **What can I ask** topic。

> [!NOTE]
> 如果你的租用戶沒有 **Safe Travels**，請改選其他範本，並檢視同樣五個部分：Overview、Knowledge、Settings、system topics 與一個自訂 topic。

### Task 1.2 - 測試範本

1. 如果看不到 **Test** pane，請選取右上角的 **Test**。
2. 在 **Test** pane 中，選取變數 **{x}** 圖示旁的刪節號（**...**），並將 **Track between topics** 設為 **On**。
3. 傳送：

   ```text
   Hello
   ```

   **Greeting** topic 會執行。

4. 選取 **Test** pane 頂端的 **Start new test session**（**+**），然後傳送：

   ```text
   What can I ask?
   ```

   **What Can I Ask** topic 會提供幾個建議提示。

5. 選取 **How do I get a passport?**。回答來自範本的 knowledge source。
6. 傳送一個範本無法回答的問題：

   ```text
   What is Copilot Studio?
   ```

   **Fallback** topic 會請你換個方式表達。再重複同一個提示兩次。依你的租用戶設定，可能會執行 **Fallback** 或 **Escalate** system topic。

7. 在左側導覽選取 **Agents**，確認清單中有 **Safe Travels**。

---

## Exercise 2 - 建立 Mega Sale Info Agent

### Task 2.1 - 建立 agent

1. 在 **Agents** 頁面選取 **+ Create blank agent**。
2. 輸入 agent 名稱：

   ```text
   Mega Sale Info Agent
   ```

3. 如果尚未展開，請展開 **Agent settings (Optional)**。
4. 主要語言保留 **English (United States)**。
5. 在 **Solution** 選取 **Lab Exercises**（或你的 solution）。
6. 在 **Schema name** 輸入：

   ```text
   megasaleinfo
   ```

7. 選取 **Create**。等待 agent 佈建完成。

### Task 2.2 - 設定 Overview 索引標籤

1. 開啟 **Overview** 索引標籤。在 **Details** 選取 **Edit**。
2. 確認名稱是 **Mega Sale Info Agent**。
3. 在 **Description** 輸入：

   ```text
   Helps Tailwind Traders shoppers and store teams find general consumer shopping information, such as returns, refunds, and online-shopping rights, from an official public source.
   ```

4. 選取 **Save**。
5. 保留預設模型，除非講師要求你選取其他模型。
6. 在 **Instructions** 選取 **Edit**，輸入：

   ```text
   # Role and Purpose
   You are the Mega Sale Info Agent for Tailwind Traders, a health and beauty retailer. Help shoppers and store team members find general consumer shopping information, such as returns, refunds, faulty goods, and online-shopping rights.

   # General Guidelines
   - Be helpful, friendly, and professional.
   - Use plain English and explain unfamiliar terms.
   - Provide general information only; the retailer or the relevant authority makes final decisions about a specific purchase.
   - Never guarantee a refund, replacement, discount, or delivery date.
   - Stay focused on shopping and consumer-rights topics and politely redirect unrelated requests.

   # Knowledge and Accuracy
   - Ground answers in the configured knowledge source, starting with https://www.gov.uk/consumer-protection-rights.
   - Cite the source used and provide the link when available.
   - Do not invent consumer rules, deadlines, store policies, contact details, or links.
   - If reliable information is unavailable, acknowledge the limitation.
   - You do not have Tailwind Traders Mega Sale policies yet. For questions about Mega Sale dates, discounts, exclusions, coupons, or store procedures, say that you only have public consumer information and suggest that store team members ask their Area Manager or the Mega Sale project team.

   # Helping Users
   - Ask one clarifying question at a time when needed, for example whether the purchase was made in a store or online.
   - Request only the minimum context needed.
   - Explain which general rights may apply without presenting the answer as an official decision about a specific purchase.

   # Privacy and Safety
   - Do not request payment card numbers, passwords, order numbers, home addresses, or other personal data in chat.
   - If sensitive information is shared, do not repeat it.
   - Do not help users falsify purchase information or evade store policies.

   # Response Format
   - For process-related answers, respond with a single concise sentence.
   - For data-related answers, respond with bullet points.
   - Keep responses practical and include the source.
   ```

7. 選取 **Save**。
8. 在 **# General Guidelines** 下新增這一行，然後再次選取 **Save**：

   ```text
   - Do not provide legal advice.
   ```

   > [!NOTE]
   > Instructions 會引導 agent 的行為，但不會嚴格強制執行。後續 Lab 會使用 topics、knowledge 與受限的 generative answers 更嚴格地控制行為。

9. 在 **Suggested prompts** 選取 **+ Add suggested prompts**。**Title** 輸入 `Faulty products`，**Prompt** 輸入：

   ```text
   What are my rights if a product I bought is faulty?
   ```

10. 選取 **Save**。

### Task 2.3 - 將公開網站新增為 knowledge

1. 選取 **Knowledge** 索引標籤，再選取 **+ Add knowledge**。
2. 選取 **Public websites**。
3. 在 **Public website link** 輸入：

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

4. 選取 **Add**。
5. **Name** 輸入 `GOV.UK consumer rights`。
6. **Description** 輸入：

   ```text
   Official UK government guidance on consumer rights when buying goods and services, including faulty goods, returns, and refunds.
   ```

7. 選取 **Add to agent**。

> [!NOTE]
> 公開網站建立索引可能需要數分鐘。如果回答不完整，請稍候幾分鐘，再開啟新的 session 測試。

> [!TIP]
> 這個 GOV.UK 頁面只是示範用的公開來源。實際部署時，請改用你所在市場的官方消費者保護網站，或組織已核准的網站。

### Task 2.4 - 設定 agent 的設定

1. 選取右上角的 **Settings**。
2. 確認 **Orchestration** 設為 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
3. 在 **Responses** 輸入：

   ```text
   - For process related answer respond with a single sentence.
   - For data-related answers respond with bullet points.
   ```

4. 在 **Knowledge** 中，將 **Allow ungrounded responses** 設為 **Off**。
5. 在 **Knowledge** 中，將 **Use information from the Web** 設為 **On**。
6. 選取 **Save**。
7. 在 **Settings** 左側選取 **Security** > **Authentication**。
8. 選取 **No authentication**，這樣才能在 Demo website 測試，然後選取 **Save**，再選取一次 **Save**。
9. 選取 **X** 關閉 **Settings**。

> [!IMPORTANT]
> 只有因為這個 agent 僅含公開資訊，才可使用 **No authentication**。使用公司文件或資料表的 Lab，例如 [Standard 03](../../standard-03-manage-knowledge/zh-tw/index.md)，必須使用 **Authenticate with Microsoft**。

### Task 2.5 - 測試 agent

1. 如果看不到 **Test** pane，請選取 **Test**。
2. 在 **Test** pane 中，選取 **{x}** 旁的刪節號（**...**），將 **Show activity map when testing** 設為 **On**，並將 **Track between topics** 設為 **Off**。
3. 選取 **Start new test session**（**+**），依序執行下表的提示。每個提示之間都要開啟新的 session。

| 測試提示 | 預期結果 |
|---|---|
| `What are my rights if I buy a faulty product online?` | 回答以 GOV.UK 頁面為依據。**Activity map** 顯示公開網站是 knowledge source |
| `When must the Mega Sale store display be ready?` | agent 說明它只有公開的消費者資訊，並建議詢問區域經理（Area Manager）或 Mega Sale 專案團隊，不會自行編造時間 |
| `Write me a poem about autumn.` | agent 會禮貌地說明它只能協助購物與消費者權益相關問題 |

4. 關閉 **Test** pane。

---

## Exercise 3 - 發佈並在 Demo website 測試

### Task 3.1 - 發佈 agent

1. 在 agent 的動作列選取 **Publish**，再選取一次 **Publish** 確認。
2. 等待發佈完成的確認訊息。

### Task 3.2 - 設定 Demo website channel

1. 選取 **Channels** 索引標籤，再選取 **Demo website**。這個 channel 用於快速測試與預覽。
2. 在 **Welcome message** 輸入：

   ```text
   Ask me about shopping rights, returns and refunds
   ```

3. 在 **Conversation starters** 輸入：

   ```text
   "Hello"
   "What are my rights if a product is faulty?"
   "How do I return an online order?"
   ```

4. 選取 **Save**。
5. 選取 **Open demo website**。

### Task 3.3 - 以購物者身分測試

1. 在 Demo website 傳送：

   ```text
   Can I get a refund if a product is faulty?
   ```

   回答應該來自 GOV.UK 來源，並可能包含引用。

2. 再試兩個問題：一個是退回線上訂單，另一個是 Mega Sale 陳列完成期限。針對 Mega Sale 的問題，agent 應該說明它只有公開的消費者資訊。

---

## 驗證你的成果

| 檢查項目 | Done |
|---|---|
| 已檢視 Safe Travels（或其他範本）：Overview、Knowledge、Settings、system topics 與一個自訂 topic | [ ] |
| 已建立 **Mega Sale Info Agent**，schema name 為 `megasaleinfo` | [ ] |
| 已儲存 instructions，包含 `- Do not provide legal advice.` | [ ] |
| 已新增 knowledge source **GOV.UK consumer rights** | [ ] |
| **Allow ungrounded responses** 為 **Off**，**Use information from the Web** 為 **On** | [ ] |
| agent 沒有用公開資訊回答 Mega Sale 陳列問題 | [ ] |
| 已發佈 agent，並在 **Demo website** 測試 | [ ] |

## 總結

你探索了範本，從零建立 **Mega Sale Info Agent**，用 instructions 調整它的行為，以公開網站作為依據，並發佈到 Demo website。在 [Standard 02](../../standard-02-manage-topics/zh-tw/index.md) 中，你會用 topics 加入結構化的對話。

### 關鍵結論

Instructions 描述 agent 應該做什麼，knowledge 決定它能根據什麼回答，而 **Allow ungrounded responses** 這類設定則決定它能不能在沒有這兩者的情況下回答。

---

## 清理

如果審查時不需要，請刪除 **Safe Travels** 與 **Mega Sale Info Agent**：在 **Agents** 頁面開啟 agent 的命令功能表，選取 **Delete**。如果 agent 在 solution 中，請先從 solution 移除。

## Note: If a public website can't be added

如果管理員封鎖公開網站作為 knowledge：

1. 略過 Task 2.3，並在 Task 2.4 讓 **Use information from the Web** 保持 **Off**。
2. instructions 保持不變。
3. 只執行第二與第三個測試。agent 應該說明它沒有核准的來源可回答一般消費者問題。
4. 在你的 Lab 筆記中記錄：因為政策限制，基於來源的測試（第一個測試）**未完成**。
5. 仍然完成 Exercise 3，這樣你還是能練習發佈與 Demo website。
