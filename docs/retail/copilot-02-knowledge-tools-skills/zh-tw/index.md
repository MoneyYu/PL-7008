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
- 將結構化 inventory 匯入 Dataverse，並使用複製的 column logical names 設定唯讀 **Microsoft Dataverse > List rows** Tool `Get store equipment inventory`；從 table picker 選取 table；若 UI 需要手動輸入，則貼上複製的 table set name；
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

請依租用戶顯示的入口操作；Data workspace 與直接上傳 preview 的最後按鈕不同。

**Data workspace 路徑**

1. 在 **Tables** 頁面，若顯示 **Create with Excel or .CSV file** tile，直接選它。若沒有該 tile，先選 **+ New table**，再在 **Choose an option to create tables** 頁面選 **Import an Excel file or .CSV**。
2. 上傳 `Store-Equipment-Inventory.csv`；出現提示時選 **Import**。Preview 一開始只顯示前 20 列，儲存後才開始匯入所有資料。
3. 若底部資料格未開啟，選 command bar 或 Table card 的 **...** 選單中的 **View data**。確認 CSV 第 1 列已作為欄位標頭。
4. 對每個欄位點欄首或欄首箭頭 > **Edit column**，同時核對 Display name 與 Data type；AI-assisted import 可能推錯其中任一項。

| CSV column | Display name | Dataverse type | 用途 |
|---|---|---|---|
| `EquipmentID` | Equipment ID | Single line of text | **Primary name column**；unique text，不是 GUID primary key |
| `EquipmentName` | Equipment Name | Single line of text | Item / variant 名稱 |
| `EquipmentType` | Equipment Type | Single line of text | 20 種 policy equipment class |
| `Location` | Location | Single line of text | StoreCode 切片 |
| `UnitsAvailable` | Units Available | Whole number／不使用小數 | Positive-stock 檢查 |
| `ManagerApprovalRequired` | Manager Approval Required | Yes/No | Approval flag |
| `AccessibilityNotes` | Accessibility Notes | Multiple lines of text | Fit / accessibility notes |

5. 選 Table card 的 **...** > **Properties**（或 Table designer toolbar 的 **Properties**），在 **Edit table** 將 Display name 設為：

   ```text
   Store Equipment Inventory
   ```

6. 在 **Primary column** 選既有的 `EquipmentID`，不得使用隱藏的 Dataverse GUID。若此畫面無法選既有的 `EquipmentID`，不要按 **Save and exit**，改走下方 Power Query 路徑。
7. 選 **Save**，再選 **Save and exit** 建立 Table 並開始背景匯入。

**直接 external-data preview 路徑**

1. 選 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上傳 `Store-Equipment-Inventory.csv`，確認標頭與上表所有 Mapping；點欄首 > **Edit column** 修正。
3. 開啟 **Edit table properties**，將 Display name 設為 `Store Equipment Inventory`，並在 **Primary column** 選 `EquipmentID`。
4. 若 preview 無法選既有的 `EquipmentID`，不要按 **Create**，改走 Power Query；可以選擇時才按 **Create**。

**Power Query 備援**

1. 選 **Tables** > **Import** > **Import data** > **Text/CSV**。
2. 上傳 `Store-Equipment-Inventory.csv`，核對標頭與 Mapping，並選 **Load to new table**。
3. Table name 使用 `Store Equipment Inventory`，在 **Unique primary name column** 選 `EquipmentID`，再選 **Next** > **Refresh manually** > **Publish**。

Table 建立後，開啟 **Solutions** > **Lab Exercises**（或核准的 Solution），確認 Table 已列出。若 **Preferred solution** 已自動加入就不需操作；未列出時才選 **Add existing** > **Table** 加入。

### Task 1.3 - 驗證已匯入 1,500 筆

1. 開啟 `Store Equipment Inventory`，選 **Refresh** 並等待背景匯入完成。
2. 確認 Table 有 **1,500 rows**。
3. 直接確認總筆數時，開啟 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新分頁的網址中，將完整 query string（從 `?` 開始）替換為 `?$count=true&$top=1`，按 Enter 後確認 `"@odata.count": 1500`。

若 Table 建立後立即少於 1,500 rows，稍後再 **Refresh**。

### Task 1.4 - Copy Logical Names

1. 開啟 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Store Equipment Inventory`。
2. 在 Table hub 的 **Table properties** card 選 **Tools** > **Copy set name**。從 Solution 清單操作時，也可在該列選 **...** > **Advanced** > **Tools** > **Copy set name**。
3. 在 **Schema** card 選 **Columns**。對每個匯入的 business column 選該列的 **...** > **Advanced** > **Tools** > **Copy logical name**，記錄完整的小寫值；**Name** 欄可作目視核對。
4. 不要假設只會變更 `fab_` prefix。AI-assisted import 也可能改欄名後綴，因此每一項都要完整取代。

| Display name | Logical Name / JSON property |
|---|---|
| Equipment ID | `<prefix>_equipmentid` |
| Equipment Name | `<prefix>_equipmentname` |
| Equipment Type | `<prefix>_equipmenttype` |
| Location | `<prefix>_location` |
| Units Available | `<prefix>_unitsavailable` |
| Manager Approval Required | `<prefix>_managerapprovalrequired` |
| Accessibility Notes | `<prefix>_accessibilitynotes` |

Connector 要求 table string 時使用 copied set name；**Filter rows**、**Select columns**、**Sort By** 則使用完整 copied logical name。

---

## Exercise 2 - 疊加 knowledge 與 instructions

Dataverse import 執行時，在 **Retail Operations Assistant** 完成以下設定。

### Task 2.1 - 加入 policy 與 operating sources

在 **Build** > **Knowledge** 逐一上傳：

1. [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf)
2. [`Mega-Sale-Playbook.pdf`](../../assets/zh-tw/Mega-Sale-Playbook.pdf)
3. [`Store-Execution-Guide.docx`](../../assets/zh-tw/Store-Execution-Guide.docx)
4. [`Mega-Sale-FAQ.docx`](../../assets/zh-tw/Mega-Sale-FAQ.docx)

每次上傳後選 **Add to agent**。來源就緒後，從 **Knowledge** 點選該檔案 chip，選 **Edit knowledge source**，輸入或確認 **Name** / **Description**，再選 **Save**。保留 Lab 01 HR guide 與 GOV.UK source。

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

### Task 3.1 - Microsoft Dataverse List rows

1. **Build** > **Tools** > **Add a tool** > **Connectors** > **Microsoft Dataverse** > **List rows**。
2. 選同一 environment 的 connection。
3. Tool 名稱：

   ```text
   Get store equipment inventory
   ```

4. 設定：

| Field | Fill using | Value |
|---|---|---|
| `Table name` | Custom / picker | Store Equipment Inventory；typed input 使用 copied set name |
| `Row count` | Custom value | `50` |
| `Select columns` | Custom value | 七個 business columns 的實際 Logical Names，以逗號分隔 |
| `Sort By` | Custom value | `<prefix>_equipmentid asc` |
| `Filter rows` | Custom value（第一次） | `<prefix>_location eq 'S101'` |
| `Permissions` | Setting | `Always allow` |

`Row count = 50` 大於最大 30-row store slice；`Select columns` 限制 payload，`Sort By` 確保 deterministic ordering。

### Task 3.2 - 固定 `S101` proof

儲存後開新 Preview：

```text
List the approved equipment currently available at S101.
```

檢查 **Preview > Debug mode > activity trace**，確認 filter 為精確 `S101`、connection 成功、所有 rows 都屬於 `S101`，且零庫存 `EQ-0002` 不可被推薦。

### Task 3.3 - 改為 Fill with AI

只把 `Filter rows` 改成 **Fill with AI**，Description：

```text
Generate one OData filter for the exact StoreCode supplied by the user. Map StoreCode 1:1 to the <prefix>_location logical name, for example <prefix>_location eq 'S101'. Accept only S101-S150. If StoreCode is missing or invalid, ask for it and do not call this tool. Never use a different field, a partial match, or a different store.
```

Tool description：

```text
Returns the selected StoreCode inventory slice from Dataverse. Use only for approved store equipment recommendations after a valid S101-S150 StoreCode is known. Keep only positive stock and apply the Store Equipment Policy.
```

儲存後，分別以 `S101` 與 `S102` 新 Preview 測試，並檢查各自的 **Preview > Debug mode > activity trace**；必須顯示兩個不同的精確 `<prefix>_location` filter。

若以 read-only Workflow 包裝 Dataverse，驗證 Workflow 後必須 disable 或 remove 原直連 `List rows`，讓 Skill 與後續 evaluation 只指向唯一保留的 inventory capability；不得兩條路徑同時開啟。

---

## Exercise 4 - 上傳 Skill

1. **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上傳 `store-equipment-recommendation-skill.zip`。
3. 確認名稱 `store-equipment-recommendation`。
4. 核對與 ZIP 完全相同：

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
| `Is a Portable Barcode Scanner available at S101?` | 單次 `S101` query；因 stock 0 不推薦 `EQ-0002` |
| `Recommend an Accessible Checkout Stand at S101.` | `EQ-0003`、2 available、approval pending |
| `Recommend a Portable Barcode Scanner at S102.` | 單次 `S102` query；回傳 `EQ-0004`，不混入 S101 |
| `Recommend an available scanner for my store.` | 追問 `S101`-`S150`；inventory tool **0 calls** |
| `How many days of marriage leave do I get?` | Lab 01 HR 行為仍可用 |

兩個不同門市的各個 **Preview > Debug mode > activity trace** 必須顯示不同 filter；missing-code 案例的 **Preview > Debug mode > activity trace** 不得出現 Dataverse 或 inventory Workflow call。

---

## 驗證並保留

| 檢查 | Done |
|---|---|
| 同一個 **Retail Operations Assistant** | [ ] |
| 1,500 rows | [ ] |
| 已 Copy actual Logical Names | [ ] |
| Tool 為 **Microsoft Dataverse > List rows**，名稱正確 | [ ] |
| Row count `50`、Select columns、`<prefix>_equipmentid asc` | [ ] |
| 固定 Custom `S101` 通過後才改 **Fill with AI** | [ ] |
| `S101` / `S102` 為兩個 exact slices | [ ] |
| Missing StoreCode 為 **0 calls** | [ ] |
| Skill 與 ZIP block 一致 | [ ] |
| `EQ-0002` 排除；`EQ-0003` approval pending | [ ] |
| HR regression 通過 | [ ] |
| Agent、table、connection、tool、Skill 均保留 | [ ] |

繼續 [Copilot 03](../../copilot-03-workflow-automation/zh-tw/index.md)。
