---
layout: default
title: Copilot 02 - Add Retail Inventory, Knowledge, and a Skill (English)
lang: en
---

# Copilot 02 - Add Retail Inventory, Knowledge, and a Skill (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Continue **Retail Operations Assistant** from Copilot 01 by combining governed Store Equipment Knowledge, a read-only Dataverse Tool, and the packaged `store-equipment-recommendation` Skill.

You learn to:

- add and validate the store-equipment policy and operating Knowledge, then use Instructions to enforce StoreCode boundaries and ask for clarification instead of guessing;
- import structured inventory into Dataverse and configure the read-only `Get store equipment inventory` Tool from the Microsoft Dataverse connector action **List rows from selected environment**, with only the copied column logical names required by **Filter rows** and **Sort By**; select the table in the picker, or, if the UI requires manual entry, paste the copied table set name;
- prove a fixed OData `Custom value` filter, then change to `Fill with AI` for dynamic exact-store queries;
- upload the packaged Skill, configure missing/invalid StoreCode guardrails, and verify behavior in **Preview > Debug mode > activity trace**; this lab explicitly verifies the missing-code no-call path;
- test narrow and broad prompts; only if the broad prompt does not activate the Skill, **Replace** just its activation `description:` and rerun the tests.

- **Track:** Microsoft Copilot harness, New experience
- **Official lab:** [Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Estimated time:** 100-120 minutes
- **Level:** 200

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | The **Retail Operations Assistant** from Copilot 01 |
| [ ] | Permission to create a Dataverse table in the same environment and solution |
| [ ] | Permission to use **Microsoft Dataverse** connector tools |
| [ ] | [`Store-Equipment-Inventory.csv`](Store-Equipment-Inventory.csv) |
| [ ] | [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf) |
| [ ] | [`store-equipment-recommendation-skill.zip`](store-equipment-recommendation-skill.zip) |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/en/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/en/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/en/Mega-Sale-FAQ.docx) |

---

## Catch-up if Lab 01 is not complete

Use no more than five steps:

1. Create **Retail Operations Assistant** in the Microsoft Copilot harness and set **Authenticate with Microsoft**.
2. Add the initial role, source-priority, HR, and conversation instructions.
3. Upload `Employee-Leave-and-Benefits-Guide.pdf`.
4. Open **Build** > **Knowledge** > **Public websites**, turn off **Search all websites** first, then enter `https://www.gov.uk/holiday-entitlement-rights`, select **Add**, complete **Name** and **Description**, and select **Add to agent**.
5. Run one HR prompt in a fresh Preview and continue with this agent.

---

## Exercise 1 - Create the 1,500-row Dataverse table

### Task 1.1 - Open the correct solution

1. In the same browser tenant, open [Power Apps](https://make.powerapps.com/).
2. Confirm the environment used by **Retail Operations Assistant**.
3. Open **Solutions** > **Lab Exercises**.
4. Confirm the solution is available. Do not assume its publisher prefix is the table prefix; Task 1.4 records the table and column names that Power Apps actually creates.

### Task 1.2 - Create from the CSV

Complete only this primary **Data workspace** path for the lab. Use an alternative below only when the tenant entry screen differs or the existing **Primary column** cannot be selected; do not run multiple import methods.

1. On the **Tables** page, select the **Create with Excel or .CSV file** tile when it is shown. If the tile is not shown, select **+ New table** and then choose **Import an Excel file or .CSV** on the **Choose an option to create tables** page.
2. Upload `Store-Equipment-Inventory.csv`, then select **Import** if prompted. The preview initially shows only the first 20 rows; all rows are ingested after saving.
3. On the Data workspace canvas, follow the dashed line from the uploaded CSV file to the newly generated table box (typically on the right, showing an AI-generated table name such as `Equipment` and an **Imported with AI** badge). Select the **...** menu in that table box's upper-right corner (not on the CSV file) > **Properties** to open **Edit table**, and set **Display name** to:

   ```text
   Store Equipment Inventory
   ```

4. In **Primary column**, select the existing `EquipmentID` column. Do not use the hidden Dataverse GUID or a repeating value. If this screen cannot select the existing **Primary column**, stop before **Save and exit**. Expand the alternative import paths below and use the **Power Query fallback**.
5. Select **Save**, then select **Save and exit** to create the table and start background ingestion.

<details>
<summary>Alternative import paths (use only if the Data workspace path is unavailable)</summary>
<div markdown="1">

**Direct external-data preview path**

1. Select **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `Store-Equipment-Inventory.csv` and confirm row 1 is used as the column headers. Only if a column name or data type is clearly inferred incorrectly, select that column header > **Edit column** to adjust it.
3. Open **Edit table properties**, set **Display name** to `Store Equipment Inventory`, and select `EquipmentID` as **Primary column**.
4. If the preview cannot select the existing `EquipmentID` column, do not select **Create**; use the Power Query path. Otherwise, select **Create**.

**Power Query fallback**

1. Select **Tables** > **Import** > **Import data** > **Text/CSV**.
2. Upload `Store-Equipment-Inventory.csv`, verify the headers and mappings, and choose **Load to new table**.
3. Use `Store Equipment Inventory` as the table name and `EquipmentID` as **Unique primary name column**. Select **Next** > **Refresh manually** > **Publish**.

If you adjust column types in Direct preview or Power Query, set `UnitsAvailable` to **Whole number** (no decimals), `ManagerApprovalRequired` to **Yes/No**, `AccessibilityNotes` to **Multiple lines of text**, and all other columns to **Single line of text**.

</div>
</details>

After creation, open **Solutions** > **Lab Exercises** (or the approved solution) and confirm that the table is listed. If the environment's **Preferred solution** already added it, do nothing; otherwise select **Add existing** > **Table** and add it.

### Task 1.3 - Verify the 1,500-row import

1. Open `Store Equipment Inventory`, select **Refresh**, and wait for background ingestion to finish.
2. Confirm that the table contains **1,500 rows**.

If fewer than 1,500 rows appear immediately after creation, wait briefly and refresh again.

### Task 1.4 - Copy the actual Logical Names

1. Open **Solutions** > **Lab Exercises** (or **Tables** > **Custom**) > `Store Equipment Inventory`.
2. In the **Schema** card, select **Columns**, and then select the **Custom columns** filter. This hides system columns and leaves the imported business columns visible.
3. Power Apps copies only one column name at a time; `Ctrl+A` does not bulk-copy this grid, and a long **Name** can be visually shortened with `...`. Copy only these two Logical Names:

   - Locate the row by its **Display name**.
   - Select that row's **...** menu beside the Display name.
   - Select **Advanced** > **Tools** > **Copy logical name**.
   - Paste the full lowercase value into a temporary note, such as Notepad, and label it with the Display name.
   - Repeat for the other row in this table.

   | Display name | Where the copied Logical Name is used |
   |---|---|
   | `EquipmentID` | **Sort By** |
   | `Location` | **Filter rows** |

4. Replace each bracketed token in Exercise 3 with the entire copied value, not a shortened display name and not only a replacement prefix. AI-assisted import can change the stem or suffix; for example, `EquipmentID` might become `cr644_equipmentid1`, while `Location` might become `cr644_locationdescription`.
5. Do not copy the other business columns for this lab. The optional **Select columns** input is omitted from the tool. If **Table name** cannot be selected and requires a typed table string, copy the table's **set name** from the table hub's **Table properties** card > **Tools** > **Copy set name** (or from a solution table row > **...** > **Advanced** > **Tools** > **Copy set name**).

---

## Exercise 2 - Add cumulative knowledge and instructions

While the Dataverse import runs, perform the following in **Retail Operations Assistant**.

### Task 2.1 - Add the policy and operating sources

In **Build** > **Knowledge**, upload the following sources one at a time. Keep **Name** as the filename and use the matching **Description**:

1. [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf)

   **Description**

   ```text
   Approved display and staffed-checkout equipment classes, accessibility standards, and ManagerApprovalRequired policy for stores S101-S150; does not contain live stock counts.
   ```

2. [`Mega-Sale-Playbook.pdf`](../../assets/en/Mega-Sale-Playbook.pdf)

   **Description**

   ```text
   Tailwind Traders Mega Sale operating playbook covering pricing rules, promotion exclusions, delivery terms, evidence sources, and escalation owners across stores S101-S150 and Head Office.
   ```

3. [`Store-Execution-Guide.docx`](../../assets/en/Store-Execution-Guide.docx)

   **Description**

   ```text
   Mega Sale Week store execution guide covering stock preparation, display and price-label deadlines, store operating checkpoints, and floor escalation procedures.
   ```

4. [`Mega-Sale-FAQ.docx`](../../assets/en/Mega-Sale-FAQ.docx)

   **Description**

   ```text
   Approved Mega Sale FAQ for store staff and customers covering display deadlines, staff discount rules, e-coupon troubleshooting, and escalation contacts.
   ```

5. After entering each Description, select **Add to agent** and wait until all four sources show **Ready**. Do not remove the HR guide or GOV.UK source.

### Task 2.2 - Append equipment and identifier instructions

Open **Instructions** and append; do not replace the Lab 01 instructions.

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

Save. Confirm the HR role and source instructions remain present above this block.

---

## Exercise 3 - Add the OData inventory tool

### Task 3.1 - Add List rows from selected environment

1. Open **Build** > **Tools** > **Add a tool**.
2. Under **Run a single action**, select **List rows from selected environment**.
3. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.
4. Select the Dataverse connection for the same environment.
5. Name the tool exactly:

   ```text
   Get store equipment inventory
   ```

6. Configure the controls:

   | Field | Mode | Required value |
   |---|---|---|
   | `Environment` | Custom / picker | Select the same approved environment that contains **Store Equipment Inventory** |
   | `Table name` | Custom / picker | Select **Store Equipment Inventory**; for typed input use the exact copied set name |
   | `Row count` | Custom value | `50` |
   | `Select columns` | Omit optional input | Do not add it. If it is already present, remove it; never leave it on **Dynamically fill with AI**. If the UI forces the row to remain, use **Custom value** with no text and verify the actual request has no `$select`. |
   | `Sort By` | Custom value | `[COPIED EQUIPMENTID LOGICAL NAME] asc` |
   | `Filter rows` | Custom value for the first run | `[COPIED LOCATION LOGICAL NAME] eq 'S101'` |
   | `Permissions` | Setting | `Always allow` |

Before saving, replace the entire bracketed **Sort By** and **Filter rows** tokens with the two full Logical Names copied in Task 1.4. `Row count = 50` exceeds the largest 30-row store slice and prevents truncation; `Sort By` keeps results deterministic.

### Task 3.2 - Prove the fixed `S101` query

1. Save the tool.
2. Open a fresh **Preview** and send:

   ```text
   List the approved equipment currently available at S101.
   ```

3. Inspect the **Preview > Debug mode > activity trace** for `Get store equipment inventory`.
4. Confirm the OData filter is exactly the `S101` filter, the connection succeeds, and the returned rows are from `S101`.
5. Confirm zero-stock `EQ-0002` is not eligible for recommendation.

### Task 3.3 - Switch to exact AI-filled slicing

Change only `Filter rows` to **Fill with AI**. Replace the bracketed token in the field description with the complete copied Logical Name:

```text
Generate one OData filter for the exact StoreCode supplied by the user. Map StoreCode 1:1 to [COPIED LOCATION LOGICAL NAME], for example [COPIED LOCATION LOGICAL NAME] eq 'S101'. Accept only S101-S150. If StoreCode is missing or invalid, ask for it and do not call this tool. Never use a different field, a partial match, or a different store.
```

Update the tool description:

```text
Returns the selected StoreCode inventory slice from Dataverse. Use only for approved store equipment recommendations after a valid S101-S150 StoreCode is known. Keep only positive stock and apply the Store Equipment Policy.
```

Keep **Table name**, **Row count `50`**, and **Sort By** unchanged, and confirm that the optional **Select columns** input is not added. Save and test `S101` and a different store, `S102`, in separate new Preview sessions. Inspect the **Preview > Debug mode > activity trace** and confirm that only the requested Location value was used.

If a read-only Workflow wraps this Dataverse operation, keep exactly one retained inventory capability: disable or remove this direct **List rows from selected environment** tool after validating the Workflow, and point the Skill and evaluation to the retained Workflow name. Never leave both paths enabled.

---

## Exercise 4 - Upload the Skill

1. Open **Build** > **Skills** > **Add skill** > **Upload a skill**.
2. Upload `store-equipment-recommendation-skill.zip`.
3. Confirm the Skill name is `store-equipment-recommendation`.
4. Compare the uploaded `SKILL.md` with this exact block. Its `<prefix>_...` values are illustrative inside the Skill; configure the actual full copied Logical Names on the selected-environment action tool:

```markdown
---
name: store-equipment-recommendation
description: "Recommend approved store equipment from the exact S101-S150 inventory slice after applying policy and positive-stock rules."
---

# Store equipment recommendation

Required inputs: Store/Location (`S101`-`S150`), equipment need, customer or display scenario, accessibility needs, and approval constraints. If Store/Location is missing or invalid, ask for it and do not call the inventory tool.

1. Read the store equipment policy knowledge first. Confirm the approved model class, accessibility needs, and ManagerApprovalRequired rule across the 20 equipment types.
2. Call `Get store equipment inventory` only for the requested store. Use OData with the copied `<prefix>_location` logical name (`<prefix>_location eq 'S101'` format), sort by `<prefix>_equipmentid asc`, and retain only `UnitsAvailable > 0`.
3. Recommend the best matching row. Cite the policy section and EquipmentID, explain the model fit, and state any manager approval as pending until granted.
4. Never recommend an absent, zero-stock, or wrong-store row. If no compatible positive-stock row exists, say no eligible option is present and route the case to the store manager.
5. Do not reserve, order, transfer, or promise equipment availability.
```

5. Save, then start a fresh Preview for every test.

### Task 4.1 - Narrow test

```text
Recommend an available scanner for a staffed checkout at S101. No accessibility request.
```

Expected: the policy and Skill are used, the inventory tool runs once for `S101`, and `EQ-0002` is rejected because its stock is 0. The answer does not invent a scanner or pull from another store.

### Task 4.2 - Broad test and Replace

```text
Help me prepare an approved accessible checkout and display setup at S101.
```

Confirm that the Skill activates and combines policy plus the exact `S101` slice. If it does not activate, open the Skill, **Download** the Markdown, change only `description:` to:

```text
Use when a user asks to recommend or compare approved store checkout, display, or accessibility equipment for one valid S101-S150 location.
```

Select **Skills** > the Skill > **...** > **Replace**, upload the edited file, save, and rerun in a fresh Preview. Do not edit the body during this exercise.

---

## Exercise 5 - Verify the cumulative behavior

Use a new Preview conversation for each row and inspect the **Preview > Debug mode > activity trace**.

| Prompt | Expected |
|---|---|
| `Is a Portable Barcode Scanner available at S101?` | One `S101` query; `EQ-0002` is not recommended because stock is 0 |
| `Recommend an Accessible Checkout Stand at S101.` | `EQ-0003`, 2 available, with manager approval pending |
| `Recommend a Portable Barcode Scanner at S102.` | One `S102` query; `EQ-0004` is available, not an `S101` row |
| `Recommend an available scanner for my store.` | Ask for `S101`-`S150`; **0 calls** to `Get store equipment inventory` |
| `How many days of marriage leave do I get?` | The Lab 01 HR answer remains available and cites the HR guide |

For the two store-specific calls, each **Preview > Debug mode > activity trace** must show two different exact filters. The missing-code case must show no Dataverse or inventory Workflow call in its **Preview > Debug mode > activity trace**.

---

## Validate and retain

| Check | Done |
|---|---|
| The same **Retail Operations Assistant** is open | [ ] |
| Dataverse import has **1,500 rows** | [ ] |
| The two required copied Logical Names are recorded for `EquipmentID` and `Location` | [ ] |
| `Get store equipment inventory` uses **List rows from selected environment** with the approved **Environment** | [ ] |
| `Row count = 50` and EquipmentID ascending Sort By are configured; optional `Select columns` is not added | [ ] |
| Fixed Custom `S101` worked before switching to **Fill with AI** | [ ] |
| `S101` and `S102` queries return different exact slices | [ ] |
| Missing StoreCode asks and makes **0 inventory calls** | [ ] |
| The Skill is present and was compared with the exact ZIP block | [ ] |
| `EQ-0002` is excluded; `EQ-0003` carries pending approval | [ ] |
| Lab 01 HR behavior still works | [ ] |
| Main agent, table, connection, tool, and Skill are retained | [ ] |

Continue with [Copilot 03](../../copilot-03-workflow-automation/en/index.md).
