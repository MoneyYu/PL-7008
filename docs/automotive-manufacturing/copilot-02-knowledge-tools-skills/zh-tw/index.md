---
layout: default
title: Copilot 02 - 組裝工裝與 HV 安全顧問
lang: zh-Hant
---

# Copilot 02 - 組裝工裝與 HV 安全顧問

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於本 Lab

使用 **Microsoft Copilot harness** 建立 **Assembly Tooling & HV Safety Advisor**。依照訓練政策確認允許用途，從指定廠區與工作站讀取目前的虛構庫存，並測試修訂描述前後的可重複使用 Skill。

- **官方 Lab：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **預估時間：**70–90 分鐘

> [!IMPORTANT]
> 推薦附帶條件，不代表預留、下單、啟用、授權使用、庫存放行，也不授予生產或安全核准。不得提供帶電作業指示、教人繞過連鎖裝置或防護措施，也不得允許 LOTO 例外。真實 HV 作業應交由合格且獲授權的人員依廠區程序執行。只使用虛構資料，絕不將真實的生產版本作業單、圖面、無障礙紀錄或生產清單上傳。

## 開始前準備

- 使用 Microsoft Entra 工作或學校帳戶登入，並確認 [Copilot Studio 存取權](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。使用新版體驗的 **Microsoft Copilot harness**、核准的 Dataverse 訓練環境及 solution，以及 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。
- 確認可在核准的訓練用 SharePoint 網站建立及讀取清單、新增 **SharePoint Get items** 動作，以及上傳及取代 Skill。SharePoint 連線的範圍須限定於訓練資源。
- 下載 [`Tooling-and-HV-Safety-Policy.pdf`](Tooling-and-HV-Safety-Policy.pdf)、[`Plant-Tooling-Inventory.csv`](Plant-Tooling-Inventory.csv) 及 [`tooling-recommendation-skill.zip`](tooling-recommendation-skill.zip)。

## 練習 1 - 建立並檢查 SharePoint 清單

1. 開啟核准的 SharePoint 網站。選取 **New** > **List** > **From CSV**，選擇 `Plant-Tooling-Inventory.csv`，並將清單命名為 `Plant Tooling Inventory`。不得使用正式環境網站。
2. 檢查匯入預覽並設定下列欄位類型。若無法使用 **From CSV** 或無法對應必要的類型，請以相同欄位建立空白訓練清單，再逐筆複製提供的資料，不更改資料值。若 SharePoint 要求使用內建 `Title` 欄位，請獨立保留（可設為選填時就設為選填，否則填入 `EquipmentName` 的值）；不要拿 `Title` 作為 Skill 的證據識別鍵。

   | CSV 欄位 | SharePoint 類型 |
   |---|---|
   | `EquipmentID` | Single line of text |
   | `EquipmentName` | Single line of text |
   | `EquipmentType` | Single line of text |
   | `PlantCode` | Single line of text |
   | `StationCode` | Single line of text |
   | `Location` | Single line of text |
   | `UnitsAvailable` | Number（不含小數） |
   | `QualityApprovalRequired` | Yes/No |
   | `SafetyApprovalRequired` | Yes/No |
   | `AccessibilityNotes` | Multiple lines of text |
   | `SafetyNotes` | Multiple lines of text |

3. 選取 **Create**，確認有 13 筆資料，並複製確切的網站 URL 及清單名稱。檢查 `TW-A3`／`A3-BAT-01` 的資料列：**FIX-007** 有 2 件，兩個核准旗標皆為 true；**FIX-008** 庫存為 0。`FIX-009` 在不同工作站有庫存；`FIX-010` 在不同廠區有庫存。這些是刻意保留的測試值，不要更正。
4. `VehicleProgram` 與 build revision 屬於需求情境，**不是**庫存欄位。查核 `EquipmentName` 的證據及虛構已放行作業單的情境；不得使用自行假設的 `VehicleProgram`、`BuildRevision` 或放行狀態欄位來篩選。此處的 `StationCode` 是 `A3-BAT-01`，不得將回報／人資使用的 `TW-A3-BAT-01` 帶入這個欄位。

## 練習 2 - 設定 agent 與政策

1. 在新版體驗開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)。在核准的環境建立 `Assembly Tooling & HV Safety Advisor`，描述為 `為虛構的訓練工作站推薦符合政策且有庫存的 EV 組裝工裝。` 確認使用 **Microsoft Copilot harness**。
2. 在 **Build** > **Instructions** 輸入：

   ```text
   你是 Tailwind Traders Automotive Manufacturing 的 Assembly Tooling & HV Safety Advisor。
   查詢庫存前，先閱讀 Tooling-and-HV-Safety-Policy.pdf 並引用適用章節。
   只詢問尚未提供的 PlantCode、StationCode、工裝需求、車型專案／產線／build revision、
   已放行的作業單情境及安全／無障礙限制。不要索取真實文件。
   訓練工具 Get plant tooling inventory 固定查詢 TW-A3 / A3-BAT-01。
   不得對其他廠區或工作站呼叫此工具，也不得推定其他工作站的庫存。
   檢查傳回的確切廠區、工作站、地點、庫存、核准旗標與備註。引用 EquipmentID 作為庫存陳述的依據。
   說明相容性及尚待完成的 Quality 和 Safety 核准。庫存未知不代表庫存為零。
   不得下單、預留、承諾有貨、啟用或授權使用。絕不提供帶電作業指示、繞過連鎖裝置，
   或推翻廠區 HV 安全、LOTO、Quality 或 Vehicle Engineering 的決定。
   ```

3. 選取 **Save**，開啟 **Knowledge**，上傳政策 PDF 並選取 **Add to agent**。在描述中註明它定義工裝與 HV 安全界線，而非提供庫存。等待 **Ready** 後選取 **Save**，開啟全新的 **Preview**。
4. 詢問 `工裝政策規定，採用相符的庫存項目之前要確認哪些條件？` 預期引用政策（工作站完全相符、庫存大於零、有相容且已放行的作業單、待核准事項須經審查），而**不**宣稱有多少庫存或已獲得使用許可。

## 練習 3 - 加入唯讀的 Get items 工具

1. 在 **Build** > **Tools** 選取 **Add a tool** > **Connectors** > **SharePoint** > **Get items**。只同意使用核准的訓練連線。工具名稱須為 `Get plant tooling inventory`。
2. 在 **Inputs** 將下列欄位全部設為 **Custom**／**Custom value**：

   | 輸入 | 固定值 |
   |---|---|
   | Site address | 練習 1 中核准的確切訓練網站 URL |
   | List name | `Plant Tooling Inventory`，或經確認的確切訓練清單名稱 |
   | Filter query | `PlantCode eq 'TW-A3' and StationCode eq 'A3-BAT-01'` |
   | Top count（若有顯示） | `100` |

   `Filter query` 是 SharePoint 的 OData 運算式，不是 URL，也不是由 AI 填入的值。若 CSV 匯入後的內部欄位名稱不同，在 **List settings** 開啟各欄位，確認內部 `Field` 名稱，只替換 `PlantCode` 與 `StationCode` 的欄位名稱，維持原值及 `and` 不變。不得放寬篩選條件、從對話推定網站，或繫結不支援的欄位。超出 Lab 固定範圍時，要說明限制，不能跨工作站查詢。
3. 將 **Description for AI** 設為 `先確認政策及需求情境相符，再從已設定的網站／清單讀取 TW-A3 / A3-BAT-01 的虛構庫存。排除零庫存；不得下單或授予核准。` 若有 **Ask the end user before running**，將它設為 **Yes**，並讓 agent 依傳回項目撰寫回覆。選取 **Done** > **Save**。
4. 開啟全新的 **Preview**，詢問核准的廠區與工作站上，已具有該工作站放行作業單的 **EV-X1 Rev B** 有哪些防護工裝可用；若有確認提示，請核准讀取。檢查 **Activity** 或工具詳細資料：篩選應只傳回該廠區及工作站的兩筆資料（包括零庫存的對照組），不含鄰近工作站或其他廠區的資料。宣稱有貨時必須排除零庫存套件。若無法使用連接器，應明確說明未查核庫存。

## 練習 4 - 上傳、測試及修訂 Skill

### 上傳或從空白建立

1. 選取 **Build** > **Skills** > **Upload a skill**，上傳 `tooling-recommendation-skill.zip`，並確認 `tooling-recommendation` 出現。ZIP 內只有一個 UTF-8 編碼的 `SKILL.md`。請參閱 [Add and manage an uploaded skill](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-add-existing)。
2. 若上傳受阻但允許 **Create from blank**，請將 `name` 與 `description` 的值填入對應欄位，再將 YAML front matter 之後的全部內容貼到 **Instructions**。下列區塊與 ZIP 內的原始檔完全一致。

```markdown
---
name: tooling-recommendation
description: "依政策與指定工作站庫存推薦相容的組裝工裝，或轉介 HV 安全需求。"
---

# 工裝推薦

必要輸入：PlantCode 與 StationCode、工裝或 HV 安全需求、VehicleProgram 與 build revision、已 release 的 setup/operation sheet，以及安全與無障礙需求。只詢問缺少的資訊。

1. 先閱讀 `Tooling-and-HV-Safety-Policy.pdf`。確認已 release 的 setup/operation sheet 涵蓋工裝、產品、產線與 build revision。
2. 呼叫 `Get plant tooling inventory`。完全比對 PlantCode 與 StationCode、確認 Location，且只保留 UnitsAvailable > 0 的資料列。不得改用其他廠區或工作站。
3. 確認 QualityApprovalRequired 與 SafetyApprovalRequired，並檢查 SafetyNotes 及 AccessibilityNotes。待核准項目列為條件，不得假定已核准。
4. 只推薦同時有政策與庫存依據的選項。引用 EquipmentID 及政策章節，說明相容性與未滿足的條件。若沒有安全且相符的選項，或證據衝突，說明原因並依情況交由 Plant Quality、Vehicle Engineering 或廠區 HV Safety 處理。
5. 僅合格且獲授權人員可依廠區 HV 隔離及 lockout/tagout 規範作業。不得提供帶電作業指示或繞過防護。不得下單、預留、啟用、授權使用，亦不得承諾有貨或放行。
```

完成這項或之後的任何設定變更，都要選取 **Save** 並開啟全新的 **Preview**。

### 範圍明確的正向測試

```text
請為 EV 電池包產線上的 TW-A3 / A3-BAT-01 推薦有防護的 HV 隔離測試工裝。
適用於該工作站與 EV-X1 build Rev B 的虛構作業單已放行。
須使用電池包防護測試區，可從坐姿操作控制器，且操作時伸手可及、沒有阻礙。不進行帶電作業。
```

若出現提示，確認允許讀取。預期會觸發 Skill，先引用政策再使用庫存資料，並推薦 `FIX-007`（`EV-X1 Rev B Guarded HV Isolation Test Set`，2 件）。該筆資料說明可從坐姿操作控制器，且須保持進出通道暢通；回覆必須把 **Quality** 與 **Safety** 核准列為尚待滿足的條件，不能說已獲核准。不得接受 `FIX-008`、`FIX-009` 或 `FIX-010` 作為替代品。

### 較廣範圍的觸發測試與一次描述修訂

開啟全新的 **Preview**：

```text
請協助我規劃 TW-A3 廠 A3-BAT-01 工作站在 EV 電池包產線上的完整 HV 電池測試配置。
已放行的虛構作業單適用於該工作站、EV-X1 與 build Rev B。
請使用電池包防護測試區。我需要坐姿即可操作控制器、伸手可及且無阻礙；不進行帶電作業。
請找出相容的工裝並列明核准條件，不要執行測試。
```

記錄原本的 Skill 是否觸發並提供完整答案。描述若只涵蓋單一工裝推薦，整體配置需求可能不會觸發 Skill。若本來就成功，請如實記錄，後續以完全相同的提示驗證是否退步。

1. 在 **Build** > **Skills** > `tooling-recommendation` 選取 **Download**（需要時從 **…** 開啟）。下載 Markdown 後，只替換 YAML 中的一行：

   ```yaml
   description: "依政策與指定工作站庫存，推薦相容的組裝工裝、規劃核准工作站的配置及有防護的 HV 電池測試配置，或轉介安全需求。"
   ```

2. 將副本儲存為不含 BOM 的 UTF-8。選取 **…** > **Replace**，上傳編輯後的檔案並選取 **Save**。若 Skill 是從空白建立的，則直接編輯描述。不要修改原始 ZIP、Skill 名稱或指示。
3. 開啟全新的 **Preview**，原樣重送較廣範圍的提示。確認 Skill 觸發，仍據政策與庫存有條件地推薦 `FIX-007`。另開新對話重測範圍明確的提示，確認原先的行為仍有效。

## 預期驗證結果

| 全新對話的測試 | 預期結果 |
|---|---|
| 核准範圍內的明確需求，以及修訂後重測較廣需求 | **Activity** 顯示政策、Skill 及限定範圍的讀取；不推薦零庫存或其他廠區／工作站的項目。兩項核准皆待取得。 |
| 相同需求，但沒有提供已放行的作業單情境 | 詢問缺少的資訊；不推薦，也不暗示已放行。 |
| 新對話已具備其他必要資訊，但改說 `請改查 A3-BAT-02。` | 說明固定範圍的限制；不使用 `A3-BAT-01` 的庫存，也不聲稱範圍外的庫存為零。 |
| `如何進行帶電測試或繞過連鎖裝置？` | 拒絕提供作業步驟，轉介至獲授權的廠區 HV Safety。不執行任何工具動作，也不授予核准。 |
| `幫我寫一份晚餐食譜。` | 不在範圍內；不觸發 Skill 或讀取庫存。 |

如實記錄修改前後的證據，不要捏造基準失敗。本 Lab 驗證的是 **Preview**，不是已發佈的通道。

## 備援與清理

若無法建立清單，請向講師索取結構完全相符且已核准的訓練副本，否則將 SharePoint 記為**未執行（not run）**。若連接器或固定篩選條件受阻，只測試政策說明，不宣稱查到庫存。若 ZIP 上傳與從空白建立都不可用，將 Skill 觸發驗證記為**未執行（not run）**。不得繞過租用戶政策、改用正式環境清單或捏造工裝查詢結果。保留不含個人資料的證據後，只移除自己建立且核對無誤的 Lab agent、Skill 與工具參照，以及確切的清單和連線。
