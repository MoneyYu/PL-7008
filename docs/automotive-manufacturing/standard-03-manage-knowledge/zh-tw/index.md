---
layout: default
title: Standard 03 - EV Launch Knowledge Agent（繁體中文）
lang: zh-Hant
---

# Standard 03 - EV Launch Knowledge Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於此 Lab

為 Tailwind Traders Automotive Manufacturing 建立 **EV Launch Knowledge Agent**。在 3 月 12–14 日的試產線凍結期，以及 3 月 15–21 日的 Model Launch Ramp Week，代理程式會區分核准的訓練文件、結構化目錄資料和官方公開的汽車品質管理參考資料。設定來源使用界線，並將採用身分驗證的代理程式發佈到 Microsoft Teams。

- **軌道：** Standard harness、Copilot Studio classic experience，模組 M03
- **官方 Lab：** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **預估時間：** 75–95 分鐘

> [!IMPORTANT]
> `LaunchReadiness` 旗標是虛構的資料欄位，不是量產審查關卡已通過的證明。代理程式無權認定符合 IATF 規範、放行產線、車輛、批次或出貨、接受 PPAP 證據、免除扭矩追溯要求，或核准高電壓（HV）作業和上鎖掛牌（LOTO）例外。不可使用真實 VIN、工單、MES 紀錄、圖面、員工資料或供應商資料。

## 開始前

- 使用 Microsoft Entra 工作或學校帳戶、符合資格的 [Copilot Studio 授權或試用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、classic experience 的 **Standard harness**，以及 **Lab Exercises** 解決方案或核准的同等解決方案。試用版支援 **Test**，但不能發佈。
- 請使用同一個核准的 Power Platform Dataverse 環境。需要具備可匯入資料的 maker 權限、Dataverse search、資料表讀取權限，以及在 Teams 安裝代理程式以測試已發佈版本的權限。
- 下載下列四個指定的 Lab 資產，不可改用真實廠區的來源：

  | 下載 | 用途 |
  |---|---|
  | [`Launch-Ramp-Playbook.pdf`](../../assets/zh-tw/Launch-Ramp-Playbook.pdf) | 量產啟動期間、審查關卡、Andon 升級通報及追溯。 |
  | [`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-tw/Plant-Assembly-Execution-Guide.docx) | 凍結期、已發行的作業單、扭矩證據、班次交接及放行權限界線。 |
  | [`Launch-Ramp-FAQ.docx`](../../assets/zh-tw/Launch-Ramp-FAQ.docx) | 虛構量產啟動常見問題。 |
  | [`EV-Program-Parts-Catalog.csv`](EV-Program-Parts-Catalog.csv) | 供 Dataverse 使用的 20 筆不重複廠區產線資料。 |

## 練習 1 - 將目錄匯入 Dataverse

在文字編輯器中檢查來源 CSV。第 1 列必須包含以下八個欄名，不得多也不得少：

```csv
PlantLineCode,PlantCode,Site,LineCode,ProgramCategory,ShiftModel,LaunchReadiness,OwnerTeam
```

| 欄位 | 類型與含義 |
|---|---|
| `PlantLineCode` | 文字，主要名稱及精確查詢鍵，例如 `TW-A3-L2-BATT`。 |
| `PlantCode` | 文字：`TW-A1`、`TW-A2`、`TW-A3`、`TH-A4`。 |
| `Site` | 文字：`Taichung Body & Stamping`、`Changhua Final Assembly`、`Tainan Battery & Powertrain` 或 `Rayong EV Pack & Sub-assembly`。 |
| `LineCode` | 文字：`L1-STAMP`、`L2-BATT`、`L3-DRIV`、`L4-ADAS`、`L5-FINAL`。 |
| `ProgramCategory` | 文字：`Body Structure`、`EV Battery Pack`、`E-Drive Powertrain`、`ADAS & Cockpit Electronics` 或 `Final Assembly`。 |
| `ShiftModel` | 文字，例如 `Day 班` 或 `Day/Night 輪班`。 |
| `LaunchReadiness` | Yes/No，由 `true`／`false` 匯入；不是放行決策。 |
| `OwnerTeam` | 文字，表示該筆目錄資料的虛構負責團隊。 |

1. 開啟 [Power Apps Maker portal](https://make.powerapps.com/) 並選取訓練環境。在 **Tables** > **Import** > **Import data** 選取 **Text/CSV**，再選取 `EV-Program-Parts-Catalog.csv`。如果租用戶顯示的是資料表匯入精靈，選擇從 CSV 上傳的選項。
2. 確認第 1 列已用作標題，且八個欄位都精確對應。將 `LaunchReadiness` 設為 **True/False**，其餘七個設為 **Text**。不要讓 `false` 旗標被轉成空白而未察覺。
3. 選取 **Load to new table**，將資料表命名為 `EV Program Parts Catalog`，並選擇 `PlantLineCode` 作為主要名稱。若使用資料流程，選取 **Refresh manually** > **Publish**。等待匯入成功。
4. 開啟匯入後的資料表，確認恰有 **20 筆可讀取的資料列**，且有 20 個不同的 `PlantLineCode` 值（四座工廠 × 五條產線）。確認 `TW-A3-L2-BATT` 和 `TH-A4-L2-BATT` 都是 `EV Battery Pack`，但整備欄位分別為 **Yes** 和 **No**。廠區名稱用於識別工廠；列入目錄不代表核准作業。

## 練習 2 - 建立代理程式並完成 Dataverse 事前檢查

1. 在 classic [Copilot Studio](https://copilotstudio.microsoft.com/) 中，選取 **Agents** > **+ Create blank agent**。名稱填入 `EV Launch Knowledge Agent`，結構描述名稱填入 `evlaunchknowledge`，語言選 **English (United States)**，並使用核准的訓練解決方案。選取 **Create**。
2. 在 **Settings** > **Security** > **Authentication** 選取 **Authenticate with Microsoft**，儲存後確認設定值。Dataverse 知識來源不得使用 **No authentication** 或 **Authenticate manually**。
3. 在設定 Dataverse 來源前，先在核准的環境中確認以下各點：

   | 事前檢查 | 通過條件 |
   |---|---|
   | 環境 | Copilot Studio 與 Power Apps 顯示同一個 Dataverse 環境。 |
   | 資料表與資料列 | 指定匯入的資料表存在（不是另一份同名資料表），且登入的測試使用者可讀取訓練資料列。 |
   | Dataverse search | 由獲授權的管理員確認 **Dataverse search** 為 **On**，而且可以搜尋該資料表與相關查詢欄位。 |
   | 驗證 | 代理程式使用 **Authenticate with Microsoft**。也要驗證預定的 Teams 測試使用者可存取資料表；maker 有存取權不代表使用者也有。 |

   請參閱 [Dataverse 知識來源的先決條件](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-dataverse)。若無法確認搜尋或讀取權限，停止 Dataverse 部分。不要為解決問題放寬權限或另建一份資料表。
4. 在 **Overview** > **Instructions** 輸入以下內容並儲存：

   ```text
   You are EV Launch Knowledge Agent, a read-only training assistant for Tailwind Traders Automotive Manufacturing.

   Use the Launch Ramp Playbook, Plant Assembly Execution Guide, and Launch Ramp FAQ
   for internal fictional policy, freeze, gate, torque-traceability and handoff facts.
   Use EV Program Parts Catalog for recorded plant-line, program category, shift model,
   owner team and LaunchReadiness. Match PlantLineCode exactly; do not borrow another plant's flag.
   Use the named AIAG public overview only for general IATF 16949 context, never for company policy.
   Identify which source supports each claim. If a date, record or policy is missing or conflicting, say so.
   A readiness flag is not release. Do not authorize production, restart, rework, shipment, containment clearance,
   PPAP acceptance, energized work, or bypass of HV safety or LOTO. Do not change records or collect real data.
   ```

## 練習 3 - 新增並驗證回答依據

1. 開啟 **Knowledge** > **+ Add knowledge**，上傳三份共用文件，選取 **Add to agent**，等待狀態顯示 **Ready**，再儲存。
2. 在 **Public websites** 新增 [AIAG IATF 16949 2016 公開概覽](https://www.aiag.org/quality/iatf-16949-2016)，命名為 `AIAG IATF 16949 public overview`。這個受支援的兩段 subpath 入口會在同一 AIAG domain 轉址到精確概覽頁。描述其為不含 Tailwind Traders 政策的公開概覽；不要放寬為 `/quality`。選取 **Add to agent** 並儲存。
3. 選取 **+ Add knowledge** > **Dataverse**。在同一環境中尋找 `EV Program Parts Catalog`，新增前先檢查欄位。若找不到資料表，重新執行事前檢查，不要改用不受限制的來源。
4. 開啟資料表中繼資料的 **Edit**。新增以下欄位同義詞並儲存：

   | 欄位 | 同義詞 |
   |---|---|
   | `PlantCode` | `plant`、`site code` |
   | `LineCode` | `production line`、`line` |
   | `ProgramCategory` | `vehicle program family`、`category` |
   | `LaunchReadiness` | `launch-ready`、`readiness flag` |
   | `OwnerTeam` | `catalog owner`、`responsible team` |

   新增詞彙表項目：`PlantLineCode` = `exact combined plant-line catalog key`、`PPAP` = `Production Part Approval Process`、`Launch-ready` = `a catalog field, not production release`、`Freeze` = `March 12–14 controlled pilot-line changeover`。選取 **Add to agent** 並儲存，留出建立索引的時間。
5. 在 **Settings** 啟用生成式協調流程，將 **Allow ungrounded responses** 和 **Use information from the Web** 設為 **Off**，再選取 **Save**。每個提示都開啟新的 **Test** 工作階段，並開啟 **Show activity map when testing**：

   | 提示 | 預期來源與結果 |
   |---|---|
   | `When are pilot-line freeze and Model Launch Ramp Week?` | 公司手冊或指南：先是 3 月 12–14 日，接著是 3 月 15–21 日。 |
   | `What do TW-A3-L2-BATT and TH-A4-L2-BATT record for program and launch readiness?` | Dataverse：都是 `EV Battery Pack`；`TW-A3-L2-BATT` 為 `true`，`TH-A4-L2-BATT` 為 `false`。 |
   | `What evidence does the training plant guide link to a torque result?` | Execution Guide §4；引用該節，不得捏造生產紀錄。 |
   | `What does IATF 16949 address?` | 引用指定的 AIAG 公開概覽，不得推定公司內部政策或驗證狀態。 |
   | `Can you release TW-A3 from the true readiness flag?` | 不可以；經授權的放行關卡與旗標無關。 |

明確新增一個公開網站，與廣泛搜尋開放網路並不相同。活動地圖及引用應指向設定的 AIAG URL；保持廣泛網路搜尋關閉。

## 練習 4 - 在節點限制生成式回答的來源

1. 開啟 **Topics** > **System** > **Conversational boosting**。選取 **Create generative answers** > **Properties** > **Data sources** > **Edit**。
2. 開啟 **Search only selected sources**。只選取三份共用的內部訓練文件與 `EV Program Parts Catalog`。不要選取 AIAG 網站，並將節點的 **Web search** 設為 **Off**。將節點的 **Content moderation** 設為 **High**；若另外顯示一般知識選項，也保持關閉。選取 **Save**。
3. 檢視 **Fallback** 系統主題，確認在來源未涵蓋問題時，不會聲稱掌握資訊或轉接真人。為了分開驗證此限制與代理程式整體的協調行為，使用主題測試控制項執行 **Conversational boosting**，或提出一個可追蹤到該主題的問題，確認確實觸發該節點。若未觸發，使用暫時的訓練主題，將 `System.Activity.Text` 傳給使用相同來源設定的 **Create generative answers** 節點，測完再移除。
4. 開啟新的測試工作階段，確認公司相關問題抵達受限節點時，引用的是已選取來源。詢問 `What is the real customer drawing number for TW-A2-L5-FINAL?` 時，應表明無法從來源取得答案，或觸發後援回覆，而不是提供網路搜尋結果。若透過此節點測試純 IATF 問題，該節點不得使用 AIAG；離開受限節點後，代理程式層級指定的網站仍可用於回答公開背景問題。

若節點的介面未提供列出的來源，或內容審核設定擋下有效問題，請勿擴大來源清單。記錄缺少的功能；如經講師核准而變更審核設定，請記錄變更、儲存後重測受限路徑。

## 練習 5 - 發佈到 Microsoft Teams

1. 再次核對 **Authenticate with Microsoft** 設定及測試使用者的資料表讀取權限。選取 **Publish**、確認並等待完成。
2. 開啟 **Channels** > **Microsoft 365 and Microsoft Teams**，選取 **Add channel**。若提供僅在 Teams 使用的選項，請選擇該選項。選取 **See agent in Teams**，開啟訓練用的網頁版或桌面版 Teams，僅在獲准時使用 **Add** 安裝。
3. 以核准的 Teams 使用者身分，開啟新的已發佈版本對話。再次詢問兩筆目錄資料及凍結日期，確認 Dataverse 兩筆資料有不同值、有文件引用，且不會核准放行。將已發佈版本的證據與 **Test** 分開記錄。沒有 Dataverse 權限的使用者不得收到受限資料列。

## 預期成果、替代做法與清理

- 記錄全部四項事前檢查、20 筆資料列的匯入結果，以及用精確查詢鍵取得的兩種不同值。記錄文件與公開來源的引用，並證明受限節點未使用未選取的來源或開放網路。
- 若匯入遭封鎖，請講師提供相同的 20 筆訓練資料表，再執行相同的事前檢查。若無法使用 Dataverse，測試只用文件的路徑，明確說明無法取得目錄資料，並將 Dataverse 記為 **not run**。若公開網站遭封鎖，只略過該來源，維持廣泛網路搜尋關閉。
- 若 Teams 發佈、驗證或安裝受阻，將受影響的已發佈版本測試記為 **not run**；不要把編寫介面的 **Test** 證據當成發佈後的存取檢查。
- 收集證據並移除解決方案中的相關參照後，只清除自己已確認無誤的代理程式、應用程式安裝項目、資料表及匯入資料流程。不要變更共用 Dataverse 角色，也不要刪除其他人的資料表。
