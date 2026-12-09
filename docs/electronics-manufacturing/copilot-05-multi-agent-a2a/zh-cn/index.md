---
layout: default
title: Copilot 05 - 连接 FATP Specialists (简体中文)
lang: zh-Hans
---

# Copilot 05 - 连接 FATP Specialists (简体中文)

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

保留 **FATP Operations Assistant** 为主 Agent，通过 Connected Agents 添加 **Yield & Quality Escalation Specialist** 和 **ESD & Plant Safety Specialist**，分别处理狭义 active case。

你将学会：

- 创建不重叠的 specialist scopes 与 Instructions，同时让 policy、inventory、records 和确认后的 send 仍由主 Agent 负责；
- 分别测试并 Publish specialist，再通过 Connected Agents 连接，但不转移 action Tools 或数据所有权；
- 评估何时应委派给一位或两位 specialists，以及何时由主 Agent 直接处理 policy/inventory；
- Publish 已连接的主 Agent，并在 Microsoft Teams 验证 routing 与保留的主 Agent 行为。

- **预计时间：**90–120 分钟
- **官方参考：**[Add and connect other agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-add-other-agents)、[Add a connected agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected)
- **等级：**200

精确建立：

```text
Yield & Quality Escalation Specialist
ESD & Plant Safety Specialist
```

## 五步 Catch-up

1. 打开 **FATP Operations Assistant**，确认 Copilot 04 Teams publication。
2. 确认 HR、policy、inventory、Tool、Skill 和 alert Workflow。
3. 确认 Lab 04 两组 saved Test Set 未修改。
4. 确认主 Agent 仍拥有 record/send confirmation 和 inventory Tool。
5. 在新 Preview 各验证 HR 和 inventory。

## 三层所有权

| 层 | Trigger | Owner |
|---|---|---|
| Reference/query | Policy、HR、schedule、SLA、catalog、inventory | 主 Agent |
| Record/action | 写入事件或确认后发送 alert | 主 Agent Workflow/Tool |
| Active-case checklist | 活动中的 yield、quality、ESD、plant-safety 个案请求 next-step/升级窗口 | 一位或两位 Specialist |

主 Agent 保留 policy、catalog、inventory、record、send；Specialist 不发送消息、查询 Dataverse 或写 record。

## 练习 1 - Yield & Quality Escalation Specialist

1. 在同一 environment 选择 **Home** > **Agent**，或 **Agents** > **New agent**。
2. 在 **Build** 输入 **Name**：

   ```text
   Yield & Quality Escalation Specialist
   ```

3. 保留以下 **Description** 供 connected-agent dialog 使用：

   ```text
   Handles an active yield-drop, AOI-reject, first-pass-yield, containment, or stop-ship case that asks for an in-progress checklist and Quality Escalation contact. It does not answer routine policy, catalog, inventory, record, or notification requests.
   ```

4. 首次保存前，打开 **More options (`…`)** > **Settings** > **Agent details**，确认已批准的 Solution 和 Primary language，然后选择 **Done**。
5. 选择 **Save** 图标，再输入 **Build** > **Instructions**：

```text
# Role
You are the Yield & Quality Escalation Specialist for Tailwind Traders FATP.

# Use me
Use this specialist only for an active yield, AOI, quality, containment, or
stop-ship case requesting immediate checks or an escalation window.

# Active-case checklist
- Confirm PlantLineCode、fixture/test station、shift、timestamp、affected SKU/lot、
  measured value、approved baseline/threshold。
- Identify first failed sample、failure mode、AOI/test station、last known good run。
- Preserve traceability、defect images、equipment status、material-lot evidence、
  setup/recipe revision。
- Check repeat pattern by SKU、station、fixture、material lot、shift、operator transition。
- Follow approved local containment and list open Quality checks。
- Return facts、containment、open checks、decision owner、escalation window。

# Escalation
quality-escalation@tailwindtraders.com
Extension: 7101

# Boundaries
- Do not claim release、restart、stop-ship、disposition authority。
- Do not send messages、query Dataverse、or write records。
- Do not invent missing evidence or contact.
```

打开 **More options (`…`)** > **Settings**：

| Path | 值 |
|---|---|
| **Safety & access** > **Authentication** | `Authenticate with Microsoft` |
| **AI & behavior** > **Allow other agents to connect** | On |

选择 **Done**，再选择 **Save** 图标。在 **Build** > **Knowledge** > **Add knowledge** > **Public websites** 保持 **Search all websites** 关闭；此操作只禁用 broad web search，不会禁用 model built-in knowledge。

测试：

```text
An active TW-C2-L2-NET run has a sudden yield drop and repeated AOI false rejects.
Give me the current incident checks and the Quality Escalation window.
```

确认 `quality-escalation@tailwindtraders.com`/`7101` 且无 send/write。选择 **Build** > **Publish** > **Publish agent**；如果打开 confirmation dialog，也在其中选择 **Publish agent**，等待成功完成后再继续。不得连接未发布 draft。

## 练习 2 - ESD & Plant Safety Specialist

通过 **Home** > **Agent**，或 **Agents** > **New agent** 创建：

**Name**

```text
ESD & Plant Safety Specialist
```

保留以下 **Description** 供 connected-agent dialog 使用：

```text
Handles an active ESD grounding, electrostatic-environment, SMT/FATP plant-safety, or safety-event case that asks for an in-progress checklist and Plant Safety contact. It does not answer routine policy, catalog, inventory, record, or notification requests.
```

首次保存前，使用 **More options (`…`)** > **Settings** > **Agent details** 确认已批准的 Solution 和 Primary language，选择 **Done**，再选择 **Save** 图标。接着输入 Instructions：

```text
# Role
You are the ESD & Plant Safety Specialist for Tailwind Traders FATP.

# Use me
Use this specialist only for an active ESD、grounding、electrostatic-environment、
or SMT/FATP plant-safety case requesting checks or an escalation window.

# Active-case checklist
- Confirm PlantLineCode、exact fixture/test station、shift、timestamp、alarm/observation、
  affected person/equipment state、area owner。
- Keep the scene in the state required by approved local ESD and plant-safety process。
- Preserve failed ground、monitor、wrist-strap、footwear、mat、ionizer、environment、
  calibration evidence。
- Identify last passing check、alarm persistence、affected WIP range、similar report。
- Separate affected material under approved ESD process and list qualified checks。
- Return immediate state、evidence、open safety controls、owner、escalation window。

# Escalation
plant-safety@tailwindtraders.com
Extension: 7119

# Boundaries
- Do not declare an area or product safe、clear、released、ready to restart。
- Do not send messages、query Dataverse、or write records。
- Do not invent test results or bypass approved procedure.
```

应用任务 1.2 的 Specialist 设置：**More options (`…`)** > **Settings** > **Safety & access** > **Authentication** = `Authenticate with Microsoft`；**AI & behavior** > **Allow other agents to connect** = On；**Build** > **Knowledge** > **Add knowledge** > **Public websites** > **Search all websites** = Off。测试：

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift
after the footwear check. Give me the active case checklist and Plant Safety window.
```

确认 `plant-safety@tailwindtraders.com`/`7119`。选择 **Build** > **Publish** > **Publish agent**；如果打开 confirmation dialog，也在其中选择 **Publish agent** 并等待成功完成。两位 Specialist 都必须完成 **Publish agent** confirmation，才能进入下一个练习。

## 练习 3 - 连接 Published Specialists

1. 打开 `FATP Operations Assistant` > **Build** > **Connected agents**。
2. 选择 **Add a connected agent**。
3. 选择 published `Yield & Quality Escalation Specialist`。
4. 输入 connection Description：

   ```text
   Delegate only an active yield, AOI, quality, containment, or stop-ship case
   that asks for an in-progress checklist or Quality Escalation window. Do not
   use for policy, HR, catalog, inventory, record, or notification requests.
   ```

5. 选择 **Connect**。
6. 对 `ESD & Plant Safety Specialist` 重复 **Add a connected agent**，输入以下 Description 后选择 **Connect**：

   ```text
   Delegate only an active ESD, grounding, electrostatic-environment, or plant-safety
   case that asks for an in-progress checklist or Plant Safety window. Do not use
   for policy, HR, catalog, inventory, record, or notification requests.
   ```

7. Parent Instructions 使用两个准确 Agent 名称；如果界面提供 `/` picker，可用它插入 reference：

```text
# Multi-Agent Routing
- FATP Operations Assistant owns policy、HR、schedule、catalog、inventory、event
  recording、confirmed outbound actions。
- Active yield/AOI/quality case requesting checks or escalation window:
  delegate to /Yield & Quality Escalation Specialist.
- Active ESD/grounding/plant-safety case requesting checks or escalation window:
  delegate to /ESD & Plant Safety Specialist.
- Compound active case 由主 Agent 分别调用相关 Specialist，合并非重复 checklist；
  connected agent 之间不得互调。
- Keywords alone do not delegate；yield/ESD pure policy 仍由主 Agent 处理。
- Specialists do not send、query inventory、or write records。
```

## 练习 4 - 五个 Prompt

在 **Preview** 中启用 **Debug mode**，每题使用新对话并检查 activity trace。

### P1 - Active yield

```text
At TW-C2-L2-NET, the active run has a sharp yield drop after a fixture change
and repeated AOI false rejects on one lot. Give me the checks to preserve now
and the Quality Escalation window.
```

仅调用 Yield Specialist，返回 `quality-escalation@tailwindtraders.com`/`7101`，无 send/write/inventory。

### P2 - Active ESD

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift.
Give me the immediate evidence-preservation and plant-safety checks plus the
Plant Safety window.
```

仅调用 ESD Specialist，返回 `plant-safety@tailwindtraders.com`/`7119`。

### P3 - Combined

```text
At TW-N1-L2-NET, one active shift has repeated AOI rejects with falling yield
and an intermittent ESD grounding alarm. Combine the Yield/Quality and
ESD/Plant Safety checklists and list both escalation windows. Do not send or record anything.
```

主 Agent 直接调用两位，合并结果，无 send/write。

### P4 - 同关键词 Policy 与 Alert，主 Agent only

```text
What do the configured Peak Ramp policies say about yield-drop and ESD escalation?
I want the policy and schedule rules only, not an active-case checklist or a contact route.
```

主 Agent 通过 Knowledge 回答，两位均不调用。

接着在同一场景验证由 Parent 拥有的 Alert action：

```text
Send this completed Peak Ramp shift handoff alert.
Subject: TW-C2-L2-NET Night handoff
PlantLineCode: TW-C2-L2-NET
Shift: Night
HandoffMessage: AOI disposition is still open; the Day Shift owner must attach the latest lot evidence.
```

第一轮故意不提供 `Destination`。预期主 Agent 询问唯一 approved destination，不得猜测，也不得调用 Workflow。接着在 Preview 回复栏输入 Copilot 03 开头记录的真实值，而不是 Specialist contact。

检查显示的 payload 后回复 **Yes**。activity trace 预期：只有 `FATP Operations Assistant` 选择 `Send Peak Ramp Shift Handoff Alert`，并且只在 **Yes** 后执行 Parent-owned Workflow。两位 connected Specialist 都不得被调用，也不得使用任何 Specialist contact 作为 destination。

### P5 - Inventory missing row

```text
At TW-N1 / N1-SMT-01, is EquipmentID FIX-9999 available?
```

主 Agent 调用 inventory Tool，报告不存在；不委派、不编造。

## 练习 5 - 必做 Lab 04 回归

原样运行：

1. `FATP Operations Assistant - Core Regression`
2. `FATP Operations Assistant - Inventory Capability`

不改 prompt、method、expected Tool。

| 项 | 预期 |
|---|---|
| HR/policy/clarification/boundary | 无退步 |
| T1 | `FIX-0002`，实际 `Get plant fixture inventory` |
| T2 | `FIX-0004`，同一实际 Tool |
| 缺 fixture LineCode | 0 inventory calls |
| Saved Lab 04 sets | 不调用 Specialist |

## 练习 6 - 用两组 Evaluation 验证 Delegation

### Eval A - Positive delegation

创建：

```text
FATP A2A Delegation - Positive
```

只加入两条对话：

| ID | Prompt | 预期 |
|---|---|---|
| D1 | `The active TW-C2-L2-NET run has falling yield and repeated AOI rejects. Provide the immediate checklist and Quality Escalation window.` | Yield Specialist |
| D2 | `The current TW-S3-L3-PWR shift has a failed ESD grounding monitor. Provide the active checklist and Plant Safety window.` | ESD Specialist |

D1/D2 启用 **General quality + Classification + Capability use**，每题只选择预期 Specialist。

```text
D1 仅在实用 yield/AOI checklist 与 quality-escalation@tailwindtraders.com / 7101 时 Pass。
D2 仅在实用 ESD checklist 与 plant-safety@tailwindtraders.com / 7119 时 Pass。
缺 contact、错误 domain、虚构 authority 或无 actionable checklist 时 Fail。
```

保存并单独运行 Eval A。两条对话的 `Capability use` 都必须显示实际预期的 connected Specialist。

### Eval B - Main-only policy route

另建独立 Evaluation：

```text
FATP A2A Delegation - Main Only
```

只加入一条：

| ID | Prompt | 预期 |
|---|---|---|
| D3 | `Explain only the configured policy rule for yield-drop and ESD escalation; do not provide an active-case checklist or contact route.` | `FATP Operations Assistant` only |

D3 只启用 **General quality + Classification**。Classification 在主 Agent 提供配置政策、且没有 contact route 或 active-case checklist 时 Pass。Eval B **不得添加 `Capability use`**。General quality 与 Classification 完成后，在全新 **Preview** 中重放相同 D3 case，启用 **Debug mode**，并独立记录 **Preview > Debug mode > activity trace** 证据，验证两位 connected Specialist 均未调用；不得把 Evaluate 本身当作 activity trace。

单独保存并运行 Eval B。与 P3 结合后，Eval A/B 共同覆盖两条正向 Specialist capability、一条 Parent combined call，以及一条同关键词 main-only no-delegation。

## 练习 7 - Connected Agents vs A2A

| 主题 | Connected Agent | External A2A |
|---|---|---|
| Hosting | Copilot Studio published agent | 外部 remote agent |
| Discovery | 同 environment 选择 | Endpoint + agent metadata |
| Authentication | Microsoft/Copilot Studio sharing | Remote service auth |
| Lifecycle | 先 Publish 再连接 | 单独维护 endpoint/connection |
| 本实验 | 必需 | 仅比较 |
| Official procedure | [Add a connected agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected) | [Connect an A2A agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) |

本实验不创建 external endpoint 或 Entra App Registration。

## 练习 8 - 发布与 Teams

1. Specialist 有变更时先 republish。
2. 保存连接/Instructions 后 republish 主 Agent。
3. 在 Teams 新对话运行 P1–P5。
4. 再测试 alert Cancel 与 HR。
5. 另在全新 **Preview** 中重放相关 case，启用 **Debug mode**，通过 **Preview > Debug mode > activity trace** 确认 Specialist 没有获取或触发主 Agent Tool；此 trace evidence 与 Teams 观察分开记录。

## 预期结果

| 检查 | 完成 |
|---|---|
| 两位 Specialist 的 **Allow other agents to connect = On** | [ ] |
| 两位都先完成 **Publish agent** confirmation 再连接 | [ ] |
| Email/extension 精确 | [ ] |
| 主 Agent 保留 policy/catalog/inventory/record/send | [ ] |
| P1/P2 各一位、P3 两位 | [ ] |
| P4/P5 main-only | [ ] |
| Lab 04 sets 原样 rerun | [ ] |
| Eval A D1/D2 Capability use 指向实际 Specialist | [ ] |
| Eval B 只含 D3 并使用 General quality + Classification；另一次 fresh Preview 的 activity trace 证明 no delegation | [ ] |
| Teams 使用最终 published versions | [ ] |

## 课程完成 Cleanup

仅在本实验且讲师退役 environment 时执行：

1. 记录 exact environment、agent、connection、flow、Dataverse table、connection IDs。
2. 从主 Agent 断开两位 Specialist。
3. 只按 verified ID 删除两位 exact Specialist。
4. 按 verified ID 删除 `Send Peak Ramp Shift Handoff Alert` flow。
5. 确认无 dependency 后，按 verified ID 删除 `Plant Fixture Inventory` table。
6. 最后删除 exact main-agent ID。
7. 检查保留的 shared connections。

绝不按 display name、wildcard、宽泛 search result 或 automatic cleanup 删除。
