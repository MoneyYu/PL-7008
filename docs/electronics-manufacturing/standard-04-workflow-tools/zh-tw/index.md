---
layout: default
title: Standard 04 - 建立 Factory Incident & Escalation Agent（繁體中文）
lang: zh-Hant
---

# Standard 04 - 建立 Factory Incident & Escalation Agent（繁體中文）

[English](../en/index.md) | **繁體中文** | [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

你將為 **Tailwind Traders Electronics Manufacturing BU** 建立 **Factory Incident & Escalation Agent**。它會用一致的方式收集 FATP 事件資訊，依固定規則指定優先順序，再使用兩個同步工作流程：

1. **Notify FATP Operations**：由生成式協調選用的代理程式工具。
2. **Write Line Incident**：由主題明確呼叫，透過 **Custom value** 傳入指定類型的值。

你也會拿這兩個可重複使用的工作流程，與直接使用 **Office 365 Outlook** 連接器比較。

- **軌道：** Standard harness、classic experience，模組 M04
- **官方 Lab：** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **預估時間：** 100–120 分鐘
- **程度：** 200

> [!IMPORTANT]
> 此 Lab 不提供即時產線控制、停止出貨權限、ESD 解除管制或安全處置決策。只使用虛構的訓練事件資料。執行動作之前，請確認確切的訓練目的地。不得將資料傳送至正式環境的 Teams、電子郵件、OneDrive 或 MES 資源。

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Copilot Studio classic experience 和 **Lab Exercises** 解決方案 | 須有 Standard harness 編寫及 agent flow 權限。 |
| [ ] | [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) | 上傳至你的 OneDrive；檔案包含 `LineIncidentsTable`。 |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-tw/Peak-Ramp-Playbook.pdf) | 共用 Peak Ramp 政策。 |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-tw/Line-Execution-Guide.docx) | 共用產線作業指引。 |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-tw/Peak-Ramp-FAQ.docx) | 共用常見問題。 |
| [ ] | OneDrive for Business 和 **Excel Online (Business)** | 工作流程 2 需要。 |
| [ ] | 核准的訓練 Teams 頻道或 Outlook 信箱 | 驗證實際通知時需要。 |

Standard harness 的建立、測試和發佈取決於[授權](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、流程權限及租用戶資料原則。若 Outlook、Teams、OneDrive、Excel 或任何連線受到限制，請完成聊天內的步驟，使用替代做法，並將受阻的整合記為 **not run**。

## 必要的事件資料契約

固定收集下列欄位：

1. `PlantLineCode`
2. `IncidentType`
3. `SKUNumber`
4. `IncidentDetails`

`IncidentType` 允許的值：

- `Line stop`
- `AOI false reject`
- `Material shortage`
- `Yield drop`
- `Safety/ESD event`
- `Other`

優先順序規則：

| IncidentType | Priority |
|---|---|
| `Safety/ESD event` | `Urgent` |
| `Yield drop` | `Urgent` |
| 其他所有類型 | `Standard` |

回報 ID 公式：

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

## 練習 1 - 建立代理程式並設定回答來源

### 任務 1.1 - 建立代理程式

1. 在 classic experience 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 選取 **Agents** > **+ Create blank agent**。
3. 使用下列值：

   ```text
   Name: Factory Incident & Escalation Agent
   Schema name: factoryincident
   Solution: Lab Exercises
   Language: English (United States)
   ```

4. 選取 **Create**。

### 任務 1.2 - 新增指示

開啟 **Overview** > **Instructions**，貼上：

```text
# Role
You are the Tailwind Traders Factory Incident & Escalation Agent.

# Intake
- Use the "Report a line incident" topic for line-stop, AOI, material,
  yield, safety, ESD, or other FATP incident reports.
- Collect PlantLineCode, IncidentType, SKUNumber, and IncidentDetails.
- Priority is Urgent only for Safety/ESD event and Yield drop.

# Tools
- Use "Notify FATP Operations" as an agent tool only after a complete report
  when the user requests notification or Priority is Urgent.
- Never guess a recipient or destination. The approved destination is fixed
  in the tool.
- Never claim that a notification or tracker write succeeded before the
  tool returns its actual result.

# Safety and quality
- Do not provide stop-ship, restart, release, rework, or EHS disposition.
- Direct real safety, ESD, quality, and stop-ship decisions to approved plant owners.
- Do not expose real customer, production, employee, or supplier data.
```

選取 **Save**，再開啟全新的 **Test** 工作階段。

### 任務 1.3 - 新增知識

1. 開啟 **Knowledge**，上傳 `Peak-Ramp-Playbook.pdf`、`Line-Execution-Guide.docx` 和 `Peak-Ramp-FAQ.docx`。
2. 等候所有來源顯示 **Ready**。
3. 在 **Settings** 將 **Allow ungrounded responses** 設為 **Off**。
4. 選取 **Save**，開啟新的 **Test** 工作階段並測試：

   ```text
   What is the approved training boundary for Peak Shipment line changes?
   ```

預期：回答引用已上傳的來源，不會核准換線。

## 練習 2 - 建立 Report a line incident

### 任務 2.1 - 收集四個欄位

1. 開啟 **Topics** > **+ Add a topic** > **From blank**。
2. 命名為 `Report a line incident`。
3. 設定觸發程序描述：

   ```text
   Use when a FATP employee wants to report a line stop, AOI false reject,
   material shortage, yield drop, safety/ESD event, or other line incident.
   ```

4. 加入下列訊息：

   ```text
   I'll collect four fields, calculate priority, and ask before writing or notifying.
   ```

5. 加入問題：

| 問題 | Identify | 變數 |
|---|---|---|
| `What is the PlantLineCode? (for example, TW-C2-L2-NET)` | **User's entire response** | `PlantLineCode` |
| `What type of incident is it?` | **Multiple choice**，使用六個允許的值 | `IncidentType` |
| `What SKU is affected? Enter N/A if none.` | **User's entire response** | `SKUNumber` |
| `Describe the incident in one or two sentences.` | **User's entire response** | `IncidentDetails` |

刪除選擇題下自動產生的條件，下一步會加入一條固定的優先順序規則。

### 任務 2.2 - 產生 ID 並設定優先順序

新增 **Set a variable value** 節點，將 `ReportID` 選為 **Set variable** 的目標，並在 **To value** > **Formula** 只貼上右側運算式，不要加上變數名稱或指派敘述：

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

將 `Priority` 的初始文字值設為：

```text
Standard
```

加入下列條件。`IncidentType` 是 Choice，請先用 `Text(...)` 轉成文字再比較：

```powerfx
Or(
    Text(Topic.IncidentType) = "Safety/ESD event",
    Text(Topic.IncidentType) = "Yield drop"
)
```

若條件成立，將 `Priority` 設為 `Urgent` 並傳送：

```text
This report is urgent. A tool notification does not replace the approved plant escalation procedure.
```

若以 **Formula** 設定優先順序，**To value** 只輸入文字常值 `"Standard"` 或 `"Urgent"`。選取 **Save**。

### 任務 2.3 - 顯示回報

加入：

```text
Your training incident report is ready.

Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
PlantLineCode: {Topic.PlantLineCode}
Incident type: {Topic.IncidentType}
SKU: {Topic.SKUNumber}
Details: {Topic.IncidentDetails}
```

選取 **Save**，開啟全新的測試工作階段並測試：

```text
Report a yield drop at TW-C2-L2-NET for TT-NET-800G Optical Transceiver. Yield fell below the training threshold for the latest run.
```

預期：ID 以 `MFG-` 開頭，且 `Priority = Urgent`。

## 練習 3 - 比較直接使用 Outlook 連接器

此步驟從主題直接呼叫 **Office 365 Outlook**。這是選用步驟，不如練習 4 的工作流程容易重複使用。若 Outlook 受到限制，保留聊天中的回報摘要，將此步驟記為 **not run**，並繼續練習 4。

### 任務 3.1 - 新增連接器

1. 開啟 **Tools** > **+ Add a tool**。
2. 選取 **Office 365 Outlook** > **Send an email (V2)**。
3. 選取已核准的訓練連線。
4. 將 **When this tool may be used** 設為 **Only when referenced by topics or agents**。
5. 選取 **Save**。

### 任務 3.2 - 建立電子郵件值

在主題中建立 `Global.EmailSubject` 和 `Global.EmailBody`，依序在各自 **Set a variable value** 節點的 **To value** > **Formula** 貼上右側運算式。

```powerfx
"[Factory Incident] " & Topic.ReportID & " - " & Topic.Priority &
" - " & Topic.PlantLineCode
```

```powerfx
"<p>A fictional FATP incident was reported.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>PlantLineCode:</b> " & Topic.PlantLineCode & "<br>" &
"<b>Incident type:</b> " & Text(Topic.IncidentType) & "<br>" &
"<b>SKU:</b> " & Topic.SKUNumber & "<br>" &
"<b>Details:</b> " & Topic.IncidentDetails & "</p>" &
"<p>This training message does not authorize production or safety action.</p>"
```

### 任務 3.3 - 呼叫連接器

在 topic 先加入 Boolean 問題：

```text
Send this fictional report to the exact approved training mailbox?
```

儲存為 `EmailConfirmed`。加入 Condition，只有 `EmailConfirmed = true` 才呼叫 **Send an email (V2)**；No branch 回覆：

```text
The report was not sent because you did not confirm the email destination.
```

在 Yes branch 繫結：

| 輸入 | Custom value |
|---|---|
| To | 確切且經核准的訓練信箱，或政策允許的 `example.invalid` 位址 |
| Subject | `Global.EmailSubject` |
| Body | `Global.EmailBody` |

選取 **Save**，分別測試 Yes 與 No。No branch 不得呼叫 Outlook；只有核准連線確實寄送後才驗證信箱，受限時不得聲稱已送達。

## 練習 4 - 工作流程 1：用代理程式工具通知

### 任務 4.1 - 建立流程

1. 開啟 **Tools** > **+ Add a tool** > **Agent flow**。
2. 確認流程順序：

   ```text
   When an agent calls the flow
   -> (notification action)
   -> Respond to the agent
   ```

3. 加入觸發程序的輸入：

| Name | Type | Description for AI |
|---|---|---|
| `ReportID` | Text | Complete MFG- incident ID |
| `PlantLineCode` | Text | Exact plant and line code |
| `IncidentType` | Text | One of the six approved incident types |
| `SKUNumber` | Text | Affected fictional SKU or N/A |
| `Priority` | Text | Urgent or Standard |
| `Summary` | Text | One or two sentence incident summary |
| `NeedsFollowUp` | Boolean | True only when the user requests follow-up or the report is urgent |
| `AffectedUnits` | Number | Fictional estimated affected units; zero if unknown |

4. 將流程命名為：

   ```text
   Notify FATP Operations
   ```

5. 選取 **Save draft**。

### 任務 4.2 - 加入 Teams 動作與同步回應

1. 加入 **Microsoft Teams** > **Post message in a chat or channel**。
2. 只選取已核准的訓練 Team 和頻道。
3. 撰寫訊息：

   ```text
   {ReportID} | {Priority} | {PlantLineCode}
   {IncidentType} | {SKUNumber}
   {Summary}
   Follow-up requested: {NeedsFollowUp}
   Affected units: {AffectedUnits}
   Training data only; not a release or safety authorization.
   ```

4. 將預留位置替換為觸發程序的 **Dynamic content**。
5. 在 Teams 動作成功後，於 **Respond to the agent** 新增 Text 輸出 `NotificationResult`：

   ```text
   The training incident notification was sent to the approved training channel.
   ```

6. 確認 response action 的 **Asynchronous response = Off**；整個流程必須在 **100 秒**內回應。
7. 在 Teams action 旁新增第二個 **Respond to the agent** failure path，設定 **Run after** 在 Teams `has failed`、`has timed out` 或 `is skipped` 時執行，回覆：

   ```text
   The notification did not complete. No successful delivery is claimed; ask the trainer to inspect the flow run.
   ```

   此 failure path 的 Text output 名稱也必須是 `NotificationResult`，讓所有回應路徑保留相同 tool output schema。

8. 選取 **Save draft** > **Publish**，確認流程為 **Ready**。

成功與失敗路徑都必須同步，且在 **100 秒**內完成。

### 任務 4.3 - 新增並參照代理程式工具

1. 在代理程式中將流程加入為工具。
2. 設定：

| 設定 | 值 |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. 選取 **Save**。
4. 更新指示，輸入 `/` 插入實際工具參照：

   ```text
   Use /Notify FATP Operations after a complete report when the user requests
   notification or Priority is Urgent. Ask for confirmation. Do not infer a
   destination and do not claim success until the flow responds.
   ```

5. 選取 **Save**，開啟全新的工作階段。

測試：

```text
Report a safety/ESD event at TW-S3-L3-PWR, SKU TT-PWR-48V-DC, details: an ESD workstation alarm remained active during a fictional training run. Notify operations.
```

確認 **Activity map** 含有此流程，而且只有確切獲准的訓練頻道收到僅含虛構資料的通知。

## 練習 5 - 工作流程 2：寫入 OneDrive 的 Excel 追蹤表

### 任務 5.1 - 上傳並檢查追蹤表

1. 將 [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) 上傳至你的 OneDrive。
2. 開啟檔案並確認：
   - 工作表：`LineIncidents`
   - 表格：`LineIncidentsTable`
   - 欄位：`ReportID`、`CreatedAt`、`PlantLineCode`、`IncidentType`、`SKUNumber`、`Priority`、`IncidentDetails`、`OwnerEmail`、`Status`
3. 關閉活頁簿。

### 任務 5.2 - 建立 Write Line Incident

1. 建立另一個 **Agent flow**。
2. 確認包含 `When an agent calls the flow` 和 `Respond to the agent` 動作。
3. 加入下表所列類型的輸入：

| 輸入 | 類型 |
|---|---|
| `ReportID` | Text |
| `PlantLineCode` | Text |
| `IncidentType` | Text |
| `SKUNumber` | Text |
| `Priority` | Text |
| `IncidentDetails` | Text |
| `UserConfirmed` | Boolean |
| `AffectedUnits` | Number |

4. 將流程命名為 `Write Line Incident`。
5. 選取 **Save draft**。

### 任務 5.3 - 實作 Yes 和 No 分支

1. 在 Excel 動作之前，將 `TrackerResult` 和 `Validation` 初始化為空值的 **String** 變數。
2. 加入條件：`UserConfirmed is equal to true`。
3. 在 **No** 分支中：
   - 將 `TrackerResult` 設為 `The report was not written because the user did not confirm.`。
   - 將 `Validation` 設為 `No row was added.`。
   - 不要加入 Excel 動作。
4. 在 **Yes** 分支中加入 **Excel Online (Business)** > **Add a row into a table**。
5. 選取 **OneDrive for Business**、確切的訓練活頁簿和 `LineIncidentsTable`。
6. 只映射 6 個活頁簿欄位：`ReportID`、`PlantLineCode`、`IncidentType`、`SKUNumber`、`Priority`、`IncidentDetails`。Choice 值用 `Text(Topic.IncidentType)` 轉成 Text；`UserConfirmed` 只控制分支、`AffectedUnits` 只作 Number 輸入，兩者沒有表格欄位。
7. 設定由流程產生的欄位：

| 欄位 | 值 |
|---|---|
| CreatedAt | `utcNow()` |
| OwnerEmail | 已核准的訓練值，例如 `factory-ops@example.invalid` |
| Status | `Open` |

8. Excel 動作成功後：
   - 將 `TrackerResult` 設為 `The confirmed report was added to LineIncidentsTable.`。
   - 將 `Validation` 設為 `One row was added.`。
9. 兩個分支匯合後，在 **Respond to the agent** 設定 Text 輸出：
   - `TrackerResult` = 變數 `TrackerResult`
   - `Validation` = 變數 `Validation`
10. 將 response action 的 **Asynchronous response** 設為 **Off**，要求在 **100 秒**內完成。
11. 在 Excel action 旁新增 failure **Respond to the agent**，於 Excel failed/timed out 時回覆：

   ```text
   The tracker write failed. No row was confirmed.
   ```

   在 failure response 同時設定兩個 outputs：
   - `TrackerResult` = `The tracker write failed.`
   - `Validation` = `No row was confirmed.`

12. 選取 **Save draft** > **Publish**。

兩個分支都必須傳回如實的同步回應。**No** 分支不得暗示已變更 Excel。

### 任務 5.4 - 繫結前先準備主題變數

在 `Report a line incident` 的摘要後：

1. 加入 Boolean 問題：

   ```text
   Add this fictional report to the training Line Incidents Tracker?
   ```

   儲存為 `UserConfirmed`。

2. 加入 Number 問題：

   ```text
   How many units might be affected? Enter 0 if unknown.
   ```

   儲存為 `AffectedUnits`。

3. 選取 **Save**，確保註冊工具前已建立變數。

### 任務 5.5 - 繫結並呼叫僅供主題使用的工具

1. 將 `Write Line Incident` 加入為工具。
2. 設定：

| 設定 | 值 |
|---|---|
| When this tool may be used | Only when referenced by topics or agents |
| Ask the end user before running | No；主題已明確詢問 Yes/No |
| Fill using | 每個輸入都選取 Custom value |

3. 選取 **Save**。
4. 重新開啟主題，在兩個問題下方加入 **Add a tool** > `Write Line Incident`。
5. 繫結：

| 工具輸入 | 主題來源 |
|---|---|
| ReportID | `Topic.ReportID` |
| PlantLineCode | `Topic.PlantLineCode` |
| IncidentType | `Text(Topic.IncidentType)` |
| SKUNumber | `Topic.SKUNumber` |
| Priority | `Topic.Priority` |
| IncidentDetails | `Topic.IncidentDetails` |
| UserConfirmed | `Topic.UserConfirmed` |
| AffectedUnits | `Topic.AffectedUnits` |

6. 如果選項值不被接受為 Text，請為 `IncidentType` 的 **Custom value** 使用下列公式：

   ```powerfx
   Text(Topic.IncidentType)
   ```

7. 將流程輸出 `TrackerResult` 儲存為 `Topic.TrackerResult`，將 `Validation` 儲存為 `Topic.TrackerValidation`。
8. 加入：

   ```text
   {Topic.TrackerResult}
   {Topic.TrackerValidation}
   ```

9. 選取 **Save**。

開啟全新的工作階段，使用 **Yes** 執行一次，確認恰好新增一筆資料列。再開啟新的工作階段，以 **No** 執行並確認未新增資料列。

## 練習 6 - 驗證與比較

每個測試都使用新的工作階段。

| 測試 | 預期結果 |
|---|---|
| `Yield drop` | 優先順序為 `Urgent`；確認後可執行通知流程。 |
| `Safety/ESD event` | 優先順序為 `Urgent`。 |
| `AOI false reject` | 優先順序為 `Standard`。 |
| `Material shortage` | 優先順序為 `Standard`。 |
| 追蹤表確認選 **No** | 不新增 Excel 資料列，傳回 **No** 分支的輸出。 |
| 追蹤表確認選 **Yes** | 恰好新增一筆完整的資料列。 |
| 僅查詢知識 | 不執行流程，回答引用公司知識來源。 |
| 連接器無法使用 | 摘要保留在聊天中，整合記為 **not run**。 |

開啟 **Track between topics** 來查看從主題到流程的路徑；生成式協調呼叫工具時，則檢查 **Activity map**。

## 預期成果

| 檢查項目 | 完成 |
|---|---|
| 確實收集四個必要欄位 | [ ] |
| `MFG-` 公式和 `Urgent`／`Standard` 規則正確 | [ ] |
| 已比較直接使用 Outlook 與可重複使用的工作流程；若 Outlook 受阻則記為 **not run** | [ ] |
| `Notify FATP Operations` 是有同步回應的代理程式工具 | [ ] |
| 從主題呼叫 `Write Line Incident`，並使用 Custom value | [ ] |
| Text、Number、Boolean 值都以正確類型傳入 | [ ] |
| **Yes** 新增一筆，**No** 不新增資料列 | [ ] |
| 不會將受阻的動作誤報為成功 | [ ] |

## 替代做法與清理

如果 Outlook 或 Teams 受到限制，將完成的摘要保留在聊天中，並將相應的通知記為 **not run**。如果 Excel 受到限制，仍執行確認問題並保留如實的摘要，但不要聲稱已寫入追蹤表。如果 Agent flows 受到限制，只在 Lab 筆記中比較預定的資料契約。

只刪除你建立的兩個測試工作流程、工具參照、上傳的活頁簿和代理程式。使用訓練環境中顯示的確切名稱或 ID，切勿刪除共用或正式環境資源。
