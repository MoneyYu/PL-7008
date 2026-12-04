---
layout: default
title: Copilot 03 - 量產啟動關卡圍堵告警代理程式
lang: zh-Hant
---

# Copilot 03 - 量產啟動關卡圍堵告警代理程式

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於本 Lab

使用 **Microsoft Copilot harness** 建立 **Launch Gate Containment Alert Agent**。建立獨立的工作流程，將虛構的 PPAP 或品質圍堵告警傳送到唯一固定的訓練目的地。依官方 Lab 測試四條路徑：成功、資訊不足、取消及失敗。

- **官方 Lab：**[Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **預估時間：**65–85 分鐘

> [!IMPORTANT]
> 告警訊息不代表品質處置、宣告召回、核准 PPAP、解除圍堵、核准生產放行、核准復線或授權 HV 作業。只使用虛構事件資料及核准的訓練目的地。不得輸入真實 VIN、作業指導書、聯絡人名錄、認證資訊、客戶或員工資料。若發生真實事件，應立即走廠區正式流程，不要等待這個 agent。

## 開始前準備

- 使用 Microsoft Entra 工作或學校帳戶、[Copilot Studio 存取權](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、新版體驗中的 **Microsoft Copilot harness**，以及 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。確認 Dataverse 訓練環境與 solution，以及建立、發佈及執行工作流程的權限。
- 只能選擇**一條**有授權且已核准的連線。若採用 Outlook，記下訓練信箱的完整原始地址。若採用 Teams，逐字記下 `Team / Channel` 標籤，另記錄實際核准的 Team 和 Channel。這個標籤不是用來選擇通道的值。
- 將選定的完整字串記在 Lab 筆記，標為 **Approved Destination**。不要使用個人信箱或正式環境通道。本 Lab 不需下載檔案。

## 練習 1 - 建立 agent

1. 在 [Copilot Studio](https://copilotstudio.microsoft.com/) 選取 **Home** > **Agent**，或 **Agents** > **New agent**。確認環境及 harness。命名為 `Launch Gate Containment Alert Agent`，並描述為在使用者確認後傳送虛構圍堵告警的 agent。
2. 在 **Build** > **Instructions** 輸入：

   ```text
   你是虛構 Tailwind Traders Automotive Manufacturing 的 Launch Gate Containment Alert Agent。
   只在使用者明確要求傳送時，才可傳送訓練告警。
   Destination、Subject、PlantStationCode、VehicleProgram、ContainmentSummary、NextCheckpoint 均為必填。
   詢問缺少的資訊，不要猜測。不得猜測、搜尋、正規化、合併或重用目的地。
   顯示所有輸入，包括使用者提供的原始 Destination。等待使用者明確確認。
   若使用者取消或缺少任何輸入，不要呼叫 Send Launch Gate Containment Alert。由工作流程驗證目的地。
   轉述實際傳回的 Status 和 Confirmation。若沒有回應或執行失敗，不得宣稱已送達。
   只使用虛構內容。告警不代表核准放行、解除圍堵、核准 PPAP 或授權 HV 作業。
   ```

3. 選取 **Save**，開啟全新的 **Preview** 對話來測試。若需求缺少目的地或下次檢查時間，agent 應追問，不能宣稱已送達。之後每次編輯都要先儲存，再開始新的對話。

## 練習 2 - 建立獨立工作流程

1. 在 **Workflows** > **New workflow** 選取 **Start** > **When an agent calls the workflow**。確認畫布有 agent 觸發程序和 **Respond to the agent**。將工作流程命名為 `Send Launch Gate Containment Alert`。
2. 新增下列必填的 **Text** 輸入與描述。繫結動態內容時，使用完全相同的名稱：

   | 輸入 | Description for AI |
   |---|---|
   | `Destination` | 使用者提供的一個核准訓練信箱地址或 `Team / Channel` 標籤，需逐字相符。不得猜測或改寫。 |
   | `Subject` | 簡短的虛構 PPAP 或圍堵告警標題。 |
   | `PlantStationCode` | 確切的廠區與工作站組合代碼，例如 `TW-A3-BAT-01`。 |
   | `VehicleProgram` | 虛構車型專案；若已提供生產版本，也一併帶入，例如 `EV-X1 Rev B`。 |
   | `ContainmentSummary` | 虛構事件的已知事實、目前狀態及審查需求；不含任何真實紀錄。 |
   | `NextCheckpoint` | 使用者提供的下次審查日期／時間；未提供時須詢問。 |

   選取 **Save**。
3. 在連接器前方新增兩個 **Data Operations** > **Compose** 動作：
   - `ApprovedDestination`：輸入前面記錄的唯一固定字串，不得加上多餘空白。
   - `RequestedDestination`：從觸發程序選取實際的 `Destination` **Dynamic content**。不要自行猜測並輸入觸發程序的 JSON 屬性。
4. 新增 **Control** > **Condition**。在第一個欄位選擇 **Expression**，使用下列區分大小寫的[單一項目陣列成員檢查](https://learn.microsoft.com/en-us/azure/logic-apps/expression-functions-reference#contains)。在運算式編輯器確認 **Compose** 動作的實際識別名稱，若設計工具指派了不同名稱，請改用實際名稱。用 **is equal to** 比較運算式的結果是否等於布林值 `true`；布林值也必須用運算式編輯器輸入。

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   唯一允許的是一個完整字串，不是信箱的子字串比對，不接受萬用字元，也不先正規化。缺值、不同大小寫、多餘空白或含多個收件人的字串都無法通過允許清單。**No** 分支只加入下方的拒絕回應，不加入 Outlook 或 Teams 動作。
5. 在 **Yes** 分支只加入所選的連接器動作。下列固定目的地取自核准的 Lab 設定，絕不取自 AI、對話記憶或使用者提供的動態 `Destination`。

   | 路徑 | 設定確切的目標 | 訊息使用的動態內容 |
   |---|---|---|
   | Office 365 Outlook > **Send an email (V2)** | **To** = 固定且已核准的訓練信箱；Cc 與 Bcc 留空。 | Subject = `[Training] ` + `Subject`；內文包含 `PlantStationCode`、`VehicleProgram`、`ContainmentSummary`、`NextCheckpoint`。 |
   | Microsoft Teams > **Post message in a chat or channel** | **Post in** = Channel；選擇固定且已核准的 **Team** 和 **Channel**。 | 訊息包含 `Subject`、`PlantStationCode`、`VehicleProgram`、`ContainmentSummary`、`NextCheckpoint`。 |

   使用 **Dynamic content** 插入觸發程序的權杖，並加上：`這是虛構訓練告警，僅請求審查；不授權任何圍堵、放行或安全決定。`
6. 每個 **Respond to the agent** 都使用相同的輸出名稱及類型，如下表所示。只有連接器成功之後才能傳回成功回應；另外設置同層級的回應，將其 **Run after** 設為失敗、逾時或略過。**No** 分支不執行連接器，直接回應。

   | 路徑 | `Status` (Text) | `Confirmation` (Text) |
   |---|---|---|
   | `Destination` 不完全相符 | `Rejected` | `目的地不是固定核准的訓練目的地。未傳送任何通知。` |
   | 連接器執行成功 | `Sent` | `訓練連接器已接受要傳送到固定核准目的地的告警。` |
   | 連接器執行失敗、逾時或略過 | `Failed` | `工作流程無法確認送達。重試前請先查核訓練執行紀錄。` |

   將原本最後的 **Respond to the agent** 移到適用的分支，或用該分支的回應取代它；不要留下另一個無條件回應。每個回應的 **Settings** > **Networking** > **Asynchronous response** 皆維持 **Off**，並在 **100 秒**內完成。若呼叫端逾時，須查核執行紀錄及目的地才能確認是否送達。
7. 選取 **Save** > **Publish**，並在 **Workflows** 確認狀態為 **Published**。若租用戶不提供 **Condition**、運算式或後續失敗處理，不要掛接只能傳送的替代方案。將受影響的整合記為**未執行（not run）**。

## 練習 3 - 將工作流程新增為須經確認的工具

1. 開啟 agent 的 **Build** > **Tools**，以 **Workflows** 篩選並加入 `Send Launch Gate Containment Alert`。確認目的地由工作流程固定。
2. 將 **Description for AI** 設為 `取得所有輸入及使用者的明確同意後，將一則虛構圍堵告警傳到允許清單內的訓練目的地。不得推定目的地。` 將每個核准的輸入設為 **Fill with AI**／**Dynamically fill with AI**，保留其描述。
3. 將 **Ask the end user before running** 設為 **Yes**。若租用戶政策不提供確認欄位，不要實際使用連接器。檢查 **Status** 和 **Confirmation** 輸出，並維持完成回覆採用實際傳回值的設定。
4. 選取 **Save**。若 **Instructions** 提供參照選擇器，請用其中實際的 `Send Launch Gate Containment Alert` 工具參照取代名稱；否則使用確切的已連接工具名稱。儲存後開啟全新的 **Preview**。

## 練習 4 - 測試四條必要路徑

### 路徑 1 - 成功

開啟全新的 **Preview**。輸入實際核准的完整訓練目的地，不要保留預留位置：

```text
請傳送下列訓練圍堵告警。
Destination: <確切核准目的地>
Subject: EV-X1 量產啟動關卡審查。PlantStationCode: TW-A3-BAT-01。
VehicleProgram: EV-X1 Rev B。ContainmentSummary: 虛構 PPAP 證據不完整；
訓練情境中的暫扣仍維持，等待獲授權的人員審查。NextCheckpoint: 當地時間 2027 年 3 月 19 日 14:00。
```

確認 **Preview** 逐一列出目的地和其他輸入。全部相符才確認傳送。預期工作流程執行一次，傳回 `Status = Sent`，而核准的目的地收到一則告警。必須到信箱或通道查核；只看 **Preview** 不能證明已收到。

### 路徑 2 - 資訊不足

開啟全新的 **Preview**，詢問 `請傳送一則關於待審查量產啟動關卡的訓練告警。` Agent 應詢問缺少的資訊，尤其是目的地與下次檢查時間，不得猜測。檢查 **Activity**：只要仍缺少欄位，就不會執行工作流程。若要測試後續，可補齊資訊，確認仍須得到同意才會執行。

### 路徑 3 - 取消

開啟新對話，提供與路徑 1 相同的完整輸入，並在 agent 請求確認時回覆 `不要，請取消。` Agent 應確認取消；不應有工作流程執行紀錄，目的地也不應收到訊息。

### 路徑 4 - 拒絕與受控的連接器失敗

1. 在 **Workflows** 開啟已發佈的訓練工作流程，若有 **Run** 則選取。輸入同路徑 1 的虛構內容，但將 `not-approved@example.invalid` 或不同的 Teams 標籤指定為 `Destination`。這是拒絕測試：預期傳回 `Rejected`，執行 **Condition** 的 **No** 分支，且不執行任何連接器動作。也驗證尾端多出字元或大小寫不同的變體會被拒絕；不要改用另一個有效地址。
2. 若要測試連接器失敗，只能使用講師核准、與共用資源隔離且會失敗的測試連線，目標仍是同一個核准的目的地。使用確切允許的 `Destination`，確認 **Condition** 通過、連接器失敗，並傳回 `Failed`，不宣稱已送達。檢查 **Activity** 和連接器步驟的詳細資料；已處理的錯誤可能讓整體工作流程顯示為完成。不得停用他人共用的連線，或將目標改成其他信箱或通道。
3. 若無法安全重現連接器失敗，將這部分記為**未執行（not run）**，不要當作失敗輸出驗證通過。將隔離的測試設定還原，若有變更就重新發佈，並在全新的對話中重測路徑 1，證實核准的路徑仍有效。

## 預期成果、備援與清理

- **Condition**、連接器目的地及使用者確認分別獨立把關。成功時只會送到核准的目的地；資訊不足或取消時不執行工作流程。目的地遭拒時不會觸發連接器；傳送失敗或逾時不得宣稱已送達。
- 分開記錄四條路徑的實際結果、工作流程的執行紀錄及目的地證據。若連接器或工作流程受阻，只示範 **Preview** 中安全的資訊不足及取消路徑，將實際傳送與失敗驗證記為**未執行（not run）**。不要繞過政策或放寬允許清單。
- 本 Lab 發佈工作流程是為了 **Preview** 測試，不需要外部 agent 通道。保存不含個人資料的證據後，先從 agent 移除工具，再只移除屬於自己且核對無誤的訓練工作流程、測試副本／訊息、agent 和連線參照。
