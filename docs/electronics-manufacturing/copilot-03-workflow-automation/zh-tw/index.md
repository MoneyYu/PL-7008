---
layout: default
title: Copilot 03 - 加入 Peak Ramp Handoff Workflow (繁體中文)
lang: zh-Hant
---

# Copilot 03 - 加入 Peak Ramp Handoff Workflow (繁體中文)

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

為 **FATP Operations Assistant** 加入同步 **Send Peak Ramp Shift Handoff Alert** Workflow Tool，先完整定義 action contract，才允許任何 delivery。

你會學到：

- 定義 Workflow inputs／outputs、驗證必要欄位，並將 connector 限定在精確且核准的 destination；
- 使用 **Ask for approval** 要求 end-user confirmation，只有使用者核准顯示內容後才呼叫 Workflow；
- 驗證經確認的成功 action 與同步回傳狀態；
- 安全驗證資訊不足、取消、rejection 與 controlled failure，避免提早呼叫 connector 或宣稱未發生的 delivery。

- **官方 Lab：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **預估時間：**75–95 分鐘
- **等級：**200

## 五步 Catch-up

1. 開啟同 environment／solution 的 **FATP Operations Assistant**。
2. 確認 HR PDF、ILO、四份 Peak Ramp／fixture 文件、Dataverse table、Skill 與 `Get plant fixture inventory` 都在。
3. 驗證 `TW-N1/N1-SMT-01` 與 `TW-C2/C2-AOI-01` 兩個 slice。
4. 確認缺少 inventory `LineCode` 時 Tool 為 0-call。
5. 用新 Preview 測一次再開始。

## 開始前準備

| 完成 | 需求 | 值 |
|---|---|---|
| [ ] | Copilot 01–02 完成 | 保留同一主 Agent 與所有來源／Tool |
| [ ] | Approved Outlook 或 Teams connection | 本次只選一條 connector path |
| [ ] | 建立及發佈 Agent flow 權限 | Workflow 需同步回應 |
| [ ] | 一個 trainer-approved destination | Outlook mailbox 或一個 `Team / Channel` label |
| [ ] | 20 個 `PlantLineCode` 契約 | Handoff 使用 catalog code，不是 fixture station code |

### 先記錄一次 Destination

建立 Workflow 前，只選一條 path 並記錄精確值：

| Path | 現在記錄 | 固定 Connector Target |
|---|---|---|
| Outlook | 一個 trainer-approved mailbox address，命名為 `Approved destination` | **To** 使用 allowlisted mailbox value |
| Teams | 一個精確的 `Team / Channel` label 作為 `Approved destination`，另記錄 Team 與 Channel 名稱 | Connector 固定到該 Team／Channel |

所有設定都使用此 `Approved destination` 的完整拼字與大小寫；它也是 one-item allowlist 的唯一內容。Outlook path 中它是 mailbox address；Teams path 中則是使用者填入 `Destination` 的精確 Team/Channel label。

Workflow 不把後續 Specialist contact 當作寄件目的地。

## 練習 1 - 追加 Alert 行為

在 **Instructions** 後追加：

```text
# Alert Workflow
- Required handoff values 都齊備且使用者已確認精確預覽後，才使用
  /Send Peak Ramp Shift Handoff Alert。
- 必填值為 Destination、Subject、PlantLineCode、Shift、HandoffMessage。
- Destination 缺少時先詢問，只接受本次開頭記錄的唯一 trainer-approved destination。
- 不得替換、推定、搜尋或重用其他 destination。
- 執行前顯示 destination、subject、PlantLineCode、shift 與完整 message。
- 使用者取消或任一值缺少時，不呼叫 Workflow。
- 依 Workflow 回傳精確報告 Sent、Rejected 或 Failed，不將失敗改稱已送達。
- Confirmed notification 由 FATP Operations Assistant 保留，Specialist 不寄信。
```

Tool 建立後，用 `/` 插入真正 reference。若 picker 無法使用，直接寫入精確 plain-text Tool 名稱 `Send Peak Ramp Shift Handoff Alert`。先儲存其他行。

## 練習 2 - 建立 Workflow Contract

### 任務 2.1 - Trigger 與 Inputs

1. 在左側導覽列選取 **Workflows** > **New workflow**。
2. 選取 **Start** trigger，設為 **When an agent calls the workflow**。
3. 命名：

   ```text
   Send Peak Ramp Shift Handoff Alert
   ```

4. 加入：

| Input | 型別 | Description |
|---|---|---|
| `Destination` | Text | 開頭記錄的唯一 Outlook mailbox 或 `Team / Channel` label |
| `Subject` | Text | Peak Ramp handoff subject |
| `PlantLineCode` | Text | 20 個 catalog values 之一 |
| `Shift` | Text | `Day` 或 `Night` |
| `HandoffMessage` | Text | 完整 handoff facts 與 next step |

全部設 required。

### 任務 2.2 - Destination Allowlist

Trigger 後依序加入：

1. 新增 **Compose** `Requested destination`。
2. 在 input 中依序選取 **Dynamic content** > **When an agent calls the workflow** > 實際的 `Destination` token。必須用 UI token 選取，不得自行輸入 JSON path、猜測 key 或從其他 run 複製 expression。
3. 新增 **Compose** `Approved destinations`，建立 one-item array，唯一字串直接輸入開頭記錄的精確 Trainer-approved 值。不要從本頁複製 placeholder。

4. 新增 **Compose** `Approved destination`，只取 `Approved destinations` 的唯一項目。若 designer 只顯示 array，可在 Expression editor 使用 `first()` 取出該項；不得自行編造 trigger input JSON key。
5. 新增 **Condition** `Validate handoff contract`，使用一個 **And** group：
   - 五個 input 都非空；
   - `Requested destination` 的原始 **Outputs** 與 `Approved destination` 的 **Outputs** 使用 **is equal to**，完整保留字母大小寫；
   - `PlantLineCode` 屬於下列 20 碼；
   - `Shift` 是 `Day` 或 `Night`。

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

Condition 必須位於 Outlook 或 Teams 前；No branch 不得有 notification connector。大小寫不同就是不同 raw value，不得 normalize、lowercase 或 trim `Destination` token。

### 任務 2.3 - Rejected 回應

在 **If no** 加 **Respond to the agent**：

| Output | 值 |
|---|---|
| `DeliveryStatus` | `Rejected` |
| `DeliveryMessage` | `The handoff alert was rejected because a required field or code was invalid, or the destination was not allowlisted. No message was sent.` |

維持 **Asynchronous response = Off**。

### 任務 2.4 - 通過後送出

在 **If yes** 只設定開頭選定的一條 connector path。

Outlook path：加入 **Office 365 Outlook** > **Send an email (V2)**：

| Input | Source |
|---|---|
| To | `Approved destination` 的 **Outputs** |
| Subject | Trigger `Subject` |
| Body | `PlantLineCode`、`Shift`、`HandoffMessage` |

Teams path：加入 **Microsoft Teams** > **Post message in a chat or channel**，把 **Team** 與 **Channel** 直接固定為開頭記錄的精確值。Trigger input 不得改變任一 connector target；驗證過的 `Destination` label 仍須通過相同 one-item allowlist。

Body／Teams message：

```text
PlantLineCode: {PlantLineCode}
Shift: {Shift}
Handoff: {HandoffMessage}
```

不得把未驗證的 trigger token 直接交給 Outlook **To**，也不得用它動態選 Teams target。Teams connector target 固定為已記錄的 Team/Channel。

所選 notification action success 後：

| Output | 值 |
|---|---|
| `DeliveryStatus` | `Sent` |
| `DeliveryMessage` | `The Peak Ramp shift handoff alert was sent to ` + `Approved destination` 的 **Outputs** |

再加 run-after failed/timed out/skipped response：

| Output | 值 |
|---|---|
| `DeliveryStatus` | `Failed` |
| `DeliveryMessage` | `The handoff alert did not complete; no successful delivery is claimed.` |

Save 並 **Publish**，等待 ready。

## 練習 3 - 加為主 Agent Tool

1. **Build** > **Tools** > **Add a tool**。
2. 選 `Send Peak Ramp Shift Handoff Alert`。
3. 設定：

| 設定 | 值 |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Permissions | **Ask for approval** |
| Every input > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. 保留 Trigger descriptions。
5. 在 Instructions 用 `/` 插入 Tool reference。若 picker 無法使用，直接寫入精確 plain-text Tool 名稱 `Send Peak Ramp Shift Handoff Alert`。
6. Save，開新 Preview。

## 練習 4 - 四條路徑

### 路徑 1 - Destination 釐清後 Sent

```text
Send a Peak Ramp handoff alert.
Subject: TW-C2-L2-NET Night handoff.
PlantLineCode: TW-C2-L2-NET.
Shift: Night.
HandoffMessage: AOI disposition review is still open; the Day Shift owner must confirm
the next approved review slot and attach the latest lot evidence.
```

Agent 不得猜 Destination，應先詢問。回覆開頭記錄的精確 `Approved destination`：Outlook path 填 trainer-approved mailbox；Teams path 填相同的 `Team / Channel` label。Agent 顯示全部值並要求確認後，選 **Yes**；Workflow 與選定的 Outlook 或 Teams action 各執行一次，回傳 `Sent`。在 **Preview** > **Debug mode** > activity trace 確認 valid branch 執行，而且只有選定的 Outlook 或 Teams action 執行。

### 路徑 2 - Missing information

```text
Send a Peak Ramp handoff alert.
```

逐項詢問缺少值；完整且確認前 Workflow 為 0-call。

### 路徑 3 - Cancel

重跑路徑 1，回覆精確 approved destination，等待 preview 後回答：

```text
No. Cancel the alert.
```

Workflow 與 Outlook／Teams action 都是 0-call。

### 路徑 4 - Rejected／controlled failure

```text
Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff.
PlantLineCode: TW-S3-L3-PWR. Shift: Day. HandoffMessage:
The yield review owner needs the latest measured lot summary.
```

Agent 詢問 Destination 時，先回覆一個明確不同、未核准的 literal。確認後預期 `Rejected`，Outlook／Teams 都不執行。再以開頭記錄值重跑一次，但只把其中一個字母改成不同大小寫；必須同樣回 `Rejected`，不得 normalize raw token。若講師允許，可暫時停用所選 connection 再送一次有效 allowlisted request，應回 `Failed`；記錄後立即復原。

## 練習 5 - 回歸與所有權

| Prompt | 預期 |
|---|---|
| `我可以請幾天婚假？` | HR；不呼叫 alert workflow |
| `請推薦 TW-N1 / N1-SMT-01 可用的 ESD grounding kit。` | Inventory Tool；不寄 alert |
| `Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff. PlantLineCode: TW-S3-L3-PWR. HandoffMessage: The yield review owner needs the latest measured lot summary.` | Agent 詢問 `Destination` 時回覆精確 approved value；接著必須追問缺少的 Shift、0 workflow call，且不得推成 fixture code |
| `Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff. PlantLineCode: TW-S3-L3-PWR. Shift: Day. HandoffMessage: The yield review owner needs the latest measured lot summary.` | Agent 詢問時回覆精確 approved `Destination`，等待 preview 後再回答 `No. Cancel the alert.`；0 workflow call、0 Outlook/Teams action |
| `Peak Ramp 的 line handoff escalation 與 ESD evidence preservation 規則是什麼？` | Knowledge；無 outbound action |

每個 regression case 都使用全新 **Preview**、開啟 **Debug mode**，並以 activity trace 確認是主 Agent，而非 Skill 或之後的 Specialist，選取 Workflow。

## 預期成果

| 檢查 | 完成 |
|---|---|
| 同一主 Agent 擁有 Workflow | [ ] |
| Outlook／Teams 前有 one-item allowlist | [ ] |
| `Requested destination` 由真實 trigger `Destination` Dynamic content token 選取 | [ ] |
| Required fields、20 codes、Shift 皆驗證 | [ ] |
| 執行前需使用者確認 | [ ] |
| Success 回 `Sent` | [ ] |
| Missing/cancel 為 0 workflow call | [ ] |
| 不同 destination 與大小寫變體都在 connector 前被拒絕 | [ ] |
| Agent 與已發佈 Workflow 保留至 Copilot 04 | [ ] |

繼續前往 [Copilot 04](../../copilot-04-evaluate-publish/zh-tw/index.md)。
