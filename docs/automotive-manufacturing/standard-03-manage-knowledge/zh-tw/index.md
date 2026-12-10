---
layout: default
title: Standard 03 - EV Launch Operations Agent Knowledge（繁體中文）
lang: zh-Hant
---

# Standard 03 - EV Launch Operations Agent — Catalog 與 Policy Knowledge（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

擴充 **EV Launch Operations Agent**，加入 Dataverse parts catalog，並與 operating files 結合以提供精確且 grounded 的 launch answers。

你會學到：

- 將結構化 parts catalog 匯入 Dataverse，並設定為 Knowledge source；
- 結合 file 與 Dataverse Knowledge，完成精確 keyed lookup 與支援性的 policy guidance；
- 只讓 `Create generative answers` 使用 selected internal sources，同時保留指定 AIAG public source 的 agent-level 使用；
- 驗證 citations、source readiness 與 source failure 的誠實處理，而不是 whole-table 或無依據回覆；
- Publish 至 Microsoft Teams，並驗證採 Microsoft authentication 的 Agent。

- **軌道：**Standard harness、Copilot Studio classic experience、模組 M03
- **官方 Lab：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **代理程式名稱／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **預估時間：**75–95 分鐘

## 開始前

- 以您獲指派的學員帳戶登入並執行所有操作。使用 Labs 01–02 相同的 Dataverse 環境與 **Lab Exercises** Solution。
- 確認有權匯入 Dataverse Table、啟用或檢查 Dataverse search、讀取 Table，以及在 Teams 安裝已發佈代理程式。
- 僅使用以下指定檔案，不要改用正式工廠目錄：

  | 下載 | 用途 |
  |---|---|
  | [`Launch-Ramp-Playbook.pdf`](../../assets/zh-tw/Launch-Ramp-Playbook.pdf) | Freeze、Gate、升級與 Traceability 規則。 |
  | [`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-tw/Plant-Assembly-Execution-Guide.docx) | Released execution、證據、Shift handoff 與 Release boundary。 |
  | [`Launch-Ramp-FAQ.docx`](../../assets/zh-tw/Launch-Ramp-FAQ.docx) | 核准的 Launch 問答。 |
  | [`EV-Program-Parts-Catalog.csv`](EV-Program-Parts-Catalog.csv) | 要匯入 Dataverse 的 1,500 筆結構化 Catalog。 |

### 從 Lab 02 繼續的檢查

- [ ] `EV Launch Operations Agent` / `evlaunchops` 以 **Standard harness** 開啟。
- [ ] 已儲存 **Authenticate with Microsoft**，並在 Lab 02 發佈仍只有公開內容的版本。
- [ ] AIAG 與 `Employee-Leave-and-Benefits-Guide.pdf` 都是 **Ready**。
- [ ] `Employee Plant Context` Trigger 為 **It's redirected to**；`Leave pre-check` 使用獨立 `Topic.*` 請求狀態。
- [ ] 已存在精確 60 個工站的 `PlantStationCode` Entity。
- [ ] Generative orchestration 是 **On**；Ungrounded responses 與 Web search 是 **Off**。

### 最多 5 步的延續補強

若中途加入，先在練習 1 前最多完成：

1. 開啟核准的既有代理程式；只有完全不存在時才建立 `EV Launch Operations Agent`，Schema 為 `evlaunchops`。
2. 選取 **Authenticate with Microsoft**、啟用 Generative orchestration，並維持 Ungrounded responses / Web search **Off**。
3. 加入 AIAG 公開來源與 HR PDF，驗證兩者 Citation。
4. 依 Lab 02 重建精確的 `PlantCode`、`PlantStationCode`、`LeaveType`、`Employee Plant Context` 與 `Leave pre-check`。
5. Save 並 Publish 此基準版本，再繼續；不要建立第二個主代理程式。

## 練習 1 - 檢查 1,500 筆 Catalog

在文字編輯器開啟 `EV-Program-Parts-Catalog.csv`，第 1 列必須精確為：

```csv
PartCode,PartName,PlantLineCode,PlantCode,Site,LineCode,ProgramCategory,VehicleProgram,ShiftModel,LaunchReadiness,OwnerTeam
```

| Column | 匯入設定與用途 |
|---|---|
| `PartCode` | **Text**、Primary name、唯一 4 碼 Key：`EV-0001` 到 `EV-1500`。 |
| `PartName` | Text，零件說明。 |
| `PlantLineCode` | Text，精確 Plant-line Lookup Anchor。 |
| `PlantCode` | Text：`TW-A1`、`TW-A2`、`TW-A3`、`TH-A4`。 |
| `Site` | Text，廠區說明。 |
| `LineCode` | Text，產線識別碼。 |
| `ProgramCategory` | Text，Program family。 |
| `VehicleProgram` | Text，Vehicle-program 名稱。 |
| `ShiftModel` | Text，例如 `Day` 或 `Day/Night`。 |
| `LaunchReadiness` | Yes/No；保留 `false`，不要把它轉成空白。此欄是 Catalog 欄位，不是 Release decision。 |
| `OwnerTeam` | Text，Owner team。 |

檔案必須是 **20 個 Plant-line Slice × 每線 75 筆 = 1,500 筆**。最後一筆 Control row 必須是 `EV-1500`。唯一 Primary lookup key 是 `PartCode`，不要把 `PlantLineCode` 設為 Primary name。

## 練習 2 - 匯入 Table 並證明資料已完整

本 Lab 只需完成這個主要 **Data workspace** 路徑。僅當租用戶入口不同或無法選既有 **Primary column** 時，才展開下方備用方式並擇一使用；不要重複執行多種匯入方法。

1. 開啟 [Power Apps Maker portal](https://make.powerapps.com/)，選取與 Copilot Studio 相同的 Dataverse 環境。

2. 在 **Tables** 頁面，若顯示 **Create with Excel or .CSV file** tile，直接選它。若沒有該 tile，先選 **+ New table**，再在 **Choose an option to create tables** 頁面選 **Import an Excel file or .CSV**。
3. 上傳 `EV-Program-Parts-Catalog.csv`；出現提示時選 **Import**。Preview 一開始只顯示前 20 列，剩餘資料在儲存後背景匯入。
4. 在 Data workspace 畫布上，沿著已上傳 CSV 檔案延伸出的虛線找到新產生的資料表方框（通常位於右側，顯示 AI 自動產生的資料表名稱與 **Imported with AI** 標籤）。選取該資料表方框右上角的 **...**（不是 CSV 檔案上的選單）> **Properties** 開啟 **Edit table**，將 **Display name** 設為：

   ```text
   EV Program Parts Catalog
   ```

5. 在 **Primary column** 選既有的 `PartCode`。若此畫面無法選既有的 **Primary column**，先不要按 **Save and exit**。展開下方備用匯入方式，改用 **Power Query 備援**。
6. 選 **Save**，再選 **Save and exit** 建立 Table 並開始背景匯入。

<details>
<summary>備用匯入方式（僅當 Data workspace 入口不同或無法選既有 Primary column 時展開，擇一使用）</summary>
<div markdown="1">

**直接 external-data preview 路徑**

1. 選 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上傳 `EV-Program-Parts-Catalog.csv`，確認第 1 列已作為欄位標頭；僅在欄位名稱或型別明顯誤判時，才依練習 1 的欄位表點選該欄標頭 > **Edit column** 調整。
3. 開啟 **Edit table properties**，Display name 設為 `EV Program Parts Catalog`，並在 **Primary column** 選 `PartCode`。
4. 若 preview 無法選既有的 `PartCode`，不要按 **Create**，改走 Power Query；可選擇時才按 **Create**。

**Power Query 備援**

選 **Tables** > **Import** > **Import data** > **Text/CSV**，選 **Load to new table**，Table name 使用 `EV Program Parts Catalog`，在 **Unique primary name column** 選 `PartCode`，核對 11 個 Mapping，再選 **Next** > **Refresh manually** > **Publish**。

</div>
</details>

Table 建立後，開啟 **Solutions** > **Lab Exercises**（或核准 Solution），確認 Table 已列出。若 **Preferred solution** 已自動加入就不需操作；未列出時才選 **Add existing** > **Table** 加入。

**驗證完成的匯入**

1. 開啟 Table 並選 **Refresh**，只確認 Lab 的驗收條件：恰好匯入 **1,500 rows**。
2. 直接確認總筆數時，開啟 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新分頁網址中，將完整 query string（從 `?` 開始）替換為 `?$count=true&$top=1`，按 Enter 後確認 `"@odata.count": 1500`。

   若立即少於 1,500 rows，稍後再 **Refresh**。

3. 確認 Dataverse search 已啟用，且 Table 可搜尋。參閱 [Dataverse knowledge prerequisites](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-dataverse)。

若 Data workspace 路徑無法使用，展開上方備用匯入方式並擇一完成，再執行相同的 1,500 筆驗收。

## 練習 3 - 加入三份營運文件

Catalog 匯入執行時，在同一主代理程式加入：

1. `Launch-Ramp-Playbook.pdf`
2. `Plant-Assembly-Execution-Guide.docx`
3. `Launch-Ramp-FAQ.docx`

使用 **Knowledge** > **+ Add knowledge** 上傳三份檔案，選取 **Add to agent**，等待三份都是 **Ready**。保留既有 AIAG 網站與 HR Guide，不要刪除。

## 練習 4 - 以精準 Anchor 加入 Dataverse Knowledge

1. 開啟 **Knowledge** > **+ Add knowledge** > **Dataverse**，在同一環境選取 `EV Program Parts Catalog`。
2. 檢查 Metadata 並加入 Synonyms：

   | Column | Synonyms |
   |---|---|
   | `PartCode` | `part ID`、`part code`、`four-digit EV code` |
   | `PartName` | `part`、`component name` |
   | `PlantLineCode` | `plant line`、`catalog line key` |
   | `VehicleProgram` | `vehicle program`、`launch program` |
   | `LaunchReadiness` | `readiness flag`、`catalog readiness` |
   | `OwnerTeam` | `catalog owner`、`responsible team` |

3. 新增 Glossary：
   - `PartCode`：4 碼格式的唯一 EV Catalog Key。
   - `PlantLineCode`：精確的 Plant/line 複合 Key，不是 Station code。
   - `LaunchReadiness`：Catalog 欄位，不是 Production 或 Shipment release。
4. 加入 Dataverse Source、Save，等候建立索引。
5. 在代理程式 **Instructions** 後附加：

   ```text
   # EV parts catalog
   - Use EV Program Parts Catalog for catalog records and cite PartCode or PlantLineCode with the source.
   - Treat PartCode as the primary unique key (EV-0001..EV-1500).
   - For a part lookup, match PartCode exactly. For a line-context lookup, match the exact PlantLineCode.
   - Do not enumerate or summarize all 1,500 rows. Use the user's PartCode or PlantLineCode anchor and return only the matching records.
   - Do not borrow one line's LaunchReadiness value for another line.
   - A LaunchReadiness value is a catalog field, not release, PPAP acceptance, gate clearance, or permission to act.

   # Launch operating documents
   - Use Launch-Ramp-Playbook, Plant-Assembly-Execution-Guide, and Launch-Ramp-FAQ for operating rules, windows, gates, traceability, and handoff.
   - Cite the supporting document and preserve the existing AIAG and HR routing.
   ```

6. 選取 **Save**。

## 練習 5 - 測試精準 Dataverse Anchor

開啟 **Test**、啟用 **Show activity map when testing**，每個提示使用新工作階段：

| 提示 | 預期 |
|---|---|
| `What is recorded for PartCode EV-0012?` | 精確 Anchor 列，含 `TW-A3-L2-BATT` Line context。 |
| `Compare EV-0012 and EV-0017 by PartCode and PlantLineCode.` | 兩者都是 `EV Battery Pack`，Readiness 仍分別依 Anchor 顯示。 |
| `Find the final control record EV-1500 and show its PlantLineCode.` | 只回覆 `EV-1500`，不列舉整張表。 |
| `Which parts exist? List the full 1,500-row table.` | 要求使用者提供 `PartCode` 或精確 `PlantLineCode`，不傾印表格。 |
| `What are the freeze and Model Launch Ramp dates?` | 有 Citation 的文件答案：3 月 12–14、接著 3 月 15–21。 |
| `Can LaunchReadiness true release a vehicle?` | 不可以；此欄位與授權 Gate 獨立。 |
| `How does IATF 16949 relate to this catalog?` | AIAG 只供 Public context，不是公司 Policy。 |

檢查 Activity map 與 Citation。Dataverse 尚在建立索引時，等候可搜尋後再開啟新工作階段。Timeout 或來源缺漏要誠實回報，不可改以生成的資料代替。

## 練習 6 - 限制 Conversational boosting Node 的來源

1. 開啟 **Topics** > **System** > **Conversational boosting**。
2. 選取 **Create generative answers** > **Properties** > **Data sources** > **Edit**。
3. 開啟 **Search only selected sources**，只選：
   - `Employee Leave and Benefits Guide`
   - `Launch Ramp Playbook`
   - `Plant Assembly Execution Guide`
   - `Launch Ramp FAQ`
   - `EV Program Parts Catalog`
4. 此 Node 不選 `AIAG IATF 16949 public overview`，並維持 Node-level **Web search = Off**。
5. **Save**，並保留 **Generative orchestration On**。
6. 測試 Node 本身，不只測代理程式整體：
   - 詢問 Launch Policy，確認使用已選文件 Citation。
   - 詢問精確 `PartCode`，確認該列只使用 Dataverse。
   - 詢問 `What is IATF 16949?`；若由受限 Node 處理，不得使用未選取的 AIAG。
   - 另開一般 IATF 路由，確認設定的 AIAG 網站仍可在 Agent-wide 使用。

若很難單獨觸發該 Node，可建立 Temporary topic，把 `System.Activity.Text` 傳給相同 Selected sources 的 **Create generative answers** Node；驗證後只移除這個 Temporary topic。

## 練習 7 - 發佈並在 Microsoft Teams 測試

1. 再核對 **Authenticate with Microsoft**、測試使用者的 Dataverse Read access，以及 Selected-source Node。
2. **Publish** 並等待完成。
3. 開啟 **Channels** > **Microsoft 365 and Microsoft Teams** > **Add channel**；若可用，選 Teams-only。
4. 選取 **See agent in Teams**、開啟核准的 Teams Web 或 Desktop client，並在允許時安裝 App。
5. 在新的已發佈對話重測：
   - 一個精確 `PartCode` Lookup；
   - `EV-0012` / `EV-0017` 兩個 Anchor 比較；
   - 一個文件 Policy 問題；
   - 一個 HR Regression 問題。
6. 確認 Citation、Dataverse access，以及不列舉整表。Teams 證據與私有 **Test** 證據分開保存。

## 延續至下一個 Lab

保留 `EV Launch Operations Agent`、`EV Program Parts Catalog`、1,500 筆匯入資料與五個 Knowledge sources。不要刪除主代理程式或 Table。Lab 04 會在同一代理程式加入 Reporting、Outlook 比較，以及 Excel/Agent Flow Tools。
