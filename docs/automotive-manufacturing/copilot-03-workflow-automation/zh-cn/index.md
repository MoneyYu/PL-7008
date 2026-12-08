---
layout: default
title: Copilot 03 - EV Launch Operations Assistant Containment Workflow（简体中文）
lang: zh-Hans
---

# Copilot 03 - EV Launch Operations Assistant — Containment Alert Workflow（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

在同一个 **`EV Launch Operations Assistant`** 添加 **`Send Launch Gate Containment Alert`**。学员先记录一个 Trainer-approved Destination、选择一条 Delivery Path，再使用 Exact-match Allowlist、Explicit Confirmation 验证 `Sent`、`Rejected` 或 `Failed`。

- **Official lab：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **Workflow／Tool：**`Send Launch Gate Containment Alert`
- **预计时间：**65–85 分钟

## 开始之前

- Copilot Studio、Workflow、Connection、Preview、Outlook 与 Teams 均使用你分配到的学员帐户。
- 使用与 Labs 01–02 相同 Environment／**Lab Exercises** Solution。
- 向 Trainer 获取**一个准确的 Approved Destination**。原样记录拼写、空格、标点和大小写，命名为 `ApprovedDestination`。
- 只能选择**一条** Delivery Path：
  - **Outlook mailbox：**记录完整获准 Mailbox Literal，Connector 只指向该 Mailbox。
  - **Teams Team/Channel：**记录准确的 `Team / Channel` Literal，并另行确认 Connector 要选择的实际 Team 与 Channel。
- 不使用 Conversation Memory、Specialist Contact 或相似名称。Workflow 只检查一个 Literal，也只使用一个固定 Connector Target。
- 只有 Trainer 明确批准该 Mailbox 时，才可将 `automotive-ops@tailwindtraders.com` 作为 Optional Sample；它不是实验的通用 Destination。
- `vehicle-quality@tailwindtraders.com`、`hv-safety@tailwindtraders.com` 仅用于 Escalation Contact，不是此 Workflow 的 Send Target。
- 确认可创建／Publish Workflow，并可使用所选路径的 Connector。

## 从 Lab 02 继续

- [ ] `EV Launch Operations Assistant` 仍包含 HR、ILO、Policy 和三份 Operating Knowledge。
- [ ] Dataverse 正好 1,500 rows，末行 `FIX-1500`。
- [ ] 唯一 Inventory Tool 是 `Get plant tooling inventory`。
- [ ] 两个 Slices 与 Missing-code Zero-call 通过。
- [ ] `tooling-recommendation` Skill 仍已上传。

### 五步 Catch-up

1. 重开同一 Main agent。
2. 恢复 HR／ILO 与四份 Lab 02 Operating Files。
3. 恢复 1,500-row Table 与唯一 `Get plant tooling inventory`。
4. 恢复 `TW-A3-BAT-01` Conversion Rule 与 Packaged Skill。
5. 通过 HR 与 `FIX-0007` Regression。

## 练习 1 - 追加累积 Alert Instructions

在 **Build** > **Instructions** 后追加：

```text
# Launch gate containment alert
- Use Send Launch Gate Containment Alert only when the user explicitly requests a send.
- Require Destination, Subject, PlantStationCode, VehicleProgram, ContainmentSummary,
  NextCheckpoint, and UserConfirmed.
- When Destination is missing, ask the user for the exact destination recorded for Lab 03.
- Never infer, normalize, search for, or substitute a destination.
- Compare Destination with the single configured ApprovedDestination as an exact one-item match.
- Show the complete destination and message inputs to the user before a send.
- Ask one missing input at a time. With a missing input or UserConfirmed = false, do not run the workflow.
- Relay Status and Confirmation exactly as returned; a timed-out or failed run is not a confirmed send.
- Keep policy, inventory, HR, and active-case checklists with their existing owners.
```

Workflow 连接后，在 **Instructions** 保留准确的纯文本 Tool 名称 `Send Launch Gate Containment Alert`。若 `/` Picker 可用，可替换为实际 **`/Send Launch Gate Containment Alert`** Reference；若不可用，保留准确的纯文本名称。选择 **Save**。

## 练习 2 - 创建 One-destination Allowlisted Workflow

1. 从左侧导航栏选择 **Workflows** > **New workflow**。选择 **Start** Trigger，设为 **When an agent calls the workflow**。Workflow 名称为 `Send Launch Gate Containment Alert`。
2. 保留 `Respond to the agent`，添加 Trigger Inputs：

   | Input | Type | Required description |
   |---|---|---|
   | `Destination` | Text | 用户提供的 Exact Literal；不推测、不修正 |
   | `Subject` | Text | 短 Launch-gate Alert Subject |
   | `PlantStationCode` | Text | 60 个 Exact Station Codes 之一 |
   | `VehicleProgram` | Text | Vehicle Program／build |
   | `ContainmentSummary` | Text | Current issue、status 与 Review request |
   | `NextCheckpoint` | Text | 用户提供的 Date／time |
   | `UserConfirmed` | Boolean | 用户查看最终 Inputs 后才为 true |

3. Trigger 后添加两个 **Compose**：
   - `ApprovedDestination` = 记录的唯一 Exact Literal
   - `RequestedDestination` = Trigger Dynamic content `Destination`
4. 添加 Condition `Destination is exactly allowlisted`：

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   与 Boolean `true` 比较。Array 只含一项；大小写变化、前后空格、附加文本、第二 Recipient 或 Specialist Contact 都会 Fail。
5. 添加第二个 Condition `Required fields and confirmation valid`：
   - 所有 Text Inputs 非空；
   - `PlantStationCode` 符合准确 60-station Contract；
   - `UserConfirmed = true`。

   Exact pattern：

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

6. 任一 `No` Branch 均不添加 Delivery Connector：

   | Path | `Status` | `Confirmation` |
   |---|---|---|
   | Destination 不完全匹配 | `Rejected` | `Destination is not exactly approved. No alert was sent.` |
   | Required field／Confirmation 缺失 | `Rejected` | `A required value or explicit confirmation was missing. No alert was sent.` |

7. 验证通过的 `Yes` Path 只添加开始时选择的 Connector：

   | Selected path | Fixed connector target | Message mapping |
   |---|---|---|
   | Outlook mailbox | **Office 365 Outlook** > **Send an email (V2)**；**To** = 记录的 Exact Mailbox | Subject = `Subject`；Body 包含 `PlantStationCode`、`VehicleProgram`、`ContainmentSummary`、`NextCheckpoint` |
   | Teams Team/Channel | **Microsoft Teams** > **Post message in a chat or channel**；选择与记录 Literal 对应的准确 Team／Channel | Message 包含 `Subject`、`PlantStationCode`、`VehicleProgram`、`ContainmentSummary`、`NextCheckpoint` |

   不可同时添加两个 Delivery Actions。Connector Target 不绑定 Dynamic `Destination`；Dynamic Literal 仅供检查，实际 Mailbox 或 Team/Channel 保持固定。
8. Response：

   | Connector Path | `Status` | `Confirmation` |
   |---|---|---|
   | Selected Connector succeeded | `Sent` | `The approved destination accepted the alert.` |
   | Selected Connector failed／timeout／skipped | `Failed` | `Delivery was not confirmed. Check the flow run before retrying.` |

9. 使用 Sibling **Run after** Branch；**Asynchronous response = Off**。
10. **Save** > **Publish**。

## 练习 3 - 添加为 Confirmed Tool

1. Main agent > **Build** > **Tools** > **Add a tool** > **Workflows**。
2. 添加 `Send Launch Gate Containment Alert`。
3. 设置：
   - Name：`Send Launch Gate Containment Alert`
   - Description：`Sends a reviewed launch-gate alert to the single trainer-approved destination only after all required fields and explicit confirmation.`
   - 除 `UserConfirmed` 外 Inputs：**Fill with AI**
   - `UserConfirmed`：绑定 Agent Confirmation State，不可默认 `true`
   - **Permissions：** **Ask for approval**
4. Main agent 必须先显示完整 Inputs 和用户提供的准确 `Destination`，再显示 Tool Confirmation。
5. 选择 **Save**。若 `/` Picker 可用，可插入 Tool Reference；若不可用，在 **Instructions** 保留准确的纯文本名称 `Send Launch Gate Containment Alert`。

## 练习 4 - 验证四条 Path

每条 Path 使用新的 **Preview** Session。在 **Preview** > **Debug mode** 查看 **activity trace**，并另外检查 Workflow Run。

### Path 1 - Success 与 Destination Collection

1. 先发送完整 Alert，但故意**不含** `Destination`：

   ```text
   Send this completed Launch Gate alert.
   Subject: EV-X1 PPAP review
   PlantStationCode: TW-A3-BAT-01
   VehicleProgram: EV-X1 Rev B
   ContainmentSummary: Torque traceability evidence is missing from the current handoff.
   NextCheckpoint: 2027-03-19 14:00 local time.
   ```

2. Agent 询问 Missing Destination 后，在 Preview 回复栏直接输入上方记录的精确 Approved
   Destination，不要使用 Specialist Contact。

3. 核对完整 Preview；仅在显示的 Destination 精确匹配时回答 `Yes`。
4. 预期：
   - 一次 Workflow Run；
   - Selected Connector 只发送到固定 Approved Outlook Mailbox 或 Teams Team/Channel；
   - `Status = Sent`；
   - 实际 Mailbox／Channel 收到 Alert。

### Path 2 - Missing Information

> `Send a launch-gate containment alert for a pending review.`

预期：逐项询问 Missing Value；包含准确 Destination 在内的全部数据完成并确认前，没有 Workflow Run。

### Path 3 - Cancellation

完成 Path 1 的 Multi-turn Request；Tool Confirmation 回答：

> `No, cancel it.`

预期：没有 Workflow Run，也没有 Message。

### Path 4 - Case-variant Rejection 与 Controlled Failure

1. 在 Workflow Test Panel 保留全部 Valid Inputs，将 `Destination` 改为记录 Literal 的一个字母大小写变体。预期 `Rejected`、走 No Branch、没有 Delivery Connector Action。若 Literal 没有可变大小写字母，再改为另一个 Exact Invalid Literal。本实验不允许 Specialist Contact 成为 Send Target。
2. 使用 Exact Recorded Destination 和 Trainer 批准的 Isolated failing connection 测试所选 Outlook／Teams Path。预期 Condition 通过、返回 `Failed`、Delivery 未确认。
3. 恢复 Connection、Republish，重跑 Path 1。

## 结果检查

| Check | Pass condition |
|---|---|
| One destination | `ApprovedDestination` 仅含一个 Literal；Selected Connector 仅有一个固定 Target |
| Destination control | Exact Array Membership 拒绝 Case Variant；Target 不由 AI 填写 |
| Collection | 完整 Alert 缺 `Destination` 时先询问，不运行 Workflow |
| Confirmation | `No` 或 Missing Field 不运行 Delivery Connector |
| Status | 原样返回 `Sent`、`Rejected`、`Failed` |
| Existing capabilities | HR、Policy、Inventory、Skill 仍通过 |

## Carry-forward Check

- [ ] 保留同一 `EV Launch Operations Assistant`。
- [ ] `Send Launch Gate Containment Alert` 保持 Published、Connected。
- [ ] 仅保留一个 Recorded Approved Destination、一个 Allowlist Item、一条 Fixed Connector Path。
- [ ] Specialist Contacts 不在 Send Target。
- [ ] Allowlist、Confirmation Gate、四条 Path 保留。
- [ ] Inventory Tool、Skill、1,500-row Table、Sources 不变。
- [ ] 本实验不 Cleanup。

Lab 04 只修复一条临时 Inventory Instruction Defect。
