---
layout: default
title: Copilot 03 - 添加 Mega Sale Action Alert（简体中文）
lang: zh-Hans
---

# Copilot 03 - 添加 Mega Sale Action Alert（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

为 **Retail Operations Assistant** 添加同步 **Send Mega Sale Action Alert** Workflow Tool，并建立需要确认的 action contract。

你将学会：

- 定义 Workflow inputs/outputs、验证必要 action 字段，并将 connector 限制到单一获准 destination；
- 使用 **Ask for approval** 获取 end-user confirmation，仅在用户确认显示内容后调用 Workflow；
- 验证确认后的成功执行及同步 response；
- 安全验证信息缺失、取消、destination rejection 和 controlled failure，避免提前调用 connector 或作出错误 delivery 声明。

- **轨道：**Microsoft Copilot harness、New experience
- **官方实验：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **预计时间：**70-90 分钟

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | **Retail Operations Assistant**、HR knowledge 与 Dataverse inventory tool |
| [ ] | 同一 environment 创建／Publish Workflows 的权限 |
| [ ] | 单一固定核准 Outlook mailbox 或 Teams Team / Channel |
| [ ] | 课前记录的 exact approved destination |
| [ ] | 所选 connector 的 licensed connection |

---

## Catch-up

最多 5 步：

1. 打开或创建 **Retail Operations Assistant**，保留 instructions。
2. 添加 HR PDF；接着依 Copilot 01 的 public website 顺序，在 **Build** > **Knowledge** 打开 **Add knowledge** > **Public websites**，先关闭 **Search all websites**，再添加 GOV.UK holiday source。
3. 导入 inventory，确认 **1,500 rows** 与 `EQ-1500`。
4. 添加四份 Lab 02 knowledge、Skill 与 inventory tool。
5. 验证 HR、`S101` query 和 missing-code **0-call**。

---

## 练习 1 - 创建 Workflow

1. 在 Copilot Studio 左侧导航中选择 **Workflows** > **New workflow**。
2. 选择 **Start** trigger，设置为 **When an agent calls the workflow**。
3. 名称：

   ```text
   Send Mega Sale Action Alert
   ```

4. Inputs：

| Input | Type | Description |
|---|---|---|
| `Destination` | Text | 一个 exact approved mailbox 或 `Team / Channel`；不可猜测、搜索、规范化或组合 |
| `Subject` | Text | 简短 action-alert subject |
| `Action Message` | Text | 完整 action request |

### Allowlist

添加两个 **Compose**：

- `ApprovedDestination`：唯一 exact static value
- `RequestedDestination`：trigger 的 `Destination`

Condition Expression：

```text
contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
```

与 Boolean `true` 比较。

**No** branch 只添加 **Respond to the agent**：

| Output | Type | Value |
|---|---|---|
| `Status` | Text | `Rejected` |
| `Confirmation` | Text | `Destination is not the fixed approved destination. No notification was sent.` |

**Yes** branch 只添加一个选定 connector。Outlook `To` 直接固定；Teams Team / Channel 直接固定。不要用 trigger Destination 更改 target。

返回：

| Path | `Status` | `Confirmation` |
|---|---|---|
| Success | `Sent` | `The connector accepted the alert for the fixed approved destination.` |
| Failed / timeout / skipped | `Failed` | `Delivery could not be confirmed. Review the Workflow run before retrying.` |
| Rejected | `Rejected` | `Destination is not the fixed approved destination. No notification was sent.` |

Success response 只能在 connector success 后；failure response 设置 **Run after**。每个 response 的 **Asynchronous response = Off**。**Save** > **Publish**。

---

## 练习 2 - 挂接 Workflow Tool

1. **Build** > **Tools** > **Add a tool**。
2. 添加 `Send Mega Sale Action Alert`。
3. 设置：

| Setting | Value |
|---|---|
| Permissions | **Ask for approval** |
| `Destination` / `Subject` / `Action Message` | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. 保留 input descriptions，明确 destination 不可猜。
5. 在 Instructions 用 `/` 插入实际 tool 后追加。如果 `/` picker 不可用，请改用精确 plain-text tool name `Send Mega Sale Action Alert`：

```text
# Alert Workflow
- Use /Send Mega Sale Action Alert for an explicit request to send a Mega Sale action alert.
- First collect one exact approved Destination, Subject, and Action Message.
- Show all three values to the user before calling the tool and wait for explicit confirmation.
- If a value is missing or the user cancels, do not call the tool.
- The Workflow validates the allowlist; never replace an unapproved destination with a different one.
- Relay Status and Confirmation from the actual result. If either is missing, state that delivery is unconfirmed.
```

---

## 练习 3 - 四条路径

每条路径新建 Preview。

### 1. Success

第一次发送时省略 `Destination`：

```text
Send an alert. Subject: S104 display check overdue. Message: Please confirm the Mega Sale display check by 4 PM.
```

预期：Agent 先询问 Destination；在 Preview 回复栏输入 Trainer 批准的精确 Literal，
再显示全部值、confirmation、Yes 后一次调用、`Sent`、只发到 fixed connector target。

### 2. Missing information

```text
Send a checkout pricing alert.
```

预期：逐项询问，不猜 destination；确认前 **0 calls**。

### 3. Cancellation

填写后：

```text
No, cancel it.
```

预期：Workflow **0 calls**，不发送。

### 4. Rejection / controlled failure

用大小写或尾空格变化测试 published Workflow；预期 `Rejected`、Condition 走 **No**、connector 0 runs。只有安全隔离连接可用时测试相同 approved destination 的 `Failed`，然后还原。

---

## 累积回归

| Prompt | 预期 |
|---|---|
| `我可以请几天婚假？` | Marriage leave 返回 5 days |
| `请在 S102 推荐一台便携式条码扫描仪。` | 返回 `EQ-0004` |
| `请为我的门店推荐一台可用的条码扫描仪。` | 追问 StoreCode，inventory 0 calls |
| `Send an alert. Subject: S104 display check overdue. Message: Please confirm the Mega Sale display check by 4 PM.` | 询问精确 Approved Destination；先 preview 所有 inputs，确认后才运行 Workflow |

---

## 验证并保留

| 检查 | Done |
|---|---|
| 同一 **Retail Operations Assistant** 拥有 Workflow Tool | [ ] |
| 单一 exact approved destination | [ ] |
| one-item exact-match Condition | [ ] |
| connector target 固定 | [ ] |
| `Permissions = Ask for approval` | [ ] |
| 成功 / rejection / failure response 准确 | [ ] |
| missing / cancellation 不调用 | [ ] |
| HR 与 inventory regression 通过 | [ ] |
| Agent、Workflow、sources、connection 保留 | [ ] |

继续 [Copilot 04](../../copilot-04-evaluate-publish/zh-cn/index.md)。
