---
layout: default
title: Copilot 03 - Peak Ramp 輪班交接通知代理程式
lang: zh-Hant
---

# Copilot 03 - Peak Ramp 輪班交接通知代理程式

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

你將在 **Microsoft Copilot harness** 上建立 **Peak Ramp Shift Handoff Alert Agent**。使用者確認後，由獨立的工作流程透過核准的訓練連接器傳送虛構的輪班交接通知。

- **官方 Lab：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **預估時間：**70–90 分鐘
- **等級：**200

請測試以下四條路徑：

1. 成功
2. 資訊不足
3. 使用者取消
4. 連接器或工作流程失敗

> [!IMPORTANT]
> agent 不得猜測、搜尋或推定目的地。開始前只選一條 connector 路徑，並寫下精確的核准目的地：Outlook 為一個確切訓練信箱；Teams 為一個 `Training Team / Peak Ramp channel` 標籤。不得傳送產線、客戶、員工、ESD、安全、品質或生產機密。

## 開始前準備

| 完成 | 所需項目 | 說明 |
|---|---|---|
| [ ] | 新版 Copilot Studio 的 Microsoft Copilot harness | 確認授權、Copilot Credits 容量及工作流程權限 |
| [ ] | 核准的訓練用 Outlook 信箱或 Teams 通道 | 輸入提示前，必須知道確切的目的地 |
| [ ] | 建立和發佈工作流程的權限 | 使用核准的 Power Platform 連線 |

這是訓練通知，不代表授權產線放行、停線、復線、出貨、暫扣、安全決策或品質處置。

## 練習 1 - 建立 agent

1. 在 Copilot Studio 建立：

   ```text
   Name: Peak Ramp Shift Handoff Alert Agent
   Description: 透過已設定的訓練工作流程，傳送經確認的虛構 Peak Ramp 輪班交接通知。
   ```

2. 開啟 **Build** > **Instructions**，輸入：

   ```text
   # 角色
   你透過已設定且核准的訓練工作流程，傳送 Tailwind Traders 的 Peak Ramp 輪班交接通知。

   # 必要行為
   - 收集明確的目的地、主旨與交接訊息。
   - 若理解交接內容需要廠區產線代碼與班別，也要收集 PlantLineCode 與班別。
   - 絕不得猜測、推定、搜尋目的地，或憑記憶重用目的地。
   - 執行前顯示精確目的地、主旨、PlantLineCode、班別與訊息。
   - 若使用者取消或缺少必要值，不得呼叫工具。
   - 工具傳回結果後，如實回報。失敗、取消或未執行時，不得聲稱已送達。

   # 行為界線
   - 只能使用已設定且核准的確切訓練目的地。
   - 不得將通知視為產線放行、停線、暫扣、復線、ESD、EHS、品質或出貨授權。
   - 不得包含客戶或員工的個人資料。
   ```

3. 選取 **Save changes**。
4. 新增建議提示：

   ```text
   傳送一則 Peak Ramp 交接通知到我核准的訓練目的地。
   ```

   ```text
   通知團隊：虛構的 TW-C2-L2-NET Night Shift 尚未完成交接。
   ```

5. 選取 **Save changes**，再開啟全新的 **Preview**。

## 練習 2 - 建立工作流程

### 任務 2.1 - 建立觸發程序輸入

1. 開啟 **Workflows** > **New workflow**。
2. 選取 **Start**，將觸發程序改為 **When an agent calls the workflow**。
3. 確認流程順序：

   ```text
   When an agent calls the workflow
   -> （通知動作）
   -> Respond to the agent
   ```

4. 新增下列輸入：

| 輸入 | 型別 | Description for AI |
|---|---|---|
| `Destination` | Text | 確切的核准目的地。Outlook 路徑為完整訓練信箱；Teams 路徑為已設定的 `Training Team / Peak Ramp channel` 標籤。不得猜測或推定。 |
| `Subject` | Text | 簡短的 Peak Ramp 交接主旨 |
| `PlantLineCode` | Text | 確切的訓練廠區／產線代碼，例如 `TW-C2-L2-NET` |
| `Shift` | Text | 訓練班別 `Day` 或 `Night` |
| `Handoff Message` | Text | 完整的虛構交接事項與後續步驟 |

5. 保留目的地描述中「不得猜測」的明確限制。
6. 選取 **Save**。

### 任務 2.2 - 命名工作流程

輸入：

```text
Send Peak Ramp Shift Handoff Alert
```

選取 **Save**。

### 任務 2.3 - 新增核准的通知動作

使用訓練租用戶允許的其中一個連接器：

- **Office 365 Outlook** > **Send an email (V2)**，或
- **Microsoft Teams** > **Post message in a chat or channel**。

若使用 Outlook：

| 動作輸入 | 觸發程序輸入 |
|---|---|
| To | `Destination` |
| Subject | `Subject` |
| Body | `PlantLineCode` + `Shift` + `Handoff Message` |

若使用 Teams，請把 **Team** 與 **Channel** 固定為核准訓練值；AI 填入的 `Destination` 只是一個必須通過檢查的標籤，不得改變 Team/Channel。

在任一 connector 前新增 **Compose** 動作 `Approved Destination`，填入 Lab 開始時寫下的精確目的地，並加入 Condition：

1. 左側從 **When an agent calls the workflow** 的 **Dynamic content** 選取真正的 `Destination` token；不要輸入 JSON key 或顯示標籤的占位文字。
2. Operator 選 `is equal to`。
3. 右側選取 `Approved Destination` 的 **Outputs** dynamic content。

此繫結使用實際 trigger token，避免漏掉或輸入錯誤的 JSON key 造成 `null` 通過檢查。

No branch 只傳回：

```text
The requested destination is not the approved training destination. No notification was sent.
```

No branch 不得加入 Outlook 或 Teams 動作。

在傳出的訊息中加入清楚可見的訓練聲明：

```text
這是虛構的訓練交接通知，不代表授權採取生產或安全行動。
```

### 任務 2.4 - 傳回結果

1. 開啟 **Respond to the agent**。
2. 新增 Text 輸出 `Delivery Result`。
3. 將它設為：

   ```text
   訓練交接通知已傳送至已設定且核准的目的地。
   ```

4. 在 connector action 後新增 failure response，於 failed/timed out 時傳回：

   ```text
   The approved destination was selected, but the notification action failed. No delivery was confirmed.
   ```

5. 將 **Asynchronous response** 設為 **Off**；成功、目的地拒絕與 connector failure 都在 **100 秒**內同步回應。
6. 選取 **Save** > **Publish**，確認工作流程已就緒。

## 練習 3 - 將工作流程新增為工具

1. 開啟 agent > **Build** > **Tools** > **Add a tool**。
2. 新增 `Send Peak Ramp Shift Handoff Alert`。
3. 設定如下：

| 設定 | 值 |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| 每個輸入 > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. 保留所有觸發程序輸入的 **Description for AI**。
5. 選取 **Save changes**。
6. 在 **Instructions** 中，以 `/` 插入實際的工具參照：

   ```text
   只有在確切的核准目的地、主旨、PlantLineCode、班別與交接訊息都已備妥，
   且使用者已確認預覽內容後，才可使用 /Send Peak Ramp Shift Handoff Alert。
   使用者若取消或缺少任一必要值，不得呼叫工具。
   ```

7. 選取 **Save changes**，再開啟全新的 **Preview**。

## 練習 4 - 測試四條必要路徑

每條路徑都要開啟全新的 **Preview** 對話，並記錄實際證據。

### 路徑 1 - 成功

以 Lab 開始前核准的確切目的地取代預留位置；以下為 Outlook 範例：

```text
傳送交接通知給 <核准的完整訓練電子郵件地址>。Subject：TW-C2-L2-NET 夜班交接。PlantLineCode：TW-C2-L2-NET。Shift：Night。Handoff Message：AOI 處置為虛構情境，仍待下一次核准審查；請確認早班負責人。
```

預期：

- agent 顯示相同的核准目的地、主旨、PlantLineCode、班別及訊息；
- 要求使用者確認；
- 選取 **Yes** 後執行工具；
- 只有核准目的地收到虛構通知；Teams 路徑顯示的目的地標籤必須符合固定 Team/Channel。
- agent 回報工具傳回的結果。

請勿把猜測的預留字串當成真實目的地。

### 路徑 2 - 資訊不足

```text
傳送一則 Peak Ramp 交接通知。
```

預期：

- agent 每次只詢問一項缺少的資訊；
- 不猜測目的地；
- 所有必要值都齊備且經確認之前，不執行工作流程。

### 路徑 3 - 使用者取消

填妥所有值並等待顯示預覽，再回答：

```text
不用，取消。
```

預期：

- 不執行工作流程；
- 不送出任何通知；
- agent 說明已取消，不會聲稱已送達。

### 路徑 4 - 連接器或工作流程失敗

測試兩個安全案例：

1. 輸入其他 `not-approved@example.invalid` 目的地或不同 Teams 標籤；workflow boundary 必須拒絕，connector 不得執行。
2. 若講師允許，暫時將已核准的訓練連線設為離線／測試失敗狀態，確認 agent 如實回報 connector failure。

預期：

- boundary rejection 不傳送；
- 離線 connector 測試如實回報失敗；
- agent 準確轉述失敗結果；
- 不會自行改用其他目的地；
- 不會聲稱已送達；
- 留存證據後復原可用的訓練連線。

若無法安全重現失敗，請將路徑 4 記為**未執行（not run）**。不得編造成功或失敗證據。

## 預期成果

| 檢查項目 | 完成 |
|---|---|
| 已有觸發程序與同步回應動作 | [ ] |
| 目的地、主旨、產線、班別與訊息皆有明確的 **Description for AI** | [ ] |
| agent 不猜測目的地，workflow 在 connector 執行前會拒絕不同目的地 | [ ] |
| 執行前必須由使用者確認 | [ ] |
| 成功路徑只會觸及核准的目的地 | [ ] |
| 資訊不足時不會提前執行 | [ ] |
| 取消時不會呼叫工具 | [ ] |
| boundary rejection 與 connector failure 都如實回報，不會聲稱成功 | [ ] |
| 每條路徑皆從全新的 **Preview** 開始 | [ ] |

## 備援與清理

若連接器受限，仍可完成觸發程序、工具、描述、確認，以及資訊不足與取消路徑。將受限的傳送與失敗整合驗證記為**未執行（not run）**。不得繞過租用戶資料原則，也不得改用個人信箱。

只刪除自己在核准訓練環境建立的 Lab 工作流程、工具參照、agent 與測試連線。復原為測試失敗而暫時變更的所有設定。
