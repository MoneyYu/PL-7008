---
layout: default
title: Standard 04 - Factory Incident & Escalation Agent（简体中文）
lang: zh-Hans
---

# Standard 04 - Factory Incident & Escalation Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

你将为 Tailwind Traders Electronics Manufacturing BU 创建 **Factory Incident & Escalation Agent**。它按统一字段收集 FATP 事件，根据固定规则确定优先级，并使用两个同步工作流：

1. **Notify FATP Operations**：由生成式编排选用的 agent 工具。
2. **Write Line Incident**：只能从主题显式调用，使用带类型的 **Custom value** 输入。

你还将对比这些可复用工作流和 **Office 365 Outlook** 直连连接器。

- **轨道：**Standard harness，经典体验，模块 M04
- **官方实验：**[standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **预计时间：**100–120 分钟
- **级别：**200

> [!IMPORTANT]
> 本实验不提供实时产线控制、停止出货权限、ESD 放行或安全处置。仅使用虚构培训事件数据，执行操作前核对准确的培训目标。不得向生产用的 Teams、邮件、OneDrive 或 MES 资源写入数据。

## 开始之前

| 完成 | 要求 | 详细信息 |
|---|---|---|
| [ ] | Copilot Studio 经典体验与 **Lab Exercises** 解决方案 | 需具备 Standard harness 创作及 Agent flow 权限。 |
| [ ] | [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) | 包含 `LineIncidentsTable`；将获准的培训副本上传 OneDrive，列检查见任务 5.1。 |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-cn/Peak-Ramp-Playbook.pdf) | 共享的 Peak Ramp 政策。 |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-cn/Line-Execution-Guide.docx) | 共享的产线作业指南。 |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-cn/Peak-Ramp-FAQ.docx) | 共享的常见问题。 |
| [ ] | OneDrive for Business 和 **Excel Online (Business)** | 工作流 2 所必需。 |
| [ ] | 获准的培训 Teams 频道或 Outlook 邮箱 | 验证实际通知所必需。 |

Standard harness 的构建、**Test** 和发布取决于[许可证](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、工作流权限和租户数据策略。若 Outlook、Teams、OneDrive、Excel 或任何连接受阻，请完成聊天路径、使用备用方案，并将受阻集成记录为 **not run**。

## 事件必填字段

按以下固定字段收集事件：

1. `PlantLineCode`
2. `IncidentType`
3. `SKUNumber`
4. `IncidentDetails`

允许的 `IncidentType` 值：

- `Line stop`
- `AOI false reject`
- `Material shortage`
- `Yield drop`
- `Safety/ESD event`
- `Other`

优先级规则：

| IncidentType | Priority |
|---|---|
| `Safety/ESD event` | `Urgent` |
| `Yield drop` | `Urgent` |
| 其他所有类型 | `Standard` |

报告 ID 公式：

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

## 练习 1 - 创建 agent 并添加知识依据

### 任务 1.1 - 创建 agent

1. 在经典体验中打开 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 选择 **Agents** > **+ Create blank agent**。
3. 使用以下设置：

   ```text
   Name: Factory Incident & Escalation Agent
   Schema name: factoryincident
   Solution: Lab Exercises
   Language: English (United States)
   ```

4. 选择 **Create**。

### 任务 1.2 - 添加指令

打开 **Overview** > **Instructions**，粘贴以下内容：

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

选择 **Save**，然后开启新的 **Test** 会话。

### 任务 1.3 - 添加知识

1. 打开 **Knowledge**，上传 `Peak-Ramp-Playbook.pdf`、`Line-Execution-Guide.docx` 和 `Peak-Ramp-FAQ.docx`。
2. 等待所有知识源显示 **Ready**。
3. 在 **Settings** 中，将 **Allow ungrounded responses** 设为 **Off**。
4. 选择 **Save**，开启新的 **Test** 会话并发送：

   ```text
   What is the approved training boundary for Peak Shipment line changes?
   ```

预期：回答引用已上传的来源，不会批准换线。

## 练习 2 - 构建 Report a line incident

### 任务 2.1 - 收集四个字段

1. 打开 **Topics** > **+ Add a topic** > **From blank**。
2. 将主题命名为 `Report a line incident`。
3. 设置触发说明：

   ```text
   Use when a FATP employee wants to report a line stop, AOI false reject,
   material shortage, yield drop, safety/ESD event, or other line incident.
   ```

4. 添加消息：

   ```text
   I'll collect four fields, calculate priority, and ask before writing or notifying.
   ```

5. 添加以下问题：

| 问题 | Identify | 变量 |
|---|---|---|
| `What is the PlantLineCode? (for example, TW-C2-L2-NET)` | User's entire response | `PlantLineCode` |
| `What type of incident is it?` | Multiple choice，使用上述六个允许值 | `IncidentType` |
| `What SKU is affected? Enter N/A if none.` | User's entire response | `SKUNumber` |
| `Describe the incident in one or two sentences.` | User's entire response | `IncidentDetails` |

删除多选问题下自动生成的条件，下一任务将添加一条确定性的优先级规则。

### 任务 2.2 - 生成 ID 并确定优先级

使用 **Set a variable value** 创建 `ReportID`。在 **To value** > **Formula** 中只粘贴以下右侧表达式，不要添加 `Topic.ReportID =`：

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

将 `Priority` 初始化为文本：

```text
Standard
```

添加条件，用 `Text(...)` 将 Choice 值转换为文本后再比较：

```powerfx
Or(
    Text(Topic.IncidentType) = "Safety/ESD event",
    Text(Topic.IncidentType) = "Yield drop"
)
```

在条件为真的分支中将 `Priority` 设为 `Urgent`，并发送：

```text
This report is urgent. A tool notification does not replace the approved plant escalation procedure.
```

选择 **Save**。

### 任务 2.3 - 显示报告

在分支汇合后添加：

```text
Your training incident report is ready.

Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
PlantLineCode: {Topic.PlantLineCode}
Incident type: {Topic.IncidentType}
SKU: {Topic.SKUNumber}
Details: {Topic.IncidentDetails}
```

选择 **Save**，开启新的 **Test** 会话并发送：

```text
Report a yield drop at TW-C2-L2-NET for TT-NET-800G Optical Transceiver. Yield fell below the training threshold for the latest run.
```

预期：报告 ID 以 `MFG-` 开头，且 `Priority = Urgent`。

## 练习 3 - 对比 Outlook 直连连接器

这一步从主题直接调用 **Office 365 Outlook**。这是可选项，可复用性不及练习 4 的工作流。实际发送前，先让测试用户确认；未确认则跳过发送。

### 任务 3.1 - 添加连接器

1. 打开 **Tools** > **+ Add a tool**。
2. 选择 **Office 365 Outlook** > **Send an email (V2)**。
3. 选择获准的培训连接。
4. 将 **When this tool may be used** 设为 **Only when referenced by topics or agents**。
5. 选择 **Save**。

### 任务 3.2 - 构建邮件变量

在主题中添加两个 **Set a variable value** 节点，创建 `Global.EmailSubject` 和 `Global.EmailBody`。在 **Variable properties** 中将 **Usage** 设为 **Global**；在 **To value** > **Formula** 中只粘贴对应的右侧表达式，不要包含赋值语句。

`Global.EmailSubject`：

```powerfx
"[Factory Incident] " & Topic.ReportID & " - " & Topic.Priority &
" - " & Topic.PlantLineCode
```

`Global.EmailBody`：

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

### 任务 3.3 - 调用连接器

在 topic 中先添加 Boolean 问题：

```text
Send this fictional report to the exact approved training mailbox?
```

保存为 `EmailConfirmed`。添加 Condition：仅 `EmailConfirmed = true` 调用 **Send an email (V2)**；No 分支回复：

```text
The report was not sent because you did not confirm the email destination.
```

在 Yes 分支绑定：

| 输入 | Custom value |
|---|---|
| To | 确切的获准培训邮箱，或获准使用的 `example.invalid` 地址 |
| Subject | `Global.EmailSubject` |
| Body | `Global.EmailBody` |

选择 **Save**，分别测试 Yes / No。No 分支不得调用 Outlook；仅在获准连接实际投递后检查收件箱，受阻时不得声称已送达。

## 练习 4 - 工作流 1：用 agent 工具发送通知

### 任务 4.1 - 创建工作流

1. 打开 **Tools** > **+ Add a tool** > **Agent flow**。
2. 确认以下结构：

   ```text
   When an agent calls the flow
   -> (notification action)
   -> Respond to the agent
   ```

3. 添加触发器输入：

| 名称 | 类型 | 提供给 AI 的说明 |
|---|---|---|
| `ReportID` | Text | 以 `MFG-` 开头的完整事件 ID |
| `PlantLineCode` | Text | 准确的工厂和产线代码 |
| `IncidentType` | Text | 六个获准事件类型之一 |
| `SKUNumber` | Text | 受影响的虚构 SKU，或 `N/A` |
| `Priority` | Text | `Urgent` 或 `Standard` |
| `Summary` | Text | 一至两句事件摘要 |
| `NeedsFollowUp` | Boolean | 只有用户要求跟进或事件为 `Urgent` 时才为 `true` |
| `AffectedUnits` | Number | 估计受影响的虚构件数；未知时为 0 |

4. 将工作流命名为：

   ```text
   Notify FATP Operations
   ```

5. 选择 **Save draft**。

### 任务 4.2 - 添加 Teams 操作和同步响应

1. 添加 **Microsoft Teams** > **Post message in a chat or channel**。
2. 只选择获准的培训团队和频道。
3. 编写消息：

   ```text
   {ReportID} | {Priority} | {PlantLineCode}
   {IncidentType} | {SKUNumber}
   {Summary}
   Follow-up requested: {NeedsFollowUp}
   Affected units: {AffectedUnits}
   Training data only; not a release or safety authorization.
   ```

4. 用触发器的 **Dynamic content** 替换各占位符。
5. 在 Teams 操作成功后运行的 **Respond to the agent** 中，添加 Text 输出 `NotificationResult`：

   ```text
   The training incident notification was sent to the approved training channel.
   ```

6. 在 response action 设置中确认 **Asynchronous response = Off**，整个工作流必须在 **100 秒**内响应。
7. 在 Teams action 旁添加第二个 **Respond to the agent** failure path，将 **Run after** 设为 Teams `has failed`、`has timed out` 或 `is skipped` 时运行，回复：

   ```text
   The notification did not complete. No successful delivery is claimed; ask the trainer to inspect the flow run.
   ```

   此 failure path 的 Text output 名称也必须是 `NotificationResult`，让所有响应路径保持相同 tool output schema。

8. 选择 **Save draft** > **Publish**，确认工作流为 **Ready**。成功和失败路径都必须同步，并在 **100 秒**内完成。

### 任务 4.3 - 添加并引用 agent 工具

1. 在 agent 中添加此工作流作为工具。
2. 配置：

| 设置 | 值 |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. 选择 **Save**。
4. 更新指令，用 `/` 插入实际的工具引用：

   ```text
   Use /Notify FATP Operations after a complete report when the user requests
   notification or Priority is Urgent. Ask for confirmation. Do not infer a
   destination and do not claim success until the flow responds.
   ```

5. 选择 **Save**，开启新会话。

测试：

```text
Report a safety/ESD event at TW-S3-L3-PWR, SKU TT-PWR-48V-DC, details: an ESD workstation alarm remained active during a fictional training run. Notify operations.
```

确认 **Activity map** 中有工作流调用，返回了 `NotificationResult`，且只有指定的获准培训频道收到了虚构内容。

## 练习 5 - 工作流 2：写入 OneDrive Excel 跟踪表

### 任务 5.1 - 上传并检查工作簿

1. 将 [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) 的获准培训副本上传到你的 OneDrive。
2. 打开工作簿并确认：
   - 工作表：`LineIncidents`
   - Excel 表：`LineIncidentsTable`
   - 本工作流要求的列：`ReportID`、`CreatedAt`、`PlantLineCode`、`IncidentType`、`SKUNumber`、`Priority`、`IncidentDetails`、`OwnerEmail`、`Status`
3. 在 `LineIncidentsTable` 中确认以下九列完全存在：`ReportID`、`CreatedAt`、`PlantLineCode`、`IncidentType`、`SKUNumber`、`Priority`、`IncidentDetails`、`OwnerEmail`、`Status`。如果下载文件被修改或列不符，请停止集成并重新生成本实验提供的文件；不要在共享或生产工作簿中重建架构。
4. 保存并关闭培训工作簿，再配置连接器。

### 任务 5.2 - 创建 Write Line Incident

1. 再创建一个 **Agent flow**。
2. 确认存在 **When an agent calls the flow** 和 **Respond to the agent**。
3. 添加带类型的输入：

| 输入 | 类型 |
|---|---|
| `ReportID` | Text |
| `PlantLineCode` | Text |
| `IncidentType` | Text |
| `SKUNumber` | Text |
| `Priority` | Text |
| `IncidentDetails` | Text |
| `UserConfirmed` | Boolean |
| `AffectedUnits` | Number |

4. 将工作流命名为 `Write Line Incident`。
5. 选择 **Save draft**。

### 任务 5.3 - 实现 Yes 和 No 分支

1. 在 Excel 操作前，将 `TrackerResult` 和 `Validation` 初始化为值为空的 **String** 变量。
2. 添加条件：`UserConfirmed is equal to true`，其中 `true` 是布尔值。
3. 在 **No** 分支中：
   - 将 `TrackerResult` 设为 `The report was not written because the user did not confirm.`。
   - 将 `Validation` 设为 `No row was added.`。
   - 不添加 Excel 操作。
4. 在 **Yes** 分支中，添加 **Excel Online (Business)** > **Add a row into a table**。
5. 选择 **OneDrive for Business**、准确的培训工作簿，以及 `LineIncidentsTable`。
6. 只映射六个工作簿字段：`ReportID`、`PlantLineCode`、`IncidentType`、`SKUNumber`、`Priority`、`IncidentDetails`。Choice 值使用 `Text(Topic.IncidentType)` 转为 Text；`UserConfirmed` 只控制分支，`AffectedUnits` 只作 Number 输入，两者没有工作簿列。
7. 设置生成的列：

| 列 | 值 |
|---|---|
| `CreatedAt` | `utcNow()` |
| `OwnerEmail` | 获准的培训值，例如 `factory-ops@example.invalid` |
| `Status` | `Open` |

8. Excel 操作成功后：
   - 将 `TrackerResult` 设为 `The confirmed report was added to LineIncidentsTable.`。
   - 将 `Validation` 设为 `One row was added.`。
9. 两个分支汇合后，在 **Respond to the agent** 中配置两个 Text 输出：
   - `TrackerResult` = 变量 `TrackerResult`
   - `Validation` = 变量 `Validation`
10. 将 response action 的 **Asynchronous response** 设为 **Off**，要求在 **100 秒**内完成。
11. 在 Excel action 旁添加 failure **Respond to the agent**，当 Excel failed/timed out 时回复：

   ```text
   The tracker write failed. No row was confirmed.
   ```

   在 failure response 同时设置两个 outputs：
   - `TrackerResult` = `The tracker write failed.`
   - `Validation` = `No row was confirmed.`

12. 选择 **Save draft** > **Publish**。

两个分支都必须返回实际结果的同步响应。No 分支绝不能暗示 Excel 已更新；Excel 操作失败时也不得返回已写入的成功结果。

### 任务 5.4 - 先创建主题变量，再绑定工具

在 `Report a line incident` 的摘要之后：

1. 添加 Boolean 问题：

   ```text
   Add this fictional report to the training Line Incidents Tracker?
   ```

   保存为 `UserConfirmed`。

2. 添加 Number 问题：

   ```text
   How many units might be affected? Enter 0 if unknown.
   ```

   保存为 `AffectedUnits`。

3. 选择 **Save**，确保在注册和绑定工具前变量已存在。

### 任务 5.5 - 绑定并调用仅限主题的工具

1. 将 `Write Line Incident` 添加为工具。
2. 配置：

| 设置 | 值 |
|---|---|
| When this tool may be used | Only when referenced by topics or agents |
| Ask the end user before running | No；主题中已有明确的 Yes/No 确认 |
| Fill using | 每个输入均为 Custom value |

3. 选择 **Save**。不要将此工具加入 agent 指令供生成式编排调用。
4. 重新打开主题，在两个问题下方选择 **Add a tool** > `Write Line Incident`。
5. 绑定以下值。对于 `IncidentType`，使用 **Formula** 并只输入右侧的 `Text(Topic.IncidentType)`，不要把 Choice 值原样传给 Text 输入。

| 工具输入 | Topic 来源 |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `PlantLineCode` | `Topic.PlantLineCode` |
| `IncidentType` | `Text(Topic.IncidentType)` |
| `SKUNumber` | `Topic.SKUNumber` |
| `Priority` | `Topic.Priority` |
| `IncidentDetails` | `Topic.IncidentDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |
| `AffectedUnits` | `Topic.AffectedUnits` |

6. 在工具操作的 **Outputs** 中，将 `TrackerResult` 保存到 `Topic.TrackerResult`，将 `Validation` 保存到 `Topic.TrackerValidation`。
7. 在消息中显示两个实际输出：

   ```text
   {Topic.TrackerResult}
   {Topic.TrackerValidation}
   ```

8. 选择 **Save**。

开启新会话并用 **Yes** 运行一次，确认只新增一行且消息使用成功输出。再开启新会话，用 **No** 运行一次，确认没有新增行且消息使用 No 分支的输出。

## 练习 6 - 验证并对比

每项测试都开启新的会话。

| 测试 | 预期 |
|---|---|
| `Yield drop` | 优先级为 `Urgent`；确认后可以运行通知工作流。 |
| `Safety/ESD event` | 优先级为 `Urgent`。 |
| `AOI false reject` | 优先级为 `Standard`。 |
| `Material shortage` | 优先级为 `Standard`。 |
| 跟踪表确认选 `No` | 不新增 Excel 行；返回 No 分支输出。 |
| 跟踪表确认选 `Yes` | 恰好新增一行，且字段完整。 |
| 只问知识问题 | 不运行工作流；回答引用公司知识。 |
| 连接器不可用 | 摘要保留在聊天中，集成记录为 **not run**。 |

保持 **Track between topics** 打开，核对主题到工作流的路径；用 **Activity map** 检查生成式工具的调用路径。

## 完成检查

| 检查项 | 完成 |
|---|---|
| 已准确收集四个必填字段 | [ ] |
| `MFG-` 公式和 `Urgent`／`Standard` 规则正确 | [ ] |
| 已对比 Outlook 直连和可复用工作流 | [ ] |
| `Notify FATP Operations` 是同步响应的 agent 工具 | [ ] |
| `Write Line Incident` 从主题调用并使用 **Custom value** | [ ] |
| Text、Number 和 Boolean 均以正确类型传入 | [ ] |
| Yes 写入一行，No 不写入 | [ ] |
| 没有把受阻操作误报为成功 | [ ] |

## 备用方案与清理

如果 Outlook 或 Teams 受阻，在聊天中保留完整摘要并将通知记录为 **not run**。如果 Excel 受阻，仍可运行确认问题并保留如实说明的摘要，但不得声称已写入跟踪表。如果 Agent flow 受阻，只在实验记录中比较预期的输入和输出。

只删除你在本次实验中创建的两个测试工作流、工具引用、上传的培训工作簿和 agent。使用培训环境中显示的确切名称或 ID，绝不删除共享或生产资源。
