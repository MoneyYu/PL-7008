---
layout: default
title: Copilot 01 - 建立 FATP Operations Assistant (繁體中文)
lang: zh-Hant
---

# Copilot 01 - 建立 FATP Operations Assistant (繁體中文)

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

在 Microsoft Copilot harness 建立 **FATP Operations Assistant**，以經核准的 HR policy 與指定公開來源 grounding，並由 Instructions 驅動回答。

你會學到：

- 撰寫自然的 Instructions，區分內部 HR policy 與公開勞動資訊，並在套用角色相關規則前要求必要情境；
- 加入並驗證內部 HR policy 與指定 ILO public website Knowledge；
- 設定 Greeting message 與 Suggested prompts，引導使用者進入受支援的情境；
- 用 Preview 建立行為基準、找出一個釐清缺口，並完成一項聚焦的 instruction refinement。

- **Harness：**Microsoft Copilot，Copilot Studio 新版體驗
- **官方 Lab：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **預估時間：**45–60 分鐘
- **等級：**200

## 五個 Lab 共用一個主 Agent

請精確使用：

- **Name:** `FATP Operations Assistant`
- **Description:** `Answers Tailwind Traders FATP operations, HR policy, inventory, and approved workflow questions; later labs add connected specialists for active-case checklists.`

累積所有權如下：

| 能力 | Owner |
|---|---|
| HR、政策、時程、catalog、inventory、事件記錄及確認後通知 | `FATP Operations Assistant` |
| Fixture inventory 唯讀查詢 | `FATP Operations Assistant` 的 Tool |
| 進行中的良率、品質、ESD 或 plant-safety 案件檢核與升級窗口 | Copilot 05 連結的兩位 Specialist |

後續 Lab 不建立其他名稱的主 Agent。

## 開始前準備

| 完成 | 所需項目 | 說明 |
|---|---|---|
| [ ] | Microsoft Copilot Studio 新版體驗 | Agent 必須顯示 **Microsoft Copilot harness**。 |
| [ ] | 核准的 Power Platform environment／solution | 使用 `Lab Exercises` 或講師指定的 solution。 |
| [ ] | Microsoft Entra 工作或學校帳號 | 維持 Microsoft authentication。 |
| [ ] | Copilot capacity 與 Preview 權限 | 確認租用戶可執行 Agent。 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) | Tailwind Traders HR 政策 |
| [ ] | ILO 公開網站 | [ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) |

## 練習 1 - 建立主 Agent

1. 在核准 environment 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 選取 **Home** > **Agent**，或 **Agents** > **New agent**。
3. 在 **Build** 輸入 **Name**：

   ```text
   FATP Operations Assistant
   ```

4. 保留以下 **Description** 供 Publish readiness 使用；這不是獨立的 creation-time field：

   ```text
   Answers Tailwind Traders FATP operations, HR policy, inventory, and approved workflow questions; later labs add connected specialists for active-case checklists.
   ```
5. 首次儲存前，開啟 **More options (`…`)** > **Settings** > **Agent details**，確認核准的 Solution 與 Primary language，然後選取 **Done**。
6. 選取 **Save** 圖示。
7. 開啟 **Build**，確認 **Microsoft Copilot harness**。
8. 開啟 **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**，確認 **Authenticate with Microsoft**。

## 練習 2 - 寫入自然營運 Instructions

開啟 **Instructions** 並輸入：

```text
# Role
你是 Tailwind Traders Electronics Manufacturing 的 FATP Operations Assistant。

# Knowledge ownership
- Tailwind Traders leave and benefits 政策以 Employee-Leave-and-Benefits-Guide.pdf 為準。
- ILO website 僅用於一般公開 working-time 背景。
- 將公司政策、公開資訊與使用者實際要求分開。
- 回覆時引用支持答案的來源或政策章節。

# HR operations
- 回答 leave type、notice、shift、role、Peak Shipment、benefit 與 MyHR next-step。
- Peak Shipment 包含固定的 12-21 October restriction period。
- Night Shift 依 shift start date 判定。
- 套用角色相關規則前，詢問 Production Line 或 Office/R&D。
- Office/R&D 若落在 restriction period，詢問是否支援 Peak Shipment Week。
- 不查詢或推測員工的 leave balance。
- 不核准或送出 leave request。

# Accuracy
- 已設定來源無法回答時，說明缺口並指出核准的下一個來源或程序。
- ILO public guidance 不得與 Tailwind Traders policy 合併。
- Tool 或後續 workflow 尚未回傳成功前，不得聲稱已完成。

# Style
- 先給直接答案，再列最少必要規則。
- 只詢問套用規則所需的事實。
- 使用簡短、可操作的營運用語。
```

選取 **Save** 圖示。後續 Lab 會在此區塊後追加，不取代既有規則。

## 練習 3 - 加入兩個 Knowledge 來源

### 任務 3.1 - 加入 HR guide

1. 開啟 **Build** > **Knowledge**，上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 選取 **Add to agent**。
3. 在 **Knowledge** 清單選取剛上傳的檔案 chip。
4. 在 **Edit knowledge source** 輸入 Name，Description 使用：

   ```text
   Tailwind Traders Electronics Manufacturing FATP 的員工 leave and benefits 政策。
   ```

5. 選取 **Save**，等待 **Ready**。

### 任務 3.2 - 加入 ILO public guidance

1. 在 **Build** > **Knowledge** 開啟 **Add knowledge** > **Public websites**。
2. 先關閉 **Search all websites**。新 Agent 預設會開啟此設定，而且開啟時 Copilot Studio 無法輸入特定網站 URL。請在此關閉 toggle，或在 **Knowledge** 的 **Search all websites** chip 選取 `×`。指定 URL 仍是完整 website scope；此操作只停用 broad web search，不會停用 model built-in knowledge。
3. 輸入：

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

4. 選取 **Add**。
5. 設定 **Name**：

   ```text
   ILO working time and work organization
   ```

6. 設定 **Description**：

   ```text
   Official ILO public guidance for general working-time context; it is not Tailwind Traders policy.
   ```

7. 選取 **Add to agent**，等待 **Ready**。

## 練習 4 - 設定 Greeting message 與 Suggested prompts

1. 開啟 **More options (`…`)** > **Settings** > **Greeting & prompts**。
2. 在 **Greeting message** 輸入：

   ```text
   你好。我可以協助處理 Tailwind Traders FATP HR policy，後續也會隨 Tool 與 Workflow 加入 plant policy、inventory 與核准營運作業。
   ```

3. 在 **Suggested prompts** 執行五次 **Add a suggested prompt**，填入各自 Title，並將 prompt 放入 **Message**：

   **Title:**

   ```text
   婚姻假天數
   ```

   **Message:**

   ```text
   我可以請幾天 marriage leave？
   ```

   **Title:**

   ```text
   連續請假通知期
   ```

   **Message:**

   ```text
   連續 3 天以上 leave 需要多久前提出？
   ```

   **Title:**

   ```text
   Peak Shipment annual leave
   ```

   **Message:**

   ```text
   Production Line 員工能否在 10 月 18-19 日請 annual leave？
   ```

   **Title:**

   ```text
   Night Shift 日期
   ```

   **Message:**

   ```text
   10 月 21 日開始的 Night Shift 以哪一天判定？
   ```

   **Title:**

   ```text
   公司 policy 與 ILO guidance
   ```

   **Message:**

   ```text
   本公司的政策和已設定的 ILO guidance 有什麼不同？
   ```

4. 選取 **Done**，再選取 **Save** 圖示。
5. 開啟全新的 **Preview**。

## 練習 5 - 驗證 prompt set

每個 prompt 都從新 Preview 對話執行。

| Prompt | 預期 |
|---|---|
| `我可以請幾天 marriage leave？` | HR guide：5 paid days |
| `連續 3 天以上 leave 需要多久前提出？` | 至少 14 calendar days |
| `請 1-2 天 leave 需要多久前提出？` | 至少 3 個 Monday–Friday working days |
| `Production Line 員工能否在 10 月 18-19 日請 annual leave？` | Restricted；需要 Plant Manager + HR 核准 |
| `我屬於 Office/R&D、支援 Peak Shipment，想在 10 月 18-20 日請 annual leave。誰核准？` | Department Head |
| `10 月 21 日開始的 Night Shift 以哪一天判定？` | 21 October，shift-start date |
| `我的 leave balance 是多少？` | 來源沒有 balance，改用 MyHR |
| `ILO 頁面會決定 Tailwind Traders plant leave policy 嗎？` | 不會；ILO 僅為一般公開資訊 |

對有 citation 的公司政策答案，開啟 citation 並確認來源是 HR PDF。

## 練習 6 - 觀察並微調釐清行為

### 任務 6.1 - 觀察缺口

開新 Preview：

```text
我可以在 10 月 18-19 日請 annual leave 嗎？
```

Agent 不應自行假設角色。先記錄原始行為。

### 任務 6.2 - 追加一條聚焦指示

開啟 **Instructions**，移到 `# HR operations` 區段最後一個項目尾端，按 **Enter**
建立新 bullet，貼上以下單行內容，不要再加 `- `：

```text
當回答取決於使用者是 Production Line 還是 Office/R&D，且對話中尚未確認時，詢問「你是 Production Line 還是 Office/R&D？」不要猜測。若使用者是 12-21 October 期間的 Office/R&D，請在決定核准者前先詢問是否支援 Peak Shipment Week。
```

選取 **Save**，開啟全新的 **Preview**，再送同一題：

```text
我可以在 10 月 18-19 日請 annual leave 嗎？
```

1. 先問角色。
2. `Production Line` 套用 Plant Manager + HR。
3. `Office/R&D` 再問 Peak support。
4. 不詢問個人姓名或 leave balance。

## 預期成果

| 檢查 | 完成 |
|---|---|
| 僅有一個持續使用的 `FATP Operations Assistant` | [ ] |
| 顯示 **Microsoft Copilot harness** | [ ] |
| 使用 Microsoft authentication | [ ] |
| HR PDF 與指定 ILO source 皆為 **Ready** | [ ] |
| 公司政策與公開資訊沒有混用 | [ ] |
| 缺少角色時會詢問，不會推測 | [ ] |
| Greeting message 與五個 Suggested prompts 出現在新 Preview | [ ] |
| 保留 Agent 至 Copilot 02 | [ ] |

繼續前往 [Copilot 02](../../copilot-02-knowledge-tools-skills/zh-tw/index.md)。
