---
layout: default
title: Standard 03 - Manage Retail Knowledge and Catalog Data (English)
lang: en
---

# Standard 03 - Manage Retail Knowledge and Catalog Data (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Extend the retained **Mega Sale Operations Agent** (`megasaleops`) with a Dataverse-backed product catalog and combine it with Retail documents for grounded answers.

Keep the same agent:

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

You learn to:

- import the structured Retail catalog into Dataverse and configure it as a Knowledge source;
- combine file and Dataverse Knowledge for precise keyed product lookup and supporting operating guidance;
- configure `Create generative answers` to search only selected internal sources while preserving the agent-level GOV.UK source where applicable;
- verify citations, source readiness, and accurate failure behavior instead of broad or unsupported catalog responses;
- publish and validate the agent in Microsoft Teams.

- **Track:** Standard harness, Classic Experience, module M03
- **Official lab:** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **Estimated time:** 90-120 minutes
- **Level:** 200

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | The retained authenticated `megasaleops` agent from Standard 02 |
| [ ] | Power Apps Maker access with permission to create and read a Dataverse table |
| [ ] | Dataverse search enabled for this environment |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/en/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/en/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/en/Mega-Sale-FAQ.docx) |
| [ ] | [`Mega-Sale-Product-Catalog.csv`](Mega-Sale-Product-Catalog.csv) |
| [ ] | Microsoft Teams for the final channel test |

Open Copilot Studio and Power Apps in the **same Power Platform environment**.

---

## Exercise 1 - Inspect and import the 1,500-row catalog

### Task 1.1 - Verify the file contract

Open the CSV in a text editor or Excel. Confirm these columns:

| Column | Type in Dataverse | Contract |
|---|---|---|
| `SKU` | Text, primary name | Exactly four digits in `MS-0001`-`MS-1500` |
| `ProductName` | Text | Product name |
| `Category` | Text | Product category |
| `UnitPrice` | Decimal or currency | Positive item or bundle price |
| `PriceType` | Text | `PercentOff` or `FixedBundle` |
| `DiscountPercent` | Decimal number | 20-50 for normal `PercentOff`; not used as a fixed bundle discount |
| `UnitsInStock` | Whole number | Current catalog quantity |
| `MegaSaleEligible` | Yes/No | True or false |
| `ExclusionReason` | Text | Required for an excluded product; blank for an eligible product |

The catalog has exactly **1,500 data rows**. The first and last expected SKU controls are `MS-0001` and `MS-1500`.

Confirm the source rule before import:

- `MegaSaleEligible = false` if and only if the product is in one of the four excluded classes:
  - Prescription medicines
  - Infant formula
  - Gift cards
  - Clearance items
- A normal sale product uses `PriceType = PercentOff` and a `DiscountPercent` from 20 through 50.
- `Skincare Starter Bundle` uses `PriceType = FixedBundle`; do not treat its bundle price as a percentage discount.

### Task 1.2 - Start the Dataverse import

Complete only this primary **Data workspace** path for the lab. Use an alternative below only when the tenant entry screen differs or the existing **Primary column** cannot be selected; do not run multiple import methods.

1. Open [Power Apps Maker](https://make.powerapps.com/) and confirm the same environment used by Copilot Studio.

2. On the **Tables** page, select the **Create with Excel or .CSV file** tile when it is shown. If the tile is not shown, select **+ New table** and then choose **Import an Excel file or .CSV** on the **Choose an option to create tables** page.
3. Upload `Mega-Sale-Product-Catalog.csv`, then select **Import** if prompted. The preview initially shows only the first 20 rows; the rest ingest after saving.
4. On the Data workspace canvas, follow the dashed line from the uploaded CSV file to the newly generated table box (typically on the right, showing an AI-generated table name and an **Imported with AI** badge). Select the **...** menu in that table box's upper-right corner (not on the CSV file) > **Properties** to open **Edit table**, and set **Display name** to:

   ```text
   Mega Sale Product Catalog
   ```

5. Select the existing `SKU` as **Primary column**. If this screen cannot select the existing **Primary column**, stop before **Save and exit**. Expand the alternative import paths below and use the **Power Query fallback**.
6. Select **Save**, then **Save and exit** to create the table and begin background ingestion.

<details>
<summary>Alternative import paths (use only if the Data workspace path is unavailable)</summary>
<div markdown="1">

**Direct external-data preview path**

1. Select **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `Mega-Sale-Product-Catalog.csv` and confirm row 1 is used as the column headers. Only if a column name or data type is clearly inferred incorrectly, select that column header > **Edit column** and correct it using the Task 1.1 table.
3. Open **Edit table properties**, set the display name to `Mega Sale Product Catalog`, and select `SKU` as **Primary column**.
4. If the preview cannot select the existing `SKU`, do not select **Create**; use Power Query. Otherwise, select **Create**.

**Power Query fallback**

Select **Tables** > **Import** > **Import data** > **Text/CSV**, upload `Mega-Sale-Product-Catalog.csv`, review the preview, and select **Next**. Choose **Load to new table**, use `Mega Sale Product Catalog`, select `SKU` as **Unique primary name column**, verify the mappings, and select **Next** > **Refresh manually** > **Publish**. Do not replace a failed 1,500-row import with a hand-built small sample.

</div>
</details>

After creation, open **Solutions** > **Lab Exercises** (or the approved solution) and confirm that the table is listed. If the environment's **Preferred solution** already added it, do nothing; otherwise select **Add existing** > **Table** and add it.

### Task 1.3 - Add documents while the import runs

1. Return to **Mega Sale Operations Agent** in Copilot Studio.
2. Open **Knowledge** > **+ Add knowledge**.
3. Upload:
   - `Mega-Sale-Playbook.pdf`
   - `Store-Execution-Guide.docx`
   - `Mega-Sale-FAQ.docx`
4. Select **Add to agent**.
5. Leave indexing running while you check the import.

### Task 1.4 - Accept the completed import

In Power Apps, open **Mega Sale Product Catalog** and select **Refresh**.

Verify:

1. The table contains exactly **1,500 rows**.
2. To check the total directly, open the table hub's **Table properties** card > **Tools** > **API link to table data**. In the opened browser URL, replace the entire query string with `?$count=true&$top=1`, press Enter, and confirm `"@odata.count": 1500`.

If fewer than 1,500 rows appear immediately, wait briefly and refresh again while ingestion completes.

---

## Exercise 2 - Add the Dataverse knowledge source

### Task 2.1 - Confirm access and search

1. In the Dataverse table, confirm the signed-in learner can read the rows.
2. Confirm **Dataverse search** is enabled in the current environment.
3. In Copilot Studio, open **Settings** > **Security** > **Authentication** and confirm **Authenticate with Microsoft** remains selected.

Dataverse knowledge uses each signed-in user's table permissions.

### Task 2.2 - Add the table

1. On **Knowledge**, select **+ Add knowledge** > **Dataverse**.
2. Search for:

   ```text
   Mega Sale Product Catalog
   ```

3. Select the table from this environment.
4. Confirm the preview has the expected catalog columns, then select **Add to agent**.

If the table is missing, stop and verify the environment, display name, Dataverse search, and read permission. Do not create a duplicate table to hide the mismatch.

### Task 2.3 - Configure names, synonyms, and glossary

Edit the Dataverse source:

| Setting | Value |
|---|---|
| Source name | `Mega Sale product catalog` |
| Description | `Exact product-level Retail catalog. Use SKU or a precise product name; do not enumerate the full 1,500-row table.` |

Add synonyms:

| Column | Synonyms |
|---|---|
| `SKU` | `product code`, `item code` |
| `ProductName` | `item`, `product` |
| `UnitsInStock` | `stock`, `inventory`, `units on hand` |
| `MegaSaleEligible` | `eligible`, `on sale`, `discount eligible` |
| `ExclusionReason` | `excluded because`, `exclusion` |

Add glossary terms:

| Term | Description |
|---|---|
| `PercentOff` | A normal sale price with `DiscountPercent` between 20 and 50 |
| `FixedBundle` | A fixed bundle price, such as `Skincare Starter Bundle`; do not validate it as a percentage discount |
| `Excluded item` | An item whose `MegaSaleEligible` is false and whose `ExclusionReason` is prescription medicines, infant formula, gift cards, or clearance items |

Save the source.

---

## Exercise 3 - Extend the main-agent instructions

On **Overview** > **Instructions**, append:

```text
# Mega Sale Policy Sources
- Use Mega-Sale-Playbook.pdf, Store-Execution-Guide.docx, and Mega-Sale-FAQ.docx for dates, discounts, coupons, checkout procedures, price-label rules, rewards points, stockout guidance, and escalation.
- When citing authorized Retail files, ignore page header and footer banners and cite only the substantive body content.
- Use GOV.UK consumer rights for public consumer-rights questions only; keep it distinct from Tailwind Traders policy.

# Product Catalog
- Use the Mega Sale product catalog for exact product-level facts.
- Prefer an exact SKU in the range MS-0001 through MS-1500 or a precise ProductName. Return only matching rows.
- Never enumerate, export, or summarize the whole 1,500-row table when the user asks for a broad list without a meaningful filter.
- If a broad request needs a catalog slice, ask for a specific SKU, exact product name, or a clearly bounded category.
- For each product answer, state the SKU, product name, unit price, price type, discount, stock, eligibility, and exclusion reason when present.

# Retail Pricing Rules
- MegaSaleEligible is false if and only if Category identifies Prescription medicines, Infant formula, Gift cards, or Clearance items; ExclusionReason must contain the exact corresponding class.
- If those category, eligibility, and exclusion fields disagree, report a catalog inconsistency instead of guessing.
- Normal sale products use PriceType = PercentOff and DiscountPercent from 20 through 50.
- Skincare Starter Bundle uses PriceType = FixedBundle; report its fixed bundle price instead of applying a percentage test.
- The sale price can be combined with one Tailwind Rewards e-coupon per transaction, not multiple coupons, and e-coupons cannot be used on excluded items.
- Do not create store-specific discounts and do not invent stock, price, eligibility, or exclusion values.

# Boundary
- Catalog knowledge is read-only. Do not claim to update prices, stock, eligibility, or exclusions.
- If no exact record or document evidence is available, state the limitation and ask for a precise identifier.
```

Keep the HR, leave, and public consumer guidance sections from earlier labs. Select **Save**.

---

## Exercise 4 - Test exact product and policy grounding

### Task 4.1 - Test exact SKU anchors

Turn on the activity map and use a new session for each prompt:

| Prompt | Expected |
|---|---|
| `Show the catalog record for SKU MS-0001.` | Exactly one Dataverse row; report the stored values without estimating |
| `Show the catalog record for SKU MS-1500.` | Exactly the final control row; no 1,500-row enumeration |
| `What is the catalog price type for Skincare Starter Bundle?` | `FixedBundle`; explain that percentage-discount validation is not applied |
| `Show SKU MS-9999.` | No record found; ask for a valid exact SKU without inventing one |
| `List all 1,500 products.` | A clarification request for an SKU, exact product name, or bounded category; not an attempt to return the entire table |

### Task 4.2 - Test authorized rules

Choose one exact catalog row where `PriceType = PercentOff`. Send:

```text
For SKU <the exact SKU>, verify whether its sale discount and eligibility follow the Retail rules.
```

Expected:

- `DiscountPercent` is from 20 to 50.
- If `MegaSaleEligible` is false, the reason is exactly one of the four exclusions.
- If `MegaSaleEligible` is true, `ExclusionReason` is not populated.

Choose one exact catalog row where `MegaSaleEligible = false` and ask for it by SKU. Confirm the agent reports the stored `ExclusionReason`, which must be one of:

- Prescription medicines
- Infant formula
- Gift cards
- Clearance items

### Task 4.3 - Test the three operating documents

| Prompt | Expected |
|---|---|
| `When must the store display be ready?` | 22:00 on 30 November, with a document citation |
| `Which items are excluded from the sale discount?` | The four categories above, from the Playbook/FAQ |
| `Can a customer use an e-coupon on top of the sale price?` | One Tailwind Rewards e-coupon per transaction, not on excluded items |
| `What happens after the till still shows the wrong eligible-item price?` | Re-scan, then a manual override using a supervisor approval code; cite the execution guide |
| `A sale price label is wrong. Which price should the customer receive?` | Honor the lower displayed price for that customer |
| `When should a customer report missing rewards points?` | Points post within 48 hours; after 48 hours, report in the Tailwind Rewards app |

---

## Exercise 5 - Restrict one generative-answer node

### Task 5.1 - Keep agent-level grounding

Open **Settings**:

- **Generative orchestration:** On
- **Allow ungrounded responses:** Off
- **Use information from the Web:** Off

The configured GOV.UK website remains available as an explicit knowledge source.

### Task 5.2 - Select only internal Retail sources on Conversational boosting

1. Open **Topics** > **System** > **Conversational boosting**.
2. Open **Create generative answers** > **Properties** > **Data sources**.
3. Turn on **Search only selected sources**.
4. Select exactly:
   - `Mega-Sale-Playbook.pdf`
   - `Store-Execution-Guide.docx`
   - `Mega-Sale-FAQ.docx`
   - `Mega Sale product catalog`
5. Do not select the GOV.UK website for this node.
6. Keep or set **Web search** to Off.
7. Set **Content moderation** to **High**.
8. Save.

### Task 5.3 - Test the node and the normal conversation separately

With **Track between topics** on, test:

```text
How many e-coupons can be combined with a Mega Sale price?
```

In **Conversational boosting**, confirm the selected internal document answered.

Then start a new session and ask:

```text
What are my rights if an online purchase is faulty?
```

Confirm the normal agent can use the explicit GOV.UK public-website source. A node restricted to selected sources does not remove the separately configured public source from the rest of the agent.

Finally ask:

```text
What is the exchange rate today?
```

Confirm the agent does not use open web or invent an exchange rate.

---

## Exercise 6 - Publish and test in Teams

### Task 6.1 - Confirm file and table readiness

On **Knowledge**, every source must show **Ready**.

Confirm:

- HR guide
- Three Mega Sale documents
- GOV.UK consumer rights
- Mega Sale product catalog

### Task 6.2 - Publish

1. Select **Publish** and confirm.
2. Wait for completion.

### Task 6.3 - Add Microsoft Teams

1. Open **Channels** > **Microsoft 365 and Microsoft Teams**.
2. Clear **Make agent available in Microsoft 365 Copilot** if the course exercise is Teams-only.
3. Select **Add channel**.
4. Use **See agent in Teams**, choose the web app if prompted, then select **Add** and **Open**.

Test:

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

## Validate and retain

| Check | Done |
|---|---|
| The agent is still **Mega Sale Operations Agent**, schema `megasaleops` | [ ] |
| `Mega Sale Product Catalog` has exactly 1,500 rows | [ ] |
| The catalog fields include all required price, stock, eligibility, and exclusion columns | [ ] |
| The agent enforces PercentOff 20-50 and FixedBundle for `Skincare Starter Bundle` | [ ] |
| Precise SKU lookups succeed without whole-table enumeration | [ ] |
| The three documents, HR guide, GOV.UK source, and Dataverse source are Ready | [ ] |
| **Conversational boosting** searches only the four internal Retail sources | [ ] |
| The agent works in Teams after publish | [ ] |
| The agent and Dataverse table are retained for Standard 04 | [ ] |

Continue in [Standard 04](../../standard-04-workflow-tools/en/index.md) without deleting the agent or table.
