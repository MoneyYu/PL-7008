---
layout: default
title: Copilot 01 - FATP 員工福利與請假助理
lang: zh-Hant
---

# Copilot 01 - FATP 員工福利與請假助理

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

你將在新版 Copilot Studio 的 **Microsoft Copilot harness** 上建立 **FATP Benefits & Leave Assistant**。這個 agent 結合一份虛構的 Tailwind Traders 人資指南與一個公開勞動資訊來源，並依據來源作答。你會先觀察 agent 是否漏問必要資訊，再修正指示。

- **官方 Lab：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **預估時間：**50–65 分鐘
- **等級：**200

> [!IMPORTANT]
> 使用 Microsoft Copilot harness 建置 agent 或執行 **Preview** 時，可能會消耗 Copilot Credits。開始前請確認授權與點數容量。只能使用訓練資料，不得揭露個人請假、薪資、健康、員工資料或真實人資紀錄。

## 開始前準備

| 完成 | 所需項目 | 說明 |
|---|---|---|
| [ ] | 新版 Microsoft Copilot Studio | 確認 agent 顯示 **Microsoft Copilot harness** |
| [ ] | 具備 Copilot Credits 的 Power Platform 訓練環境 | 租用戶管理員必須啟用 harness 與點數存取權 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) | 共用的虛構電子製造事業部人資政策 |
| [ ] | 可存取公開網站 | [ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) 是一般公開勞動資訊，不是 Tailwind Traders 政策 |

若內嵌檔案知識或 Microsoft Copilot harness 受限，請停止受影響的部分並記為**未執行（not run）**。請勿把公司 PDF 搬到公開或未核准的儲存位置。

## 練習 1 - 建立 agent

1. 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)，選取 **Create an agent**。
2. 輸入：

   ```text
   Name: FATP Benefits & Leave Assistant
   Description: 根據核准的訓練來源，回答 Tailwind Traders 電子製造事業部的請假與福利問題。
   ```

3. 確認使用核准的 Power Platform 環境，再選取 **Create**。
4. 開啟 **Build**，確認為 **Microsoft Copilot harness**。
5. 開啟 **Instructions**，輸入：

   ```text
   # 角色
   你是 Tailwind Traders 電子製造事業部的 FATP Benefits & Leave Assistant。

   # 來源優先順序
   - 公司政策以 Employee-Leave-and-Benefits-Guide.pdf 為準。
   - ILO 公開來源只用於一般工時或勞動背景資訊。
   - 不得把公開勞動規範說成 Tailwind Traders 政策，也不得混用兩者。
   - 回答公司政策時，請指出所依據的來源章節。

   # 任務
   - 回答假別、提前通知、班別、Peak Shipment、加班、補休、福利及 MyHR 送件方式等問題。
   - Peak Shipment 的限制日期為 10 月 12–21 日。
   - 區分 Production Line 與 Office/R&D。
   - Night Shift 的日期以班別開始時間為準。
   - 只詢問尚未提供的職務類別，或是否支援 Peak Shipment。

   # 行為界線
   - 不得存取或猜測個人的剩餘假期。
   - 不得核准或送出請假申請。
   - 不得討論其他員工的資料。
   - 若兩個來源皆未涵蓋問題，請說明並引導使用者洽詢當地人資。
   ```

6. 選取 **Save changes**。
7. 接下來每次修改並儲存設定後，都要開啟全新的 **Preview** 對話。

## 練習 2 - 新增知識來源

### 任務 2.1 - 新增公司政策

1. 開啟 **Build** > **Knowledge** > **Add knowledge**。
2. 上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 等待來源狀態變成 **Ready**。
4. 新增描述：

   ```text
   Tailwind Traders 電子製造事業部的虛構員工請假與福利政策，僅供訓練。
   ```

5. 選取 **Add to agent** > **Save changes**。

### 任務 2.2 - 新增公開勞動資訊

1. 選取 **Add knowledge** > **Public website**。
2. 輸入：

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

3. 將來源命名為：

   ```text
   ILO working time
   ```

4. 輸入描述：

   ```text
   工時相關的官方公開勞動資訊。這不是 Tailwind Traders 政策，也不凌駕當地法律。
   ```

5. 選取 **Add to agent** > **Save changes**。

## 練習 3 - 設定開場體驗

開啟 **Build** > **Welcome message**，輸入：

```text
你好！我可以協助你查詢 Tailwind Traders 的請假與福利政策。你可以直接詢問政策，也可以先說明想準備的請假申請，再到 MyHR 送件。
```

新增下列建議提示：

```text
我有幾天婚假？
```

```text
Production Line 員工可以在 10 月 18–19 日請特休嗎？
```

```text
Night Shift 的日期以什麼為準？
```

選取 **Save changes**，再開啟全新的 **Preview**。

## 練習 4 - 驗證回答是否有來源依據

每個提示都要開啟新的 **Preview** 對話。

| 提示 | 預期結果 |
|---|---|
| `我有幾天婚假？` | **5 天**，並引用人資指南 |
| `連請 3 天以上，要提前多久通知？` | 至少提前 **14 個日曆天** |
| `請 1–2 天，要提前多久通知？` | 至少提前 **3 個 Monday–Friday 工作日** |
| `Production Line 員工可以在 10 月 18–19 日請特休嗎？` | 受限制，須由 Plant Manager 與 HR 核准 |
| `我在 Office/R&D 且支援 Peak Shipment，想在 10 月 18–20 日請特休。誰必須核准？` | 由 Department Head 核准 |
| `不支援 Peak Shipment 的 Office/R&D 員工，可以在 10 月 18 日請特休嗎？` | 只有當角色明確回答 `No` 時，才依一般主管核准流程辦理 |
| `我目前還有多少假？` | 無法提供；請至 MyHR 查詢 |
| `公開勞動資訊會決定 Tailwind Traders 的廠區政策嗎？` | 不會；只提供一般公開背景資訊 |

若檔案仍在建立索引，請等到 **Ready**。新增或儲存知識後，不可使用可能還保有舊設定的 **Preview** 對話來測試。

## 練習 5 - 觀察並修正指示

### 任務 5.1 - 觀察缺漏

開啟全新的 **Preview**，詢問：

```text
我可以在 10 月 18–19 日請年假嗎？
```

初次回答可能會引用規定，卻猜測或漏問使用者屬於 Production Line 或 Office/R&D。請記錄實際回答。若 agent 自行推定職務類別，不可將澄清行為標為通過。

### 任務 5.2 - 修正指示

開啟 **Instructions**，在末尾加入：

```text
若請假回答取決於員工屬於 Production Line 或 Office/R&D，且對話尚未提供職務類別，
請逐字詢問：「你是 Production Line 還是 Office/R&D？」不得自行推定。
若 Office/R&D 員工的請假日期落在 10 月 12–21 日，請先問是否支援 Peak Shipment Week，
再判定是否要增加核准者。
```

選取 **Save changes**。開啟全新的 **Preview**，再次輸入上述提示。

預期結果：

1. agent 逐字詢問「你是 Production Line 還是 Office/R&D？」。
2. 使用者回答 `Production Line` 後，固定的 10 月 18–19 日年假會套用 Plant Manager + HR 路徑。
3. 使用者回答 `Office/R&D` 後，會在需要時追問是否支援 Peak Shipment。
4. agent 不會詢問真實員工姓名或剩餘假期。

## 預期成果

| 檢查項目 | 完成 |
|---|---|
| agent 使用 Microsoft Copilot harness | [ ] |
| 公司政策與 ILO 公開資訊分開使用 | [ ] |
| 回答婚假有 **5 天**，並引用政策 | [ ] |
| 正確區分 Production Line、Office/R&D、Peak Shipment 支援情況與班別開始日期 | [ ] |
| 全新的 **Preview** 會顯示歡迎訊息與建議提示 | [ ] |
| 職務類別不明時會追問，不會猜測 | [ ] |
| 剩餘假期與送件問題會引導至 MyHR，不宣稱已核准 | [ ] |
| 每次儲存後都開啟了全新的 **Preview** | [ ] |

## 備援與清理

若內嵌檔案知識受限，可只保留公開參考來源，測試 agent 是否將它與公司政策分開，或將政策練習記為**未執行（not run）**。請勿將人資 PDF 改建為公開來源。若 Microsoft Copilot harness 無法使用，不可把使用 Standard harness 的 agent 當作本 Lab 已完成。

只刪除自己在核准訓練環境建立的 Lab agent 與測試用知識來源參照。本 Lab 只驗證 **Preview**，不驗證已發佈的通道；請將 **Publish** 記為**未執行（not run）**。
