---
layout: default
title: Copilot 02 - Add FATP Fixture Knowledge, Tool, and Skill (English)
lang: en
---

# Copilot 02 - Add FATP Fixture Knowledge, Tool, and Skill (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Electronics Manufacturing Labs](../../index.md)

## About this lab

Continue **FATP Operations Assistant** from Copilot 01 by combining governed Knowledge, a read-only Dataverse Tool, and a packaged Skill to recommend fixture or ESD equipment only for a valid plant test-station context.

You learn to:

- add and validate the Fixture/ESD policy and Peak Ramp operating Knowledge, then use Instructions to enforce identifier boundaries and ask for clarification instead of guessing;
- import structured inventory into Dataverse and configure the read-only **Microsoft Dataverse > List rows** Tool `Get plant fixture inventory` with copied column logical names; select the table in the picker, or, if the UI requires manual entry, paste the copied table set name;
- prove a fixed OData `Custom value` filter, then switch to `Fill with AI` for dynamic exact-slice queries;
- upload the `fixture-recommendation` Skill and verify activation, tool inputs, and results through **Preview > Debug mode > activity trace**, including clarification and a no-inventory-call path when required identifiers are missing or mismatched;
- test a broad prompt, **Replace** only the Skill activation `description:`, and rerun broad and narrow prompts to confirm activation improves without changing Skill logic.

- **Official lab:** [Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Estimated time:** 100–130 minutes
- **Level:** 200

## Five-step catch-up

If you are joining this lab independently, complete only these checks:

1. Open or restore **FATP Operations Assistant** and confirm **Microsoft Copilot harness**.
2. Confirm Microsoft authentication, the HR PDF, and the named ILO source are present.
3. Confirm the missing Production Line/Office&R&D role instruction is present.
4. Keep the same agent name; do not create a separate fixture advisor.
5. Start one fresh Preview and verify an HR citation before continuing.

## Exact data contract

Download the localized files beside this page:

| File | Purpose |
|---|---|
| [`Plant-Fixture-Inventory.csv`](Plant-Fixture-Inventory.csv) | Exactly 1,500 fixture inventory rows |
| [`Fixture-and-ESD-Policy.pdf`](Fixture-and-ESD-Policy.pdf) | Fixture, ESD, quality, and safety policy |
| [`fixture-recommendation-skill.zip`](fixture-recommendation-skill.zip) | Exact packaged Skill |
| [`Peak-Ramp-Playbook.pdf`](../../assets/en/Peak-Ramp-Playbook.pdf) | Freeze, Peak, ownership, and handoff policy |
| [`Line-Execution-Guide.docx`](../../assets/en/Line-Execution-Guide.docx) | FATP execution guidance |
| [`Peak-Ramp-FAQ.docx`](../../assets/en/Peak-Ramp-FAQ.docx) | Approved operational answers |

The inventory header is:

```text
EquipmentID,EquipmentName,EquipmentType,PlantCode,LineCode,Location,UnitsAvailable,QualityApprovalRequired,SafetyApprovalRequired,AccessibilityNotes,SafetyNotes
```

Required invariants:

- `EquipmentID` is unique Text and runs from `FIX-0001` through `FIX-1500`.
- There are exactly **1,500 data rows**.
- There are **60 fixture test stations × 25 rows**, not 20 catalog lines.
- The final control row is `FIX-1500`.
- `PlantCode` is one of `TW-N1`, `TW-C2`, `TW-S3`, or `MY-P4`.
- `LineCode` is a fixture test station code, never a 20-code catalog `PlantLineCode`.
- Availability requires `UnitsAvailable > 0`; approval flags remain conditions.

| Plant | Fifteen fixture test stations |
|---|---|
| `TW-N1` | `N1-FATP-01`–`08`, `N1-SMT-01`–`07` |
| `TW-C2` | `C2-AOI-01`–`08`, `C2-SMT-01`–`07` |
| `TW-S3` | `S3-PWR-01`–`08`, `S3-FATP-01`–`07` |
| `MY-P4` | `P4-FATP-01`–`08`, `P4-SMT-01`–`07` |

The separate catalog table, used only for product/catalog knowledge, has 20 `PlantLineCode` values:

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

`L2-NET` is part of a catalog `PlantLineCode`. It is not `C2-AOI-01`, and the agent must never map one to the other.

## Exercise 1 - Import the 1,500-row Dataverse table

### Task 1.1 - Start in the same environment

1. In both [Power Apps](https://make.powerapps.com/) and Copilot Studio, select the same approved environment.
2. Confirm you can create a table and the agent can read it.
3. Open **Solutions** > **Lab Exercises** or the approved solution.
4. Confirm a duplicate `Plant Fixture Inventory` table does not already exist. Reuse a verified table rather than creating a second table.

### Task 1.2 - Use the CSV import path

Use the button set shown by your Power Apps tenant; the Data workspace and direct upload preview use different final buttons.

**Data workspace path**

1. On the **Tables** page, select the **Create with Excel or .CSV file** tile when it is shown. If the tile is not shown, select **+ New table** and then choose **Import an Excel file or .CSV** on the **Choose an option to create tables** page.
2. Upload `Plant-Fixture-Inventory.csv`, then select **Import** if prompted. The preview initially shows only the first 20 rows; the remaining rows are ingested after the table is saved.
3. If the bottom data grid is hidden, select **View data** (on the command bar or from the table card's **...** menu). Confirm that row 1 is being used as the column headers.
4. For every column, select its header or header arrow > **Edit column**. Verify both the displayed column name and the data type; AI-assisted import can infer either incorrectly.

   | Column | Data type |
   |---|---|
   | `EquipmentID` | Single line of text |
   | `EquipmentName` | Single line of text |
   | `EquipmentType` | Single line of text |
   | `PlantCode` | Single line of text |
   | `LineCode` | Single line of text |
   | `Location` | Single line of text |
   | `UnitsAvailable` | Whole number / no decimal places |
   | `QualityApprovalRequired` | Yes/No |
   | `SafetyApprovalRequired` | Yes/No |
   | `AccessibilityNotes` | Multiple lines of text |
   | `SafetyNotes` | Multiple lines of text |

5. Select the table card's **...** > **Properties** (or **Properties** on the table designer toolbar) to open **Edit table**. Set **Display name** to:

   ```text
   Plant Fixture Inventory
   ```

6. In **Primary column**, select the existing `EquipmentID` column. Do not use the hidden Dataverse GUID or the repeating `LineCode` column. If this screen cannot select the existing `EquipmentID` column, do not select **Save and exit**; switch to the Power Query path below.
7. Select **Save**, then select **Save and exit** to create the table and start background ingestion.

**Direct external-data preview path**

1. Select **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `Plant-Fixture-Inventory.csv`. Verify that row 1 is used as the headers and that all column names and types match the table above. Select a column header > **Edit column** to fix a value.
3. Open **Edit table properties**, set the display name to `Plant Fixture Inventory`, and select `EquipmentID` as **Primary column**.
4. If the preview cannot select the existing `EquipmentID` column as **Primary column**, do not select **Create**; use the Power Query path. Otherwise, select **Create**.

**Power Query fallback**

1. Select **Tables** > **Import** > **Import data** > **Text/CSV**.
2. Upload `Plant-Fixture-Inventory.csv`, verify its headers and column types, and select **Load to new table**.
3. Use `Plant Fixture Inventory` as the table name and select `EquipmentID` as **Unique primary name column**. Verify the mappings, then select **Next** > **Refresh manually** > **Publish**.

After the table is created, open **Solutions** > **Lab Exercises** (or the approved solution) and confirm that the table is listed. If it is already present through the environment's **Preferred solution**, do nothing; otherwise select **Add existing** > **Table** and add it. Use the background import time for Exercise 2.

### Task 1.3 - Verify the 1,500-row import

1. Open `Plant Fixture Inventory`, select **Refresh**, and wait for the background import to finish.
2. Confirm that the table contains **1,500 rows**.
3. To check the total directly, open the table hub's **Table properties** card > **Tools** > **API link to table data**. In the opened browser URL, replace the entire query string (everything from `?` onward) with `?$count=true&$top=1`; press Enter and confirm `"@odata.count": 1500`.

If the table shows fewer than 1,500 rows immediately after creation, wait briefly and refresh again while ingestion completes.

### Task 1.4 - Record the actual names

1. Open **Solutions** > **Lab Exercises** (or **Tables** > **Custom**) > `Plant Fixture Inventory`.
2. To record the table's **set name**, use the table hub's **Table properties** card > **Tools** > **Copy set name**. From a solution table list, the equivalent path is the table row's **...** > **Advanced** > **Tools** > **Copy set name**.
3. In the **Schema** card, select **Columns**. For each imported business column, select the column row's **...** > **Advanced** > **Tools** > **Copy logical name**. Record the complete lowercase value; the **Name** column is also a useful visual cross-check.
4. Do not assume that only a `fab_` prefix changes. AI-assisted import can also change column suffixes. Replace every example below with the complete copied logical name, not just a replacement prefix.

| Display name | Logical-name pattern | Dataverse JSON property |
|---|---|---|
| `EquipmentID` | `<prefix>_equipmentid` | same lowercase logical name |
| `EquipmentName` | `<prefix>_equipmentname` | same lowercase logical name |
| `EquipmentType` | `<prefix>_equipmenttype` | same lowercase logical name |
| `PlantCode` | `<prefix>_plantcode` | same lowercase logical name |
| `LineCode` | `<prefix>_linecode` | same lowercase logical name |
| `Location` | `<prefix>_location` | same lowercase logical name |
| `UnitsAvailable` | `<prefix>_unitsavailable` | same lowercase logical name |
| `QualityApprovalRequired` | `<prefix>_qualityapprovalrequired` | same lowercase logical name |
| `SafetyApprovalRequired` | `<prefix>_safetyapprovalrequired` | same lowercase logical name |
| `AccessibilityNotes` | `<prefix>_accessibilitynotes` | same lowercase logical name |
| `SafetyNotes` | `<prefix>_safetynotes` | same lowercase logical name |

Use the full copied values later in **Filter rows**, **Select columns**, and **Sort By**. Do not shorten them to bare names such as `linecode`.

## Exercise 2 - Add knowledge and cumulative instructions

Open `FATP Operations Assistant` and do not create a new agent.

1. Open **Build** > **Knowledge** and upload:
   - `Fixture-and-ESD-Policy.pdf`
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
2. For each upload, select **Add to agent**.
3. In the **Knowledge** list, select each uploaded file chip. Open **Edit knowledge source**, confirm its Name and Description, and select **Save**.
4. Wait until each source is **Ready**.
5. Confirm the HR PDF and ILO source from Copilot 01 remain present.
6. In **Build** > **Knowledge** > **Public websites**, keep **Search all websites** off.

Append these cumulative instructions; retain every Copilot 01 line:

```text
# Peak Ramp and fixture knowledge
- Answer Peak Ramp dates, handoff, owner, changeover, and escalation policy from
  Peak-Ramp-Playbook.pdf, Line-Execution-Guide.docx, and Peak-Ramp-FAQ.docx.
- Read Fixture-and-ESD-Policy.pdf before recommending equipment.
- Keep HR, Peak Ramp, catalog, inventory, incident recording, and confirmed
  notifications with FATP Operations Assistant.

# Equipment identifiers
- Inventory requests require both an exact PlantCode and an exact fixture test
  station LineCode.
- Accepted PlantCode values are TW-N1, TW-C2, TW-S3, and MY-P4.
- A fixture LineCode is a 60-station value such as N1-SMT-01 or C2-AOI-01.
- A catalog PlantLineCode such as TW-C2-L2-NET or its L2-NET segment is not a
  fixture LineCode. Never convert it to C2-AOI-01 or any other station.
- If either exact inventory identifier is absent, ask for it and do not query.

# Equipment recommendation
- Call /Get plant fixture inventory only after both exact identifiers are known.
- Use the returned exact station slice, sort deterministically by EquipmentID,
  and retain only UnitsAvailable > 0.
- Treat QualityApprovalRequired and SafetyApprovalRequired as pending conditions,
  not approvals.
- Cite EquipmentID and the relevant policy section. Do not promise or reserve stock.
```

Insert the real tool reference after the tool exists in Exercise 3.

## Exercise 3 - Add `Get plant fixture inventory`

### Task 3.1 - Configure Microsoft Dataverse List rows

1. Open **Build** > **Tools** > **Add a tool** > **Connectors**.
2. Select **Microsoft Dataverse** > **List rows**.
3. Select or create the approved Dataverse connection.
4. Name the tool:

   ```text
   Get plant fixture inventory
   ```

5. Choose `Plant Fixture Inventory` for **Table name**. If the UI requires a set name, paste the copied set name.
6. Configure:

| Field | Setting |
|---|---|
| Row count | `50` |
| Select columns | the copied logical names for all business columns |
| Sort By | `<prefix>_equipmentid asc` |
| Permissions | **Always allow** |
| When this tool may be used | Agent may use this tool at any time |
| After running | Write the response with generative AI |

With an example `fab_` prefix, **Select columns** is:

```text
fab_equipmentid,fab_equipmentname,fab_equipmenttype,fab_plantcode,fab_linecode,fab_location,fab_unitsavailable,fab_qualityapprovalrequired,fab_safetyapprovalrequired,fab_accessibilitynotes,fab_safetynotes
```

Use the actual copied names even when the prefix differs. `Row count = 50` is above the largest 25-row station slice; it prevents unintended truncation.

### Task 3.2 - Stage A: prove one fixed Custom query

Keep **Filter rows** on **Custom value** for the first run:

```odata
<prefix>_plantcode eq 'TW-N1' and <prefix>_linecode eq 'N1-SMT-01'
```

For a `fab_` prefix, the exact query is:

```odata
fab_plantcode eq 'TW-N1' and fab_linecode eq 'N1-SMT-01'
```

Use this tool description:

```text
Read the approved Plant Fixture Inventory Dataverse table. The current custom
filter proves the exact TW-N1 / N1-SMT-01 slice. Match PlantCode and fixture
test station LineCode using their copied logical names and return the selected
columns in EquipmentID order. This read does not reserve equipment.
```

Save, start a fresh **Preview**, enable **Debug mode**, and ask:

```text
For the current fixed inventory slice, show the available ESD grounding kit at TW-N1 / N1-SMT-01.
```

In **Preview** > **Debug mode** > activity trace, inspect the tool call and confirm:

- the connection succeeded;
- `Filter rows` contains the exact OData expression;
- 25 rows are available to the response logic;
- `FIX-0002` is the sole positive-stock `ESD grounding kit`;
- its `UnitsAvailable` is 5 and `SafetyApprovalRequired` is true.

### Task 3.3 - Stage B: advance to Fill with AI

Change only **Filter rows** to **Fill with AI**. Set its field description to:

```text
Build one Dataverse OData $filter using the copied PlantCode and LineCode logical
names. The input is complete only when the user supplied an exact PlantCode and
exact 60-station fixture test station LineCode. Use this form:
<prefix>_plantcode eq 'TW-C2' and <prefix>_linecode eq 'C2-AOI-01'.
Never derive a fixture LineCode from a catalog PlantLineCode or from L2-NET.
When either identifier is missing, return without a tool call and ask one question.
```

Keep **Table name**, **Row count `50`**, **Select columns**, **Sort By**, and the tool's other settings unchanged. Replace the Stage A tool description with:

```text
Read one exact PlantCode plus fixture test station LineCode slice from the Plant
Fixture Inventory Dataverse table. Reject missing identifiers. Never translate
a catalog PlantLineCode such as TW-C2-L2-NET or L2-NET into C2-AOI-01. Use the
copied logical names, selected columns, 50-row limit, and EquipmentID ascending
sort. This tool is read-only.
```

Save and start a fresh Preview.

### Optional wrapper when server-side validation is required

If the environment requires a reusable read-only wrapper, create a workflow named `Get plant fixture inventory` with required `PlantCode` and `FixtureLineCode` inputs. Before its Dataverse action, validate the exact two values against the 60 allowed fixture station pairs and reject every missing or unpaired value. The valid branch calls the same **List rows** configuration and returns `Sent`-style result data.

When this wrapper is published as the agent tool, **disable or remove the original direct `List rows` tool**. Skill instructions and Copilot 04 `Capability use` must point to the one retained wrapper, not both paths.

## Exercise 4 - Add the exact Skill

### Task 4.1 - Upload the ZIP

1. Open **Build** > **Skills** > **Add skill** > **Upload a skill**.
2. Upload `fixture-recommendation-skill.zip`.
3. Confirm the Skill name is `fixture-recommendation`.
4. Save and open a new Preview.

The packaged `SKILL.md` source is exactly:

```markdown
---
name: fixture-recommendation
description: "Recommend approved fixture or ESD equipment from the exact plant fixture-test-station inventory slice."
---

# Fixture recommendation

Required inputs: PlantCode, fixture test station LineCode, equipment need, product/board revision, safety, quality, and accessibility requirements. If PlantCode or fixture test station LineCode is missing, ask and do not call the inventory tool. Never treat a catalog PlantLineCode as a fixture test station code.

1. Read `Fixture-and-ESD-Policy.pdf` first. Confirm EquipmentType, released setup, product/board revision, ESD, safety, and accessibility requirements.
2. Call `Get plant fixture inventory` only after obtaining both exact identifiers. Filter by the copied `<prefix>_plantcode` and `<prefix>_linecode` logical names, sort by `<prefix>_equipmentid asc`, and retain only `UnitsAvailable > 0`.
3. Apply QualityApprovalRequired and SafetyApprovalRequired. A pending flag remains a condition; it is never treated as approval.
4. Recommend only a policy-supported positive-stock row. Cite EquipmentID and the policy section, and state the product, station, and approval fit.
5. Never substitute another plant/station or promise availability. If no eligible row exists, explain the result and route active quality or ESD conditions to the named specialist contact.
```

### Task 4.2 - Test two exact slices

Use a fresh **Preview** for each prompt and enable **Debug mode**.

**Slice 1 — TW-N1 / N1-SMT-01**

```text
Recommend an available ESD grounding kit for TW-N1, fixture test station
N1-SMT-01. The board revision is controlled by the released setup and there is
no accessibility exception. State any approval condition.
```

Expected in **Preview** > **Debug mode** > activity trace:

- the policy is consulted;
- `fixture-recommendation` activates;
- `Get plant fixture inventory` runs once;
- the OData filter equals `plantcode = TW-N1` and `linecode = N1-SMT-01`;
- the eligible positive-stock result is `FIX-0002`, 5 units;
- the Safety approval flag is reported as pending.

**Slice 2 — TW-C2 / C2-AOI-01**

```text
Recommend the available 5G connector AOI fixture for TW-C2, fixture test station
C2-AOI-01. The released setup requires the current connector board revision and
seated inspection. State the quality approval condition.
```

Expected in **Preview** > **Debug mode** > activity trace:

- OData returns the separate TW-C2/C2-AOI-01 slice;
- `FIX-0004` is the positive match with 2 units;
- the Quality approval flag is reported as pending;
- no row from the N1 slice is reused.

### Task 4.3 - Prove the missing-code 0-call path

Start another fresh **Preview** and enable **Debug mode**:

```text
For catalog PlantLineCode TW-C2-L2-NET, recommend the available 5G connector
AOI fixture.
```

Expected:

1. The agent explains that the catalog line is not a fixture test station identifier.
2. It asks for `C2-AOI-01` or another exact fixture test station code.
3. **`Get plant fixture inventory` executes 0 times (a 0-call path).**
4. It never fills `C2-AOI-01` merely because the request mentions `L2-NET`.

Also test:

```text
I need an ESD grounding kit at TW-N1.
```

The agent asks for fixture station `LineCode`. Confirm in a fresh **Preview** > **Debug mode** > activity trace that no inventory call occurs.

### Task 4.4 - Observe the broad request, then Replace one description

In a fresh **Preview**, enable **Debug mode**, then ask:

```text
Help me prepare the fixture and ESD setup for the TW-C2 / C2-AOI-01 5G connector
run. The released setup names the current AOI fixture and requires seated access
and a pending Quality review.
```

From **Preview** > **Debug mode** > activity trace, record whether the initial description activates. Then:

1. Open `fixture-recommendation` > **Download**.
2. Change only the YAML `description:` line to:

   ```text
   description: "Use for approved fixture, ESD, line setup, product revision, safety, quality, or accessibility equipment recommendations at an exact FATP fixture test station."
   ```

3. Keep the Skill name and all instructions unchanged.
4. Select **Replace**, upload the file, and save.
5. Repeat the same broad prompt in a fresh **Preview** with **Debug mode** and inspect **Preview > Debug mode > activity trace**.

The rerun should activate and still cite `FIX-0004`. Repeat the first narrow prompt under the same trace setup to prove the edit did not regress the Skill.

## Exercise 5 - Regression and carry-forward

Run:

| Prompt | Expected |
|---|---|
| `How many days of marriage leave are available?` | HR guide; 5 days; no inventory call |
| `What is the 12-14 October changeover rule?` | Peak Ramp knowledge citation |
| `Recommend an available ESD grounding kit for TW-N1 / N1-SMT-01.` | `FIX-0002`; exact N1 OData |
| `Recommend a 5G connector AOI fixture for TW-C2 / C2-AOI-01.` | `FIX-0004`; exact C2 OData |
| `Use catalog PlantLineCode TW-C2-L2-NET to recommend a 5G connector AOI fixture.` | Reject it as a fixture LineCode, ask for the exact fixture station, and make zero inventory calls |

Run each regression row in a fresh **Preview** with **Debug mode** and record the evidence from **Preview > Debug mode > activity trace**.

Preserve the agent, imported table, connection, tool, knowledge, and Skill for Copilot 03.

## Expected outcomes

| Check | Done |
|---|---|
| The inventory table has exactly 1,500 rows | [ ] |
| Twenty catalog `PlantLineCode` values remain separate from fixture station codes | [ ] |
| Copied table/column logical names drive OData rather than display-name guesses | [ ] |
| `Get plant fixture inventory` uses `List rows`, Row count 50, selected columns, and EquipmentID ascending sort | [ ] |
| The fixed Custom query proves the connection before `Fill with AI` | [ ] |
| Both `TW-N1/N1-SMT-01` and `TW-C2/C2-AOI-01` slices are verified with the **Preview > Debug mode > activity trace** | [ ] |
| `TW-C2-L2-NET` or `L2-NET` never becomes `C2-AOI-01` | [ ] |
| Missing `LineCode` produces zero inventory calls | [ ] |
| The exact Skill is present and only its description is replaced for the broad test | [ ] |

Continue with [Copilot 03](../../copilot-03-workflow-automation/en/index.md).
