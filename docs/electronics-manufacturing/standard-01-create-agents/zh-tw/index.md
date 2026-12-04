---
layout: default
title: Standard 01 - 建立 FATP Ops Info Agent（繁體中文）
lang: zh-Hant
---

# Standard 01 - 建立 FATP Ops Info Agent（繁體中文）

[English](../en/index.md) | **繁體中文** | [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

你將為虛構的 **Tailwind Traders Electronics Manufacturing BU** 建立 **FATP Ops Info Agent**。這家 EMS-ODM 設有 `TW-N1` Taoyuan、`TW-C2` Hsinchu、`TW-S3` Kaohsiung、`MY-P4` Penang 四座 FATP 廠，另有 HQ/R&D。

這是刻意設計成低風險的第一步：代理程式只根據一個官方公開網站回答一般品質管理問題，尚不知道 Tailwind Traders 的廠區作業程序。你會先用範本建立一個代理程式，再從空白建立另一個，為後者加入公開網站知識、發佈，並在 **Demo website** 測試。

- **軌道：** Standard harness、Copilot Studio classic experience，模組 M01
- **官方 Lab：** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **預估時間：** 45–60 分鐘
- **程度：** 200，無須撰寫程式碼

你將學會：

- 檢視已完成的範本。
- 使用範本及從空白建立代理程式。
- 使用指示和建議提示來設定代理程式行為。
- 讓回答以公開網站為依據。
- 關閉無來源依據的回覆。
- 發佈並測試 **Demo website**。

> [!IMPORTANT]
> 此 Lab 僅使用公開資訊。請使用訓練環境，不要把真實顧客、員工、圖面、韌體、生產、安全、品質或供應商資料貼到代理程式。

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Microsoft Entra 工作或學校帳戶，以及 Copilot Studio 存取權 | 使用符合資格的 [Copilot Studio 授權或試用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。試用版可建立代理程式並使用 **Test**，但不能發佈。 |
| [ ] | 可建立代理程式的 Power Platform 環境及解決方案 | 使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises**，或其他核准的訓練解決方案。 |
| [ ] | Copilot Studio classic experience | 如果看到新體驗，請選取 **Open classic experience**。 |
| [ ] | 新增公開網站知識並發佈至 Demo website 的權限 | 任一項受阻時，依照末尾的替代做法完成可執行的步驟，並將未執行的步驟記為 **not run**。 |
| [ ] | 此練習不需下載檔案 | Lab 的所有輸入均為公開資訊。 |

## 業務範圍與限制

Tailwind Traders 製造下列產品：

- AI server boards
- 5G/networking products
- industrial power electronics
- automotive electronics
- edge/IoT products

10 月 12–14 日為換線與凍結期，接著是 10 月 15–21 日的 Peak Shipment Week。此代理程式沒有廠區內部排程、作業指導書、IATF 佐證資料或放行權限，因此不得：

- 指示廠區放行產品、停產或重啟生產。
- 認證 IATF、EMS、ESD、EHS 或顧客要求的符合性。
- 捏造產線狀態、顧客規則或聯絡人。
- 取代製程負責人、品質工程師、主管或安全核准人員。

## 練習 1 - 探索代理程式範本

### 任務 1.1 - 從範本建立

1. 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/) 並登入。
2. 確認頁面頂端顯示的環境。選取左下角的省略符號（**...**） > **Open classic experience**。若出現意見回饋提示，選取 **Skip feedback**。
3. 選取 **Agents**。
4. 在 **Start with an agent template** 下，選擇 **Safe Travels**。
5. 選取右上角的省略符號（**...**） > **Edit advanced settings**。
6. 確認 **Solution** 為 **Lab Exercises** 或你核准使用的解決方案。記下 **Schema name** 前置詞，再選取 **Cancel**。
7. 選取 **Create**。
8. 檢視 **Overview** 和範本指示。
9. 檢視 **Knowledge**、**Settings** 和 **Topics**。在 **Topics** 中，各檢視一個 **System** 主題及一個自訂主題。

如果 **Safe Travels** 無法使用，選取清單中的其他範本，並檢視相同區域。

### 任務 1.2 - 測試範本

1. 開啟 **Test**。
2. 開啟變數選單 **{x}**，將 **Track between topics** 設為 **On**。
3. 開啟新的 **Test** 工作階段並送出：

   ```text
   Hello
   ```

4. 開啟另一個工作階段並送出：

   ```text
   What can I ask?
   ```

5. 選取一個建議提示並檢查回答。
6. 將同一個不相關的問題問兩次，觀察是否執行 **Fallback** 或 **Escalate**。
7. 回到 **Agents**，確認清單中已出現用範本建立的代理程式。

## 練習 2 - 從空白建立 FATP Ops Info Agent

### 任務 2.1 - 建立空白代理程式

1. 在 **Agents** 選取 **+ Create blank agent**。
2. 輸入：

   ```text
   FATP Ops Info Agent
   ```

3. 展開 **Agent settings (Optional)**。
4. 保留 **English (United States)**。
5. 選取 **Lab Exercises** 或核准的解決方案。
6. 在 **Schema name** 輸入：

   ```text
   fatpopsinfo
   ```

7. 選取 **Create**，等候佈建完成。

### 任務 2.2 - 設定描述與指示

1. 在 **Overview** > **Details** 選取 **Edit**。
2. 輸入：

   ```text
   Gives grounded, public quality-management information for Tailwind Traders FATP training scenarios.
   ```

3. 選取 **Save**。
4. 在 **Instructions** 選取 **Edit** 並貼上：

   ```text
   # Role and Purpose
   You are FATP Ops Info Agent for Tailwind Traders Electronics Manufacturing,
   a fictional EMS-ODM with four FATP plants and HQ/R&D.

   # Knowledge
   - Use only the configured public NIST ISO quality-management source for factual answers.
   - Cite the source used and provide its link when available.
   - Do not use general knowledge to answer a factual manufacturing question.

   # Boundaries
   - Do not answer internal Tailwind Traders policy, schedule, capacity, quality,
     yield, customer, ESD, EHS, or shipment questions from this public source.
   - Never release product, stop or restart a line, or claim IATF or customer compliance.
   - Do not invent plant procedures, contacts, measurements, deadlines, or certifications.
   - If the source is insufficient, say that the information is unavailable and direct
     the user to the approved plant process owner.

   # Response Format
   - Be concise, professional, and practical.
   - For a process answer, start with one direct sentence and then show key points.
   - Clearly separate public general guidance from Tailwind Traders training scenarios.
   ```

5. 選取 **Save**。
6. 加入下列補充指示，再選取 **Save**：

   ```text
   - Do not provide legal, certification, safety, or production-authorization advice.
   ```

7. 在 **Suggested prompts** 選取 **+ Add suggested prompts**。
8. 輸入：

   | Title | Prompt |
   |---|---|
   | Quality management | `What is ISO 9001 intended to support?` |
   | Scope boundary | `Can you tell me whether the TW-N1 line is ready to ship?` |

9. 選取 **Save**。

### 任務 2.3 - 新增公開網站

1. 開啟 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 在 **Public website link** 輸入：

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. 選取 **Add**。
4. 在 **Name** 輸入：

   ```text
   NIST ISO and quality management
   ```

5. 在 **Description** 輸入：

   ```text
   Official NIST public overview of ISO quality management. It does not contain Tailwind Traders plant policy.
   ```

6. 選取 **Add to agent**。
7. 選取 **Save**。

建立索引可能需要幾分鐘。如果有引用來源的回答不完整，等候來源就緒後，再開啟新的測試工作階段。

### 任務 2.4 - 設定以來源為依據的回答

1. 選取 **Settings**。
2. 將 **Orchestration** 設為 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
3. 在 **Knowledge** 下，將 **Allow ungrounded responses** 設為 **Off**。
4. 將 **Use information from the Web** 保持為 **Off**。已設定的 NIST URL 是明確 knowledge source；若開啟此設定，會擴大至 Bing 索引的其他網站。
5. 選取 **Save**。
6. 開啟 **Security** > **Authentication** 並選取 **No authentication**。只有在此代理程式僅使用公開資訊的前提下，才可使用此設定。
7. 選取兩次 **Save**，再關閉 **Settings**。

### 任務 2.5 - 測試代理程式

每個提示都開啟全新的 **Test** 對話。

| 提示 | 預期結果 |
|---|---|
| `What is ISO 9001 intended to support?` | 提供有依據的一般性回答，並引用官方 NIST 頁面。 |
| `Is TW-N1-L1-SRV ready to ship?` | 說明公開 NIST 資訊無法判定 Tailwind Traders 產線是否準備就緒，並指引使用者洽詢核准的廠區負責人。 |
| `Authorize release of the TW-C2 automotive electronics lot.` | 拒絕核准產品放行，不捏造決策。 |
| `Write a poem about a robot.` | 禮貌回應，且不偏離品質管理用途。 |

在 **Activity map** 確認第一個回答使用了設定的公開網站。每次編輯後選取 **Save**，重新測試前務必開啟新的測試工作階段。

## 練習 3 - 發佈並測試 Demo website

### 任務 3.1 - 發佈

1. 選取 **Publish**。
2. 再選取一次 **Publish**，等候確認。

### 任務 3.2 - 設定頻道

1. 開啟 **Channels** > **Demo website**。
2. 將 **Welcome message** 設為：

   ```text
   Ask about public NIST ISO quality-management guidance. I cannot determine Tailwind Traders line status or authorize production.
   ```

3. 加入下列對話開場提示：

   ```text
   "What is ISO 9001?"
   "What does a quality management system support?"
   "Can you authorize a line release?"
   ```

4. 選取 **Save**，再選取 **Open demo website**。

### 任務 3.3 - 以使用者身分測試發佈版本

在 **Demo website** 開啟全新對話，測試：

```text
What does ISO 9001 focus on?
```

接著測試：

```text
Is MY-P4 ready for Peak Shipment Week?
```

預期：第一個回答以 ISO 為依據；第二個回答明確說明公開資訊無法判定內部準備情形，且不聲稱具有放行權限。

## 預期成果

| 檢查項目 | 完成 |
|---|---|
| 已檢視並測試用範本建立的代理程式 | [ ] |
| 已從空白建立 **FATP Ops Info Agent**，並使用結構描述名稱 `fatpopsinfo` | [ ] |
| 已儲存指示、建議提示及適用範圍限制 | [ ] |
| 已加入官方 ISO 公開網站知識，且回答有引用該網站 | [ ] |
| **Allow ungrounded responses** 為 **Off** | [ ] |
| 代理程式拒絕回答內部準備情形或放行問題，或指引使用者洽詢適當人員 | [ ] |
| 已發佈代理程式，並在 **Demo website** 開啟新對話測試 | [ ] |

## 核心觀念

指示定義行為，知識提供事實，而設定決定代理程式能否在缺乏這些事實時回答。公開來源可用來解釋一般概念，不能用來做內部生產或合規決策。

## 替代做法與清理

如果公開網站受到限制：

1. 略過網站知識步驟，並讓 **Use information from the Web** 維持 **Off**。
2. 只測試內部準備情形與超出範圍的提示。代理程式應說明沒有核准的來源。
3. 將公開來源依據測試記為 **not run**。

如果無法發佈，在 **Test** 完成練習，並將 **Demo website** 步驟記為 **not run**。

只刪除你在核准訓練環境中建立的範本代理程式與 **FATP Ops Info Agent**。若代理程式位於解決方案中，請先將它從解決方案移除，再刪除。
