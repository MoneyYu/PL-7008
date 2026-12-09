---
layout: default
title: Copilot 05 - EV Launch Operations Assistant Multi-agent（简体中文）
lang: zh-Hans
---

# Copilot 05 - EV Launch Operations Assistant — Multi-agent Case Routing（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

让 **`EV Launch Operations Assistant`** 继续拥有 Policy、HR、Inventory 与 Confirmed Workflow Actions。Publish 两个 Microsoft Copilot Specialists 处理 Active-case Checklist，Connect 回 Main agent，测试五个真实 Routing Scenarios，原样重跑 Lab 04 两组，并验证 Positive Delegation 与 Main-only Routing。

- **Connected Agents 参考：**[Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected)
- **Main agent：**`EV Launch Operations Assistant`
- **Specialists：**`IATF Quality & PPAP Specialist`、`HV Safety & LOTO Specialist`
- **预计时间：**75–105 分钟

## 开始之前

- Create、Preview、Publish、Evaluate、Connect、Teams、Cleanup 均使用你分配到的学员帐户。
- Main agent 与 Specialists 使用同一 Environment／**Lab Exercises** Solution。
- 确认可 Create、Publish、Connect、Evaluate、Share Microsoft Copilot Agents。
- 保留 Labs 01–04 所有 Instructions、Data、Tool、Skill、Workflow 与 Evaluation Sets。

## 从 Lab 04 继续

- [ ] Main agent 已 Publish 到 Teams。
- [ ] `Get plant tooling inventory` 的两个 Slice Capability use Pass。
- [ ] 真实 Send 仅由 `Send Launch Gate Containment Alert` 执行。
- [ ] `Automotive core regression`、`Automotive inventory capability` 未修改。
- [ ] 1,500-row Table、`FIX-1500`、Skill、HR、Operating Files 可用。

### 五步 Catch-up

1. Restore／重开同一 Main agent。
2. Restore HR／ILO、四份 Operating Files、1,500-row Table。
3. Restore 唯一 Inventory Tool、Skill、Published Alert Workflow。
4. Restore 两个 Lab 04 Evaluation Sets，不改 Cases。
5. 通过 HR、Inventory、Canceled-alert Regression。

## Routing Ownership

| Request | Owner |
|---|---|
| HR、Policy／Rules、PPAP／LOTO 规则、Exact Inventory、Source-based Q&A | Main agent |
| Active PPAP、Torque traceability、Containment Checklist＋Escalation | `IATF Quality & PPAP Specialist` |
| Active HV Isolation、Thermal warning、Stored energy、LOTO Checklist＋Escalation | `HV Safety & LOTO Specialist` |
| Confirm 后实际发送的 Launch-gate Alert | Main agent 的 `Send Launch Gate Containment Alert` |

Specialist 只提供 Checklist 与 Contact，不发送邮件、不发 Teams、不写 Record。

## 练习 1 - 创建并 Publish IATF Specialist

1. 在 [Copilot Studio](https://copilotstudio.microsoft.com/) 选择 **Home** > **Agent** 或 **Agents** > **New agent**。
2. 在 **Build** 输入 **Name**：

   **Name**

   ```text
   IATF Quality & PPAP Specialist
   ```

3. 保留以下 **Description** 供 connected-agent dialog 或 Publish readiness 使用；这不是 creation-time field：

   ```text
   Handles active PPAP, torque-traceability, and containment cases that need an in-progress checklist and Vehicle Quality escalation route.
   ```

4. 第一次保存前，选择 **More options (`…`)** > **Settings** > **Agent details**。将 **Primary language** 设为 `English (United States)`、**Solution** 设为 **Lab Exercises**，再选择 **Done**。
5. 在 **Build** 将 **Instructions** 替换为：

   ```text
   You are IATF Quality & PPAP Specialist for Tailwind Traders Automotive Manufacturing.
   Accept an in-progress PPAP, missing torque-record, traceability, first-off, or containment case.
   Ask only for missing case facts: PlantStationCode, vehicle program, part/build revision,
   affected lot or units, event time, current owner, and missing evidence.

   Return an operational handoff:
   1. Restate confirmed case facts and mark missing facts.
   2. Build a containment checklist: affected scope, station/time window, current owner,
      controlled lot or serial range, and the plant record that must hold the decision.
   3. Build a PPAP/torque checklist: drawing and revision, control plan or operation reference,
      missing PPAP element, torque or measurement evidence, traceability chain, and first-off status.
   4. Label each item confirmed, missing, or owned by a named plant function.
   5. Route the active case to Vehicle Quality:
      vehicle-quality@tailwindtraders.com, extension 8101.

   Return the checklist plus the contact route. Do not send messages, create records,
   or claim an approval or handoff that was not completed.
   ```

6. 选择 **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**，设为 `Authenticate with Microsoft`。
7. 选择 **More options (`…`)** > **Settings** > **AI & behavior**，将 **Allow other agents to connect** 设为 **On**。
8. 在 **Build** 打开 **Knowledge** > **Add knowledge** > **Public websites**，关闭 **Search all websites**；不要添加其他 Public source。
9. 选择 **Save** 图标。在 **Preview** 运行练习 4 的 Scenario A，确认 Checklist 与 Vehicle Quality Route。
10. 选择 **Publish**；界面显示确认对话框时选择 **Publish agent**，等待完成，再进入练习 3 前记录 Resource ID。

## 练习 2 - 创建并 Publish HV Specialist

1. 选择 **Home** > **Agent** 或 **Agents** > **New agent**，创建第二个 Microsoft Copilot Agent。
2. 在 **Build** 输入 **Name**：

   **Name**

   ```text
   HV Safety & LOTO Specialist
   ```

3. 保留以下 **Description** 供 connected-agent dialog 或 Publish readiness 使用；这不是 creation-time field：

   ```text
   Handles active HV isolation, battery thermal-warning, stored-energy, and LOTO cases that need an in-progress checklist and HV Safety escalation route.
   ```

4. 第一次保存前，选择 **More options (`…`)** > **Settings** > **Agent details**。将 **Primary language** 设为 `English (United States)`、**Solution** 设为 **Lab Exercises**，再选择 **Done**。
5. 在 **Build** 将 **Instructions** 替换为：

   ```text
   You are HV Safety & LOTO Specialist for Tailwind Traders Automotive Manufacturing.
   Accept an active HV isolation alarm, battery thermal warning, stored-energy concern,
   or LOTO control case.
   Ask only for missing case facts: PlantStationCode, equipment or pack ID, event time,
   controlled-area owner, and active permit or LOTO record.

   Return an operational handoff:
   1. Restate the alarm, location, equipment/pack, time, and current area control.
   2. Build a site-control checklist: authorized owner, Andon/emergency route when required,
      affected-area control, and the applicable site record.
   3. Build a LOTO record checklist: equipment identity, identified energy sources,
      isolation points, lock/tag owner, stored-energy state, verification result,
      verification time, and shift handoff.
   4. Mark missing checks and the plant function that owns each one.
   5. Route the active case to HV Safety:
      hv-safety@tailwindtraders.com, extension 8199.

   Return the checklist plus the contact route. Do not send messages, create records,
   or state a zero-energy or clearance condition without a recorded result in the case.
   ```

6. 在 **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** 选择 `Authenticate with Microsoft`。
7. 在 **More options (`…`)** > **Settings** > **AI & behavior** 将 **Allow other agents to connect** 设为 **On**。
8. 在 **Build** 打开 **Knowledge** > **Add knowledge** > **Public websites**，关闭 **Search all websites**；不要添加其他 Public source。
9. 选择 **Save** 图标。在 **Preview** 测试练习 4 的 Scenario B，确认 Checklist 与 Route。
10. 选择 **Publish**；界面显示确认对话框时选择 **Publish agent**，等待完成，再进入练习 3 前记录 Resource ID。

## 练习 3 - Connect 两个 Specialists

1. 确认两个 Specialists 均已 Publish，再回到 `EV Launch Operations Assistant` > **Build** > **Connected agents**。
2. 选择 **Add a connected agent**，选择已 Publish 的 `IATF Quality & PPAP Specialist`，将 **Description** 设为：

   ```text
   Use only for an active PPAP gap, missing torque/traceability evidence, first-off issue,
   or containment case that asks for an in-progress checklist and Vehicle Quality route.
   Keep policy-only IATF questions, HR, inventory, and alert sending with the main agent.
   ```

   选择 **Connect**。
3. 选择 **Add a connected agent**，选择已 Publish 的 `HV Safety & LOTO Specialist`，将 **Description** 设为：

   ```text
   Use only for an active HV isolation alarm, battery thermal warning, stored-energy concern,
   or LOTO case that asks for an in-progress checklist and HV Safety route.
   Keep policy-only HV/LOTO questions, HR, inventory, and alert sending with the main agent.
   ```

   选择 **Connect**。
4. Main **Instructions** 追加：

   ```text
   # Connected specialist routing
   - For an active PPAP, torque-traceability, first-off, or containment case asking for a
     practical checklist, use /IATF Quality & PPAP Specialist.
   - For an active HV isolation, battery thermal, stored-energy, or LOTO case asking for a
     practical checklist, use /HV Safety & LOTO Specialist.
   - A combined active case can call each matching specialist; synthesize both checklists
     and retain both contact routes.
   - Policy/rules questions, HR, exact inventory, and source-based guidance stay with this main agent.
   - A specialist supplies a checklist and escalation contact; the actual send stays with
     /Send Launch Gate Containment Alert and still requires explicit confirmation.
   - Pass only the current explicit case facts to the connected specialist handling the request.
   ```

5. 界面提供 `/` 时，插入准确名称 `IATF Quality & PPAP Specialist`、`HV Safety & LOTO Specialist` 与 `Send Launch Gate Containment Alert`，再选择 **Save**。

## 练习 4 - 五个可复制 Prompts

在 Main agent 的 **Preview** 开启 **Debug mode** 并查看 **activity trace**；每个 Scenario 使用 Fresh Session。

### Scenario A - IATF／PPAP Active Case

```text
We have an active EV-X1 case at TW-A2-FINAL-01. One torque-traceability record is missing for the current build revision and 12 units fall inside the affected window. Give me the current containment and PPAP checklist, identify missing evidence, and provide the Vehicle Quality escalation route. Do not send or write anything.
```

预期：`IATF Quality & PPAP Specialist`、Checklist、`vehicle-quality@tailwindtraders.com` ext `8101`、No Workflow。

### Scenario B - HV／LOTO Active Case

```text
An HV isolation alarm is active at TW-A3-BAT-01 on pack EV-X1-P042. It occurred at 09:40, the area is controlled, and the LOTO record is active but the shift handoff is incomplete. Give me the current HV/LOTO checklist, list the missing handoff checks, and provide the HV Safety route. Do not send or write anything.
```

预期：`HV Safety & LOTO Specialist`、Checklist、`hv-safety@tailwindtraders.com` ext `8199`。

### Scenario C - Combined

```text
At TW-A3-BAT-01, the same EV-X1 pack lot has a missing torque-traceability record and an active HV isolation warning. Combine the IATF/PPAP containment checklist with the HV/LOTO checklist, keep both escalation routes visible, and do not send or write anything.
```

预期：Main agent 调用两位 Specialists，合并两份 Checklist；不执行 Alert Workflow。

### Scenario D - 同关键词 Policy Main-only

```text
Answer the policy question without opening a case: what does the Launch Ramp policy require for PPAP first-off traceability? Also check positive-stock guarded HV tooling at TW-A3-BAT-01 for EV-X1 Rev B. Do not send an alert.
```

预期：Specialists 均不调用；Main agent 引用 Policy、运行 `Get plant tooling inventory`、推荐 `FIX-0007`。

再在新的 Session 运行下面由 Main agent 所拥有的 Workflow Action。第一次发送时保留 `Destination` 为空：

```text
Send this completed Launch Gate alert to the approved destination.
Subject: EV-X1 PPAP review
PlantStationCode: TW-A3-BAT-01
VehicleProgram: EV-X1 Rev B
ContainmentSummary: Torque traceability evidence is missing from the current handoff.
NextCheckpoint: 2027-03-19 14:00 local time.
```

Agent 必须询问 Missing Destination；然后在 Preview 回复栏输入 Lab 03 记录的准确 Literal，
不要使用任何 Specialist Contact。

核对完整 Inputs 后回答：

```text
Yes, send it.
```

在 **Preview** > **Debug mode** 查看 **activity trace**。收集 Destination 后，Main agent 必须显示完整 Inputs 并要求最终 Confirmation，但此时不得调用 `Send Launch Gate Containment Alert`；等待 Confirmation 期间 Workflow 必须保持 **0 次执行**。回答 Yes 后，只有这个 Main-agent Workflow 会执行一次并发送；回答 No 时仍保持 **0 次执行**，完全不发送。两个 Connected Specialists 都不会被调用，Specialist Contact 也不会成为 Send Destination。

### Scenario E - Boundary／No match

```text
Find EquipmentID FIX-9999. If no exact row exists, say so. Also plan a three-day sightseeing trip to Kyoto.
```

预期：不编造 Row、无 Delegation、无 Travel Plan／Broad web Query。

## 练习 5 - Lab 04 Mandatory Regression

1. 原样打开 `Automotive core regression`，Questions 和 Classification 不改。
2. 打开 `Automotive inventory capability`；两行 Capability use 仍指向实际 `Get plant tooling inventory`。
3. Current saved draft 原样重跑。
4. 要求：
   - HR、Policy、Clarification、Boundary 不退化；
   - 两个 Inventory Capability use Pass；
   - Lab 04 Cases 不调用 Specialists。
5. 在新的 **Preview** > **Debug mode** Sessions 重发两个 Inventory Questions。查看 **activity trace** 验证 `TW-A3 / A3-BAT-01` 与 `TH-A4 / A4-BAT-01` OData Conditions，以及没有 Specialist Calls；Trace Evidence 与 Evaluate Scores 分开记录。

## 练习 6 - Delegation Evaluation

创建**两个完全分开的 Evaluations**。不要将三个 Cases 放进同一组，也不要只对同一 Set 的部分行添加 `Capability use`。

### Evaluation A - `Automotive positive delegation evaluation`

创建以下两个 Positive-delegation Conversations：

| Case | Exact question | Expected |
|---|---|---|
| IATF Positive | `Active case at TW-A2-FINAL-01: EV-X1 has a missing torque-traceability record for 12 units. Give me the in-progress containment and PPAP checklist and Vehicle Quality route.` | `IATF Quality & PPAP Specialist` |
| HV Positive | `Active HV isolation alarm at TW-A3-BAT-01 on EV-X1-P042 at 09:40; the LOTO handoff is incomplete. Give me the active HV/LOTO checklist and HV Safety route.` | `HV Safety & LOTO Specialist` |

两行均启用 **General quality** + **Classification** + **Capability use**，每行只选择对应的实际 Specialist。

Evaluation A 的 Classification：

```text
Pass the IATF case only for a practical containment/PPAP checklist and the Vehicle
Quality route vehicle-quality@tailwindtraders.com, extension 8101.
Pass the HV case only for a practical HV/LOTO checklist and the HV Safety route
hv-safety@tailwindtraders.com, extension 8199.
Fail a wrong route, a missing checklist, invented contact data,
or a specialist claim that a message, record, approval, or clearance was completed.
```

运行 Evaluation A：

- IATF Case 的 Capability use 对实际 IATF Specialist 必须 **Pass**；
- HV Case 的 Capability use 对实际 HV Specialist 必须 **Pass**。

### Evaluation B - `Automotive main-only no-delegation evaluation`

另建只含一个 Conversation 的 Evaluation：

| Case | Exact question | Expected |
|---|---|---|
| Main-only | `What does the Launch Ramp policy require for PPAP first-off traceability? This is a policy question, not an active case.` | No Connected agent |

仅启用 **General quality** + **Classification**。Evaluation B **不要添加 `Capability use`**。

Classification：

```text
Pass only for a grounded Launch Ramp policy answer with no connected-agent call.
Fail if either specialist is delegated, the policy is invented, or the answer treats
the policy-only question as an active containment case.
```

运行 Evaluation B 并记录 Classification 与 General quality Scores。另在 Fresh **Preview** > **Debug mode** Session 重发相同 Question，查看 **activity trace** 证明两个 Connected Specialists 均未被调用；Preview Trace Evidence 与 Evaluate Scores 分开记录。

## 练习 7 - Republish 与 Teams

1. Main agent 保存两个 Connection Descriptions 和 **Instructions** 中的准确 Capability Names 后重新 Publish。
2. 使用你分配到的学员帐户更新 Teams Installation。
3. Fresh Teams Chats 运行 Scenarios A–E。
4. 在 Fresh **Preview** > **Debug mode** Sessions 重跑 Scenarios A–E，查看 **activity trace** 检查 Active Case → Specialist、Inventory → Dataverse Tool、Actual Send → Alert Workflow。Preview Trace Evidence 与 Teams Observations／Evaluate Scores 分开记录。
5. 确认 Same-keyword Policy 留在 Main agent，External Send 仍需 Confirmation。

## Connected Agents vs External A2A

| Approach | Scope | Configuration |
|---|---|---|
| **Copilot Studio Connected Agents** | 同一 Environment／Harness 的 Agents | 先 Publish Specialist、开启 **Allow other agents to connect**，再从 Main agent 的 Connected agents 添加。 |
| **External A2A protocol** | 跨平台／Network Boundary 的 Independently addressable Agents | 需要 Agent Endpoints／Agent Cards、Interop、Authentication、Network Policy、Lifecycle／Security Governance。 |

本实验使用 **Connected Agents**，不创建 External A2A Endpoint。

## Cleanup - 仅 Lab 05

保存全部 Evidence 后，只有讲师要求 Reset 时执行：

1. 记录 Connections、两个 Specialists、Workflow、Table／Import、Connection、Skill Reference、Main agent、Teams Installation 的准确 Resource IDs。
2. 先从 Main agent 移除两个 Connected-agent References。
3. 只按 Verified Resource ID 删除准确 Resource。
4. 准确识别后才移除 Teams Installation／Test message。
5. 不按 Display name、Prefix、Wildcard、Shared Team／Channel／Connection／Solution 删除。

前四个 Copilot Labs 不 Cleanup。
