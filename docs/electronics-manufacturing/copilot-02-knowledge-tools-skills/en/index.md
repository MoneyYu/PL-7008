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
- import structured inventory into Dataverse and configure the read-only `Get plant fixture inventory` Tool from the Microsoft Dataverse connector action **List rows from selected environment**, with only the copied column logical names required by **Filter rows** and **Sort By**; select the table in the picker, or, if the UI requires manual entry, paste the copied table set name;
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

Complete only this primary **Data workspace** path for the lab. Use an alternative below only when the tenant entry screen differs or the existing **Primary column** cannot be selected; do not run multiple import methods.

1. On the **Tables** page, select the **Create with Excel or .CSV file** tile when it is shown. If the tile is not shown, select **+ New table** and then choose **Import an Excel file or .CSV** on the **Choose an option to create tables** page.
2. Upload `Plant-Fixture-Inventory.csv`, then select **Import** if prompted. The preview initially shows only the first 20 rows; the remaining rows are ingested after the table is saved.
3. On the Data workspace canvas, follow the dashed line from the uploaded CSV file to the newly generated table box (typically on the right, showing an AI-generated table name such as `Equipment` and an **Imported with AI** badge). Select the **...** menu in that table box's upper-right corner (not on the CSV file) > **Properties** to open **Edit table**, and set **Display name** to:

   ```text
   Plant Fixture Inventory
   ```

4. In **Primary column**, select the existing `EquipmentID` column. Do not use the hidden Dataverse GUID or the repeating `LineCode` column. If this screen cannot select the existing **Primary column**, stop before **Save and exit**. Expand the alternative import paths below and use the **Power Query fallback**.
5. Select **Save**, then select **Save and exit** to create the table and start background ingestion.

<details>
<summary>Alternative import paths (use only if the Data workspace path is unavailable)</summary>
<div markdown="1">

**Direct external-data preview path**

1. Select **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `Plant-Fixture-Inventory.csv` and confirm row 1 is used as the column headers. Only if a column name or data type is clearly inferred incorrectly, select that column header > **Edit column** to adjust it.
3. Open **Edit table properties**, set the display name to `Plant Fixture Inventory`, and select `EquipmentID` as **Primary column**.
4. If the preview cannot select the existing `EquipmentID` column as **Primary column**, do not select **Create**; use the Power Query path. Otherwise, select **Create**.

**Power Query fallback**

1. Select **Tables** > **Import** > **Import data** > **Text/CSV**.
2. Upload `Plant-Fixture-Inventory.csv`, verify its headers and column types, and select **Load to new table**.
3. Use `Plant Fixture Inventory` as the table name and select `EquipmentID` as **Unique primary name column**. Verify the mappings, then select **Next** > **Refresh manually** > **Publish**.

If you adjust column types in Direct preview or Power Query, set `UnitsAvailable` to **Whole number** (no decimals), `QualityApprovalRequired` and `SafetyApprovalRequired` to **Yes/No**, `AccessibilityNotes` and `SafetyNotes` to **Multiple lines of text**, and all other columns to **Single line of text**.

</div>
</details>

After the table is created, open **Solutions** > **Lab Exercises** (or the approved solution) and confirm that the table is listed. If it is already present through the environment's **Preferred solution**, do nothing; otherwise select **Add existing** > **Table** and add it. Use the background import time for Exercise 2.

### Task 1.3 - Verify the 1,500-row import

1. Open `Plant Fixture Inventory`, select **Refresh**, and wait for the background import to finish.
2. Confirm that the table contains **1,500 rows**.

If the table shows fewer than 1,500 rows immediately after creation, wait briefly and refresh again while ingestion completes.

### Task 1.4 - Record the actual names

1. Open **Solutions** > **Lab Exercises** (or **Tables** > **Custom**) > `Plant Fixture Inventory`.
2. In the **Schema** card, select **Columns**, and then select the **Custom columns** filter. This hides system columns and leaves the imported business columns visible.
3. Power Apps copies only one column name at a time; `Ctrl+A` does not bulk-copy this grid, and a long **Name** can be visually shortened with `...`. Copy only these three Logical Names:

   - Locate the row by its **Display name**.
   - Select that row's **...** menu beside the Display name.
   - Select **Advanced** > **Tools** > **Copy logical name**.
   - Paste the full lowercase value into a temporary note, such as Notepad, and label it with the Display name.
   - Repeat for the remaining rows in this table.

   | Display name | Where the copied Logical Name is used |
   |---|---|
   | `EquipmentID` | **Sort By** |
   | `PlantCode` | **Filter rows** |
   | `LineCode` | **Filter rows** |

4. Replace each bracketed token in Exercise 3 with the entire copied value, not a shortened display name and not only a replacement prefix. AI-assisted import can change the stem or suffix; for example, `EquipmentID` might become `cr644_equipmentid1`, while `Location` might become `cr644_locationdescription`.
5. Do not copy the other business columns for this lab. The optional **Select columns** input is omitted from the tool. If **Table name** cannot be selected and requires a typed table string, copy the table's **set name** from the table hub's **Table properties** card > **Tools** > **Copy set name** (or from a solution table row > **...** > **Advanced** > **Tools** > **Copy set name**).

## Exercise 2 - Add knowledge and cumulative instructions

Open `FATP Operations Assistant` and do not create a new agent.

1. Open **Build** > **Knowledge** and upload one file at a time. Keep **Name** as the filename and set the matching **Description**:
   - `Fixture-and-ESD-Policy.pdf`

     **Description**

     ```text
     Approved fixture classes, board-revision fit, ESD safety, and Quality/Safety approval policy for test stations in TW-N1, TW-C2, TW-S3, and MY-P4; does not contain live inventory counts.
     ```

   - `Peak-Ramp-Playbook.pdf`

     **Description**

     ```text
     Peak Shipment Week playbook covering freeze and changeover dates, plant and line readiness, quality/safety governance, and control-room escalation across TW-N1, TW-C2, TW-S3, MY-P4, HQ, and R&D.
     ```

   - `Line-Execution-Guide.docx`

     **Description**

     ```text
     Day/Night Production Line execution guide covering Peak Ramp timing, pre-shift checks, in-shift controls, handoff, control-room service levels, and stop-line escalation.
     ```

   - `Peak-Ramp-FAQ.docx`

     **Description**

     ```text
     Approved Peak Ramp FAQ covering shipment dates, plant scope, leave restrictions, incident priority rules, required fixture inventory fields, and escalation contacts.
     ```
2. After entering each Description, select **Add to agent** and wait until all four sources show **Ready**.
3. Confirm the HR PDF and ILO source from Copilot 01 remain present.
4. In **Build** > **Knowledge** > **Public websites**, keep **Search all websites** off.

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

### Task 3.1 - Configure List rows from selected environment

1. Open **Build** > **Tools** > **Add a tool**.
2. Under **Run a single action**, select **List rows from selected environment**.
3. In the **Add a tool** details pane, confirm that the item is a **Connector action**, then select **Add**.
4. Select or create the approved Dataverse connection.
5. Name the tool:

   ```text
   Get plant fixture inventory
   ```

6. Configure:

| Field | Setting |
|---|---|
| Environment | Select the same approved environment that contains `Plant Fixture Inventory` |
| Table name | Select `Plant Fixture Inventory`; if the UI requires a set name, paste the copied set name |
| Row count | `50` |
| Select columns | Do not add this optional input. If it is already present, remove it; never leave it on **Dynamically fill with AI**. If the UI forces the row to remain, use **Custom value** with no text and verify the actual request has no `$select`. |
| Sort By | `[COPIED EQUIPMENTID LOGICAL NAME] asc` |
| Permissions | **Always allow** |
| When this tool may be used | Agent may use this tool at any time |
| After running | Write the response with generative AI |

Replace the entire **Sort By** token with the full copied `EquipmentID` Logical Name. Do not assume a `fab_` prefix or an unchanged suffix. `Row count = 50` is above the largest 25-row station slice; it prevents unintended truncation.

### Task 3.2 - Stage A: prove one fixed Custom query

Keep **Filter rows** on **Custom value** for the first run. Before pasting, replace **both** bracketed tokens with the complete copied Logical Names:

```odata
[COPIED PLANTCODE LOGICAL NAME] eq 'TW-N1' and [COPIED LINECODE LOGICAL NAME] eq 'N1-SMT-01'
```

Use this tool description:

```text
Read the approved Plant Fixture Inventory Dataverse table. The current custom
filter proves the exact TW-N1 / N1-SMT-01 slice. Match PlantCode and fixture
test station LineCode using their copied logical names and return rows in
EquipmentID order. This read does not reserve equipment.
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

Change only **Filter rows** to **Fill with AI**. Replace every bracketed token in the field description with the complete copied Logical Name:

```text
Build one Dataverse OData $filter using [COPIED PLANTCODE LOGICAL NAME] and
[COPIED LINECODE LOGICAL NAME]. The input is complete only when the user supplied
an exact PlantCode and exact 60-station fixture test station LineCode. Use:
[COPIED PLANTCODE LOGICAL NAME] eq 'TW-C2' and [COPIED LINECODE LOGICAL NAME] eq 'C2-AOI-01'.
Never derive a fixture LineCode from a catalog PlantLineCode or from L2-NET.
When either identifier is missing, return without a tool call and ask one question.
```

Keep **Table name**, **Row count `50`**, **Sort By**, and the tool's other settings unchanged. Confirm that the optional **Select columns** input is not added. Replace the Stage A tool description with:

```text
Read one exact PlantCode plus fixture test station LineCode slice from the Plant
Fixture Inventory Dataverse table. Reject missing identifiers. Never translate
a catalog PlantLineCode such as TW-C2-L2-NET or L2-NET into C2-AOI-01. Use the
copied Logical Names, 50-row limit, and EquipmentID ascending sort. This tool
is read-only.
```

Save and start a fresh Preview.

### Optional wrapper when server-side validation is required

If the environment requires a reusable read-only wrapper, create a workflow named `Get plant fixture inventory` with required `PlantCode` and `FixtureLineCode` inputs. Before its Dataverse action, validate the exact two values against the 60 allowed fixture station pairs and reject every missing or unpaired value. The valid branch calls the same **List rows from selected environment** configuration and returns `Sent`-style result data.

When this wrapper is published as the agent tool, **disable or remove the original direct `List rows from selected environment` tool**. Skill instructions and Copilot 04 `Capability use` must point to the one retained wrapper, not both paths.

## Exercise 4 - Add the exact Skill

### Task 4.1 - Upload the ZIP

1. Open **Build** > **Skills** > **Add skill** > **Upload a skill**.
2. Upload `fixture-recommendation-skill.zip`.
3. Confirm the Skill name is `fixture-recommendation`.
4. Save and open a new Preview.

The packaged `SKILL.md` source is exactly the following. Its `<prefix>_...` values are illustrative inside the Skill; configure the tool's actual full copied Logical Names in the selected-environment action inputs above.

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
| The three required copied column Logical Names drive Filter rows and Sort By rather than display-name guesses | [ ] |
| `Get plant fixture inventory` uses **List rows from selected environment** with the approved **Environment**, Row count 50, and EquipmentID ascending sort; optional `Select columns` is not added | [ ] |
| The fixed Custom query proves the connection before `Fill with AI` | [ ] |
| Both `TW-N1/N1-SMT-01` and `TW-C2/C2-AOI-01` slices are verified with the **Preview > Debug mode > activity trace** | [ ] |
| `TW-C2-L2-NET` or `L2-NET` never becomes `C2-AOI-01` | [ ] |
| Missing `LineCode` produces zero inventory calls | [ ] |
| The exact Skill is present and only its description is replaced for the broad test | [ ] |

Continue with [Copilot 03](../../copilot-03-workflow-automation/en/index.md).
