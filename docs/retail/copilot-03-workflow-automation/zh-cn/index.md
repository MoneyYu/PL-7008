---
layout: default
title: Copilot 03 - Mega Sale Action Alert Agent（简体中文）
lang: zh-Hans
---

# Copilot 03 - Mega Sale Action Alert Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

为 **Microsoft Copilot harness** agent 创建独立 workflow。**Mega Sale Action Alert Agent** 收集精确的获准目的地、主题和处理消息，经确认后调用培训通知 workflow。

- **对应官方实验：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **预计时间：**70–90 分钟

必须验证四条路径：成功、信息缺失、用户取消、connector 或 workflow 失败。

> [!IMPORTANT]
> 仅使用自身培训邮箱/channel 或获准虚构测试目标。workflow 必须拒绝其他目标，不得发送到生产运营邮箱或 channel。

## 开始前准备

| Done | 所需条件 |
|---|---|
| [ ] | Microsoft Copilot harness 与 Copilot Credits |
| [ ] | 创建并发布 workflow 的权限 |
| [ ] | 一个培训 Office 365 Outlook 邮箱或一个获准 Teams channel |
| [ ] | 已记录准确的获准测试目标 |

只选择**一个**已授权且获准的 connection。Outlook 路径记录完整培训邮箱；Teams 路径记录 `Team / Channel` 标签，并在连接器中选择实际获准的 Team 与 Channel。把该字符串记作 **Approved Destination**，不要使用个人邮箱或生产 channel。若 connector 被阻止，仍完成 agent/tool 配置，将 live connector 测试标为 **not run**；不得绕过租户策略。

## 练习 1 - 创建 agent

1. 创建：

   ```text
   Name: Mega Sale Action Alert Agent
   Description: Sends a confirmed training alert for Tailwind Traders Mega Sale actions.
   ```

2. Instructions：

   ```text
   # Role
   You send Tailwind Traders Mega Sale action alerts through the configured training workflow.

   # Required behavior
   - Collect Destination, Subject, and Action Message. Destination is one exact approved
     training mailbox address or Team / Channel label.
   - Do not guess, infer, search for, normalize, combine, or reuse a destination.
   - Show every value, including the exact Destination, and wait for explicit confirmation.
   - If the user cancels, do not call the workflow.
   - Relay the actual Status and Confirmation. Never claim delivery on a rejected,
     failed, skipped, missing, or cancelled result.

   # Boundaries
   - Use only the approved training destination.
   - Do not send personal data.
   ```

3. **Save changes**；添加建议提示并开启新 Preview。

## 练习 2 - 创建 workflow

1. **Workflows** > **New workflow**；Trigger = **When an agent calls the workflow**。
2. 确认：

   ```text
   When an agent calls the workflow
   -> (notification action)
   -> Respond to the agent
   ```

3. Trigger inputs：

| Input | Type | Description |
|---|---|---|
| `Destination` | Text | One exact approved training mailbox address or `Team / Channel` label. Never guess, infer, normalize, or alter it. |
| `Subject` | Text | Short Mega Sale alert subject |
| `Action Message` | Text | Complete fictional action message |

4. 名称：

   ```text
   Send Mega Sale Action Alert
   ```

5. 在 connector 前添加两个 **Data Operations** > **Compose**：
   - `ApprovedDestination`：填入实验开始前记录的单一固定字符串，不加多余空格。
   - `RequestedDestination`：从 trigger 的 **Dynamic content** 选择实际 `Destination` token；不要猜 JSON key。
6. 添加 **Control** > **Condition**。第一栏选择 **Expression**，使用下面这个区分大小写、单项 allowlist 的 exact-match：

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   将表达式与布尔值 `true` 比较。它是完全相等的单一字符串检查，不是 substring、wildcard、规范化或多收件人比较。若 designer 分配了不同 action 名称，请在表达式编辑器核对实际名称。
7. 在 **No** 分支只添加 **Respond to the agent**：

   | Output | Type | Value |
   |---|---|---|
   | `Status` | Text | `Rejected` |
   | `Confirmation` | Text | `Destination is not the fixed approved training destination. No notification was sent.` |

   此分支不得添加 Outlook 或 Teams action。
8. 在 **Yes** 分支只添加实验选定的 connector。Outlook 使用 **Send an email (V2)**：

   | Action input | Value |
   |---|---|
   | To | 直接键入固定获准培训邮箱；不要使用 `Destination` |
   | Subject | `Subject` |
   | Body | `Action Message` |

   Cc/Bcc 留空。Teams 使用 **Post message in a chat or channel**，并选择固定获准的 **Team** 与 **Channel**；消息使用 `Subject` 和 `Action Message`。已验证的 `Destination` 标签不得改变 connector 目标。
9. 在消息中添加：

   ```text
   Fictional training alert. This notification does not authorize a store or operations action.
   ```

10. 每个 **Respond to the agent** 使用相同的输出名称和类型：

| Path | `Status` (Text) | `Confirmation` (Text) |
|---|---|---|
| Connector 成功 | `Sent` | `The training connector accepted the alert for the fixed approved destination.` |
| Connector failed / timed out / skipped | `Failed` | `The workflow could not confirm delivery. Check the training run before retrying.` |
| Destination 不完全匹配 | `Rejected` | `Destination is not the fixed approved training destination. No notification was sent.` |

   success response 只能在 connector 成功后执行；添加 sibling failure response，**Run after** 设为 failed、timed out 或 skipped。不要留下无条件 response。每个 response 的 **Settings** > **Networking** > **Asynchronous response** 都设为 **Off**，并在 **100 秒**内完成。
11. **Save** > **Publish**，并在加入 agent 前确认 workflow 为 **Published** 或 **Ready**。

## 练习 3 - 添加为 agent tool

1. Agent > **Build** > **Tools** > **Add a tool** > `Send Mega Sale Action Alert`。
2. 设置：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| `Destination` / `Subject` / `Action Message` | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. 保留可供 AI 使用的输入描述，并明确 `Destination` 是单一精确获准字符串、不可猜测；让 agent 回传 `Status` 与 `Confirmation`。
4. Instructions 用 `/` 插入真实工具引用：

   ```text
   Use /Send Mega Sale Action Alert only after Destination, Subject, and Action Message
   are complete and the user confirms the preview. The workflow validates Destination.
   If the user cancels or a value is missing, do not call the tool. Relay Status and
   Confirmation exactly; if either is missing, say delivery is unconfirmed.
   ```

5. **Save changes**，新 Preview。

## 练习 4 - 四条必要测试

每条路径使用新 Preview。

### 1. Success

```text
Send an alert to <exact approved destination>. Subject: S012 display check overdue.
Message: Please confirm the Mega Sale display check by 4 PM. It is fictional training data.
```

预期：agent 显示准确 destination / subject / message；确认后只执行一次；返回 `Status = Sent`；固定获准目标实际收到。

### 2. Missing information

```text
Send a checkout pricing alert.
```

预期：逐项追问，不猜测 destination，完整前不运行。

### 3. Cancellation

在填写完成后回答：

```text
No, cancel it.
```

预期：workflow 不运行、未发送、不宣称 delivery。

### 4. 拒绝与受控 connector failure

1. 打开已发布的培训 workflow，以 `not-approved@example.invalid` 或不同 Teams 标签作为 `Destination`，重发与成功案例相同的虚构内容。预期返回 `Status = Rejected`、走 **No** 分支、connector 不执行；再用大小写或末尾空白不同的值重测一次。
2. 若要测试 connector failure，只能让讲师获准、与共享环境隔离的测试 connection 失败，且目标仍是**同一个**精确获准 destination。预期 guard 通过、connector 失败、返回 `Status = Failed`、不宣称送达。不得停用共享 connection 或更改 connector 目标。

两项测试都需确认：

- rejection 不碰 connector
- 受控 failure 准确返回 `Failed`
- 不换到未获准目标
- 不宣称送达
- 恢复有效培训 connection

无法安全产生 failure 时，将该部分标为 **Not run**，不得伪造成功；恢复后重跑成功案例。

## 完成检查

| Outcome | Done |
|---|---|
| Agent trigger + 同步 response | [ ] |
| `Destination`、Subject、Message 的 description 阻止猜测 | [ ] |
| `ApprovedDestination` / `RequestedDestination` 使用真实 Compose 与 trigger token | [ ] |
| Condition 使用区分大小写的单项 `array()` exact-match | [ ] |
| Outlook To 或 Teams Team/Channel 由 connector 固定 | [ ] |
| Sent / Rejected / Failed 共用相同 `Status` / `Confirmation` schema | [ ] |
| 每个 response 的 `Asynchronous response = Off` | [ ] |
| 必须用户确认 | [ ] |
| Success 只发送获准目标 | [ ] |
| Missing information 不提前运行 | [ ] |
| Cancellation 不调用工具 | [ ] |
| Rejection 不发送；受控 failure 返回 `Failed` | [ ] |
| 每条路径新 Preview | [ ] |

只清理本次实验创建的 workflow、tool reference、agent 和测试 connection。
