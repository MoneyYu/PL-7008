---
layout: default
title: Standard 04 - Store Issues、通知與 Excel Tracking（繁體中文）
lang: zh-Hant
---

# Standard 04 - Store Issues、通知與 Excel Tracking（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

繼續使用：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

本 Lab 在同一 Agent 加入：

1. **Report a store issue**：使用獨立 `Topic.*` state 的 deterministic topic
2. **Notify Mega Sale Operations**：執行 Teams 動作前，於 flow 內驗證必填欄位與 StoreCode
3. **Write Store Issue**：只由 topic 呼叫，將確認過的資料加入 1,500 筆 Excel table

你也會比較 direct Outlook connector 與 reusable Agent flow。

- **軌道：**Standard harness、Classic Experience，M04
- **官方 Lab：**[standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **預估時間：**105-135 分鐘
- **難度：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | Standard 03 的 authenticated **Mega Sale Operations Agent** |
| [ ] | `StoreCode` regex：`^S(10[1-9]\|1[1-4][0-9]\|150)$` |
| [ ] | [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) |
| [ ] | OneDrive for Business、Excel Online (Business) |
| [ ] | 核准的 Teams channel 與自己的測試 mailbox |

沿用 Standard 02 的精確 `StoreCode` entity pattern：

```text
^S(10[1-9]|1[1-4][0-9]|150)$
```

Workbook 契約：

- Worksheet：`StoreIssues`
- Table：`StoreIssuesTable`
- Historical rows：精確 **1,500**
- `OwnerEmail` 全部為 `@tailwindtraders.com`
- 本 Lab 新增 row 的 owner 是 `retail-ops@tailwindtraders.com`

---

## Exercise 1 - 建立 Report a store issue

### Task 1.1 - topic

建立 blank topic：

```text
Report a store issue
```

Model description：

```text
Use when a store employee wants to report a stockout, a price label error, a checkout discount issue, or a customer-care issue.
```

加入訊息：

```text
I can help prepare a structured store issue report. I need the store, issue type, product, and a short description.
```

### Task 1.2 - 重設獨立 Topic state

Topic 開頭依序設定 `Blank()`：

```text
Topic.ReportID
Topic.StoreCode
Topic.IssueType
Topic.ProductName
Topic.IssueDetails
Topic.Priority
```

不可使用 `Global.StoreCode`。Event topic 必須自行收集 `Topic.StoreCode`，避免 S101 資料延伸到下一筆 S150。

### Task 1.3 - 收集欄位

| Message | Identify | Save as |
|---|---|---|
| `What is the store code? (S101-S150)` | `StoreCode` entity | `Topic.StoreCode` |
| `What type of issue is it?` | `Out of stock`, `Price label error`, `Discount not applied at checkout`, `Customer complaint`, `Other` | `Topic.IssueType` |
| `Which product is affected? Enter the product name, or N/A.` | User's entire response | `Topic.ProductName` |
| `Describe the issue in one or two sentences.` | User's entire response | `Topic.IssueDetails` |

StoreCode retry：

```text
Enter one valid store code from S101 through S150. S100 and S151 are not valid.
```

### Task 1.4 - Report ID 與 Priority

```powerfx
"MS-" & Text(Now(), "yyyymmdd-hhmmss")
```

存為 `Topic.ReportID`；`Topic.Priority` 預設 `Standard`。

Condition：

```powerfx
Or(
    Text(Topic.IssueType) = "Price label error",
    Text(Topic.IssueType) = "Discount not applied at checkout"
)
```

True branch 設為 `Urgent`，並顯示：

```text
This issue is urgent because it can change the price a customer pays.
```

加入 summary：

```text
Your report is ready.

Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
Store: {Topic.StoreCode}
Issue type: {Topic.IssueType}
Product: {Topic.ProductName}
Details: {Topic.IssueDetails}
```

---

## Exercise 2 - 直接 Outlook connector 比較

### Task 2.1 - 加入工具

1. **Tools** > **+ Add a tool** > **Office 365 Outlook** > **Send an email (V2)**。
2. 設為 **Only when referenced by topics or agents**。

### Task 2.2 - Confirm 並建立 Topic values

在 report 後加入 Boolean question：

```text
Would you like me to send this report directly to your mailbox for comparison?
```

Save 為 `Topic.SendDirectEmail`。Yes branch 設 `Topic.DirectEmailSubject`：

```powerfx
"[Store Issue] " & Topic.ReportID & " - " & Topic.Priority &
" - Store " & Topic.StoreCode
```

設 `Topic.DirectEmailBody`：

```powerfx
"<p>A store issue report is ready.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>Store:</b> " & Topic.StoreCode & "<br>" &
"<b>Issue type:</b> " & Text(Topic.IssueType) & "<br>" &
"<b>Product:</b> " & Topic.ProductName & "<br>" &
"<b>Details:</b> " & Topic.IssueDetails & "</p>"
```

**Send an email (V2)**：

| Input | Value |
|---|---|
| To | `System.User.Email` |
| Subject | `Topic.DirectEmailSubject` |
| Body | `Topic.DirectEmailBody` |

只有 connector 成功後才說 `The direct email was sent to your mailbox.`；No branch 說 `No direct email was sent.`。

---

## Exercise 3 - 建立 Notify Mega Sale Operations

### Task 3.1 - Agent flow inputs

建立 Agent flow：

```text
Notify Mega Sale Operations
```

Inputs：

| Input | Type |
|---|---|
| `ReportID` | Text |
| `StoreCode` | Text |
| `Priority` | Text：Urgent 或 Standard |
| `Summary` | Text |
| `NeedsFollowUp` | Boolean |
| `EstimatedImpact` | Number |

### Task 3.2 - Flow-side validation

在任何 connector 前建立 Array `AllowedStoreCodes`：

```json
["S101","S102","S103","S104","S105","S106","S107","S108","S109","S110","S111","S112","S113","S114","S115","S116","S117","S118","S119","S120","S121","S122","S123","S124","S125","S126","S127","S128","S129","S130","S131","S132","S133","S134","S135","S136","S137","S138","S139","S140","S141","S142","S143","S144","S145","S146","S147","S148","S149","S150"]
```

Condition 必須驗證：

- ReportID、StoreCode、Priority、Summary 非空
- Priority 是 `Urgent` 或 `Standard`
- `contains(variables('AllowedStoreCodes'), triggerBody()?['StoreCode'])`

No branch 只回：

```text
NotificationResult: Rejected: required fields or StoreCode are invalid.
Validation: No notification was sent.
Succeeded: false
```

不得呼叫 Teams。

### Task 3.3 - Yes branch 與 synchronous response

Yes branch 加入 **Microsoft Teams** > **Post message in a chat or channel**，只選核准 channel：

```text
{ReportID} | {Priority} | Store {StoreCode}
{Summary}
Follow-up required: {NeedsFollowUp}
Estimated impact: {EstimatedImpact}
```

成功後設定 `NotificationResult`、`Validation`，`Succeeded = true`。flow 必須以單一 **Respond to the agent** 同步回傳。

### Task 3.4 - 加入 Agent

Tool settings：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs | Dynamically fill with AI |

Instructions 附加：

```text
# Store Issue Notification
- Use /Notify Mega Sale Operations only after a complete report exists and the user explicitly asks for notification, or a validated Urgent report requires follow-up.
- Ask the user before running the tool.
- Do not bypass the flow-side required-field or StoreCode validation.
- Never say a notification was posted unless the flow output Succeeded is true.
- Do not infer another destination; the flow owns the approved destination.
```

用 `/` 插入 tool reference。

測試 S101 有效訊息，並用 flow test 輸入 S100，確認 No branch 未執行 Teams。

---

## Exercise 4 - 寫入 1,500 筆 Excel Tracker

### Task 4.1 - 上傳並驗證

1. 上傳 `Store-Issues-Tracker.xlsx` 到 OneDrive for Business。
2. 確認 `StoreIssues` / `StoreIssuesTable`。
3. 精確 **1,500 data rows**。
4. 每筆 `OwnerEmail` 皆以 `@tailwindtraders.com` 結尾。

### Task 4.2 - Write Store Issue flow

Trigger inputs：

| Input | Type |
|---|---|
| `ReportID` | Text |
| `StoreCode` | Text |
| `IssueType` | Text |
| `ProductName` | Text |
| `Priority` | Text |
| `Details` | Text |
| `UserConfirmed` | Boolean |
| `EstimatedUnits` | Number |

加入相同 `AllowedStoreCodes` validation。Condition 還要驗證 `UserConfirmed = true`。No/invalid branch 不呼叫 Excel。

Yes branch 使用 **Excel Online (Business)** > **Add a row into a table**，table 為 `StoreIssuesTable`。

| Column | Value |
|---|---|
| `ReportID` | input |
| `CreatedAt` | `utcNow()` |
| `StoreCode` | input |
| `IssueType` | input |
| `ProductName` | input |
| `Priority` | input |
| `Details` | input |
| `OwnerEmail` | `retail-ops@tailwindtraders.com` |
| `Status` | `Open` |

成功後回：

```text
The confirmed report was added to StoreIssuesTable.
```

### Task 4.3 - Topic 先取得所有值

在 Report topic 加：

```text
Would you like me to add this report to the store issue tracker?
```

存為 `Topic.UserConfirmed`。

```text
How many units might be affected? Enter 0 if unknown.
```

存為 `Topic.EstimatedUnits`。

加入 topic-only tool `Write Store Issue`，設定為 **Custom value**：

| Input | Source |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `StoreCode` | `Topic.StoreCode` |
| `IssueType` | `Text(Topic.IssueType)` |
| `ProductName` | `Topic.ProductName` |
| `Priority` | `Topic.Priority` |
| `Details` | `Topic.IssueDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |
| `EstimatedUnits` | `Topic.EstimatedUnits` |

**Ask the end user before running：No**，因 topic 已明確確認。

### Task 4.4 - 驗證新增 row

選 Yes。約 30 秒後以 `ReportID` 尋找 row，確認：

- StoreCode 正確
- `OwnerEmail = retail-ops@tailwindtraders.com`
- `Status = Open`
- 1,500 筆 historical rows 只新增 1 筆

任何 retry 前先搜尋相同 `ReportID`，不可盲目重送。No path 必須 0 row。

---

## Exercise 5 - 跨門市 regression

| Test | 預期 |
|---|---|
| Price label error | `Urgent` |
| Discount not applied | `Urgent` |
| Out of stock | `Standard` |
| `S100` | retry 後 end，無 action |
| Notify flow `S100` | Teams 前被拒絕 |
| Tracker No | 0 row |
| Tracker Yes | 1 row |
| Policy question | 只查 knowledge |
| Connector failure | 不宣告成功 |

同一 conversation：

1. 先完成 S101 report。
2. 再說 `Report another store issue`。
3. 完成 S150。
4. 確認 summary、Teams 與 Excel 全是 S150。
5. 新 session 以 S150→S101 反向測試。

這會證明 `Topic.*` state 獨立，沒有引用 `Global.StoreCode`。

---

## 驗證並保留

| 檢查項目 | Done |
|---|---|
| 仍是 **Mega Sale Operations Agent** / `megasaleops` | [ ] |
| StoreCode entity 嚴格接受 S101-S150 | [ ] |
| direct Outlook 與 reusable flow 已比較 | [ ] |
| Notify flow 在 connector 前驗證 required fields 與 StoreCode | [ ] |
| `StoreIssuesTable` 從 1,500 筆開始 | [ ] |
| 新 row owner 為 `retail-ops@tailwindtraders.com` | [ ] |
| No=0 row、Yes=1 row | [ ] |
| S101→S150 與 S150→S101 regression 通過 | [ ] |
| 保留 Agent、flows、connections、Dataverse table 與 workbook | [ ] |

進入 [Standard 05](../../standard-05-multi-agent-a2a/zh-tw/index.md)，不要刪除已建立資源。
