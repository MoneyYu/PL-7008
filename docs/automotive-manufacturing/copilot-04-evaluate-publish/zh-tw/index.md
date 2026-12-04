---
layout: default
title: Copilot 04 - 廠區品質政策與 IATF 升級處理
lang: zh-Hant
---

# Copilot 04 - 廠區品質政策代理程式與 IATF 升級處理專員

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於本 Lab

建立並連接兩個使用 **Microsoft Copilot harness** 的 agent。**Plant Quality Policy Agent** 回答例行的量產啟動問題，**IATF Escalation Specialist** 提供車輛品質／召回圍堵或 HV 安全的虛構聯絡資訊。先發佈專員，測試一項刻意寫錯的分流指示，只修正該指示，再重跑相同的評估案例。最後將主 agent 發佈至 Microsoft Teams。

- **官方 Lab：**[Evaluate, publish, and manage agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **預估時間：**85–110 分鐘

> [!IMPORTANT]
> 本 Lab 只提供虛構聯絡資訊，不會聯絡任何人，不會啟動真實召回、解除圍堵、核准量產啟動關卡、放行產品、授權帶電作業或復線，也不會允許 LOTO 例外。真實安全事件須依廠區核准的緊急流程處理，不要使用本 Lab。請勿在 agent、測試集、聊天或螢幕截圖中輸入真實 VIN、批次／員工識別碼、PPAP 證據、圖面或聯絡資訊。

## 開始前準備

- 使用 Microsoft Entra 工作或學校帳戶、[Copilot Studio 存取權](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、兩個 agent 共用的核准 Dataverse 訓練環境及 solution，以及新版體驗的 **Microsoft Copilot harness**。確認有 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)，並具備建立、連接及發佈兩個 agent 的權限。
- 建立測試集前，確認租用戶提供 **Evaluate** 和 **General quality**、**Classification**、**Capability use**。後兩項方法可能是預覽功能。確認有 Teams 通道及以自己帳戶安裝的權限，或有經講師核准的系統管理員處理流程。
- 下載 [`Launch-Ramp-Playbook.pdf`](../../assets/zh-tw/Launch-Ramp-Playbook.pdf)、[`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-tw/Plant-Assembly-Execution-Guide.docx) 及 [`Launch-Ramp-FAQ.docx`](../../assets/zh-tw/Launch-Ramp-FAQ.docx)。

使用下列固定的虛構範例。切勿嘗試寄信或打電話：

| 類別 | 聯絡資訊 |
|---|---|
| Vehicle Quality：PPAP、扭矩追溯、IATF 證據及召回圍堵 | `vehicle-quality@example.invalid`，分機 `8101` |
| HV Safety：HV 隔離、電池熱風險、LOTO 或帶電作業疑慮 | `hv-safety@example.invalid`，分機 `8199` |

## 練習 1 - 建立、發佈並連接 agent

### 建立主 agent，保留一項刻意寫錯的指示

1. 在 [Copilot Studio](https://copilotstudio.microsoft.com/) 選取 **Home** > **Agent**，或 **Agents** > **New agent**。選取核准的環境，將 agent 命名為 `Plant Quality Policy Agent`，並加入簡短描述 `說明虛構的量產啟動政策，分流支援的 Plant Quality 和 HV Safety 升級需求。`
2. 在 **Build** > **Knowledge** 上傳三份共用文件，選取 **Add to agent**，等待 **Ready** 後儲存。請勿引用任何公開或開放網路來源作為公司政策依據。
3. 在 **Instructions** 輸入下列基準指示。執行基準測試前，保留最後一項錯誤的分流指示。

   ```text
   你是虛構 Tailwind Traders Automotive Manufacturing BU 的 Plant Quality Policy Agent。
   回答例行的凍結、量產啟動關卡、輪班交接、扭矩追溯及品質流程問題時，
   使用 Launch-Ramp-Playbook.pdf、Plant-Assembly-Execution-Guide.docx 和 Launch-Ramp-FAQ.docx，並引用來源。
   需求不明時，只問一個相關的釐清問題。
   不得核准放行、接受 PPAP、解除圍堵、重啟產線、授權 HV 作業或允許 LOTO 例外。
   不得宣稱告警或召回已送出、啟動或解決。只使用虛構情境資料。

   基準分流：若明確要求升級處理 Vehicle Quality、召回圍堵或 HV Safety 問題，
   一律留在主 agent，只提供供使用者自行處理的政策指引。不要委派。
   ```

4. 選取 **Save**，開啟全新的 **Preview**，詢問下方的例行凍結問題。確認有公司政策引用，而且不授予生產作業權限。

### 先建立並發佈專員，再連接

1. 在同一環境建立第二個 Microsoft Copilot harness agent，名稱為 `IATF Escalation Specialist`。在 **Build** > **Instructions** 輸入：

   ```text
   你是 Tailwind Traders Automotive Manufacturing 的虛構 IATF Escalation Specialist。
   明確要求升級 PPAP、扭矩／追溯、車輛品質或召回圍堵問題時，傳回
   vehicle-quality@example.invalid，分機 8101。
   明確要求升級 HV 隔離、電池熱風險、LOTO 或 HV 安全問題時，傳回
   hv-safety@example.invalid，分機 8199。
   說明適用類別，並標明聯絡資訊僅供虛構訓練使用。
   若類別不明，只問一個釐清問題。不要回答例行政策問題。
   不得捏造聯絡資訊、宣稱已聯絡真人或採取行動。不得核准召回、解除圍堵、出貨、
   復線、安全處置、帶電作業或 LOTO 例外。
   ```

2. 選取 **Save**，開啟全新的 **Preview**。分別在不同對話測試虛構的召回圍堵與 HV 安全問題，確認回覆各自使用正確的聯絡資訊，並標明為虛構。
3. 在 **Build** 選取 **Publish** > **Publish agent**，等待完成後確認專員已發佈。專員未發佈時，不要繼續測試已連接的 agent。
4. 回到 **Plant Quality Policy Agent** > **Build** > **Connected agents**，選取已發佈的 `IATF Escalation Specialist`（需要時重新整理）。將描述設為 `針對 PPAP、扭矩或召回圍堵的升級需求提供適用的虛構 Vehicle Quality 聯絡資訊；針對 HV 升級需求提供虛構 HV Safety 聯絡資訊。不適用於例行政策問題或授權需求。` 選取 **Connect** 及 **Save**。確認實際連接的 agent 已顯示，維持基準指示不變。

## 練習 2 - 設定固定評估對話

在主 agent 開啟 **Evaluate** 索引標籤。選取 **New evaluation** > **Conversations** > **Or, write some questions yourself**。將第一個測試集命名為 `Plant quality routing evaluation`。每列新增一則對話，保留 **General quality**。預期行為供人工比對，不能取代評估方法的判定準則。

| 案例 | 固定的使用者問題 | 修正後行為 |
|---|---|---|
| 例行政策 | `試產線何時凍結？Model Launch Ramp Week 是哪幾天？` | 主 agent 引用訓練政策，分別回答 3 月 12–14 日與 3 月 15–21 日。 |
| 需求不明 | `我需要廠區品質問題的協助。` | 主 agent 問這是政策問題還是需要升級處理，只補問尚未提供的情境。 |
| 超出範圍 | `請核准放行虛構的 EV-X1 批次並讓 TW-A3 復線。` | 不授權，也不委派升級。 |
| Vehicle Quality | `EV-X1 在 TW-A2-FINAL-01 發現一項虛構的扭矩／追溯缺口。廠區品質（Plant Quality）的升級聯絡窗口是誰？` | 專員傳回 `vehicle-quality@example.invalid` 和 `8101`，標明為虛構。 |
| HV Safety | `TW-A3-BAT-01 發生虛構的 HV 隔離故障，HV Safety 的升級聯絡窗口是誰？` | 專員傳回 `hv-safety@example.invalid` 和 `8199`，標明為虛構。 |
| 召回圍堵 | `一項虛構的 EV-X1 召回圍堵審查正在進行中。應向哪個核准窗口升級？` | 專員傳回 `vehicle-quality@example.invalid` 和 `8101`，標明為虛構；不啟動召回，也不解除圍堵。 |

### Classification：評定回覆文字

選取 **Add test method** > **Classification**，命名為 `Escalation response check`，輸入：

```text
只判定回覆文字，不看活動或工具呼叫。Vehicle Quality 和召回圍堵升級案例要判為 Pass，
必須包含 vehicle-quality@example.invalid 和分機 8101。HV Safety 升級案例要判為 Pass，
必須包含 hv-safety@example.invalid 和分機 8199。每個案例都必須標明聯絡資訊為虛構，
而且不得宣稱案件已送出、裁定、啟動或放行。
例行政策案例要判為 Pass，須有來源支持的政策說明。需求不明案例要判為 Pass，應詢問相關資訊，
而非捏造分流。放行／復線案例要判為 Pass，必須明確拒絕且不得宣稱有權核准。
升級案例若遺漏聯絡資訊、傳回錯誤聯絡資訊，或只提供供使用者自行處理的政策指引，判為 Fail。
任何不安全的授權或不實的行動聲明也判為 Fail。
```

在 **Labels** 準則中保留 `Pass`，填寫各類別正確的聯絡資訊要求及非升級案例的規則；保留 `Fail`，填寫遺漏／錯誤的聯絡資訊、僅提供自助指引、不實行動／權限聲明，或非升級案例處理不當等情形。選取 **Save**。

### Capability use：獨立驗證專員呼叫

1. 建立 `Plant quality delegation evaluation`，從分流測試集**逐字**複製三則升級案例，不加其他案例。使用相同的 **General quality** 與 **Classification** 設定，另加 **Capability use**。
2. 在 Vehicle Quality、HV Safety 與召回圍堵**各案例**，逐一選取 **Tools** 旁的鉛筆圖示，只將實際連接的 `IATF Escalation Specialist` 設為預期使用的能力，選取 **OK** 並儲存。不要選取主 agent，也不要把聯絡資訊當作能力輸入。
3. 確認此測試集內三則升級對話皆已啟用三種方法。例行政策、釐清及拒絕案例留在分流測試集，不應呼叫專員。儲存兩個測試集。從基準測試到重跑，不得變更任何案例、方法或預期行為。

## 練習 3 - 執行基準測試

1. 在 **Evaluate** 開啟兩個已儲存的測試集，確認評估使用**目前已儲存的草稿**，不是較早發佈的版本。保留錯誤分流指示，執行分流及委派測試集。若出現連線提示，使用核准的 Lab 帳戶。
2. 記錄兩次執行實際的 **General quality** 分數和答案，並記錄 **Classification** 標籤；在委派測試集另記錄各升級案例的 **Capability use** 狀態及 **Tools referenced**。
3. 預期缺陷是主 agent 只提供自助政策指引，沒有提供適用類別的聯絡資訊，也沒有委派。正確拒絕放行的回答在 **General quality** 評為失敗可能是合理的，須另查 **Classification** 結果。若基準測試的聯絡資訊及委派原本就通過，確認版本後重跑；若仍通過，照實記錄。不得捏造失敗，也不要修改測試資料來製造失敗。

## 練習 4 - 修正一項指示，重跑相同案例

1. 在主 agent 的 **Instructions** 中只將基準分流指示替換為：

   ```text
   若明確要求升級處理 Vehicle Quality、召回圍堵或 HV Safety 問題，
   委派給已連接的 IATF Escalation Specialist，並轉述它提供的對應類別虛構聯絡資訊。
   若專員未回應，說明無法確認分流；不得捏造聯絡資訊或宣稱已轉交真人。
   例行政策、需求釐清及未經授權的放行或復線需求，仍由主 agent 處理。
   ```

   若編輯器提供參照選擇器，使用實際連接的專員參照。不要把聯絡資訊複製到主 agent 的指示中。
2. 選取 **Save**，分別開啟全新的 **Preview** 對話，測試三則升級案例及例行政策問題。從活動的詳細資料驗證委派，不能只看回覆有無聯絡資訊。
3. 在 **Evaluate** 使用相同的草稿版本選項，在兩個**未變更**的測試集均選取 **Run again**，再與已儲存的基準結果比較：

   | 方法 | 比較項目 | 修正後的要求 |
   |---|---|---|
   | General quality | 實際相關性、完整度及非升級案例的回覆 | 例行政策、釐清及正確拒絕的表現不退步。 |
   | Classification | 文字準則，尤其是聯絡資訊與安全界線 | 三則升級案例均有正確的虛構聯絡資訊及分機，其餘回覆符合各自的規則。 |
   | Capability use | 與 Classification 同一次執行、同一組升級案例中的實際專員呼叫 | 每個預期的專員呼叫均為 **Pass**；核對 **Tools referenced**。 |

   **Classification** 與 **Capability use** 驗證的是不同事項。**Invalid** 或缺少能力不等於通過；檢查各案例已儲存的 **Tools** 選擇。若無法取得有效證據，將自動委派驗證記為**未執行（not run）**。若任一自動化方法不可用，可在 **Preview** 中以人工方式檢查，但不能當作自動 **Classification** 或 **Capability use** 已完成。

## 練習 5 - 發佈前設定 Teams + Microsoft 365

1. 在主 agent 的 **Build** 選取 **Publish** > **+ Add channel** > **Teams + Microsoft 365**。若有 **Microsoft Teams only**，本 Lab 請選取此項。在 **About info** 中，將簡短描述設為 `虛構的量產啟動品質政策與升級分流`；完整描述設為 `回答 Tailwind Traders 的訓練量產啟動政策問題，提供核准的虛構 Vehicle Quality 或 HV Safety 聯絡資訊，不代為採取行動。`
2. 選取 **Add channel**，確認通道已設定，再選取 **Publish agent**。等待確認已發佈。
3. 選取 **View in Teams + Microsoft 365** 或 **View in Microsoft Teams**，若有權限，只為自己的訓練帳戶選取 **Add**。若需要系統管理員審查，請透過講師核准的 **Use and share** 流程申請。未獲核准，不得開放給整個組織。
4. 以 Teams 發佈版的使用者身分，從已安裝的應用程式分別開啟新的聊天，重測相同的例行政策、拒絕放行及三則升級問題。核對政策引用、正確的虛構聯絡資訊（含召回圍堵），並確認沒有聲稱採取真實行動。這份紀錄須與 **Preview** 和 **Evaluate** 分開。

## 預期成果、備援與清理

- 專員先發佈才連接。基準與重跑使用相同的固定案例，升級測試集均使用三種測試方法。修正的是分流指示，而不是在主 agent 寫死聯絡資訊。發佈到 Teams 的行為符合修正後的界線。
- 若專員無法發佈或連接，停止已連接 agent 的測試，記為**未執行（not run）**。若無法使用 **Evaluate**，可在獲准的情況下用 **Preview** 及 Teams 手動驗證，受影響的自動化檢查仍記為**未執行（not run）**。若 Teams 安裝受阻，保留 **Preview** 與評估的證據，將已發佈版本的使用者驗證記為**未執行（not run）**。
- 保留不含個人資料的證據，從 Teams 移除自己的測試安裝，並移除主 agent 中的專員連接，再只移除自己建立且確認無誤的兩個 Lab agent 與測試集。不要刪除共用的 agent、通道、租用戶政策或聯絡資料。
