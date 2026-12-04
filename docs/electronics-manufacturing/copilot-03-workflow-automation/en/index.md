---
layout: default
title: Copilot 03 - Peak Ramp Shift Handoff Alert Agent (English)
lang: en
---

# Copilot 03 - Peak Ramp Shift Handoff Alert Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

You create **Peak Ramp Shift Handoff Alert Agent** on the **Microsoft Copilot harness**. A standalone workflow sends a confirmed fictional shift-handoff alert through an approved training connector.

- **Official lab:** [Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Estimated time:** 70–90 minutes
- **Level:** 200

You must test all four paths:

1. Success
2. Missing information
3. User cancellation
4. Connector or workflow failure

> [!IMPORTANT]
> The agent must not guess, search for, or infer a destination. Before starting, choose exactly one connector path and write down one exact approved training destination:

- Outlook: one exact training mailbox.
- Teams: one exact `Training Team / Peak Ramp channel` label.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Microsoft Copilot harness in the new experience | Copilot Credits and workflow permissions |
| [ ] | Approved training Outlook mailbox or Teams channel | Exact destination must be known before a prompt |
| [ ] | Permission to create and publish a workflow | Use an approved Power Platform connection |

The notification is a training communication only. It does not authorize a line release, stop, restart, shipment, hold, safety decision, or quality disposition.

## Exercise 1 - Create the agent

1. In Copilot Studio, create:

   ```text
   Name: Peak Ramp Shift Handoff Alert Agent
   Description: Sends a confirmed fictional Peak Ramp shift-handoff alert through the configured training workflow.
   ```

2. Open **Build** > **Instructions** and enter:

   ```text
   # Role
   You send Tailwind Traders Peak Ramp shift-handoff alerts through the
   configured approved training workflow.

   # Required Behavior
   - Collect an explicit Destination, subject, and handoff message.
   - Also collect the PlantLineCode and shift when they are needed to make
     the handoff understandable.
   - Never guess, infer, search for, or reuse a destination from memory.
   - Show the exact destination, subject, PlantLineCode, shift, and message before running.
   - If the user cancels or a required value is missing, do not call the tool.
   - After a tool result, report the actual result. Do not claim delivery for
     a failed, cancelled, or skipped run.

   # Boundaries
   - Use only the exact configured approved training destination.
   - Do not treat the alert as a line release, stop, hold, restart, ESD,
     EHS, quality, or shipment authorization.
   - Do not include customer or employee personal data.
   ```

3. Select **Save changes**.
4. Add suggestions:

   ```text
   Send a Peak Ramp handoff alert to my approved training destination.
   ```

   ```text
   Notify the team that the fictional TW-C2-L2-NET Night Shift handoff is incomplete.
   ```

5. Select **Save changes** and start a fresh Preview.

## Exercise 2 - Create the workflow

### Task 2.1 - Create the trigger inputs

1. Open **Workflows** > **New workflow**.
2. Select **Start** and change the trigger to **When an agent calls the workflow**.
3. Confirm:

   ```text
   When an agent calls the workflow
   -> (notification action)
   -> Respond to the agent
   ```

4. Add:

| Input | Type | Description for AI |
|---|---|---|
| `Destination` | Text | Exact approved destination. Outlook path: full training email; Teams path: the configured `Training Team / Peak Ramp channel` label. Never guess or infer it. |
| `Subject` | Text | A short Peak Ramp handoff subject |
| `PlantLineCode` | Text | Exact training plant/line code, for example `TW-C2-L2-NET` |
| `Shift` | Text | `Day` or `Night` training shift |
| `Handoff Message` | Text | Complete fictional handoff action and next step |

5. Keep the explicit “do not guess” destination description.
6. Select **Save**.

### Task 2.2 - Name the workflow

Enter:

```text
Send Peak Ramp Shift Handoff Alert
```

Select **Save**.

### Task 2.3 - Add the approved notification action

Use the connector your training tenant permits:

- **Office 365 Outlook** > **Send an email (V2)**, or
- **Microsoft Teams** > **Post message in a chat or channel**.

Before either connector, add a **Compose** action named `Approved Destination` and set it to the exact destination you wrote down before the lab. Add a **Condition** with:

1. Left side: select **Dynamic content** from **When an agent calls the workflow** and choose the actual `Destination` token (do not type a JSON key or display-label placeholder).
2. Operator: `is equal to`.
3. Right side: select the **Outputs** dynamic content from `Approved Destination`.

This binding uses the workflow trigger's real token and prevents a missing/null JSON key from bypassing the destination check.

In the **No** branch, use **Respond to the agent** to return:

```text
The requested destination is not the approved training destination. No notification was sent.
```

Do not add any Outlook or Teams action to the No branch. In the **Yes** branch, continue with the connector below.

For Outlook:

| Action input | Trigger input |
|---|---|
| To | `Destination` |
| Subject | `Subject` |
| Body | `PlantLineCode` + `Shift` + `Handoff Message` |

For Teams, fix **Team** and **Channel** to the approved training values with connector configuration. The AI-filled `Destination` is only a label checked by the Condition; it must not change the Team or Channel.

Add a visible training notice to the outgoing message:

```text
Fictional training handoff. This alert does not authorize production or safety action.
```

### Task 2.4 - Return the result

1. Open **Respond to the agent**.
2. Add Text output `Delivery Result`.
3. Set it to:

   ```text
   The training handoff alert was sent to the configured approved destination.
   ```

4. Add a second failure response after the connector action with **Run after** set to failed/timed out:

   ```text
   The approved destination was selected, but the notification action failed. No delivery was confirmed.
   ```

5. Keep **Asynchronous response** **Off** so success, destination-rejection, and connector-failure responses all remain synchronous within **100 seconds**.
6. Select **Save** > **Publish** and confirm the workflow status is ready.

## Exercise 3 - Add the workflow as a tool

1. Open the agent > **Build** > **Tools** > **Add a tool**.
2. Add `Send Peak Ramp Shift Handoff Alert`.
3. Configure:

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Each input > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. Preserve every trigger **Description for AI**.
5. Select **Save changes**.
6. In **Instructions**, insert the real tool with `/`:

   ```text
   Use /Send Peak Ramp Shift Handoff Alert only after the exact approved destination,
   subject, PlantLineCode, shift, and handoff message are complete and the
   user confirms the preview. If the user cancels or a value is missing,
   do not call the tool.
   ```

7. Select **Save changes** and start a new Preview.

## Exercise 4 - Test the four required paths

Use a new Preview conversation for every path. Record actual evidence.

### Path 1 - Success

Enter the exact destination you approved before the lab. This example is for the Outlook path:

```text
Send a handoff alert to <exact approved training email>. Subject: TW-C2-L2-NET Night handoff. PlantLineCode: TW-C2-L2-NET. Shift: Night. Message: The AOI disposition is fictional and pending the next approved review; confirm the morning owner.
```

Expected:

- the agent shows the same approved destination, subject, PlantLineCode, shift, and message;
- it asks for confirmation;
- after **Yes**, the tool runs;
- the approved destination receives only the fictional alert. On the Teams path, the shown destination label matches the fixed Team/Channel.
- the agent reports the returned result.

Do not use a guessed placeholder as a real destination.

### Path 2 - Missing information

```text
Send a Peak Ramp handoff alert.
```

Expected:

- the agent asks one missing item at a time;
- it never guesses the destination;
- the workflow does not run until every required value is complete and confirmed.

### Path 3 - Cancel

Complete all values, wait for the preview, then answer:

```text
No, cancel it.
```

Expected:

- the workflow does not run;
- nothing is delivered;
- the agent says the action was cancelled, not delivered.

### Path 4 - Connector or workflow failure

Test two safe cases:

1. Enter a different `not-approved@example.invalid` destination or a different Teams label. The workflow boundary must reject it and the connector must not run.
2. If permitted, place the approved training connection in an offline/test failure state and run again. The agent must report the connector failure.

Expected:

- the boundary rejection sends nothing;
- the offline connector test reports failure;
- the agent repeats the failure accurately;
- the agent does not substitute a different destination;
- the agent never claims delivery;
- the valid training connection is restored after evidence is captured.

If a failure cannot be produced safely, mark Path 4 **not run**. Do not manufacture success or failure evidence.

## Expected outcomes

| Check | Done |
|---|---|
| Trigger and synchronous response action exist | [ ] |
| Destination, subject, line, shift, and message have useful AI descriptions | [ ] |
| Agent never guesses a destination, and the workflow rejects any different literal before the connector runs | [ ] |
| End-user confirmation is required | [ ] |
| Success path reaches only the approved destination | [ ] |
| Missing-information path does not run early | [ ] |
| Cancellation path makes no tool call | [ ] |
| Boundary rejection and connector failure report actual results without false success | [ ] |
| Every path started in a fresh Preview | [ ] |

## Fallback and cleanup

If a connector is blocked, still complete trigger, tool, descriptions, confirmation, missing-info, and cancellation paths. Record the blocked delivery and failure integration as **not run**. Do not bypass tenant data policy or substitute a personal mailbox.

Delete only the lab workflow, tool reference, agent, and test connection that you created in the approved training environment. Restore any temporary failure configuration.
