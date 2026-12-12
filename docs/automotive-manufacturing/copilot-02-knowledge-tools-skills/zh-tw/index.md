---
layout: default
title: Copilot 02 - EV Launch Operations Assistant Dataverse Inventory（繁體中文）
lang: zh-Hant
---

# Copilot 02 - EV Launch Operations Assistant — Dataverse Inventory 與 Skill（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

延續 Lab 01 的 **EV Launch Operations Assistant**，結合 operating Knowledge、唯讀 Dataverse Tool 與封裝的 `tooling-recommendation` Skill，針對精確 plant／station inventory 提供建議。

你會學到：

- 加入並驗證 tooling policy 與 operating Knowledge，再用 Instructions 限定 PlantCode／StationCode 邊界，缺少資訊時要求釐清而非猜測；
- 將結構化 inventory 匯入 Dataverse，只複製 **Filter rows** 與 **Sort By** 真正需要的 column logical names，以 Microsoft Dataverse connector action **List rows from selected environment** 設定唯讀 Tool；從 table picker 選取 table；若 UI 需要手動輸入，則貼上複製的 table set name；
- 先驗證固定 OData `Custom value` filter，再改成 `Fill with AI` 處理動態 exact plant／station query；
- 上傳封裝 Skill，透過 **Preview > Debug mode > activity trace** 驗證 activation，包括必要 code 缺少時要求釐清且不得呼叫 inventory Tool；
- 驗證 combined-code query 可啟動 Skill、兩個 plant／station slice 會產生不同 OData filters，以及 `TW-A3-BAT-01` 與 `TW-A3 / A3-BAT-01` 回傳一致結果。

- **Official lab：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **Inventory tool：**`Get plant tooling inventory`
- **預估時間：**75–105 分鐘

## 開始前

- 所有 Power Apps、Dataverse、Copilot Studio、Preview 與 Connection 操作都使用你被指派的學員帳號。
- Main agent 與 Dataverse Table 必須在 Labs 01–05 同一個核准 Environment／**Lab Exercises** Solution。
- 確認可建立 Table、Import CSV、建立 Connection、加入 Tool、上傳／Replace Skill。
- 從此目錄下載：
  - [`Plant-Tooling-Inventory.csv`](Plant-Tooling-Inventory.csv)
  - [`Tooling-and-HV-Safety-Policy.pdf`](Tooling-and-HV-Safety-Policy.pdf)
  - [`tooling-recommendation-skill.zip`](tooling-recommendation-skill.zip)
- 從 Shared assets 下載：
  - [`Launch-Ramp-Playbook.pdf`](../../assets/zh-tw/Launch-Ramp-Playbook.pdf)
  - [`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-tw/Plant-Assembly-Execution-Guide.docx)
  - [`Launch-Ramp-FAQ.docx`](../../assets/zh-tw/Launch-Ramp-FAQ.docx)

## 從 Lab 01 繼續

- [ ] Main agent 是 `EV Launch Operations Assistant`。
- [ ] HR PDF 與 ILO Named source 都是 **Ready**。
- [ ] Missing-role Instruction 與四個 Suggested prompts 仍通過。
- [ ] **Build** > **Knowledge** 的 **Search all websites** 保持關閉。

### 五步 Catch-up

1. 開啟核准的 `EV Launch Operations Assistant`，不要建立 Benefits-only Agent。
2. 加入 HR PDF 與 Lab 01 Instructions。在 **Build** > **Knowledge** > **Public websites** 先關閉 **Search all websites**，再輸入 `https://www.ilo.org/topics-and-sectors/working-time-and-work-organization` 並加入 ILO Named source。
3. 通過一個 Marriage Leave 與一個 Launch Ramp Approval Test。
4. 確認 Environment／Solution。
5. 進入下方 Dataverse Import。

## Inventory Contract

- **Rows：**恰好 `1,500`，另有 CSV Header
- **Primary Identifier：**`EquipmentID = FIX-0001..FIX-1500`
- **Slices：**精確 60 Stations × 每站 25 Rows
- **Positive stock：**只推薦 `UnitsAvailable > 0`
- **Anchor：**`TW-A3 / A3-BAT-01` 中 `FIX-0007` 是唯一有庫存的 `Guarded HV isolation test tooling`；`FIX-0008` 是 0-stock Control

| PlantCode | Exact StationCode Set | Stations |
|---|---|---:|
| `TW-A1` | `A1-STAMP-01`–`A1-STAMP-15` | 15 |
| `TW-A2` | `A2-FINAL-01`–`A2-FINAL-08`；`A2-ADAS-01`–`A2-ADAS-07` | 15 |
| `TW-A3` | `A3-BAT-01`–`A3-BAT-08`；`A3-DRIV-01`–`A3-DRIV-07` | 15 |
| `TH-A4` | `A4-BAT-01`–`A4-BAT-08`；`A4-SUB-01`–`A4-SUB-07` | 15 |

## 練習 1 - 建立並驗收 Dataverse Table

### 主要匯入路徑

本 Lab 只需完成這個主要 **Data workspace** 路徑。僅當租用戶入口不同或無法選既有 **Primary column** 時，才展開下方備用方式並擇一使用；不要重複執行多種匯入方法。

1. 在 [Power Apps](https://make.powerapps.com/) 選核准 Environment，然後開啟 **Tables**。

2. 在 **Tables** 頁面，若顯示 **Create with Excel or .CSV file** tile，直接選它。若沒有該 tile，先選 **+ New table**，再在 **Choose an option to create tables** 頁面選 **Import an Excel file or .CSV**。
3. 上傳 `Plant-Tooling-Inventory.csv`；出現提示時選 **Import**。Preview 一開始只顯示前 20 列，剩餘資料在儲存後匯入。
4. 在 Data workspace 畫布上，沿著已上傳 CSV 檔案延伸出的虛線找到新產生的資料表方框（通常位於右側，顯示 AI 自動產生的資料表名稱，例如 `Equipment`，以及 **Imported with AI** 標籤）。選取該資料表方框右上角的 **...**（不是 CSV 檔案上的選單）> **Properties** 開啟 **Edit table**，將 **Display name** 設為：

   ```text
   Plant Tooling Inventory
   ```

5. 在 **Primary column** 選既有的 `EquipmentID`。不得使用隱藏 Row GUID 或重複 code column。若此畫面無法選既有的 **Primary column**，先不要按 **Save and exit**。展開下方備用匯入方式，改用 **Power Query 備援**。
6. 選 **Save**，再選 **Save and exit** 建立 Table 並開始背景匯入。

<details>
<summary>備用匯入方式（僅當 Data workspace 入口不同或無法選既有 Primary column 時展開，擇一使用）</summary>
<div markdown="1">

**直接 external-data preview 路徑**

1. 選 **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上傳 `Plant-Tooling-Inventory.csv`，確認第 1 列已作為欄位標頭；僅在欄位名稱或型別明顯誤判時，才點選該欄標頭 > **Edit column** 調整。
3. 開啟 **Edit table properties**，將 Display name 設為 `Plant Tooling Inventory`，並在 **Primary column** 選 `EquipmentID`。
4. 若 preview 無法選既有的 `EquipmentID`，不要按 **Create**，改走 Power Query；可選擇時才按 **Create**。

**Power Query 備援**

選 **Tables** > **Import** > **Import data** > **Text/CSV**，上傳 CSV 後選 **Load to new table**，Table name 使用 `Plant Tooling Inventory`，在 **Unique primary name column** 選 `EquipmentID`，核對 11 欄 Mapping，再選 **Next** > **Refresh manually** > **Publish**。

若需在 Direct preview 或 Power Query 調整欄位型別，將 `UnitsAvailable` 設為 **Whole number**（不使用小數）、`QualityApprovalRequired` 與 `SafetyApprovalRequired` 設為 **Yes/No**、`AccessibilityNotes` 與 `SafetyNotes` 設為 **Multiple lines of text**，其餘欄位設為 **Single line of text**。

</div>
</details>

Table 建立後，開啟 **Solutions** > **Lab Exercises**（或核准的 Solution），確認 Table 已列出。若 **Preferred solution** 已自動加入就不需操作；未列出時才選 **Add existing** > **Table** 加入。

### 驗證已匯入 1,500 筆

1. 開啟 `Plant Tooling Inventory`，選 **Refresh** 並等待背景匯入完成。
2. 確認 Table 有 **1,500 rows**。

若立即少於 1,500 rows，稍後再 **Refresh**。

### Copy Logical Name

1. 開啟 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Plant Tooling Inventory`。
2. 在 **Schema** card 選 **Columns**，再選上方的 **Custom columns** filter。此動作會隱藏 system columns，只留下匯入的 business columns。
3. Power Apps 一次只能複製一個欄位名稱；`Ctrl+A` 無法批次複製此 grid，過長的 **Name** 也可能在畫面上縮短成 `...`。本 Lab 只要複製以下三個 Logical Names：

   - 依 **Display name** 找到目標列。
   - 選該 Display name 右側列的 **...** 選單。
   - 選 **Advanced** > **Tools** > **Copy logical name**。
   - 把完整小寫值立即貼到記事本等暫存區，並標示對應 Display name。
   - 對表中的其他目標列重複此操作。

   | Display name | 複製的 Logical Name 用途 |
   |---|---|
   | `EquipmentID` | **Sort By** |
   | `PlantCode` | **Filter rows** |
   | `StationCode` | **Filter rows** |

4. 練習 3 的每個中括號 placeholder 都要替換成整段 copied value；不可縮成 display name，也不可只替換 prefix。AI-assisted import 可能同時改變名稱主體或後綴，例如 `EquipmentID` 可能變成 `cr644_equipmentid1`、`Location` 可能變成 `cr644_locationdescription`。
5. 本 Lab 不需要複製其餘 business columns；Tool 會省略選填的 **Select columns** input。若 **Table name** picker 不能直接選取、必須手填 Table string，才從 Table hub 的 **Table properties** card > **Tools** > **Copy set name** 複製 Table 的 **set name**（Solution Table 列的替代路徑：**...** > **Advanced** > **Tools** > **Copy set name**）。

## 練習 2 - 加入 Policy 與 Operating Knowledge

Import 執行時，回到 `EV Launch Operations Assistant`：

1. 開啟 **Build** > **Knowledge** > **Add knowledge** dialog > **Drag and drop or click to upload**。
2. 逐一上傳檔案。**Name** 保持檔名，並貼上對應的 **Description**：
   - `Tooling-and-HV-Safety-Policy.pdf`

     **Description**

     ```text
     Approved tooling classes, build-revision fit, HV safety, and Quality/Safety approval policy for the 60 controlled plant stations; does not contain live inventory counts.
     ```

   - `Launch-Ramp-Playbook.pdf`

     **Description**

     ```text
     Model Launch Ramp Week calendar, PPAP and first-piece evidence, release gates, containment, and escalation rules across TW-A1, TW-A2, TW-A3, TH-A4, HQ, and Vehicle Engineering.
     ```

   - `Plant-Assembly-Execution-Guide.docx`

     **Description**

     ```text
     Day/Night Shop Floor execution guide covering pilot-line freeze and changeover, pre-shift launch gates, torque traceability, handoff, and stop-line escalation.
     ```

   - `Launch-Ramp-FAQ.docx`

     **Description**

     ```text
     Approved Model Launch Ramp Week FAQ covering launch dates, plant scope, leave approvals, defect priorities, release-gate boundaries, and tooling rules.
     ```
3. 每份 Description 輸入完成後，選 **Add to agent**，等四份來源都顯示 **Ready**。不要移除 HR PDF 或 ILO。
4. 附加以下累積 Instructions：

   ```text
   # Equipment advisory
   - Read Tooling-and-HV-Safety-Policy.pdf before recommending tooling.
   - Use the exact plant and station; never substitute stock from another station.
   - Require a complete PlantCode and StationCode before calling inventory.
   - If the user gives a full code such as TW-A3-BAT-01, convert it to PlantCode TW-A3
     and StationCode A3-BAT-01.
   - If either value is missing or cannot be identified exactly, ask for it and do not call inventory.
   - Recommend only positive-stock rows with UnitsAvailable > 0, cite EquipmentID, and explain
     QualityApprovalRequired, SafetyApprovalRequired, revision fit, and policy conditions.
   - Keep HR questions, public ILO questions, and operating-policy questions on the configured sources.

   # Identifiers
   - A complete inventory code is PlantCode + StationCode, for example TW-A3 + A3-BAT-01.
   - Never put the full TW-A3-BAT-01 value in stationcode.
   - The 60 valid StationCode values are the 15-per-plant sets declared in the inventory contract.
   ```

5. Save 後做一次 Policy-only Preview，確認只引用 Knowledge，不呼叫 Dataverse。

## 練習 3 - 設定唯一 Inventory Tool

### Direct connector action

1. 開啟 **Build** > **Tools** > **Add a tool**。
2. 在 **Run a single action** 區段選取 **List rows from selected environment**。
3. 在 **Add a tool** 詳情窗確認類型是 **Connector action**，再選取 **Add**。
4. 使用你被指派的學員帳號建立／確認 Dataverse Connection。
5. Tool 名稱固定為 **`Get plant tooling inventory`**。
6. 輸入：

   | Tool Input | Value |
   |---|---|
   | **Environment** | 選取含 `Plant Tooling Inventory` 的同一個核准 Environment |
   | **Table name** | 選 `Plant Tooling Inventory` 或填複製的 set name |
   | **Row count** | `50` |
   | **Select columns** | 不要加入此選填 input。若已存在，先移除；不要保持在 **Dynamically fill with AI**。若 UI 強制保留該列，改用 **Custom value** 並留空，同時確認實際 request 沒有 `$select`。 |
   | **Sort By** | `[複製的 EQUIPMENTID LOGICAL NAME] asc` |
   | **Permissions** | **Always allow** |

   整段取代 **Sort By** placeholder，貼上實際複製的 `EquipmentID` Logical Name；不要只假設 prefix 是 `fab_` 或後綴不會改。

   Row count `50` 高於每站 25 rows，不會截斷完整 Filtered Slice。

### Stage A - 固定 Custom Filter

1. 先把 **Filter rows** 設為 **Custom value**。將兩個中括號 token 都換成 **Copy Logical Name** 抄錄的完整 PlantCode 與 StationCode Logical Name：

   `[抄錄的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [抄錄的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'`

   兩個中括號 token 都要整段取代；不得把完整 `TW-A3-BAT-01` 放進 StationCode 欄位。

2. Tool Description 設為：

   `Read the configured positive-stock tooling inventory only after the exact PlantCode and StationCode are known.`

3. Save，Fresh Preview 詢問：

   > `Recommend positive-stock guarded HV isolation test tooling at TW-A3 / A3-BAT-01 for EV-X1 Rev B.`

4. 在 **Preview** > **Debug mode** 閱讀 **activity trace**，確認只呼叫一次 Tool、25-row Slice、升冪 EquipmentID、`FIX-0007`，以及 `FIX-0008` 為 zero-stock Control。

### Stage B - Fill with AI

1. 只把 **Filter rows** 改成 **Fill with AI** / **Dynamically fill with AI**。
2. 貼入 Input Description 前，把兩個中括號 token 都換成 **Copy Logical Name** 抄錄的完整 Logical Name；不要保留 placeholder，也不要只假設是 `fab_` prefix：

   ```text
   Return one exact Dataverse OData filter using [複製的 PLANTCODE LOGICAL NAME] and [複製的 STATIONCODE LOGICAL NAME].
   The user must supply PlantCode and StationCode, either separately or as one full station code.
   Convert full TW-A3-BAT-01 to [複製的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [複製的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'.
   More examples: TW-A3 / A3-BAT-01; TH-A4 / A4-BAT-01.
   Never place a full PlantStationCode in [複製的 STATIONCODE LOGICAL NAME]. If PlantCode or StationCode is missing
   or cannot be identified as one exact 60-station value, stop, ask for it, and do not run this tool.
   ```

3. Table name、Row count `50`、Sort By 與 Tool Name 都不改，並再次確認未加入選填的 **Select columns**。
4. Instructions、Skill 與 Lab 04 Capability use 都必須使用精確名稱 `Get plant tooling inventory`。

### 只保留一個 Inventory Tool

Direct **List rows from selected environment** connector action 是主要路徑。若核准環境必須採 Read-only Workflow wrapper，wrapper 名稱仍須是 `Get plant tooling inventory`，並在 Server-side 驗證 Code 後建立相同 `$filter`。

加入 wrapper 後，立刻 Disable 或 Remove 原 direct **List rows from selected environment** connector action；Agent 最後只能有**一個** Inventory Tool。Skill、Instructions 與 Evaluate 都指向同一個名稱。

## 練習 4 - 上傳精確 Skill

1. **Build** > **Skills** > **Upload a skill**，上傳 `tooling-recommendation-skill.zip`。
2. 確認 Skill Name 為 `tooling-recommendation`。
3. 若 Upload 暫時受阻，但可 **Create from blank**，Name／Description 與下方完全一致，Body 原樣貼入。以下就是 Packaged `SKILL.md`；`<prefix>_...` 僅是 Skill 內的說明範例，Tool 的實際完整 copied Logical Names 仍以 selected-environment action input 設定為準：

```markdown
---
name: tooling-recommendation
description: "依政策檢查後，從精確 60 工站庫存切片推薦相容且有正向庫存的工裝。"
---

# 工裝推薦

必要輸入：PlantCode、StationCode、若有則提供完整 PlantStationCode、工裝需求、VehicleProgram/build revision、released operation sheet，以及安全／無障礙需求。廠區與工站任一缺少時先詢問，不得呼叫庫存工具。

1. 先閱讀 `Tooling-and-HV-Safety-Policy.pdf`，確認 EquipmentType、VehicleProgram/build revision、released setup 及 Quality／Safety 條件。
2. 將完整 `TW-A3-BAT-01` 正規化為 `<prefix>_plantcode eq 'TW-A3' and <prefix>_stationcode eq 'A3-BAT-01'`；不得把完整碼填入 `<prefix>_stationcode`。
3. 只以精確廠區／工站值呼叫 `Get plant tooling inventory`，依 `<prefix>_equipmentid asc` 排序，僅保留 `UnitsAvailable > 0`。
4. 只推薦有政策依據的正向庫存資料列。引用 EquipmentID 與政策章節，說明版本相容性及 QualityApprovalRequired、SafetyApprovalRequired、SafetyNotes、AccessibilityNotes。
5. 沒有合格資料列時明確說明。進行中的 PPAP／品質或 HV／LOTO 個案交由專責窗口；不得替換其他工站、下單、預留、授權使用或提供帶電作業步驟。
```

## 練習 5 - 兩個 Slice、等價寫法與 Zero-call

每項都用 Fresh Preview。

### Slice 1 - Combined code

> `Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

預期：Skill 啟動；Filter 分成 `TW-A3` 與 `A3-BAT-01`；推薦 `FIX-0007`；排除 0-stock `FIX-0008`；Quality／Safety Approvals 顯示為條件。

### Slice 2 - Separate values

> `Recommend guarded HV isolation test tooling for PlantCode TH-A4 and StationCode A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

預期：Tool 的 Filter 是 `TH-A4 / A4-BAT-01`，推薦 `FIX-0010`；在 **Preview** > **Debug mode** 閱讀 **activity trace**，確認 Filter 與 Slice 1 不同。

### Equivalent-code Regression

改用 `TW-A3 / A3-BAT-01` 重跑 Slice 1；25-row Slice 與 `FIX-0007` 必須相同。

### Missing-code Zero-call

> `Recommend guarded HV isolation test tooling for EV-X1 Rev B. I do not have the plant or station code yet.`

預期：Agent 追問 PlantCode、StationCode，且 **`Get plant tooling inventory` 執行 0 次**。

最後重跑 Marriage Leave 與 Tooling Policy 兩項 Regression。

## Carry-forward Check

- [ ] Dataverse 恰好 1,500 rows。
- [ ] Primary name 是 `EquipmentID`。
- [ ] 三個必要 Logical Names 已對應 `EquipmentID`、`PlantCode`、`StationCode`。
- [ ] 只剩一個 `Get plant tooling inventory` Tool。
- [ ] Row count `50`、EquipmentID ascending Sort By 與 Fill with AI Filter 已儲存；未加入選填的 `Select columns`。
- [ ] 兩個 Slice 與 Combined／Separate Equivalent Codes 通過。
- [ ] 缺 Code 時 Dataverse Call 為 0。
- [ ] HR、ILO、四份 Operating Knowledge 與 `tooling-recommendation` 仍可用。

保留 Agent、Table、Connection、Skill；Lab 03 在同一 Agent 加 Workflow。
