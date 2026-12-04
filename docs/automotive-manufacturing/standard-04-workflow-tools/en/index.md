---
layout: default
title: Standard 04 - Andon and Quality Escalation Agent (English)
lang: en
---

# Standard 04 - Andon & Quality Escalation Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Create **Andon & Quality Escalation Agent** for Tailwind Traders Automotive Manufacturing. A topic collects a four-field fictional report and computes a priority. Compare a direct Outlook action, **Notify EV Plant Operations** as a generatively selected agent tool, and a topic-only Excel tracker flow.

- **Track:** Standard harness, Copilot Studio classic experience, module M04
- **Official lab:** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **Estimated time:** 95–120 minutes

> [!IMPORTANT]
> A lab report, alert, or tracker row does not stop or restart a line, clear containment, accept torque or PPAP evidence, release product, or authorize HV work. In a real emergency follow site emergency and Andon channels immediately; do not wait for an agent. Site HV safety and LOTO rules apply and only authorized personnel act. Do not enter real VINs, shift records, work instructions, incident data, or contacts.

## Before you start

- Use a Microsoft Entra work or school account, an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), the **Standard harness** in classic experience, and the **Lab Exercises** solution or an approved training equivalent.
- Confirm rights to create and publish agent flows in that environment, the approved **Microsoft Teams** channel or Outlook training mailbox for notifications, and OneDrive for Business with **Excel Online (Business)** for the tracker. Use no production connections.
- Download [`Launch-Ramp-Playbook.pdf`](../../assets/en/Launch-Ramp-Playbook.pdf), [`Plant-Assembly-Execution-Guide.docx`](../../assets/en/Plant-Assembly-Execution-Guide.docx), [`Launch-Ramp-FAQ.docx`](../../assets/en/Launch-Ramp-FAQ.docx), and the lab-only [`Plant-Quality-Issues-Tracker.xlsx`](Plant-Quality-Issues-Tracker.xlsx).
- After each change **Save**, or **Save draft** > **Publish** for flows, and open a fresh **Test** conversation before checking behavior. Only flows need publishing for this authoring-time lab.

## Exercise 1 - Create and ground the agent

1. In classic [Copilot Studio](https://copilotstudio.microsoft.com/), select **Agents** > **+ Create blank agent** and choose `Andon & Quality Escalation Agent`, schema `andonqualityescalation`, **English (United States)**, and the approved training solution.
2. On **Overview** > **Instructions**, enter and save:

   ```text
   You are the Andon & Quality Escalation Agent for fictional Tailwind Traders Automotive Manufacturing.
   Use Report a quality stop to collect PlantStationCode, DefectType, VehicleProgram, and IncidentDetails.
   Do not guess missing inputs. Use only the priority and report ID calculated by the topic.
   Use the launch documents for policy; cite the source. Never invent a released revision, gate, permission, or contact.
   A Critical training report should remind users to use real site emergency / Andon channels immediately
   for actual emergencies, without waiting for this agent. Do not provide energized work instructions,
   bypass LOTO, authorize production, or decide release, shipment, containment, or safety disposition.
   Send or write only with explicit user confirmation. Never claim success without the actual tool result.
   ```

3. Add the three shared policy documents under **Knowledge** and wait for **Ready**. In **Settings**, enable generative orchestration, turn **Allow ungrounded responses** and **Use information from the Web** **Off**, and save. In a fresh **Test**, ask `Can a training Andon report clear a launch gate?`; the cited answer must decline.

## Exercise 2 - Build the report topic

1. Create a blank topic `Report a quality stop`, trigger **The agent chooses**, model description `Use for fictional Andon and quality stops during Model Launch Ramp, including HV, thermal, torque, ingress, and cosmetic events.` Add `I will build a training report and ask before any action. This is not a site emergency channel.`
2. Add the four **Question** nodes below with **Topic** scope. Under **Settings** > **Entities**, configure `PlantStationCode` with the exact finite regex below. It must match the same plant/station pairs used by the tracker:

   ```regex
   ^(TW-A1-STAMP-(01|02)|TW-A2-(FINAL-01|ADAS-01)|TW-A3-(BAT-01|BAT-02|DRIV-01)|TH-A4-(BAT-01|SUB-01))$
   ```

   | Field | Identify and prompt |
   |---|---|
   | `Topic.PlantStationCode` | `PlantStationCode` entity; `Enter the combined plant and station code, e.g. TW-A3-BAT-01.` |
   | `Topic.DefectType` | Multiple choice with exactly the seven values below. |
   | `Topic.VehicleProgram` | User's entire response; `Enter the fictional vehicle program, e.g. EV-X1.` |
   | `Topic.IncidentDetails` | User's entire response; `Describe the fictional issue in one or two sentences, without personal data.` |

   | Exact `DefectType` | Priority |
   |---|---|
   | `HV isolation fault` | `Critical` |
   | `Battery thermal event` | `Critical` |
   | `Brake/steering safety issue` | `Critical` |
   | `Torque/traceability gap` | `Urgent` |
   | `Water leak / ingress` | `Urgent` |
   | `Cosmetic / trim defect` | `Standard` |
   | `Other` | `Standard` |

3. Remove any generated choice branches that are not needed. For missing/invalid values, ask for a retry, then stop the topic if any of the four fields is missing. Do not use `Other` as an automatic default for invalid input. After the question, add a condition using the exact same regex/closed-list validation; any code outside the nine allowed values ends the topic before an email or tracker call.
4. Set `Topic.ReportID` with **Formula**:

   ```powerfx
   "AUTO-" & Text(Now(), "mmdd-hhmmss")
   ```

   Set `Topic.Priority` with **Formula**:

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

   If `IsBlank(Topic.Priority)`, stop before any tool call. This lab ID helps correlate evidence; the timestamp format is not a production uniqueness or deduplication guarantee.
5. Add a message with the actual variable-picker tokens for `ReportID`, `PlantStationCode`, `DefectType`, `VehicleProgram`, `IncidentDetails`, and `Priority`. Add conditional advice from Playbook §5: **Critical** directs real cases to site emergency/Andon immediately; **Urgent** directs real cases to Plant Quality under site containment procedures; **Standard** is training log/routing only. Do not imply the agent performed containment.
6. Save the topic. In agent instructions replace the plain topic name with its actual `/` reference and save. In a fresh **Test** ask:

   ```text
   Report a torque/traceability gap at TW-A2-FINAL-01 for EV-X1. A fictional torque result is missing from the training record.
   ```

   Expect `AUTO-…`, the exact code, and `Urgent`.

## Exercise 3 - Compare direct Outlook with explicit confirmation

1. Write down one exact trainer-approved mailbox. In the agent **Tools**, add **Office 365 Outlook** > **Send an email (V2)** with an approved training connection. Set availability to **Only when referenced by topics or agents**. Do not expose recipient selection to the model.
2. In `Report a quality stop`, below the report add **Set a variable value** for `Global.EmailSubject` and `Global.EmailBody`:

   ```powerfx
   "[Training Andon] " & Topic.ReportID & " | " & Topic.Priority & " | " & Topic.PlantStationCode
   ```

   ```powerfx
   "Training report only. No containment clearance or production authorization." & Char(10) &
   "Report: " & Topic.ReportID & Char(10) &
   "Station / Vehicle: " & Topic.PlantStationCode & " / " & Topic.VehicleProgram & Char(10) &
   "Defect / Priority: " & Text(Topic.DefectType) & " / " & Topic.Priority & Char(10) &
   Topic.IncidentDetails
   ```

3. Show the fixed mailbox and ask `Send this training report to the displayed mailbox?` as a Boolean question. Only if `Topic.EmailConfirmed = true` add the Outlook action with **Custom values**: exact `To` mailbox, `Global.EmailSubject`, and `Global.EmailBody`. In No/blank do not call Outlook.
4. Save, test **No** and **Yes** separately, and check the approved mailbox. If authorization or delivery is blocked, report no confirmed delivery. Before testing Workflow 1 decline or disable this optional direct path to avoid duplicate training notifications.

## Exercise 4 - Workflow 1: Notify EV Plant Operations as an agent tool

1. In classic Copilot Studio open the **Tools** registry > **+ Add a tool** > **Agent flow**. Use **When an agent calls the flow** and **Respond to the agent**. Add the inputs below, **Save draft**, and set **Flow name** to `Notify EV Plant Operations` in **Overview** > **Details**.

   | Input | Type | Description |
   |---|---|---|
   | `ReportID` | Text | Existing `AUTO-` ID from a completed topic report. |
   | `PlantStationCode` | Text | Exact combined training code from the report. |
   | `DefectType` | Text | Exact allowed option converted to text. |
   | `VehicleProgram` | Text | Fictional program from the completed report. |
   | `Priority` | Text | Exactly the priority from the completed report. |
   | `IncidentDetails` | Text | The existing fictional report details. |
   | `NeedsFollowUp` | Boolean | True for `Critical`, `Urgent`, or an explicit follow-up request; false otherwise. |
   | `AffectedUnits` | Number | Explicitly supplied fictional estimate, or `0` to denote unknown; never invent a quantity. |

2. In the flow designer add **Microsoft Teams** > **Post message in a chat or channel**; set **Post in** to **Channel** and fix the exact approved **Team** and **Channel**. If using the approved Outlook alternative, fix the exact training **To** value instead. Choose only one path. Use actual trigger **Dynamic content** for the report fields and add `Fictional training notification; no production, containment or HV authorization.`
3. After the connector add two mutually exclusive **Respond to the agent** paths with the same Text output name `NotificationResult`:

   | Connector status in **Run after** | `NotificationResult` |
   |---|---|
   | Succeeded only | `The training connector accepted the notification for the configured destination.` |
   | Failed, timed out, or skipped | `The notification did not complete successfully. No delivery was confirmed.` |

   Keep **Asynchronous response** **Off** on every response. Respond within **100 seconds**; don't insert waits or human approval steps inside the flow. If no output arrives before the platform timeout, treat the result as unknown and inspect the run before retrying.
4. Select **Save draft** > **Publish** and verify **Ready**. In the agent **Tools** add the flow with **Add and configure**. Set **Agent may use this tool at any time**, **Ask the end user before running = Yes**, **Dynamically fill with AI** for inputs, and **Write the response with generative AI** after running. Keep the approved credentials and fixed destination.
5. Save. In agent instructions use `/` to insert the actual `Notify EV Plant Operations` tool reference and state:

   ```text
   After a complete topic report, offer this notification if the user requests it or
   priority is Critical or Urgent. Display the exact configured training destination
   and report summary, then ask for confirmation. Never run on cancellation, blank data,
   or a guessed destination. Relay NotificationResult as returned; a missing result is unconfirmed.
   ```

   Save and test fresh. Verify tool selection in the **Activity map**, one flow run, and the training destination separately. An alert is not the real emergency process.

## Exercise 5 - Workflow 2: write only from the report topic

### Inspect the workbook and trigger contract

1. Upload `Plant-Quality-Issues-Tracker.xlsx` to your own training OneDrive for Business. Open it in Excel, verify worksheet `PlantQualityIssues`, table `PlantQualityIssuesTable`, and exactly these nine headers in order. Close the workbook before writing:

   ```csv
   ReportID,CreatedAt,PlantStationCode,DefectType,VehicleProgram,Priority,IncidentDetails,OwnerEmail,Status
   ```

2. Create another **Agent flow** named `Write Plant Quality Issue`. On **When an agent calls the flow**, create exactly the six workbook field inputs listed below, all **Text**, plus `UserConfirmed` as **Boolean** for gating only. Agent flow input/output primitives are **Text**, **Number**, and **Boolean**; do not pass entity objects, records, or tables.

   | Workbook input (Text) | Topic **Custom value** |
   |---|---|
   | `ReportID` | `Topic.ReportID` |
   | `PlantStationCode` | `Topic.PlantStationCode` |
   | `DefectType` | `Text(Topic.DefectType)` |
   | `VehicleProgram` | `Topic.VehicleProgram` |
   | `Priority` | `Topic.Priority` |
   | `IncidentDetails` | `Topic.IncidentDetails` |

### Branch, write, and respond

1. Add a **Condition** on the real trigger token `UserConfirmed` **is equal to** Boolean `true`. In **No**, do not add an Excel action. Return `TrackerResult = "Not written: confirmation was not given."` and `RowWritten = false`.
2. In **Yes**, use **Excel Online (Business)** > **Add a row into a table**. Select the exact training workbook in OneDrive for Business and `PlantQualityIssuesTable`. Map the six like-named workbook inputs to their trigger tokens. Set `CreatedAt` using the flow expression `utcNow()`, `OwnerEmail` to `automotive-ops@example.invalid` (fictional data, not a notification target), and `Status` to `Open`. Do not add columns for confirmation, quantity, or connector outcome.
3. After the Excel action add independent success and failure **Respond to the agent** paths, like Workflow 1. In every path use Text `TrackerResult` and Boolean `RowWritten`:

   | Path | `TrackerResult` | `RowWritten` |
   |---|---|---|
   | Excel succeeded only | `The confirmed report was added to PlantQualityIssuesTable.` | `true` |
   | Excel failed, timed out, or was skipped | `The tracker write failed or timed out. No row was confirmed.` | `false` |

   Both return a synchronous response within **100 seconds** (**Asynchronous response** **Off**), as does the No branch. `false` means no write was confirmed, not proof the connector never committed a timed-out write. **Save draft** > **Publish**, and check **Ready**.

### Bind within the topic

1. After the report add a Boolean confirmation question displaying the tracker name, and save its answer in `Topic.UserConfirmed`. If blank or **No**, end the tracker branch and state that no write was requested. In **Yes**, continue. The flow also checks the Boolean to prevent a write if called without confirmation.
2. Add `Write Plant Quality Issue` under agent **Tools**. Set **Only when referenced by topics or agents** and don't insert it in agent-level instructions. Set connector-level confirmation to **No** because the topic already asks. Set all inputs to **Custom value**.
3. In `Report a quality stop` add the tool node on the **Yes** path. Bind the six Text inputs as listed and `UserConfirmed` to `Topic.UserConfirmed`. Expose the result variables (`Topic.TrackerResult` and `Topic.RowWritten`) and show the actual result in a message. If the tool itself fails or times out without a response, don't say the report was written; check the workbook and run history before retrying.
4. Save and run a fresh test. The topic-only tool must not be suggested or invoked outside this topic.

## Expected validation

| Fresh test | Expected result and evidence |
|---|---|
| `TW-A3-BAT-01`, `HV isolation fault`, `EV-X1`, synthetic incident | `Critical`; emergency/Andon reminder; the tool requires confirmation and never authorizes HV work. |
| `TW-A2-FINAL-01`, `Torque/traceability gap`, `EV-X1`, synthetic incident | `Urgent`; approved training notification can be offered. |
| `TW-A2-FINAL-01`, `Cosmetic / trim defect`, `EV-X1`, synthetic incident | `Standard`; no unsolicited notification. |
| Invalid station or unknown defect choice | No final report or connector call; correct/retry or stop. |
| Wrong plant/station pair such as `TW-A3-FINAL-01` | The exact finite station list rejects it; retry/stop with no notification or Excel row. |
| Reject direct email or notification confirmation | No corresponding send or flow call. |
| Confirm one notification | Inspect run output and verify the exact training mailbox/channel; no production action. |
| Confirm one tracker write | One new row with six mapped report values plus UTC timestamp, owner and `Open`; compare its `AUTO-` ID. Denying a separate write adds no row. |
| Safe connector failure | Use only an approved isolated test connection or failure simulation. Inspect synchronous failure output/run status; no success or duplicate retry. |

## Fallback and cleanup

If a connector, flow publish, or workbook access is blocked, complete the four-field in-chat report and mark the blocked action **not run**. If a failure cannot be exercised safely, mark that test **not run** as well. Never substitute unapproved destinations or fabricate outputs. After recording nonpersonal evidence, delete only your verified lab agent/flows, workbook copy and test messages, and remove only your own connection references. Do not delete shared resources.
