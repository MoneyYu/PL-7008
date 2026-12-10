---
layout: default
title: Standard 03 - Add FATP Catalog Knowledge (English)
lang: en
---

# Standard 03 - Add FATP Catalog Knowledge (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

Extend **FATP Operations Agent** with a Dataverse-backed structured catalog and combine it with file Knowledge for precise, grounded operating answers.

You learn to:

- import the structured catalog into Dataverse and make it available as a Knowledge source;
- combine file and Dataverse Knowledge for exact keyed lookups and supporting policy answers;
- scope a `Create generative answers` node to the intended internal sources while keeping the named NIST source available at agent level;
- test citations and honest source failures instead of whole-table or unsupported answers;
- publish and validate the accumulated agent in Microsoft Teams.

- **Track:** Standard harness, classic experience, module M03
- **Official lab:** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **Estimated time:** 90–120 minutes
- **Level:** 200, no code

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Standard 02 complete | Reopen **FATP Operations Agent**, schema `fatpops`; its HR source, entities, and topics must still be present. |
| [ ] | [`FATP-Line-Catalog.csv`](FATP-Line-Catalog.csv) | Exactly 1,500 rows, including control row `EL-1500` |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/en/Peak-Ramp-Playbook.pdf) | Peak dates, governance, and escalation rules |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/en/Line-Execution-Guide.docx) | FATP line execution guidance |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/en/Peak-Ramp-FAQ.docx) | Approved questions and answers |
| [ ] | Power Apps + Dataverse permissions | Environment Maker and read access to the table |
| [ ] | Microsoft Teams | Used for the published-channel test |

## Source contract

The CSV header is:

```text
CatalogSKU,ProductName,PlantLineCode,PlantCode,Site,LineCode,ProductCategory,ShiftModel,PeakReadiness,OwnerTeam
```

| Field | Contract |
|---|---|
| `CatalogSKU` | Unique Text primary name: `EL-0001` through `EL-1500` |
| `PlantLineCode` | One of the exact 20 values from Standard 02 |
| Distribution | 20 plant/line codes × 75 rows each = 1,500 rows |
| `PeakReadiness` | True/False |
| Final control row | `CatalogSKU = EL-1500` and its imported values remain unchanged |

`CatalogSKU` is unique. `PlantLineCode` is deliberately repeated for 75 catalog SKUs on each line. Do not make `PlantLineCode` the primary name in this 1,500-row table.

## Exercise 1 - Validate the source before import

### Task 1.1 - Inspect the CSV

Open `FATP-Line-Catalog.csv` in Excel or a text editor. Confirm:

1. The header exactly matches the source contract.
2. There are **1,500 data rows**, not 1,501 SKUs and not 20 rows.
3. `CatalogSKU` is unique and runs from `EL-0001` through `EL-1500`.
4. There are exactly 20 distinct `PlantLineCode` values.
5. Grouping by `PlantLineCode` produces 75 rows for every group.
6. The last row is the control row `EL-1500`.

Keep the original CSV unchanged. The import will use `CatalogSKU` as the primary name and all other columns as business fields.

### Task 1.2 - Preflight the environment

In both [Power Apps](https://make.powerapps.com/) and [Copilot Studio](https://copilotstudio.microsoft.com/), confirm the same approved environment.

Before import:

| Check | Pass condition |
|---|---|
| Table name | No duplicate `FATP Line Catalog` table exists |
| Search | Dataverse search / Relevance search is On for the environment |
| Authentication | `FATP Operations Agent` still uses `Authenticate with Microsoft` |
| Permissions | You can create the table and the agent can read it |

If Dataverse search is Off, stop the Dataverse portion and ask the environment administrator to verify it; do not add a second table.

## Exercise 2 - Import the 1,500-row Dataverse table

Start the import, then use its background time to upload the three Peak Ramp documents in Exercise 3.

Complete only this primary **Data workspace** path for the lab. Use an alternative below only when the tenant entry screen differs or the existing **Primary column** cannot be selected; do not run multiple import methods.

1. On the **Tables** page, select the **Create with Excel or .CSV file** tile when it is shown. If the tile is not shown, select **+ New table** and then choose **Import an Excel file or .CSV** on the **Choose an option to create tables** page.
2. Upload `FATP-Line-Catalog.csv`, then select **Import** if prompted. The preview initially shows only the first 20 rows; the rest ingest after saving.
3. On the Data workspace canvas, follow the dashed line from the uploaded CSV file to the newly generated table box (typically on the right, showing an AI-generated table name and an **Imported with AI** badge). Select the **...** menu in that table box's upper-right corner (not on the CSV file) > **Properties** to open **Edit table**, and set **Display name** to:

   ```text
   FATP Line Catalog
   ```

4. Select the existing `CatalogSKU` as **Primary column**. If this screen cannot select the existing **Primary column**, stop before **Save and exit**. Expand the alternative import paths below and use the **Power Query fallback**.
5. Select **Save**, then **Save and exit** to create the table and begin background ingestion.

<details>
<summary>Alternative import paths (use only if the Data workspace path is unavailable)</summary>
<div markdown="1">

**Direct external-data preview path**

1. Select **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `FATP-Line-Catalog.csv` and confirm row 1 is used as the column headers. Only if a column name or data type is clearly inferred incorrectly, select that column header > **Edit column** to adjust it.
3. Open **Edit table properties**, set the display name to `FATP Line Catalog`, and select `CatalogSKU` as **Primary column**.
4. If the preview cannot select the existing `CatalogSKU`, do not select **Create**; use Power Query. Otherwise, select **Create**.

**Power Query fallback**

Select **Tables** > **Import** > **Import data** > **Text/CSV**, upload the CSV, choose **Load to new table**, use `FATP Line Catalog`, select `CatalogSKU` as **Unique primary name column**, verify the mappings, and select **Next** > **Refresh manually** > **Publish**.

If you adjust column types in Direct preview or Power Query, set `PeakReadiness` to **Yes/No** and all other columns to **Single line of text**.

</div>
</details>

After creation, open **Solutions** > **Lab Exercises** (or the approved solution) and confirm that the table is listed. If the environment's **Preferred solution** already added it, do nothing; otherwise select **Add existing** > **Table** and add it.

**Verify the completed import**

1. Open the completed table and select **Refresh**. Confirm only the lab acceptance condition: the table contains **1,500 rows**.
2. To check the total directly, open the table hub's **Table properties** card > **Tools** > **API link to table data**. Replace the opened URL's entire query string with `?$count=true&$top=1`, press Enter, and confirm `"@odata.count": 1500`.

If fewer than 1,500 rows appear immediately, wait briefly and refresh again while ingestion completes.

## Exercise 3 - Add the Peak Ramp sources

While the Dataverse import runs or immediately after it:

1. Open **FATP Operations Agent** > **Knowledge** > **+ Add knowledge**.
2. Upload:
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
3. Confirm all three become **Ready**.
4. Confirm `Employee-Leave-and-Benefits-Guide.pdf` and `NIST ISO and quality management` remain available.
5. Keep **Allow ungrounded responses** and **Use information from the Web** **Off**.

## Exercise 4 - Add Dataverse knowledge

1. Reconfirm that the table import is complete and Dataverse search is ready for the environment.
2. Select **Knowledge** > **+ Add knowledge** > **Dataverse**.
3. Search for:

   ```text
   FATP Line Catalog
   ```

4. Select the table only after the preview shows `CatalogSKU` and the other expected columns.
5. Select **Add to agent** and wait for the source to be ready. If the table does not appear, recheck the environment, display name, search setting, and read permission; do not create a duplicate.

### Task 4.1 - Add synonyms and glossary

For the Dataverse source, configure:

| Column | Synonyms |
|---|---|
| `CatalogSKU` | `catalog SKU`, `SKU`, `catalog item` |
| `PlantLineCode` | `plant line`, `FATP line`, `line code` |
| `ProductCategory` | `category`, `product family` |
| `PeakReadiness` | `peak ready`, `readiness` |
| `OwnerTeam` | `owner`, `responsible team` |

Add glossary entries:

| Term | Meaning |
|---|---|
| `FATP` | Final Assembly and Test |
| `CatalogSKU` | Unique item key `EL-0001` through `EL-1500` |
| `PlantLineCode` | Exact combined plant/line key, for example `TW-C2-L2-NET` |
| `Peak-ready` | The catalog field `PeakReadiness`, not release approval |
| `Freeze` | 12–14 October controlled line-change period |

### Task 4.2 - Update the main-agent instructions

Add:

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

Keep the Lab 01 source rule and the Lab 02 HR rule unchanged.

## Exercise 5 - Test exact catalog anchors

Turn on **Show activity map when testing** and use a new session for each prompt.

| Prompt | Expected result |
|---|---|
| `What is CatalogSKU EL-0001 and which PlantLineCode owns it?` | Exact row from the Dataverse catalog |
| `For CatalogSKU EL-1500, return ProductName, PlantLineCode, and OwnerTeam.` | Values from the last control row; no invented data |
| `For exact PlantLineCode TW-C2-L2-NET, what are the ProductCategory and OwnerTeam?` | The line's stable attributes from that anchored slice |
| `Which catalog row has CatalogSKU EL-9999?` | The agent reports that no configured row was found |
| `List every FATP catalog row.` | The agent asks for an anchor instead of dumping or sampling the whole table |

Inspect the activity map or citation. A line question must not silently switch to another plant or line.

## Exercise 6 - Restrict Conversational boosting to internal sources

### Task 6.1 - Select exact sources

1. Open **Topics** > **System** > **Conversational boosting**.
2. Open the **Create generative answers** node.
3. Under **Data sources**, select **Search only selected sources**.
4. Select:
   - `Employee-Leave-and-Benefits-Guide.pdf`
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
   - `FATP Line Catalog`
5. Leave `NIST ISO and quality management` unselected for this node.
6. Keep node-level **Web search** and agent-level broad web use **Off**.
7. Set **Content moderation** to **High**, if exposed, and select **Save**.

This is a source boundary at the node level. It does not remove the named NIST website from the agent's other generative routes.

### Task 6.2 - Test the selected-source node

Test the node directly if the topic authoring UI exposes **Test node**; otherwise use a prompt that routes to **Conversational boosting** and inspect the activity map.

Use:

```text
Using the selected internal sources, what is the Peak Shipment changeover window
and which ProductCategory belongs to CatalogSKU EL-0001?
```

Expected:

- the date is answered from a Peak Ramp document;
- the catalog facts are answered from the Dataverse row;
- the selected-source node does not use NIST or broad web search;
- the sources are cited or visible in the activity.

Then open a fresh general conversation and ask:

```text
According to the configured NIST source, what is ISO 9001 intended to support?
```

Confirm the named public NIST source is still usable outside the restricted internal node.

## Exercise 7 - Publish and validate in Microsoft Teams

1. Confirm **Settings** > **Security** > **Authentication** is still `Authenticate with Microsoft`.
2. Select **Publish** and wait for confirmation.
3. Open **Channels** > **Microsoft 365 and Microsoft Teams** and configure the Teams channel.
4. If the lab is Teams-only, clear any unnecessary Microsoft 365 Copilot option.
5. Select **Add channel** > **See agent in Teams** > **Add** > **Open**.
6. Start a fresh Teams conversation and test:

   ```text
   For CatalogSKU EL-0001, what is the PlantLineCode and ProductCategory?
   ```

   ```text
   What are the 12-14 October changeover requirements?
   ```

7. Verify Dataverse supplies the first result and a Peak Ramp document supplies the second. If a source is unavailable, the agent must say so instead of substituting another line or inventing a value.

## Expected outcomes

| Check | Done |
|---|---|
| Dataverse import has exactly 1,500 rows | [ ] |
| `CatalogSKU` is the Dataverse primary name | [ ] |
| Four internal documents and Dataverse are ready knowledge sources | [ ] |
| Restricted node selects internal sources only | [ ] |
| General agent conversation can still use the named NIST source | [ ] |
| Teams behavior is verified and the table/agent are preserved for Standard 04 | [ ] |

Continue with [Standard 04](../../standard-04-workflow-tools/en/index.md).
