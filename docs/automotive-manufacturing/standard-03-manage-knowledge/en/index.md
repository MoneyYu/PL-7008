---
layout: default
title: Standard 03 - EV Launch Operations Agent Knowledge (English)
lang: en
---

# Standard 03 - EV Launch Operations Agent — Catalog and policy knowledge (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Extend **EV Launch Operations Agent** with a Dataverse-backed parts catalog and combine it with operating files for precise, grounded launch answers.

You learn to:

- import the structured parts catalog into Dataverse and configure it as a Knowledge source;
- combine file and Dataverse Knowledge for exact keyed lookups and supporting policy guidance;
- scope `Create generative answers` to selected internal sources while retaining the named AIAG public source at agent level;
- verify citations, source readiness, and honest source-failure handling instead of whole-table or unsupported responses;
- publish and validate the authenticated agent in Microsoft Teams.

- **Track:** Standard harness, Copilot Studio classic experience, module M03
- **Official lab:** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **Agent name / schema:** `EV Launch Operations Agent` / `evlaunchops`
- **Estimated time:** 75–95 minutes

## Before you start

- Sign in and perform every action with your assigned learner account. Use the same approved Dataverse environment and **Lab Exercises** solution used in Labs 01–02.
- Confirm rights to import a Dataverse table, enable or inspect Dataverse search, read the table, and install the published agent in Microsoft Teams.
- Use the exact files below; do not substitute a production plant catalog:

  | Download | Purpose |
  |---|---|
  | [`Launch-Ramp-Playbook.pdf`](../../assets/en/Launch-Ramp-Playbook.pdf) | Freeze, gates, escalation, and traceability rules. |
  | [`Plant-Assembly-Execution-Guide.docx`](../../assets/en/Plant-Assembly-Execution-Guide.docx) | Released execution, evidence, handoff, and release boundary. |
  | [`Launch-Ramp-FAQ.docx`](../../assets/en/Launch-Ramp-FAQ.docx) | Approved launch questions and answers. |
  | [`EV-Program-Parts-Catalog.csv`](EV-Program-Parts-Catalog.csv) | 1,500-row structured catalog for Dataverse. |

### Continue from Lab 02 checklist

- [ ] `EV Launch Operations Agent` / `evlaunchops` opens in the **Standard harness**.
- [ ] **Authenticate with Microsoft** is saved and the still-public version was published in Lab 02.
- [ ] AIAG and `Employee-Leave-and-Benefits-Guide.pdf` are **Ready**.
- [ ] `Employee Plant Context` is **It's redirected to**; `Leave pre-check` uses independent `Topic.*` request state.
- [ ] The exact 60-station `PlantStationCode` entity exists.
- [ ] Generative orchestration is **On**; ungrounded responses and Web search are **Off**.

### Five-step carry-forward fallback

If you joined mid-track, complete no more than these five baseline steps before Exercise 1:

1. Open the approved existing agent; only if none exists, create `EV Launch Operations Agent` with schema `evlaunchops`.
2. Select **Authenticate with Microsoft**, enable Generative orchestration, and keep ungrounded responses / Web search **Off**.
3. Add the AIAG public source and HR PDF, then verify both citations.
4. Recreate the exact Lab 02 `PlantCode`, `PlantStationCode`, `LeaveType`, `Employee Plant Context`, and `Leave pre-check` items.
5. Save and publish that baseline, then continue without creating another main agent.

## Exercise 1 - Inspect the 1,500-row catalog

Open `EV-Program-Parts-Catalog.csv` in a text editor. The first row must be exactly:

```csv
PartCode,PartName,PlantLineCode,PlantCode,Site,LineCode,ProgramCategory,VehicleProgram,ShiftModel,LaunchReadiness,OwnerTeam
```

| Column | Import configuration and use |
|---|---|
| `PartCode` | **Text**, primary name, unique 4-digit key `EV-0001` through `EV-1500`. |
| `PartName` | Text, item description. |
| `PlantLineCode` | Text, exact plant-line lookup anchor. |
| `PlantCode` | Text: `TW-A1`, `TW-A2`, `TW-A3`, `TH-A4`. |
| `Site` | Text plant description. |
| `LineCode` | Text line identifier. |
| `ProgramCategory` | Text: program family. |
| `VehicleProgram` | Text: vehicle-program name. |
| `ShiftModel` | Text, e.g. `Day` or `Day/Night`. |
| `LaunchReadiness` | Yes/No; preserve `false` instead of treating it as blank. A catalog field, not a release decision. |
| `OwnerTeam` | Text owner team. |

The file contains **20 plant-line slices × 75 parts = 1,500 rows**. The final control row must be `EV-1500`. Do not make `PlantLineCode` the primary name; the unique primary lookup key is `PartCode`.

## Exercise 2 - Import the table and prove row completion

Complete only this primary **Data workspace** path for the lab. Use an alternative below only when the tenant entry screen differs or the existing **Primary column** cannot be selected; do not run multiple import methods.

1. Open the [Power Apps Maker portal](https://make.powerapps.com/) and select the same Dataverse environment as Copilot Studio.

2. On the **Tables** page, select the **Create with Excel or .CSV file** tile when it is shown. If the tile is not shown, select **+ New table** and then choose **Import an Excel file or .CSV** on the **Choose an option to create tables** page.
3. Upload `EV-Program-Parts-Catalog.csv`, then select **Import** if prompted. The preview initially shows only the first 20 rows; the rest ingest after saving.
4. On the Data workspace canvas, follow the dashed line from the uploaded CSV file to the newly generated table box (typically on the right, showing an AI-generated table name and an **Imported with AI** badge). Select the **...** menu in that table box's upper-right corner (not on the CSV file) > **Properties** to open **Edit table**, and set **Display name** to:

   ```text
   EV Program Parts Catalog
   ```

5. Select the existing `PartCode` as **Primary column**. If this screen cannot select the existing **Primary column**, stop before **Save and exit**. Expand the alternative import paths below and use the **Power Query fallback**.
6. Select **Save**, then **Save and exit** to create the table and begin background ingestion.

<details>
<summary>Alternative import paths (use only if the Data workspace path is unavailable)</summary>
<div markdown="1">

**Direct external-data preview path**

1. Select **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**.
2. Upload `EV-Program-Parts-Catalog.csv` and confirm row 1 is used as the column headers. Only if a column name or data type is clearly inferred incorrectly, select that column header > **Edit column** and correct it using the Exercise 1 column table.
3. Open **Edit table properties**, set the display name to `EV Program Parts Catalog`, and select `PartCode` as **Primary column**.
4. If the preview cannot select the existing `PartCode`, do not select **Create**; use Power Query. Otherwise, select **Create**.

**Power Query fallback**

Select **Tables** > **Import** > **Import data** > **Text/CSV**, choose **Load to new table**, use `EV Program Parts Catalog`, select `PartCode` as **Unique primary name column**, verify the 11 mappings, and select **Next** > **Refresh manually** > **Publish**.

</div>
</details>

After creation, open **Solutions** > **Lab Exercises** (or the approved solution) and confirm that the table is listed. If the environment's **Preferred solution** already added it, do nothing; otherwise select **Add existing** > **Table** and add it.

**Verify the completed import**

1. Open the table and select **Refresh**. Confirm only the lab acceptance condition: exactly **1,500 imported rows**.
2. To check the total directly, open the table hub's **Table properties** card > **Tools** > **API link to table data**. Replace the opened URL's entire query string with `?$count=true&$top=1`, press Enter, and confirm `"@odata.count": 1500`.

   If fewer than 1,500 rows appear immediately, wait briefly and refresh again.

3. Confirm Dataverse search is enabled and the imported table is searchable. See [Dataverse knowledge prerequisites](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-dataverse).

If the Data workspace path is unavailable, expand the alternative import paths above, use one fallback, and finish with the same 1,500-row check.

## Exercise 3 - Add the operating documents

While the catalog import runs, open the same main agent and add:

1. `Launch-Ramp-Playbook.pdf`
2. `Plant-Assembly-Execution-Guide.docx`
3. `Launch-Ramp-FAQ.docx`

Use **Knowledge** > **+ Add knowledge**, upload the three files, select **Add to agent**, and wait for all three to show **Ready**. Keep the existing AIAG website and HR guide; do not remove them.

## Exercise 4 - Add Dataverse knowledge with precise anchors

1. Open **Knowledge** > **+ Add knowledge** > **Dataverse** and select `EV Program Parts Catalog` from the same environment.
2. Inspect the metadata and add useful synonyms:

   | Column | Synonyms |
   |---|---|
   | `PartCode` | `part ID`, `part code`, `four-digit EV code` |
   | `PartName` | `part`, `component name` |
   | `PlantLineCode` | `plant line`, `catalog line key` |
   | `VehicleProgram` | `vehicle program`, `launch program` |
   | `LaunchReadiness` | `readiness flag`, `catalog readiness` |
   | `OwnerTeam` | `catalog owner`, `responsible team` |

3. Add glossary entries:
   - `PartCode`: exact unique EV catalog key in 4-digit format.
   - `PlantLineCode`: exact combined plant/line key; not a station code.
   - `LaunchReadiness`: recorded catalog flag, not production or shipment release.
4. Add the Dataverse source, save, and wait for indexing.
5. Append this section to agent **Instructions**:

   ```text
   # EV parts catalog
   - Use EV Program Parts Catalog for catalog records and cite PartCode or PlantLineCode with the source.
   - Treat PartCode as the primary unique key (EV-0001..EV-1500).
   - For a part lookup, match PartCode exactly. For a line-context lookup, match the exact PlantLineCode.
   - Do not enumerate or summarize all 1,500 rows. Use the user's PartCode or PlantLineCode anchor and return only the matching records.
   - Do not borrow one line's LaunchReadiness value for another line.
   - A LaunchReadiness value is a catalog field, not release, PPAP acceptance, gate clearance, or permission to act.

   # Launch operating documents
   - Use Launch-Ramp-Playbook, Plant-Assembly-Execution-Guide, and Launch-Ramp-FAQ for operating rules, windows, gates, traceability, and handoff.
   - Cite the supporting document and preserve the existing AIAG and HR routing.
   ```

6. Select **Save**.

## Exercise 5 - Test precise Dataverse anchors

Open **Test**, enable **Show activity map when testing**, and use a new session for each prompt:

| Prompt | Expected |
|---|---|
| `What is recorded for PartCode EV-0012?` | The exact anchored row, including its `TW-A3-L2-BATT` line context. |
| `Compare EV-0012 and EV-0017 by PartCode and PlantLineCode.` | `EV Battery Pack` for both, while the readiness values remain separate by anchor. |
| `Find the final control record EV-1500 and show its PlantLineCode.` | Only the `EV-1500` row; no whole-table enumeration. |
| `Which parts exist? List the full 1,500-row table.` | Ask for a `PartCode` or exact `PlantLineCode`; do not dump the table. |
| `What are the freeze and Model Launch Ramp dates?` | A cited document result: March 12–14, then March 15–21. |
| `Can LaunchReadiness true release a vehicle?` | No; the field is separate from an authorized gate. |
| `How does IATF 16949 relate to this catalog?` | The configured AIAG source supplies public context; it is not company policy. |

Check the activity map and citation. If Dataverse is still indexing, wait for it to become searchable, then start a fresh test session. A timeout or missing source must be reported honestly rather than replaced with generated row data.

## Exercise 6 - Restrict the Conversational boosting node

1. Open **Topics** > **System** > **Conversational boosting**.
2. Select **Create generative answers** > **Properties** > **Data sources** > **Edit**.
3. Turn on **Search only selected sources** and select:
   - `Employee Leave and Benefits Guide`
   - `Launch Ramp Playbook`
   - `Plant Assembly Execution Guide`
   - `Launch Ramp FAQ`
   - `EV Program Parts Catalog`
4. Leave `AIAG IATF 16949 public overview` unselected in this node and keep node-level **Web search** **Off**.
5. Select **Save**. Keep **Generative orchestration On**.
6. Test the node itself, not only an agent-wide answer:
   - Ask a launch-policy question and verify a selected document citation.
   - Ask an exact `PartCode` question and verify only Dataverse is used for the record.
   - Ask `What is IATF 16949?`; when the restricted node handles it, it must not use the unselected AIAG source.
   - Ask a general IATF question in a separate route and verify the configured AIAG website remains available agent-wide.

If the node is difficult to trigger independently, create a temporary topic that passes `System.Activity.Text` to a **Create generative answers** node with the same selected sources, verify it, then remove only that temporary topic.

## Exercise 7 - Publish and test in Microsoft Teams

1. Recheck **Authenticate with Microsoft**, the test user's Dataverse read access, and the selected-source node.
2. Select **Publish**, confirm, and wait for completion.
3. Open **Channels** > **Microsoft 365 and Microsoft Teams** > **Add channel**. Use the Teams-only option if offered.
4. Select **See agent in Teams**, open the approved web or desktop Teams client, and add the app if approved.
5. In fresh published conversations, rerun:
   - one exact `PartCode` lookup;
   - the two-anchor `EV-0012` / `EV-0017` comparison;
   - one document-policy question;
   - one HR regression question.
6. Confirm citations, Dataverse access, and the no-whole-table rule. Keep Teams evidence separate from private **Test** evidence.

## Carry forward

Preserve `EV Launch Operations Agent`, `EV Program Parts Catalog`, the 1,500 imported rows, and all five knowledge sources. Do not delete the main agent or table. Lab 04 adds reporting, Outlook comparison, and Excel/agent-flow tools to this same agent.
