---
layout: default
title: Standard 04 - 添加 FATP Incident Tools 与 Workflows（简体中文）
lang: zh-Hans
---

# Standard 04 - 添加 FATP Incident Tools 与 Workflows（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Electronics Manufacturing Labs](../../zh-cn/index.md) · [语言选择](../index.md)

## 关于本实验

继续扩展 **FATP Operations Agent**。创建 `Report a line incident` topic、复用 Standard 02 的 exact `PlantLineCode` entity、比较 direct Outlook connector 与可复用 Agent flow，最后将确认后的数据添加到 1,500 行 Excel incident tracker。

- **轨道：**Standard harness、classic experience，模块 M04
- **官方实验：**[standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **预计时间：**110–130 分钟
- **级别：**200

你将创建：

1. **Report a line incident**：用独立 `Topic.*` values 收集事件。
2. **Direct Office 365 Outlook**：直接、低复用性的比较路径。
3. **Notify FATP Operations**：由 Agent 选择，并在 Teams connector 前验证 contract。
4. **Write Line Incident**：Topic-only flow，确认后写入 OneDrive Excel。

## 开始之前

| 完成 | 要求 | 说明 |
|---|---|---|
| [ ] | Standard 01–03 已完成 | 保留 `FATP Operations Agent`、schema `fatpops`、sources、entities、topics 和 flows。 |
| [ ] | Exact `PlantLineCode` entity | 复用 Standard 02 的 20-value closed list；不要重建。 |
| [ ] | [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) | `LineIncidentsTable` 已含 1,500 个 existing rows |
| [ ] | OneDrive for Business | Excel Online connector 必需 |
| [ ] | Agent flow 权限 | 两个 synchronous flows 必需 |
| [ ] | 批准的 Outlook 与 Teams destinations | 只选择你获准使用的准确 destination |

## Ownership 与 Confirmation

主 Agent 负责：

- incident rules 与 intake；
- 将 event 写入 `LineIncidentsTable`；
- 经确认的 outbound notifications；
- 如实报告 connector result。

Specialists 在 Standard 05 才加入，且只负责 active-case checklists 与 escalation contacts。不要把 specialist address 自动设为本实验 Outlook 或 Teams 的 destination。

每次 external write 都必须在 action 前取得明确 confirmation。

## Incident contract

| Field | Contract |
|---|---|
| `PlantLineCode` | `PlantLineCode` entity 的 20 个 exact values |
| `IncidentType` | 下方六个值之一 |
| `SKUNumber` | Affected SKU，或 `N/A` |
| `IncidentDetails` | 一至两句简明描述 |
| `Priority` | `Urgent` 或 `Standard` |
| `ReportID` | `MFG-` 前缀加 timestamp |

Allowed incident types：

- `Line stop`
- `AOI false reject`
- `Material shortage`
- `Yield drop`
- `Safety/ESD event`
- `Other`

只有 `Yield drop` 或 `Safety/ESD event` 为 `Urgent`，其他均为 `Standard`。

## 练习 1 - 更新主 Agent

在 **Overview** > **Instructions** 添加：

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

Topic 与 tool 创建后，使用 `/` 插入实际 reference。

## 练习 2 - 创建 Report a line incident

### 任务 2.1 - 创建 Topic

1. 打开 **Topics** > **+ Add a topic** > **From blank**。
2. 名称：`Report a line incident`。
3. Model description：

   ```text
   Use when a FATP employee wants to report a line stop, AOI false reject,
   material shortage, yield drop, safety/ESD event, or other line incident.
   ```

4. 添加：

   ```text
   I'll collect the incident fields, calculate priority, and ask before sending
   or writing anything.
   ```

### 任务 2.2 - 收集 Typed Topic variables

| Question | Identify | Topic variable |
|---|---|---|
| `What is the PlantLineCode?` | 现有 `PlantLineCode` closed-list entity | `Topic.PlantLineCode` |
| `What type of incident is it?` | 六值 Multiple choice | `Topic.IncidentType` |
| `What SKU is affected? Enter N/A if none.` | User's entire response | `Topic.SKUNumber` |
| `Describe the incident in one or two sentences.` | User's entire response | `Topic.IncidentDetails` |

Line 不匹配 entity 时 retry，之后停止且不创建 report。不要改成 free-text field。

所有 report fields 保持 `Topic.*`；不要提升为 `Global.*`。

### 任务 2.3 - 计算 ReportID 与 Priority

Formula：

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

保存为 `Topic.ReportID`。`Topic.Priority` 先设为 `Standard`，再添加：

```powerfx
Or(
    Text(Topic.IncidentType) = "Safety/ESD event",
    Text(Topic.IncidentType) = "Yield drop"
)
```

`true` branch 设为 `Urgent`。

Summary：

```text
Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
PlantLineCode: {Topic.PlantLineCode}
Incident type: {Topic.IncidentType}
SKU: {Topic.SKUNumber}
Details: {Topic.IncidentDetails}
```

### 任务 2.4 - 验证 Intake

```text
Report a yield drop at TW-C2-L2-NET for SKU EL-0007. Yield fell below the
approved run threshold in the latest measured lot.
```

预期为 `Topic.PlantLineCode = TW-C2-L2-NET`、`Topic.SKUNumber = EL-0007`、`Topic.Priority = Urgent` 与 `MFG-` ReportID。另测 `TW-C2-L9-TEST`，entity 必须拒绝。

## 练习 3 - 比较 Direct Outlook Connector

### 任务 3.1 - 添加 Outlook

1. 打开 **Tools** > **+ Add a tool** > **Office 365 Outlook** > **Send an email (V2)**。
2. 选择获准 connection。
3. **When this tool may be used** 设为 **Only when referenced by topics or agents**。
4. 选择 **Save**。

### 任务 3.2 - 准备 Topic-scoped Email values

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

### 任务 3.3 - 明确 Confirmation

添加 Yes/No question：

```text
Send this report to fatp-operations@tailwindtraders.com by Outlook?
```

保存为 `Topic.EmailConfirmed`。只在 Yes branch 添加 **Send an email (V2)**：

| Input | Value |
|---|---|
| To | `fatp-operations@tailwindtraders.com` |
| Subject | `Topic.EmailSubject` |
| Body | `Topic.EmailBody` |

No branch：

```text
No email was sent because the destination was not confirmed.
```

分别测试 Yes/No；No branch 的 activity map 不得出现 Outlook call。

## 练习 4 - 创建 Notify FATP Operations

### 任务 4.1 - 创建 Flow contract

打开 **Tools** > **+ Add a tool** > **Agent flow**，确认：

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

### 任务 4.2 - Connector 前验证 Required fields 与 codes

在 trigger 后、Teams 前添加 `Validate incident contract` **Condition**。

Condition 必须要求：

- 六个 inputs 都非 blank；
- `PlantLineCode` 属于准确的 20-item allow list：

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

- `IncidentType` 属于六个 contract values；
- `Priority` 是 `Urgent` 或 `Standard`；
- 只有 `Yield drop` 或 `Safety/ESD event` 对应 `Urgent`。

可用 `Compose` 创建 `ValidPlantLineCodes`、`ValidIncidentTypes`、`ValidPriorities` arrays，再用 `contains(...)` 与 `not(empty(...))` 判断。

Invalid branch 添加 **Respond to the agent**：

```text
The FATP Operations notification was rejected because a required field or code
was invalid. No Teams message was sent.
```

Output name 为 `NotificationResult`。此 branch 不添加 connector。

### 任务 4.3 - Teams 与 Truthful responses

Valid branch：

1. 添加 **Microsoft Teams** > **Post message in a chat or channel**。
2. 选择 exact approved Team/channel。
3. Message：

   ```text
   {ReportID} | {Priority} | {PlantLineCode}
   Incident: {IncidentType}
   SKU: {SKUNumber}
   Details: {IncidentDetails}
   ```

4. 用 trigger Dynamic content 替换 placeholders。
5. 成功后使用 `NotificationResult` 返回：

   ```text
   The FATP Operations notification was sent to the configured Teams channel.
   ```

6. 添加 failure response，设为 Teams failed/timed out/skipped 时运行：

   ```text
   The FATP Operations notification did not complete. No successful delivery is claimed.
   ```

7. 每条 response path 的 **Asynchronous response** 设为 **Off**，保存并 Publish。

### 任务 4.4 - 作为 Agent-selected Tool

1. 将 `Notify FATP Operations` 添加到 **FATP Operations Agent**。
2. 设置：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. 在 Lab 4 Instructions 中使用 `/` 插入 `/Notify FATP Operations`。
4. 测试：

   ```text
   Notify FATP Operations about a yield drop at TW-C2-L2-NET, SKU
   EL-0007. The measured yield is below the approved run threshold.
   ```

5. Activity 必须显示 validation 先于 Teams；取消 confirmation 时不得运行 connector。

## 练习 5 - 创建 Write Line Incident

### 任务 5.1 - 检查并上传 1,500 行 Tracker

1. 将 [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) 上传 OneDrive for Business。
2. 打开并确认：
   - worksheet：`LineIncidents`
   - table：`LineIncidentsTable`
   - table 已有 **1,500 data rows**
   - columns：`ReportID`, `CreatedAt`, `PlantLineCode`, `IncidentType`, `SKUNumber`, `Priority`, `IncidentDetails`, `OwnerEmail`, `Status`
3. 验证后关闭 workbook。

### 任务 5.2 - 创建 Topic-only Flow

创建 Agent flow：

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

在 Excel 前添加：

```text
UserConfirmed is equal to true
```

No branch 返回：

```text
The report was not written because the user did not confirm.
```

No branch 不得调用 Excel。

Yes branch 添加 **Excel Online (Business)** > **Add a row into a table**：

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

`OwnerEmail` 是 tracker ownership field，必须符合 workbook contract。它必须与 direct Outlook 的 `To`（`fatp-operations@tailwindtraders.com`）以及 `Notify FATP Operations` 选用的 approved Team/channel 分开；任何 notification destination 都不是 tracker owner。

成功返回 `The confirmed incident was added to LineIncidentsTable.`；失败返回 `The tracker write failed; no row is confirmed.` Excel blocked/timeouts 时不得声称成功。**Asynchronous response** 保持 Off，保存并 Publish。

### 任务 5.3 - 仅从 Topic 调用

1. 将 `Write Line Incident` 添加到 Agent。
2. **When this tool may be used** 设为 **Only when referenced by topics or agents**。
3. 每个 input 设为 **Custom value**。
4. 在 `Report a line incident` summary 后添加：

   ```text
   Add this incident to LineIncidentsTable?
   ```

5. 保存为 `Topic.UserConfirmed`。
6. 添加 tool，binding：

| Flow input | Topic value |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `PlantLineCode` | `Topic.PlantLineCode` |
| `IncidentType` | `Text(Topic.IncidentType)` |
| `SKUNumber` | `Topic.SKUNumber` |
| `Priority` | `Topic.Priority` |
| `IncidentDetails` | `Topic.IncidentDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |

7. 将 `TrackerResult` 保存为 `Topic.TrackerResult` 并显示。

成功 write 后，workbook 约需 30 秒更新。若 connector timeout 或 UI 尚未刷新，先用 `ReportID` 搜索 `LineIncidentsTable`，确认没有该行才 retry；不得只因尚未刷新而创建 duplicate。

## 练习 6 - Regression 与 Isolation Tests

| Test | 预期 |
|---|---|
| `TW-C2-L2-NET` / `EL-0007` Yield drop | `Urgent`；notification 需 confirmation |
| `TW-C2-L2-NET` / `EL-0007` AOI false reject | `Standard`；Outlook No 不发送 |
| Safety/ESD event | `Urgent`；source/tool failure 如实报告 |
| Notify flow invalid code | Teams 前拒绝，无 connector call |
| Tracker confirmation No | 无 Excel action/row |
| Tracker confirmation Yes | flow success 后只新增一行，且 `OwnerEmail = electronics-ops@tailwindtraders.com` |
| Knowledge-only question | 不运行 Outlook、Teams、Excel |
| Connector blocked | chat 保留 summary，不声称成功 |

同一 conversation 的 cross-line isolation：

1. 完成 `EL-0007` / `TW-C2-L2-NET` report。
2. 不开新 session，再 invoke `Report a line incident`。
3. 创建 `EL-0013` / `TW-S3-L3-PWR` report。
4. 确认第二份 summary 与 payload 只含第二条 line、SKU、details 与 priority。

开启 **Track between topics**，检查 topic-to-flow route 与 connector calls。

## 预期结果

| 检查 | 完成 |
|---|---|
| 复用 Standard 02 exact `PlantLineCode` entity | [ ] |
| 所有 incident fields 都是 `Topic.*` | [ ] |
| Direct Outlook 需要 Yes，并与 flow 完成比较 | [ ] |
| Notify flow 在 Teams 前验证 fields、code、type、priority | [ ] |
| Tracker 已有 1,500 rows 并保留 | [ ] |
| Excel Yes 只新增一行；No 不写入 | [ ] |
| Cross-line reports 不复用旧 values | [ ] |
| Agent、flows、tool references 与 workbook 保留供 Standard 05 | [ ] |

继续 [Standard 05](../../standard-05-multi-agent-a2a/zh-cn/index.md)。
