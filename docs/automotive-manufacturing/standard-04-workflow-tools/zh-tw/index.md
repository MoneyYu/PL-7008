---
layout: default
title: Standard 04 - EV Launch Operations Agent Workflows（繁體中文）
lang: zh-Hant
---

# Standard 04 - EV Launch Operations Agent — Quality Reporting 與 Workflows（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於此 Lab

在同一個 **`EV Launch Operations Agent`** 加入 `Report a quality stop` Topic、直接 Outlook 比較、**Notify EV Plant Operations** Flow，以及 OneDrive 上的 1,500 列 Excel Issue tracker。兩個 Flow 必須在 Connector 執行前，各自拒絕必填欄位、Station code 或 Defect code 無效的呼叫。

- **軌道：**Standard harness、Copilot Studio classic experience、模組 M04
- **官方 Lab：**[standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **代理程式名稱／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **預估時間：**95–120 分鐘

## 開始前

- 所有代理程式、Teams、Outlook、Flow 與 Excel 操作均以您獲指派的學員帳戶執行。
- 只在確切信箱可用時，以核准的 Power Platform 環境、OneDrive for Business、Microsoft Teams 目的地及 `automotive-ops@tailwindtraders.com` 執行。
- 確認有權建立／Publish Agent Flows，並使用 **Office 365 Outlook**、**Microsoft Teams** 與 **Excel Online (Business)**。
- 下載 [`Plant-Quality-Issues-Tracker.xlsx`](Plant-Quality-Issues-Tracker.xlsx)。

### 從 Lab 03 繼續的檢查

- [ ] 主代理程式是 `EV Launch Operations Agent` / `evlaunchops`，且可用 Microsoft Authentication 發佈到 Teams。
- [ ] HR PDF、三份營運文件、AIAG 來源及 `EV Program Parts Catalog` 都可用。
- [ ] Dataverse Table 有 1,500 筆，最後 Control key 是 `EV-1500`。
- [ ] Lab 02 精確 60 個工站的 `PlantStationCode` Entity 可用；不要重新定義。
- [ ] `Employee Plant Context` 與 `Leave pre-check` 仍正常。

### 最多 5 步的追補路徑

若中途加入，最多完成：

1. 開啟確切的既有代理程式；沒有時才建立 `EV Launch Operations Agent`，Schema 為 `evlaunchops`，並選 **Authenticate with Microsoft**。
2. 加入 AIAG、HR Guide、三份營運文件與 1,500 筆 `EV Program Parts Catalog`。
3. 重建 Lab 02 的 `PlantCode`／60 站 `PlantStationCode`／`LeaveType` Entities。
4. 還原 `Employee Plant Context` 與可用的 `Leave pre-check`，並執行一次 HR Regression。
5. Save 並 Publish 基準版本到 Test/Teams；不要建立另一個代理程式。

## 練習 1 - 擴充主代理程式

1. 在同一環境開啟 `EV Launch Operations Agent`。不要建立另一個獨立的 Quality-reporting Agent。
2. 在 **Instructions** 後附加：

   ```text
   # Quality-stop reporting
   - Use /Report a quality stop to collect a complete report and calculate its ReportID and Priority.
   - Keep the report station, inputs, email subject/body, confirmation, and connector results in Topic scope for that report run.
   - Reuse the exact Lab 02 PlantStationCode entity; never accept a broader plant/station pattern.
   - Send or write only after the user confirms the exact action and sees the destination or workbook name.
   - Use the returned connector result. Never claim a send or row write that the tool did not confirm.
   - If a connector times out, report the result as unconfirmed; check the run and ReportID before any retry.
   ```

3. 練習 2 建立 Topic 後，再以 `/` 插入實際 `/Report a quality stop` 參照，選取 **Save**。
4. 確認 **Generative orchestration = On**、**Allow ungrounded responses = Off**、**Use information from the Web = Off**。

## 練習 2 - 建立 `Report a quality stop`

1. 建立空白 Topic `Report a quality stop`。Trigger 設 **The agent chooses**，Description 為：

   ```text
   Use when the user explicitly wants to report, log, or route an EV plant quality stop.
   ```

2. 新增訊息：

   ```text
   I will collect the report, show the calculated priority, and ask before any email, notification, or tracker write.
   ```

3. 重用 Lab 02 的 `PlantStationCode`：

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

4. 新增問題，答案全部存 **Topic** scope；本回報不可直接使用 `Global.PlantStationCode`：

   | Variable | Prompt／Type |
   |---|---|
   | `Topic.PlantStationCode` | `Enter the combined station code, e.g. TW-A3-BAT-01.`，由精確 `PlantStationCode` 辨識。 |
   | `Topic.DefectType` | Multiple choice，使用下表七個精確值。 |
   | `Topic.VehicleProgram` | User's entire response，例如 `EV-X1`。 |
   | `Topic.IncidentDetails` | User's entire response，1–2 句營運說明。 |
   | `Topic.AffectedUnits` | Number；要求明確值，不明則填 `0`。 |
   | `Topic.FollowUpRequested` | Boolean；`Do you want follow-up by EV Plant Operations?` |

   | 精確 `DefectType` | Priority |
   |---|---|
   | `HV isolation fault` | `Critical` |
   | `Battery thermal event` | `Critical` |
   | `Brake/steering safety issue` | `Critical` |
   | `Torque/traceability gap` | `Urgent` |
   | `Water leak / ingress` | `Urgent` |
   | `Cosmetic / trim defect` | `Standard` |
   | `Other` | `Standard` |

5. 欄位無效或空白時最多重試兩次，接著結束 Current topic；不要將無效 Defect 自動套成 `Other`。
6. 設定 `Topic.ReportID`：

   ```powerfx
   "AUTO-" & Text(Now(), "mmdd-hhmmss")
   ```

7. 設定 `Topic.Priority`：

   ```powerfx
   Switch(
       Text(Topic.DefectType),
       "HV isolation fault", "Critical",
       "Battery thermal event", "Critical",
       "Brake/steering safety issue", "Critical",
       "Torque/traceability gap", "Urgent",
       "Water leak / ingress", "Urgent",
       "Cosmetic / trim defect", "Standard",
       "Other", "Standard",
       Blank()
   )
   ```

8. 設定 `Topic.NeedsFollowUp`：

   ```powerfx
   Topic.FollowUpRequested || Topic.Priority = "Critical" || Topic.Priority = "Urgent"
   ```

9. `Topic.ReportID`、`Topic.Priority` 或 Entity 結果空白時停止。顯示六個回報值與 Priority，並加入：
   - **Critical：**立即使用廠區 Emergency / Andon 流程。
   - **Urgent：**依 Containment 流程轉 Plant Quality。
   - **Standard：**依既定流程記錄或分流。

10. 開啟新 **Test** 執行：

   ```text
   Report a torque/traceability gap at TW-A2-FINAL-01 for EV-X1. One torque result is absent from the current handoff record. AffectedUnits is 3.
   ```

   預期有 `AUTO-…`、精確 Station、`Urgent`。

## 練習 3 - 比較明確確認後的 Outlook 直接寄送

1. 在代理程式 **Tools** 加入 **Office 365 Outlook** > **Send an email (V2)**，設為 **Only when referenced by topics or agents**。
2. 在回報摘要下分別計算 Topic 變數：

   `Topic.EmailSubject`：

   ```powerfx
   "[EV Quality Report] " & Topic.ReportID & " | " & Topic.Priority & " | " & Topic.PlantStationCode
   ```

   `Topic.EmailBody`：

   ```powerfx
   "Report: " & Topic.ReportID & Char(10) &
   "Station / Vehicle: " & Topic.PlantStationCode & " / " & Topic.VehicleProgram & Char(10) &
   "Defect / Priority: " & Text(Topic.DefectType) & " / " & Topic.Priority & Char(10) &
   "Affected units: " & Text(Topic.AffectedUnits) & Char(10) &
   Topic.IncidentDetails & Char(10) &
   "Open the operating process for containment or disposition."
   ```

3. 顯示固定收件者 `automotive-ops@tailwindtraders.com`，詢問 `Send this quality report by Outlook?`，Boolean 存成 `Topic.EmailConfirmed`。
4. 只在 **Yes** 綁定：
   - `To` = 自訂值 `automotive-ops@tailwindtraders.com`
   - `Subject` = `Topic.EmailSubject`
   - `Body` = `Topic.EmailBody`

   **No** 或空白不呼叫 Outlook。

5. 分別在新工作階段測試 **No** 與 **Yes**。只有 Connector 結果加上信箱確認才算已送達。測試 Notification Flow 前先拒絕或停用此分支，避免重複通知。

## 練習 4 - 建立 Flow-side Allow-list

兩個 Agent Flows 都必須在 Send 或 Workbook Connector 前獨立驗證輸入；Topic Condition 本身不能防止 Direct tool call。

1. 在兩個 Flow 的 Trigger 後立即加入名稱為 `AllowedStationCodes`、Type 為 **Array** 的 **Initialize variable**。
2. 值設為以下精確 60 項 JSON Array：

   ```json
   [
     "TW-A1-STAMP-01", "TW-A1-STAMP-02", "TW-A1-STAMP-03", "TW-A1-STAMP-04", "TW-A1-STAMP-05",
     "TW-A1-STAMP-06", "TW-A1-STAMP-07", "TW-A1-STAMP-08", "TW-A1-STAMP-09", "TW-A1-STAMP-10",
     "TW-A1-STAMP-11", "TW-A1-STAMP-12", "TW-A1-STAMP-13", "TW-A1-STAMP-14", "TW-A1-STAMP-15",
     "TW-A2-FINAL-01", "TW-A2-FINAL-02", "TW-A2-FINAL-03", "TW-A2-FINAL-04", "TW-A2-FINAL-05",
     "TW-A2-FINAL-06", "TW-A2-FINAL-07", "TW-A2-FINAL-08", "TW-A2-ADAS-01", "TW-A2-ADAS-02",
     "TW-A2-ADAS-03", "TW-A2-ADAS-04", "TW-A2-ADAS-05", "TW-A2-ADAS-06", "TW-A2-ADAS-07",
     "TW-A3-BAT-01", "TW-A3-BAT-02", "TW-A3-BAT-03", "TW-A3-BAT-04", "TW-A3-BAT-05",
     "TW-A3-BAT-06", "TW-A3-BAT-07", "TW-A3-BAT-08", "TW-A3-DRIV-01", "TW-A3-DRIV-02",
     "TW-A3-DRIV-03", "TW-A3-DRIV-04", "TW-A3-DRIV-05", "TW-A3-DRIV-06", "TW-A3-DRIV-07",
     "TH-A4-BAT-01", "TH-A4-BAT-02", "TH-A4-BAT-03", "TH-A4-BAT-04", "TH-A4-BAT-05",
     "TH-A4-BAT-06", "TH-A4-BAT-07", "TH-A4-BAT-08", "TH-A4-SUB-01", "TH-A4-SUB-02",
     "TH-A4-SUB-03", "TH-A4-SUB-04", "TH-A4-SUB-05", "TH-A4-SUB-06", "TH-A4-SUB-07"
   ]
   ```

3. 新增名稱為 `Required fields and codes valid` 的 **Condition**：

   ```powerautomate
   @and(
     not(empty(triggerBody()?['ReportID'])),
     startsWith(triggerBody()?['ReportID'], 'AUTO-'),
     contains(variables('AllowedStationCodes'), triggerBody()?['PlantStationCode']),
     contains(
       createArray(
         'HV isolation fault', 'Battery thermal event', 'Brake/steering safety issue',
         'Torque/traceability gap', 'Water leak / ingress', 'Cosmetic / trim defect', 'Other'
       ),
       triggerBody()?['DefectType']
     ),
     not(empty(triggerBody()?['VehicleProgram'])),
     not(empty(triggerBody()?['IncidentDetails'])),
     not(equals(triggerBody()?['AffectedUnits'], null)),
     greaterOrEquals(triggerBody()?['AffectedUnits'], 0),
     contains(createArray('Critical', 'Urgent', 'Standard'), triggerBody()?['Priority'])
   )
   ```

4. 再加第二個 Condition，確認 Priority 與 Defect 對應：
   - Critical Defects → `Critical`。
   - Torque/water Defects → `Urgent`。
   - Cosmetic/Other → `Standard`。
5. **No** 分支只回傳 Reject output，不加入 Teams、Outlook 或 Excel Connector。這就是 Direct-tool Bypass 防護。

## 練習 5 - 建立 `Notify EV Plant Operations`

1. 在代理程式 **Tools** 選 **+ Add a tool** > **Agent flow**，使用 **When an agent calls the flow** 與 **Respond to the agent**。
2. 將 Flow 命名為 `Notify EV Plant Operations`，加入：

   | Input | Type | Topic binding |
   |---|---|---|
   | `ReportID` | Text | `Topic.ReportID` |
   | `PlantStationCode` | Text | `Topic.PlantStationCode` |
   | `DefectType` | Text | `Text(Topic.DefectType)` |
   | `VehicleProgram` | Text | `Topic.VehicleProgram` |
   | `Priority` | Text | `Topic.Priority` |
   | `IncidentDetails` | Text | `Topic.IncidentDetails` |
   | `NeedsFollowUp` | Boolean | `Topic.NeedsFollowUp` |
   | `AffectedUnits` | Number | `Topic.AffectedUnits` |
   | `UserConfirmed` | Boolean | `Topic.NotifyConfirmed` |

3. Trigger 後加入練習 4 的 `AllowedStationCodes` 與兩個 Validation Conditions。
4. 再加 `UserConfirmed = true` Condition；False 回傳 `NotificationResult = "Not sent: confirmation was not given."`。
5. 驗證通過後才加入 **Microsoft Teams** > **Post message in a chat or channel**。固定確切的 Team／Channel，不讓 AI 填目的地。
6. 以 Trigger fields 組訊息；不要把 Specialist 信箱設成自動目的地。
7. 建立成功／失敗 Response：

   | Connector 狀態 | `NotificationResult` |
   |---|---|
   | Succeeded | `The configured Teams channel accepted the notification.` |
   | Failed / timed out / skipped | `No notification was confirmed. Check the flow run before retrying.` |

8. 使用同步 Response，**Asynchronous response = Off**。**Save draft** > **Publish**。
9. 在代理程式新增／設定 Flow：
   - **Agent may use this tool at any time**
   - **Ask the end user before running = Yes**
   - Inputs 使用 Dynamic fill
10. 在 `Report a quality stop` 顯示確切 Team/Channel 與摘要，將答案存成 `Topic.NotifyConfirmed`，只在 **Yes** 呼叫 Flow；輸出存成 `Topic.NotifyResult` 並如實顯示。

即使 Topic Confirmation 被繞過，Flow 仍必須拒絕缺欄或代碼無效的 Direct agent-tool call。

## 練習 6 - 上傳並寫入 1,500 列 Excel Tracker

1. 將 `Plant-Quality-Issues-Tracker.xlsx` 上傳到核准的 OneDrive for Business。
2. 在 Excel 確認：
   - Worksheet：`PlantQualityIssues`
   - Table：`PlantQualityIssuesTable`
   - 起始筆數：恰好 **1,500 records**
   - Header 順序：

   ```csv
   ReportID,CreatedAt,PlantStationCode,DefectType,VehicleProgram,Priority,IncidentDetails,OwnerEmail,Status
   ```

3. 建立 Agent Flow `Write Plant Quality Issue`，Inputs 如下；`UserConfirmed` 是 Boolean Gate。

   | Input | Type | Topic binding |
   |---|---|---|
   | `ReportID` | Text | `Topic.ReportID` |
   | `PlantStationCode` | Text | `Topic.PlantStationCode` |
   | `DefectType` | Text | `Text(Topic.DefectType)` |
   | `VehicleProgram` | Text | `Topic.VehicleProgram` |
   | `Priority` | Text | `Topic.Priority` |
   | `IncidentDetails` | Text | `Topic.IncidentDetails` |
   | `UserConfirmed` | Boolean | `Topic.UserConfirmed` |

4. Trigger 後加入練習 4 的 `AllowedStationCodes`、必填／Allow-list 與 Defect-to-priority Validation。
5. 加入 `UserConfirmed = true`。**No** 回傳：
   - `TrackerResult = "Not written: confirmation was not given."`
   - `RowWritten = false`
6. **Yes 且驗證通過**後加入 **Excel Online (Business)** > **Add a row into a table**，選取精確的 OneDrive Workbook 與 `PlantQualityIssuesTable`。
7. Map 六個 Text inputs、`CreatedAt` 用 `utcNow()`、`OwnerEmail` 設 `automotive-ops@tailwindtraders.com`、`Status` 設 `Open`。
8. 新增同步 Response：

   | Path | Output |
   |---|---|
   | Excel succeeded | `TrackerResult = "The confirmed report was added to PlantQualityIssuesTable."`、`RowWritten = true` |
   | Excel failed/timed out/skipped | `TrackerResult = "The tracker write was not confirmed. Check the run and ReportID before retrying."`、`RowWritten = false` |

9. **Save draft** > **Publish**。將 Flow 設為 **Only when referenced by topics or agents**，並在 `Report a quality stop` 以 **Custom value** 綁定 Inputs。
10. 另問 Tracker Confirmation，存成 `Topic.UserConfirmed`。Flow 為 Topic-only，且仍自行檢查 Confirmation、欄位、Station code 與 Priority。
11. Outputs 存成 `Topic.TrackerResult`、`Topic.RowWritten`，照實顯示；Timeout 不得宣稱成功。

成功寫入一筆後，Table 會是 1,501 列，因為提供的檔案原本有 1,500 筆歷史資料。若考慮重試，先在 Workbook 以完整 `ReportID` 搜尋。

## 練習 7 - Regression 與 State Isolation

使用新工作階段測試，再做一次同一對話 Regression：

| Test | 預期 |
|---|---|
| `TW-A3-BAT-01` + HV isolation fault | `Critical`；確認前不呼叫 Tool。 |
| `TW-A2-FINAL-01` + Torque/traceability gap | `Urgent`；可提供 Notify 選項。 |
| `TW-A2-FINAL-01` + Cosmetic / trim defect | `Standard`；不主動通知。 |
| `TW-A3-FINAL-01` | 精確 Station Entity 拒絕；不呼叫 Connector。 |
| 缺 `VehicleProgram`、Blank ReportID 或 Unknown defect | Flow Rejection；不呼叫 Teams/Outlook/Excel。 |
| 以無效 Station、缺少 `AffectedUnits` 或負數 `AffectedUnits` 直接呼叫 `Notify EV Plant Operations` | Flow 在 Teams 前拒絕。 |
| `UserConfirmed = true` 但 Station 無效，直接呼叫 `Write Plant Quality Issue` | Flow 在 Excel 前拒絕。 |
| 拒絕 Outlook / Teams / Tracker | 不呼叫對應 Connector。 |
| 確認一筆 Teams 通知 | 一次 Flow run 與一個已核對 Destination。 |
| 確認一筆 Tracker 寫入 | 一列具有預期 `AUTO-…` ID 與精確值。 |

### 跨工站 State Isolation Regression

在同一對話：

1. 提交完整的 `TW-A3-BAT-01` Torque report，兩個外部動作都選 No；
2. 接著提交 `TW-A2-FINAL-01` 的 Cosmetic report。

確認第二筆的 `Topic.PlantStationCode`、Subject/Body、Confirmation、Flow Inputs 與 Excel row 只使用 `TW-A2-FINAL-01`，不得沿用第一站的 `Global.*` 或先前 Email/Body 文字。

## 繼續下一個 Lab

保留 `EV Launch Operations Agent`、兩個 Flows、Dataverse Table、60-Station Entity 與 OneDrive Workbook。Lab 04 結束不要刪除任何資源。Lab 05 會把兩個 Specialist Agents 連到同一主代理程式，也只有該 Lab 會進行最終清理。
