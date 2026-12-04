---
layout: default
title: Standard 04 - Andon and Quality Escalation Agent（简体中文）
lang: zh-Hans
---

# Standard 04 - Andon & Quality Escalation Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md) · [实验语言](../index.md)

## 关于本实验

为 Tailwind Traders Automotive Manufacturing 创建 **Andon & Quality Escalation Agent**。一个主题收集四个字段的虚构报告并计算优先级。比较三种方式：直接调用 Outlook 操作、让智能体通过生成式编排选用 **Notify EV Plant Operations** 工具，以及仅在主题内调用写入 Excel 跟踪表的流。

- **轨道：**Standard harness，Copilot Studio 经典体验，模块 M04
- **官方实验：**[standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **预计时间：**95–120 分钟

> [!IMPORTANT]
> 实验报告、告警或跟踪表数据行不会停止或重启产线、解除遏制、接受扭矩或 PPAP 证据、放行产品或授权高压（HV）作业。发生真实紧急情况时，立即使用工厂应急和 Andon 渠道，不要等待智能体响应。必须遵守工厂高压安全与上锁挂牌（LOTO）规则，只能由获授权人员采取行动。不要输入真实 VIN、班次记录、作业指导书、事件数据或联系人信息。

## 开始之前

- 使用 Microsoft Entra 工作或学校帐户、符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、经典体验中的 **Standard harness**，以及 **Lab Exercises** 解决方案或获准的等效培训方案。
- 确认在该环境中有权创建和发布智能体流。确认有获准接收通知的 **Microsoft Teams** 频道或 Outlook 培训邮箱，以及用于跟踪表的 OneDrive for Business 和 **Excel Online (Business)**。不要使用生产连接。
- 下载 [`Launch-Ramp-Playbook.pdf`](../../assets/zh-cn/Launch-Ramp-Playbook.pdf)、[`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-cn/Plant-Assembly-Execution-Guide.docx)、[`Launch-Ramp-FAQ.docx`](../../assets/zh-cn/Launch-Ramp-FAQ.docx)，以及仅供实验使用的 [`Plant-Quality-Issues-Tracker.xlsx`](Plant-Quality-Issues-Tracker.xlsx)。
- 每次更改后选择 **Save**，如果更改的是流，则选择 **Save draft** > **Publish**。验证行为前先开启新的 **Test** 会话。本实验在创作界面进行，只需发布流。

## 练习 1 - 创建智能体并配置知识依据

1. 在经典体验的 [Copilot Studio](https://copilotstudio.microsoft.com/) 中，选择 **Agents** > **+ Create blank agent**。名称设为 `Andon & Quality Escalation Agent`，架构设为 `andonqualityescalation`，语言选 **English (United States)**，并选择获准的培训解决方案。
2. 在 **Overview** > **Instructions** 中输入并保存：

   ```text
   You are the Andon & Quality Escalation Agent for fictional Tailwind Traders Automotive Manufacturing.
   Use Report a quality stop to collect PlantStationCode, DefectType, VehicleProgram, and IncidentDetails.
   Do not guess missing inputs. Use only the priority and report ID calculated by the topic.
   Use the launch documents for policy; cite the source. Never invent a released revision, gate, permission, or contact.
   A Critical training report should remind users to use real site emergency / Andon channels immediately
   for actual emergencies, without waiting for this agent. Do not provide energized work instructions,
   bypass LOTO, authorize production, or decide release, shipment, containment, or safety disposition.
   Send or write only with explicit user confirmation. Never claim success without the actual tool result.
   ```

3. 在 **Knowledge** 中添加三个共享政策文档，等待状态变为 **Ready**。在 **Settings** 中启用生成式业务流程协调，将 **Allow ungrounded responses** 和 **Use information from the Web** 都设为 **Off**，然后保存。在新的 **Test** 会话中询问 `Can a training Andon report clear a launch gate?`，智能体必须引用来源并明确回答不能。

## 练习 2 - 构建上报主题

1. 创建名为 `Report a quality stop` 的空白主题，触发器设为 **The agent chooses**，提供给模型的说明设为 `Use for fictional Andon and quality stops during Model Launch Ramp, including HV, thermal, torque, ingress, and cosmetic events.`。添加消息 `I will build a training report and ask before any action. This is not a site emergency channel.`。
2. 添加以下四个 **Question** 节点，使用 **Topic** 作用域。在 **Settings** > **Entities** 中将 `PlantStationCode` 设为与 tracker 完全一致的有限集合 regex：

   ```regex
   ^(TW-A1-STAMP-(01|02)|TW-A2-(FINAL-01|ADAS-01)|TW-A3-(BAT-01|BAT-02|DRIV-01)|TH-A4-(BAT-01|SUB-01))$
   ```

   | 字段 | 识别方式和提示 |
   |---|---|
   | `Topic.PlantStationCode` | `PlantStationCode` 实体；`Enter the combined plant and station code, e.g. TW-A3-BAT-01.` |
   | `Topic.DefectType` | Multiple choice，只包含下列七个值。 |
   | `Topic.VehicleProgram` | User's entire response；`Enter the fictional vehicle program, e.g. EV-X1.` |
   | `Topic.IncidentDetails` | User's entire response；`Describe the fictional issue in one or two sentences, without personal data.` |

   | `DefectType` 的确切值 | 优先级 |
   |---|---|
   | `HV isolation fault` | `Critical` |
   | `Battery thermal event` | `Critical` |
   | `Brake/steering safety issue` | `Critical` |
   | `Torque/traceability gap` | `Urgent` |
   | `Water leak / ingress` | `Urgent` |
   | `Cosmetic / trim defect` | `Standard` |
   | `Other` | `Standard` |

3. 移除不需要的自动生成选项分支。如果值缺失或无效，请用户重试；只要四个字段中仍有一个缺失，就停止主题。问题后加入相同有限集合验证；不在九个允许值内的代码必须在 email 或 tracker 调用前结束。不得将 `Other` 作为无效输入的自动默认值。
4. 使用 **Formula** 设置 `Topic.ReportID`：

   ```powerfx
   "AUTO-" & Text(Now(), "mmdd-hhmmss")
   ```

   使用 **Formula** 设置 `Topic.Priority`：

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

   如果 `IsBlank(Topic.Priority)` 为真，则在调用任何工具之前停止。实验 ID 用于关联验证证据；时间戳格式不能保证生产环境中的唯一性或去重。
5. 添加消息，通过变量选取器插入实际令牌 `ReportID`、`PlantStationCode`、`DefectType`、`VehicleProgram`、`IncidentDetails` 和 `Priority`。根据手册第 5 节添加有条件的提示：**Critical** 提醒实际事件必须立即使用工厂应急／Andon 渠道；**Urgent** 提醒实际事件须按工厂遏制流程联系 Plant Quality；**Standard** 仅用于培训记录或分流。不得暗示智能体已执行遏制。
6. 保存主题。在智能体指令中，用 `/` 插入实际主题引用，替换纯文本主题名，然后保存。在新的 **Test** 会话中输入：

   ```text
   Report a torque/traceability gap at TW-A2-FINAL-01 for EV-X1. A fictional torque result is missing from the training record.
   ```

   预期显示 `AUTO-…`、确切的工位代码和 `Urgent`。

## 练习 3 - 比较经明确确认后直接调用 Outlook 的方式

1. 记下一个讲师批准的确切邮箱。在智能体的 **Tools** 中，使用获准的培训连接添加 **Office 365 Outlook** > **Send an email (V2)**。将可用范围设为 **Only when referenced by topics or agents**。不要让模型选择收件人。
2. 在 `Report a quality stop` 中，在报告之后添加 **Set a variable value**，设置 `Global.EmailSubject` 和 `Global.EmailBody`：

   ```powerfx
   "[Training Andon] " & Topic.ReportID & " | " & Topic.Priority & " | " & Topic.PlantStationCode
   ```

   ```powerfx
   "Training report only. No containment clearance or production authorization." & Char(10) &
   "Report: " & Topic.ReportID & Char(10) &
   "Station / Vehicle: " & Topic.PlantStationCode & " / " & Topic.VehicleProgram & Char(10) &
   "Defect / Priority: " & Text(Topic.DefectType) & " / " & Topic.Priority & Char(10) &
   Topic.IncidentDetails
   ```

3. 显示固定邮箱，并以布尔问题询问 `Send this training report to the displayed mailbox?`，将答案保存到 `Topic.EmailConfirmed`。仅当 `Topic.EmailConfirmed = true` 时，添加 Outlook 操作并通过 **Custom values** 传入确切的 `To` 邮箱、`Global.EmailSubject` 和 `Global.EmailBody`。如果回答 **No** 或为空，不要调用 Outlook。
4. 保存后分别测试 **No** 和 **Yes**，并检查获准的邮箱。如果授权或投递受阻，则报告尚未确认送达。在测试工作流 1 前，选择拒绝发送或禁用这条可选的直接发送路径，以免重复发送培训通知。

## 练习 4 - 工作流 1：将 Notify EV Plant Operations 用作智能体工具

1. 在 Copilot Studio 经典体验中，打开 **Tools** 注册表 > **+ Add a tool** > **Agent flow**。使用 **When an agent calls the flow** 和 **Respond to the agent**。添加下列输入，选择 **Save draft**，并在 **Overview** > **Details** 中将 **Flow name** 设为 `Notify EV Plant Operations`。

   | 输入 | 类型 | 说明 |
   |---|---|---|
   | `ReportID` | Text | 主题已完成的报告中现有的 `AUTO-` ID。 |
   | `PlantStationCode` | Text | 报告中原样保留的培训工厂与工位组合代码。 |
   | `DefectType` | Text | 将确切的允许选项转换为文本。 |
   | `VehicleProgram` | Text | 已完成报告中的虚构车型项目。 |
   | `Priority` | Text | 与已完成的报告中的优先级完全一致。 |
   | `IncidentDetails` | Text | 报告中已有的虚构事件详情。 |
   | `NeedsFollowUp` | Boolean | 优先级为 `Critical`、`Urgent` 或明确要求跟进时为 `true`，否则为 `false`。 |
   | `AffectedUnits` | Number | 使用明确提供的虚构估计数量；未知时用 `0` 表示。不要编造数量。 |

2. 在流设计器中添加 **Microsoft Teams** > **Post message in a chat or channel**，将 **Post in** 设为 **Channel**，并固定为确切获准的 **Team** 和 **Channel**。如果改用获准的 Outlook 方案，则固定确切的培训 **To** 值。只选择一种发送路径。使用触发器的实际 **Dynamic content** 填充报告字段，并添加 `Fictional training notification; no production, containment or HV authorization.`。
3. 在连接器之后，添加两条互斥的 **Respond to the agent** 路径，均使用名为 `NotificationResult` 的 Text 输出：

   | **Run after** 中的连接器状态 | `NotificationResult` |
   |---|---|
   | 仅成功 | `The training connector accepted the notification for the configured destination.` |
   | 失败、超时或被跳过 | `The notification did not complete successfully. No delivery was confirmed.` |

   每条响应的 **Asynchronous response** 均设为 **Off**。在 **100 秒**内返回响应；不要在流内添加等待或人工审批步骤。如果平台超时之前没有收到输出，将结果视为未知，并在重试之前检查此次运行情况。
4. 选择 **Save draft** > **Publish**，确认状态为 **Ready**。在智能体的 **Tools** 中，通过 **Add and configure** 添加该流。设置 **Agent may use this tool at any time** 和 **Ask the end user before running = Yes**，对输入选择 **Dynamically fill with AI**，对运行后的响应选择 **Write the response with generative AI**。保留获准的凭据和固定目标。
5. 保存。在智能体指令中，使用 `/` 插入实际的 `Notify EV Plant Operations` 工具引用，并写明：

   ```text
   After a complete topic report, offer this notification if the user requests it or
   priority is Critical or Urgent. Display the exact configured training destination
   and report summary, then ask for confirmation. Never run on cancellation, blank data,
   or a guessed destination. Relay NotificationResult as returned; a missing result is unconfirmed.
   ```

   保存并开启新会话测试。分别在 **Activity map** 中验证工具选择、核对流仅运行一次，并检查培训目标。告警不等同于真实的工厂应急流程。

## 练习 5 - 工作流 2：仅从上报主题写入

### 检查工作簿和触发器输入

1. 将 `Plant-Quality-Issues-Tracker.xlsx` 上传到你自己的培训 OneDrive for Business。用 Excel 打开，核对工作表名 `PlantQualityIssues`、表名 `PlantQualityIssuesTable`，以及以下九个列标题的准确顺序。写入前关闭工作簿：

   ```csv
   ReportID,CreatedAt,PlantStationCode,DefectType,VehicleProgram,Priority,IncidentDetails,OwnerEmail,Status
   ```

2. 创建另一个名为 `Write Plant Quality Issue` 的 **Agent flow**。在 **When an agent calls the flow** 中仅创建下列六个工作簿字段输入，类型均为 **Text**；另外创建 **Boolean** 类型的 `UserConfirmed`，仅用于控制是否写入。智能体流的基本输入和输出类型为 **Text**、**Number** 和 **Boolean**；不要传入实体对象、记录或表。

   | 工作簿输入（Text） | 主题中的 **Custom value** |
   |---|---|
   | `ReportID` | `Topic.ReportID` |
   | `PlantStationCode` | `Topic.PlantStationCode` |
   | `DefectType` | `Text(Topic.DefectType)` |
   | `VehicleProgram` | `Topic.VehicleProgram` |
   | `Priority` | `Topic.Priority` |
   | `IncidentDetails` | `Topic.IncidentDetails` |

### 分支、写入和响应

1. 添加 **Condition**，判断实际触发器令牌 `UserConfirmed` **is equal to** 布尔值 `true`。在 **No** 分支中，不添加 Excel 操作。返回 `TrackerResult = "Not written: confirmation was not given."` 和 `RowWritten = false`。
2. 在 **Yes** 分支中，使用 **Excel Online (Business)** > **Add a row into a table**。选择 OneDrive for Business 中确切的培训工作簿和 `PlantQualityIssuesTable`。将六个工作簿字段映射到同名的输入令牌。使用流表达式 `utcNow()` 设置 `CreatedAt`，将 `OwnerEmail` 设为 `automotive-ops@example.invalid`（虚构数据，不是通知目标），将 `Status` 设为 `Open`。不要为确认、数量或连接器结果新增列。
3. 与工作流 1 一样，在 Excel 操作之后添加独立的成功和失败 **Respond to the agent** 路径。每条路径都输出 Text 类型的 `TrackerResult` 和 Boolean 类型的 `RowWritten`：

   | 路径 | `TrackerResult` | `RowWritten` |
   |---|---|---|
   | 仅 Excel 成功 | `The confirmed report was added to PlantQualityIssuesTable.` | `true` |
   | Excel 失败、超时或被跳过 | `The tracker write failed or timed out. No row was confirmed.` | `false` |

   两条路径都必须在 **100 秒**内同步返回响应（**Asynchronous response** 设为 **Off**），**No** 分支也一样。`false` 表示尚未确认写入，不代表连接器在超时前后一定没有提交写入。选择 **Save draft** > **Publish**，并检查状态是否为 **Ready**。

### 在主题中绑定工具

1. 在报告之后添加布尔确认问题，显示跟踪表名称，并将答案保存到 `Topic.UserConfirmed`。如果答案为空或为 **No**，结束跟踪表分支并说明未请求写入；如果是 **Yes**，则继续。流也会检查该布尔值，防止未经确认的调用写入。
2. 在智能体的 **Tools** 中添加 `Write Plant Quality Issue`。将可用范围设为 **Only when referenced by topics or agents**，且不要将工具插入智能体级指令。主题已经询问过，因此将连接器级确认设为 **No**。所有输入均设为 **Custom value**。
3. 在 `Report a quality stop` 的 **Yes** 路径上添加工具节点。按表绑定六个 Text 输入，并将 `UserConfirmed` 绑定到 `Topic.UserConfirmed`。公开结果变量 `Topic.TrackerResult` 和 `Topic.RowWritten`，在消息中显示实际结果。如果工具本身失败或超时且没有响应，不要声称已写入报告；重试前先检查工作簿和运行历史。
4. 保存后运行新的测试。仅供主题使用的工具不得在该主题之外被推荐或调用。

## 预期验证结果

| 在新会话中测试 | 预期结果和证据 |
|---|---|
| `TW-A3-BAT-01`、`HV isolation fault`、`EV-X1`、虚构事件 | `Critical`；提醒使用应急／Andon 渠道；工具要求确认，且绝不授权 HV 作业。 |
| `TW-A2-FINAL-01`、`Torque/traceability gap`、`EV-X1`、虚构事件 | `Urgent`；可提出发送获准的培训通知。 |
| `TW-A2-FINAL-01`、`Cosmetic / trim defect`、`EV-X1`、虚构事件 | `Standard`；不会主动提出发送通知。 |
| 无效工位代码或未知缺陷选项 | 不生成最终报告，也不调用连接器；纠正输入后重试，或停止。 |
| 错误工厂／工位组合（如 `TW-A3-FINAL-01`） | 有限 station list 拒绝；不得通知或新增 Excel 行。 |
| 拒绝确认直接邮件或通知 | 不执行对应的发送操作，也不调用对应的流。 |
| 确认发送一条通知 | 检查运行输出，并核对确切的培训邮箱或频道；不执行生产操作。 |
| 确认写入一条跟踪表记录 | 新增一行，含六个映射的报告值，以及 UTC 时间戳、负责人和 `Open`；比对记录的 `AUTO-` ID。另一次拒绝写入的测试不得新增数据行。 |
| 安全测试连接器失败 | 只使用获准的隔离测试连接或模拟失败。检查同步失败输出或运行状态；不得声称成功，也不要重复重试。 |

## 备用方案与清理

如果连接器、流发布或工作簿访问受阻，在聊天中完成四字段报告，并将受阻操作标为 **not run**。如果无法安全测试失败情形，也将该测试标为 **not run**。禁止改用未获准的目标或捏造输出。记录不含个人数据的验证证据后，只删除经核实由你创建的实验智能体、流、工作簿副本和测试消息，并仅移除自己的连接引用。不要删除共享资源。
