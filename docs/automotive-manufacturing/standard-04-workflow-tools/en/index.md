---
layout: default
title: Standard 04 - EV Launch Operations Agent Workflows (English)
lang: en
---

# Standard 04 - EV Launch Operations Agent — Quality reporting and workflows (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Continue the same **`EV Launch Operations Agent`** with a `Report a quality stop` topic. Compare a direct Outlook action with **Notify EV Plant Operations**, then write a confirmed record into a 1,500-row OneDrive Excel table. Both flows must independently reject missing required fields or invalid station/defect codes before their connectors run.

- **Track:** Standard harness, Copilot Studio classic experience, module M04
- **Official lab:** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **Agent name / schema:** `EV Launch Operations Agent` / `evlaunchops`
- **Estimated time:** 95–120 minutes

## Before you start

- Sign in and perform every agent, Teams, Outlook, flow, and Excel action with your assigned learner account.
- Use the approved Power Platform environment, OneDrive for Business, Microsoft Teams destination, and `automotive-ops@tailwindtraders.com` only when that exact mailbox is available.
- Confirm rights to create/publish agent flows and use **Office 365 Outlook**, **Microsoft Teams**, and **Excel Online (Business)**.
- Download [`Plant-Quality-Issues-Tracker.xlsx`](Plant-Quality-Issues-Tracker.xlsx).

### Continue from Lab 03 checklist

- [ ] The main agent is `EV Launch Operations Agent` / `evlaunchops`; Teams publication succeeds with Microsoft authentication.
- [ ] The HR PDF, three operating documents, AIAG source, and `EV Program Parts Catalog` are available.
- [ ] The Dataverse table has 1,500 rows and its last control key is `EV-1500`.
- [ ] Lab 02's exact 60-station `PlantStationCode` entity is available; do not redefine it.
- [ ] `Employee Plant Context` and `Leave pre-check` still work.

### Five-step catch-up fallback

If you joined after Lab 03, complete no more than these five baseline steps:

1. Open the exact existing agent; if none exists, create `EV Launch Operations Agent` with schema `evlaunchops` and **Authenticate with Microsoft**.
2. Add AIAG, the HR guide, the three operating documents, and the 1,500-row `EV Program Parts Catalog`.
3. Recreate the Lab 02 `PlantCode` / 60-station `PlantStationCode` / `LeaveType` entities.
4. Restore `Employee Plant Context` and a working `Leave pre-check`, then run one HR regression.
5. Save and publish the baseline to Test/Teams; then continue without creating another agent.

## Exercise 1 - Extend the main agent

1. Open `EV Launch Operations Agent` from the same environment. Do not create a separate quality-reporting agent.
2. Append this section to **Instructions**:

   ```text
   # Quality-stop reporting
   - Use /Report a quality stop to collect a complete report and calculate its ReportID and Priority.
   - Keep the report station, inputs, email subject/body, confirmation, and connector results in Topic scope for that report run.
   - Reuse the exact Lab 02 PlantStationCode entity; never accept a broader plant/station pattern.
   - Send or write only after the user confirms the exact action and sees the destination or workbook name.
   - Use the returned connector result. Never claim a send or row write that the tool did not confirm.
   - If a connector times out, report the result as unconfirmed; check the run and ReportID before any retry.
   ```

3. Insert the actual `/Report a quality stop` reference after Exercise 2 creates the topic. Select **Save**.
4. Confirm **Generative orchestration = On**, **Allow ungrounded responses = Off**, and **Use information from the Web = Off**.

## Exercise 2 - Build `Report a quality stop`

1. Create a blank topic named `Report a quality stop`. Trigger **The agent chooses** with:

   ```text
   Use when the user explicitly wants to report, log, or route an EV plant quality stop.
   ```

2. Add a message:

   ```text
   I will collect the report, show the calculated priority, and ask before any email, notification, or tracker write.
   ```

3. Reuse the Lab 02 `PlantStationCode` entity:

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

4. Add questions and save the answers in **Topic** scope. Do not use `Global.PlantStationCode` from HR context for this report:

   | Variable | Prompt / type |
   |---|---|
   | `Topic.PlantStationCode` | `Enter the combined station code, e.g. TW-A3-BAT-01.` Identified by exact `PlantStationCode`. |
   | `Topic.DefectType` | Multiple choice using the seven exact values below. |
   | `Topic.VehicleProgram` | User's entire response, e.g. `EV-X1`. |
   | `Topic.IncidentDetails` | User's entire response, 1–2 operational sentences. |
   | `Topic.AffectedUnits` | Number; require an explicit value or `0` for unknown. |
   | `Topic.FollowUpRequested` | Boolean; `Do you want follow-up by EV Plant Operations?` |

   | Exact `DefectType` | Priority |
   |---|---|
   | `HV isolation fault` | `Critical` |
   | `Battery thermal event` | `Critical` |
   | `Brake/steering safety issue` | `Critical` |
   | `Torque/traceability gap` | `Urgent` |
   | `Water leak / ingress` | `Urgent` |
   | `Cosmetic / trim defect` | `Standard` |
   | `Other` | `Standard` |

5. If a field is invalid or missing, ask at most twice and then end the current topic. Do not default an invalid defect to `Other`.
6. Set `Topic.ReportID`:

   ```powerfx
   "AUTO-" & Text(Now(), "mmdd-hhmmss")
   ```

7. Set `Topic.Priority`:

   ```powerfx
   Switch(
       Text(Topic.DefectType),
       "HV isolation fault", "Critical",
       "Battery thermal event", "Critical",
       "Brake/steering safety issue", "Critical",
       "Torque/traceability gap", "Urgent",
       "Water leak / ingress", "Urgent",
       "Cosmetic / trim defect", "Standard",
       "Other", "Standard",
       Blank()
   )
   ```

8. Set `Topic.NeedsFollowUp` to:

   ```powerfx
   Topic.FollowUpRequested || Topic.Priority = "Critical" || Topic.Priority = "Urgent"
   ```

9. Stop if `Topic.ReportID`, `Topic.Priority`, or the entity result is blank. Show a summary with the six report values and the computed priority. Add the policy handoff:
   - **Critical:** use the site emergency / Andon process immediately.
   - **Urgent:** route through Plant Quality under the containment process.
   - **Standard:** record or route by the stated process.

10. Start a fresh **Test** and run:

   ```text
   Report a torque/traceability gap at TW-A2-FINAL-01 for EV-X1. One torque result is absent from the current handoff record. AffectedUnits is 3.
   ```

   Expect an `AUTO-…` ID, the exact station, and `Urgent`.

## Exercise 3 - Compare direct Outlook with explicit confirmation

1. In agent **Tools**, add **Office 365 Outlook** > **Send an email (V2)**. Set availability to **Only when referenced by topics or agents**.
2. Below the report summary, calculate separate Topic variables:

   `Topic.EmailSubject`:

   ```powerfx
   "[EV Quality Report] " & Topic.ReportID & " | " & Topic.Priority & " | " & Topic.PlantStationCode
   ```

   `Topic.EmailBody`:

   ```powerfx
   "Report: " & Topic.ReportID & Char(10) &
   "Station / Vehicle: " & Topic.PlantStationCode & " / " & Topic.VehicleProgram & Char(10) &
   "Defect / Priority: " & Text(Topic.DefectType) & " / " & Topic.Priority & Char(10) &
   "Affected units: " & Text(Topic.AffectedUnits) & Char(10) &
   Topic.IncidentDetails & Char(10) &
   "Open the operating process for containment or disposition."
   ```

3. Display the exact fixed recipient `automotive-ops@tailwindtraders.com` and ask `Send this quality report by Outlook?` Save the Boolean as `Topic.EmailConfirmed`.
4. On **Yes** only, bind:
   - `To` = exact custom value `automotive-ops@tailwindtraders.com`
   - `Subject` = `Topic.EmailSubject`
   - `Body` = `Topic.EmailBody`

   On **No** or blank, do not call Outlook.

5. Test **No** and **Yes** in separate fresh sessions. Confirm delivery from the connector result plus the mailbox. Before testing the notification flow, decline or disable this branch to avoid duplicate notifications.

## Exercise 4 - Create a flow-side allow-list

Both agent flows must validate inputs before a send or workbook connector. Do this independently in each flow; a topic condition by itself does not protect a direct tool call.

1. Add an **Initialize variable** action named `AllowedStationCodes`, type **Array**, immediately after each trigger.
2. Set its value to this exact 60-item JSON array:

   ```json
   [
     "TW-A1-STAMP-01", "TW-A1-STAMP-02", "TW-A1-STAMP-03", "TW-A1-STAMP-04", "TW-A1-STAMP-05",
     "TW-A1-STAMP-06", "TW-A1-STAMP-07", "TW-A1-STAMP-08", "TW-A1-STAMP-09", "TW-A1-STAMP-10",
     "TW-A1-STAMP-11", "TW-A1-STAMP-12", "TW-A1-STAMP-13", "TW-A1-STAMP-14", "TW-A1-STAMP-15",
     "TW-A2-FINAL-01", "TW-A2-FINAL-02", "TW-A2-FINAL-03", "TW-A2-FINAL-04", "TW-A2-FINAL-05",
     "TW-A2-FINAL-06", "TW-A2-FINAL-07", "TW-A2-FINAL-08", "TW-A2-ADAS-01", "TW-A2-ADAS-02",
     "TW-A2-ADAS-03", "TW-A2-ADAS-04", "TW-A2-ADAS-05", "TW-A2-ADAS-06", "TW-A2-ADAS-07",
     "TW-A3-BAT-01", "TW-A3-BAT-02", "TW-A3-BAT-03", "TW-A3-BAT-04", "TW-A3-BAT-05",
     "TW-A3-BAT-06", "TW-A3-BAT-07", "TW-A3-BAT-08", "TW-A3-DRIV-01", "TW-A3-DRIV-02",
     "TW-A3-DRIV-03", "TW-A3-DRIV-04", "TW-A3-DRIV-05", "TW-A3-DRIV-06", "TW-A3-DRIV-07",
     "TH-A4-BAT-01", "TH-A4-BAT-02", "TH-A4-BAT-03", "TH-A4-BAT-04", "TH-A4-BAT-05",
     "TH-A4-BAT-06", "TH-A4-BAT-07", "TH-A4-BAT-08", "TH-A4-SUB-01", "TH-A4-SUB-02",
     "TH-A4-SUB-03", "TH-A4-SUB-04", "TH-A4-SUB-05", "TH-A4-SUB-06", "TH-A4-SUB-07"
   ]
   ```

3. Add a **Condition** named `Required fields and codes valid` using a composed expression:

   ```powerautomate
   @and(
     not(empty(triggerBody()?['ReportID'])),
     startsWith(triggerBody()?['ReportID'], 'AUTO-'),
     contains(variables('AllowedStationCodes'), triggerBody()?['PlantStationCode']),
     contains(
       createArray(
         'HV isolation fault', 'Battery thermal event', 'Brake/steering safety issue',
         'Torque/traceability gap', 'Water leak / ingress', 'Cosmetic / trim defect', 'Other'
       ),
       triggerBody()?['DefectType']
     ),
     not(empty(triggerBody()?['VehicleProgram'])),
     not(empty(triggerBody()?['IncidentDetails'])),
     not(equals(triggerBody()?['AffectedUnits'], null)),
     greaterOrEquals(triggerBody()?['AffectedUnits'], 0),
     contains(createArray('Critical', 'Urgent', 'Standard'), triggerBody()?['Priority'])
   )
   ```

4. Add a second Condition to ensure the priority matches the defect:
   - Critical defects map to `Critical`.
   - Torque/water defects map to `Urgent`.
   - Cosmetic/Other map to `Standard`.
5. In **No** branches, return a rejection output and do not add a Teams, Outlook, or Excel connector. This is the direct-tool bypass guard.

## Exercise 5 - Build `Notify EV Plant Operations`

1. In agent **Tools**, choose **+ Add a tool** > **Agent flow**. Use **When an agent calls the flow** and **Respond to the agent**.
2. Name the flow `Notify EV Plant Operations` and add:

   | Input | Type | Topic binding |
   |---|---|---|
   | `ReportID` | Text | `Topic.ReportID` |
   | `PlantStationCode` | Text | `Topic.PlantStationCode` |
   | `DefectType` | Text | `Text(Topic.DefectType)` |
   | `VehicleProgram` | Text | `Topic.VehicleProgram` |
   | `Priority` | Text | `Topic.Priority` |
   | `IncidentDetails` | Text | `Topic.IncidentDetails` |
   | `NeedsFollowUp` | Boolean | `Topic.NeedsFollowUp` |
   | `AffectedUnits` | Number | `Topic.AffectedUnits` |
   | `UserConfirmed` | Boolean | `Topic.NotifyConfirmed` |

3. Add `AllowedStationCodes` and the two validation conditions from Exercise 4, immediately after the trigger.
4. Add another condition requiring `UserConfirmed = true`. If false, return `NotificationResult = "Not sent: confirmation was not given."`.
5. Only after the validation passes, add **Microsoft Teams** > **Post message in a chat or channel**. Fix the exact approved Team and Channel; do not allow AI-filled destinations.
6. Build the message from trigger fields. Do not add a specialist contact as the automatic destination.
7. Add success/failure response paths:

   | Connector state | `NotificationResult` |
   |---|---|
   | Succeeded | `The configured Teams channel accepted the notification.` |
   | Failed / timed out / skipped | `No notification was confirmed. Check the flow run before retrying.` |

8. Keep synchronous responses and **Asynchronous response = Off**. **Save draft** > **Publish**.
9. Add/configure the flow in the agent:
   - **Agent may use this tool at any time**
   - **Ask the end user before running = Yes**
   - Dynamic fill for inputs
10. In `Report a quality stop`, show the exact Team/Channel and summary, save `Topic.NotifyConfirmed`, and call this flow only on **Yes**. Store returned output in `Topic.NotifyResult` and display it.

The flow's required-field and code checks must still reject an invalid direct agent-tool call even if topic confirmation is bypassed.

## Exercise 6 - Upload and write the 1,500-row Excel tracker

1. Upload `Plant-Quality-Issues-Tracker.xlsx` to your approved OneDrive for Business.
2. Open it in Excel and verify:
   - worksheet: `PlantQualityIssues`
   - table: `PlantQualityIssuesTable`
   - starting row count: exactly **1,500 records**
   - headers in this order:

   ```csv
   ReportID,CreatedAt,PlantStationCode,DefectType,VehicleProgram,Priority,IncidentDetails,OwnerEmail,Status
   ```

3. Create agent flow `Write Plant Quality Issue` with the trigger inputs below. `UserConfirmed` is a Boolean gate.

   | Input | Type | Topic binding |
   |---|---|---|
   | `ReportID` | Text | `Topic.ReportID` |
   | `PlantStationCode` | Text | `Topic.PlantStationCode` |
   | `DefectType` | Text | `Text(Topic.DefectType)` |
   | `VehicleProgram` | Text | `Topic.VehicleProgram` |
   | `Priority` | Text | `Topic.Priority` |
   | `IncidentDetails` | Text | `Topic.IncidentDetails` |
   | `UserConfirmed` | Boolean | `Topic.UserConfirmed` |

4. Immediately after the trigger, add `AllowedStationCodes` and the required/allowed-code plus defect-to-priority validations from Exercise 4.
5. Add `UserConfirmed = true`. On **No**, return:
   - `TrackerResult = "Not written: confirmation was not given."`
   - `RowWritten = false`
6. On **Yes and validation passed**, add **Excel Online (Business)** > **Add a row into a table**. Select the exact OneDrive workbook and `PlantQualityIssuesTable`.
7. Map the six Text inputs, use `utcNow()` for `CreatedAt`, set `OwnerEmail` to `automotive-ops@tailwindtraders.com`, and set `Status` to `Open`.
8. Add synchronous responses:

   | Path | Output |
   |---|---|
   | Excel succeeded | `TrackerResult = "The confirmed report was added to PlantQualityIssuesTable."`, `RowWritten = true` |
   | Excel failed/timed out/skipped | `TrackerResult = "The tracker write was not confirmed. Check the run and ReportID before retrying."`, `RowWritten = false` |

9. **Save draft** > **Publish**. Add the flow to agent **Tools** as **Only when referenced by topics or agents** and bind all inputs to **Custom value** inside `Report a quality stop`.
10. Ask a separate tracker confirmation, storing it in `Topic.UserConfirmed`. The flow is topic-only, and the flow still validates confirmation, fields, station code, and priority.
11. Store outputs as `Topic.TrackerResult` and `Topic.RowWritten`, display them exactly, and never say a timed-out write succeeded.

After one successful write the table has 1,501 rows because the supplied file starts with 1,500 historical records. If a retry is considered, first search the workbook by the exact `ReportID`.

## Exercise 7 - Regression and state-isolation tests

Use fresh tests plus one same-conversation regression:

| Test | Expected |
|---|---|
| `TW-A3-BAT-01` + HV isolation fault | `Critical`; no tool runs before confirmation. |
| `TW-A2-FINAL-01` + Torque/traceability gap | `Urgent`; notify can be offered. |
| `TW-A2-FINAL-01` + Cosmetic / trim defect | `Standard`; no unsolicited notification. |
| `TW-A3-FINAL-01` | Rejected by the exact station entity; no connector. |
| Missing `VehicleProgram`, blank ReportID, or unknown defect | Flow rejection path; no Teams/Outlook/Excel connector call. |
| Direct `Notify EV Plant Operations` call with valid-looking but invalid station, missing `AffectedUnits`, or negative `AffectedUnits` | Flow rejection before Teams. |
| Direct `Write Plant Quality Issue` call with `UserConfirmed = true` and invalid station | Flow rejection before Excel. |
| Decline Outlook / Teams / tracker | No corresponding connector run. |
| Confirm one Teams notification | One flow run and one checked destination. |
| Confirm one tracker write | One row with the expected `AUTO-…` ID and exact values. |

### Cross-station state-isolation regression

In one conversation, submit:

1. a complete `TW-A3-BAT-01` torque report, then decline both external actions;
2. a second complete `TW-A2-FINAL-01` cosmetic report in the same conversation.

Verify the second report's `Topic.PlantStationCode`, subject/body, confirmation values, flow inputs, and Excel row use only `TW-A2-FINAL-01`. No first-station `Global.*` or prior email/body text may leak into the second run.

## Carry forward

Preserve `EV Launch Operations Agent`, both flows, the Dataverse table, the 60-station entity, and the OneDrive workbook. Do not delete any resource at the end of Lab 04. Lab 05 connects the two specialist agents to this same main agent and is the only lab with final cleanup.
