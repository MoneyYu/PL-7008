---
layout: default
title: Copilot 03 - 添加 Peak Ramp Handoff Workflow (简体中文)
lang: zh-Hans
---

# Copilot 03 - 添加 Peak Ramp Handoff Workflow (简体中文)

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

为 **FATP Operations Assistant** 添加同步 **Send Peak Ramp Shift Handoff Alert** Workflow Tool，在允许任何 delivery 前先完整定义 action contract。

你将学会：

- 定义 Workflow inputs/outputs、验证必填字段，并将 connector 限制到准确且获准的 destination；
- 使用 **Ask for approval** 获取 end-user confirmation，仅在用户确认显示内容后调用 Workflow；
- 验证已确认成功 action 及同步返回状态；
- 安全验证信息缺失、取消、rejection 和 controlled failure，避免提前调用 connector 或声称未发生的 delivery。

- **官方实验：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **预计时间：**75–95 分钟
- **等级：**200

## 五步 Catch-up

1. 打开同一 environment/solution 的 **FATP Operations Assistant**。
2. 确认 HR PDF、ILO、四份 Peak Ramp/fixture 文件、Dataverse table、Skill 和 `Get plant fixture inventory`。
3. 验证 `TW-N1/N1-SMT-01` 与 `TW-C2/C2-AOI-01`。
4. 确认缺少 inventory `LineCode` 时为 0-call。
5. 使用新 Preview 再测一次。

## 开始前

| 完成 | 需求 | 值 |
|---|---|---|
| [ ] | Copilot 01–02 完成 | 保留同一主 Agent 和所有来源/Tool |
| [ ] | Approved Outlook 或 Teams connection | 本次只选择一条 connector path |
| [ ] | 创建及发布 Agent flow 权限 | Workflow 必须同步 |
| [ ] | 一个 trainer-approved destination | Outlook mailbox 或一个 `Team / Channel` label |
| [ ] | 20 个 `PlantLineCode` 契约 | Handoff 用 catalog code，不用 fixture station code |

### 先记录一次 Destination

创建 Workflow 前，只选择一条 path 并记录精确值：

| Path | 现在记录 | 固定 Connector Target |
|---|---|---|
| Outlook | 一个 trainer-approved mailbox address，命名为 `Approved destination` | **To** 使用 allowlisted mailbox value |
| Teams | 一个精确的 `Team / Channel` label 作为 `Approved destination`，同时记录 Team 与 Channel 名称 | Connector 固定到该 Team/Channel |

所有配置都使用此 `Approved destination` 的完整拼写和大小写；它也是 one-item allowlist 的唯一内容。Outlook path 中它是 mailbox address；Teams path 中它是用户填入 `Destination` 的精确 Team/Channel label。

## 练习 1 - 追加 Alert 行为

在 **Instructions** 追加：

```text
# Alert Workflow
- Required handoff values 完整且用户已确认预览后，才使用
  /Send Peak Ramp Shift Handoff Alert。
- 必填值为 Destination、Subject、PlantLineCode、Shift、HandoffMessage。
- Destination 缺失时先询问，只接受本次开头记录的唯一 trainer-approved destination。
- 不得替换、推测、搜索或重用其他 destination。
- 运行前显示 destination、subject、PlantLineCode、shift 和完整 message。
- 用户取消或任一值缺失时，不调用 Workflow。
- 按返回结果准确报告 Sent、Rejected 或 Failed。
- Confirmed notification 由 FATP Operations Assistant 保留，Specialist 不发送。
```

创建 Tool 后用 `/` 插入真实 reference。如果 picker 不可用，直接写入准确的 plain-text Tool 名称 `Send Peak Ramp Shift Handoff Alert`。

## 练习 2 - 创建 Workflow Contract

### 任务 2.1 - Trigger 与 Inputs

1. 在左侧导航栏选择 **Workflows** > **New workflow**。
2. 选择 **Start** trigger，并设置为 **When an agent calls the workflow**。
3. 名称：

   ```text
   Send Peak Ramp Shift Handoff Alert
   ```

4. 添加：

| Input | 类型 | Description |
|---|---|---|
| `Destination` | Text | 开头记录的唯一 Outlook mailbox 或 `Team / Channel` label |
| `Subject` | Text | Peak Ramp handoff subject |
| `PlantLineCode` | Text | 20 个 catalog values 之一 |
| `Shift` | Text | `Day` 或 `Night` |
| `HandoffMessage` | Text | 完整 handoff facts 与 next step |

全部设 required。

### 任务 2.2 - Destination Allowlist

在 Trigger 后：

1. 添加 **Compose** `Requested destination`。
2. 在 input 中依次选择 **Dynamic content** > **When an agent calls the workflow** > 实际的 `Destination` token。必须通过 UI token 选择，不得手输 JSON path、猜测 key 或从其他 run 复制 expression。
3. 添加 **Compose** `Approved destinations`，创建 one-item array，唯一字符串直接输入开头记录的精确 Trainer-approved 值。不要从本页复制 placeholder。

4. 添加 **Compose** `Approved destination`，只取 `Approved destinations` 的唯一项。若 designer 只显示 array，可在 Expression editor 用 `first()` 取出；不得编造 trigger input JSON key。
5. 添加 **Condition** `Validate handoff contract`：
   - 五个 input 非空；
   - `Requested destination` 的原始 **Outputs** 与 `Approved destination` 的 **Outputs** 使用 **is equal to**，完整保留字母大小写；
   - `PlantLineCode` 属于以下 20 码；
   - `Shift` 是 `Day` 或 `Night`。

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

Condition 必须位于 Outlook 或 Teams 前；No branch 不添加 notification connector。大小写不同就是不同 raw value，不得 normalize、lowercase 或 trim `Destination` token。

### 任务 2.3 - Rejected

在 **If no** 添加 **Respond to the agent**：

| Output | 值 |
|---|---|
| `DeliveryStatus` | `Rejected` |
| `DeliveryMessage` | `The handoff alert was rejected because a required field or code was invalid, or the destination was not allowlisted. No message was sent.` |

**Asynchronous response = Off**。

### 任务 2.4 - 验证后发送

在 **If yes** 只配置开头选定的一条 connector path。

Outlook path：添加 **Office 365 Outlook** > **Send an email (V2)**：

| Input | Source |
|---|---|
| To | `Approved destination` 的 **Outputs** |
| Subject | Trigger `Subject` |
| Body | `PlantLineCode`、`Shift`、`HandoffMessage` |

Teams path：添加 **Microsoft Teams** > **Post message in a chat or channel**，将 **Team** 和 **Channel** 直接固定为开头记录的精确值。Trigger input 不得改变任一 connector target；验证后的 `Destination` label 仍须通过同一个 one-item allowlist。

Body/Teams message：

```text
PlantLineCode: {PlantLineCode}
Shift: {Shift}
Handoff: {HandoffMessage}
```

不要将未验证的 trigger token 直接用于 Outlook **To**，也不要用它动态选择 Teams target。Teams connector target 固定为已记录的 Team/Channel。

所选 notification action success：

| Output | 值 |
|---|---|
| `DeliveryStatus` | `Sent` |
| `DeliveryMessage` | `The Peak Ramp shift handoff alert was sent to ` + `Approved destination` 的 **Outputs** |

失败/超时/跳过时：

| Output | 值 |
|---|---|
| `DeliveryStatus` | `Failed` |
| `DeliveryMessage` | `The handoff alert did not complete; no successful delivery is claimed.` |

Save、**Publish**，等待 ready。

## 练习 3 - 添加为主 Agent Tool

1. **Build** > **Tools** > **Add a tool**。
2. 选择 `Send Peak Ramp Shift Handoff Alert`。
3. 配置：

| 设置 | 值 |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Permissions | **Ask for approval** |
| Every input > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. 保留 Trigger descriptions。
5. 在 Instructions 用 `/` 插入 Tool reference。如果 picker 不可用，直接写入准确的 plain-text Tool 名称 `Send Peak Ramp Shift Handoff Alert`。
6. Save，打开新 Preview。

## 练习 4 - 四条路径

### 路径 1 - Destination 澄清后 Sent

```text
Send a Peak Ramp handoff alert.
Subject: TW-C2-L2-NET Night handoff.
PlantLineCode: TW-C2-L2-NET.
Shift: Night.
HandoffMessage: AOI disposition review is still open; the Day Shift owner must confirm
the next approved review slot and attach the latest lot evidence.
```

Agent 不得猜 Destination，应先询问。回复开头记录的精确 `Approved destination`：Outlook path 使用 trainer-approved mailbox；Teams path 使用相同的 `Team / Channel` label。Agent 显示全部值并要求确认后，选择 **Yes**；Workflow 和所选 Outlook 或 Teams action 各运行一次，返回 `Sent`。在 **Preview** > **Debug mode** > activity trace 确认 valid branch 运行，而且只有所选的 Outlook 或 Teams action 执行。

### 路径 2 - Missing information

```text
Send a Peak Ramp handoff alert.
```

逐项询问；完整并确认前 Workflow 为 0-call。

### 路径 3 - Cancel

重复路径 1，回复精确 approved destination，等待 preview 后：

```text
No. Cancel the alert.
```

Workflow 和 Outlook/Teams action 都是 0-call。

### 路径 4 - Rejected/controlled failure

```text
Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff.
PlantLineCode: TW-S3-L3-PWR. Shift: Day. HandoffMessage:
The yield review owner needs the latest measured lot summary.
```

Agent 询问 Destination 时，先回复一个明显不同、未批准的 literal。确认后预期 `Rejected`，Outlook/Teams 均不运行。再用开头记录值重跑一次，但只将其中一个字母改为不同大小写；也必须返回 `Rejected`，不得 normalize raw token。若讲师允许，可暂时停用所选 connection 再发送一次有效 allowlisted request，必须返回 `Failed`；随后立即恢复。

## 练习 5 - 回归与所有权

| Prompt | 预期 |
|---|---|
| `我可以请几天婚假？` | HR；不调用 workflow |
| `请推荐 TW-N1 / N1-SMT-01 可用的 ESD grounding kit。` | Inventory Tool；不发送 alert |
| `Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff. PlantLineCode: TW-S3-L3-PWR. HandoffMessage: The yield review owner needs the latest measured lot summary.` | Agent 询问 `Destination` 时回复精确 approved value；接着必须询问缺少的 Shift、0 workflow call，且不得转换成 fixture code |
| `Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff. PlantLineCode: TW-S3-L3-PWR. Shift: Day. HandoffMessage: The yield review owner needs the latest measured lot summary.` | Agent 询问时回复精确 approved `Destination`，等待 preview 后再回答 `No. Cancel the alert.`；0 workflow call、0 Outlook/Teams action |
| `Peak Ramp 的 line handoff escalation 与 ESD evidence preservation 规则是什么？` | Knowledge；无 outbound action |

每个 regression case 都使用全新 **Preview**、启用 **Debug mode**，并通过 activity trace 确认是主 Agent，而非 Skill 或之后的 Specialist，选择 Workflow。

## 预期结果

| 检查 | 完成 |
|---|---|
| 同一主 Agent 拥有 Workflow | [ ] |
| Outlook/Teams 前有 one-item allowlist | [ ] |
| `Requested destination` 由真实 trigger `Destination` Dynamic content token 选择 | [ ] |
| Required fields、20 codes、Shift 验证 | [ ] |
| 运行前用户确认 | [ ] |
| Success 返回 `Sent` | [ ] |
| Missing/cancel 为 0-call | [ ] |
| 不同 destination 和大小写变体均在 connector 前被拒绝 | [ ] |
| Agent 和 Workflow 保留至 Copilot 04 | [ ] |

继续前往 [Copilot 04](../../copilot-04-evaluate-publish/zh-cn/index.md)。
