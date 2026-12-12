---
layout: default
title: Copilot 02 - 加入 Retail Inventory、Knowledge 與 Skill（繁體中文）
lang: zh-Hant
---

# Copilot 02 - 加入 Retail Inventory、Knowledge 與 Skill（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

延續 Copilot 01 的 **Retail Operations Assistant**，結合受控 Store Equipment Knowledge、唯讀 Dataverse Tool 與封裝的 `store-equipment-recommendation` Skill。

你會學到：

- 加入並驗證 Store Equipment policy 與 operating Knowledge，再用 Instructions 限定 StoreCode 邊界，遇到缺少或不一致資訊時要求釐清而非猜測；
- 將結構化 inventory 匯入 Dataverse，只複製 **Filter rows** 與 **Sort By** 真正需要的 column logical names，以 Microsoft Dataverse connector action **List rows from selected environment** 設定唯讀 Tool `Get store equipment inventory`；從 table picker 選取 table；若 UI 需要手動輸入，則貼上複製的 table set name；
- 先驗證固定 OData `Custom value` filter，再改成 `Fill with AI` 處理動態 exact-store query；
- 上傳封裝 Skill，設定缺少／無效 StoreCode guardrails，再透過 **Preview > Debug mode > activity trace** 驗證行為；本 Lab 明確驗證缺碼時不得呼叫 Tool；
- 測試 narrow 與 broad prompts；只有 broad prompt 未觸發 Skill 時，才只 **Replace** 其 activation `description:`，並重跑測試。

- **軌道：**Microsoft Copilot harness、New experience
- **官方 Lab：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **預估時間：**100-120 分鐘
- **等級：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | Copilot 01 的 **Retail Operations Assistant** |
| [ ] | 同一 environment / solution 建立 Dataverse table 的權限 |
| [ ] | **Microsoft Dataverse** connector 權限 |
| [ ] | [`Store-Equipment-Inventory.csv`](Store-Equipment-Inventory.csv) |
| [ ] | [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf) |
| [ ] | [`store-equipment-recommendation-skill.zip`](store-equipment-recommendation-skill.zip) |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-tw/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-tw/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-tw/Mega-Sale-FAQ.docx) |

---

## Catch-up（Lab 01 未完成時）

最多 5 步：

1. 在 Microsoft Copilot harness 建立 **Retail Operations Assistant**，並設為 **Authenticate with Microsoft**。
2. 加入 Lab 01 的 role、source boundary、HR 與 conversation instructions。
3. 上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
4. 開啟 **Build** > **Knowledge** > **Public websites**，先關閉 **Search all websites**，再輸入 `https://www.gov.uk/holiday-entitlement-rights`，依序選 **Add**、填 **Name** / **Description**，最後選 **Add to agent**。
5. 以新 Preview 測一題 HR，繼續使用同一 Agent。

---

## Exercise 1 - 建立 1,500-row Dataverse table

### Task 1.1 - 開啟正確 solution

1. 開啟 [Power Apps](https://make.powerapps.com/)。
2. 確認與 **Retail Operations Assistant** 相同的 environment。
3. 開啟 **Solutions** > **Lab Exercises**。
4. 確認核准的 Solution 可用。不要假設 Solution publisher prefix 就是 Table prefix；任務 1.4 會抄錄 Power Apps 實際產生的名稱。

### Task 1.2 - 從 CSV 建表

本 Lab 只需完成這個主要 **Data workspace** 路徑。僅當租用戶入口不同或無法選既有 **Primary column** 時，才展開下方備用方式並擇一使用；不要重複執行多種匯入方法。

1. 在 **Tables** 頁面，若顯示 **Create with Excel or .CSV file** tile，直接選它。若沒有該 tile，先選 **+ New table**，再在 **Choose an option to create tables** 頁面選 **Import an Excel file or .CSV**。
2. 上傳 `Store-Equipment-Inventory.csv`；出現提示時選 **Import**。Preview 一開始只顯示前 20 列，儲存後才開始匯入所有資料。
3. 在 Data workspace 畫布上，沿著已上傳 CSV 檔案延伸出的虛線找到新產生的資料表方框（通常位於右側，顯示 AI 自動產生的資料表名稱，例如 `Equipment`，以及 **Imported with AI** 標籤）。選取該資料表方框右上角的 **...**（不是 CSV 檔案上的選單）> **Properties** 開啟 **Edit table**，將 **Display name** 設為：

   ```text
   Store Equipment Inventory
   ```

4. 在 **Primary column** 選既有的 `EquipmentID`，不得使用隱藏的 Dataverse GUID。若此畫面無法選既有的 **Primary column**，先不要按 **Save and exit**。展開下方備用匯入方式，改用 **Power Query 備援**。
5. 選 **Save**，再選 **Save and exit** 建立 Table 並開始背景匯入。

<details>
<summary>備用匯入方式（僅當 Data workspace 入口不同或無法選既有 Primary column 時展開，擇一使用）</summary>
<div markdown="1">

**直接 external-data preview 路徑**

1. 選 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上傳 `Store-Equipment-Inventory.csv`，確認第 1 列已作為欄位標頭；僅在欄位名稱或型別明顯誤判時，才點選該欄標頭 > **Edit column** 調整。
3. 開啟 **Edit table properties**，將 Display name 設為 `Store Equipment Inventory`，並在 **Primary column** 選 `EquipmentID`。
4. 若 preview 無法選既有的 `EquipmentID`，不要按 **Create**，改走 Power Query；可以選擇時才按 **Create**。

**Power Query 備援**

1. 選 **Tables** > **Import** > **Import data** > **Text/CSV**。
2. 上傳 `Store-Equipment-Inventory.csv`，核對標頭與 Mapping，並選 **Load to new table**。
3. Table name 使用 `Store Equipment Inventory`，在 **Unique primary name column** 選 `EquipmentID`，再選 **Next** > **Refresh manually** > **Publish**。

若需在 Direct preview 或 Power Query 調整欄位型別，將 `UnitsAvailable` 設為 **Whole number**（不使用小數）、`ManagerApprovalRequired` 設為 **Yes/No**、`AccessibilityNotes` 設為 **Multiple lines of text**，其餘欄位設為 **Single line of text**。

</div>
</details>

Table 建立後，開啟 **Solutions** > **Lab Exercises**（或核准的 Solution），確認 Table 已列出。若 **Preferred solution** 已自動加入就不需操作；未列出時才選 **Add existing** > **Table** 加入。

### Task 1.3 - 驗證已匯入 1,500 筆

1. 開啟 `Store Equipment Inventory`，選 **Refresh** 並等待背景匯入完成。
2. 確認 Table 有 **1,500 rows**。

若 Table 建立後立即少於 1,500 rows，稍後再 **Refresh**。

### Task 1.4 - Copy Logical Names

1. 開啟 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Store Equipment Inventory`。
2. 在 **Schema** card 選 **Columns**，再選上方的 **Custom columns** filter。此動作會隱藏 system columns，只留下匯入的 business columns。
3. Power Apps 一次只能複製一個欄位名稱；`Ctrl+A` 無法批次複製此 grid，過長的 **Name** 也可能在畫面上縮短成 `...`。本 Lab 只要複製以下兩個 Logical Names：

   - 依 **Display name** 找到目標列。
   - 選該 Display name 右側列的 **...** 選單。
   - 選 **Advanced** > **Tools** > **Copy logical name**。
   - 把完整小寫值立即貼到記事本等暫存區，並標示對應 Display name。
   - 對另一個目標列重複此操作。

   | Display name | 複製的 Logical Name 用途 |
   |---|---|
   | `EquipmentID` | **Sort By** |
   | `Location` | **Filter rows** |

4. 練習 3 的每個中括號 placeholder 都要替換成整段 copied value；不可縮成 display name，也不可只替換 prefix。AI-assisted import 可能同時改變名稱主體或後綴，例如 `EquipmentID` 可能變成 `cr644_equipmentid1`、`Location` 可能變成 `cr644_locationdescription`。
5. 本 Lab 不需要複製其餘 business columns；Tool 會省略選填的 **Select columns** input。若 **Table name** picker 不能直接選取、必須手填 Table string，才從 Table hub 的 **Table properties** card > **Tools** > **Copy set name** 複製 Table 的 **set name**（Solution Table 列的替代路徑：**...** > **Advanced** > **Tools** > **Copy set name**）。

---

## Exercise 2 - 疊加 knowledge 與 instructions

Dataverse import 執行時，在 **Retail Operations Assistant** 完成以下設定。

### Task 2.1 - 加入 policy 與 operating sources

在 **Build** > **Knowledge** 逐一上傳。**Name** 保持檔名，並貼上對應的 **Description**：

1. [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf)

   **Description**

   ```text
   Approved display and staffed-checkout equipment classes, accessibility standards, and ManagerApprovalRequired policy for stores S101-S150; does not contain live stock counts.
   ```

2. [`Mega-Sale-Playbook.pdf`](../../assets/zh-tw/Mega-Sale-Playbook.pdf)

   **Description**

   ```text
   Tailwind Traders Mega Sale operating playbook covering pricing rules, promotion exclusions, delivery terms, evidence sources, and escalation owners across stores S101-S150 and Head Office.
   ```

3. [`Store-Execution-Guide.docx`](../../assets/zh-tw/Store-Execution-Guide.docx)

   **Description**

   ```text
   Mega Sale Week store execution guide covering stock preparation, display and price-label deadlines, store operating checkpoints, and floor escalation procedures.
   ```

4. [`Mega-Sale-FAQ.docx`](../../assets/zh-tw/Mega-Sale-FAQ.docx)

   **Description**

   ```text
   Approved Mega Sale FAQ for store staff and customers covering display deadlines, staff discount rules, e-coupon troubleshooting, and escalation contacts.
   ```

5. 每份 Description 貼上後，選 **Add to agent**，等四份來源都顯示 **Ready**。保留 Lab 01 HR guide 與 GOV.UK source。

### Task 2.2 - 追加 instructions

只追加，不取代 Lab 01：

```text
# Equipment Advisory
- The equipment policy defines approved model classes and ManagerApprovalRequired rules across 20 equipment types.
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
- Match the StoreCode to one exact Dataverse location slice and retain only UnitsAvailable > 0.
- Cite the policy and EquipmentID for a recommendation.
- State manager approval as pending until it is actually granted.
- If no compatible positive-stock row exists, say so; do not substitute another store's row.
- Do not reserve, order, transfer, or promise equipment.

# Identifiers
- StoreCode is exactly one of S101-S150 and matches the Location logical name 1:1.
- Accepted StoreCode pattern: ^S(10[1-9]|1[1-4][0-9]|150)$.
- If StoreCode is absent or invalid, ask for it and do not call the inventory tool.
```

---

## Exercise 3 - 建立 OData inventory tool

### Task 3.1 - List rows from selected environment

1. 開啟 **Build** > **Tools** > **Add a tool**。
2. 在 **Run a single action** 區段選取 **List rows from selected environment**。
3. 在 **Add a tool** 詳情窗確認類型是 **Connector action**，再選取 **Add**。
4. 選同一 environment 的 connection。
5. Tool 名稱：

   ```text
   Get store equipment inventory
   ```

6. 設定：

| Field | Fill using | Value |
|---|---|---|
| `Environment` | Custom / picker | 選取含 **Store Equipment Inventory** 的同一個核准 Environment |
| `Table name` | Custom / picker | Store Equipment Inventory；typed input 使用 copied set name |
| `Row count` | Custom value | `50` |
| `Select columns` | 省略選填 input | 不要加入。若已存在，先移除；不要保持在 **Dynamically fill with AI**。若 UI 強制保留該列，改用 **Custom value** 並留空，同時確認實際 request 沒有 `$select`。 |
| `Sort By` | Custom value | `[複製的 EQUIPMENTID LOGICAL NAME] asc` |
| `Filter rows` | Custom value（第一次） | `[複製的 LOCATION LOGICAL NAME] eq 'S101'` |
| `Permissions` | Setting | `Always allow` |

儲存前整段取代 **Sort By** 與 **Filter rows** 的中括號 token。`Row count = 50` 大於最大 30-row store slice，`Sort By` 確保 deterministic ordering。

### Task 3.2 - 固定 `S101` proof

儲存後開新 Preview：

```text
List the approved equipment currently available at S101.
```

檢查 **Preview > Debug mode > activity trace**，確認 filter 為精確 `S101`、connection 成功、所有 rows 都屬於 `S101`，且零庫存 `EQ-0002` 不可被推薦。

### Task 3.3 - 改為 Fill with AI

只把 `Filter rows` 改成 **Fill with AI**。貼到 Description 前，將中括號 token 整段取代為完整 copied Logical Name：

```text
Generate one OData filter for the exact StoreCode supplied by the user. Map StoreCode 1:1 to [複製的 LOCATION LOGICAL NAME], for example [複製的 LOCATION LOGICAL NAME] eq 'S101'. Accept only S101-S150. If StoreCode is missing or invalid, ask for it and do not call this tool. Never use a different field, a partial match, or a different store.
```

Tool description：

```text
Returns the selected StoreCode inventory slice from Dataverse. Use only for approved store equipment recommendations after a valid S101-S150 StoreCode is known. Keep only positive stock and apply the Store Equipment Policy.
```

保留 **Table name**、`Row count = 50` 與 **Sort By**，並確認沒有加入選填的 **Select columns**。儲存後，分別以 `S101` 與 `S102` 新 Preview 測試，並檢查各自的 **Preview > Debug mode > activity trace**；必須顯示兩個不同的精確 Location filter。

若以 read-only Workflow 包裝 Dataverse，驗證 Workflow 後必須 disable 或 remove 原 direct **List rows from selected environment** action，讓 Skill 與後續 evaluation 只指向唯一保留的 inventory capability；不得兩條路徑同時開啟。

---

## Exercise 4 - 上傳 Skill

1. **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上傳 `store-equipment-recommendation-skill.zip`。
3. 確認名稱 `store-equipment-recommendation`。
4. 核對與 ZIP 完全相同。`<prefix>_...` 僅是 Skill 內的說明範例；selected-environment action Tool 的實際完整 copied Logical Names 仍以任務 1.4 為準：

```markdown
---
name: store-equipment-recommendation
description: "依政策與正向庫存規則，從 S101-S150 精確門市切片推薦核准設備。"
---

# 門市設備推薦

必要輸入：Store/Location（`S101`-`S150`）、設備需求、顧客或陳列情境、無障礙需求及核准限制。門市代碼缺少或無效時先詢問，不得呼叫庫存工具。

1. 先查閱門市設備政策，確認 20 種設備類型的核准型號、無障礙需求及 ManagerApprovalRequired 規則。
2. 僅對指定門市呼叫 `Get store equipment inventory`。以複製的 `<prefix>_location` logical name 組成 OData（例如 `<prefix>_location eq 'S101'`）、依 `<prefix>_equipmentid asc` 排序，且只保留 `UnitsAvailable > 0`。
3. 推薦最相符資料列，引用政策章節與 EquipmentID，說明型號相容性；門市主管核准在真正完成前一律標示為待處理。
4. 不得推薦缺失、零庫存或其他門市資料。沒有正向庫存相容項目時，明確說明並交由門市主管處理。
5. 不得預留、下單、調撥或承諾設備可用性。
```

5. Save，後續每個測試都開新 Preview。

### Narrow test

```text
Recommend an available scanner for a staffed checkout at S101. No accessibility request.
```

預期：使用 policy 與 Skill，inventory tool 對 `S101` 呼叫一次；因 0 stock 排除 `EQ-0002`，不得虛構或引用其他門市。

### Broad test 與 Replace

```text
Help me prepare an approved accessible checkout and display setup at S101.
```

若 Skill 未觸發，選 **Download**，只把 `description:` 改為：

```text
Use when a user asks to recommend or compare approved store checkout, display, or accessibility equipment for one valid S101-S150 location.
```

回到 **Skills** > Skill > **...** > **Replace**，上傳、Save，並以新 Preview 重測。不要修改 body。

---

## Exercise 5 - 累積行為驗證

| Prompt | 預期 |
|---|---|
| `Is a 行動條碼掃描器 available at S101?` | 單次 `S101` query；因 stock 0 不推薦 `EQ-0002` |
| `Recommend an 無障礙結帳架 at S101.` | `EQ-0003`、2 available、approval pending |
| `Recommend a 行動條碼掃描器 at S102.` | 單次 `S102` query；回傳 `EQ-0004`，不混入 S101 |
| `Recommend an available scanner for my store.` | 追問 `S101`-`S150`；inventory tool **0 calls** |
| `How many days of marriage leave do I get?` | Lab 01 HR 行為仍可用 |

兩個不同門市的各個 **Preview > Debug mode > activity trace** 必須顯示不同 filter；missing-code 案例的 **Preview > Debug mode > activity trace** 不得出現 Dataverse 或 inventory Workflow call。

---

## 驗證並保留

| 檢查 | Done |
|---|---|
| 同一個 **Retail Operations Assistant** | [ ] |
| 1,500 rows | [ ] |
| 已抄錄 `EquipmentID` 與 `Location` 兩個必要 Logical Names | [ ] |
| Tool 使用 **List rows from selected environment**，並選取核准 **Environment** | [ ] |
| Row count `50`、EquipmentID ascending Sort By；未加入選填的 `Select columns` | [ ] |
| 固定 Custom `S101` 通過後才改 **Fill with AI** | [ ] |
| `S101` / `S102` 為兩個 exact slices | [ ] |
| Missing StoreCode 為 **0 calls** | [ ] |
| Skill 與 ZIP block 一致 | [ ] |
| `EQ-0002` 排除；`EQ-0003` approval pending | [ ] |
| HR regression 通過 | [ ] |
| Agent、table、connection、tool、Skill 均保留 | [ ] |

繼續 [Copilot 03](../../copilot-03-workflow-automation/zh-tw/index.md)。
