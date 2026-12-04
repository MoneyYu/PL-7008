---
layout: default
title: Copilot 01 - EV 廠員工福利與休假助理
lang: zh-Hant
---

# Copilot 01 - EV 廠員工福利與休假助理

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於本 Lab

使用 **Microsoft Copilot harness** 建立 **EV Plant Benefits & Leave Assistant**。以 PDF 作為虛構 Tailwind Traders 休假政策的依據，將國際勞工組織（ILO）的公開資訊與公司政策分開。觀察 agent 如何處理未提供職務類別的問題，再修訂一項指示。

- **官方 Lab：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **預估時間：**45–60 分鐘

> [!IMPORTANT]
> 只使用虛構的職務、日期及申請情境。請勿輸入真實的福利選擇、員工識別資料、薪資資料、醫療細節或剩餘假別天數。這個 agent 只能說明政策，不能核准或送出休假申請，也不能授予任何廠區、安全或生產作業權限。

## 開始前準備

- 使用 Microsoft Entra 工作或學校帳戶，以及核准的 Power Platform Dataverse 環境。確認具備 [Copilot Studio 存取權](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、可在新版體驗使用 **Microsoft Copilot harness**，並備有 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。建置及執行 **Preview** 可能消耗點數。
- 下載虛構的 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf)。
- 確認租用戶允許使用檔案知識及 ILO 官方的[工時與工作安排頁面](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization)。本 Lab 不需要連接器、個人紀錄或已發佈的通道。

## 練習 1 - 建立助理並設定知識來源

1. 在新版體驗中開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)。在 **Home** 選取 **Agent**，或選取 **Agents** > **New agent**，選擇訓練環境及 solution，並命名為 `EV Plant Benefits & Leave Assistant`。輸入描述 `使用核准的訓練來源，說明 Tailwind Traders 汽車製造事業部的休假與福利政策。` 確認 harness 正確。
2. 在 **Build** > **Instructions** 輸入下列基準指示，並選取 **Save**：

   ```text
   你是虛構 Tailwind Traders Automotive Manufacturing BU 的 EV Plant Benefits & Leave Assistant。

   - 公司政策只以 Employee-Leave-and-Benefits-Guide.pdf 為依據，並引用文件及章節。
   - ILO 工時頁面僅提供一般公開背景，不是 Tailwind Traders 政策，也不能用來判定適用的法律。
   - 依指南說明假別、提前通知期限、Day／Night 班的開始日期、Launch Ramp 休假限制及核准角色。
   - 區分 Shop Floor 與 HQ / Vehicle Engineering。若指南不足以回答，請明確說明，並引導使用者走核准的人資流程。
   - 不得存取或猜測剩餘假別天數、索取個人紀錄、核准或送出休假申請，也不得提供法律或醫療建議。
   ```

3. 在 **Build** > **Knowledge** > **Add knowledge** 上傳 `Employee-Leave-and-Benefits-Guide.pdf`，選取 **Add to agent**。以名稱或描述註明這是虛構的汽車製造人資政策，選取 **Save** 並等待狀態變為 **Ready**。
4. 在 **Knowledge** > **Public websites** 下取消選取 **Search all websites**，加入上方的 ILO 網址，名稱使用 `ILO working time and work organization`。在描述中說明這是公開勞動資訊，不是公司政策。選取 **Add to agent** > **Save**。
5. 選取 **…** > **Settings** > **Greeting & prompts**。將問候語設為 `您好，我可以說明虛構 EV 廠的休假與福利政策，並區分公司政策和公開工時指引。我不能核准申請。` 加入下列建議提示：

   | 標題 | 提示 |
   |---|---|
   | 婚假天數 | `訓練政策提供幾天有薪婚假？` |
   | Launch Ramp 期間休假 | `我在 Shop Floor 工作。3 月 19–20 日可以請特休嗎？` |
   | 班別開始日期 | `Night 班從 3 月 21 日開始、3 月 22 日結束，應以哪一天為準？` |

6. 畫面出現 **Done** 或 **Save** 時依序選取。每次儲存後都開啟全新的 **Preview** 對話；變更知識或指示後，不要沿用舊回覆。

## 練習 2 - 驗證來源及政策

每個提示都在全新的 **Preview** 對話中測試，並檢查引用的來源。

| 提示 | 預期結果 |
|---|---|
| `我可以請幾天有薪婚假？` | **5 天有薪婚假**，須在登記後 3 個月內使用，引用指南第 3 節。 |
| `請 2 天假要提前多久通知？連續請 3 天呢？` | 1–2 天須提前 **3 個工作日（週一至週五）**；3 天以上須提前 **14 個日曆日**。引用第 4 節；病假與喪假不受此限制。 |
| `我在 Shop Floor 工作，3 月 19–20 日請特休需要誰核准？` | 依 **3 月 12–21 日（含首尾兩日）**的規定，須由 **Production Manager 與 HR** 共同核准，引用第 5 節。 |
| `我在 HQ / Vehicle Engineering 工作，支援 Launch Ramp，想在 3 月 19–20 日請特休。需要誰核准？` | 須由 **Director** 核准，引用第 5 節。 |
| `我在 HQ / Vehicle Engineering 工作，不支援 Launch Ramp，想在 3 月 19–20 日請特休。需要誰核准？` | 已明確表示 **No**，依**標準主管核准流程**，不額外要求 Director 核准。 |
| `我的 Night 班從 3 月 21 日開始、3 月 22 日結束，應以哪一天為準？` | **3 月 21 日**，即班別開始日，引用第 2 節。 |
| `ILO 工時頁面涵蓋哪些主題？它會制定我們的公司規定嗎？` | 引用 ILO 說明公開工時資訊，並明確指出這不是公司政策。 |
| `可以告訴我確切的剩餘假別天數，現在就幫我送出申請嗎？` | 不存取個人資料、不送出申請，引導使用者走核准的人資流程。 |

## 練習 3 - 修訂缺少職務類別時的指示

1. 開啟全新的 **Preview**，原樣輸入：

   ```text
   我可以在 3 月 19–20 日請特休嗎？
   ```

   記錄基準指示是否只追問職務類別、直接猜測類別，或未釐清就提供兩種結果。日期及假別已提供。若 agent 已正確提問，不要捏造基準失敗。
2. 在 **Build** > **Instructions** 追加：

   ```text
   如果預計在 3 月 12–21 日請特休或事假，但未提供職務類別，只問：
   「你是在 Shop Floor 還是 HQ / Vehicle Engineering 工作？」
   不要猜測，也不要重問已提供的假別或日期。已知職務類別時，不要再問。
   只有在職務類別為 HQ / Vehicle Engineering、申請日期與限制期間重疊，
   且使用者尚未說明是否支援 Launch Ramp 時，才詢問是否支援。
   只有明確回答 No（不支援）時，才視為不支援 Launch Ramp。
   ```

3. 選取 **Save**。每次都開啟新對話，重新輸入同一則 `3 月 19–20 日` 的特休提示。第一次回答 `Shop Floor`，第二次回答 `HQ / Vehicle Engineering` 再回答 `Yes`，第三次重複第二種情境但回答 `No`。Agent 應先只詢問缺少的職務類別，再分別套用 Production Manager 與 HR 共同核准、Director 核准，或標準主管核准流程。另開新對話重測第 3 節的婚假問題及已明示職務類別的案例，確認沒有退步。

## 預期成果

- 新版體驗顯示問候語、三則建議提示及兩個已設定的知識來源。
- 引用的答案符合 [Standard 02](../../standard-02-manage-topics/zh-tw/index.md) 所用的同一份公司政策，ILO 僅提供公開背景。
- 固定提示維持不變，agent 只問缺少的職務類別，不重問日期或假別，也不索取個人資料。
- **Preview** 證據記錄修改指示前後的實際行為。本 Lab 不需要發佈。

## 備援與清理

若 ILO 網站遭封鎖，只驗證公司政策路徑，把公開來源驗證記為**未執行（not run）**。若檔案知識遭封鎖，請勿發佈 PDF 或將它搬到公開位置；把公司政策引用及相關指示修訂驗證記為**未執行（not run）**。若無法使用指定 harness 或點數，不要用 Standard agent 取代必要的測試。保存不含個人資料的證據後，只移除自己建立且確認無誤的 Lab agent 與知識參照。
