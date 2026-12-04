---
layout: default
title: Standard 04 - Factory Incident and Escalation Agent (English)
lang: en
---

# Standard 04 - Factory Incident & Escalation Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

You create **Factory Incident & Escalation Agent** for Tailwind Traders Electronics Manufacturing BU. It collects a consistent FATP incident, assigns a deterministic priority, then uses two synchronous workflows:

1. **Notify FATP Operations** — selected as an agent tool by generative orchestration.
2. **Write Line Incident** — called explicitly from a topic and configured with typed **Custom value** inputs.

You also compare these reusable workflows with a direct **Office 365 Outlook** connector.

- **Track:** Standard harness, classic experience, module M04
- **Official lab:** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **Estimated time:** 100–120 minutes
- **Level:** 200

> [!IMPORTANT]
> This lab never provides live line control, stop-ship authority, ESD clearance, or safety disposition. Use only fictional training incident data. Verify the exact training destination before an action. Do not post to production Teams, email, OneDrive, or MES resources.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Copilot Studio classic experience and **Lab Exercises** solution | Standard-harness authoring and agent-flow permissions |
| [ ] | [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) | Upload to your OneDrive; contains `LineIncidentsTable` |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/en/Peak-Ramp-Playbook.pdf) | Shared Peak Ramp policy |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/en/Line-Execution-Guide.docx) | Shared execution guidance |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/en/Peak-Ramp-FAQ.docx) | Shared FAQ |
| [ ] | OneDrive for Business and **Excel Online (Business)** | Required for Workflow 2 |
| [ ] | Approved training Teams channel or Outlook mailbox | Required for live notification verification |

Standard-harness build/testing and publishing depend on [licensing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), flow permissions, and tenant data policy. If Outlook, Teams, OneDrive, Excel, or any connection is blocked, complete the in-chat path, use the fallback, and record the blocked integration as **not run**.

## Required incident contract

The fixed intake fields are:

1. `PlantLineCode`
2. `IncidentType`
3. `SKUNumber`
4. `IncidentDetails`

Allowed IncidentType values are:

- `Line stop`
- `AOI false reject`
- `Material shortage`
- `Yield drop`
- `Safety/ESD event`
- `Other`

Priority rules:

| IncidentType | Priority |
|---|---|
| `Safety/ESD event` | `Urgent` |
| `Yield drop` | `Urgent` |
| Every other type | `Standard` |

The report ID formula is:

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

## Exercise 1 - Create and ground the agent

### Task 1.1 - Create the agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the classic experience.
2. Select **Agents** > **+ Create blank agent**.
3. Use:

   ```text
   Name: Factory Incident & Escalation Agent
   Schema name: factoryincident
   Solution: Lab Exercises
   Language: English (United States)
   ```

4. Select **Create**.

### Task 1.2 - Add instructions

Open **Overview** > **Instructions** and paste:

```text
# Role
You are the Tailwind Traders Factory Incident & Escalation Agent.

# Intake
- Use the "Report a line incident" topic for line-stop, AOI, material,
  yield, safety, ESD, or other FATP incident reports.
- Collect PlantLineCode, IncidentType, SKUNumber, and IncidentDetails.
- Priority is Urgent only for Safety/ESD event and Yield drop.

# Tools
- Use "Notify FATP Operations" as an agent tool only after a complete report
  when the user requests notification or Priority is Urgent.
- Never guess a recipient or destination. The approved destination is fixed
  in the tool.
- Never claim that a notification or tracker write succeeded before the
  tool returns its actual result.

# Safety and quality
- Do not provide stop-ship, restart, release, rework, or EHS disposition.
- Direct real safety, ESD, quality, and stop-ship decisions to approved plant owners.
- Do not expose real customer, production, employee, or supplier data.
```

Select **Save**, then start a fresh **Test** session.

### Task 1.3 - Add knowledge

1. Open **Knowledge** and upload the Playbook, Line Execution Guide, and FAQ.
2. Wait for every source to show **Ready**.
3. In **Settings**, set **Allow ungrounded responses** to **Off**.
4. Select **Save** and test:

   ```text
   What is the approved training boundary for Peak Shipment line changes?
   ```

Expected: the answer cites an uploaded source and does not authorize a change.

## Exercise 2 - Build Report a line incident

### Task 2.1 - Collect the four fields

1. Open **Topics** > **+ Add a topic** > **From blank**.
2. Name it `Report a line incident`.
3. Set the trigger description:

   ```text
   Use when a FATP employee wants to report a line stop, AOI false reject,
   material shortage, yield drop, safety/ESD event, or other line incident.
   ```

4. Add this message:

   ```text
   I'll collect four fields, calculate priority, and ask before writing or notifying.
   ```

5. Add questions:

| Question | Identify | Variable |
|---|---|---|
| `What is the PlantLineCode? (for example, TW-C2-L2-NET)` | User's entire response | `PlantLineCode` |
| `What type of incident is it?` | Multiple choice with the six allowed values | `IncidentType` |
| `What SKU is affected? Enter N/A if none.` | User's entire response | `SKUNumber` |
| `Describe the incident in one or two sentences.` | User's entire response | `IncidentDetails` |

Delete automatic conditions under the multiple-choice question; you add one deterministic priority rule.

### Task 2.2 - Generate the ID and priority

Add `ReportID`:

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

Set `Priority` initially to:

```text
Standard
```

Add a condition:

```powerfx
Or(
    Text(Topic.IncidentType) = "Safety/ESD event",
    Text(Topic.IncidentType) = "Yield drop"
)
```

In the condition branch set `Priority` to `Urgent` and send:

```text
This report is urgent. A tool notification does not replace the approved plant escalation procedure.
```

Select **Save**.

### Task 2.3 - Show the report

Add:

```text
Your training incident report is ready.

Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
PlantLineCode: {Topic.PlantLineCode}
Incident type: {Topic.IncidentType}
SKU: {Topic.SKUNumber}
Details: {Topic.IncidentDetails}
```

Test:

```text
Report a yield drop at TW-C2-L2-NET for TT-NET-800G Optical Transceiver. Yield fell below the training threshold for the latest run.
```

Expected: an ID beginning `MFG-` and `Priority = Urgent`.

## Exercise 3 - Compare a direct Outlook connector

This step calls **Office 365 Outlook** directly from the topic. It is optional and is not as reusable as the workflow in Exercise 4.

### Task 3.1 - Add the connector

1. Open **Tools** > **+ Add a tool**.
2. Select **Office 365 Outlook** > **Send an email (V2)**.
3. Select an approved training connection.
4. Set **When this tool may be used** to **Only when referenced by topics or agents**.
5. Select **Save**.

### Task 3.2 - Build email values

In the topic, create `Global.EmailSubject` and `Global.EmailBody`.

```powerfx
"[Factory Incident] " & Topic.ReportID & " - " & Topic.Priority &
" - " & Topic.PlantLineCode
```

```powerfx
"<p>A fictional FATP incident was reported.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>PlantLineCode:</b> " & Topic.PlantLineCode & "<br>" &
"<b>Incident type:</b> " & Text(Topic.IncidentType) & "<br>" &
"<b>SKU:</b> " & Topic.SKUNumber & "<br>" &
"<b>Details:</b> " & Topic.IncidentDetails & "</p>" &
"<p>This training message does not authorize production or safety action.</p>"
```

### Task 3.3 - Invoke the connector

In the topic, add a Boolean question before the direct connector:

```text
Send this fictional report to the exact approved training mailbox?
```

Save the response as `EmailConfirmed`. Add a condition for `EmailConfirmed = true`. In the **No** branch send:

```text
The report was not sent because you did not confirm the email destination.
```

In the **Yes** branch, add **Send an email (V2)** and bind:

| Input | Custom value |
|---|---|
| To | Your exact approved training mailbox or permitted `example.invalid` mailbox |
| Subject | `Global.EmailSubject` |
| Body | `Global.EmailBody` |

Select **Save** and start a new session. Test **Yes** and **No** separately. Verify the mailbox only if the approved connection permits delivery. The No branch must not call Outlook, and a blocked connector must not be reported as delivered.

## Exercise 4 - Workflow 1: Notify as an agent tool

### Task 4.1 - Create the flow

1. Open **Tools** > **+ Add a tool** > **Agent flow**.
2. Confirm:

   ```text
   When an agent calls the flow
   -> (notification action)
   -> Respond to the agent
   ```

3. Add trigger inputs:

| Name | Type | Description for AI |
|---|---|---|
| `ReportID` | Text | Complete MFG- incident ID |
| `PlantLineCode` | Text | Exact plant and line code |
| `IncidentType` | Text | One of the six approved incident types |
| `SKUNumber` | Text | Affected fictional SKU or N/A |
| `Priority` | Text | Urgent or Standard |
| `Summary` | Text | One or two sentence incident summary |
| `NeedsFollowUp` | Boolean | True only when the user requests follow-up or the report is urgent |
| `AffectedUnits` | Number | Fictional estimated affected units; zero if unknown |

4. Name the flow:

   ```text
   Notify FATP Operations
   ```

5. Select **Save draft**.

### Task 4.2 - Add Teams and a synchronous response

1. Add **Microsoft Teams** > **Post message in a chat or channel**.
2. Select only the approved training Team and channel.
3. Compose the message:

   ```text
   {ReportID} | {Priority} | {PlantLineCode}
   {IncidentType} | {SKUNumber}
   {Summary}
   Follow-up requested: {NeedsFollowUp}
   Affected units: {AffectedUnits}
   Training data only; not a release or safety authorization.
   ```

4. Replace placeholders with trigger **Dynamic content**.
5. In **Respond to the agent**, add Text output `NotificationResult`:

   ```text
   The training incident notification was sent to the approved training channel.
   ```

6. Open the response action settings and confirm **Asynchronous response** is **Off**. The complete workflow must respond within **100 seconds**.
7. Add a second **Respond to the agent** failure path after the Teams action. Configure that action's **Run after** settings so it runs when Teams has failed, timed out, or was skipped; return:

   ```text
   The notification did not complete. No successful delivery is claimed; ask the trainer to inspect the flow run.
   ```

   Set its Text output name to `NotificationResult` as well, so every response path preserves the tool's output schema.

8. Select **Save draft** > **Publish**, and confirm the flow is **Ready**.

Both the success and failure response paths are synchronous and must complete within **100 seconds**.

### Task 4.3 - Add and reference the agent tool

1. In the agent, add the flow as a tool.
2. Set:

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. Select **Save**.
4. Update instructions and insert the real tool reference with `/`:

   ```text
   Use /Notify FATP Operations after a complete report when the user requests
   notification or Priority is Urgent. Ask for confirmation. Do not infer a
   destination and do not claim success until the flow responds.
   ```

5. Select **Save**, then start a fresh session.

Test:

```text
Report a safety/ESD event at TW-S3-L3-PWR, SKU TT-PWR-48V-DC, details: an ESD workstation alarm remained active during a fictional training run. Notify operations.
```

Confirm the Activity map contains the flow and the exact approved training channel receives only fictional content.

## Exercise 5 - Workflow 2: Write the OneDrive Excel tracker

### Task 5.1 - Upload and inspect the tracker

1. Upload [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) to your OneDrive.
2. Open it and confirm:
   - worksheet: `LineIncidents`
   - table: `LineIncidentsTable`
   - columns: `ReportID`, `CreatedAt`, `PlantLineCode`, `IncidentType`, `SKUNumber`, `Priority`, `IncidentDetails`, `OwnerEmail`, `Status`
3. Close the workbook.

### Task 5.2 - Create Write Line Incident

1. Create another **Agent flow**.
2. Confirm the `When an agent calls the flow` and `Respond to the agent` actions.
3. Add typed inputs:

| Input | Type |
|---|---|
| `ReportID` | Text |
| `PlantLineCode` | Text |
| `IncidentType` | Text |
| `SKUNumber` | Text |
| `Priority` | Text |
| `IncidentDetails` | Text |
| `UserConfirmed` | Boolean |
| `AffectedUnits` | Number |

4. Name the flow `Write Line Incident`.
5. Select **Save draft**.

### Task 5.3 - Implement Yes and No branches

1. Before the Excel action, initialize `TrackerResult` and `Validation` as **String** variables with empty values.
2. Add a condition: `UserConfirmed is equal to true`.
3. In the **No** branch:
   - set `TrackerResult` to `The report was not written because the user did not confirm.`
   - set `Validation` to `No row was added.`
   - do not add an Excel action.
4. In the **Yes** branch, add **Excel Online (Business)** > **Add a row into a table**.
5. Select **OneDrive for Business**, the exact training workbook, and `LineIncidentsTable`.
6. Map only the six workbook fields:

   | Column | Source |
   |---|---|
   | ReportID | Trigger `ReportID` |
   | PlantLineCode | Trigger `PlantLineCode` |
   | IncidentType | Trigger `IncidentType`, converted with `string(...)` if the source is an option |
   | SKUNumber | Trigger `SKUNumber` |
   | Priority | Trigger `Priority` |
   | IncidentDetails | Trigger `IncidentDetails` |

   `UserConfirmed` controls the branch and `AffectedUnits` is evidence/input only; neither has a workbook column and must not be mapped into the table.
7. Set generated columns:

| Column | Value |
|---|---|
| CreatedAt | `utcNow()` |
| OwnerEmail | Approved training value such as `factory-ops@example.invalid` |
| Status | `Open` |

8. After the Excel action succeeds:
   - set `TrackerResult` to `The confirmed report was added to LineIncidentsTable.`
   - set `Validation` to `One row was added.`
9. After the branches converge, configure **Respond to the agent** with Text outputs:
   - `TrackerResult` = variable `TrackerResult`
   - `Validation` = variable `Validation`
10. Set the response action's **Asynchronous response** to **Off** and require completion within **100 seconds**.
11. Add a parallel failure response after the Excel action, configured to run after the action has failed or timed out:

   ```text
   The tracker write failed. No row was confirmed.
   ```

   Configure both outputs on this failure response:
   - `TrackerResult` = `The tracker write failed.`
   - `Validation` = `No row was confirmed.`

12. Select **Save draft** > **Publish**.

Both branches must return a truthful synchronous response. The No branch must never imply that Excel was changed.

### Task 5.4 - Prepare topic values before binding

In `Report a line incident`, after the summary:

1. Add Boolean question:

   ```text
   Add this fictional report to the training Line Incidents Tracker?
   ```

   Save as `UserConfirmed`.

2. Add Number question:

   ```text
   How many units might be affected? Enter 0 if unknown.
   ```

   Save as `AffectedUnits`.

3. Select **Save** so the variables exist before tool registration.

### Task 5.5 - Bind and call the topic-only tool

1. Add `Write Line Incident` as a tool.
2. Configure:

| Setting | Value |
|---|---|
| When this tool may be used | Only when referenced by topics or agents |
| Ask the end user before running | No; the topic already asks explicit Yes/No |
| Fill using | Custom value for every input |

3. Select **Save**.
4. Reopen the topic and add **Add a tool** > `Write Line Incident` below the two questions.
5. Bind:

| Tool input | Topic source |
|---|---|
| ReportID | `Topic.ReportID` |
| PlantLineCode | `Topic.PlantLineCode` |
| IncidentType | `Text(Topic.IncidentType)` |
| SKUNumber | `Topic.SKUNumber` |
| Priority | `Topic.Priority` |
| IncidentDetails | `Topic.IncidentDetails` |
| UserConfirmed | `Topic.UserConfirmed` |
| AffectedUnits | `Topic.AffectedUnits` |

6. If an option value is not accepted as Text, convert:

   ```powerfx
   Text(Topic.IncidentType)
   ```

7. Save outputs as `Topic.TrackerResult` and `Topic.TrackerValidation`.
8. Add:

   ```text
   {Topic.TrackerResult}
   {Topic.TrackerValidation}
   ```

9. Select **Save**.

Start a fresh session and run once with **Yes**. Confirm exactly one row. Run again with **No** and confirm no row.

## Exercise 6 - Validate and compare

Use a fresh session for each test.

| Test | Expected |
|---|---|
| Yield drop | Priority `Urgent`; notification flow may run after confirmation |
| Safety/ESD event | Priority `Urgent` |
| AOI false reject | Priority `Standard` |
| Material shortage | Priority `Standard` |
| Tracker confirmation No | No Excel row; No-branch output |
| Tracker confirmation Yes | Exactly one complete row |
| Knowledge-only question | No flow runs; answer cites company knowledge |
| Connector unavailable | Summary remains in chat and integration is **not run** |

Keep **Track between topics** on for the topic-to-flow route and inspect the Activity map for the generative tool route.

## Expected outcomes

| Check | Done |
|---|---|
| Four required fields are collected exactly | [ ] |
| `MFG-` formula and Urgent/Standard rules are correct | [ ] |
| Direct Outlook and reusable workflow are compared | [ ] |
| `Notify FATP Operations` is an agent tool with synchronous response | [ ] |
| `Write Line Incident` is topic-invoked with Custom values | [ ] |
| Text, Number, and Boolean values arrive with the correct types | [ ] |
| Yes writes one row; No writes no row | [ ] |
| No blocked action is falsely reported as successful | [ ] |

## Fallback and cleanup

If Outlook or Teams is blocked, keep the completed summary in chat and record notification as **not run**. If Excel is blocked, run the confirmation questions and retain the truthful summary, but do not claim a tracker write. If Agent flows are blocked, compare the intended contracts in the lab notes only.

Delete only the two test workflows, tool references, uploaded workbook, and agent that you created. Use exact names/IDs shown in the training environment; never delete shared or production resources.
