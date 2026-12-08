---
layout: default
title: Standard 03 - 管理 Retail Knowledge 与 Catalog Data（简体中文）
lang: zh-Hans
---

# Standard 03 - 管理 Retail Knowledge 与 Catalog Data（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本 Lab

扩展保留的 **Mega Sale Operations Agent**（`megasaleops`），添加 Dataverse product catalog，并与 Retail documents 结合以提供 grounded answers。

Agent 身份保持：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

你将学会：

- 将结构化 Retail catalog 导入 Dataverse，并配置为 Knowledge source；
- 结合 file 与 Dataverse Knowledge，执行准确 keyed product lookup 和 operating guidance；
- 配置 `Create generative answers` 仅搜索 selected internal sources，同时保留 agent-level GOV.UK source 的适用路由；
- 验证 citations、source readiness 和准确 failure behavior，而不是过度宽泛或无依据的 catalog 回复；
- Publish 到 Microsoft Teams 并验证 Agent。

- **路线：**Standard harness、Classic Experience，M03
- **官方 Lab：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **预计时间：**90-120 分钟
- **难度：**200

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | Standard 02 保留、已验证的 `megasaleops` agent |
| [ ] | 可创建和读取 Dataverse table 的 Power Apps Maker 权限 |
| [ ] | 当前 environment 已启用 Dataverse search |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-cn/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-cn/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-cn/Mega-Sale-FAQ.docx) |
| [ ] | [`Mega-Sale-Product-Catalog.csv`](Mega-Sale-Product-Catalog.csv) |
| [ ] | Microsoft Teams |

Copilot Studio 和 Power Apps 必须使用**同一个 Power Platform environment**。

---

## Exercise 1 - 检查并导入 1,500 行 Catalog

### Task 1.1 - 验证文件契约

确认 CSV 字段：

| Column | Dataverse type | Contract |
|---|---|---|
| `SKU` | Text、primary name | `MS-0001`-`MS-1500` |
| `ProductName` | Text | Product name |
| `Category` | Text | Product category |
| `UnitPrice` | Decimal 或 Currency | 商品或 bundle price |
| `PriceType` | Text | `PercentOff` 或 `FixedBundle` |
| `DiscountPercent` | Decimal number | `PercentOff` 为 20-50 |
| `UnitsInStock` | Whole number | 库存数量 |
| `MegaSaleEligible` | Yes/No | true 或 false |
| `ExclusionReason` | Text | 排除品有值、适用品为空 |

数据行必须精确 **1,500** 行，控制值为 `MS-0001` 和 `MS-1500`。

规则：

- `MegaSaleEligible = false` **当且仅当**属于 prescription medicines、infant formula、gift cards、clearance items。
- 一般商品使用 `PriceType = PercentOff`，`DiscountPercent` 为 20-50。
- `Skincare Starter Bundle` 使用 `PriceType = FixedBundle`，不得套用百分比折扣验证。

### Task 1.2 - 启动 Dataverse import

1. 打开 [Power Apps Maker](https://make.powerapps.com/)，确认与 Copilot Studio 相同的 environment。
2. 根据当前显示的入口任选一项；不要混用不同画面的最后按钮。

**Data workspace 路径**

1. 在 **Tables** 页面，若显示 **Create with Excel or .CSV file** tile，直接选择它。若没有该 tile，先选择 **+ New table**，再在 **Choose an option to create tables** 页面选择 **Import an Excel file or .CSV**。
2. 上传 `Mega-Sale-Product-Catalog.csv`；出现提示时选择 **Import**。Preview 一开始只显示前 20 行，剩余数据在保存后后台导入。
3. 如果底部数据网格未打开，选择 **View data**。确认 CSV 第 1 行作为列标题。
4. 对每一列单击列标题或标题箭头 > **Edit column**，按 Task 1.1 核对 9 个 Display name 与 Data type，特别确认：
   - `SKU`、`ProductName`、`Category`、`PriceType`、`ExclusionReason` 为 **Text** / **Single line of text**；
   - `UnitPrice` 为 **Decimal number**（或已批准环境使用的 **Currency**）；
   - `DiscountPercent` 为 **Decimal number**；
   - `UnitsInStock` 为 **Whole number**；
   - `MegaSaleEligible` 为 **Yes/No**。
5. 选择 Table card 的 **...** > **Properties**（或 Table designer toolbar 的 **Properties**），在 **Edit table** 将 Display name 设为：

   ```text
   Mega Sale Product Catalog
   ```

6. 在 **Primary column** 选择现有的 `SKU`。如果画面无法选择现有列，不要选择 **Save and exit**，改用 Power Query。
7. 选择 **Save**，再选择 **Save and exit** 创建 Table 并开始后台导入。

**直接 external-data preview 路径**

1. 选择 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上传 `Mega-Sale-Product-Catalog.csv`，确认标题与上列全部名称／类型；单击列标题 > **Edit column** 修正。
3. 打开 **Edit table properties**，Display name 设为 `Mega Sale Product Catalog`，并在 **Primary column** 选择 `SKU`。
4. 如果 preview 无法选择现有 `SKU`，不要选择 **Create**，改用 Power Query；能够选择时再选择 **Create**。

**Power Query 备用路径**

选择 **Tables** > **Import** > **Import data** > **Text/CSV**，上传 `Mega-Sale-Product-Catalog.csv`，确认 Preview 后选择 **Next**。选择 **Load to new table**，Table name 使用 `Mega Sale Product Catalog`，在 **Unique primary name column** 选择 `SKU`，核对 Mapping，再选择 **Next** > **Refresh manually** > **Publish**。不得用少量手工数据替代失败的 1,500 行 import。

Table 创建后，打开 **Solutions** > **Lab Exercises**（或已批准 Solution），确认 Table 已列出。若 **Preferred solution** 已自动添加，不需操作；未列出时才选择 **Add existing** > **Table** 添加。

### Task 1.3 - import 后台运行时添加文档

1. 返回 Copilot Studio 中的 **Mega Sale Operations Agent**。
2. 打开 **Knowledge** > **+ Add knowledge**。
3. 上传：
   - `Mega-Sale-Playbook.pdf`
   - `Store-Execution-Guide.docx`
   - `Mega-Sale-FAQ.docx`
4. 选择 **Add to agent**，让 indexing 持续运行。

### Task 1.4 - 验收 import

在 Power Apps 打开 `Mega Sale Product Catalog` 并选择 **Refresh**，确认：

- 精确 **1,500 rows**

直接确认总行数时，打开 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新标签页网址中，将完整 query string 替换为 `?$count=true&$top=1`，按 Enter 后确认 `"@odata.count": 1500`。

如果立即少于 1,500 rows，稍后再 **Refresh**，等待后台导入完成。

---

## Exercise 2 - 添加 Dataverse knowledge source

### Task 2.1 - 确认 access

1. 确认当前 learner 可读取 table rows。
2. 确认 Dataverse search 已启用。
3. 在 Copilot Studio 确认 **Authenticate with Microsoft** 仍选中。

### Task 2.2 - 添加 table

1. **Knowledge** > **+ Add knowledge** > **Dataverse**。
2. 搜索 `Mega Sale Product Catalog`。
3. 选择同一 environment 中的 table。
4. 检查 preview 字段后选择 **Add to agent**。

如果找不到，不要创建 duplicate；先确认 environment、display name、search 和 read permission。

### Task 2.3 - 配置 source、synonyms 和 glossary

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
| `Excluded item` | false，且原因是 4 个获准 exclusion |

---

## Exercise 3 - 扩展 Agent instructions

追加：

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

保留之前 HR、leave 和 GOV.UK sections。

---

## Exercise 4 - 精确产品与 policy 测试

### Task 4.1 - SKU anchor

| Prompt | 预期 |
|---|---|
| `Show the catalog record for SKU MS-0001.` | 仅 1 行 Dataverse row，报告 stored values |
| `Show the catalog record for SKU MS-1500.` | 末段 control row，不列出整表 |
| `What is the catalog price type for Skincare Starter Bundle?` | `FixedBundle`，不套用 percentage test |
| `Show SKU MS-9999.` | 找不到，不创建 SKU |
| `List all 1,500 products.` | 要求 exact SKU、product name 或 bounded category |

### Task 4.2 - 验证规则

选择一条精确 `PriceType = PercentOff` 的 SKU，要求验证规则：discount 必须 20-50；eligible=false 时原因必须是 4 类之一；eligible=true 时 `ExclusionReason` 必须为空。

### Task 4.3 - 文档规则

| Prompt | 预期 |
|---|---|
| `When must the store display be ready?` | 11/30 22:00，附 document citation |
| `Which items are excluded from the sale discount?` | prescription medicines、infant formula、gift cards、clearance items |
| `Can a customer use an e-coupon on top of the sale price?` | 每笔交易可用 1 张 Tailwind Rewards e-coupon，excluded items 不可用 |
| `What happens after the till still shows the wrong eligible-item price?` | re-scan，仍错误则使用 supervisor approval code |
| `A sale price label is wrong. Which price should the customer receive?` | honor lower displayed price |
| `When should a customer report missing rewards points?` | points 48 小时内入账；之后通过 Tailwind Rewards app 报告 |

---

## Exercise 5 - 限制一个 generative-answer node

Agent settings 保持：

- **Generative orchestration：On**
- **Allow ungrounded responses：Off**
- **Use information from the Web：Off**

在 **Topics** > **System** > **Conversational boosting** 的 **Create generative answers**：

1. **Search only selected sources：On**。
2. 只选：
   - `Mega-Sale-Playbook.pdf`
   - `Store-Execution-Guide.docx`
   - `Mega-Sale-FAQ.docx`
   - `Mega Sale product catalog`
3. 此 node 不选 GOV.UK，**Web search：Off**。
4. **Content moderation：High**。

测试：

```text
How many e-coupons can be combined with a Mega Sale price?
```

确认 selected internal source 回答。新 session 再测试：

```text
What are my rights if an online purchase is faulty?
```

确认一般对话仍可使用明确配置的 GOV.UK source。最后测试 `What is the exchange rate today?`，确认不使用 open web、不编造。

---

## Exercise 6 - 发布到 Teams

1. 在 **Knowledge** 确认 HR guide、3 份 Mega Sale 文档、GOV.UK 和 Dataverse source 均为 **Ready**。
2. 选择 **Publish**。
3. 打开 **Channels** > **Microsoft 365 and Microsoft Teams**。
4. 清除 **Make agent available in Microsoft 365 Copilot**，选择 **Add channel**。
5. 通过 **See agent in Teams** 添加并打开。

测试：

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

## 验证并保留

| 检查项 | Done |
|---|---|
| 仍是 **Mega Sale Operations Agent** / `megasaleops` | [ ] |
| Dataverse table 精确 1,500 rows | [ ] |
| 字段完整包含 price、stock、eligibility、exclusion | [ ] |
| PercentOff 20-50 与 FixedBundle 规则生效 | [ ] |
| exact SKU lookup 不列出整表 | [ ] |
| 6 个 knowledge sources 为 Ready | [ ] |
| selected-source node 只选 4 个 internal Retail sources | [ ] |
| Teams 测试成功 | [ ] |
| 保留 agent 和 Dataverse table | [ ] |

进入 [Standard 04](../../standard-04-workflow-tools/zh-cn/index.md)，不要删除 agent 或 table。
