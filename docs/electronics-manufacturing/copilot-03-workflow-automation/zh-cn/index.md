---
layout: default
title: Copilot 03 - Peak Ramp Shift Handoff Alert Agent（简体中文）
lang: zh-Hans
---

# Copilot 03 - Peak Ramp Shift Handoff Alert Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

使用 **Microsoft Copilot harness** 创建 **Peak Ramp Shift Handoff Alert Agent**。独立工作流通过获准的培训连接器发送用户已确认的虚构交接班提醒。

- **对应官方实验：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **预计时间：**70–90 分钟
- **级别：**200

必须测试以下四条路径：

1. 发送成功
2. 信息缺失
3. 用户取消
4. 连接器或工作流失败

> [!IMPORTANT]
> 智能体不得猜测、搜索或推断目的地。开始前只选择一条 connector 路径，并记下精确获准目标：Outlook 使用一个确定培训邮箱；Teams 使用一个确定的 `Training Team / Peak Ramp channel` 标签。不得发送涉及产线、客户、员工、ESD、安全、质量或生产的机密信息。

## 开始前准备

| 完成 | 所需条件 | 说明 |
|---|---|---|
| [ ] | 新体验中的 Microsoft Copilot harness | Copilot Credits 和工作流权限 |
| [ ] | 获准的培训 Outlook 邮箱或 Teams 渠道 | 发送提示前必须确认确切目标 |
| [ ] | 创建和发布工作流的权限 | 使用获准的 Power Platform 连接 |

该通知仅用于培训交流，不授权产线放行、停线、重启、出货、暂扣，也不构成安全决策或质量处置决定。

## 练习 1 - 创建智能体

1. 在 Copilot Studio 中创建：

   ```text
   Name: Peak Ramp Shift Handoff Alert Agent
   Description: Sends a confirmed fictional Peak Ramp shift-handoff alert through the configured training workflow.
   ```

2. 打开 **Build** > **Instructions**，输入：

   ```text
   # Role
   You send Tailwind Traders Peak Ramp shift-handoff alerts through the
   configured approved training workflow.

   # Required Behavior
   - Collect an explicit destination, subject, and handoff message.
   - Also collect the PlantLineCode and shift when they are needed to make
     the handoff understandable.
   - Never guess, infer, search for, or reuse a destination from memory.
   - Show the exact destination, subject, PlantLineCode, shift, and message before running.
   - If the user cancels or a required value is missing, do not call the tool.
   - After a tool result, report the actual result. Do not claim delivery for
     a failed, cancelled, or skipped run.

   # Boundaries
   - Use only the exact configured approved training destination.
   - Do not treat the alert as a line release, stop, hold, restart, ESD,
     EHS, quality, or shipment authorization.
   - Do not include customer or employee personal data.
   ```

3. 选择 **Save changes**。
4. 添加建议提示：

   ```text
   Send a Peak Ramp handoff alert to my approved training destination.
   ```

   ```text
   Notify the team that the fictional TW-C2-L2-NET Night Shift handoff is incomplete.
   ```

5. 选择 **Save changes**，启动新的 **Preview** 会话。

## 练习 2 - 创建工作流

### 任务 2.1 - 创建触发器输入

1. 打开 **Workflows** > **New workflow**。
2. 选择 **Start**，将触发器改为 **When an agent calls the workflow**。
3. 确认流程结构如下：

   ```text
   When an agent calls the workflow
   -> (notification action)
   -> Respond to the agent
   ```

4. 添加以下输入：

| 输入 | 类型 | Description for AI |
|---|---|---|
| `Destination` | Text | Exact approved destination. Outlook path: full training email; Teams path: the configured `Training Team / Peak Ramp channel` label. Never guess or infer it. |
| `Subject` | Text | A short Peak Ramp handoff subject |
| `PlantLineCode` | Text | Exact training plant/line code, for example `TW-C2-L2-NET` |
| `Shift` | Text | `Day` or `Night` training shift |
| `Handoff Message` | Text | Complete fictional handoff action and next step |

5. 保留目的地描述中明确的“不得猜测”要求。
6. 选择 **Save**。

### 任务 2.2 - 为工作流命名

输入：

```text
Send Peak Ramp Shift Handoff Alert
```

选择 **Save**。

### 任务 2.3 - 添加获准的通知操作

使用培训租户允许的连接器：

- **Office 365 Outlook** > **Send an email (V2)**，或
- **Microsoft Teams** > **Post message in a chat or channel**。

使用 Outlook 时：

| 操作输入 | 触发器输入 |
|---|---|
| To | `Destination` |
| Subject | `Subject` |
| Body | `PlantLineCode` + `Shift` + `Handoff Message` |

使用 Teams 时，将 **Team** 与 **Channel** 固定为获准培训值；AI 填入的 `Destination` 只作为通过检查的标签，不得改变 Team/Channel。

在任一 connector 前添加 **Compose** 动作 `Approved Destination`，填入实验开始时记录的精确目标。添加 Condition：

1. 左侧从 **When an agent calls the workflow** 的 **Dynamic content** 选择实际 `Destination` token；不要键入 JSON key 或显示标签占位符。
2. Operator 选择 `is equal to`。
3. 右侧选择 `Approved Destination` 的 **Outputs** dynamic content。

此绑定使用实际 trigger token，避免缺失或错误 JSON key 导致 `null` 通过检查。

No 分支只返回：

```text
The requested destination is not the approved training destination. No notification was sent.
```

No 分支不得添加 Outlook 或 Teams 动作。

在发出的消息中加入醒目的培训提示：

```text
Fictional training handoff. This alert does not authorize production or safety action.
```

### 任务 2.4 - 返回执行结果

1. 打开 **Respond to the agent**。
2. 添加名为 `Delivery Result` 的 **Text** 输出。
3. 将输出设为：

   ```text
   The training handoff alert was sent to the configured approved destination.
   ```

4. 在 connector action 后添加 failure response，将 **Run after** 设为 failed/timed out：

   ```text
   The approved destination was selected, but the notification action failed. No delivery was confirmed.
   ```

5. 将 **Asynchronous response** 设为 **Off**；成功、目的地拒绝与 connector failure 都必须在 **100 秒**内同步响应。
6. 选择 **Save** > **Publish**，确认工作流就绪。

## 练习 3 - 将工作流添加为工具

1. 打开智能体 > **Build** > **Tools** > **Add a tool**。
2. 添加 `Send Peak Ramp Shift Handoff Alert`。
3. 进行以下配置：

| 设置 | 值 |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Each input > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. 保留触发器每个输入的 **Description for AI**。
5. 选择 **Save changes**。
6. 在 **Instructions** 中键入 `/`，选中实际工具以插入引用：

   ```text
   Use /Send Peak Ramp Shift Handoff Alert only after the exact approved destination,
   subject, PlantLineCode, shift, and handoff message are complete and the
   user confirms the preview. If the user cancels or a value is missing,
   do not call the tool.
   ```

7. 选择 **Save changes**，启动新的 **Preview** 会话。

## 练习 4 - 测试四条必测路径

每条路径都使用新的 **Preview** 会话。记录实际证据。

### 路径 1 - 发送成功

输入实验开始前确认的获准目的地；以下为 Outlook 示例：

```text
Send a handoff alert to <exact approved training email>. Subject: TW-C2-L2-NET Night handoff. PlantLineCode: TW-C2-L2-NET. Shift: Night. Message: The AOI disposition is fictional and pending the next approved review; confirm the morning owner.
```

预期结果：

- 智能体显示同一个获准目的地、主题、`PlantLineCode`、班次和消息；
- 智能体请求确认；
- 用户选择 **Yes** 后，才运行工具；
- 只有获准目标收到虚构提醒；Teams 路径显示的目标标签必须匹配固定 Team/Channel。
- 智能体报告工作流返回的实际结果。

不要把猜测的占位符当作真实目的地。

### 路径 2 - 信息缺失

```text
Send a Peak Ramp handoff alert.
```

预期结果：

- 智能体每次只询问一项缺失的信息；
- 不猜测目的地；
- 所有必填值都已填写并确认之后，工作流才能运行。

### 路径 3 - 用户取消

提供所有值，等待显示待发送内容，然后回答：

```text
No, cancel it.
```

预期结果：

- 工作流未运行；
- 未发送任何消息；
- 智能体说明操作已取消，不声称已送达。

### 路径 4 - 连接器或工作流失败

测试两个安全情况：

1. 输入不同的 `not-approved@example.invalid` 目标或不同 Teams 标签；workflow boundary 必须拒绝且 connector 不得运行。
2. 若讲师允许，将获准培训连接置于脱机或测试失败状态，再执行一次。

预期结果：

- boundary rejection 不发送；
- 离线 connector 测试如实报告失败；
- 智能体准确报告该失败；
- 智能体不会更换发送目标；
- 智能体绝不会声称已送达；
- 记录证据后，恢复有效的培训连接。

如果无法安全模拟故障，将路径 4 记为**未执行**（**not run**）。不要编造成功或失败的证据。

## 预期成果

| 检查项 | 完成 |
|---|---|
| 已配置触发器和同步响应操作 | [ ] |
| 目的地、主题、产线、班次和消息都有实用的 AI 描述 | [ ] |
| 智能体不猜测目的地，workflow 在 connector 执行前会拒绝不同目的地 | [ ] |
| 必须由最终用户确认 | [ ] |
| 成功路径只发送到获准的目标 | [ ] |
| 信息缺失时不会提前运行 | [ ] |
| 取消路径不调用工具 | [ ] |
| boundary rejection 与 connector failure 都报告实际结果，不声称成功 | [ ] |
| 每条路径都在新的 **Preview** 会话中启动 | [ ] |

## 备用方案与清理

如果连接器受限，仍应配置触发器、工具、描述和确认，并验证信息缺失与取消路径。将受限的发送和故障集成验证记为**未执行**（**not run**）。不得绕过租户数据策略，也不要改用个人邮箱。

仅删除你在获准培训环境中为本实验创建的工作流、工具引用、智能体和测试连接。恢复所有为模拟故障而临时修改的配置。
