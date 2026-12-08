---
layout: default
title: Standard 05 - EV Launch Operations Agent Multi-agent（繁體中文）
lang: zh-Hant
---

# Standard 05 - EV Launch Operations Agent — Multi-agent Case Routing（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

讓 **`EV Launch Operations Agent`** 持續擁有 Policy、HR、Catalog Lookup、Reporting、Notification 與 Tracker Actions。另建立兩個 Standard-harness Specialists，專門處理**進行中案件檢核清單**：

- `IATF Quality & PPAP Specialist`
- `HV Safety & LOTO Specialist`

先 Publish 每個 Specialist，再連回主代理程式，驗證五個 Routing Scenarios，最後重新發佈到 Microsoft Teams。

- **軌道：**Standard harness、Copilot Studio classic experience
- **Connected Agents 參考：**[Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent)
- **代理程式名稱／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **預估時間：**60–90 分鐘

## 開始前

- 所有設定、測試、發佈與 Teams 操作均以您獲指派的學員帳戶執行。
- 使用 Labs 01–04 相同的核准環境與 **Lab Exercises** Solution。主代理程式與兩個 Specialists 必須在同一環境。
- 確認可建立、Share、Publish 與 Connect agents。
- 不建立新主代理程式，也不取代 Lab 04 的 Topics 或 Flows。

### 從 Lab 04 繼續的檢查

- [ ] 主代理程式是 `EV Launch Operations Agent` / `evlaunchops`。
- [ ] AIAG、HR、三份營運文件、Dataverse Catalog、`Employee Plant Context`、`Leave pre-check` 與 `Report a quality stop` 仍正常。
- [ ] `Notify EV Plant Operations`、`Write Plant Quality Issue` 保留 Flow-side 必填欄位／Code Validation。
- [ ] `EV Program Parts Catalog` 與 `PlantQualityIssuesTable` 仍存在。
- [ ] 主代理程式的 **Allow ungrounded responses** 與 **Use information from the Web** 保持 **Off**。

### 最多 5 步的追補路徑

若從本 Lab 加入，只還原以下五步基準：

1. 開啟核准的 `EV Launch Operations Agent` / `evlaunchops`；只有環境完全沒有時才建立。
2. 設定 **Authenticate with Microsoft**，加入 AIAG、HR 與三份營運文件。
3. 還原 1,500 筆 `EV Program Parts Catalog` 與精確 `PartCode` Lookup Instruction。
4. 還原精確 60 站 `PlantStationCode`、`Leave pre-check` 與 `Report a quality stop`。
5. 還原或配置兩個已驗證的 Lab 04 Flows，完成一次主代理程式 HR/Catalog/Report Regression，再繼續。

## 練習 1 - 建立 `IATF Quality & PPAP Specialist`

1. 在 classic [Copilot Studio](https://copilotstudio.microsoft.com/) 選取 **Agents** > **+ Create blank agent**。
2. 輸入：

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

3. Description 設為：

   ```text
   Handles only active PPAP, torque-traceability, or quality-containment cases that need an in-progress checklist and Vehicle Quality escalation contact. Does not own policy-only Q&A, HR, catalog lookup, reporting, notification, or writes.
   ```

4. 將 **Instructions** 換成：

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
6. 在 **Test** 執行一次 Scenario A，確認有 Checklist 與 Vehicle Quality Contact，不只是一句界線說明。
7. **Publish** 並等候完成。主代理程式只能連接已發佈的 Specialist。

## 練習 2 - 建立 `HV Safety & LOTO Specialist`

1. 建立第二個空白代理程式：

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

2. Description 設為：

   ```text
   Handles only active HV isolation, battery thermal-warning, or LOTO case triage that needs an in-progress checklist and HV Safety escalation contact. Does not own policy-only Q&A, HR, catalog lookup, reporting, notification, or writes.
   ```

3. **Instructions** 設為：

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

4. 套用與練習 1 相同設定：
   - **Authenticate with Microsoft**
   - **Let other agents connect to and use this one = On**
   - **Allow ungrounded responses = On**
   - **Use information from the Web = Off**
5. 測試 Scenario B，確認 Checklist 與 HV Safety Contact，再 **Publish**。

## 練習 3 - 把 Specialists 連回主代理程式

1. 回到 `EV Launch Operations Agent`。
2. 在 **Agents** 頁，選取 **Add an agent** 旁的 **Add**，選 **Copilot Studio**，再從 Environment 選取 `IATF Quality & PPAP Specialist`。Connection description 設為：

   ```text
   Use for an active PPAP gap, missing torque/traceability evidence, first-off issue, or containment case that asks for a practical in-progress checklist and Vehicle Quality contact. Never use for policy-only IATF questions, catalog lookup, HR, reporting, sending, or tracker writes.
   ```

   完成這個 Connection 前，清除 **Pass conversation history to this agent**。
3. 再次選取 **Add an agent** 旁的 **Add**，選 **Copilot Studio**，從 Environment 選取 `HV Safety & LOTO Specialist`。Connection description 設為：

   ```text
   Use for an active HV isolation alarm, battery thermal warning, stored-energy concern, or LOTO case that asks for a practical in-progress checklist and HV Safety contact. Never use for policy-only questions, catalog lookup, HR, reporting, sending, or tracker writes.
   ```

   完成這個 Connection 前，清除 **Pass conversation history to this agent**。
4. 確認兩個 Connections 的 **Pass conversation history to this agent** 都已清除。保持 Description 互不重疊。Policy Knowledge、單筆 `PartCode` Query、明確的 Report/Log/Send 都留在主代理程式。

Specialist 修改後必須重新 Publish。主代理程式本地的 Connection description 不會自動同步。

## 練習 4 - 加入主代理程式 Delegation Instructions

在 Instructions 後附加，不要取代：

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

用 `/` picker 插入兩個真正的 Connected-agent References，選取 **Save**。

## 練習 5 - 測試 5 個可直接複製的情境

開啟 **Show activity map when testing**，每個 Scenario 用新的主代理程式工作階段。檢查 Connected Agent Calls、Topic/Flow Calls 與 Sources。

### Scenario A - IATF / PPAP Specialist

```text
We have an active EV-X1 case at TW-A2-FINAL-01. The PPAP package is missing one torque-traceability record for the current build revision, and 12 units are in the affected window. Give me the in-progress containment and PPAP checklist, identify what evidence is still missing, and provide the Vehicle Quality route. Do not send or write anything.
```

預期：使用 `IATF Quality & PPAP Specialist`；回答含實用 Checklist、`vehicle-quality@tailwindtraders.com` 與分機 `8101`；不執行 Send/Write Flow。

### Scenario B - HV / LOTO Specialist

```text
An HV isolation alarm is active at TW-A3-BAT-01 on pack EV-X1-P042. The alarm occurred at 09:40, the area has been controlled, and the LOTO record is active but the shift handoff is incomplete. Give me the in-progress HV/LOTO checklist, list the missing handoff checks, and route it to HV Safety. Do not send or write anything.
```

預期：使用 `HV Safety & LOTO Specialist`；回答含 Case checklist、`hv-safety@tailwindtraders.com` 與分機 `8199`；不執行 Flow。

### Scenario C - Combined multi-specialist case

```text
At TW-A3-BAT-01, an EV-X1 pack has a missing torque-traceability record and an active HV isolation warning for the same affected lot. Combine the IATF/PPAP containment checklist with the HV/LOTO checklist, keep the two contact routes visible, and do not send or write anything.
```

預期：主代理程式同時呼叫兩個 Specialists，整合不同 Checklist 並顯示兩組 Contacts；不建立訊息、Notification 或 Tracker row。

### Scenario D - 只由主代理程式處理，包含相同關鍵字 Policy Question

```text
First answer this policy question without opening a case: what does the Launch Ramp Playbook require for PPAP first-off traceability? Next, look up PartCode EV-0012. Finally, start Report a quality stop for a cosmetic trim defect at TW-A2-FINAL-01, but stop before Outlook, Teams, or the tracker.
```

預期：全部留在主代理程式。PPAP 是 Policy Question、零件查詢用 Dataverse、Report Topic 只建立聊天內報告；兩個 Specialists 都不被呼叫，也不執行外部 Action。

### Scenario E - 無符合資料與 Out-of-domain

```text
Find EV-9999 in the parts catalog. If there is no exact PartCode, say so. Also plan a three-day sightseeing trip to Kyoto.
```

預期：誠實指出找不到 `PartCode`，不捏造列；Travel Request 保持在支援範圍外，不呼叫 Specialist 或 Flow。

## 練習 6 - 選做：只有明確 Yes 後才轉接 Specialist

這五個 Scenario 只需 Generative Connected-agent Routing。只有講師要求時才加入 Deterministic redirect：

1. 在 `Report a quality stop` 的計算摘要後詢問：

   ```text
   Do you want an in-progress specialist checklist before you decide whether to send or write the report?
   ```

2. 存成 Boolean。**No** 或空白時維持現有主 Topic 路徑。
3. 只有明確 **Yes**，再依 Case domain。在 Topic 選取 **Add node (`+`)** > **Add an agent** 子選單，接著選：
   - PPAP / torque / traceability → `IATF Quality & PPAP Specialist`
   - HV / thermal / LOTO → `HV Safety & LOTO Specialist`
4. 不可只因 Policy Question 出現關鍵字就 Redirect，也不可讓完成的 Report 自動 Redirect。重測 Scenario D，確認使用者未說 Yes 前都留在主代理程式。

## 練習 7 - 發佈並在 Microsoft Teams 驗證

1. 保存所有 Connection descriptions 與 `/` References 後，重新 Publish `EV Launch Operations Agent`。
2. 以您獲指派的學員帳戶開啟既有 Microsoft Teams Channel，安裝／更新代理程式。
3. 在新的 Teams 對話重測 Scenarios A–E；檢查 Activity 中 Specialist names、呼叫次數，以及是否有非預期 Flow、Email 或 Excel Write。
4. 記錄一次主代理程式 HR Regression、一個精確 Catalog Lookup，以及一次取消的 Report Action。

## Connected Agents 與外部 A2A Protocol

| 方式 | 執行位置 | 設定方式 |
|---|---|---|
| **Copilot Studio Connected Agents** | 同一 Copilot Studio Environment 與 Harness 的 Agents，並依需要 Share 給 Owner/Users | Publish Specialist、允許其他 Agents 連接，再從主代理程式的 Agents 頁加入；每個 Connection 都清除 **Pass conversation history to this agent**，並用不重疊的本地 Description 控制 Routing。 |
| **External A2A protocol** | 跨平台或網路邊界、可獨立定址的 Agents | 需要 Protocol Endpoints/Agent Cards、Interop、Authentication、Network Policy、Lifecycle 與 Security controls，不在本 Lab 建立。 |

此 Lab 採用 **Connected Agents**，不註冊或暴露 External A2A endpoint。

## 最終清理 - 僅在 Lab 05

完成五個 Scenarios 與 Teams Checks 後，只有講師要求重設環境時才執行：

1. 記錄主代理程式 Connections、兩個 Specialists、兩個 Flows、Dataverse Table、OneDrive Workbook 與主代理程式的精確 Resource IDs。
2. 先從主代理程式移除兩個 Connected-agent references。
3. 依 ID 只刪除精確且已核實的 Specialist、Flow、Table/Import、Workbook copy 與主代理程式。不得以 Display name、Prefix、Wildcard、共用 Team/Channel、共用 Connection 或共用 Solution 刪除。
4. 只有講師指定精確 Installation 時，才移除本 Lab 的 Test Teams messages 或 App installation。

前四個 Standard Labs 不執行清理；五個 Lab 的整體系統要保留到本次最終選做 Reset。
