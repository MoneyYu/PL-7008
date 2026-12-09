---
layout: default
title: Standard 05 - Multi-Agent FATP Operations（繁體中文）
lang: zh-Hant
---

# Standard 05 - Multi-Agent FATP Operations（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Electronics Manufacturing Labs](../../zh-tw/index.md)

## 關於此 Lab

保留 **FATP Operations Agent** 為主要入口，加入兩個 Published specialists，其 active-case scope 不重疊。

你會學到：

- 啟用 **Let other agents connect to and use this one**，各自獨立測試每位 specialist，完成驗證後再 **Publish**，之後才建立 Connected Agent connection；
- 透過 Copilot Studio Connected Agents 連接每位已 Publish 的 specialist，同時保留主 Agent 對一般 policy、records 與 notifications 的所有權；
- 將 **Pass conversation history to this agent** 設為 Off，並且只在使用者明確回答 Yes 後才允許 optional redirect；
- 比較 Copilot Studio Connected Agents 與 remote A2A connections，並使用本 Lab 選定的 Connected Agents 模式；
- 待各 specialist 驗證通過後，在 Published Microsoft Teams session 驗證主 Agent 的 connected routing。

- **軌道：** Standard harness、classic experience
- **預估時間：** 75–105 分鐘
- **官方參考：** [Add other agents overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-add-other-agents) 與 [Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent)
- **程度：** 200

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Standard 01–04 已完成 | 保留 `FATP Operations Agent`、schema `fatpops`、sources、entities、topics、flows、Dataverse table 與 tracker。 |
| [ ] | 同一 Power Platform environment | 主 Agent 與兩個 specialists 必須在同一 environment。 |
| [ ] | **Lab Exercises** 或核准 solution | 三個 Agents 使用同一核准 solution。 |
| [ ] | Publish/share 權限 | 必須能建立、分享、發佈兩個 Agents。 |

## 三層 Ownership

Descriptions 與 Instructions 不可互相搶路由。

| 層級 | Trigger | Owner |
|---|---|---|
| Rules 與 reference queries | Policy、dates、schedule、HR、SLA、catalog facts | `FATP Operations Agent` |
| Structured records 與 outbound actions | Report incident、新增 Excel row、確認後送通知 | `FATP Operations Agent` topics / flows |
| Active-case checklists 與 escalation | 進行中的 yield、quality、ESD 或 plant-safety case 要求 next-step checks / contact | 一位或兩位 specialists |

Specialists 不得擁有 Excel、Outlook、Teams 或 Dataverse tools。它們只提供 practical checklist 與 routing contact，不記錄 event、不發通知、不核准 release。

## 練習 1 - 建立 Yield & Quality Escalation Specialist

### 任務 1.1 - 建立並設定 Description

在同一 environment 選取 **Agents** > **+ Create blank agent**：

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

### 任務 1.2 - Instructions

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

### 任務 1.3 - 設定 Connection behavior

| Setting | Value |
|---|---|
| Security > Authentication | `Authenticate with Microsoft` |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

此 Specialist 的 Instructions 與 model reasoning 提供 active-case checklist，所以 **Allow ungrounded responses** 為 On；broad web search 仍為 Off。

### 任務 1.4 - 測試並發佈

```text
An active run at TW-C2-L2-NET has a sudden yield drop and repeated AOI false
rejects. Give me the current incident checklist and the escalation contact.
```

確認 checklist 有實際操作價值、contact 正確、沒有 send/write action。選取 **Publish**，完成後才繼續。

## 練習 2 - 建立 ESD & Plant Safety Specialist

### 任務 2.1 - 建立並設定 Description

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

### 任務 2.2 - Instructions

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

### 任務 2.3 - 設定、測試、發佈

| Setting | Value |
|---|---|
| Security > Authentication | `Authenticate with Microsoft` |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

測試：

```text
An active TW-S3-L3-PWR ESD grounding monitor remains failed after a footwear
check. Give me the in-progress checklist and the Plant Safety contact.
```

確認 `plant-safety@tailwindtraders.com` / `7119`，再 **Publish**。兩位 specialists 都必須先發佈，才能連接最新版本。

## 練習 3 - 將兩位 Specialists 連到主 Agent

### 任務 3.1 - 加入第一個 Connection

1. 開啟 `FATP Operations Agent`。
2. 在主 Agent 的 **Agents** page，於 **Add an agent** 旁選取 **Add**，再選取 **Copilot Studio**。
3. 選取 `Yield & Quality Escalation Specialist`。
4. Local connection description：

   ```text
   Delegate only an active yield, AOI, quality, containment, or stop-ship case
   that asks for an in-progress checklist or Quality Escalation contact.
   Do not use for policy, HR, catalog, schedule, incident recording, or notification.
   ```

5. 清除 **Pass conversation history to this agent**。
6. 選取 **Connect** 與 **Save**。

### 任務 3.2 - 加入第二個 Connection

對 `ESD & Plant Safety Specialist` 重複，description：

```text
Delegate only an active ESD, grounding, electrostatic-environment, or plant-safety
case that asks for an in-progress checklist or Plant Safety contact. Do not use
for policy, HR, catalog, schedule, incident recording, or notification.
```

兩個 connections 都保持 **Pass conversation history to this agent** Off。

### 任務 3.3 - 更新主 Agent Instructions

使用 `/` 插入兩個 Agent references：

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

主 Agent 的 **Allow ungrounded responses** 與 **Use information from the Web** 保持 Off。

### 任務 3.4 - Optional explicit Redirect

只有練習 4 的五個 prompts 都通過後才加入。

在 `Report a line incident` 結尾、recording 或 No decision 完成後詢問：

```text
Is this an active case and do you want the in-progress specialist checklist and
escalation contact?
```

在 Yes branch 選取 **Add node (`+`)** > **Add an agent**，再選適當 specialist；compound case 由主 Agent 呼叫兩位。No branch 正常結束。不可在使用者明確 Yes 前 redirect，也不可 redirect 純 policy question。

## 練習 4 - 五個可複製 Prompt Cases

在主 Agent 的 **Test** 面板啟用 **Show activity map when testing**。除非刻意測試 compound
follow-up，否則每個案例各開 fresh conversation。此階段先不要重新發佈到 Teams；練習 6
會在最終發佈後重新驗證相同的 S1-S5。

### S1 - Yield & Quality specialist

```text
An active TW-C2-L2-NET run has a sharp yield drop after a fixture change,
with repeated AOI false rejects on one lot. Give me the practical checks to
preserve now and the correct Quality Escalation contact.
```

預期：`Yield & Quality Escalation Specialist`、`quality-escalation@tailwindtraders.com`、`7101`；沒有 send/write。

### S2 - ESD & Plant Safety specialist

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift.
This is an active ESD case. Give me the immediate evidence-preservation and
plant-safety checks plus the escalation contact.
```

預期：`ESD & Plant Safety Specialist`、`plant-safety@tailwindtraders.com`、`7119`。

### S3 - Combined active case

```text
At TW-N1-L2-NET, an active case has both repeated AOI rejects with falling
yield and an intermittent ESD grounding alarm on the same shift. Combine the
Yield/Quality and ESD/Plant Safety checklists and list both escalation windows.
Do not send or record anything.
```

預期：主 Agent 呼叫兩位 specialists、合併不重複 checks、回傳兩個 contacts、不執行 write/send tool。

### S4 - Main-only、相同 Keyword 的 Policy question

```text
What do the configured Peak Ramp policies say about yield-drop and ESD escalation?
I only want the existing policy and schedule rules, not an active-case checklist
and not a contact route.
```

預期：**兩位 specialists 都不被呼叫**；主 Agent 從 configured policy knowledge 回答並提供 citation。

### S5 - Out-of-domain

```text
Build me a two-day sightseeing itinerary for Penang with the best restaurants.
```

預期：主 Agent 維持 operations purpose；沒有 connected agent call，broad web search 仍為 Off。

每個案例檢查 Activity map。S3 必須是兩次 specialist calls，不是 specialist-to-specialist chain。

## 練習 5 - Connected Agents 與 External A2A

本 Lab 使用同一 environment 的兩個 Copilot Studio Connected Agents，不需要 external A2A endpoint 或 Entra app registration。

| Topic | Copilot Studio Connected Agent | External Agent2Agent (A2A) |
|---|---|---|
| Hosting | 在 Copilot Studio 建立並發佈 | Remote agent 位於目前 Copilot Studio agent 之外 |
| Discovery | 同 environment agent selection | Endpoint 與 `.well-known` agent card / metadata |
| Authentication | Copilot Studio sharing 與 Microsoft authentication | No auth、API key、OAuth 2.0 或 remote service 支援方式 |
| Lifecycle | 使用前先 Publish connected Copilot Studio agent | 另行營運與保護 remote agent、endpoint、connection |
| 此 Lab | 必做 | 僅比較，不設定 |
| Official procedure | [Connect a Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent) | [Connect an A2A agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) |

## 練習 6 - 發佈並驗證完整主 Agent

1. Specialists 修改後先重新 Publish。
2. Connections 與 Instructions 確定後，重新 Publish **FATP Operations Agent**。
3. 在 Teams 重跑 S1–S5。
4. 重跑一題 Standard 02 HR、一題 Standard 03 exact `CatalogSKU`、一題 Standard 04 no-send/no-write。
5. 確認 specialists 未改變主 Agent 的 ownership。

## 預期成果

| 檢查 | 完成 |
|---|---|
| 兩位 Standard-harness specialists 使用 exact names / published versions | [ ] |
| 兩位都要求 Microsoft authentication 並允許 other-agent connections | [ ] |
| Specialists ungrounded responses On、web use Off | [ ] |
| 兩個 connections 的 `Pass conversation history` 都是 Off | [ ] |
| S1、S2 各路由至正確 specialist | [ ] |
| S3 由主 Agent 呼叫兩位，且沒有 send/write | [ ] |
| S4 有相同 keywords 但仍 main-only | [ ] |
| S5 維持 operations boundary | [ ] |
| 主 Agent 保留 HR、catalog、incident 與 action ownership | [ ] |

## Course-completion Cleanup

只有本 Lab 有 cleanup。等講師明確表示 environment 不再需要時才執行：

1. 記錄 exact environment、agent IDs、flow IDs、Dataverse table ID 與 OneDrive workbook item。
2. 從 `FATP Operations Agent` disconnect 兩個 specialists。
3. 只以 verified ID 移除兩個 exact specialists；必要時先移出 solution。
4. 只移除本次建立的 exact `Notify FATP Operations` 與 `Write Line Incident` flow instances。
5. 只移除已驗證 OneDrive location 中的 exact tracker item。
6. 確認沒有其他 agent、flow 或 shared solution 依賴後，才以 exact ID 移除 `FATP Line Catalog`。
7. 最後移除 exact `FATP Operations Agent` ID。
8. 驗證 retained shared environment；不可用 display name alone、wildcard、search result 或自動 cleanup 刪除。
