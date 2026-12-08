---
layout: default
title: Standard 04 - Add FATP Incident Tools and Workflows (English)
lang: en
---

# Standard 04 - Add FATP Incident Tools and Workflows (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md) · [Language chooser](../index.md)

## About this lab

Continue **FATP Operations Agent** with a structured `Report a line incident` topic. Reuse the exact `PlantLineCode` entity from Standard 02, compare a direct Outlook connector with a reusable Agent flow, and add confirmed rows to the 1,500-row Excel incident tracker.

- **Track:** Standard harness, classic experience, module M04
- **Official lab:** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **Estimated time:** 110–130 minutes
- **Level:** 200

You build:

1. **Report a line incident** — topic-owned intake with independent `Topic.*` values.
2. **Direct Office 365 Outlook** — an explicit, low-reuse comparison path.
3. **Notify FATP Operations** — an agent-selected flow with a validation Condition before the Teams connector.
4. **Write Line Incident** — a topic-only flow that adds a row to OneDrive Excel after confirmation.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Standard 01–03 complete | Keep `FATP Operations Agent`, schema `fatpops`, and all prior sources/topics/entities. |
| [ ] | Exact `PlantLineCode` entity | The same 20-value closed list from Standard 02; do not recreate it. |
| [ ] | [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) | `LineIncidentsTable` contains 1,500 existing rows |
| [ ] | OneDrive for Business | Required for the Excel Online connector |
| [ ] | Agent flow permissions | Required for the two synchronous flows |
| [ ] | Approved Outlook and Teams destinations | Select exact destinations you are permitted to use |

## Ownership and confirmation

The main agent owns:

- incident rules and intake;
- event recording in `LineIncidentsTable`;
- confirmed outbound notifications;
- truthful reporting of connector results.

Specialists are added in Standard 05 only for active-case checklists and escalation contacts. Never use a specialist address as an automatic destination for this lab's Outlook or Teams actions.

Every external write needs the user's explicit confirmation before the action runs.

## Incident contract

Collect:

| Field | Contract |
|---|---|
| `PlantLineCode` | Exact value from the 20-code `PlantLineCode` entity |
| `IncidentType` | One of the six values below |
| `SKUNumber` | Affected SKU, or `N/A` |
| `IncidentDetails` | One or two concise sentences |
| `Priority` | `Urgent` or `Standard` |
| `ReportID` | Deterministic prefix `MFG-` plus timestamp |

Allowed incident types:

- `Line stop`
- `AOI false reject`
- `Material shortage`
- `Yield drop`
- `Safety/ESD event`
- `Other`

Priority is `Urgent` only for `Yield drop` or `Safety/ESD event`; all other values are `Standard`.

## Exercise 1 - Update the main agent

Open **Overview** > **Instructions** and add:

```text
# Incident Intake
- Use /Report a line incident for FATP line incidents.
- Collect PlantLineCode, IncidentType, SKUNumber, and IncidentDetails.
- Use only the exact PlantLineCode entity values.
- Keep every report field in Topic scope so a second line report in the same
  conversation cannot reuse a previous report's line or details.

# Incident Actions
- Use /Notify FATP Operations only for a complete report when the user requests
  a notification, or when the priority is Urgent.
- Ask for explicit confirmation before any Outlook, Teams, or Excel action.
- Never bind a specialist contact address as an automatic action destination.
- Never claim a send or row write succeeded until the tool returns its actual result.
```

Insert the real topic and tool references with `/` after they exist.

## Exercise 2 - Build Report a line incident

### Task 2.1 - Create the topic

1. Open **Topics** > **+ Add a topic** > **From blank**.
2. Name it `Report a line incident`.
3. Set **Model description**:

   ```text
   Use when a FATP employee wants to report a line stop, AOI false reject,
   material shortage, yield drop, safety/ESD event, or other line incident.
   ```

4. Add:

   ```text
   I'll collect the incident fields, calculate priority, and ask before sending
   or writing anything.
   ```

### Task 2.2 - Collect typed Topic variables

Add these questions:

| Question | Identify | Topic variable |
|---|---|---|
| `What is the PlantLineCode?` | Existing `PlantLineCode` closed-list entity | `Topic.PlantLineCode` |
| `What type of incident is it?` | Multiple choice with six allowed values | `Topic.IncidentType` |
| `What SKU is affected? Enter N/A if none.` | User's entire response | `Topic.SKUNumber` |
| `Describe the incident in one or two sentences.` | User's entire response | `Topic.IncidentDetails` |

If the line does not match the entity, retry and then stop without creating a report. Do not turn this question into a free-text field.

All fields remain `Topic.*`; do not promote report data to `Global.*`.

### Task 2.3 - Calculate ReportID and priority

Add a Formula node:

```powerfx
"MFG-" & Text(Now(), "mmdd-hhmmss")
```

Save it as `Topic.ReportID`. Initialize `Topic.Priority` to `Standard`, then add:

```powerfx
Or(
    Text(Topic.IncidentType) = "Safety/ESD event",
    Text(Topic.IncidentType) = "Yield drop"
)
```

In the `true` branch set `Topic.Priority` to `Urgent`.

Add the summary:

```text
Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
PlantLineCode: {Topic.PlantLineCode}
Incident type: {Topic.IncidentType}
SKU: {Topic.SKUNumber}
Details: {Topic.IncidentDetails}
```

### Task 2.4 - Verify the intake path

Test:

```text
Report a yield drop at TW-C2-L2-NET for SKU EL-0007. Yield fell below the
approved run threshold in the latest measured lot.
```

Expected: `Topic.PlantLineCode = TW-C2-L2-NET`, `Topic.SKUNumber = EL-0007`, `Topic.Priority = Urgent`, and a `MFG-` report ID. Then test an invalid line such as `TW-C2-L9-TEST`; the entity must reject it.

## Exercise 3 - Compare a direct Outlook connector

### Task 3.1 - Add Outlook

1. Open **Tools** > **+ Add a tool** > **Office 365 Outlook** > **Send an email (V2)**.
2. Select an approved connection.
3. Set **When this tool may be used** to **Only when referenced by topics or agents**.
4. Save the tool.

### Task 3.2 - Prepare Topic-scoped email values

In the topic, add two Formula nodes and keep them as `Topic.*`:

```powerfx
"[FATP Incident] " & Topic.ReportID & " - " & Topic.Priority &
" - " & Topic.PlantLineCode
```

Save as `Topic.EmailSubject`.

```powerfx
"<p>A FATP line incident was reported.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>PlantLineCode:</b> " & Topic.PlantLineCode & "<br>" &
"<b>Incident type:</b> " & Text(Topic.IncidentType) & "<br>" &
"<b>SKU:</b> " & Topic.SKUNumber & "<br>" &
"<b>Details:</b> " & Topic.IncidentDetails & "</p>"
```

Save as `Topic.EmailBody`.

### Task 3.3 - Require confirmation

Add a Yes/No question:

```text
Send this report to fatp-operations@tailwindtraders.com by Outlook?
```

Save as `Topic.EmailConfirmed`. Only in the Yes branch, add **Send an email (V2)** and bind:

| Input | Value |
|---|---|
| To | `fatp-operations@tailwindtraders.com` |
| Subject | `Topic.EmailSubject` |
| Body | `Topic.EmailBody` |

In the No branch, send:

```text
No email was sent because the destination was not confirmed.
```

Test Yes and No separately. The No branch must show no Outlook call in the activity map. This direct connector is intentionally simple and is not the reusable notification design used next.

## Exercise 4 - Build Notify FATP Operations

### Task 4.1 - Create the flow contract

Open **Tools** > **+ Add a tool** > **Agent flow** and confirm:

```text
When an agent calls the flow
-> validation
-> approved Teams connector
-> Respond to the agent
```

Add trigger inputs:

| Input | Type |
|---|---|
| `ReportID` | Text |
| `PlantLineCode` | Text |
| `IncidentType` | Text |
| `SKUNumber` | Text |
| `Priority` | Text |
| `IncidentDetails` | Text |

Name the flow:

```text
Notify FATP Operations
```

### Task 4.2 - Validate required fields and codes before the connector

Add a **Condition** named `Validate incident contract` immediately after the trigger and before Teams.

The Condition must require:

- all six inputs are nonblank;
- `PlantLineCode` belongs to this exact 20-item allow list:

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

- `IncidentType` belongs to the six values from the contract;
- `Priority` is `Urgent` or `Standard`;
- `Priority = Urgent` if and only if the type is `Yield drop` or `Safety/ESD event`.

One practical implementation is to add **Compose** actions for `ValidPlantLineCodes`, `ValidIncidentTypes`, and `ValidPriorities`, then use `contains(...)` in the Condition together with `not(empty(...))`.

In the invalid branch, add **Respond to the agent**:

```text
The FATP Operations notification was rejected because a required field or code
was invalid. No Teams message was sent.
```

Use output name `NotificationResult`. Do not add a connector action to this branch.

### Task 4.3 - Add the Teams action and truthful responses

In the valid branch:

1. Add **Microsoft Teams** > **Post message in a chat or channel**.
2. Select the exact approved Team and channel.
3. Compose:

   ```text
   {ReportID} | {Priority} | {PlantLineCode}
   Incident: {IncidentType}
   SKU: {SKUNumber}
   Details: {IncidentDetails}
   ```

4. Replace placeholders with trigger dynamic content.
5. After success, **Respond to the agent** with `NotificationResult`:

   ```text
   The FATP Operations notification was sent to the configured Teams channel.
   ```

6. Add a parallel failure response configured to run if the Teams action fails, times out, or is skipped:

   ```text
   The FATP Operations notification did not complete. No successful delivery is claimed.
   ```

7. Set **Asynchronous response** to **Off** on every response path. Save draft and publish the flow.

### Task 4.4 - Expose it as an agent-selected tool

1. Add `Notify FATP Operations` to **FATP Operations Agent** as a tool.
2. Configure:

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. Insert `/Notify FATP Operations` into the Lab 4 instruction section.
4. Test:

   ```text
   Notify FATP Operations about a yield drop at TW-C2-L2-NET, SKU
   EL-0007. The measured yield is below the approved run threshold.
   ```

5. Confirm, in Activity, that the validation step runs before Teams and that a canceled confirmation produces no connector call.

## Exercise 5 - Build Write Line Incident for the Excel tracker

### Task 5.1 - Inspect and upload the 1,500-row tracker

1. Upload [`Line-Incidents-Tracker.xlsx`](Line-Incidents-Tracker.xlsx) to your OneDrive for Business.
2. Open it and confirm:
   - worksheet: `LineIncidents`
   - table: `LineIncidentsTable`
   - **1,500 data rows already in the table**
   - columns: `ReportID`, `CreatedAt`, `PlantLineCode`, `IncidentType`, `SKUNumber`, `Priority`, `IncidentDetails`, `OwnerEmail`, `Status`
3. Close the workbook after verification.

### Task 5.2 - Create the topic-only flow

Create a second **Agent flow** named:

```text
Write Line Incident
```

Add:

| Input | Type |
|---|---|
| `ReportID` | Text |
| `PlantLineCode` | Text |
| `IncidentType` | Text |
| `SKUNumber` | Text |
| `Priority` | Text |
| `IncidentDetails` | Text |
| `UserConfirmed` | Boolean |

Add a Condition before Excel:

```text
UserConfirmed is equal to true
```

In the No branch, return:

```text
The report was not written because the user did not confirm.
```

Do not invoke Excel in that branch.

In the Yes branch, add **Excel Online (Business)** > **Add a row into a table**, selecting:

```text
Location: OneDrive for Business
File: Line-Incidents-Tracker.xlsx
Table: LineIncidentsTable
```

Map:

| Excel column | Source |
|---|---|
| `ReportID` | `ReportID` |
| `CreatedAt` | `utcNow()` |
| `PlantLineCode` | `PlantLineCode` |
| `IncidentType` | `IncidentType` |
| `SKUNumber` | `SKUNumber` |
| `Priority` | `Priority` |
| `IncidentDetails` | `IncidentDetails` |
| `OwnerEmail` | `electronics-ops@tailwindtraders.com` |
| `Status` | `Open` |

`OwnerEmail` is the tracker ownership field and must match the workbook contract. Keep it separate from both the direct Outlook `To` value (`fatp-operations@tailwindtraders.com`) and the approved Team/channel selected in `Notify FATP Operations`; neither destination is the tracker owner.

After Excel succeeds, return `The confirmed incident was added to LineIncidentsTable.` Add a failure response that says `The tracker write failed; no row is confirmed.` Do not report success when Excel is blocked or times out. Keep **Asynchronous response** Off.

Save draft and publish.

### Task 5.3 - Call the flow only from the topic

1. Add `Write Line Incident` to the agent.
2. Set **When this tool may be used** to **Only when referenced by topics or agents**.
3. Set every flow input to **Custom value**.
4. Reopen `Report a line incident`.
5. After the summary, add:

   ```text
   Add this incident to LineIncidentsTable?
   ```

6. Save the response as `Topic.UserConfirmed`.
7. Add the tool below the question and bind:

| Flow input | Topic value |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `PlantLineCode` | `Topic.PlantLineCode` |
| `IncidentType` | `Text(Topic.IncidentType)` |
| `SKUNumber` | `Topic.SKUNumber` |
| `Priority` | `Topic.Priority` |
| `IncidentDetails` | `Topic.IncidentDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |

8. Save `TrackerResult` as `Topic.TrackerResult` and show:

   ```text
   {Topic.TrackerResult}
   ```

After a successful write, the workbook can take about 30 seconds to show the added row. If the UI or connector times out, search `LineIncidentsTable` for `Topic.ReportID` before retrying; never create a duplicate solely because the row has not refreshed.

## Exercise 6 - Regression and isolation tests

Use fresh sessions except for the cross-line case.

| Test | Expected |
|---|---|
| Yield drop at `TW-C2-L2-NET` with `EL-0007` | `Urgent`; valid notification requires confirmation |
| AOI false reject at `TW-C2-L2-NET` with `EL-0007` | `Standard`; direct Outlook No branch sends nothing |
| Safety/ESD event | `Urgent`; source/tool failures remain honest |
| Notify flow with invalid code | Flow rejects before Teams; no connector call |
| Tracker confirmation No | No Excel action and no row |
| Tracker confirmation Yes | One row added after the flow returns success, with `OwnerEmail = electronics-ops@tailwindtraders.com` |
| Knowledge-only question | No Outlook, Teams, or Excel tool runs |
| Connector blocked | The completed report remains in chat; no successful send/write is claimed |

Cross-line isolation in the same conversation:

1. Complete a report for `EL-0007` / `TW-C2-L2-NET`.
2. Invoke `Report a line incident` again without starting a new Test session.
3. Report an incident for `EL-0013` / `TW-S3-L3-PWR`.
4. Confirm the second summary and outbound payload contain only the second line, SKU, details, and priority.

With **Track between topics** on, inspect the topic-to-flow route and each connector call.

## Expected outcomes

| Check | Done |
|---|---|
| The exact Standard 02 `PlantLineCode` entity is reused | [ ] |
| Every incident field is held in `Topic.*` | [ ] |
| Direct Outlook requires explicit Yes and is compared with a flow | [ ] |
| Notify flow validates required fields, exact code, type, and priority before Teams | [ ] |
| Tracker already contains 1,500 rows and is preserved | [ ] |
| Confirmed Excel Yes adds one row; No adds none | [ ] |
| Cross-line reports do not reuse old values | [ ] |
| Agent, flows, tool references, and workbook are preserved for Standard 05 | [ ] |

Continue with [Standard 05](../../standard-05-multi-agent-a2a/en/index.md).
