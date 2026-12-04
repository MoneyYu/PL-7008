---
layout: default
title: Copilot 03 - Mega Sale Action Alert Agent（繁體中文）
lang: zh-Hant
---

# Copilot 03 - Mega Sale Action Alert Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

你會為 **Microsoft Copilot harness** agent 建立獨立 workflow。**Mega Sale Action Alert Agent** 先收集精確的核准目的地、主旨與處理訊息，顯示確認後才呼叫訓練通知 workflow。

- **官方 Lab：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **預估時間：**70–90 分鐘

本 Lab 必須驗證四條路徑：成功、缺少資訊、使用者取消、connector 或 workflow 失敗。

> [!IMPORTANT]
> 只使用自己的訓練信箱／channel 或核准的虛構測試目的地。workflow 必須拒絕其他目的地，也不得送到正式營運信箱或 channel。

## 開始前準備

| Done | 所需項目 |
|---|---|
| [ ] | Microsoft Copilot harness 與 Copilot Credits |
| [ ] | 建立並發佈 workflow 的權限 |
| [ ] | 一個訓練 Office 365 Outlook 信箱或一個核准 Teams channel |
| [ ] | 已記錄精確的核准測試目的地 |

請只選**一個**已授權且核准的 connection。Outlook 路徑要記錄完整的訓練信箱地址；Teams 路徑要記錄 `Team / Channel` 標籤，並在連接器中選取實際核准的 Team 與 Channel。把這個字串記為 **Approved Destination**，不要使用個人信箱或正式環境 channel。若 connector 被封鎖，仍完成 agent/tool 設定，並將 live connector 測試標為 **not run**；不得繞過租用戶政策。

## Exercise 1 - 建立 agent

1. 建立：

   ```text
   Name: Mega Sale Action Alert Agent
   Description: Sends a confirmed training alert for Tailwind Traders Mega Sale actions.
   ```

2. **Instructions**：

   ```text
   # Role
   You send Tailwind Traders Mega Sale action alerts through the configured training workflow.

   # Required behavior
   - Collect Destination, Subject, and Action Message. Destination is one exact approved
     training mailbox address or Team / Channel label.
   - Do not guess, infer, search for, normalize, combine, or reuse a destination.
   - Show every value, including the exact Destination, and wait for explicit confirmation.
   - If the user cancels, do not call the workflow.
   - Relay the actual Status and Confirmation. Never claim delivery on a rejected,
     failed, skipped, or missing result.

   # Boundaries
   - Use only the approved training destination.
   - Do not send personal data.
   ```

3. **Save changes**；新增建議提示：

   ```text
   Send an alert that the S012 sale display check is overdue.
   ```

4. 開新 Preview。

## Exercise 2 - 建立 workflow

1. **Workflows** > **New workflow**；Trigger 設為 **When an agent calls the workflow**。
2. 確認：

   ```text
   When an agent calls the workflow
   -> (notification action)
   -> Respond to the agent
   ```

3. Trigger inputs：

| Input | Type | Description |
|---|---|---|
| `Destination` | Text | One exact approved training mailbox address or `Team / Channel` label. Never guess, infer, normalize, or alter it. |
| `Subject` | Text | Short Mega Sale alert subject |
| `Action Message` | Text | Complete fictional action message |

4. 名稱：

   ```text
   Send Mega Sale Action Alert
   ```

5. **Save**。
6. 在 connector 前新增兩個 **Data Operations** > **Compose**：
   - `ApprovedDestination`：填入開課前記錄的單一固定字串，不可有多餘空白。
   - `RequestedDestination`：從 trigger 的 **Dynamic content** 選取實際 `Destination` token；不要猜 JSON key。
7. 新增 **Control** > **Condition**。第一欄選 **Expression**，使用這個區分大小寫、單一 allowlist 的 exact-match：

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   把運算式與布林值 `true` 比較。這是完全相等的單一字串檢查，不是 substring、wildcard、正規化或多收件人比對。如果 designer 指派不同的 action 名稱，請在運算式編輯器確認後使用實際名稱。
8. 在 **No** 分支只加入 **Respond to the agent**：

   | Output | Type | Value |
   |---|---|---|
   | `Status` | Text | `Rejected` |
   | `Confirmation` | Text | `Destination is not the fixed approved training destination. No notification was sent.` |

   此分支不得加入 Outlook 或 Teams action。
9. 在 **Yes** 分支只加入本 Lab 選定的 connector。Outlook 選 **Send an email (V2)**：

   | Action input | Value |
   |---|---|
   | To | 直接輸入固定的核准訓練信箱；不要使用 `Destination` |
   | Subject | `Subject` |
   | Body | `Action Message` |

   Cc/Bcc 保持空白。Teams 選 **Post message in a chat or channel**，並選取固定的核准 **Team** 與 **Channel**；訊息使用 `Subject` 和 `Action Message`。已驗證的 `Destination` 標籤不得改變 connector 目標。
10. 在訊息中加入：

   ```text
   Fictional training alert. This notification does not authorize a store or operations action.
   ```

11. 每個 **Respond to the agent** 都設定相同的輸出名稱與型別：

| Path | `Status` (Text) | `Confirmation` (Text) |
|---|---|---|
| Connector 成功 | `Sent` | `The training connector accepted the alert for the fixed approved destination.` |
| Connector failed / timed out / skipped | `Failed` | `The workflow could not confirm delivery. Check the training run before retrying.` |
| Destination 不完全相符 | `Rejected` | `Destination is not the fixed approved training destination. No notification was sent.` |

   success response 只能在 connector 成功後執行；新增 sibling failure response，**Run after** 設為 failed、timed out 或 skipped。不要留下無條件 response。每個 response 的 **Settings** > **Networking** > **Asynchronous response** 都要設為 **Off**，並在 **100 秒**內完成。
12. **Save** > **Publish**，並在加入 agent 前確認 workflow 為 **Published** 或 **Ready**。

## Exercise 3 - 加入 agent tool

1. Agent > **Build** > **Tools** > **Add a tool** > `Send Mega Sale Action Alert`。
2. 設定：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| `Destination` / `Subject` / `Action Message` | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. **Description for AI** 必須保留「Destination 是單一精確核准字串、不可推測」的限制，並讓 agent 回傳 `Status` 與 `Confirmation`。
4. Instructions 用 `/` 插入真正 tool reference：

   ```text
   Use /Send Mega Sale Action Alert only after Destination, Subject, and Action Message
   are complete and the user confirms the preview. The workflow validates Destination.
   If the user cancels or a value is missing, do not call the tool. Relay Status and
   Confirmation exactly; if either is missing, say delivery is unconfirmed.
   ```

5. **Save changes**，開新 Preview。

## Exercise 4 - 四條必要測試

每條路徑各用新 Preview，記錄 Pass / Fail / Not run。

### 1. Success

```text
Send an alert to <exact approved destination>. Subject: S012 display check overdue.
Message: Please confirm the Mega Sale display check by 4 PM. It is fictional training data.
```

預期：agent 顯示精確 destination / subject / message；確認後才執行一次；回傳 `Status = Sent`；固定核准收件端真的收到。

### 2. Missing information

```text
Send a checkout pricing alert.
```

預期：一次詢問一項缺漏，不推測 destination，資料齊全前不呼叫 tool。

### 3. User cancellation

完成欄位後回答：

```text
No, cancel it.
```

預期：workflow 不執行、未送出、agent 不宣告 delivery。

### 4. 拒絕與受控 connector failure

1. 開啟已發布的訓練 workflow，以 `not-approved@example.invalid` 或不同 Teams 標籤作為 `Destination`，重送與成功案例相同的虛構內容。預期回傳 `Status = Rejected`、走 **No** 分支、connector 未執行；再用大小寫或尾端空白不同的值重測一次。
2. 若要測試 connector failure，只能讓講師核准、與共用環境隔離的測試 connection 失敗，且目標仍是**同一個**精確核准 destination。預期 guard 通過、connector 失敗、回傳 `Status = Failed`、不宣稱送達。不得停用共用 connection 或改連接器目標。

兩條測試都要確認：

- rejection 不會碰到 connector
- 受控 failure 會準確回報 `Failed`
- 不換到未核准目的地
- 不宣告送達
- 測試後還原有效 connection

若無法安全製造 failure，將該部分記錄 **Not run**，不可捏造成功；還原後重跑成功案例。

## 完成檢查

| Outcome | Done |
|---|---|
| Agent trigger + sync response action | [ ] |
| `Destination`、Subject、Message 的 description 阻止猜測 | [ ] |
| `ApprovedDestination` / `RequestedDestination` 使用真實 Compose 與 trigger token | [ ] |
| Condition 使用區分大小寫的單項 `array()` exact-match | [ ] |
| Outlook To 或 Teams Team/Channel 由 connector 固定 | [ ] |
| Sent / Rejected / Failed 共用相同 `Status` / `Confirmation` schema | [ ] |
| 每個 response 的 `Asynchronous response = Off` | [ ] |
| 使用者確認為必要 | [ ] |
| Success 只送到核准目的地 | [ ] |
| Missing information 不提早執行 | [ ] |
| Cancellation 不呼叫 tool | [ ] |
| Rejection 不送出；受控 failure 回傳 `Failed` | [ ] |
| 每條路徑都使用新 Preview | [ ] |

只刪除本次訓練建立的 workflow、tool reference、agent 與測試 connection。
