---
layout: default
title: Standard 04 - EV Launch Operations Agent Workflows（简体中文）
lang: zh-Hans
---

# Standard 04 - EV Launch Operations Agent — Quality Reporting 与 Workflows（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md) · [实验语言](../index.md)

## 关于本实验

在同一个 **`EV Launch Operations Agent`** 中添加 `Report a quality stop` Topic、直接 Outlook 比较、**Notify EV Plant Operations** Flow，以及 OneDrive 上的 1,500 行 Excel Issue tracker。两个 Flow 必须在 Connector 运行前各自拒绝必填字段、Station code 或 Defect code 无效的调用。

- **轨道：**Standard harness、Copilot Studio 经典体验、模块 M04
- **官方实验：**[standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **智能体名称／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **预计时间：**95–120 分钟

## 开始之前

- 使用为您分配的学员帐户执行所有智能体、Teams、Outlook、Flow 与 Excel 操作。
- 仅在准确邮箱可用时，使用获准的 Power Platform 环境、OneDrive for Business、Microsoft Teams 目标与 `automotive-ops@tailwindtraders.com`。
- 确认有权创建／Publish Agent Flows，并使用 **Office 365 Outlook**、**Microsoft Teams** 和 **Excel Online (Business)**。
- 下载 [`Plant-Quality-Issues-Tracker.xlsx`](Plant-Quality-Issues-Tracker.xlsx)。

### 从 Lab 03 继续的检查

- [ ] 主智能体是 `EV Launch Operations Agent` / `evlaunchops`，可通过 Microsoft Authentication 发布到 Teams。
- [ ] HR PDF、三份运营文档、AIAG 来源和 `EV Program Parts Catalog` 均可用。
- [ ] Dataverse Table 有 1,500 行，最后 Control key 是 `EV-1500`。
- [ ] Lab 02 准确 60 个工位的 `PlantStationCode` Entity 可用；不要重新定义。
- [ ] `Employee Plant Context` 与 `Leave pre-check` 仍正常。

### 最多 5 步的补进路径

如果中途加入，最多完成：

1. 打开准确的现有智能体；不存在时才创建 `EV Launch Operations Agent`，Schema 为 `evlaunchops`，并选择 **Authenticate with Microsoft**。
2. 添加 AIAG、HR Guide、三份运营文档和 1,500 行 `EV Program Parts Catalog`。
3. 重建 Lab 02 的 `PlantCode`／60 工位 `PlantStationCode`／`LeaveType` Entities。
4. 恢复 `Employee Plant Context` 和可用的 `Leave pre-check`，并运行一次 HR Regression。
5. Save 并 Publish 基线版本到 Test/Teams；不要创建另一个智能体。

## 练习 1 - 扩展主智能体

1. 在同一环境打开 `EV Launch Operations Agent`。不要创建另一个独立的 Quality-reporting Agent。
2. 在 **Instructions** 后追加：

   ```text
   # Quality-stop reporting
   - Use /Report a quality stop to collect a complete report and calculate its ReportID and Priority.
   - Keep the report station, inputs, email subject/body, confirmation, and connector results in Topic scope for that report run.
   - Reuse the exact Lab 02 PlantStationCode entity; never accept a broader plant/station pattern.
   - Send or write only after the user confirms the exact action and sees the destination or workbook name.
   - Use the returned connector result. Never claim a send or row write that the tool did not confirm.
   - If a connector times out, report the result as unconfirmed; check the run and ReportID before any retry.
   ```

3. 练习 2 创建 Topic 后，再用 `/` 插入实际 `/Report a quality stop` 引用，选择 **Save**。
4. 确认 **Generative orchestration = On**、**Allow ungrounded responses = Off**、**Use information from the Web = Off**。

## 练习 2 - 创建 `Report a quality stop`

1. 创建空白 Topic `Report a quality stop`。Trigger 设为 **The agent chooses**，Description 为：

   ```text
   Use when the user explicitly wants to report, log, or route an EV plant quality stop.
   ```

2. 添加消息：

   ```text
   I will collect the report, show the calculated priority, and ask before any email, notification, or tracker write.
   ```

3. 复用 Lab 02 的 `PlantStationCode`：

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

4. 添加问题，答案全部保存到 **Topic** scope；此报告不要直接使用 `Global.PlantStationCode`：

   | Variable | Prompt／Type |
   |---|---|
   | `Topic.PlantStationCode` | `Enter the combined station code, e.g. TW-A3-BAT-01.`，通过准确 `PlantStationCode` 识别。 |
   | `Topic.DefectType` | Multiple choice，使用下表七个准确值。 |
   | `Topic.VehicleProgram` | User's entire response，例如 `EV-X1`。 |
   | `Topic.IncidentDetails` | User's entire response，1–2 句运营说明。 |
   | `Topic.AffectedUnits` | Number；要求明确值，未知时填 `0`。 |
   | `Topic.FollowUpRequested` | Boolean；`Do you want follow-up by EV Plant Operations?` |

   | 准确 `DefectType` | Priority |
   |---|---|
   | `HV isolation fault` | `Critical` |
   | `Battery thermal event` | `Critical` |
   | `Brake/steering safety issue` | `Critical` |
   | `Torque/traceability gap` | `Urgent` |
   | `Water leak / ingress` | `Urgent` |
   | `Cosmetic / trim defect` | `Standard` |
   | `Other` | `Standard` |

5. 字段无效或为空时最多重试两次，然后结束 Current topic；不要将无效 Defect 自动设为 `Other`。
6. 设置 `Topic.ReportID`：

   ```powerfx
   "AUTO-" & Text(Now(), "mmdd-hhmmss")
   ```

7. 设置 `Topic.Priority`：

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

8. 设置 `Topic.NeedsFollowUp`：

   ```powerfx
   Topic.FollowUpRequested || Topic.Priority = "Critical" || Topic.Priority = "Urgent"
   ```

9. `Topic.ReportID`、`Topic.Priority` 或 Entity 结果为空时停止。显示六个报告值与 Priority，并加入：
   - **Critical：**立即使用工厂 Emergency / Andon 流程。
   - **Urgent：**按 Containment 流程转 Plant Quality。
   - **Standard：**按既定流程记录或分流。

10. 打开新 **Test** 执行：

   ```text
   Report a torque/traceability gap at TW-A2-FINAL-01 for EV-X1. One torque result is absent from the current handoff record. AffectedUnits is 3.
   ```

   预期得到 `AUTO-…`、准确 Station、`Urgent`。

## 练习 3 - 比较明确确认后的 Outlook 直接发送

1. 在智能体 **Tools** 添加 **Office 365 Outlook** > **Send an email (V2)**，设为 **Only when referenced by topics or agents**。
2. 在报告摘要下分别计算 Topic 变量：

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

3. 显示固定收件人 `automotive-ops@tailwindtraders.com`，询问 `Send this quality report by Outlook?`，Boolean 保存为 `Topic.EmailConfirmed`。
4. 仅在 **Yes** 绑定：
   - `To` = 自定义值 `automotive-ops@tailwindtraders.com`
   - `Subject` = `Topic.EmailSubject`
   - `Body` = `Topic.EmailBody`

   **No** 或空白不调用 Outlook。

5. 分别在新会话测试 **No** 与 **Yes**。只有 Connector 结果加上邮箱确认才算已送达。测试 Notification Flow 前先拒绝或停用此分支，避免重复通知。

## 练习 4 - 创建 Flow-side Allow-list

两个 Agent Flows 都必须在 Send 或 Workbook Connector 前独立验证输入；Topic Condition 本身不能防止 Direct tool call。

1. 在两个 Flow 的 Trigger 后立即添加名为 `AllowedStationCodes`、Type 为 **Array** 的 **Initialize variable**。
2. 值设为以下准确 60 项 JSON Array：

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

3. 添加名为 `Required fields and codes valid` 的 **Condition**：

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

4. 再添加第二个 Condition，确认 Priority 与 Defect 映射：
   - Critical Defects → `Critical`。
   - Torque/water Defects → `Urgent`。
   - Cosmetic/Other → `Standard`。
5. **No** 分支只返回 Reject output，不添加 Teams、Outlook 或 Excel Connector。这是 Direct-tool Bypass 防护。

## 练习 5 - 创建 `Notify EV Plant Operations`

1. 在智能体 **Tools** 选择 **+ Add a tool** > **Agent flow**，使用 **When an agent calls the flow** 和 **Respond to the agent**。
2. 将 Flow 命名为 `Notify EV Plant Operations`，添加：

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

3. Trigger 后添加练习 4 的 `AllowedStationCodes` 与两个 Validation Conditions。
4. 再添加 `UserConfirmed = true` Condition；False 返回 `NotificationResult = "Not sent: confirmation was not given."`。
5. 验证通过后才添加 **Microsoft Teams** > **Post message in a chat or channel**。固定准确的 Team／Channel，不让 AI 填写目标。
6. 使用 Trigger fields 构造消息；不要把 Specialist 邮箱设为自动目标。
7. 创建成功／失败 Response：

   | Connector 状态 | `NotificationResult` |
   |---|---|
   | Succeeded | `The configured Teams channel accepted the notification.` |
   | Failed / timed out / skipped | `No notification was confirmed. Check the flow run before retrying.` |

8. 使用同步 Response，**Asynchronous response = Off**。**Save draft** > **Publish**。
9. 在智能体添加／配置 Flow：
   - **Agent may use this tool at any time**
   - **Ask the end user before running = Yes**
   - Inputs 使用 Dynamic fill
10. 在 `Report a quality stop` 中显示准确 Team/Channel 与摘要，将答案保存为 `Topic.NotifyConfirmed`，仅在 **Yes** 调用 Flow；输出保存为 `Topic.NotifyResult` 并如实显示。

即使 Topic Confirmation 被绕过，Flow 仍须拒绝缺字段或代码无效的 Direct agent-tool call。

## 练习 6 - 上传并写入 1,500 行 Excel Tracker

1. 将 `Plant-Quality-Issues-Tracker.xlsx` 上传到获准的 OneDrive for Business。
2. 在 Excel 确认：
   - Worksheet：`PlantQualityIssues`
   - Table：`PlantQualityIssuesTable`
   - 起始记录数：恰好 **1,500 records**
   - Header 顺序：

   ```csv
   ReportID,CreatedAt,PlantStationCode,DefectType,VehicleProgram,Priority,IncidentDetails,OwnerEmail,Status
   ```

3. 创建 Agent Flow `Write Plant Quality Issue`，Inputs 如下；`UserConfirmed` 是 Boolean Gate。

   | Input | Type | Topic binding |
   |---|---|---|
   | `ReportID` | Text | `Topic.ReportID` |
   | `PlantStationCode` | Text | `Topic.PlantStationCode` |
   | `DefectType` | Text | `Text(Topic.DefectType)` |
   | `VehicleProgram` | Text | `Topic.VehicleProgram` |
   | `Priority` | Text | `Topic.Priority` |
   | `IncidentDetails` | Text | `Topic.IncidentDetails` |
   | `UserConfirmed` | Boolean | `Topic.UserConfirmed` |

4. Trigger 后添加练习 4 的 `AllowedStationCodes`、必填／Allow-list 与 Defect-to-priority Validation。
5. 添加 `UserConfirmed = true`。**No** 返回：
   - `TrackerResult = "Not written: confirmation was not given."`
   - `RowWritten = false`
6. **Yes 且验证通过**后添加 **Excel Online (Business)** > **Add a row into a table**，选择准确的 OneDrive Workbook 与 `PlantQualityIssuesTable`。
7. Map 六个 Text inputs、`CreatedAt` 使用 `utcNow()`、`OwnerEmail` 设为 `automotive-ops@tailwindtraders.com`、`Status` 设为 `Open`。
8. 添加同步 Response：

   | Path | Output |
   |---|---|
   | Excel succeeded | `TrackerResult = "The confirmed report was added to PlantQualityIssuesTable."`、`RowWritten = true` |
   | Excel failed/timed out/skipped | `TrackerResult = "The tracker write was not confirmed. Check the run and ReportID before retrying."`、`RowWritten = false` |

9. **Save draft** > **Publish**。将 Flow 设为 **Only when referenced by topics or agents**，并在 `Report a quality stop` 中以 **Custom value** 绑定 Inputs。
10. 另问 Tracker Confirmation，保存为 `Topic.UserConfirmed`。Flow 是 Topic-only，且仍自行检查 Confirmation、字段、Station code 与 Priority。
11. Outputs 保存为 `Topic.TrackerResult`、`Topic.RowWritten`，如实显示；Timeout 不得声称成功。

成功写入一条后，Table 为 1,501 行，因为提供的文件起始有 1,500 条历史记录。如果考虑重试，先在 Workbook 中按完整 `ReportID` 搜索。

## 练习 7 - Regression 与 State Isolation

使用新会话测试，再执行一次同一会话 Regression：

| Test | 预期 |
|---|---|
| `TW-A3-BAT-01` + HV isolation fault | `Critical`；确认前不调用 Tool。 |
| `TW-A2-FINAL-01` + Torque/traceability gap | `Urgent`；可提供 Notify 选项。 |
| `TW-A2-FINAL-01` + Cosmetic / trim defect | `Standard`；不主动通知。 |
| `TW-A3-FINAL-01` | 准确 Station Entity 拒绝；不调用 Connector。 |
| 缺 `VehicleProgram`、Blank ReportID 或 Unknown defect | Flow Rejection；不调用 Teams/Outlook/Excel。 |
| 使用无效 Station、缺少 `AffectedUnits` 或负数 `AffectedUnits` 直接调用 `Notify EV Plant Operations` | Flow 在 Teams 前拒绝。 |
| `UserConfirmed = true` 但 Station 无效，直接调用 `Write Plant Quality Issue` | Flow 在 Excel 前拒绝。 |
| 拒绝 Outlook / Teams / Tracker | 不调用对应 Connector。 |
| 确认一条 Teams 通知 | 一次 Flow run 和一个已核对 Destination。 |
| 确认一条 Tracker 写入 | 一行具有预期 `AUTO-…` ID 和准确值。 |

### 跨工位 State Isolation Regression

在同一会话：

1. 提交完整的 `TW-A3-BAT-01` Torque report，两个外部动作都选 No；
2. 接着提交 `TW-A2-FINAL-01` 的 Cosmetic report。

确认第二条的 `Topic.PlantStationCode`、Subject/Body、Confirmation、Flow Inputs 与 Excel row 只使用 `TW-A2-FINAL-01`；不得沿用第一工位的 `Global.*` 或先前 Email/Body 文本。

## 继续下一实验

保留 `EV Launch Operations Agent`、两个 Flows、Dataverse Table、60-Station Entity 和 OneDrive Workbook。Lab 04 结束时不要删除任何资源。Lab 05 将两个 Specialist Agents 连接到同一主智能体，且只有该实验执行最终清理。
