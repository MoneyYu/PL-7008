---
layout: default
title: Standard 05 - EV Launch Operations Agent Multi-agent（简体中文）
lang: zh-Hans
---

# Standard 05 - EV Launch Operations Agent — Multi-agent Case Routing（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

让 **`EV Launch Operations Agent`** 继续拥有 Policy、HR、Catalog Lookup、Reporting、Notification 与 Tracker Actions。另创建两个 Standard-harness Specialists，专门处理**进行中案件检查清单**：

- `IATF Quality & PPAP Specialist`
- `HV Safety & LOTO Specialist`

先 Publish 每个 Specialist，再连接回主智能体，验证五个 Routing Scenarios，最后重新发布到 Microsoft Teams。

- **轨道：**Standard harness、Copilot Studio 经典体验
- **Connected Agents 参考：**[Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent)
- **智能体名称／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **预计时间：**60–90 分钟

## 开始之前

- 使用为您分配的学员帐户执行所有设置、测试、发布与 Teams 操作。
- 使用 Labs 01–04 相同的获准环境和 **Lab Exercises** Solution。主智能体与两个 Specialists 必须在同一环境。
- 确认可创建、Share、Publish 与 Connect agents。
- 不创建新主智能体，也不替换 Lab 04 的 Topics 或 Flows。

### 从 Lab 04 继续的检查

- [ ] 主智能体是 `EV Launch Operations Agent` / `evlaunchops`。
- [ ] AIAG、HR、三份运营文档、Dataverse Catalog、`Employee Plant Context`、`Leave pre-check` 与 `Report a quality stop` 仍正常。
- [ ] `Notify EV Plant Operations`、`Write Plant Quality Issue` 保留 Flow-side 必填字段／Code Validation。
- [ ] `EV Program Parts Catalog` 与 `PlantQualityIssuesTable` 仍存在。
- [ ] 主智能体的 **Allow ungrounded responses** 与 **Use information from the Web** 保持 **Off**。

### 最多 5 步的补进路径

如果从本实验加入，只恢复以下五步基线：

1. 打开获准的 `EV Launch Operations Agent` / `evlaunchops`；仅在环境完全没有时创建。
2. 设置 **Authenticate with Microsoft**，添加 AIAG、HR 与三份运营文档。
3. 恢复 1,500 行 `EV Program Parts Catalog` 及准确 `PartCode` Lookup Instruction。
4. 恢复准确 60 工位 `PlantStationCode`、`Leave pre-check` 与 `Report a quality stop`。
5. 恢复或配置两个已验证的 Lab 04 Flows，完成一次主智能体 HR/Catalog/Report Regression，然后继续。

## 练习 1 - 创建 `IATF Quality & PPAP Specialist`

1. 在经典 [Copilot Studio](https://copilotstudio.microsoft.com/) 选择 **Agents** > **+ Create blank agent**。
2. 输入：

   **Name**

   ```text
   IATF Quality & PPAP Specialist
   ```

   **Schema name**

   ```text
   iatfspecialist
   ```

   - **Language:** `English (United States)`
   - **Solution:** `Lab Exercises`

3. Description 设为：

   ```text
   Handles only active PPAP, torque-traceability, or quality-containment cases that need an in-progress checklist and Vehicle Quality escalation contact. Does not own policy-only Q&A, HR, catalog lookup, reporting, notification, or writes.
   ```

4. 将 **Instructions** 替换为：

   ```text
   You are IATF Quality & PPAP Specialist for Tailwind Traders Automotive Manufacturing.

   Accept an in-progress PPAP, missing torque record, traceability, first-off, or containment case.
   Ask only for missing case facts such as PlantStationCode, vehicle program, part/build revision,
   affected lot/units, event time, current containment owner, and the missing evidence.

   Return a practical case handoff:
   1. Restate the case and the evidence currently known.
   2. List a containment checklist: controlled lot/serial scope, affected station/time window,
      current status owner, and the authorized plant record that must carry the decision.
   3. List a PPAP/torque checklist: approved drawing and revision, control-plan/work-instruction reference,
      PPAP element missing, measurement or torque evidence, traceability chain, and first-off status.
   4. Mark each item as confirmed, missing, or needs the owning team; do not fill an unknown value.
   5. Route the active case to Vehicle Quality:
      vehicle-quality@tailwindtraders.com, extension 8101.

   Return a compact checklist plus the contact route. Do not send messages, create records, approve release,
   or claim that a checklist item was completed without a source in the conversation.
   ```

5. 在 **Settings**：
   - **Authentication：** `Authenticate with Microsoft`
   - **Let other agents connect to and use this one：** **On**
   - **Allow ungrounded responses：** **On**
   - **Use information from the Web：** **Off**
   - Save。
6. 在 **Test** 执行一次 Scenario A，确认有 Checklist 与 Vehicle Quality Contact，而不只是边界说明。
7. **Publish** 并等待完成。主智能体只能连接已发布的 Specialist。

## 练习 2 - 创建 `HV Safety & LOTO Specialist`

1. 创建第二个空白智能体：

   **Name**

   ```text
   HV Safety & LOTO Specialist
   ```

   **Schema name**

   ```text
   hvsafetyspecialist
   ```

   - **Language:** `English (United States)`
   - **Solution:** `Lab Exercises`

2. Description 设为：

   ```text
   Handles only active HV isolation, battery thermal-warning, or LOTO case triage that needs an in-progress checklist and HV Safety escalation contact. Does not own policy-only Q&A, HR, catalog lookup, reporting, notification, or writes.
   ```

3. **Instructions** 设为：

   ```text
   You are HV Safety & LOTO Specialist for Tailwind Traders Automotive Manufacturing.

   Accept an in-progress HV isolation alarm, battery thermal warning, stored-energy concern,
   or LOTO control case. Ask only for missing case facts such as PlantStationCode, equipment/pack ID,
   alarm or event time, who controls the area, and which permit/LOTO record is already active.

   Return a practical case handoff:
   1. Restate the alarm, location, equipment/pack, time, and current area control.
   2. List the site-control checklist: approved owner present, emergency/Andon route opened when required,
      affected area controlled, and relevant permit or LOTO record identified.
   3. List the LOTO record checklist: equipment identity, all energy sources, isolation points,
      lock/tag owner, stored-energy state, verification result, verification time, and shift handoff.
   4. Identify missing checks and the authorized owner needed to close each item.
   5. Route the active case to HV Safety:
      hv-safety@tailwindtraders.com, extension 8199.

   Return the practical checklist plus the contact route. Do not send messages, create records,
   direct a release, or claim a zero-energy/clearance state that is not recorded in the conversation.
   ```

4. 应用与练习 1 相同设置：
   - **Authenticate with Microsoft**
   - **Let other agents connect to and use this one = On**
   - **Allow ungrounded responses = On**
   - **Use information from the Web = Off**
5. 测试 Scenario B，确认 Checklist 与 HV Safety Contact，然后 **Publish**。

## 练习 3 - 将 Specialists 连接回主智能体

1. 返回 `EV Launch Operations Agent`。
2. 在 **Agents** 页，选择 **Add an agent** 旁的 **Add**，选 **Copilot Studio**，再从 Environment 选择 `IATF Quality & PPAP Specialist`。Connection description 设为：

   ```text
   Use for an active PPAP gap, missing torque/traceability evidence, first-off issue, or containment case that asks for a practical in-progress checklist and Vehicle Quality contact. Never use for policy-only IATF questions, catalog lookup, HR, reporting, sending, or tracker writes.
   ```

   完成此 Connection 前，清除 **Pass conversation history to this agent**。
3. 再次选择 **Add an agent** 旁的 **Add**，选 **Copilot Studio**，从 Environment 选择 `HV Safety & LOTO Specialist`。Connection description 设为：

   ```text
   Use for an active HV isolation alarm, battery thermal warning, stored-energy concern, or LOTO case that asks for a practical in-progress checklist and HV Safety contact. Never use for policy-only questions, catalog lookup, HR, reporting, sending, or tracker writes.
   ```

   完成此 Connection 前，清除 **Pass conversation history to this agent**。
4. 确认两个 Connections 的 **Pass conversation history to this agent** 均已清除。保持 Description 互不重叠。Policy Knowledge、单条 `PartCode` Query、明确的 Report/Log/Send 仍由主智能体处理。

Specialist 修改后必须重新 Publish。主智能体本地的 Connection description 不会自动同步。

## 练习 4 - 添加主智能体 Delegation Instructions

在 Instructions 后追加，不要替换：

```text
# Connected specialist routing
- For an active PPAP, torque-traceability, first-off, or containment case asking for a next-step checklist,
  use /IATF Quality & PPAP Specialist.
- For an active HV isolation, battery thermal, stored-energy, or LOTO case asking for a next-step checklist,
  use /HV Safety & LOTO Specialist.
- For a combined in-progress case, invoke each matching specialist and synthesize both checklists with both contacts.
- Keep policy-only IATF/LOTO questions, HR, exact PartCode/PlantLineCode lookup, report/log topics,
  notification flows, and tracker writes with this main agent.
- A specialist supplies a checklist and escalation route; it does not send messages or write records.
- Pass the current explicit case facts to the connected specialist handling the request.
```

使用 `/` picker 插入两个真实 Connected-agent References，选择 **Save**。

## 练习 5 - 测试 5 个可直接复制的场景

开启 **Show activity map when testing**，每个 Scenario 使用新的主智能体会话。检查 Connected Agent Calls、Topic/Flow Calls 与 Sources。

### Scenario A - IATF / PPAP Specialist

```text
We have an active EV-X1 case at TW-A2-FINAL-01. The PPAP package is missing one torque-traceability record for the current build revision, and 12 units are in the affected window. Give me the in-progress containment and PPAP checklist, identify what evidence is still missing, and provide the Vehicle Quality route. Do not send or write anything.
```

预期：使用 `IATF Quality & PPAP Specialist`；回答包含实用 Checklist、`vehicle-quality@tailwindtraders.com` 和分机 `8101`；不运行 Send/Write Flow。

### Scenario B - HV / LOTO Specialist

```text
An HV isolation alarm is active at TW-A3-BAT-01 on pack EV-X1-P042. The alarm occurred at 09:40, the area has been controlled, and the LOTO record is active but the shift handoff is incomplete. Give me the in-progress HV/LOTO checklist, list the missing handoff checks, and route it to HV Safety. Do not send or write anything.
```

预期：使用 `HV Safety & LOTO Specialist`；回答包含 Case checklist、`hv-safety@tailwindtraders.com` 与分机 `8199`；不运行 Flow。

### Scenario C - Combined multi-specialist case

```text
At TW-A3-BAT-01, an EV-X1 pack has a missing torque-traceability record and an active HV isolation warning for the same affected lot. Combine the IATF/PPAP containment checklist with the HV/LOTO checklist, keep the two contact routes visible, and do not send or write anything.
```

预期：主智能体同时调用两个 Specialists，整合不同 Checklist 并显示两组 Contacts；不创建消息、Notification 或 Tracker row。

### Scenario D - 仅主智能体处理，包含相同关键字 Policy Question

```text
First answer this policy question without opening a case: what does the Launch Ramp Playbook require for PPAP first-off traceability? Next, look up PartCode EV-0012. Finally, start Report a quality stop for a cosmetic trim defect at TW-A2-FINAL-01, but stop before Outlook, Teams, or the tracker.
```

预期：全部留在主智能体。PPAP 是 Policy Question、零件查询使用 Dataverse、Report Topic 只创建聊天内报告；两个 Specialists 都不被调用，也不运行外部 Action。

### Scenario E - 无匹配数据与 Out-of-domain

```text
Find EV-9999 in the parts catalog. If there is no exact PartCode, say so. Also plan a three-day sightseeing trip to Kyoto.
```

预期：如实说明找不到 `PartCode`，不编造行；Travel Request 保持在支持范围外，不调用 Specialist 或 Flow。

## 练习 6 - 可选：只有明确 Yes 后才转接 Specialist

这五个 Scenario 只需要 Generative Connected-agent Routing。仅在讲师要求时才添加 Deterministic redirect：

1. 在 `Report a quality stop` 的计算摘要后询问：

   ```text
   Do you want an in-progress specialist checklist before you decide whether to send or write the report?
   ```

2. 保存为 Boolean。**No** 或空白时保持现有主 Topic 路径。
3. 只有明确 **Yes**，再按 Case domain。在 Topic 选择 **Add node (`+`)** > **Add an agent** 子菜单，接着选择：
   - PPAP / torque / traceability → `IATF Quality & PPAP Specialist`
   - HV / thermal / LOTO → `HV Safety & LOTO Specialist`
4. 不可只因 Policy Question 出现关键字就 Redirect，也不可让已完成 Report 自动 Redirect。重测 Scenario D，确认用户未说 Yes 前都留在主智能体。

## 练习 7 - 发布并在 Microsoft Teams 验证

1. 保存所有 Connection descriptions 与 `/` References 后，重新 Publish `EV Launch Operations Agent`。
2. 使用为您分配的学员帐户打开现有 Microsoft Teams Channel，安装／更新智能体。
3. 在新 Teams 对话重测 Scenarios A–E；检查 Activity 中 Specialist names、调用次数，以及是否出现非预期 Flow、Email 或 Excel Write。
4. 记录一次主智能体 HR Regression、一个准确 Catalog Lookup，以及一次取消的 Report Action。

## Connected Agents 与外部 A2A Protocol

| 方式 | 运行位置 | 设置方式 |
|---|---|---|
| **Copilot Studio Connected Agents** | 同一 Copilot Studio Environment 与 Harness 的 Agents，并按需 Share 给 Owner/Users | Publish Specialist、允许其他 Agents 连接，再从主智能体的 Agents 页添加；每个 Connection 都清除 **Pass conversation history to this agent**，并用不重叠的本地 Description 控制 Routing。 |
| **External A2A protocol** | 跨平台或网络边界、可独立寻址的 Agents | 需要 Protocol Endpoints/Agent Cards、Interop、Authentication、Network Policy、Lifecycle 和 Security controls，不在本实验创建。 |

本实验使用 **Connected Agents**，不注册或暴露 External A2A endpoint。

## 最终清理 - 仅在 Lab 05

完成五个 Scenarios 与 Teams Checks 后，只有讲师要求重置环境时才执行：

1. 记录主智能体 Connections、两个 Specialists、两个 Flows、Dataverse Table、OneDrive Workbook 与主智能体的准确 Resource IDs。
2. 先从主智能体移除两个 Connected-agent references。
3. 按 ID 仅删除准确且已核实的 Specialist、Flow、Table/Import、Workbook copy 与主智能体。不得按 Display name、Prefix、Wildcard、共享 Team/Channel、共享 Connection 或共享 Solution 删除。
4. 只有讲师指定准确 Installation 时，才移除此实验的 Test Teams messages 或 App installation。

前四个 Standard 实验不执行清理；五个实验的完整系统保留到此次最终可选 Reset。
