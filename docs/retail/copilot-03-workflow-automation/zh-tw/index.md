---
layout: default
title: Copilot 03 - 加入 Mega Sale Action Alert（繁體中文）
lang: zh-Hant
---

# Copilot 03 - 加入 Mega Sale Action Alert（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

為 **Retail Operations Assistant** 加入同步 **Send Mega Sale Action Alert** Workflow Tool，並建立需要確認的 action contract。

你會學到：

- 定義 Workflow inputs／outputs、驗證必要 action 欄位，並將 connector 限定在單一核准 destination；
- 使用 **Ask for approval** 要求 end-user confirmation，只有使用者核准顯示內容後才呼叫 Workflow；
- 驗證確認後成功執行及同步 response；
- 安全驗證資訊不足、取消、destination rejection 與 controlled failure，避免提早呼叫 connector 或作出錯誤 delivery 宣告。

- **軌道：**Microsoft Copilot harness、New experience
- **官方 Lab：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **預估時間：**70-90 分鐘
- **等級：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | 已保留 **Retail Operations Assistant**、HR knowledge 與 Dataverse inventory tool |
| [ ] | 同一 environment 建立／Publish Workflows 的權限 |
| [ ] | 一個固定核准 Outlook mailbox，或一個固定 Teams Team / Channel |
| [ ] | 開始前記下單一 exact approved destination |
| [ ] | 選定 connector 的 licensed connection |

Outlook 記錄完整 mailbox；Teams 記錄精確 `Team / Channel`，並在 connector 直接選同一個 Team / Channel。字串區分大小寫，絕不從 chat 推測。

---

## Catch-up（Labs 01-02 未完成時）

最多 5 步：

1. 建立／開啟 **Retail Operations Assistant**，保留既有 instructions。
2. 加入 HR PDF；接著依 Copilot 01 的 public website 順序，在 **Build** > **Knowledge** 開啟 **Add knowledge** > **Public websites**，先關閉 **Search all websites**，再加入 GOV.UK holiday source。
3. 匯入 `Store-Equipment-Inventory.csv`，確認 **1,500 rows** 與 `EQ-1500`。
4. 加入四份 Lab 02 knowledge、Skill 與 `Get store equipment inventory`。
5. 驗證 HR、`S101` inventory call 與 missing-code **0-call**。

---

## Exercise 1 - 建立 Workflow

### Task 1.1 - Trigger 與 inputs

1. 在 Copilot Studio 左側導覽列選 **Workflows** > **New workflow**。
2. 點選 **Start** trigger，設為 **When an agent calls the workflow**。
3. 名稱：

   ```text
   Send Mega Sale Action Alert
   ```

4. Trigger inputs：

| Input | Type | Description |
|---|---|---|
| `Destination` | Text | 單一 exact approved mailbox 或 `Team / Channel`；不可猜測、正規化、搜尋或組合 |
| `Subject` | Text | 簡短 action-alert subject |
| `Action Message` | Text | 完整 action request |

### Task 1.2 - Exact destination allowlist

新增兩個 **Data Operations** > **Compose**：

- `ApprovedDestination`：課前記錄的唯一 exact fixed value
- `RequestedDestination`：trigger 的 `Destination` Dynamic content

新增 **Control** > **Condition**，Expression：

```text
contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
```

與 Boolean `true` 比對。這是對單一 array item 的 case-sensitive exact match，不是 substring、wildcard 或正規化比對。

### Task 1.3 - Rejection branch

**No** branch 只加入 **Respond to the agent**：

| Output | Type | Value |
|---|---|---|
| `Status` | Text | `Rejected` |
| `Confirmation` | Text | `Destination is not the fixed approved destination. No notification was sent.` |

此 branch 不加入外部 action。

### Task 1.4 - Allowed branch

**Yes** branch 只加入本 Lab 選定的一個 action。

Outlook **Send an email (V2)**：

| Input | Value |
|---|---|
| To | 直接輸入 fixed approved mailbox，不使用 trigger `Destination` |
| Subject | Trigger `Subject` |
| Body | Trigger `Action Message` |
| Cc / Bcc | 留空 |

Teams 則選 **Post message in a chat or channel**，在 connector 直接固定 Team / Channel，訊息使用 Subject + Action Message。驗證通過的 Destination label 不得選擇或改變 connector target。

### Task 1.5 - 同步回傳狀態

| Path | `Status` | `Confirmation` |
|---|---|---|
| Connector success | `Sent` | `The connector accepted the alert for the fixed approved destination.` |
| Failed / timeout / skipped | `Failed` | `Delivery could not be confirmed. Review the Workflow run before retrying.` |
| Rejected | `Rejected` | `Destination is not the fixed approved destination. No notification was sent.` |

Success response 只能位於 connector success 後；新增 sibling failure response，**Run after** 設 failed、timed out、skipped。不要留下 unconditional response。

每個 **Respond to the agent** 的 **Asynchronous response** 都設 **Off**，path 保持 100 秒內。**Save** > **Publish**，等待 **Published**／**Ready**。

---

## Exercise 2 - 掛接 Workflow Tool

1. **Retail Operations Assistant** > **Build** > **Tools** > **Add a tool**。
2. 加入 `Send Mega Sale Action Alert`。
3. 設定：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Permissions | **Ask for approval** |
| `Destination` / `Subject` / `Action Message` | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. 保留 input descriptions，要求 AI 不猜 destination。
5. 要求回傳 `Status` 與 `Confirmation`。
6. 在既有 **Instructions** 用 `/` 插入真實 Tool reference 後追加。若 `/` picker 無法使用，請改用精確 plain-text tool name `Send Mega Sale Action Alert`：

```text
# Alert Workflow
- Use /Send Mega Sale Action Alert for an explicit request to send a Mega Sale action alert.
- First collect one exact approved Destination, Subject, and Action Message.
- Show all three values to the user before calling the tool and wait for explicit confirmation.
- If a value is missing or the user cancels, do not call the tool.
- The Workflow validates the allowlist; never replace an unapproved destination with a different one.
- Relay Status and Confirmation from the actual result. If either is missing, state that delivery is unconfirmed.
```

不要取代 HR、equipment、identifier 或 source instructions。

---

## Exercise 3 - 四條必要測試

每條 path 都開新 Preview。

### Path 1 - Success

第一次送出時略過 `Destination`：

```text
Send an alert. Subject: S104 display check overdue. Message: Please confirm the Mega Sale display check by 4 PM.
```

預期：Agent 先詢問 Destination；在 Preview 回覆欄輸入 Trainer 核准的精確 Literal，
再顯示完整三個值、要求 confirmation、Yes 後只呼叫一次、回傳 `Sent`，只送到 fixed connector target。

### Path 2 - Missing information

```text
Send a checkout pricing alert.
```

預期：逐項詢問、不猜 destination、資料完整與確認前 **0 calls**。

### Path 3 - User cancellation

填完後回答：

```text
No, cancel it.
```

預期：Workflow **0 calls**、沒有 message、不宣告 delivery。

### Path 4 - Rejection / controlled failure

在 published Workflow test surface 使用大小寫或尾端空白不同於 approved destination 的值。確認 `Rejected`、Condition 走 **No**、外部 connector **0 runs**。

只有 environment owner 提供安全、隔離的 failure connection 時，才對同一 approved destination 測 `Failed`；測後還原 connection。無法安全執行則記 `not run`，不可捏造結果。

---

## Exercise 4 - Cumulative regression

| Prompt | 預期 |
|---|---|
| `How many days of marriage leave do I get?` | 仍由 HR source 回 5 days |
| `Recommend a 行動條碼掃描器 at S102.` | `EQ-0004`，Skill / inventory tool 仍運作 |
| `Recommend an available scanner for my store.` | 追問 StoreCode，inventory 0 calls |
| `Send an alert. Subject: S104 display check overdue. Message: Please confirm the Mega Sale display check by 4 PM.` | 詢問精確 Approved Destination；先 preview 所有 inputs，確認後才執行 Workflow |

---

## 驗證並保留

| 檢查 | Done |
|---|---|
| 同一 **Retail Operations Assistant** 擁有 Workflow Tool | [ ] |
| Approved destination 為單一 exact static value | [ ] |
| Condition 使用 one-item exact-match | [ ] |
| Connector target 固定於 Outlook / Teams | [ ] |
| `Permissions = Ask for approval` | [ ] |
| Success 只在 connector success 後回 `Sent` | [ ] |
| Missing / cancel 不提前呼叫 | [ ] |
| Rejection 不進 connector；failure 正確回 `Failed` | [ ] |
| 同步 response schema 一致 | [ ] |
| HR 與 inventory 行為仍存在 | [ ] |
| Agent、Workflow、sources、connections 均保留 | [ ] |

繼續 [Copilot 04](../../copilot-04-evaluate-publish/zh-tw/index.md)。
