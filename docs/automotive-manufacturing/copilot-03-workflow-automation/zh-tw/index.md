---
layout: default
title: Copilot 03 - EV Launch Operations Assistant Containment Workflow（繁體中文）
lang: zh-Hant
---

# Copilot 03 - EV Launch Operations Assistant — Containment Alert Workflow（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

在同一個 **`EV Launch Operations Assistant`** 加入 **`Send Launch Gate Containment Alert`**。學員先記錄一個 Trainer-approved Destination、選一條 Delivery Path，再用 Exact-match Allowlist、Explicit Confirmation 驗證 `Sent`、`Rejected` 或 `Failed`。

- **Official lab：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **Workflow／Tool：**`Send Launch Gate Containment Alert`
- **預估時間：**65–85 分鐘

## 開始前

- Copilot Studio、Workflow、Connection、Preview、Outlook 與 Teams 都使用你被指派的學員帳號。
- 使用與 Labs 01–02 相同 Environment／**Lab Exercises** Solution。
- 向 Trainer 取得**一個精確的 Approved Destination**。原樣記錄它的拼字、空白、標點與大小寫，命名為 `ApprovedDestination`。
- 只能選擇**一條** Delivery Path：
  - **Outlook mailbox：**記錄完整核准 Mailbox Literal，Connector 只指向該 Mailbox。
  - **Teams Team/Channel：**記錄精確的 `Team / Channel` Literal，並另行確認 Connector 要選的實際 Team 與 Channel。
- 不使用 Conversation Memory、Specialist Contact 或相似名稱。Workflow 只檢查一個 Literal，也只使用一個固定 Connector Target。
- 只有 Trainer 明確核准該 Mailbox 時，才可把 `automotive-ops@tailwindtraders.com` 當成 Optional Sample；它不是 Lab 的通用 Destination。
- `vehicle-quality@tailwindtraders.com`、`hv-safety@tailwindtraders.com` 僅供 Escalation Contact，不是此 Workflow 的 Send Target。
- 確認你可建立／Publish Workflow，且可使用所選路徑的 Connector。

## 從 Lab 02 繼續

- [ ] `EV Launch Operations Assistant` 仍有 HR、ILO、Policy 與三份 Operating Knowledge。
- [ ] Dataverse 恰好 1,500 rows，尾列 `FIX-1500`。
- [ ] 唯一 Inventory Tool 是 `Get plant tooling inventory`。
- [ ] 兩個 Slices 與 Missing-code Zero-call 都通過。
- [ ] `tooling-recommendation` Skill 仍已上傳。

### 五步 Catch-up

1. 重開同一 Main agent。
2. 還原 HR／ILO 與 Lab 02 四份 Operating Files。
3. 還原 1,500-row Table、唯一 `Get plant tooling inventory`。
4. 還原 `TW-A3-BAT-01` Conversion Rule 與 Packaged Skill。
5. 通過一個 HR 與 `FIX-0007` Regression。

## 練習 1 - 附加累積 Alert Instructions

在 **Build** > **Instructions** 後方加入：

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

Workflow 連接後，在 **Instructions** 保留精確的純文字 Tool 名稱 `Send Launch Gate Containment Alert`。若 `/` Picker 可用，可替換為實際 **`/Send Launch Gate Containment Alert`** Reference；若不可用，保留精確的純文字名稱。選取 **Save**。

## 練習 2 - 建立 One-destination Allowlisted Workflow

1. 從左側導覽列選取 **Workflows** > **New workflow**。選取 **Start** Trigger，設為 **When an agent calls the workflow**。Workflow 名稱固定為 `Send Launch Gate Containment Alert`。
2. 保留 `Respond to the agent`，加入 Trigger Inputs：

   | Input | Type | Required description |
   |---|---|---|
   | `Destination` | Text | 使用者提供的 Exact Literal；不推測、不修正 |
   | `Subject` | Text | 短 Launch-gate Alert Subject |
   | `PlantStationCode` | Text | 60 個 Exact Station Codes 之一 |
   | `VehicleProgram` | Text | Vehicle Program／build |
   | `ContainmentSummary` | Text | Current issue、status 與 Review request |
   | `NextCheckpoint` | Text | 使用者提供的 Date／time |
   | `UserConfirmed` | Boolean | 使用者看過最終 Inputs 後才為 true |

3. Trigger 後加入兩個 **Compose**：
   - `ApprovedDestination` = 你記錄的那一個 Exact Literal
   - `RequestedDestination` = Trigger Dynamic content `Destination`
4. 加入 Condition `Destination is exactly allowlisted`：

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   與 Boolean `true` 比對。這個 Array 只含一項；大小寫改變、前後空白、附加文字、第二 Recipient 或 Specialist Contact 都會 Fail。
5. 加入第二個 Condition `Required fields and confirmation valid`：
   - 所有 Text Inputs 非空；
   - `PlantStationCode` 符合精確 60-station Contract；
   - `UserConfirmed = true`。

   Exact pattern：

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

6. 任一 `No` Branch 都不加入 Delivery Connector：

   | Path | `Status` | `Confirmation` |
   |---|---|---|
   | Destination 不完全符合 | `Rejected` | `Destination is not exactly approved. No alert was sent.` |
   | Required field／Confirmation 缺少 | `Rejected` | `A required value or explicit confirmation was missing. No alert was sent.` |

7. 驗證後的 `Yes` Path 只加入你一開始選擇的 Connector：

   | Selected path | Fixed connector target | Message mapping |
   |---|---|---|
   | Outlook mailbox | **Office 365 Outlook** > **Send an email (V2)**；**To** = 記錄的 Exact Mailbox | Subject = `Subject`；Body 含 `PlantStationCode`、`VehicleProgram`、`ContainmentSummary`、`NextCheckpoint` |
   | Teams Team/Channel | **Microsoft Teams** > **Post message in a chat or channel**；選取對應記錄 Literal 的 Exact Team／Channel | Message 含 `Subject`、`PlantStationCode`、`VehicleProgram`、`ContainmentSummary`、`NextCheckpoint` |

   不可同時加入兩個 Delivery Actions。Connector Target 不綁 Dynamic `Destination`；Dynamic Literal 只供檢查，實際 Mailbox 或 Team/Channel 保持固定。
8. Response 僅用 `Status`（Text）與 `Confirmation`（Text）：

   | Connector Path | `Status` | `Confirmation` |
   |---|---|---|
   | Selected Connector succeeded | `Sent` | `The approved destination accepted the alert.` |
   | Selected Connector failed／timeout／skipped | `Failed` | `Delivery was not confirmed. Check the flow run before retrying.` |

9. 使用 Sibling **Run after** Branch 處理 Failure、Timeout、Skipped；**Asynchronous response = Off**。
10. **Save** > **Publish**。

## 練習 3 - 連成 Confirmed Tool

1. Main agent > **Build** > **Tools** > **Add a tool** > **Workflows**。
2. 加入 `Send Launch Gate Containment Alert`。
3. 設定：
   - Name：`Send Launch Gate Containment Alert`
   - Description：`Sends a reviewed launch-gate alert to the single trainer-approved destination only after all required fields and explicit confirmation.`
   - 除 `UserConfirmed` 之外 Inputs：**Fill with AI**
   - `UserConfirmed`：綁 Agent 的 Confirmation State，不可預設 `true`
   - **Permissions：** **Ask for approval**
4. Main agent 必須先顯示完整 Inputs 與使用者提供的精確 `Destination`，才顯示 Tool Confirmation。
5. 選取 **Save**。若 `/` Picker 可用，可插入 Tool Reference；若不可用，在 **Instructions** 保留精確的純文字名稱 `Send Launch Gate Containment Alert`。

## 練習 4 - 驗證四條 Path

每條 Path 使用新的 **Preview** Session。在 **Preview** > **Debug mode** 閱讀 **activity trace**，並另外檢查 Workflow Run。

### Path 1 - Success 與 Destination Collection

1. 先送出完整 Alert，但刻意**不含** `Destination`：

   ```text
   Send this completed Launch Gate alert.
   Subject: EV-X1 PPAP review
   PlantStationCode: TW-A3-BAT-01
   VehicleProgram: EV-X1 Rev B
   ContainmentSummary: Torque traceability evidence is missing from the current handoff.
   NextCheckpoint: 2027-03-19 14:00 local time.
   ```

2. Agent 詢問 Missing Destination 後，在 Preview 回覆欄直接輸入上方記錄的精確 Approved
   Destination，不要使用 Specialist Contact。

3. 核對完整 Preview；只在顯示的 Destination 精確相符時回答 `Yes`。
4. 預期：
   - 一次 Workflow Run；
   - Selected Connector 只送到固定 Approved Outlook Mailbox 或 Teams Team/Channel；
   - `Status = Sent`；
   - 實際 Mailbox／Channel 可看到 Alert。

### Path 2 - Missing Information

> `Send a launch-gate containment alert for a pending review.`

預期：一次追問一項 Missing Value；包含 Exact Destination 在內的所有資料完成且確認前，沒有 Workflow Run。

### Path 3 - Cancellation

完成 Path 1 的 Multi-turn Request；Tool Confirmation 回答：

> `No, cancel it.`

預期：沒有 Workflow Run，也沒有 Message。

### Path 4 - Case-variant Rejection 與 Controlled Failure

1. 在 Workflow Test Panel 保留全部 Valid Inputs，把 `Destination` 改成記錄 Literal 的一個字母大小寫變體。預期 `Rejected`、走 No Branch、沒有 Delivery Connector Action。若 Literal 沒有可變大小寫字母，再改一個其他 Exact Invalid Literal。此 Lab 不允許把 Specialist Contact 當 Send Target。
2. 使用 Exact Recorded Destination 與 Trainer 核准的 Isolated failing connection，測試所選 Outlook／Teams Path。預期 Condition 通過、回傳 `Failed`、Delivery 未確認。
3. 還原 Connection、Republish，重跑 Path 1。

## 結果檢查

| Check | Pass condition |
|---|---|
| One destination | `ApprovedDestination` 只有一個 Literal；Selected Connector 只有一個固定 Target |
| Destination control | Exact Array Membership 拒絕 Case Variant；Target 不由 AI 填入 |
| Collection | 完整 Alert 缺 `Destination` 時先詢問，不執行 Workflow |
| Confirmation | `No` 或 Missing Field 不執行 Delivery Connector |
| Status | 原樣回報 `Sent`、`Rejected`、`Failed` |
| Existing capabilities | HR、Policy、Inventory、Skill 仍通過 |

## Carry-forward Check

- [ ] 保留同一 `EV Launch Operations Assistant`。
- [ ] `Send Launch Gate Containment Alert` 保持 Published、Connected。
- [ ] 僅保留一個 Recorded Approved Destination、一個 Allowlist Item、一條 Fixed Connector Path。
- [ ] Specialist Contacts 不在 Send Target。
- [ ] Allowlist、Confirmation Gate、四條 Path 保留。
- [ ] Inventory Tool、Skill、1,500-row Table 與既有 Sources 不變。
- [ ] 此 Lab 結束不 Cleanup。

Lab 04 會 Evaluate 並只修復一條暫時 Inventory Instruction Defect。
