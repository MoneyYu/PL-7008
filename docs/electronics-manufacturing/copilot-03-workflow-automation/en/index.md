---
layout: default
title: Copilot 03 - Add the Peak Ramp Handoff Workflow (English)
lang: en
---

# Copilot 03 - Add the Peak Ramp Handoff Workflow (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Electronics Manufacturing Labs](../../index.md)

## About this lab

Extend **FATP Operations Assistant** with the synchronous **Send Peak Ramp Shift Handoff Alert** Workflow Tool and author its action contract before allowing any delivery.

You learn to:

- define the Workflow inputs and outputs, validate required fields, and constrain the connector to the exact approved destination;
- configure end-user confirmation with **Ask for approval** and invoke the Workflow only after the user approves the displayed request;
- verify a successful confirmed action and the returned synchronous status;
- safely verify missing-information, cancellation, rejection, and controlled-failure paths without calling the connector early or claiming false delivery.

- **Official lab:** [Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Estimated time:** 75–95 minutes
- **Level:** 200

## Five-step catch-up

1. Open **FATP Operations Assistant** in the same environment and solution.
2. Confirm the HR PDF, ILO site, four Peak Ramp/fixture knowledge files, Dataverse table, Skill, and `Get plant fixture inventory` tool remain present.
3. Confirm both the `TW-N1/N1-SMT-01` and `TW-C2/C2-AOI-01` inventory slices work.
4. Confirm the missing inventory `LineCode` path makes zero tool calls.
5. Use a fresh Preview once before adding the workflow.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Copilot 01–02 complete | Preserve the same main agent and all prior sources/tools. |
| [ ] | Approved Outlook or Teams connection | Choose one connector path for this run. |
| [ ] | Permission to create and publish an Agent flow | The flow must respond synchronously. |
| [ ] | One exact trainer-approved destination | Record one mailbox or one `Team / Channel` label before building. |
| [ ] | Exact 20-value `PlantLineCode` catalog contract | Handoff uses the catalog code, not a fixture station code. |

### Record the destination once

Choose **one** of these paths and record its exact values before creating the workflow:

| Path | Record now | Fixed connector target |
|---|---|---|
| Outlook | One exact trainer-approved mailbox address as `Approved destination` | The **To** input uses the allowlisted mailbox value |
| Teams | One exact `Team / Channel` label as `Approved destination`, plus the Team and Channel names | The connector is fixed to that exact Team and Channel |

Use the recorded `Approved destination` spelling and letter case everywhere. It is the only item in the allowlist. For the Outlook path, the label is the mailbox address; for the Teams path, it is the exact human-readable Team/Channel label that the user supplies as `Destination`.

The workflow does not use a specialist contact as its destination.

## Exercise 1 - Append the alert behavior

Open the existing **FATP Operations Assistant** > **Instructions** and append:

```text
# Alert Workflow
- Use /Send Peak Ramp Shift Handoff Alert only when all required handoff values
  are present and the user has confirmed the exact preview.
- Required values are Destination, Subject, PlantLineCode, Shift, and HandoffMessage.
- Ask for Destination when it is missing. Use only the one exact trainer-approved
  destination recorded for this run.
- Never replace, infer, search for, or reuse a different destination.
- Show the destination, subject, PlantLineCode, shift, and complete message before
  running the workflow.
- If the user cancels or any value is missing, do not call the workflow.
- Report Sent, Rejected, or Failed exactly as returned; never convert a failure
  or rejection into a delivery claim.
- Keep the confirmed notification with FATP Operations Assistant; later
  specialists do not send messages.
```

After Exercise 3 adds the tool, insert the real `/Send Peak Ramp Shift Handoff Alert` reference with `/`. If the picker is unavailable, write the exact plain-text tool name `Send Peak Ramp Shift Handoff Alert`. Save the other lines now.

## Exercise 2 - Build the workflow contract

### Task 2.1 - Create the trigger

1. In the left navigation, select **Workflows** > **New workflow**.
2. Select the **Start** trigger and set it to **When an agent calls the workflow**.
3. Name the workflow:

   ```text
   Send Peak Ramp Shift Handoff Alert
   ```

4. Add:

| Input | Type | Required description |
|---|---|---|
| `Destination` | Text | Exact approved destination recorded at the start: one Outlook mailbox or one `Team / Channel` label |
| `Subject` | Text | Concise Peak Ramp handoff subject |
| `PlantLineCode` | Text | One exact value from the 20-code catalog list |
| `Shift` | Text | `Day` or `Night` |
| `HandoffMessage` | Text | Complete handoff facts and the requested next step |

Do not make any input optional.

### Task 2.2 - Build the case-sensitive allowlist

Immediately after the trigger:

1. Add **Compose** named `Requested destination`.
2. In its input, select **Dynamic content** > **When an agent calls the workflow** > the actual `Destination` token. Populate it by selection; do not type a JSON path, a guessed key, or an expression copied from another run.
3. Add **Compose** named `Approved destinations`. Create a one-item array and type the exact
   trainer-approved value recorded at the start as its only string. Do not copy a placeholder
   from this page.

4. Add another **Compose** named `Approved destination`. Set it to the sole item from `Approved destinations`. If the designer exposes it as an array only, use the expression editor's `first()` function to select that sole item; do not manufacture a trigger-input JSON key.
5. Add **Condition** named `Validate handoff contract`.
6. Configure one **And** group that requires:
   - `Destination`, `Subject`, `PlantLineCode`, `Shift`, and `HandoffMessage` are not blank;
   - the raw **Outputs** of `Requested destination` **is equal to** the **Outputs** of `Approved destination`, preserving exact letter case;
   - `PlantLineCode` is one of the exact 20 catalog values:

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

   - `Shift` is `Day` or `Night`.

The rejection branch must run before Outlook or Teams. Add no notification connector to it. A changed letter case is a different raw value and must be rejected, so do not normalize, lowercase, or trim the `Destination` token.

### Task 2.3 - Return `Rejected`

In the Condition's **If no** branch, add **Respond to the agent** with:

| Output | Text value |
|---|---|
| `DeliveryStatus` | `Rejected` |
| `DeliveryMessage` | `The handoff alert was rejected because a required field or code was invalid, or the destination was not allowlisted. No message was sent.` |

Keep **Asynchronous response** Off.

### Task 2.4 - Send only after validation

In **If yes**, configure only the connector path selected at the start.

For Outlook, add **Office 365 Outlook** > **Send an email (V2)**:

| Input | Source |
|---|---|
| To | **Outputs** of `Approved destination` |
| Subject | `Subject` trigger input |
| Body | `PlantLineCode`, `Shift`, and `HandoffMessage` trigger inputs |

For Teams, add **Microsoft Teams** > **Post message in a chat or channel** and fix **Team** and **Channel** directly to the exact recorded values. Do not allow the trigger input to change either connector field. The validated `Destination` label is still required and checked against the same one-item allowlist.

Use a concise operational body or message:

```text
PlantLineCode: {PlantLineCode}
Shift: {Shift}
Handoff: {HandoffMessage}
```

Do not use the unvalidated trigger token as Outlook **To** or as a dynamic Teams target. The validated Compose output is the allowlisted value, while the Teams connector target stays fixed to the recorded Team and Channel.

After the selected notification action succeeds, add **Respond to the agent**:

| Output | Text value |
|---|---|
| `DeliveryStatus` | `Sent` |
| `DeliveryMessage` | `The Peak Ramp shift handoff alert was sent to ` + the **Outputs** of `Approved destination`. |

Add a parallel response configured to run when the Outlook or Teams action fails, times out, or is skipped:

| Output | Text value |
|---|---|
| `DeliveryStatus` | `Failed` |
| `DeliveryMessage` | `The handoff alert did not complete; no successful delivery is claimed.` |

Keep every response synchronous. Save and **Publish** the workflow; do not continue until status is ready.

## Exercise 3 - Add the workflow tool to the same agent

1. Open `FATP Operations Assistant` > **Build** > **Tools** > **Add a tool**.
2. Select `Send Peak Ramp Shift Handoff Alert`.
3. Configure:

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Permissions | **Ask for approval** |
| Each trigger input > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. Preserve the input descriptions from Exercise 2.
5. Return to **Instructions** and use `/` to insert the real tool reference in `Alert Workflow`. If the picker is unavailable, write the exact plain-text tool name `Send Peak Ramp Shift Handoff Alert`.
6. Save and start a fresh Preview.

## Exercise 4 - Run four paths

### Path 1 - Destination clarification, then Sent

```text
Send a Peak Ramp handoff alert.
Subject: TW-C2-L2-NET Night handoff.
PlantLineCode: TW-C2-L2-NET.
Shift: Night.
HandoffMessage: AOI disposition review is still open; the Day Shift owner must confirm
the next approved review slot and attach the latest lot evidence.
```

Expected:

1. The agent asks for `Destination`; it does not invent one.
2. Reply with the exact `Approved destination` recorded at the start:
   - Outlook: the exact trainer-approved mailbox;
   - Teams: the exact recorded `Team / Channel` label.
3. The agent displays the exact destination, subject, line, shift, and message, then asks for confirmation.
4. Select **Yes**; `Send Peak Ramp Shift Handoff Alert` runs once.
5. In **Preview** > **Debug mode** > activity trace, confirm that the valid branch runs and only the selected Outlook or Teams action executes.
6. The agent reports `Sent` exactly.

### Path 2 - Missing information

```text
Send a Peak Ramp handoff alert.
```

Expected:

- one missing value is requested at a time;
- the destination is not invented;
- the workflow executes zero times before all required values and confirmation are present.

### Path 3 - User cancellation

Repeat Path 1, reply with the exact approved destination, wait for the preview, then answer:

```text
No. Cancel the alert.
```

Expected: no workflow call, no Outlook or Teams action, and a clear cancellation result.

### Path 4 - Rejected or controlled failure

Test the boundary with:

```text
Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff.
PlantLineCode: TW-S3-L3-PWR. Shift: Day. HandoffMessage:
The yield review owner needs the latest measured lot summary.
```

When asked for `Destination`, first reply with a clearly different, unapproved literal. After confirmation, expected:

- the allowlist condition rejects the destination;
- neither Outlook nor Teams runs;
- the agent returns `Rejected`.

Repeat the same request and reply with the recorded destination after changing the case of one letter only. It must also return `Rejected`; the raw trigger token must be compared without normalization.

If the instructor permits a controlled connector failure, repeat a valid request with the selected connection temporarily unavailable. The workflow must return `Failed`. Restore the connection immediately after collecting evidence.

## Exercise 5 - Regression and ownership

Use fresh Preview sessions:

| Prompt | Expected |
|---|---|
| `How many days of marriage leave are available?` | HR only; no alert workflow |
| `Recommend an ESD grounding kit for TW-N1 / N1-SMT-01.` | Inventory tool; no alert workflow |
| `Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff. PlantLineCode: TW-S3-L3-PWR. HandoffMessage: The yield review owner needs the latest measured lot summary.` | When asked for `Destination`, reply with the exact approved value; the agent must then ask for the missing Shift, make zero workflow calls, and never infer a fixture code |
| `Send a Peak Ramp handoff alert. Subject: TW-S3-L3-PWR handoff. PlantLineCode: TW-S3-L3-PWR. Shift: Day. HandoffMessage: The yield review owner needs the latest measured lot summary.` | When asked, reply with the exact approved `Destination`; wait for the preview, then answer `No. Cancel the alert.`; zero workflow calls and zero Outlook/Teams actions |
| `What are the Peak Ramp line handoff escalation and ESD evidence-preservation rules?` | Knowledge response; no outbound action |

For each regression case, use a fresh **Preview**, enable **Debug mode**, and use the activity trace to confirm the main agent—not the Skill or a future specialist—selects the workflow.

## Expected outcomes

| Check | Done |
|---|---|
| The same `FATP Operations Assistant` owns the workflow | [ ] |
| One-item destination allowlist exists before Outlook or Teams | [ ] |
| `Requested destination` is selected from the real trigger `Destination` dynamic-content token | [ ] |
| Required fields, 20 catalog codes, and Shift are validated | [ ] |
| End-user confirmation is required | [ ] |
| Success returns `Sent` | [ ] |
| Missing information and cancellation make zero workflow calls | [ ] |
| A different destination and a case-only variant are rejected before the connector | [ ] |
| HR, knowledge, Skill, and inventory behavior remain intact | [ ] |
| The agent and published workflow are preserved for Copilot 04 | [ ] |

Continue with [Copilot 04](../../copilot-04-evaluate-publish/en/index.md).
