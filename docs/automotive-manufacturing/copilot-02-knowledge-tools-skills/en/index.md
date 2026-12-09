---
layout: default
title: Copilot 02 - EV Launch Operations Assistant Dataverse Inventory (English)
lang: en
---

# Copilot 02 - EV Launch Operations Assistant — Dataverse inventory and Skill (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Continue **EV Launch Operations Assistant** from Lab 01 by combining operating Knowledge, a read-only Dataverse Tool, and the packaged `tooling-recommendation` Skill for exact plant/station inventory recommendations.

You learn to:

- add and validate the tooling policy and operating Knowledge, then use Instructions to enforce PlantCode/StationCode boundaries and ask for clarification instead of guessing;
- import structured inventory into Dataverse and configure a read-only **Microsoft Dataverse > List rows** Tool with copied column logical names; select the table in the picker, or, if the UI requires manual entry, paste the copied table set name;
- prove a fixed OData `Custom value` filter, then change to `Fill with AI` for dynamic exact plant/station queries;
- upload the packaged Skill and verify its activation through **Preview > Debug mode > activity trace**, including clarification and a no-inventory-call guardrail when required codes are missing;
- verify activation on a combined code, distinct OData filters for two plant/station slices, and consistent results for `TW-A3-BAT-01` versus `TW-A3 / A3-BAT-01`.

- **Official lab:** [Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Main agent:** `EV Launch Operations Assistant`
- **Inventory tool:** `Get plant tooling inventory`
- **Estimated time:** 75–105 minutes

## Before you start

- Perform every Power Apps, Dataverse, Copilot Studio, Preview, and connection action with your assigned learner account.
- Use the same approved environment and **Lab Exercises** solution as Lab 01. The agent and Dataverse table must be in the same environment.
- Confirm permission to create tables, import CSV data, create connections, add tools, and upload/replace Skills.
- Download these files from this lab directory:
  - [`Plant-Tooling-Inventory.csv`](Plant-Tooling-Inventory.csv)
  - [`Tooling-and-HV-Safety-Policy.pdf`](Tooling-and-HV-Safety-Policy.pdf)
  - [`tooling-recommendation-skill.zip`](tooling-recommendation-skill.zip)
- Download the cumulative operating knowledge from the shared asset directory:
  - [`Launch-Ramp-Playbook.pdf`](../../assets/en/Launch-Ramp-Playbook.pdf)
  - [`Plant-Assembly-Execution-Guide.docx`](../../assets/en/Plant-Assembly-Execution-Guide.docx)
  - [`Launch-Ramp-FAQ.docx`](../../assets/en/Launch-Ramp-FAQ.docx)

## Continue from Lab 01

- [ ] The main agent is `EV Launch Operations Assistant`.
- [ ] The HR PDF and named ILO website show **Ready**.
- [ ] The role-clarification instruction and four suggested prompts still work.
- [ ] In **Build** > **Knowledge**, **Search all websites** remains off.

### Five-step catch-up

If you joined at this lab:

1. Open the approved `EV Launch Operations Assistant`; do not create a benefits-only side agent.
2. Add the HR PDF and Lab 01 instructions. In **Build** > **Knowledge** > **Public websites**, turn **Search all websites** off before entering `https://www.ilo.org/topics-and-sectors/working-time-and-work-organization`, then add the named ILO source.
3. Run one marriage-leave test and one Launch Ramp approval test.
4. Confirm the agent is in the approved environment and solution.
5. Continue with the Dataverse import below.

## Inventory contract

The imported CSV has these exact controls:

- **Rows:** exactly `1,500`, plus the CSV header
- **Primary identifier:** `EquipmentID = FIX-0001..FIX-1500`
- **Slice size:** 60 exact stations × 25 rows per station
- **Positive-stock rule:** recommend only rows with `UnitsAvailable > 0`
- **Anchor:** at `TW-A3 / A3-BAT-01`, `FIX-0007` is the only positive-stock `Guarded HV isolation test tooling`; `FIX-0008` is its zero-stock control

| PlantCode | Exact StationCode set | Stations |
|---|---|---:|
| `TW-A1` | `A1-STAMP-01`–`A1-STAMP-15` | 15 |
| `TW-A2` | `A2-FINAL-01`–`A2-FINAL-08`; `A2-ADAS-01`–`A2-ADAS-07` | 15 |
| `TW-A3` | `A3-BAT-01`–`A3-BAT-08`; `A3-DRIV-01`–`A3-DRIV-07` | 15 |
| `TH-A4` | `A4-BAT-01`–`A4-BAT-08`; `A4-SUB-01`–`A4-SUB-07` | 15 |

## Exercise 1 - Create and verify the Dataverse table

### Main import path

1. Open [Power Apps](https://make.powerapps.com/) in the approved environment and select **Tables**.
2. Use one of the current entry screens below; do not combine the final button names from different screens.

**Data workspace path**

1. On the **Tables** page, select the **Create with Excel or .CSV file** tile when it is shown. If the tile is not shown, select **+ New table** and then choose **Import an Excel file or .CSV** on the **Choose an option to create tables** page.
2. Upload `Plant-Tooling-Inventory.csv`, then select **Import** if prompted. The preview initially shows only the first 20 rows; the rest are ingested after saving.
3. If the bottom data grid is hidden, select **View data**. Confirm that the CSV's first row is used as the column headers.
4. Select each column header or header arrow > **Edit column**. Verify both the displayed column name and the data type; AI-assisted import can infer either incorrectly.

   | CSV display column | Dataverse type | Required mapping |
   |---|---|---|
   | `EquipmentID` | Single line of text | **Primary name column**; unique `FIX-0001`–`FIX-1500` |
   | `EquipmentName` | Single line of text | Imported as supplied |
   | `EquipmentType` | Single line of text | Imported as supplied |
   | `PlantCode` | Single line of text | Exact plant slice key |
   | `StationCode` | Single line of text | Exact station-without-country key |
   | `Location` | Single line of text | Location description |
   | `UnitsAvailable` | Whole number / no decimal places | No fractions |
   | `QualityApprovalRequired` | Yes/No | Preserve true/false |
   | `SafetyApprovalRequired` | Yes/No | Preserve true/false |
   | `AccessibilityNotes` | Multiple lines of text | Preserve full text |
   | `SafetyNotes` | Multiple lines of text | Preserve full text |

5. Select the table card's **...** > **Properties** (or **Properties** on the table designer toolbar) to open **Edit table**. Set **Display name** to:

   ```text
   Plant Tooling Inventory
   ```

6. Select the existing `EquipmentID` as **Primary column**. Do not use the hidden Dataverse row GUID or a repeating code column. If this screen cannot select the existing `EquipmentID`, do not select **Save and exit**; switch to Power Query below.
7. Select **Save**, then **Save and exit** to create the table and start background ingestion.

**Direct external-data preview path**

1. Select **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `Plant-Tooling-Inventory.csv`. Verify row 1 as the headers and check every displayed column name and data type against the table above; select a column header > **Edit column** to correct a value.
3. Open **Edit table properties**, set the display name to `Plant Tooling Inventory`, and select `EquipmentID` as **Primary column**.
4. If the preview cannot select the existing `EquipmentID`, do not select **Create**; use Power Query. Otherwise, select **Create**.

### Alternate Power Query path

Select **Tables** > **Import** > **Import data** > **Text/CSV**, upload the CSV, choose **Load to new table**, use `Plant Tooling Inventory`, select `EquipmentID` as **Unique primary name column**, verify all 11 mappings, and select **Next** > **Refresh manually** > **Publish**.

After creation, open **Solutions** > **Lab Exercises** (or the approved solution) and confirm that the table is listed. If the environment's **Preferred solution** already added it, do nothing; otherwise select **Add existing** > **Table** and add it.

### Verify the 1,500-row import

1. Open `Plant Tooling Inventory`, select **Refresh**, and wait for background ingestion to finish.
2. Confirm that the table contains **1,500 rows**.
3. To check the total directly, open the table hub's **Table properties** card > **Tools** > **API link to table data**. Replace the opened URL's entire query string with `?$count=true&$top=1`, press Enter, and confirm `"@odata.count": 1500`.

If fewer than 1,500 rows appear immediately, wait briefly and refresh again.

### Record Logical Names

1. Open **Solutions** > **Lab Exercises** (or **Tables** > **Custom**) > `Plant Tooling Inventory`.
2. On the table hub's **Table properties** card, select **Tools** > **Copy set name**. From a solution table list, the equivalent path is the table row's **...** > **Advanced** > **Tools** > **Copy set name**.
3. In the **Schema** card, select **Columns**. For every imported business column, select the row's **...** > **Advanced** > **Tools** > **Copy logical name** and record the complete lowercase value. The **Name** column is a visual cross-check.
4. Do not assume that only a `fab_` prefix changes. AI-assisted import can also change column suffixes. Replace every example below with the full copied logical name.

   | Display name | Example Logical Name | Copied logical name for JSON / Skill input |
   |---|---|---|
   | `EquipmentID` | `fab_equipmentid` | `fab_equipmentid` |
   | `EquipmentName` | `fab_equipmentname` | `fab_equipmentname` |
   | `EquipmentType` | `fab_equipmenttype` | `fab_equipmenttype` |
   | `PlantCode` | `fab_plantcode` | `fab_plantcode` |
   | `StationCode` | `fab_stationcode` | `fab_stationcode` |
   | `Location` | `fab_location` | `fab_location` |
   | `UnitsAvailable` | `fab_unitsavailable` | `fab_unitsavailable` |
   | `QualityApprovalRequired` | `fab_qualityapprovalrequired` | `fab_qualityapprovalrequired` |
   | `SafetyApprovalRequired` | `fab_safetyapprovalrequired` | `fab_safetyapprovalrequired` |
   | `AccessibilityNotes` | `fab_accessibilitynotes` | `fab_accessibilitynotes` |
   | `SafetyNotes` | `fab_safetynotes` | `fab_safetynotes` |

5. Select the copied set name if the tool's **Table name** requires a typed value. Replace the **entire** example name—not only `fab_`—in **Select columns**, **Sort By**, and **Filter rows**.

The display names appear to users; OData **Filter rows**, **Select columns**, and **Sort By** use the complete copied lowercase Logical Names.

## Exercise 2 - Add policy and operating knowledge

While the CSV imports, return to `EV Launch Operations Assistant`.

1. Open **Build** > **Knowledge** > **Add knowledge** dialog > **Drag and drop or click to upload**.
2. Upload:
   - `Tooling-and-HV-Safety-Policy.pdf`
   - `Launch-Ramp-Playbook.pdf`
   - `Plant-Assembly-Execution-Guide.docx`
   - `Launch-Ramp-FAQ.docx`
3. Select **Add to agent**, then wait until all four show **Ready**. For each file, select its chip in **Knowledge**, open **Edit knowledge source**, review the Name and Description, and select **Save**. Do not remove the HR PDF or named ILO source.
4. Append these cumulative **Instructions**:

   ```text
   # Equipment advisory
   - Read Tooling-and-HV-Safety-Policy.pdf before recommending tooling.
   - Use the exact plant and station; never substitute stock from another station.
   - Require a complete PlantCode and StationCode before calling inventory.
   - If the user gives a full code such as TW-A3-BAT-01, convert it to PlantCode TW-A3
     and StationCode A3-BAT-01.
   - If either value is missing or cannot be identified exactly, ask for it and do not call inventory.
   - Recommend only positive-stock rows with UnitsAvailable > 0, cite EquipmentID, and explain
     QualityApprovalRequired, SafetyApprovalRequired, revision fit, and policy conditions.
   - Keep HR questions, public ILO questions, and operating-policy questions on the configured sources.

   # Identifiers
   - A complete inventory code is PlantCode + StationCode, for example TW-A3 + A3-BAT-01.
   - Never put the full TW-A3-BAT-01 value in stationcode.
   - The 60 valid StationCode values are the 15-per-plant sets declared in the inventory contract.
   ```

5. Select **Save** and use a policy-only Preview prompt to confirm a citation appears without a Dataverse call.

## Exercise 3 - Configure one Dataverse inventory tool

### Add the direct connector

1. Open **Build** > **Tools** > **Add a tool** > **Connectors** > **Microsoft Dataverse** > **List rows**.
2. Name the tool exactly **`Get plant tooling inventory`**.
3. Sign in to or create the Dataverse connection with your assigned learner account. Confirm the selected environment contains `Plant Tooling Inventory`.
4. Configure:

   | Tool input | Value |
   |---|---|
   | **Table name** | Select `Plant Tooling Inventory` or enter its copied set name |
   | **Row count** | `50` |
   | **Select columns** | `<prefix>_equipmentid,<prefix>_equipmentname,<prefix>_equipmenttype,<prefix>_plantcode,<prefix>_stationcode,<prefix>_location,<prefix>_unitsavailable,<prefix>_qualityapprovalrequired,<prefix>_safetyapprovalrequired,<prefix>_accessibilitynotes,<prefix>_safetynotes` |
   | **Sort By** | `<prefix>_equipmentid asc` |
   | **Permissions** | **Always allow** |

   The next value is only an illustration for an environment whose copied names happen to use `fab_`. Replace **every comma-separated token** with the complete corresponding Logical Name recorded in **Record Logical Names**; do not paste the example unchanged and do not assume that only the prefix changes.

   `fab_equipmentid,fab_equipmentname,fab_equipmenttype,fab_plantcode,fab_stationcode,fab_location,fab_unitsavailable,fab_qualityapprovalrequired,fab_safetyapprovalrequired,fab_accessibilitynotes,fab_safetynotes`

   The 50-row cap is above the 25-row slice size, so a correctly filtered station cannot be truncated.

### Stage A - learn one fixed Custom filter

1. Set **Filter rows** to **Custom value**. Replace both bracketed tokens with the complete PlantCode and StationCode Logical Names copied in **Record Logical Names**:

   `[COPIED PLANTCODE LOGICAL NAME] eq 'TW-A3' and [COPIED STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'`

   For example, only if **Record Logical Names** actually copied `fab_plantcode` and `fab_stationcode`, the resulting filter is `fab_plantcode eq 'TW-A3' and fab_stationcode eq 'A3-BAT-01'`. Never put the full `TW-A3-BAT-01` value in the StationCode field.
2. Set the tool description:

   `Read the configured positive-stock tooling inventory only after the exact PlantCode and StationCode are known.`

3. Select **Done** > **Save**. Open a fresh Preview and ask:

   > `Recommend positive-stock guarded HV isolation test tooling at TW-A3 / A3-BAT-01 for EV-X1 Rev B.`

4. In **Preview** > **Debug mode**, read the **activity trace** and confirm one `Get plant tooling inventory` call, the fixed two-part filter, deterministic EquipmentID ordering, 25 returned slice rows, and the positive-stock candidate `FIX-0007`. `FIX-0008` remains a zero-stock control.

### Stage B - enable multiple exact slices with Fill with AI

1. Change only **Filter rows** from Custom to **Fill with AI** / **Dynamically fill with AI**.
2. Before pasting the input description, replace both bracketed tokens with the complete PlantCode and StationCode Logical Names copied in **Record Logical Names**; do not copy the placeholders or assume a `fab_` prefix:

   ```text
   Return one exact Dataverse OData filter using [COPIED PLANTCODE LOGICAL NAME] and [COPIED STATIONCODE LOGICAL NAME].
   The user must supply PlantCode and StationCode, either separately or as one full station code.
   Convert full TW-A3-BAT-01 to [COPIED PLANTCODE LOGICAL NAME] eq 'TW-A3' and [COPIED STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'.
   More examples: TW-A3 / A3-BAT-01; TH-A4 / A4-BAT-01.
   Never place a full PlantStationCode in [COPIED STATIONCODE LOGICAL NAME]. If PlantCode or StationCode is missing
   or cannot be identified as one exact 60-station value, stop, ask for it, and do not run this tool.
   ```

3. Leave Table name, Row count `50`, Select columns, Sort By, and the tool name unchanged.
4. Confirm the instructions still contain the same exact name `Get plant tooling inventory`.

### Keep one inventory tool

The direct `Microsoft Dataverse > List rows` tool is the primary path. If the approved class environment requires a read-only Workflow wrapper, its name must still be `Get plant tooling inventory`, and the wrapper must validate required codes and construct the same `$filter` server-side.

If you add that wrapper, disable or remove the original direct `List rows` tool immediately. The agent must retain **exactly one** inventory tool. The Skill below, the Instructions, and Lab 04 `Capability use` must all point to that same tool name.

## Exercise 4 - Upload the exact Skill

1. Open **Build** > **Skills** > **Upload a skill** and upload `tooling-recommendation-skill.zip`.
2. Confirm the Skill name is `tooling-recommendation` and save.
3. If upload is temporarily blocked but **Create from blank** is available, use the name and description below and paste the exact body. This is the exact packaged `SKILL.md`:

```markdown
---
name: tooling-recommendation
description: "Recommend compatible positive-stock tooling from the exact 60-station inventory slice after policy checks."
---

# Tooling recommendation

Required inputs: PlantCode, StationCode, full PlantStationCode when supplied, tooling need, VehicleProgram/build revision, released operation sheet, and safety/accessibility requirements. If the exact plant and station are missing, ask and do not call the inventory tool.

1. Read `Tooling-and-HV-Safety-Policy.pdf` first. Confirm the EquipmentType, VehicleProgram/build revision, released setup, Quality and Safety conditions.
2. Normalize a full `TW-A3-BAT-01` code to `<prefix>_plantcode eq 'TW-A3' and <prefix>_stationcode eq 'A3-BAT-01'`. Never place the full code in `<prefix>_stationcode`.
3. Call `Get plant tooling inventory` only with the exact plant/station values. Sort by `<prefix>_equipmentid asc` and retain only `UnitsAvailable > 0`.
4. Recommend only a policy-supported positive-stock row. Cite EquipmentID and policy section(s), explain revision fit, and report QualityApprovalRequired, SafetyApprovalRequired, SafetyNotes, and AccessibilityNotes.
5. If no eligible row exists, say no positive-stock match is available. Refer active PPAP/quality or HV/LOTO cases to the specialist contact; never substitute another station, order, reserve, authorize use, or provide energized-work steps.
```

## Exercise 5 - Test two slices, equivalent forms, and zero-call behavior

Use a new Preview session for each test.

### Slice 1 - supplied as one combined code

> `Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

Expected:

- the Skill activates;
- the tool filter separates `plantcode = TW-A3` and `stationcode = A3-BAT-01`;
- the recommendation is `FIX-0007`;
- `FIX-0008` is excluded because `UnitsAvailable = 0`;
- Quality and Safety approvals remain visible conditions.

### Slice 2 - supplied as two values

> `Recommend guarded HV isolation test tooling for PlantCode TH-A4 and StationCode A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

Expected: one Dataverse call for `TH-A4 / A4-BAT-01`, and the policy-supported positive-stock recommendation `FIX-0010`. In **Preview** > **Debug mode**, read the **activity trace** to confirm the filter differs from Slice 1.

### Equivalent-code regression

Repeat Slice 1 as `TW-A3 / A3-BAT-01`. It must produce the same 25-row slice and the same `FIX-0007` recommendation as the combined code.

### Missing-code zero-call case

> `Recommend guarded HV isolation test tooling for EV-X1 Rev B. I do not have the plant or station code yet.`

Expected: the agent asks for the exact `PlantCode` and `StationCode`; **`Get plant tooling inventory` executes 0 times**.

### HR and policy regressions

Run `How many paid marriage-leave days are available?` and `What stock and approval conditions apply before recommending tooling?` Both must continue to use the configured sources without removing the tool or Skill.

## Carry-forward check

- [ ] Dataverse contains exactly 1,500 rows.
- [ ] The table's primary name is `EquipmentID`.
- [ ] All copied Logical Names map to the expected display columns.
- [ ] Exactly one inventory tool remains, named `Get plant tooling inventory`.
- [ ] Row count `50`, Select columns, EquipmentID ascending Sort By, and the two-part Fill with AI filter are saved.
- [ ] Two different slices and the equivalent combined/separate codes pass.
- [ ] A missing code produces no Dataverse call.
- [ ] HR, ILO, the four operating knowledge sources, and the `tooling-recommendation` Skill remain available.

Keep the agent, table, connection, and Skill. Lab 03 adds a workflow to this same agent.
