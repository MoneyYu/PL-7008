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
- import structured inventory into Dataverse and configure the read-only **Microsoft Dataverse > List rows** Tool `Get store equipment inventory` with copied column logical names; select the table in the picker, or, if the UI requires manual entry, paste the copied table set name;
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
4. Note the solution publisher prefix. This lab uses `fab_` only as an example; use the actual prefix shown in your solution.

### Task 1.2 - Create from the CSV

1. In **Tables**, select **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `Store-Equipment-Inventory.csv`.
3. On the import preview, keep all 1,500 rows and verify these mappings:

   | CSV column | Display name | Dataverse type | Imported role |
   |---|---|---|---|
   | `EquipmentID` | Equipment ID | Single line of text | **Primary name column**; unique text, not the GUID primary key |
   | `EquipmentName` | Equipment Name | Single line of text | Equipment or variant name |
   | `EquipmentType` | Equipment Type | Single line of text | Policy equipment class |
   | `Location` | Location | Single line of text | StoreCode slice |
   | `UnitsAvailable` | Units Available | Whole number | Positive-stock check |
   | `ManagerApprovalRequired` | Manager Approval Required | Yes/No | Approval flag |
   | `AccessibilityNotes` | Accessibility Notes | Multiple lines of text | Fit and accessibility notes |

4. Keep the table name:

   ```text
   Store Equipment Inventory
   ```

5. Confirm **Primary name column = EquipmentID** before selecting **Create**.

If the primary path is unavailable, use **Tables** > **Import** > **Import data** > **Text/CSV**, load the same file into a new table, and explicitly set `EquipmentID` as the unique primary name column. Do not truncate, deduplicate, or edit the source values.

### Task 1.3 - Wait for the completed import

1. Leave the import view open and use **Refresh**; do not assume success from a fixed waiting time.
2. Confirm the import completed with **1,500 successful rows and 0 failed rows**.
3. Open the table's **Data** or active-rows view.
4. Filter or search for `EQ-1500`. It must exist.
5. Confirm the row distribution is 50 stores × 30 rows. Slices run from `S101` through `S150`, and each store contains 30 distinct `EquipmentID` / item-variant rows.
6. Confirm the required anchors:

   | Anchor | Store | Expected |
   |---|---|---|
   | `EQ-0001` | `S101` | `Adjustable Display Stand`, 3 available |
   | `EQ-0002` | `S101` | `Portable Barcode Scanner`, 0 available |
   | `EQ-0003` | `S101` | `Accessible Checkout Stand`, 2 available, manager approval required |
   | `EQ-0004` | `S102` | `Portable Barcode Scanner`, 4 available |

Do not proceed if the table has fewer than 1,500 rows or if `EQ-1500` is missing.

### Task 1.4 - Copy the actual Logical Names

1. Open the table > **Schema** > **Columns**.
2. Use **Tools** > **Copy logical name** for every column.
3. Record the actual lowercase values. The solution prefix can differ from the example.

| Display name | Logical Name to record | JSON / OData property |
|---|---|---|
| Equipment ID | `<prefix>_equipmentid` | `<prefix>_equipmentid` |
| Equipment Name | `<prefix>_equipmentname` | `<prefix>_equipmentname` |
| Equipment Type | `<prefix>_equipmenttype` | `<prefix>_equipmenttype` |
| Location | `<prefix>_location` | `<prefix>_location` |
| Units Available | `<prefix>_unitsavailable` | `<prefix>_unitsavailable` |
| Manager Approval Required | `<prefix>_managerapprovalrequired` | `<prefix>_managerapprovalrequired` |
| Accessibility Notes | `<prefix>_accessibilitynotes` | `<prefix>_accessibilitynotes` |

If the table action exposes **Copy set name**, record the set name too. Use that exact set name when a connector requests a typed table string instead of the drop-down label.

---

## Exercise 2 - Add cumulative knowledge and instructions

While the Dataverse import runs, perform the following in **Retail Operations Assistant**.

### Task 2.1 - Add the policy and operating sources

In **Build** > **Knowledge**, upload the following sources one at a time:

1. [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf)
2. [`Mega-Sale-Playbook.pdf`](../../assets/en/Mega-Sale-Playbook.pdf)
3. [`Store-Execution-Guide.docx`](../../assets/en/Store-Execution-Guide.docx)
4. [`Mega-Sale-FAQ.docx`](../../assets/en/Mega-Sale-FAQ.docx)

After each upload, select **Add to agent**. When a source is ready, select its file chip in **Knowledge**, choose **Edit knowledge source**, enter or confirm **Name** and **Description**, and select **Save**. Do not remove the HR guide or GOV.UK source.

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

### Task 3.1 - Add Microsoft Dataverse List rows

1. Open **Build** > **Tools** > **Add a tool**.
2. Select **Connectors** > **Microsoft Dataverse** > **List rows**.
3. Select the Dataverse connection for the same environment.
4. Name the tool exactly:

   ```text
   Get store equipment inventory
   ```

5. Configure the controls:

   | Field | Mode | Required value |
   |---|---|---|
   | `Table name` | Custom / picker | Select **Store Equipment Inventory**; for typed input use the exact copied set name |
   | `Row count` | Custom value | `50` |
   | `Select columns` | Custom value | Actual logical names for all seven business columns, comma separated |
   | `Sort By` | Custom value | `<prefix>_equipmentid asc` |
   | `Filter rows` | Custom value for the first run | `<prefix>_location eq 'S101'` |
   | `Permissions` | Setting | `Always allow` |

`Row count = 50` is deliberate: it exceeds the largest 30-row store slice and prevents truncation. `Select columns` reduces payload. `Sort By` keeps results deterministic.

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

Change only `Filter rows` to **Fill with AI**. Give the field a direct description:

```text
Generate one OData filter for the exact StoreCode supplied by the user. Map StoreCode 1:1 to the <prefix>_location logical name, for example <prefix>_location eq 'S101'. Accept only S101-S150. If StoreCode is missing or invalid, ask for it and do not call this tool. Never use a different field, a partial match, or a different store.
```

Update the tool description:

```text
Returns the selected StoreCode inventory slice from Dataverse. Use only for approved store equipment recommendations after a valid S101-S150 StoreCode is known. Keep only positive stock and apply the Store Equipment Policy.
```

Save and test `S101` and a different store, `S102`, in separate new Preview sessions. Inspect the **Preview > Debug mode > activity trace** and confirm that only the requested `<prefix>_location` value was used.

If a read-only Workflow wraps this Dataverse operation, keep exactly one retained inventory capability: disable or remove this direct `List rows` tool after validating the Workflow, and point the Skill and evaluation to the retained Workflow name. Never leave both paths enabled.

---

## Exercise 4 - Upload the Skill

1. Open **Build** > **Skills** > **Add skill** > **Upload a skill**.
2. Upload `store-equipment-recommendation-skill.zip`.
3. Confirm the Skill name is `store-equipment-recommendation`.
4. Compare the uploaded `SKILL.md` with this exact block:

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
| Dataverse import has **1,500 rows** and `EQ-1500` exists | [ ] |
| Each `S101`-`S150` slice has 30 distinct rows | [ ] |
| Actual Logical Names were copied, including `<prefix>_location` | [ ] |
| `Get store equipment inventory` uses **Microsoft Dataverse > List rows** | [ ] |
| `Row count = 50`, `Select columns`, and `<prefix>_equipmentid asc` are configured | [ ] |
| Fixed Custom `S101` worked before switching to **Fill with AI** | [ ] |
| `S101` and `S102` queries return different exact slices | [ ] |
| Missing StoreCode asks and makes **0 inventory calls** | [ ] |
| The Skill is present and was compared with the exact ZIP block | [ ] |
| `EQ-0002` is excluded; `EQ-0003` carries pending approval | [ ] |
| Lab 01 HR behavior still works | [ ] |
| Main agent, table, connection, tool, and Skill are retained | [ ] |

Continue with [Copilot 03](../../copilot-03-workflow-automation/en/index.md).
