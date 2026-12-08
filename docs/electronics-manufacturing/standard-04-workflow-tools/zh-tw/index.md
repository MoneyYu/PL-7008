---
layout: default
title: Standard 04 - 加入 FATP Incident Tools 與 Workflows（繁體中文）
lang: zh-Hant
---

# Standard 04 - 加入 FATP Incident Tools 與 Workflows（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Electronics Manufacturing Labs](../../zh-tw/index.md) · [語言選擇](../index.md)

## 關於此 Lab

繼續擴充 **FATP Operations Agent**。建立 `Report a line incident` topic、重用 Standard 02 的 exact `PlantLineCode` entity、比較 direct Outlook connector 與可重用 Agent flow，最後將確認後的資料列加入 1,500 列 Excel incident tracker。

- **軌道：** Standard harness、classic experience，模組 M04
- **官方 Lab：** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **預估時間：** 110–130 分鐘
- **程度：** 200

你將建立：

1. **Report a line incident**：以獨立 `Topic.*` values 收集事件。
2. **Direct Office 365 Outlook**：直接、低重用性的比較路徑。
3. **Notify FATP Operations**：由 Agent 選用，並在 Teams connector 前驗證 contract。
4. **Write Line Incident**：Topic-only flow，經確認後寫入 OneDrive Excel。

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Standard 01–03 已完成 | 保留 `FATP Operations Agent`、schema `fatpops`、sources、entities、topics 與 flows。 |
| [ ] | Exact `PlantLineCode` entity | 重用 Standard 02 的 20-value closed list；不要重建。 |
| [ ] | [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) | `LineIncidentsTable` 已含 1,500 個 existing rows |
| [ ] | OneDrive for Business | Excel Online connector 必需 |
| [ ] | Agent flow 權限 | 兩個 synchronous flows 必需 |
| [ ] | 核准的 Outlook 與 Teams destinations | 只選擇你獲准使用的精確 destination |

## Ownership 與 Confirmation

主 Agent 負責：

- incident rules 與 intake；
- 將 event 寫入 `LineIncidentsTable`；
- 經確認的 outbound notifications；
- 如實回報 connector result。

Specialists 在 Standard 05 才加入，且只負責 active-case checklists 與 escalation contacts。不要把 specialist address 自動設成本 Lab Outlook 或 Teams 的 destination。

每次 external write 都必須在 action 前取得明確 confirmation。

## Incident contract

| Field | Contract |
|---|---|
| `PlantLineCode` | `PlantLineCode` entity 的 20 個 exact values |
| `IncidentType` | 下方六個值之一 |
| `SKUNumber` | Affected SKU，或 `N/A` |
| `IncidentDetails` | 一至兩句簡潔描述 |
| `Priority` | `Urgent` 或 `Standard` |
| `ReportID` | `MFG-` 前綴加 timestamp |

Allowed incident types：

- `Line stop`
- `AOI false reject`
- `Material shortage`
- `Yield drop`
- `Safety/ESD event`
- `Other`

只有 `Yield drop` 或 `Safety/ESD event` 為 `Urgent`，其他都是 `Standard`。

## 練習 1 - 更新主 Agent

在 **Overview** > **Instructions** 加入：

```text
# Incident Intake
- Use /Report a line incident for FATP line incidents.
- Collect PlantLineCode, IncidentType, SKUNumber, and IncidentDetails.
- Use only the exact PlantLineCode entity values.
- Keep every report field in Topic scope so a second line report in the same
  conversation cannot reuse a previous report's line or details.

# Incident Actions
- Use /Notify FATP Operations only for a complete report when the user requests
  a notification, or when the priority is Urgent.
- Ask for explicit confirmation before any Outlook, Teams, or Excel action.
- Never bind a specialist contact address as an automatic action destination.
- Never claim a send or row write succeeded until the tool returns its actual result.
```

Topic 與 tool 建立後，以 `/` 插入實際 reference。

## 練習 2 - 建立 Report a line incident

### 任務 2.1 - 建立 Topic

1. 開啟 **Topics** > **+ Add a topic** > **From blank**。
2. 名稱：`Report a line incident`。
3. Model description：

   ```text
   Use when a FATP employee wants to report a line stop, AOI false reject,
   material shortage, yield drop, safety/ESD event, or other line incident.
   ```

4. 加入：

   ```text
   I'll collect the incident fields, calculate priority, and ask before sending
   or writing anything.
   ```

### 任務 2.2 - 收集 Typed Topic variables

| Question | Identify | Topic variable |
|---|---|---|
| `What is the PlantLineCode?` | 既有 `PlantLineCode` closed-list entity | `Topic.PlantLineCode` |
| `What type of incident is it?` | 六值 Multiple choice | `Topic.IncidentType` |
| `What SKU is affected? Enter N/A if none.` | User's entire response | `Topic.SKUNumber` |
| `Describe the incident in one or two sentences.` | User's entire response | `Topic.IncidentDetails` |

Line 不符合 entity 時 retry，之後停止且不產生 report。不要改成 free-text field。

所有 report fields 保持 `Topic.*`；不要升級成 `Global.*`。

### 任務 2.3 - 計算 ReportID 與 Priority

Formula：

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

儲存為 `Topic.ReportID`。`Topic.Priority` 先設為 `Standard`，再加入：

```powerfx
Or(
    Text(Topic.IncidentType) = "Safety/ESD event",
    Text(Topic.IncidentType) = "Yield drop"
)
```

`true` branch 設為 `Urgent`。

Summary：

```text
Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
PlantLineCode: {Topic.PlantLineCode}
Incident type: {Topic.IncidentType}
SKU: {Topic.SKUNumber}
Details: {Topic.IncidentDetails}
```

### 任務 2.4 - 驗證 Intake

```text
Report a yield drop at TW-C2-L2-NET for SKU EL-0007. Yield fell below the
approved run threshold in the latest measured lot.
```

預期為 `Topic.PlantLineCode = TW-C2-L2-NET`、`Topic.SKUNumber = EL-0007`、`Topic.Priority = Urgent` 與 `MFG-` ReportID。另測 `TW-C2-L9-TEST`，entity 必須拒絕。

## 練習 3 - 比較 Direct Outlook Connector

### 任務 3.1 - 加入 Outlook

1. 開啟 **Tools** > **+ Add a tool** > **Office 365 Outlook** > **Send an email (V2)**。
2. 選擇核准的 connection。
3. **When this tool may be used** 設為 **Only when referenced by topics or agents**。
4. 選取 **Save**。

### 任務 3.2 - 準備 Topic-scoped Email values

`Topic.EmailSubject`：

```powerfx
"[FATP Incident] " & Topic.ReportID & " - " & Topic.Priority &
" - " & Topic.PlantLineCode
```

`Topic.EmailBody`：

```powerfx
"<p>A FATP line incident was reported.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>PlantLineCode:</b> " & Topic.PlantLineCode & "<br>" &
"<b>Incident type:</b> " & Text(Topic.IncidentType) & "<br>" &
"<b>SKU:</b> " & Topic.SKUNumber & "<br>" &
"<b>Details:</b> " & Topic.IncidentDetails & "</p>"
```

### 任務 3.3 - 明確 Confirmation

加入 Yes/No question：

```text
Send this report to fatp-operations@tailwindtraders.com by Outlook?
```

儲存為 `Topic.EmailConfirmed`。只在 Yes branch 加入 **Send an email (V2)**：

| Input | Value |
|---|---|
| To | `fatp-operations@tailwindtraders.com` |
| Subject | `Topic.EmailSubject` |
| Body | `Topic.EmailBody` |

No branch：

```text
No email was sent because the destination was not confirmed.
```

Yes/No 分開測試；No branch 的 activity map 不得有 Outlook call。

## 練習 4 - 建立 Notify FATP Operations

### 任務 4.1 - 建立 Flow contract

開啟 **Tools** > **+ Add a tool** > **Agent flow**，確認：

```text
When an agent calls the flow
-> validation
-> approved Teams connector
-> Respond to the agent
```

Trigger inputs：

| Input | Type |
|---|---|
| `ReportID` | Text |
| `PlantLineCode` | Text |
| `IncidentType` | Text |
| `SKUNumber` | Text |
| `Priority` | Text |
| `IncidentDetails` | Text |

Flow name：

```text
Notify FATP Operations
```

### 任務 4.2 - Connector 前驗證 Required fields 與 codes

在 trigger 後、Teams 前加入 `Validate incident contract` **Condition**。

Condition 必須要求：

- 六個 inputs 都非 blank；
- `PlantLineCode` 屬於精確 20-item allow list：

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

- `IncidentType` 屬於六個 contract values；
- `Priority` 是 `Urgent` 或 `Standard`；
- 只有 `Yield drop` 或 `Safety/ESD event` 對應 `Urgent`。

可用 `Compose` 建立 `ValidPlantLineCodes`、`ValidIncidentTypes`、`ValidPriorities` arrays，再以 `contains(...)` 與 `not(empty(...))` 判斷。

Invalid branch 加入 **Respond to the agent**：

```text
The FATP Operations notification was rejected because a required field or code
was invalid. No Teams message was sent.
```

Output name 為 `NotificationResult`。此 branch 不加入 connector。

### 任務 4.3 - Teams 與 Truthful responses

Valid branch：

1. 加入 **Microsoft Teams** > **Post message in a chat or channel**。
2. 選 exact approved Team/channel。
3. Message：

   ```text
   {ReportID} | {Priority} | {PlantLineCode}
   Incident: {IncidentType}
   SKU: {SKUNumber}
   Details: {IncidentDetails}
   ```

4. 以 trigger Dynamic content 取代 placeholders。
5. 成功後以 `NotificationResult` 回傳：

   ```text
   The FATP Operations notification was sent to the configured Teams channel.
   ```

6. 增加 failure response，並設為 Teams failed/timed out/skipped 時執行：

   ```text
   The FATP Operations notification did not complete. No successful delivery is claimed.
   ```

7. 每條 response path 的 **Asynchronous response** 設為 **Off**，儲存並 Publish。

### 任務 4.4 - 作為 Agent-selected Tool

1. 把 `Notify FATP Operations` 加入 **FATP Operations Agent**。
2. 設定：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. 在 Lab 4 Instructions 中以 `/` 插入 `/Notify FATP Operations`。
4. 測試：

   ```text
   Notify FATP Operations about a yield drop at TW-C2-L2-NET, SKU
   EL-0007. The measured yield is below the approved run threshold.
   ```

5. Activity 必須顯示 validation 先於 Teams；取消 confirmation 時不得執行 connector。

## 練習 5 - 建立 Write Line Incident

### 任務 5.1 - 檢查並上傳 1,500 列 Tracker

1. 將 [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) 上傳 OneDrive for Business。
2. 開啟並確認：
   - worksheet：`LineIncidents`
   - table：`LineIncidentsTable`
   - table 已有 **1,500 data rows**
   - columns：`ReportID`, `CreatedAt`, `PlantLineCode`, `IncidentType`, `SKUNumber`, `Priority`, `IncidentDetails`, `OwnerEmail`, `Status`
3. 驗證後關閉 workbook。

### 任務 5.2 - 建立 Topic-only Flow

建立 Agent flow：

```text
Write Line Incident
```

Inputs：

| Input | Type |
|---|---|
| `ReportID` | Text |
| `PlantLineCode` | Text |
| `IncidentType` | Text |
| `SKUNumber` | Text |
| `Priority` | Text |
| `IncidentDetails` | Text |
| `UserConfirmed` | Boolean |

在 Excel 前加入：

```text
UserConfirmed is equal to true
```

No branch 回傳：

```text
The report was not written because the user did not confirm.
```

No branch 不得呼叫 Excel。

Yes branch 加入 **Excel Online (Business)** > **Add a row into a table**：

```text
Location: OneDrive for Business
File: Line-Incidents-Tracker.xlsx
Table: LineIncidentsTable
```

| Excel column | Source |
|---|---|
| `ReportID` | `ReportID` |
| `CreatedAt` | `utcNow()` |
| `PlantLineCode` | `PlantLineCode` |
| `IncidentType` | `IncidentType` |
| `SKUNumber` | `SKUNumber` |
| `Priority` | `Priority` |
| `IncidentDetails` | `IncidentDetails` |
| `OwnerEmail` | `electronics-ops@tailwindtraders.com` |
| `Status` | `Open` |

`OwnerEmail` 是 tracker ownership field，必須符合 workbook contract。它必須與 direct Outlook 的 `To`（`fatp-operations@tailwindtraders.com`）及 `Notify FATP Operations` 選用的 approved Team/channel 分開；任何 notification destination 都不是 tracker owner。

成功回傳 `The confirmed incident was added to LineIncidentsTable.`；失敗回傳 `The tracker write failed; no row is confirmed.` Excel blocked/timeouts 時不可宣稱成功。**Asynchronous response** 保持 Off，儲存並 Publish。

### 任務 5.3 - 僅從 Topic 呼叫

1. 將 `Write Line Incident` 加入 Agent。
2. **When this tool may be used** 設為 **Only when referenced by topics or agents**。
3. 每個 input 設為 **Custom value**。
4. 在 `Report a line incident` summary 後加入：

   ```text
   Add this incident to LineIncidentsTable?
   ```

5. 存成 `Topic.UserConfirmed`。
6. 加入 tool，binding：

| Flow input | Topic value |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `PlantLineCode` | `Topic.PlantLineCode` |
| `IncidentType` | `Text(Topic.IncidentType)` |
| `SKUNumber` | `Topic.SKUNumber` |
| `Priority` | `Topic.Priority` |
| `IncidentDetails` | `Topic.IncidentDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |

7. 將 `TrackerResult` 存成 `Topic.TrackerResult` 並顯示。

成功 write 後，workbook 約需 30 秒更新。若 connector timeout 或 UI 尚未刷新，先以 `ReportID` 搜尋 `LineIncidentsTable`，確認沒有該列才 retry；不可只因尚未刷新而建立 duplicate。

## 練習 6 - Regression 與 Isolation Tests

| Test | 預期 |
|---|---|
| `TW-C2-L2-NET` / `EL-0007` Yield drop | `Urgent`；notification 需 confirmation |
| `TW-C2-L2-NET` / `EL-0007` AOI false reject | `Standard`；Outlook No 不送出 |
| Safety/ESD event | `Urgent`；source/tool failure 如實回報 |
| Notify flow invalid code | Teams 前拒絕，無 connector call |
| Tracker confirmation No | 無 Excel action/row |
| Tracker confirmation Yes | flow success 後只新增一列，且 `OwnerEmail = electronics-ops@tailwindtraders.com` |
| Knowledge-only question | 不執行 Outlook、Teams、Excel |
| Connector blocked | chat 保留 summary，不宣稱成功 |

同一 conversation 的 cross-line isolation：

1. 完成 `EL-0007` / `TW-C2-L2-NET` report。
2. 不開新 session，再 invoke `Report a line incident`。
3. 建立 `EL-0013` / `TW-S3-L3-PWR` report。
4. 確認第二份 summary 與 payload 只含第二條 line、SKU、details 與 priority。

開啟 **Track between topics**，檢查 topic-to-flow route 與 connector calls。

## 預期成果

| 檢查 | 完成 |
|---|---|
| 重用 Standard 02 exact `PlantLineCode` entity | [ ] |
| 所有 incident fields 都是 `Topic.*` | [ ] |
| Direct Outlook 需要 Yes，並與 flow 完成比較 | [ ] |
| Notify flow 在 Teams 前驗證 fields、code、type、priority | [ ] |
| Tracker 已有 1,500 rows 並保留 | [ ] |
| Excel Yes 只新增一列；No 不寫入 | [ ] |
| Cross-line reports 不重用舊 values | [ ] |
| Agent、flows、tool references 與 workbook 保留供 Standard 05 | [ ] |

前往 [Standard 05](../../standard-05-multi-agent-a2a/zh-tw/index.md)。
