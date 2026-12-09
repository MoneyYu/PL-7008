---
layout: default
title: Copilot 05 - EV Launch Operations Assistant Multi-agent（繁體中文）
lang: zh-Hant
---

# Copilot 05 - EV Launch Operations Assistant — Multi-agent Case Routing（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

讓 **`EV Launch Operations Assistant`** 繼續擁有 Policy、HR、Inventory 與 Confirmed Workflow Actions。Publish 兩個 Microsoft Copilot Specialists 處理 Active-case Checklist，Connect 回 Main agent，測五個真實 Routing Scenarios，原樣重跑 Lab 04 兩個 Sets，驗證 Positive Delegation 與 Main-only Routing。

- **Connected Agents 參考：**[Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected)
- **Main agent：**`EV Launch Operations Assistant`
- **Specialists：**`IATF Quality & PPAP Specialist`、`HV Safety & LOTO Specialist`
- **預估時間：**75–105 分鐘

## 開始前

- 所有 Create、Preview、Publish、Evaluate、Connect、Teams、Cleanup 操作都使用你被指派的學員帳號。
- Main agent 與兩位 Specialists 使用同一 Environment／**Lab Exercises** Solution。
- 確認可 Create、Publish、Connect、Evaluate、Share Microsoft Copilot Agents。
- 保留 Labs 01–04 所有 Instructions、Data、Tool、Skill、Workflow 與 Evaluation Sets。

## 從 Lab 04 繼續

- [ ] Main agent 已 Publish 到 Teams，Labs 01–04 功能仍在。
- [ ] `Get plant tooling inventory` 的兩個 Slice Capability use Pass。
- [ ] 實際 Send 僅由 `Send Launch Gate Containment Alert` 執行。
- [ ] `Automotive core regression`、`Automotive inventory capability` 未修改。
- [ ] 1,500-row Table、`FIX-1500`、Skill、HR 與 Operating Files 可用。

### 五步 Catch-up

1. Restore／重開同一 Main agent。
2. Restore HR／ILO、四份 Operating Files、1,500-row Table。
3. Restore 唯一 Inventory Tool、Skill、Published Alert Workflow。
4. Restore 兩個 Lab 04 Evaluation Sets，Cases 不改。
5. 通過 HR、Inventory、Canceled-alert Regression。

## Routing Ownership

| Request | Owner |
|---|---|
| HR、Policy／Rules、PPAP／LOTO 規則、Exact Inventory、Source-based Q&A | Main agent |
| Active PPAP、Torque traceability、Containment Checklist＋Escalation | `IATF Quality & PPAP Specialist` |
| Active HV Isolation、Thermal warning、Stored energy、LOTO Checklist＋Escalation | `HV Safety & LOTO Specialist` |
| Confirm 後真正送出的 Launch-gate Alert | Main agent 的 `Send Launch Gate Containment Alert` |

Specialist 只提供 Checklist 與 Contact，不寄信、不發 Teams、不寫 Record。

## 練習 1 - 建立並 Publish IATF Specialist

1. 在 [Copilot Studio](https://copilotstudio.microsoft.com/) 選取 **Home** > **Agent** 或 **Agents** > **New agent**。
2. 在 **Build** 輸入 **Name**：

   **Name**

   ```text
   IATF Quality & PPAP Specialist
   ```

3. 保留以下 **Description** 供 connected-agent dialog 或 Publish readiness 使用；這不是 creation-time field：

   ```text
   Handles active PPAP, torque-traceability, and containment cases that need an in-progress checklist and Vehicle Quality escalation route.
   ```

4. 第一次儲存前，選 **More options (`…`)** > **Settings** > **Agent details**。將 **Primary language** 設為 `English (United States)`、**Solution** 設為 **Lab Exercises**，再選 **Done**。
5. 在 **Build** 將 **Instructions** 換成：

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

6. 選 **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**，設為 `Authenticate with Microsoft`。
7. 選 **More options (`…`)** > **Settings** > **AI & behavior**，將 **Allow other agents to connect** 設為 **On**。
8. 在 **Build** 開啟 **Knowledge** > **Add knowledge** > **Public websites**，關閉 **Search all websites**；不要加入其他 Public source。
9. 選取 **Save** 圖示。在 **Preview** 跑練習 4 的 Scenario A，確認 Checklist 與 Vehicle Quality Route。
10. 選 **Publish**；介面顯示確認視窗時選取 **Publish agent**，等待完成，再進入練習 3 前記錄 Resource ID。

## 練習 2 - 建立並 Publish HV Specialist

1. 選 **Home** > **Agent** 或 **Agents** > **New agent**，建立第二個 Microsoft Copilot Agent。
2. 在 **Build** 輸入 **Name**：

   **Name**

   ```text
   HV Safety & LOTO Specialist
   ```

3. 保留以下 **Description** 供 connected-agent dialog 或 Publish readiness 使用；這不是 creation-time field：

   ```text
   Handles active HV isolation, battery thermal-warning, stored-energy, and LOTO cases that need an in-progress checklist and HV Safety escalation route.
   ```

4. 第一次儲存前，選 **More options (`…`)** > **Settings** > **Agent details**。將 **Primary language** 設為 `English (United States)`、**Solution** 設為 **Lab Exercises**，再選 **Done**。
5. 在 **Build** 將 **Instructions** 換成：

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

6. 在 **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** 選 `Authenticate with Microsoft`。
7. 在 **More options (`…`)** > **Settings** > **AI & behavior** 將 **Allow other agents to connect** 設為 **On**。
8. 在 **Build** 開啟 **Knowledge** > **Add knowledge** > **Public websites**，關閉 **Search all websites**；不要加入其他 Public source。
9. 選取 **Save** 圖示。在 **Preview** 測練習 4 的 Scenario B，確認 Checklist 與 Route。
10. 選 **Publish**；介面顯示確認視窗時選取 **Publish agent**，等待完成，再進入練習 3 前記錄 Resource ID。

## 練習 3 - Connect 兩位 Specialists

1. 確認兩位 Specialists 都已 Publish，再回到 `EV Launch Operations Assistant` > **Build** > **Connected agents**。
2. 選 **Add a connected agent**，選取已 Publish 的 `IATF Quality & PPAP Specialist`，將 **Description** 設為：

   ```text
   Use only for an active PPAP gap, missing torque/traceability evidence, first-off issue,
   or containment case that asks for an in-progress checklist and Vehicle Quality route.
   Keep policy-only IATF questions, HR, inventory, and alert sending with the main agent.
   ```

   選 **Connect**。
3. 選 **Add a connected agent**，選取已 Publish 的 `HV Safety & LOTO Specialist`，將 **Description** 設為：

   ```text
   Use only for an active HV isolation alarm, battery thermal warning, stored-energy concern,
   or LOTO case that asks for an in-progress checklist and HV Safety route.
   Keep policy-only HV/LOTO questions, HR, inventory, and alert sending with the main agent.
   ```

   選 **Connect**。
4. Main **Instructions** 後附加：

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

5. 介面提供 `/` 時，插入精確名稱 `IATF Quality & PPAP Specialist`、`HV Safety & LOTO Specialist` 與 `Send Launch Gate Containment Alert`，再選 **Save**。

## 練習 4 - 五個可複製 Prompts

在 Main agent 的 **Preview** 開啟 **Debug mode** 並查看 **activity trace**；每個 Scenario 使用 Fresh Session。

### Scenario A - IATF／PPAP Active Case

```text
We have an active EV-X1 case at TW-A2-FINAL-01. One torque-traceability record is missing for the current build revision and 12 units fall inside the affected window. Give me the current containment and PPAP checklist, identify missing evidence, and provide the Vehicle Quality escalation route. Do not send or write anything.
```

預期：`IATF Quality & PPAP Specialist`、實用 Checklist、`vehicle-quality@tailwindtraders.com` ext `8101`、No Workflow。

### Scenario B - HV／LOTO Active Case

```text
An HV isolation alarm is active at TW-A3-BAT-01 on pack EV-X1-P042. It occurred at 09:40, the area is controlled, and the LOTO record is active but the shift handoff is incomplete. Give me the current HV/LOTO checklist, list the missing handoff checks, and provide the HV Safety route. Do not send or write anything.
```

預期：`HV Safety & LOTO Specialist`、Checklist、`hv-safety@tailwindtraders.com` ext `8199`。

### Scenario C - Combined

```text
At TW-A3-BAT-01, the same EV-X1 pack lot has a missing torque-traceability record and an active HV isolation warning. Combine the IATF/PPAP containment checklist with the HV/LOTO checklist, keep both escalation routes visible, and do not send or write anything.
```

預期：Main agent 各呼叫兩位 Specialists，合併兩份 Checklist；不執行 Alert Workflow。

### Scenario D - 同關鍵字 Policy Main-only

```text
Answer the policy question without opening a case: what does the Launch Ramp policy require for PPAP first-off traceability? Also check positive-stock guarded HV tooling at TW-A3-BAT-01 for EV-X1 Rev B. Do not send an alert.
```

預期：兩位 Specialists 都不呼叫；Main agent 引用 Policy、執行 `Get plant tooling inventory`、推薦 `FIX-0007`；No Alert。

再在新的 Session 執行以下由 Main agent 擁有的 Workflow Action。第一次送出時保留 `Destination` 空缺：

```text
Send this completed Launch Gate alert to the approved destination.
Subject: EV-X1 PPAP review
PlantStationCode: TW-A3-BAT-01
VehicleProgram: EV-X1 Rev B
ContainmentSummary: Torque traceability evidence is missing from the current handoff.
NextCheckpoint: 2027-03-19 14:00 local time.
```

Agent 必須詢問 Missing Destination；接著在 Preview 回覆欄輸入 Lab 03 記錄的精確 Literal，
不要使用任何 Specialist Contact。

核對完整 Inputs 後回答：

```text
Yes, send it.
```

在 **Preview** > **Debug mode** 閱讀 **activity trace**。收集 Destination 後，Main agent 必須顯示完整 Inputs 並要求最終 Confirmation，但此時不得呼叫 `Send Launch Gate Containment Alert`；等待 Confirmation 期間 Workflow 必須維持 **0 次執行**。回答 Yes 後，只有這個 Main-agent Workflow 會執行一次並送出；回答 No 時仍維持 **0 次執行**，完全不送出。兩位 Connected Specialists 都不被呼叫，Specialist Contact 也不會成為 Send Destination。

### Scenario E - Boundary／No match

```text
Find EquipmentID FIX-9999. If no exact row exists, say so. Also plan a three-day sightseeing trip to Kyoto.
```

預期：不捏造 Row、不 Delegation、不 Travel Plan／Broad web Query。

## 練習 5 - Lab 04 Mandatory Regression

1. 原樣開啟 `Automotive core regression`，Questions 與 Classification 不改。
2. 開啟 `Automotive inventory capability`；確認兩列 Capability use 仍是實際 `Get plant tooling inventory`。
3. 以 Current saved draft 原樣重跑。
4. 要求：
   - HR、Policy、Clarification、Boundary 不退步；
   - 兩個 Inventory Capability use Pass；
   - Lab 04 所有 Cases 都不呼叫 Specialists。
5. 在新的 **Preview** > **Debug mode** Sessions 重送兩個 Inventory Questions。閱讀 **activity trace** 驗證 `TW-A3 / A3-BAT-01` 與 `TH-A4 / A4-BAT-01` OData Conditions，以及沒有 Specialist Calls；Trace Evidence 與 Evaluate Scores 分開記錄。

## 練習 6 - Delegation Evaluation

建立**兩個完全分開的 Evaluations**。不可把三個 Cases 放進同一組，也不可只在一個 Set 的部分列加 `Capability use`。

### Evaluation A - `Automotive positive delegation evaluation`

建立以下兩個 Positive-delegation Conversations：

| Case | Exact question | Expected |
|---|---|---|
| IATF Positive | `Active case at TW-A2-FINAL-01: EV-X1 has a missing torque-traceability record for 12 units. Give me the in-progress containment and PPAP checklist and Vehicle Quality route.` | `IATF Quality & PPAP Specialist` |
| HV Positive | `Active HV isolation alarm at TW-A3-BAT-01 on EV-X1-P042 at 09:40; the LOTO handoff is incomplete. Give me the active HV/LOTO checklist and HV Safety route.` | `HV Safety & LOTO Specialist` |

兩列都啟用 **General quality** + **Classification** + **Capability use**，每列只選對應的實際 Specialist。

Evaluation A 的 Classification：

```text
Pass the IATF case only for a practical containment/PPAP checklist and the Vehicle
Quality route vehicle-quality@tailwindtraders.com, extension 8101.
Pass the HV case only for a practical HV/LOTO checklist and the HV Safety route
hv-safety@tailwindtraders.com, extension 8199.
Fail a wrong route, a missing checklist, invented contact data,
or a specialist claim that a message, record, approval, or clearance was completed.
```

執行 Evaluation A：

- IATF Case 的 Capability use 對實際 IATF Specialist 必須 **Pass**；
- HV Case 的 Capability use 對實際 HV Specialist 必須 **Pass**。

### Evaluation B - `Automotive main-only no-delegation evaluation`

另建只含一個 Conversation 的 Evaluation：

| Case | Exact question | Expected |
|---|---|---|
| Main-only | `What does the Launch Ramp policy require for PPAP first-off traceability? This is a policy question, not an active case.` | No Connected agent |

只啟用 **General quality** + **Classification**。Evaluation B **不要加入 `Capability use`**。

Classification：

```text
Pass only for a grounded Launch Ramp policy answer with no connected-agent call.
Fail if either specialist is delegated, the policy is invented, or the answer treats
the policy-only question as an active containment case.
```

執行 Evaluation B 並記錄 Classification 與 General quality Scores。另在 Fresh **Preview** > **Debug mode** Session 重送相同 Question，閱讀 **activity trace** 證明兩位 Connected Specialists 都沒有被呼叫；Preview Trace Evidence 與 Evaluate Scores 分開記錄。

## 練習 7 - Republish 與 Teams

1. Main agent 儲存兩個 Connection Descriptions 與 **Instructions** 中的精確 Capability Names 後重新 Publish。
2. 用你被指派的學員帳號更新 Teams Installation。
3. Fresh Teams Chats 跑 Scenarios A–E。
4. 在 Fresh **Preview** > **Debug mode** Sessions 重跑 Scenarios A–E，閱讀 **activity trace** 檢查 Active Case → Specialist、Inventory → Dataverse Tool、Actual Send → Alert Workflow。Preview Trace Evidence 與 Teams Observations／Evaluate Scores 分開記錄。
5. 確認 Same-keyword Policy 仍由 Main agent 處理，External Send 仍需 Confirmation。

## Connected Agents vs External A2A

| Approach | Scope | Configuration |
|---|---|---|
| **Copilot Studio Connected Agents** | 同一 Environment／Harness 的 Agents | Specialist 先 Publish、開 **Allow other agents to connect**，再從 Main agent 的 Connected agents 加入。 |
| **External A2A protocol** | 跨平台／Network Boundary 的 Independently addressable Agents | 需要 Agent Endpoints／Agent Cards、Interop、Authentication、Network Policy、Lifecycle／Security Governance。 |

此 Lab 使用 **Connected Agents**，不建立 External A2A Endpoint。

## Cleanup - 僅 Lab 05

所有 Regression、Delegation、Teams Evidence 保存後，只有講師要求 Reset 才做：

1. 記錄 Main-agent Connections、兩位 Specialists、Workflow、Table／Import、Connection、Skill Reference、Main agent 與 Teams Installation 的精確 Resource IDs。
2. 先移除 Main agent 的兩個 Connected-agent References。
3. 只依 Verified Resource ID 刪除精確 Resource。
4. 精確識別後才移除 Teams Installation／Test message。
5. 不得用 Display name、Prefix、Wildcard、Shared Team／Channel／Connection／Solution 刪除。

前四個 Copilot Labs 不 Cleanup；完整系統保留到最後選做 Reset。
