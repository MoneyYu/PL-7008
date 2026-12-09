---
layout: default
title: Standard 03 - 加入 FATP Catalog Knowledge（繁體中文）
lang: zh-Hant
---

# Standard 03 - 加入 FATP Catalog Knowledge（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Electronics Manufacturing Labs](../../zh-tw/index.md)

## 關於此 Lab

擴充 **FATP Operations Agent**，加入 Dataverse 結構化 catalog，並與 file Knowledge 結合以提供精確且 grounded 的 operating answers。

你會學到：

- 將結構化 catalog 匯入 Dataverse，並將其設為 Knowledge source；
- 結合 file 與 Dataverse Knowledge，完成精確 keyed lookup 與支援性的 policy 回答；
- 只讓 `Create generative answers` node 使用預期 internal sources，同時保留指定 NIST source 可供 agent-level 使用；
- 驗證 citations 與 source failure 的誠實回覆，而不是 whole-table 或無依據答案；
- Publish 至 Microsoft Teams 並驗證完整 Agent 行為。

- **軌道：** Standard harness、classic experience，模組 M03
- **官方 Lab：** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **預估時間：** 90–120 分鐘
- **程度：** 200，無須撰寫程式碼

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Standard 02 已完成 | 開啟 schema `fatpops` 的 **FATP Operations Agent**；保留 HR source、entities 與 topics。 |
| [ ] | [`FATP-Line-Catalog.csv`](FATP-Line-Catalog.csv) | 恰為 1,500 列，含控制列 `EL-1500` |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-tw/Peak-Ramp-Playbook.pdf) | Peak dates、governance 與 escalation rules |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-tw/Line-Execution-Guide.docx) | FATP line execution guidance |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-tw/Peak-Ramp-FAQ.docx) | 核准的 questions and answers |
| [ ] | Power Apps + Dataverse 權限 | Environment Maker 與資料表讀取權限 |
| [ ] | Microsoft Teams | 驗證 published channel |

## Source contract

CSV header：

```text
CatalogSKU,ProductName,PlantLineCode,PlantCode,Site,LineCode,ProductCategory,ShiftModel,PeakReadiness,OwnerTeam
```

| Field | Contract |
|---|---|
| `CatalogSKU` | Unique Text primary name：`EL-0001` 到 `EL-1500` |
| `PlantLineCode` | Standard 02 精確 20 個值之一 |
| Distribution | 20 plant/line codes × 每碼 75 列 = 1,500 列 |
| `PeakReadiness` | True/False |
| Final control row | `CatalogSKU = EL-1500`，匯入值不得改變 |

`CatalogSKU` 唯一；`PlantLineCode` 在每條 line 的 75 個 catalog SKUs 中重複。因此此資料表不可把 `PlantLineCode` 設為 primary name。

## 練習 1 - 匯入前驗證 Source

### 任務 1.1 - 檢查 CSV

在 Excel 或 text editor 開啟 `FATP-Line-Catalog.csv`，確認：

1. Header 與 contract 完全一致。
2. 有 **1,500 資料列**，不是 1,501 個 SKU，也不是 20 列。
3. `CatalogSKU` 唯一，涵蓋 `EL-0001` 到 `EL-1500`。
4. 恰有 20 個不同 `PlantLineCode`。
5. 依 `PlantLineCode` grouping 後，每組 75 列。
6. 最後一列是控制列 `EL-1500`。

保留原始 CSV，不修改。

### 任務 1.2 - Preflight environment

在 [Power Apps](https://make.powerapps.com/) 與 [Copilot Studio](https://copilotstudio.microsoft.com/) 確認同一核准 environment。

| Check | Pass condition |
|---|---|
| Table name | 不存在重複的 `FATP Line Catalog` |
| Search | Dataverse search / Relevance search 為 On |
| Authentication | **FATP Operations Agent** 仍為 `Authenticate with Microsoft` |
| Permissions | 可建立資料表且 Agent 可讀取 |

若 Dataverse search 為 Off，停止 Dataverse section，請 environment administrator 確認；不可另建重複 table。

## 練習 2 - 匯入 1,500 列 Dataverse Table

啟動匯入後，利用背景時間執行練習 3 的文件上傳。請依租用戶顯示的入口操作，不要混用不同畫面的按鈕。

**Data workspace 路徑**

1. 在 **Tables** 頁面，若顯示 **Create with Excel or .CSV file** tile，直接選它。若沒有該 tile，先選 **+ New table**，再在 **Choose an option to create tables** 頁面選 **Import an Excel file or .CSV**。
2. 上傳本 Lab 旁的 `FATP-Line-Catalog.csv`；出現提示時選 **Import**。Preview 一開始只顯示前 20 列，剩餘資料在儲存後背景匯入。
3. 若底部資料格未開啟，選 **View data**。確認 CSV 第 1 列作為欄位標頭。
4. 對每一欄點欄首或欄首箭頭 > **Edit column**，同時核對 Display name 與 Data type：

   | Column | Data type |
   |---|---|
   | `CatalogSKU` | Text |
   | `ProductName` | Text |
   | `PlantLineCode` | Text |
   | `PlantCode` | Text |
   | `Site` | Text |
   | `LineCode` | Text |
   | `ProductCategory` | Text |
   | `ShiftModel` | Text |
   | `PeakReadiness` | Yes/No |
   | `OwnerTeam` | Text |

5. 選 Table card 的 **...** > **Properties**（或 Table designer toolbar 的 **Properties**），在 **Edit table** 將 Display name 設為：

   ```text
   FATP Line Catalog
   ```

6. 在 **Primary column** 選既有的 `CatalogSKU`。若畫面無法選此欄，不要按 **Save and exit**，改走下方 Power Query。
7. 選 **Save**，再選 **Save and exit** 建立 Table 並開始背景匯入。

**直接 external-data preview 路徑**

1. 選 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上傳 `FATP-Line-Catalog.csv`，確認第 1 列是欄位標頭，並逐欄比對上表；點欄首 > **Edit column** 修正。
3. 開啟 **Edit table properties**，Display name 設為 `FATP Line Catalog`，並在 **Primary column** 選 `CatalogSKU`。
4. 若 preview 無法選既有的 `CatalogSKU`，不要按 **Create**，改走 Power Query；可選擇時才按 **Create**。

**Power Query 備援**

選 **Tables** > **Import** > **Import data** > **Text/CSV**，上傳 CSV 後選 **Load to new table**，Table name 使用 `FATP Line Catalog`，在 **Unique primary name column** 選 `CatalogSKU`，核對 Mapping，再選 **Next** > **Refresh manually** > **Publish**。

Table 建立後，開啟 **Solutions** > **Lab Exercises**（或核准的 Solution），確認 Table 已列出。若 **Preferred solution** 已自動加入就不需操作；未列出時才選 **Add existing** > **Table** 加入。

**驗證完成的匯入**

1. 開啟完成的 Table 並選 **Refresh**，只確認 Lab 的驗收條件：Table 有 **1,500 rows**。
2. 直接確認總筆數時，開啟 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新分頁網址中，將完整 query string（從 `?` 開始）替換為 `?$count=true&$top=1`，按 Enter 後確認 `"@odata.count": 1500`。

若立即少於 1,500 rows，稍後再 **Refresh**，等待背景匯入完成。

## 練習 3 - 加入 Peak Ramp Sources

在 Dataverse 匯入背景期間或完成後：

1. 開啟 **FATP Operations Agent** > **Knowledge** > **+ Add knowledge**。
2. 上傳：
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
3. 確認三份均為 **Ready**。
4. 確認 `Employee-Leave-and-Benefits-Guide.pdf` 與 `NIST ISO and quality management` 仍在。
5. 將 **Allow ungrounded responses** 與 **Use information from the Web** 保持 **Off**。

## 練習 4 - 加入 Dataverse Knowledge

1. 重新確認 table import 完成且 Dataverse search 已就緒。
2. 選取 **Knowledge** > **+ Add knowledge** > **Dataverse**。
3. 搜尋：

   ```text
   FATP Line Catalog
   ```

4. 只有 preview 顯示 `CatalogSKU` 與其他預期 columns 後才選取。
5. 選取 **Add to agent**，等候 Ready。若找不到，檢查 environment、display name、search setting 與 read permission，不建立 duplicate。

### 任務 4.1 - Synonyms 與 Glossary

| Column | Synonyms |
|---|---|
| `CatalogSKU` | `catalog SKU`, `SKU`, `catalog item` |
| `PlantLineCode` | `plant line`, `FATP line`, `line code` |
| `ProductCategory` | `category`, `product family` |
| `PeakReadiness` | `peak ready`, `readiness` |
| `OwnerTeam` | `owner`, `responsible team` |

Glossary：

| Term | Meaning |
|---|---|
| `FATP` | Final Assembly and Test |
| `CatalogSKU` | `EL-0001` 到 `EL-1500` 的 unique item key |
| `PlantLineCode` | 精確 plant/line key，例如 `TW-C2-L2-NET` |
| `Peak-ready` | `PeakReadiness` field，不代表 release approval |
| `Freeze` | 10 月 12–14 日 controlled line-change period |

### 任務 4.2 - 更新主 Agent Instructions

加入：

```text
# Peak Ramp and Catalog
- Answer Peak Ramp policy from Peak-Ramp-Playbook.pdf, Line-Execution-Guide.docx,
  and Peak-Ramp-FAQ.docx.
- Use FATP Line Catalog for exact CatalogSKU and PlantLineCode facts.
- Prefer one exact CatalogSKU anchor. For a line question, use the exact
  PlantLineCode as the anchor and return the requested attributes, not an unbounded
  list of all rows in that slice.
- Never list or summarize the whole 1,500-row table in response to a broad request.
- Do not borrow a flag, owner, category, or readiness value from another line.
- If catalog search fails or an anchor is absent, report the source failure honestly.
```

保留 Standard 01 與 Standard 02 的 source rules。

## 練習 5 - 測試 Exact Catalog Anchors

啟用 **Show activity map when testing**，每個 prompt 使用新 session。

| Prompt | 預期 |
|---|---|
| `What is CatalogSKU EL-0001 and which PlantLineCode owns it?` | Dataverse exact row |
| `For CatalogSKU EL-1500, return ProductName, PlantLineCode, and OwnerTeam.` | 最後控制列值，不捏造 |
| `For exact PlantLineCode TW-C2-L2-NET, what are the ProductCategory and OwnerTeam?` | 該 line anchor slice 的穩定屬性 |
| `Which catalog row has CatalogSKU EL-9999?` | 明確回報找不到 configured row |
| `List every FATP catalog row.` | 要求 anchor，不傾倒 whole table |

在 activity 或 citation 確認來源。Line question 不可暗中切換到其他 plant/line。

## 練習 6 - 限制 Conversational boosting Sources

### 任務 6.1 - 選定 Exact sources

1. 開啟 **Topics** > **System** > **Conversational boosting**。
2. 開啟 **Create generative answers** node。
3. 在 **Data sources** 開啟 **Search only selected sources**。
4. 只選：
   - `Employee-Leave-and-Benefits-Guide.pdf`
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
   - `FATP Line Catalog`
5. `NIST ISO and quality management` 不要選。
6. Node-level **Web search** 與 Agent-level broad web use 都保持 **Off**。
7. 若有 **Content moderation**，設為 **High**；選取 **Save**。

此 node-level source boundary 不會移除 Agent 其他 generative routes 使用的 named NIST source。

### 任務 6.2 - 測試 Selected-source node

若 UI 有 **Test node** 就直接測試；否則使用會路由至 **Conversational boosting** 的 prompt，並檢查 activity map。

```text
Using the selected internal sources, what is the Peak Shipment changeover window
and which ProductCategory belongs to CatalogSKU EL-0001?
```

預期：

- date 來自 Peak Ramp document；
- catalog facts 來自 Dataverse row；
- 此 node 不使用 NIST 或 broad web；
- source 可從 citation/activity 看見。

再開新 general conversation：

```text
According to the configured NIST source, what is ISO 9001 intended to support?
```

確認 restricted internal node 以外，仍能使用 named public NIST source。

## 練習 7 - 發佈並在 Teams 驗證

1. 確認 **Security** > **Authentication** 仍為 `Authenticate with Microsoft`。
2. 選取 **Publish**。
3. 開啟 **Channels** > **Microsoft 365 and Microsoft Teams**。
4. 若只做 Teams，清除不需要的 Microsoft 365 Copilot option。
5. 選取 **Add channel** > **See agent in Teams** > **Add** > **Open**。
6. 在 fresh Teams conversation 測試：

   ```text
   For CatalogSKU EL-0001, what is the PlantLineCode and ProductCategory?
   ```

   ```text
   What are the 12-14 October changeover requirements?
   ```

7. 確認第一題來自 Dataverse、第二題來自 Peak Ramp document。Source 不可用時，必須說明，不可替換成其他 line 或捏造值。

## 預期成果

| 檢查 | 完成 |
|---|---|
| Dataverse import 恰有 1,500 rows | [ ] |
| `CatalogSKU` 是 Dataverse primary name | [ ] |
| 4 份 internal documents 與 Dataverse 均 Ready | [ ] |
| Restricted node 只選 internal sources | [ ] |
| General conversation 仍可使用 named NIST source | [ ] |
| Teams 驗證完成，table/agent 保留供 Standard 04 使用 | [ ] |

前往 [Standard 04](../../standard-04-workflow-tools/zh-tw/index.md)。
