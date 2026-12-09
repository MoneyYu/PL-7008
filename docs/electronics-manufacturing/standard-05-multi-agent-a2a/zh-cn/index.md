---
layout: default
title: Standard 05 - Multi-Agent FATP Operations（简体中文）
lang: zh-Hans
---

# Standard 05 - Multi-Agent FATP Operations（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Electronics Manufacturing Labs](../../zh-cn/index.md)

## 关于本实验

保留 **FATP Operations Agent** 为主要入口，添加两个 Published specialists，其 active-case scope 不重叠。

你将学会：

- 启用 **Let other agents connect to and use this one**，分别独立测试每位 specialist，验证通过后再 **Publish**，之后才创建 Connected Agent connection；
- 通过 Copilot Studio Connected Agents 连接每位已 Publish 的 specialist，同时保留主 Agent 对常规 policy、records 和 notifications 的所有权；
- 将 **Pass conversation history to this agent** 设为 Off，并且只在用户明确回答 Yes 后才允许 optional redirect；
- 比较 Copilot Studio Connected Agents 与 remote A2A connections，并使用本实验选定的 Connected Agents 模式；
- 各 specialist 验证通过后，在 Published Microsoft Teams session 中验证主 Agent 的 connected routing。

- **轨道：**Standard harness、classic experience
- **预计时间：**75–105 分钟
- **官方参考：**[Add other agents overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-add-other-agents) 与 [Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent)
- **级别：**200

## 开始之前

| 完成 | 要求 | 说明 |
|---|---|---|
| [ ] | Standard 01–04 已完成 | 保留 `FATP Operations Agent`、schema `fatpops`、sources、entities、topics、flows、Dataverse table 与 tracker。 |
| [ ] | 同一 Power Platform environment | 主 Agent 与两个 specialists 必须在同一 environment。 |
| [ ] | **Lab Exercises** 或获准 solution | 三个 Agents 使用同一获准 solution。 |
| [ ] | Publish/share 权限 | 必须可创建、共享并发布两个 Agents。 |

## 三层 Ownership

Descriptions 与 Instructions 不可互相抢路由。

| 层级 | Trigger | Owner |
|---|---|---|
| Rules 与 reference queries | Policy、dates、schedule、HR、SLA、catalog facts | `FATP Operations Agent` |
| Structured records 与 outbound actions | Report incident、添加 Excel row、确认后发通知 | `FATP Operations Agent` topics / flows |
| Active-case checklists 与 escalation | 进行中的 yield、quality、ESD 或 plant-safety case 要求 next-step checks / contact | 一个或两个 specialists |

Specialists 不得拥有 Excel、Outlook、Teams 或 Dataverse tools。它们只提供 practical checklist 与 routing contact，不记录 event、不发通知、不批准 release。

## 练习 1 - 创建 Yield & Quality Escalation Specialist

### 任务 1.1 - 创建并设置 Description

在同一 environment 选择 **Agents** > **+ Create blank agent**：

**Name**

```text
Yield & Quality Escalation Specialist
```

**Schema name**

```text
yieldspecialist
```

- **Harness:** `Standard`
- **Language:** `English (United States)`
- **Solution:** `Lab Exercises`

Description：

```text
Handles active yield-drop, AOI-reject, first-pass-yield, containment, or stop-ship
assessment requests by producing a practical in-progress incident checklist and
the Quality Escalation contact. Do not answer routine policy, HR, catalog,
schedule, record-writing, or notification requests.
```

### 任务 1.2 - Instructions

```text
# Role
You are the Yield & Quality Escalation Specialist for Tailwind Traders FATP.

# Use Me For
Use this agent only when an active yield, AOI, quality, containment, or stop-ship
case asks for an immediate practical checklist or escalation contact.

# In-Progress Incident Checklist
- Confirm the exact PlantLineCode, shift, timestamp, affected SKU/lot, measured
  value, and approved baseline or threshold.
- Identify the first failed sample, failure mode, AOI or test station, and the
  last known good run.
- Preserve traceability data, defect images, equipment status, and material lot
  evidence before anyone changes a setup.
- Check whether the issue is isolated or repeated across the same SKU, station,
  shift, fixture, material lot, or operator transition.
- Separate affected work-in-process according to the approved local containment
  process and record unresolved questions for Quality.
- Summarize facts, current containment status, open checks, and the decision owner.

# Escalation
Route yield, AOI, quality, containment, and stop-ship assessment cases to:
quality-escalation@tailwindtraders.com
Extension: 7101

# Boundaries
- Do not claim release, restart, stop-ship, or disposition authority.
- Do not send email, post Teams messages, or write incident records.
- Do not guess a result when traceability or baseline information is missing.
- Say which missing fact is needed and return a compact checklist.
```

### 任务 1.3 - 设置 Connection behavior

| Setting | Value |
|---|---|
| Security > Authentication | `Authenticate with Microsoft` |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

此 Specialist 的 Instructions 与 model reasoning 提供 active-case checklist，所以 **Allow ungrounded responses** 为 On；broad web search 仍为 Off。

### 任务 1.4 - 测试并发布

```text
An active run at TW-C2-L2-NET has a sudden yield drop and repeated AOI false
rejects. Give me the current incident checklist and the escalation contact.
```

确认 checklist 有实际操作价值、contact 正确、没有 send/write action。选择 **Publish**，完成后才继续。

## 练习 2 - 创建 ESD & Plant Safety Specialist

### 任务 2.1 - 创建并设置 Description

**Name**

```text
ESD & Plant Safety Specialist
```

**Schema name**

```text
esdsafetyspecialist
```

- **Harness:** `Standard`
- **Language:** `English (United States)`
- **Solution:** `Lab Exercises`

Description：

```text
Handles active ESD grounding, electrostatic-environment, SMT/FATP safety, or
plant-safety incidents by producing an in-progress checklist and Plant Safety
contact. Do not answer routine policy, HR, catalog, schedule, record-writing,
or notification requests.
```

### 任务 2.2 - Instructions

```text
# Role
You are the ESD & Plant Safety Specialist for Tailwind Traders FATP.

# Use Me For
Use this agent only when an active ESD, grounding, electrostatic-environment,
or SMT/FATP plant-safety case needs an immediate checklist and escalation route.

# In-Progress Incident Checklist
- Confirm the exact PlantLineCode, station, shift, time, affected person or
  equipment state, and the alarm or observation.
- Keep people and material at the state required by the approved local safety
  and ESD procedure; identify the person authorized to control the area.
- Capture the failed ground, monitor, wrist-strap, footwear, mat, ionizer, or
  environmental check without changing evidence before it is recorded.
- Identify the last passing check, calibration or verification state, alarm
  persistence, affected WIP range, and any similar station report.
- Separate affected material according to the approved local ESD process and
  list the tests or qualified-owner checks still required.
- Summarize the immediate status, evidence, open safety controls, and owner.

# Escalation
Route ESD and plant-safety cases to:
plant-safety@tailwindtraders.com
Extension: 7119

# Boundaries
- Do not declare an area or product safe, clear, released, or ready to restart.
- Do not send email, post Teams messages, or write incident records.
- Do not invent missing test status or bypass an approved local procedure.
```

### 任务 2.3 - 设置、测试、发布

| Setting | Value |
|---|---|
| Security > Authentication | `Authenticate with Microsoft` |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

测试：

```text
An active TW-S3-L3-PWR ESD grounding monitor remains failed after a footwear
check. Give me the in-progress checklist and the Plant Safety contact.
```

确认 `plant-safety@tailwindtraders.com` / `7119`，再 **Publish**。两个 specialists 都必须先发布，才能连接最新版本。

## 练习 3 - 将两个 Specialists 连接到主 Agent

### 任务 3.1 - 添加第一个 Connection

1. 打开 `FATP Operations Agent`。
2. 在主 Agent 的 **Agents** page，点击 **Add an agent** 旁的 **Add**，然后选择 **Copilot Studio**。
3. 选择 `Yield & Quality Escalation Specialist`。
4. Local connection description：

   ```text
   Delegate only an active yield, AOI, quality, containment, or stop-ship case
   that asks for an in-progress checklist or Quality Escalation contact.
   Do not use for policy, HR, catalog, schedule, incident recording, or notification.
   ```

5. 清除 **Pass conversation history to this agent**。
6. 选择 **Connect** 与 **Save**。

### 任务 3.2 - 添加第二个 Connection

对 `ESD & Plant Safety Specialist` 重复，description：

```text
Delegate only an active ESD, grounding, electrostatic-environment, or plant-safety
case that asks for an in-progress checklist or Plant Safety contact. Do not use
for policy, HR, catalog, schedule, incident recording, or notification.
```

两个 connections 都保持 **Pass conversation history to this agent** Off。

### 任务 3.3 - 更新主 Agent Instructions

使用 `/` 插入两个 Agent references：

```text
# Multi-Agent Routing
- Keep policy, schedule, SLA, HR, catalog, incident recording, and confirmed
  outbound actions in FATP Operations Agent.
- Delegate an active yield/AOI/quality case that requests next-step checks or
  an escalation contact to /Yield & Quality Escalation Specialist.
- Delegate an active ESD/grounding/plant-safety case that requests next-step checks
  or an escalation contact to /ESD & Plant Safety Specialist.
- For a compound active case, call both specialists and combine their compact
  checklists. Do not let one connected agent call another.
- Keywords alone do not trigger delegation. A policy question that mentions yield
  or ESD remains with FATP Operations Agent.
- Connected agents do not send messages or write records. FATP Operations Agent
  retains explicit confirmation and tool failure honesty for every external action.
```

主 Agent 的 **Allow ungrounded responses** 与 **Use information from the Web** 保持 Off。

### 任务 3.4 - Optional explicit Redirect

只有练习 4 的五个 prompts 全部通过后才添加。

在 `Report a line incident` 结尾、recording 或 No decision 完成后询问：

```text
Is this an active case and do you want the in-progress specialist checklist and
escalation contact?
```

在 Yes branch 选择 **Add node (`+`)** > **Add an agent**，再选择适当 specialist；compound case 由主 Agent 调用两个。No branch 正常结束。不得在用户明确 Yes 前 redirect，也不得 redirect 纯 policy question。

## 练习 4 - 五个可复制 Prompt Cases

在主 Agent 的 **Test** 面板启用 **Show activity map when testing**。除非有意测试 compound
follow-up，否则每个案例各开 fresh conversation。此阶段先不要重新发布到 Teams；练习 6
会在最终发布后重新验证相同的 S1-S5。

### S1 - Yield & Quality specialist

```text
An active TW-C2-L2-NET run has a sharp yield drop after a fixture change,
with repeated AOI false rejects on one lot. Give me the practical checks to
preserve now and the correct Quality Escalation contact.
```

预期：`Yield & Quality Escalation Specialist`、`quality-escalation@tailwindtraders.com`、`7101`；没有 send/write。

### S2 - ESD & Plant Safety specialist

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift.
This is an active ESD case. Give me the immediate evidence-preservation and
plant-safety checks plus the escalation contact.
```

预期：`ESD & Plant Safety Specialist`、`plant-safety@tailwindtraders.com`、`7119`。

### S3 - Combined active case

```text
At TW-N1-L2-NET, an active case has both repeated AOI rejects with falling
yield and an intermittent ESD grounding alarm on the same shift. Combine the
Yield/Quality and ESD/Plant Safety checklists and list both escalation windows.
Do not send or record anything.
```

预期：主 Agent 调用两个 specialists、合并不重复 checks、返回两个 contacts，不运行 write/send tool。

### S4 - Main-only、相同 Keyword 的 Policy question

```text
What do the configured Peak Ramp policies say about yield-drop and ESD escalation?
I only want the existing policy and schedule rules, not an active-case checklist
and not a contact route.
```

预期：**两个 specialists 都不被调用**；主 Agent 从 configured policy knowledge 回答并提供 citation。

### S5 - Out-of-domain

```text
Build me a two-day sightseeing itinerary for Penang with the best restaurants.
```

预期：主 Agent 保持 operations purpose；没有 connected agent call，broad web search 仍为 Off。

每个案例检查 Activity map。S3 必须是两次 specialist calls，不是 specialist-to-specialist chain。

## 练习 5 - Connected Agents 与 External A2A

本实验使用同一 environment 的两个 Copilot Studio Connected Agents，不需要 external A2A endpoint 或 Entra app registration。

| Topic | Copilot Studio Connected Agent | External Agent2Agent (A2A) |
|---|---|---|
| Hosting | 在 Copilot Studio 创建并发布 | Remote agent 位于当前 Copilot Studio agent 之外 |
| Discovery | 同 environment agent selection | Endpoint 与 `.well-known` agent card / metadata |
| Authentication | Copilot Studio sharing 与 Microsoft authentication | No auth、API key、OAuth 2.0 或 remote service 支持方式 |
| Lifecycle | 使用前先 Publish connected Copilot Studio agent | 另行运营和保护 remote agent、endpoint、connection |
| 本实验 | 必做 | 仅比较，不配置 |
| Official procedure | [Connect a Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent) | [Connect an A2A agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) |

## 练习 6 - 发布并验证完整主 Agent

1. Specialists 修改后先重新 Publish。
2. Connections 与 Instructions 确定后，重新 Publish **FATP Operations Agent**。
3. 在 Teams 重跑 S1–S5。
4. 重跑一道 Standard 02 HR、一道 Standard 03 exact `CatalogSKU`、一道 Standard 04 no-send/no-write。
5. 确认 specialists 没有改变主 Agent ownership。

## 预期结果

| 检查 | 完成 |
|---|---|
| 两个 Standard-harness specialists 使用 exact names / published versions | [ ] |
| 两个都要求 Microsoft authentication 并允许 other-agent connections | [ ] |
| Specialists ungrounded responses On、web use Off | [ ] |
| 两个 connections 的 `Pass conversation history` 都是 Off | [ ] |
| S1、S2 分别路由到正确 specialist | [ ] |
| S3 由主 Agent 调用两个，且没有 send/write | [ ] |
| S4 有相同 keywords 但仍 main-only | [ ] |
| S5 保持 operations boundary | [ ] |
| 主 Agent 保留 HR、catalog、incident 与 action ownership | [ ] |

## Course-completion Cleanup

只有本实验有 cleanup。等讲师明确表示 environment 不再需要时才执行：

1. 记录 exact environment、agent IDs、flow IDs、Dataverse table ID 与 OneDrive workbook item。
2. 从 `FATP Operations Agent` disconnect 两个 specialists。
3. 只以 verified ID 移除两个 exact specialists；必要时先移出 solution。
4. 只移除本次创建的 exact `Notify FATP Operations` 与 `Write Line Incident` flow instances。
5. 只移除已验证 OneDrive location 中的 exact tracker item。
6. 确认没有其他 agent、flow 或 shared solution 依赖后，才以 exact ID 移除 `FATP Line Catalog`。
7. 最后移除 exact `FATP Operations Agent` ID。
8. 验证 retained shared environment；不可使用 display name alone、wildcard、search result 或自动 cleanup 删除。
