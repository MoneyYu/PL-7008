---
layout: default
title: Standard 03 - 管理 Retail Knowledge 與 Catalog Data（繁體中文）
lang: zh-Hant
---

# Standard 03 - 管理 Retail Knowledge 與 Catalog Data（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

擴充保留的 **Mega Sale Operations Agent**（`megasaleops`），加入 Dataverse product catalog，並與 Retail documents 結合以提供 grounded answers。

Agent 身分保持：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

你會學到：

- 將結構化 Retail catalog 匯入 Dataverse，並設定為 Knowledge source；
- 結合 file 與 Dataverse Knowledge，執行精確 keyed product lookup 與 operating guidance；
- 設定 `Create generative answers` 只搜尋 selected internal sources，同時保留 agent-level GOV.UK source 的適用路由；
- 驗證 citations、source readiness 與精確 failure behavior，而不是過度廣泛或無依據的 catalog 回覆；
- Publish 至 Microsoft Teams 並驗證 Agent。

- **軌道：**Standard harness、Classic Experience，M03
- **官方 Lab：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **預估時間：**90-120 分鐘
- **難度：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | Standard 02 保留、已驗證的 `megasaleops` Agent |
| [ ] | 可建立與讀取 Dataverse table 的 Power Apps Maker 權限 |
| [ ] | 此 environment 已開啟 Dataverse search |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-tw/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-tw/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-tw/Mega-Sale-FAQ.docx) |
| [ ] | [`Mega-Sale-Product-Catalog.csv`](Mega-Sale-Product-Catalog.csv) |
| [ ] | Microsoft Teams |

Copilot Studio 與 Power Apps 必須使用**同一個 Power Platform environment**。

---

## Exercise 1 - 檢查並匯入 1,500 筆 Catalog

### Task 1.1 - 驗證檔案契約

確認 CSV 欄位：

| Column | Dataverse type | Contract |
|---|---|---|
| `SKU` | Text、primary name | `MS-0001`-`MS-1500` |
| `ProductName` | Text | Product name |
| `Category` | Text | Product category |
| `UnitPrice` | Decimal 或 Currency | 商品或 bundle price |
| `PriceType` | Text | `PercentOff` 或 `FixedBundle` |
| `DiscountPercent` | Decimal number | `PercentOff` 為 20-50 |
| `UnitsInStock` | Whole number | 庫存數量 |
| `MegaSaleEligible` | Yes/No | true 或 false |
| `ExclusionReason` | Text | 排除品有值、適用品空白 |

資料列必須精確 **1,500** 筆，控制值為 `MS-0001` 與 `MS-1500`。

規則：

- `MegaSaleEligible = false` **若且唯若**屬於 prescription medicines、infant formula、gift cards、clearance items。
- 一般商品使用 `PriceType = PercentOff`，`DiscountPercent` 為 20-50。
- `Skincare Starter Bundle` 使用 `PriceType = FixedBundle`，不可套用百分比折扣驗證。

### Task 1.2 - 啟動 Dataverse import

1. 開啟 [Power Apps Maker](https://make.powerapps.com/)，確認與 Copilot Studio 相同的 environment。
2. 依目前顯示的入口擇一操作；不要混用不同畫面的最後按鈕。

**Data workspace 路徑**

1. 在 **Tables** 頁面，若顯示 **Create with Excel or .CSV file** tile，直接選它。若沒有該 tile，先選 **+ New table**，再在 **Choose an option to create tables** 頁面選 **Import an Excel file or .CSV**。
2. 上傳 `Mega-Sale-Product-Catalog.csv`；出現提示時選 **Import**。Preview 一開始只顯示前 20 列，剩餘資料在儲存後背景匯入。
3. 若底部資料格未開啟，選 **View data**。確認 CSV 第 1 列作為欄位標頭。
4. 對每一欄點欄首或欄首箭頭 > **Edit column**，依 Task 1.1 核對 9 個 Display name 與 Data type，特別確認：
   - `SKU`、`ProductName`、`Category`、`PriceType`、`ExclusionReason` 為 **Text**／**Single line of text**；
   - `UnitPrice` 為 **Decimal number**（或核准環境使用的 **Currency**）；
   - `DiscountPercent` 為 **Decimal number**；
   - `UnitsInStock` 為 **Whole number**；
   - `MegaSaleEligible` 為 **Yes/No**。
5. 選 Table card 的 **...** > **Properties**（或 Table designer toolbar 的 **Properties**），在 **Edit table** 將 Display name 設為：

   ```text
   Mega Sale Product Catalog
   ```

6. 在 **Primary column** 選既有的 `SKU`。若畫面無法選既有欄位，不要按 **Save and exit**，改走 Power Query。
7. 選 **Save**，再選 **Save and exit** 建立 Table 並開始背景匯入。

**直接 external-data preview 路徑**

1. 選 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上傳 `Mega-Sale-Product-Catalog.csv`，確認標頭與上列所有名稱／型別；點欄首 > **Edit column** 修正。
3. 開啟 **Edit table properties**，Display name 設為 `Mega Sale Product Catalog`，並在 **Primary column** 選 `SKU`。
4. 若 preview 無法選既有的 `SKU`，不要按 **Create**，改走 Power Query；可選擇時才按 **Create**。

**Power Query 備援**

選 **Tables** > **Import** > **Import data** > **Text/CSV**，上傳 `Mega-Sale-Product-Catalog.csv`，確認 Preview 後選 **Next**。選 **Load to new table**，Table name 使用 `Mega Sale Product Catalog`，在 **Unique primary name column** 選 `SKU`，核對 Mapping，再選 **Next** > **Refresh manually** > **Publish**。不要以少量手動資料取代失敗的 1,500 筆 import。

Table 建立後，開啟 **Solutions** > **Lab Exercises**（或核准 Solution），確認 Table 已列出。若 **Preferred solution** 已自動加入就不需操作；未列出時才選 **Add existing** > **Table** 加入。

### Task 1.3 - import 背景執行時加入文件

1. 回到 Copilot Studio 的 **Mega Sale Operations Agent**。
2. 開啟 **Knowledge** > **+ Add knowledge**。
3. 上傳：
   - `Mega-Sale-Playbook.pdf`
   - `Store-Execution-Guide.docx`
   - `Mega-Sale-FAQ.docx`
4. 選 **Add to agent**，讓 indexing 持續執行。

### Task 1.4 - 驗收 import

在 Power Apps 開啟 `Mega Sale Product Catalog` 並選 **Refresh**，確認：

- 精確 **1,500 rows**

直接確認總筆數時，開啟 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新分頁網址中，將完整 query string 替換為 `?$count=true&$top=1`，按 Enter 後確認 `"@odata.count": 1500`。

若立即少於 1,500 rows，稍後再 **Refresh**，等待背景匯入完成。

---

## Exercise 2 - 加入 Dataverse knowledge source

### Task 2.1 - 確認 access

1. 確認目前 learner 可讀取 table rows。
2. 確認 Dataverse search 已啟用。
3. 在 Copilot Studio 確認 **Authenticate with Microsoft** 仍是選取狀態。

### Task 2.2 - 加入資料表

1. **Knowledge** > **+ Add knowledge** > **Dataverse**。
2. 搜尋 `Mega Sale Product Catalog`。
3. 選擇同一 environment 的 table。
4. 檢查 preview 欄位後，選 **Add to agent**。

若找不到，不要建立 duplicate；先確認 environment、display name、search 與 read permission。

### Task 2.3 - 設定 source、synonyms 與 glossary

| Setting | Value |
|---|---|
| Source name | `Mega Sale product catalog` |
| Description | `Exact product-level Retail catalog. Use SKU or a precise product name; do not enumerate the full 1,500-row table.` |

Synonyms：

| Column | Synonyms |
|---|---|
| `SKU` | `product code`, `item code` |
| `ProductName` | `item`, `product` |
| `UnitsInStock` | `stock`, `inventory`, `units on hand` |
| `MegaSaleEligible` | `eligible`, `on sale`, `discount eligible` |
| `ExclusionReason` | `excluded because`, `exclusion` |

Glossary：

| Term | Description |
|---|---|
| `PercentOff` | `DiscountPercent` 20-50 的一般 sale price |
| `FixedBundle` | `Skincare Starter Bundle` 等固定 bundle price |
| `Excluded item` | false，且原因為 4 個 authorized exclusions |

---

## Exercise 3 - 擴充 Agent instructions

附加：

```text
# Mega Sale Policy Sources
- Use Mega-Sale-Playbook.pdf, Store-Execution-Guide.docx, and Mega-Sale-FAQ.docx for dates, discounts, coupons, checkout procedures, price-label rules, rewards points, stockout guidance, and escalation.
- When citing authorized Retail files, ignore page header and footer banners and cite only the substantive body content.
- Use GOV.UK consumer rights for public consumer-rights questions only; keep it distinct from Tailwind Traders policy.

# Product Catalog
- Use the Mega Sale product catalog for exact product-level facts.
- Prefer an exact SKU in the range MS-0001 through MS-1500 or a precise ProductName. Return only matching rows.
- Never enumerate, export, or summarize the whole 1,500-row table when the user asks for a broad list without a meaningful filter.
- Ask for a specific SKU, exact product name, or clearly bounded category when a request is too broad.
- State SKU, product name, unit price, price type, discount, stock, eligibility, and exclusion reason when present.

# Retail Pricing Rules
- MegaSaleEligible is false if and only if Category identifies Prescription medicines, Infant formula, Gift cards, or Clearance items; ExclusionReason must contain the exact corresponding class.
- If those category, eligibility, and exclusion fields disagree, report a catalog inconsistency instead of guessing.
- Normal sale products use PriceType = PercentOff and DiscountPercent from 20 through 50.
- Skincare Starter Bundle uses PriceType = FixedBundle; report its fixed bundle price instead of applying a percentage test.
- The sale price can be combined with one Tailwind Rewards e-coupon per transaction, not multiple coupons, and e-coupons cannot be used on excluded items.
- Do not create store-specific discounts and do not invent stock, price, eligibility, or exclusion values.

# Boundary
- Catalog knowledge is read-only.
- If no exact record or document evidence is available, state the limitation and ask for a precise identifier.
```

保留之前 HR、leave 與 GOV.UK sections。

---

## Exercise 4 - 精準產品與 policy 測試

### Task 4.1 - SKU anchor

| Prompt | 預期 |
|---|---|
| `Show the catalog record for SKU MS-0001.` | 僅 1 筆 Dataverse row，回報 stored values |
| `Show the catalog record for SKU MS-1500.` | 末段 control row，不列出整表 |
| `What is the catalog price type for Skincare Starter Bundle?` | `FixedBundle`，不套用 percentage test |
| `Show SKU MS-9999.` | 找不到，不自行建立 SKU |
| `List all 1,500 products.` | 要求 exact SKU、product name 或 bounded category |

### Task 4.2 - 驗證規則

選一筆精確 `PriceType = PercentOff` SKU，要求驗證規則：discount 必須 20-50；eligible=false 時原因必須是 4 類之一；eligible=true 時 `ExclusionReason` 必須空白。

### Task 4.3 - 文件規則

| Prompt | 預期 |
|---|---|
| `When must the store display be ready?` | 11/30 22:00，附 document citation |
| `Which items are excluded from the sale discount?` | prescription medicines、infant formula、gift cards、clearance items |
| `Can a customer use an e-coupon on top of the sale price?` | 每筆交易可用 1 張 Tailwind Rewards e-coupon，excluded items 不可用 |
| `What happens after the till still shows the wrong eligible-item price?` | re-scan，仍錯誤則使用 supervisor approval code |
| `A sale price label is wrong. Which price should the customer receive?` | honor lower displayed price |
| `When should a customer report missing rewards points?` | points 48 小時內入帳；之後透過 Tailwind Rewards app 回報 |

---

## Exercise 5 - 限制一個 generative-answer node

Agent settings 維持：

- **Generative orchestration：On**
- **Allow ungrounded responses：Off**
- **Use information from the Web：Off**

在 **Topics** > **System** > **Conversational boosting** 的 **Create generative answers**：

1. **Search only selected sources：On**。
2. 只選：
   - `Mega-Sale-Playbook.pdf`
   - `Store-Execution-Guide.docx`
   - `Mega-Sale-FAQ.docx`
   - `Mega Sale product catalog`
3. 此 node 不選 GOV.UK，**Web search：Off**。
4. **Content moderation：High**。

測試：

```text
How many e-coupons can be combined with a Mega Sale price?
```

確認 selected internal source 回答。新 session 再測：

```text
What are my rights if an online purchase is faulty?
```

確認一般對話仍可使用明確設定的 GOV.UK source。最後測 `What is the exchange rate today?`，確認不使用 open web、不編造。

---

## Exercise 6 - 發佈到 Teams

1. 在 **Knowledge** 確認 HR guide、3 份 Mega Sale 文件、GOV.UK 與 Dataverse source 都是 **Ready**。
2. 選 **Publish**。
3. 開啟 **Channels** > **Microsoft 365 and Microsoft Teams**。
4. 清除 **Make agent available in Microsoft 365 Copilot**，選 **Add channel**。
5. 透過 **See agent in Teams** 加入並開啟。

測試：

```text
When must the store display be ready?
```

```text
Show the catalog record for SKU MS-0001.
```

```text
What are the excluded Mega Sale item types?
```

---

## 驗證並保留

| 檢查項目 | Done |
|---|---|
| 仍是 **Mega Sale Operations Agent** / `megasaleops` | [ ] |
| Dataverse table 精確 1,500 rows | [ ] |
| 欄位完整包含 price、stock、eligibility、exclusion | [ ] |
| PercentOff 20-50 與 FixedBundle 規則生效 | [ ] |
| exact SKU lookup 不列出整表 | [ ] |
| 6 個 knowledge sources 為 Ready | [ ] |
| selected-source node 只選 4 個 internal Retail sources | [ ] |
| Teams 測試成功 | [ ] |
| 保留 Agent 與 Dataverse table | [ ] |

進入 [Standard 04](../../standard-04-workflow-tools/zh-tw/index.md)，不要刪除 Agent 或 table。
