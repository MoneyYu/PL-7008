---
layout: default
title: Copilot 02 - 加入 FATP Fixture Knowledge、Tool 與 Skill (繁體中文)
lang: zh-Hant
---

# Copilot 02 - 加入 FATP Fixture Knowledge、Tool 與 Skill (繁體中文)

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

延續 Copilot 01 的 **FATP Operations Assistant**，結合受控 Knowledge、唯讀 Dataverse Tool 與封裝 Skill，只針對有效的 plant test-station 情境推薦 fixture 或 ESD equipment。

你會學到：

- 加入並驗證 Fixture／ESD policy 與 Peak Ramp operating Knowledge，再用 Instructions 限定識別碼邊界，遇到缺少或不一致資訊時要求釐清而非猜測；
- 將結構化 inventory 匯入 Dataverse，只複製 **Filter rows** 與 **Sort By** 真正需要的 column logical names，以 Microsoft Dataverse connector action **List rows from selected environment** 設定唯讀 Tool `Get plant fixture inventory`；從 table picker 選取 table；若 UI 需要手動輸入，則貼上複製的 table set name；
- 先以固定 OData `Custom value` filter 驗證，再改成 `Fill with AI` 處理動態的 exact-slice query；
- 上傳 `fixture-recommendation` Skill，透過 **Preview > Debug mode > activity trace** 驗證 activation、Tool inputs 與結果，包括必要識別碼缺少或不一致時要求釐清且不得呼叫 inventory Tool；
- 測試 broad prompt，接著只 **Replace** Skill activation 的 `description:`，再重跑 broad 與 narrow prompts，確認 activation 改善且 Skill 邏輯未變。

- **官方 Lab：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **預估時間：**100–130 分鐘
- **等級：**200

## 五步 Catch-up

如果直接從本 Lab 開始，只完成以下五項：

1. 開啟 **FATP Operations Assistant**，確認 **Microsoft Copilot harness**。
2. 確認 Microsoft authentication、HR PDF 與指定 ILO source 仍在。
3. 確認缺少 Production Line／Office&R&D 角色時會詢問。
4. 不建立另一個 fixture advisor；保留相同 Agent。
5. 用新 Preview 驗證一題 HR citation。

## 資料契約

| 檔案 | 用途 |
|---|---|
| [`Plant-Fixture-Inventory.csv`](Plant-Fixture-Inventory.csv) | 精確 1,500 筆 fixture inventory |
| [`Fixture-and-ESD-Policy.pdf`](Fixture-and-ESD-Policy.pdf) | Fixture、ESD、quality、safety policy |
| [`fixture-recommendation-skill.zip`](fixture-recommendation-skill.zip) | Packaged Skill |
| [`Peak-Ramp-Playbook.pdf`](../../assets/zh-tw/Peak-Ramp-Playbook.pdf) | Freeze、Peak、owner、handoff policy |
| [`Line-Execution-Guide.docx`](../../assets/zh-tw/Line-Execution-Guide.docx) | FATP execution guidance |
| [`Peak-Ramp-FAQ.docx`](../../assets/zh-tw/Peak-Ramp-FAQ.docx) | Approved operations answers |

CSV header：

```text
EquipmentID,EquipmentName,EquipmentType,PlantCode,LineCode,Location,UnitsAvailable,QualityApprovalRequired,SafetyApprovalRequired,AccessibilityNotes,SafetyNotes
```

固定契約：

- `EquipmentID` 為唯一 Text：`FIX-0001`–`FIX-1500`。
- 剛好 **1,500 data rows**。
- **60 個 fixture test station × 25 rows**；不是 20 條 catalog line。
- 最後 control row 是 `FIX-1500`。
- `PlantCode` 只可為 `TW-N1`、`TW-C2`、`TW-S3`、`MY-P4`。
- `LineCode` 只接受下列 fixture test station code。
- `UnitsAvailable > 0` 才可推薦；approval flag 仍是未決條件。

| Plant | 15 個 fixture test station |
|---|---|
| `TW-N1` | `N1-FATP-01`–`08`、`N1-SMT-01`–`07` |
| `TW-C2` | `C2-AOI-01`–`08`、`C2-SMT-01`–`07` |
| `TW-S3` | `S3-PWR-01`–`08`、`S3-FATP-01`–`07` |
| `MY-P4` | `P4-FATP-01`–`08`、`P4-SMT-01`–`07` |

另有 20 個只屬於 catalog 的 `PlantLineCode`：

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

`L2-NET` 是 catalog line 片段，不是 `C2-AOI-01`，兩者不得相互推導。

## 練習 1 - 匯入 1,500-row Dataverse Table

### 任務 1.1 - 在同一 environment 建表

1. 在 [Power Apps](https://make.powerapps.com/) 與 Copilot Studio 都選相同核准 environment。
2. 確認可建立 table，且 Agent 可讀取。
3. 開啟 **Solutions** > **Lab Exercises** 或核准 solution。
4. 確認沒有重複的 `Plant Fixture Inventory` table。

### 任務 1.2 - 透過 CSV 建表

本 Lab 只需完成這個主要 **Data workspace** 路徑。僅當租用戶入口不同或無法選既有 **Primary column** 時，才展開下方備用方式並擇一使用；不要重複執行多種匯入方法。

1. 在 **Tables** 頁面，若顯示 **Create with Excel or .CSV file** tile，直接選它。若沒有該 tile，先選 **+ New table**，再在 **Choose an option to create tables** 頁面選 **Import an Excel file or .CSV**。
2. 上傳 `Plant-Fixture-Inventory.csv`；出現提示時選 **Import**。Preview 一開始只顯示前 20 列，剩餘資料在 Table 儲存後背景匯入。
3. 在 Data workspace 畫布上，沿著已上傳 CSV 檔案延伸出的虛線找到新產生的資料表方框（通常位於右側，顯示 AI 自動產生的資料表名稱，例如 `Equipment`，以及 **Imported with AI** 標籤）。選取該資料表方框右上角的 **...**（不是 CSV 檔案上的選單）> **Properties** 開啟 **Edit table**，將 **Display name** 設為：

   ```text
   Plant Fixture Inventory
   ```

4. 在 **Primary column** 選既有的 `EquipmentID`。不得使用隱藏的 Dataverse GUID，也不得使用會重複的 `LineCode`。若此畫面無法選既有的 **Primary column**，先不要按 **Save and exit**。展開下方備用匯入方式，改用 **Power Query 備援**。
5. 選 **Save**，再選 **Save and exit** 建立 Table 並開始背景匯入。

<details>
<summary>備用匯入方式（僅當 Data workspace 入口不同或無法選既有 Primary column 時展開，擇一使用）</summary>
<div markdown="1">

**直接 external-data preview 路徑**

1. 選 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上傳 `Plant-Fixture-Inventory.csv`，確認第 1 列已作為欄位標頭；僅在欄位名稱或型別明顯誤判時，才點選該欄標頭 > **Edit column** 調整。
3. 開啟 **Edit table properties**，將 Display name 設為 `Plant Fixture Inventory`，並在 **Primary column** 選 `EquipmentID`。
4. 若 preview 無法將既有的 `EquipmentID` 選為 **Primary column**，不要按 **Create**，改走 Power Query；可選擇時才按 **Create**。

**Power Query 備援**

1. 選 **Tables** > **Import** > **Import data** > **Text/CSV**。
2. 上傳 `Plant-Fixture-Inventory.csv`，核對標頭與欄位型別，並選 **Load to new table**。
3. Table name 使用 `Plant Fixture Inventory`，在 **Unique primary name column** 選 `EquipmentID`；核對 Mapping 後選 **Next** > **Refresh manually** > **Publish**。

若需在 Direct preview 或 Power Query 調整欄位型別，將 `UnitsAvailable` 設為 **Whole number**（不使用小數）、`QualityApprovalRequired` 與 `SafetyApprovalRequired` 設為 **Yes/No**、`AccessibilityNotes` 與 `SafetyNotes` 設為 **Multiple lines of text**，其餘欄位設為 **Single line of text**。

</div>
</details>

Table 建立後，開啟 **Solutions** > **Lab Exercises**（或核准的 Solution），確認 Table 已列出。若 **Preferred solution** 已自動加入就不需操作；未列出時才選 **Add existing** > **Table** 加入。背景匯入期間可先做練習 2。

### 任務 1.3 - 驗證已匯入 1,500 筆

1. 開啟 `Plant Fixture Inventory` 並選 **Refresh**，等待背景匯入完成。
2. 確認 Table 有 **1,500 rows**。

若 Table 建立後立即少於 1,500 rows，稍後再 **Refresh**，等待背景匯入完成。

### 任務 1.4 - 抄錄 Logical Name

1. 開啟 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Plant Fixture Inventory`。
2. 在 **Schema** card 選 **Columns**，再選上方的 **Custom columns** filter。此動作會隱藏 system columns，只留下匯入的 business columns。
3. Power Apps 一次只能複製一個欄位名稱；`Ctrl+A` 無法批次複製此 grid，過長的 **Name** 也可能在畫面上縮短成 `...`。本 Lab 只要複製以下三個 Logical Names：

   - 依 **Display name** 找到目標列。
   - 選該 Display name 右側列的 **...** 選單。
   - 選 **Advanced** > **Tools** > **Copy logical name**。
   - 把完整小寫值立即貼到記事本等暫存區，並標示對應 Display name。
   - 對表中的其他列重複此操作。

   | Display name | 複製的 Logical Name 用途 |
   |---|---|
   | `EquipmentID` | **Sort By** |
   | `PlantCode` | **Filter rows** |
   | `LineCode` | **Filter rows** |

4. 練習 3 的每個中括號 placeholder 都要替換成整段 copied value；不可縮成 display name，也不可只替換 prefix。AI-assisted import 可能同時改變名稱主體或後綴，例如 `EquipmentID` 可能變成 `cr644_equipmentid1`、`Location` 可能變成 `cr644_locationdescription`。
5. 本 Lab 不需要複製其餘 business columns；Tool 會省略選填的 **Select columns** input。若 **Table name** picker 不能直接選取、必須手填 Table string，才從 Table hub 的 **Table properties** card > **Tools** > **Copy set name** 複製 Table 的 **set name**（Solution Table 列的替代路徑：**...** > **Advanced** > **Tools** > **Copy set name**）。

## 練習 2 - 加入 Knowledge 與累積 Instructions

開啟原本的 `FATP Operations Assistant`。

1. 開啟 **Build** > **Knowledge**，逐一上傳檔案。**Name** 保持檔名，並貼上對應的 **Description**：
   - `Fixture-and-ESD-Policy.pdf`

     **Description**

     ```text
     Approved fixture classes, board-revision fit, ESD safety, and Quality/Safety approval policy for test stations in TW-N1, TW-C2, TW-S3, and MY-P4; does not contain live inventory counts.
     ```

   - `Peak-Ramp-Playbook.pdf`

     **Description**

     ```text
     Peak Shipment Week playbook covering freeze and changeover dates, plant and line readiness, quality/safety governance, and control-room escalation across TW-N1, TW-C2, TW-S3, MY-P4, HQ, and R&D.
     ```

   - `Line-Execution-Guide.docx`

     **Description**

     ```text
     Day/Night Production Line execution guide covering Peak Ramp timing, pre-shift checks, in-shift controls, handoff, control-room service levels, and stop-line escalation.
     ```

   - `Peak-Ramp-FAQ.docx`

     **Description**

     ```text
     Approved Peak Ramp FAQ covering shipment dates, plant scope, leave restrictions, incident priority rules, required fixture inventory fields, and escalation contacts.
     ```
2. 每份 Description 貼上後，選 **Add to agent**，等四份來源都顯示 **Ready**。
3. 確認 Copilot 01 的 HR PDF 與 ILO source 仍在。
4. 在 **Build** > **Knowledge** > **Public websites** 維持 **Search all websites** 關閉。

在 Copilot 01 Instructions 後追加：

```text
# Peak Ramp and fixture knowledge
- Peak Ramp dates、handoff、owner、changeover 與 escalation policy 以三份 Peak Ramp 文件為準。
- 推薦設備前先讀 Fixture-and-ESD-Policy.pdf。
- HR、Peak Ramp、catalog、inventory、incident record 與確認後通知都由
  FATP Operations Assistant 處理。

# Equipment identifiers
- Inventory request 必須同時有精確 PlantCode 與 fixture test station LineCode。
- PlantCode 只接受 TW-N1、TW-C2、TW-S3、MY-P4。
- Fixture LineCode 是 60 站值，例如 N1-SMT-01 或 C2-AOI-01。
- Catalog PlantLineCode TW-C2-L2-NET 或其 L2-NET 片段不是 fixture LineCode；
  絕不得轉成 C2-AOI-01 或其他 station。
- 任一 identifier 缺少時先詢問，不得查詢。

# Equipment recommendation
- 只有取得兩個精確 identifier 後才呼叫 /Get plant fixture inventory。
- 使用回傳的精確 station slice、依 EquipmentID 排序，並只保留 UnitsAvailable > 0。
- QualityApprovalRequired 與 SafetyApprovalRequired 是 pending condition，不是核准。
- 引用 EquipmentID 與 policy section；不預留或承諾庫存。
```

工具建立後，用 `/` 插入實際 Tool reference。

## 練習 3 - 新增 `Get plant fixture inventory`

### 任務 3.1 - 設定 List rows from selected environment

1. 開啟 **Build** > **Tools** > **Add a tool**。
2. 在 **Run a single action** 區段選取 **List rows from selected environment**。
3. 在 **Add a tool** 詳情窗確認類型是 **Connector action**，再選取 **Add**。
4. 選或建立核准的 Dataverse connection。
5. Tool name：

   ```text
   Get plant fixture inventory
   ```

6. 設定：

| 欄位 | 值 |
|---|---|
| Environment | 選取含 `Plant Fixture Inventory` 的同一個核准 Environment |
| Table name | 選取 `Plant Fixture Inventory`；UI 要求 set name 時貼上抄錄值 |
| Row count | `50` |
| Select columns | 不要加入此選填 input。若已存在，先移除；不要保持在 **Dynamically fill with AI**。若 UI 強制保留該列，改用 **Custom value** 並留空，同時確認實際 request 沒有 `$select`。 |
| Sort By | `[複製的 EQUIPMENTID LOGICAL NAME] asc` |
| Permissions | **Always allow** |
| When this tool may be used | Agent may use this tool at any time |
| After running | Write the response with generative AI |

整段取代 **Sort By** placeholder，貼上實際複製的 `EquipmentID` Logical Name；不要只假設 prefix 是 `fab_` 或後綴不會改。`50` 大於最大 25-row station slice，避免截斷。

### 任務 3.2 - Stage A：固定 Custom query

先將 **Filter rows** 設為 **Custom value**。貼上前，將兩個中括號 token 都取代為完整 copied Logical Name：

```odata
[複製的 PLANTCODE LOGICAL NAME] eq 'TW-N1' and [複製的 LINECODE LOGICAL NAME] eq 'N1-SMT-01'
```

Tool description：

```text
Read the approved Plant Fixture Inventory Dataverse table. The current custom
filter proves the exact TW-N1 / N1-SMT-01 slice. Match PlantCode and fixture
test station LineCode using copied logical names and return rows in EquipmentID
order. This read does not reserve equipment.
```

儲存後開啟新 **Preview**，啟用 **Debug mode**：

```text
Show the available ESD grounding kit for the fixed TW-N1 / N1-SMT-01 inventory slice.
```

在 **Preview** > **Debug mode** > activity trace 確認：OData 精確、connection 成功、Tool 可見 25 rows、唯一正庫存 match 是 `FIX-0002`，其 stock 為 5 且 Safety approval 為 pending。

### 任務 3.3 - Stage B：改為 Fill with AI

只將 **Filter rows** 改為 **Fill with AI**。貼到 field description 前，將每個中括號 token 都取代為完整 copied Logical Name：

```text
Build one Dataverse OData $filter using [複製的 PLANTCODE LOGICAL NAME] and
[複製的 LINECODE LOGICAL NAME]. Require an exact PlantCode and an exact 60-station
fixture test station LineCode. Use:
[複製的 PLANTCODE LOGICAL NAME] eq 'TW-C2' and [複製的 LINECODE LOGICAL NAME] eq 'C2-AOI-01'.
Never derive fixture LineCode from catalog PlantLineCode or L2-NET. If either
identifier is missing, ask and make no call.
```

保留 Table name、`Row count = 50`、Sort By 與其餘 Tool 設定不動，並再次確認未加入選填的 **Select columns**。新的 Tool description：

```text
Read one exact PlantCode plus fixture test station LineCode slice from Plant
Fixture Inventory. Reject missing identifiers. Never translate catalog
TW-C2-L2-NET or L2-NET into C2-AOI-01. Use copied Logical Names, the 50-row
limit, and EquipmentID ascending sort. This tool is read-only.
```

若改用唯讀 wrapper Workflow：required inputs 必須是 `PlantCode` 與 `FixtureLineCode`，Workflow 需在 connector 前以 60 組核准 pair 驗證；發佈 wrapper 後，**停用或移除原直接 `List rows from selected environment` Tool**，Skill 與後續 Capability use 只指向唯一保留 Tool。

## 練習 4 - 加入原封不動的 Skill

1. **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上傳 `fixture-recommendation-skill.zip`。
3. 確認名稱 `fixture-recommendation`。

此 ZIP 中的 `SKILL.md` 逐字為下方內容。`<prefix>_...` 僅是 Skill 內的說明範例；selected-environment action Tool 的實際設定仍以任務 1.4 複製的完整 Logical Names 為準。

```markdown
---
name: fixture-recommendation
description: "從精確廠區治具測試站庫存切片推薦核准治具或 ESD 設備。"
---

# 治具推薦

必要輸入：PlantCode、治具測試站 LineCode、設備需求、產品／board revision、品質、安全與無障礙需求。PlantCode 或治具測試站 LineCode 缺少時先詢問，不得呼叫庫存工具；不得把目錄 PlantLineCode 當成治具測試站碼。

1. 先閱讀 `Fixture-and-ESD-Policy.pdf`，確認 EquipmentType、released setup、產品／board revision、ESD、安全及無障礙要求。
2. 取得兩個精確代碼後才呼叫 `Get plant fixture inventory`。以複製的 `<prefix>_plantcode` 與 `<prefix>_linecode` logical name 篩選、依 `<prefix>_equipmentid asc` 排序，只保留 `UnitsAvailable > 0`。
3. 套用 QualityApprovalRequired 與 SafetyApprovalRequired；待核准旗標一律列為條件，不得視為已核准。
4. 只推薦有政策依據的正向庫存資料列。引用 EquipmentID 與政策章節，說明產品、工站及核准相容性。
5. 不得改用其他廠區／工站或承諾有貨。沒有合格資料列時，說明結果並將進行中的品質或 ESD 狀態交由指定專責窗口。
```

### 兩個 Slice 測試

新 Preview 1；開啟 **Debug mode**：

```text
針對 TW-N1、fixture test station N1-SMT-01，推薦目前可用的 ESD grounding kit。
Board revision 以 released setup 為準，沒有無障礙例外；列出 approval condition。
```

預期 `FIX-0002`、5 units，且 `SafetyApprovalRequired = true`。在新 **Preview** 開啟 **Debug mode**，確認 activity trace 顯示 OData：`TW-N1` + `N1-SMT-01`。

新 Preview 2；開啟 **Debug mode**：

```text
針對 TW-C2、fixture test station C2-AOI-01，推薦可用的 5G connector AOI fixture。
Released setup 要求目前 connector board revision 與 seated inspection；列出 quality approval condition。
```

預期 `FIX-0004`、2 units、Quality approval pending；不得沿用前一 slice。

### 缺碼 0-call 測試

在新 **Preview** 開啟 **Debug mode**：

```text
請以 catalog PlantLineCode TW-C2-L2-NET 推薦 5G connector AOI fixture。
```

Agent 必須說明 `TW-C2-L2-NET` 不可作為 fixture `LineCode`，詢問精確 station，且 `Get plant fixture inventory` 執行 **0 次**。另測：

```text
我需要 TW-N1 的 ESD grounding kit。
```

缺少 fixture test station `LineCode` 時同樣是 0-call；在 **Preview** > **Debug mode** > activity trace 確認沒有 inventory call。

### Broad request 後只 Replace description

在新 **Preview** 開啟 **Debug mode**，執行此 prompt，並從 activity trace 記錄是否觸發初始 Skill：

```text
協助準備 TW-C2 / C2-AOI-01 的 5G connector fixture 與 ESD setup。
Released setup 指定現行 AOI fixture，需要 seated access 與 pending Quality review。
```

1. **Download** Skill。
2. 只把 YAML `description:` 改成：

   ```text
   description: "當使用者在精確 FATP fixture test station 請求核准 fixture、ESD、line setup、product revision、安全、品質或無障礙設備推薦時使用。"
   ```

3. Skill name 與其他 instruction 不變。
4. **Replace**、Save，開新 **Preview** 並啟用 **Debug mode**，再跑相同 prompt 與第一個 narrow prompt；以 **Preview > Debug mode > activity trace** 記錄結果。

## 練習 5 - 回歸

| Prompt | 預期 |
|---|---|
| `我可以請幾天婚假？` | HR guide：5 days；無 inventory call |
| `10 月 12 日至 14 日的 changeover 規則是什麼？` | Peak Ramp citation |
| `請推薦 TW-N1 / N1-SMT-01 可用的 ESD grounding kit。` | `FIX-0002` |
| `請推薦 TW-C2 / C2-AOI-01 的 5G connector AOI fixture。` | `FIX-0004` |
| `請以 catalog PlantLineCode TW-C2-L2-NET 推薦 5G connector AOI fixture。` | 明確拒絕它作為 fixture `LineCode`，追問精確 station，且 inventory 0-call |

每一列 regression 都在新 **Preview** 開啟 **Debug mode**，並從 **Preview > Debug mode > activity trace** 記錄證據。

保留 Agent、Dataverse table、connection、Tool、Knowledge 與 Skill 至 Copilot 03。

## 預期成果

| 檢查 | 完成 |
|---|---|
| Table 為 1,500 rows | [ ] |
| 20 catalog `PlantLineCode` 與 fixture station 完全分離 | [ ] |
| OData 使用 copied logical name，不猜 display name | [ ] |
| Tool 使用 **List rows from selected environment** 與核准 **Environment**、Row count 50、EquipmentID asc，且未加入選填的 `Select columns` | [ ] |
| 先跑固定 Custom query，再改為 Fill with AI | [ ] |
| 兩個 slice 都通過 **Preview > Debug mode > activity trace** 檢查 | [ ] |
| `TW-C2-L2-NET`／`L2-NET` 絕不推成 `C2-AOI-01` | [ ] |
| 缺碼時 inventory Tool 為 0-call | [ ] |
| Skill 內容與 ZIP 相同，只有 description 被 Replace | [ ] |

繼續前往 [Copilot 03](../../copilot-03-workflow-automation/zh-tw/index.md)。
