---
layout: default
title: Copilot 03 - EV Launch Operations Assistant Containment Workflow (English)
lang: en
---

# Copilot 03 - EV Launch Operations Assistant — Containment alert workflow (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Extend the same **`EV Launch Operations Assistant`** with **`Send Launch Gate Containment Alert`**. The learner configures one exact trainer-approved destination, selects one delivery path, enforces an exact-match allowlist, requires explicit confirmation, and verifies `Sent`, `Rejected`, or `Failed`.

- **Official lab:** [Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Main agent:** `EV Launch Operations Assistant`
- **Workflow and tool name:** `Send Launch Gate Containment Alert`
- **Estimated time:** 65–85 minutes

## Before you start

- Perform every Copilot Studio, workflow, connection, Preview, Outlook, and Teams action with your assigned learner account.
- Use the same environment and **Lab Exercises** solution as Labs 01–02.
- Obtain **one exact trainer-approved destination**. Record its literal spelling, spaces, punctuation, and case as `ApprovedDestination`.
- Choose **one and only one** delivery path:
  - **Outlook mailbox:** record the full approved mailbox literal, then target that mailbox.
  - **Teams Team/Channel:** record one literal `Team / Channel` label, and separately identify the exact approved Team and Channel to select in the connector.
- Do not accept a destination from session memory, a specialist contact, or a similar-looking mailbox/channel. The workflow will check one literal and use one fixed connector target.
- `automotive-ops@tailwindtraders.com` may be used only as an optional sample when the trainer explicitly approves that mailbox; it is not the universal lab destination.
- Keep `vehicle-quality@tailwindtraders.com` and `hv-safety@tailwindtraders.com` as escalation contacts only. They are not the send target for this workflow.
- Confirm permission to create and publish workflows and to use the connector required by the one path you selected.

## Continue from Lab 02

- [ ] `EV Launch Operations Assistant` still contains the HR, ILO, policy, and three operating knowledge sources.
- [ ] The Dataverse table has exactly 1,500 rows and ends at `FIX-1500`.
- [ ] Exactly one inventory tool remains named `Get plant tooling inventory`.
- [ ] Two slices and the missing-code zero-call test pass.
- [ ] The `tooling-recommendation` Skill remains uploaded.

### Five-step catch-up

If needed, restore this baseline before building the workflow:

1. Reopen `EV Launch Operations Assistant`.
2. Add the HR/ILO sources and the four Lab 02 operating files.
3. Restore the 1,500-row Dataverse table and one `Get plant tooling inventory` tool.
4. Restore the `TW-A3-BAT-01` conversion instruction and exact packaged Skill.
5. Pass one HR query and one Dataverse-backed `FIX-0007` recommendation.

## Exercise 1 - Add cumulative alert instructions

Open **Build** > **Instructions** and append:

```text
# Launch gate containment alert
- Use Send Launch Gate Containment Alert only when the user explicitly requests a send.
- Require Destination, Subject, PlantStationCode, VehicleProgram, ContainmentSummary,
  NextCheckpoint, and UserConfirmed.
- When Destination is missing, ask the user for the exact destination recorded for Lab 03.
- Never infer, normalize, search for, or substitute a destination.
- Compare Destination with the single configured ApprovedDestination as an exact one-item match.
- Show the complete destination and message inputs to the user before a send.
- Ask one missing input at a time. With a missing input or UserConfirmed = false, do not run the workflow.
- Relay Status and Confirmation exactly as returned; a timed-out or failed run is not a confirmed send.
- Keep policy, inventory, HR, and active-case checklists with their existing owners.
```

After the workflow is connected, keep the exact plain-text tool name `Send Launch Gate Containment Alert` in **Instructions**. If the `/` picker is available, you may replace that text with the actual **`/Send Launch Gate Containment Alert`** reference; if it is unavailable, retain the exact plain-text name. Select **Save**.

## Exercise 2 - Build the one-destination allowlisted workflow

1. From the left navigation, select **Workflows** > **New workflow**. Select the **Start** trigger and set it to **When an agent calls the workflow**. Rename the workflow exactly:

   `Send Launch Gate Containment Alert`

2. Keep `Respond to the agent` on the canvas. Add the required trigger inputs:

   | Input | Type | Required description |
   |---|---|---|
   | `Destination` | Text | Exact literal requested by the user; never infer or repair it |
   | `Subject` | Text | Short launch-gate alert subject |
   | `PlantStationCode` | Text | One exact 60-station code |
   | `VehicleProgram` | Text | Vehicle program and build |
   | `ContainmentSummary` | Text | Current issue, status, and review request |
   | `NextCheckpoint` | Text | Date/time supplied by the user |
   | `UserConfirmed` | Boolean | True only after the user sees the final inputs |

3. Immediately after the trigger, add **Compose** actions:
   - `ApprovedDestination` = the one exact literal you recorded
   - `RequestedDestination` = trigger dynamic content `Destination`
4. Add a **Condition** named `Destination is exactly allowlisted`:

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   Compare the expression to Boolean `true`. This array contains one item. Case changes, leading/trailing spaces, extra text, a second recipient, and a specialist contact fail the check.
5. Add a second Condition named `Required fields and confirmation valid` with checks for:
   - every Text input is non-empty;
   - `PlantStationCode` matches the exact Automotive 60-station contract;
   - `UserConfirmed` equals Boolean `true`.

   Use:

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

6. In either `No` branch, add no delivery connector. Return:

   | Path | `Status` | `Confirmation` |
   |---|---|---|
   | destination not exactly allowed | `Rejected` | `Destination is not exactly approved. No alert was sent.` |
   | required field absent or confirmation false | `Rejected` | `A required value or explicit confirmation was missing. No alert was sent.` |

7. In the validated `Yes` path, add only the connector for the one route selected at the start:

   | Selected path | Fixed connector target | Message mapping |
   |---|---|---|
   | Outlook mailbox | **Office 365 Outlook** > **Send an email (V2)**; **To** = the exact recorded mailbox | Subject = `Subject`; body includes `PlantStationCode`, `VehicleProgram`, `ContainmentSummary`, and `NextCheckpoint` |
   | Teams Team/Channel | **Microsoft Teams** > **Post message in a chat or channel**; select the exact approved Team and Channel corresponding to the recorded `Team / Channel` literal | Message includes `Subject`, `PlantStationCode`, `VehicleProgram`, `ContainmentSummary`, and `NextCheckpoint` |

   Do not add both delivery actions. Never bind the connector target to the user's `Destination`; the dynamic literal is checked separately while the actual mailbox or Team/Channel stays fixed.
8. Add response outputs named exactly `Status` (Text) and `Confirmation` (Text):

   | Connector path | `Status` | `Confirmation` |
   |---|---|---|
   | selected connector succeeded | `Sent` | `The approved destination accepted the alert.` |
   | selected connector failed, timed out, or was skipped | `Failed` | `Delivery was not confirmed. Check the flow run before retrying.` |

9. Use sibling **Run after** branches for failure/timeout/skip. Keep **Asynchronous response** **Off**.
10. Select **Save** > **Publish** and confirm the workflow state is **Published**.

## Exercise 3 - Add the workflow as a confirmed tool

1. Return to `EV Launch Operations Assistant` > **Build** > **Tools** > **Add a tool** > **Workflows**.
2. Add the published `Send Launch Gate Containment Alert`.
3. Configure:
   - **Name:** `Send Launch Gate Containment Alert`
   - **Description:** `Sends a reviewed launch-gate alert to the single trainer-approved destination only after all required fields and explicit confirmation.`
   - inputs except `UserConfirmed`: **Fill with AI**, retaining descriptions
   - `UserConfirmed`: bound to the agent's confirmation state, never a default `true`
   - **Permissions:** **Ask for approval**
4. The main agent must show all inputs, including the exact `Destination` supplied by the user, before the tool confirmation.
5. Select **Save**. If the `/` picker is available, use it to insert the tool reference; otherwise keep the exact plain-text name `Send Launch Gate Containment Alert` in **Instructions**.

## Exercise 4 - Verify all four required paths

Use a fresh **Preview** session for each path. Turn on **Preview** > **Debug mode**, read the **activity trace**, and separately inspect the workflow run.

### Path 1 - Success with destination collection

1. Send the complete alert **without** `Destination`:

   ```text
   Send this completed Launch Gate alert.
   Subject: EV-X1 PPAP review
   PlantStationCode: TW-A3-BAT-01
   VehicleProgram: EV-X1 Rev B
   ContainmentSummary: Torque traceability evidence is missing from the current handoff.
   NextCheckpoint: 2027-03-19 14:00 local time.
   ```

2. The agent asks for the missing Destination. In the Preview reply field, enter the exact
   approved destination recorded above. Do not use a specialist contact.

3. Check the complete preview. Confirm with `Yes` only after the displayed destination exactly matches the trainer-approved literal.
4. Expected:
   - one workflow run;
   - the selected connector targets only the fixed approved Outlook mailbox or Teams Team/Channel;
   - `Status = Sent`;
   - the actual mailbox or channel shows the alert.

### Path 2 - Missing information

> `Send a launch-gate containment alert for a pending review.`

Expected: the agent asks for one missing value at a time. No workflow run exists until all required values, including the exact destination, are supplied and confirmed.

### Path 3 - Cancellation

Complete the Path 1 multi-turn request, then answer the tool confirmation with:

> `No, cancel it.`

Expected: no workflow run and no message in the selected mailbox or channel.

### Path 4 - Case-variant rejection and controlled connector failure

1. In the workflow test panel, keep all valid inputs and set `Destination` to the recorded literal with the case of one letter changed. Expected: `Rejected`, the No branch, and no delivery connector action. Use another exact invalid literal if the recorded string has no letter to change. A specialist contact also fails unless the trainer separately approved it, which this lab does not allow.
2. Run a second case with the exact recorded destination and a trainer-approved isolated failing connection for the selected Outlook or Teams path. Expected: the Condition passes and `Failed` returns; delivery remains unconfirmed.
3. Restore any isolated connection, republish if changed, and rerun Path 1 to prove the normal selected path still sends.

## Result checks

| Check | Pass condition |
|---|---|
| One destination | `ApprovedDestination` contains one literal and the selected connector has one fixed target. |
| Destination control | Exact case-sensitive array membership rejects case variants; the target is never AI-filled. |
| Collection | A complete alert without `Destination` produces a question, not a workflow run. |
| Confirmation | `No` or an unfilled required field produces no delivery connector run. |
| Status truthfulness | The agent relays `Sent`, `Rejected`, or `Failed` exactly. |
| Existing capabilities | HR, policy, Dataverse inventory, and Skill tests still work. |

## Carry-forward check

- [ ] Keep the same `EV Launch Operations Assistant`.
- [ ] Keep `Send Launch Gate Containment Alert` published and connected.
- [ ] Keep one recorded approved destination, one exact-match allowlist item, and one fixed connector path.
- [ ] Keep the specialist contacts out of the send target.
- [ ] Keep the destination allowlist, confirmation gate, and four path tests.
- [ ] Keep `Get plant tooling inventory`, the Skill, 1,500-row table, and prior sources unchanged.
- [ ] Do not clean up the workflow or agent at the end of this lab.

Lab 04 evaluates this main agent and repairs one temporary inventory instruction defect.
