---
layout: default
title: Standard 04 - Store Issues、通知与 Excel Tracking（简体中文）
lang: zh-Hans
---

# Standard 04 - Store Issues、通知与 Excel Tracking（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本 Lab

继续使用：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

本 Lab 在同一个 agent 中添加：

1. **Report a store issue**：使用独立 `Topic.*` state 的 deterministic topic
2. **Notify Mega Sale Operations**：执行 Teams 动作前，在 flow 内验证必填字段和 StoreCode
3. **Write Store Issue**：只由 topic 调用，将确认数据追加到 1,500 行 Excel table

同时比较 direct Outlook connector 和 reusable Agent flow。

- **路线：**Standard harness、Classic Experience，M04
- **官方 Lab：**[standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **预计时间：**105-135 分钟
- **难度：**200

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | Standard 03 的 authenticated **Mega Sale Operations Agent** |
| [ ] | `StoreCode` regex：`^S(10[1-9]\|1[1-4][0-9]\|150)$` |
| [ ] | [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) |
| [ ] | OneDrive for Business、Excel Online (Business) |
| [ ] | 获准 Teams channel 和自己的测试 mailbox |

沿用 Standard 02 的精确 `StoreCode` entity pattern：

```text
^S(10[1-9]|1[1-4][0-9]|150)$
```

Workbook 契约：

- Worksheet：`StoreIssues`
- Table：`StoreIssuesTable`
- Historical rows：精确 **1,500**
- `OwnerEmail` 全部使用 `@tailwindtraders.com`
- 本 Lab 新 row 的 owner 是 `retail-ops@tailwindtraders.com`

---

## Exercise 1 - 创建 Report a store issue

### Task 1.1 - topic

创建 blank topic：

```text
Report a store issue
```

Model description：

```text
Use when a store employee wants to report a stockout, a price label error, a checkout discount issue, or a customer-care issue.
```

添加消息：

```text
I can help prepare a structured store issue report. I need the store, issue type, product, and a short description.
```

### Task 1.2 - 重置独立 Topic state

Topic 开头依次设置 `Blank()`：

```text
Topic.ReportID
Topic.StoreCode
Topic.IssueType
Topic.ProductName
Topic.IssueDetails
Topic.Priority
```

不得使用 `Global.StoreCode`。Event topic 必须自行收集 `Topic.StoreCode`，避免 S101 数据流入下一条 S150。

### Task 1.3 - 收集字段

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

### Task 1.4 - Report ID 与 Priority

```powerfx
"MS-" & Text(Now(), "yyyymmdd-hhmmss")
```

保存为 `Topic.ReportID`；`Topic.Priority` 默认 `Standard`。

Condition：

```powerfx
Or(
    Text(Topic.IssueType) = "Price label error",
    Text(Topic.IssueType) = "Discount not applied at checkout"
)
```

True branch 设置 `Urgent`，并显示：

```text
This issue is urgent because it can change the price a customer pays.
```

添加 summary：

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

## Exercise 2 - 直接 Outlook connector 比较

### Task 2.1 - 添加工具

1. **Tools** > **+ Add a tool** > **Office 365 Outlook** > **Send an email (V2)**。
2. 设置为 **Only when referenced by topics or agents**。

### Task 2.2 - Confirm 并创建 Topic values

在 report 后添加 Boolean question：

```text
Would you like me to send this report directly to your mailbox for comparison?
```

保存为 `Topic.SendDirectEmail`。Yes branch 设置 `Topic.DirectEmailSubject`：

```powerfx
"[Store Issue] " & Topic.ReportID & " - " & Topic.Priority &
" - Store " & Topic.StoreCode
```

设置 `Topic.DirectEmailBody`：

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

仅 connector 成功后才说 `The direct email was sent to your mailbox.`；No branch 说 `No direct email was sent.`。

---

## Exercise 3 - 创建 Notify Mega Sale Operations

### Task 3.1 - Agent flow inputs

创建 Agent flow：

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

在任何 connector 前创建 Array `AllowedStoreCodes`：

```json
["S101","S102","S103","S104","S105","S106","S107","S108","S109","S110","S111","S112","S113","S114","S115","S116","S117","S118","S119","S120","S121","S122","S123","S124","S125","S126","S127","S128","S129","S130","S131","S132","S133","S134","S135","S136","S137","S138","S139","S140","S141","S142","S143","S144","S145","S146","S147","S148","S149","S150"]
```

Condition 必须验证：

- ReportID、StoreCode、Priority、Summary 非空
- Priority 是 `Urgent` 或 `Standard`
- `contains(variables('AllowedStoreCodes'), triggerBody()?['StoreCode'])`

No branch 只返回：

```text
NotificationResult: Rejected: required fields or StoreCode are invalid.
Validation: No notification was sent.
Succeeded: false
```

不得调用 Teams。

### Task 3.3 - Yes branch 与 synchronous response

Yes branch 添加 **Microsoft Teams** > **Post message in a chat or channel**，只选获准 channel：

```text
{ReportID} | {Priority} | Store {StoreCode}
{Summary}
Follow-up required: {NeedsFollowUp}
Estimated impact: {EstimatedImpact}
```

成功后设置 `NotificationResult`、`Validation`，`Succeeded = true`。Flow 必须通过单一 **Respond to the agent** 同步返回。

### Task 3.4 - 添加到 Agent

Tool settings：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs | Dynamically fill with AI |

Instructions 追加：

```text
# Store Issue Notification
- Use /Notify Mega Sale Operations only after a complete report exists and the user explicitly asks for notification, or a validated Urgent report requires follow-up.
- Ask the user before running the tool.
- Do not bypass the flow-side required-field or StoreCode validation.
- Never say a notification was posted unless the flow output Succeeded is true.
- Do not infer another destination; the flow owns the approved destination.
```

使用 `/` 插入 tool reference。

测试 S101 有效消息，并用 flow test 输入 S100，确认 No branch 未执行 Teams。

---

## Exercise 4 - 写入 1,500 行 Excel Tracker

### Task 4.1 - 上传并验证

1. 上传 `Store-Issues-Tracker.xlsx` 到 OneDrive for Business。
2. 确认 `StoreIssues` / `StoreIssuesTable`。
3. 精确 **1,500 data rows**。
4. 每条 `OwnerEmail` 均以 `@tailwindtraders.com` 结尾。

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

添加相同的 `AllowedStoreCodes` validation。Condition 还要验证 `UserConfirmed = true`。No/invalid branch 不调用 Excel。

Yes branch 使用 **Excel Online (Business)** > **Add a row into a table**，table 为 `StoreIssuesTable`。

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

成功后返回：

```text
The confirmed report was added to StoreIssuesTable.
```

### Task 4.3 - Topic 先取得全部值

在 Report topic 添加：

```text
Would you like me to add this report to the store issue tracker?
```

保存为 `Topic.UserConfirmed`。

```text
How many units might be affected? Enter 0 if unknown.
```

保存为 `Topic.EstimatedUnits`。

添加 topic-only tool `Write Store Issue`，设置为 **Custom value**：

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

**Ask the end user before running：No**，因为 topic 已明确确认。

### Task 4.4 - 验证新增 row

选择 Yes。约 30 秒后按 `ReportID` 查找 row，确认：

- StoreCode 正确
- `OwnerEmail = retail-ops@tailwindtraders.com`
- `Status = Open`
- 1,500 条 historical rows 只增加 1 条

任何 retry 前先搜索相同 `ReportID`，不得盲目重发。No path 必须 0 row。

---

## Exercise 5 - 跨门店 regression

| Test | 预期 |
|---|---|
| Price label error | `Urgent` |
| Discount not applied | `Urgent` |
| Out of stock | `Standard` |
| `S100` | retry 后 end，无 action |
| Notify flow `S100` | Teams 前被拒绝 |
| Tracker No | 0 row |
| Tracker Yes | 1 row |
| Policy question | 仅查询 knowledge |
| Connector failure | 不声称成功 |

同一 conversation：

1. 先完成 S101 report。
2. 再说 `Report another store issue`。
3. 完成 S150。
4. 确认 summary、Teams 与 Excel 全是 S150。
5. 新 session 以 S150→S101 反向测试。

这证明 `Topic.*` state 独立，没有引用 `Global.StoreCode`。

---

## 验证并保留

| 检查项 | Done |
|---|---|
| 仍是 **Mega Sale Operations Agent** / `megasaleops` | [ ] |
| StoreCode entity 严格接受 S101-S150 | [ ] |
| direct Outlook 与 reusable flow 已比较 | [ ] |
| Notify flow 在 connector 前验证 required fields 和 StoreCode | [ ] |
| `StoreIssuesTable` 从 1,500 行开始 | [ ] |
| 新 row owner 为 `retail-ops@tailwindtraders.com` | [ ] |
| No=0 row、Yes=1 row | [ ] |
| S101→S150 与 S150→S101 regression 通过 | [ ] |
| 保留 agent、flows、connections、Dataverse table 和 workbook | [ ] |

进入 [Standard 05](../../standard-05-multi-agent-a2a/zh-cn/index.md)，不要删除已创建资源。
