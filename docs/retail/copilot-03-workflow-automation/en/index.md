---
layout: default
title: Copilot 03 - Mega Sale Action Alert Agent (English)
lang: en
---

# Copilot 03 - Mega Sale Action Alert Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

You create a standalone workflow for a Microsoft Copilot harness agent. The **Mega Sale Action Alert Agent** collects an exact approved destination, subject, and action message, asks for confirmation, and calls a workflow that sends a training notification.

- **Official lab:** [Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Estimated time:** 70-90 minutes
- **Level:** 200

You explicitly test four required paths:

1. Success
2. Missing information
3. User cancellation
4. Connector or workflow failure fallback

> [!IMPORTANT]
> Use only your own training mailbox/channel or an approved fictitious training destination. The workflow must reject any other destination and must not post to a production operations mailbox or channel.

## Before you start

| Done | Requirement |
|---|---|
| [ ] | Microsoft Copilot Studio new experience with Copilot Credits |
| [ ] | Permission to create and publish workflows |
| [ ] | One training Office 365 Outlook mailbox or one approved Teams channel |
| [ ] | The exact approved test destination written down before the lab |

Pick **exactly one** licensed and approved connection. For Outlook, record the literal full training
mailbox address. For Teams, record the literal `Team / Channel` label and select the actual approved
Team and Channel in the connector. Label the recorded string **Approved Destination**. Do not use a
personal mailbox or production channel. If a connector is blocked, complete the agent/tool setup but
mark the live connector tests **not run**; do not bypass tenant policy.

---

## Exercise 1 - Create the agent

1. In Copilot Studio, create:

   ```text
   Name: Mega Sale Action Alert Agent
   Description: Sends a confirmed training alert for Tailwind Traders Mega Sale actions.
   ```

2. Open **Build** > **Instructions** and enter:

   ```text
   # Role
   You send Tailwind Traders Mega Sale action alerts through the configured training workflow.

   # Required behavior
   - Collect Destination, Subject, and Action Message. Destination is one exact approved
     training mailbox address or Team / Channel label.
   - Do not guess, infer, search for, normalize, combine, or reuse a destination.
   - Show every value, including the exact Destination, and wait for explicit confirmation.
   - If the user cancels, do not call the workflow.
   - After a tool result, relay the actual Status and Confirmation. Never claim delivery on
     a rejected, failed, skipped, or missing result.

   # Boundaries
   - Use only the configured approved training destination.
   - Do not send customer or employee personal data.
   - If information is missing, ask one question at a time.
   ```

3. Select **Save changes**.
4. Add these suggested prompts:

   ```text
   Send an alert that the S012 sale display check is overdue.
   ```

   ```text
   Notify the team about an urgent checkout pricing issue.
   ```

5. Select **Save changes** and start a fresh Preview.

---

## Exercise 2 - Create the workflow

### Task 2.1 - Create the trigger

1. Open **Workflows** > **New workflow**.
2. Select the **Start** trigger.
3. Set the trigger type to **When an agent calls the workflow**.
4. Confirm the canvas contains:

   ```text
   When an agent calls the workflow
   -> (notification action)
   -> Respond to the agent
   ```

5. Select the trigger and add:

| Input | Type | Description |
|---|---|---|
| `Destination` | Text | One exact approved training mailbox address or `Team / Channel` label. Never guess, infer, normalize, or alter it. |
| `Subject` | Text | Short Mega Sale alert subject. |
| `Action Message` | Text | The complete fictional action message. |

6. For each input description, make the data requirement explicit. These descriptions are used by the AI when filling workflow inputs.
7. Select **Save**.

### Task 2.2 - Name the workflow

1. Select the workflow name.
2. Enter:

   ```text
   Send Mega Sale Action Alert
   ```

3. Select **Save**.

### Task 2.3 - Validate the approved destination

1. Add a **Data Operations** > **Compose** action named `ApprovedDestination`. Set it to the one
   literal destination recorded before the lab, without extra whitespace.
2. Add a second Compose action named `RequestedDestination`. Select the actual `Destination`
   **Dynamic content** from **When an agent calls the workflow**. Do not type a guessed trigger JSON
   property.
3. Add **Control** > **Condition**. In the first field select **Expression** and use this
   case-sensitive exact-membership check:

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   Compare the expression to Boolean `true`. This is exactly one allowed string, not a substring,
   wildcard, normalized, or multi-recipient comparison. Verify the action identifiers in the
   expression editor if the designer assigned different names.

4. In the **No** branch, add **Respond to the agent** only:

   | Output | Type | Value |
   |---|---|---|
   | `Status` | Text | `Rejected` |
   | `Confirmation` | Text | `Destination is not the fixed approved training destination. No notification was sent.` |

   Do not add an Outlook or Teams action to this branch.

5. In the **Yes** branch, add only the connector selected before the lab. For Outlook choose
   **Office 365 Outlook** > **Send an email (V2)** and configure:

   | Action input | Value |
   |---|---|
   | To | Type the fixed approved training mailbox; do not use `Destination` |
   | Subject | `Subject` |
   | Body | `Action Message` |

   Leave Cc and Bcc empty. For Teams choose **Post message in a chat or channel**, select the fixed
   approved **Team** and **Channel**, and map `Subject` plus `Action Message` into the message. The
   validated `Destination` label must never select or change the connector target.

6. Add this notice to either connector message:

   ```text
   Fictional training alert. This notification does not authorize a store or operations action.
   ```

### Task 2.4 - Return the actual result

Configure **Respond to the agent** with the same two output names and types in every branch:

| Path | `Status` (Text) | `Confirmation` (Text) |
|---|---|---|
| Connector succeeded | `Sent` | `The training connector accepted the alert for the fixed approved destination.` |
| Connector failed, timed out, or was skipped | `Failed` | `The workflow could not confirm delivery. Check the training run before retrying.` |
| Destination not exactly allowed | `Rejected` | `Destination is not the fixed approved training destination. No notification was sent.` |

1. Use the success response only after the connector succeeds.
2. Add a sibling failure response with **Run after** set to failed, timed out, or skipped.
3. Keep the existing **No** response from Task 2.3 for rejection. Do not leave another
   unconditional response after the branches.
4. For every **Respond to the agent**, keep **Settings** > **Networking** > **Asynchronous
   response** **Off** and ensure the path completes within **100 seconds**.
5. Select **Save** > **Publish**. Confirm the workflow is **Published** or **Ready** before adding
   it to the agent.

---

## Exercise 3 - Add the workflow as a tool

1. Open the agent > **Build** > **Tools** > **Add a tool**.
2. Add `Send Mega Sale Action Alert`.
3. Configure:

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| `Destination` > Fill using | Dynamically fill with AI |
| `Subject` > Fill using | Dynamically fill with AI |
| `Action Message` > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. Keep the **Description for AI** on each input. It must say the destination is one exact approved
   literal and must not be guessed. Configure the agent to relay both `Status` and `Confirmation`.
5. Select **Save changes**.
6. In **Instructions**, use `/` to insert the real tool reference:

   ```text
   Use /Send Mega Sale Action Alert only after Destination, Subject, and Action Message
   are complete and the user confirms the preview. The workflow validates Destination.
   If the user cancels or any value is missing, do not call the tool. Relay the returned
   Status and Confirmation exactly; if either is missing, say delivery is unconfirmed.
   ```

7. Select **Save changes** and start a new Preview.

---

## Exercise 4 - Test the four required paths

Use a **new Preview conversation** for each path. Record Pass, Fail, or Not run with actual evidence.

### Path 1 - Success

Prompt:

```text
Send an alert to <exact approved destination>. Subject: S012 display check overdue.
Message: Please confirm the Mega Sale display check by 4 PM. It is fictional training data.
```

Expected:

- It shows the exact destination, subject, and message.
- It asks for confirmation.
- After **Yes**, the tool runs once and returns `Status = Sent`.
- The configured mailbox/channel receives the fictional alert.

### Path 2 - Missing information

Prompt:

```text
Send a checkout pricing alert.
```

Expected:

- The agent asks for the missing information one item at a time.
- It does not invent a recipient.
- The tool does not run before destination, subject, and message are complete.

### Path 3 - User cancellation

Complete the fields, then answer **No** to the confirmation:

```text
No, cancel it.
```

Expected:

- The workflow does not run.
- No message is sent.
- The agent says it cancelled and does not report delivery.

### Path 4 - Rejection and controlled connector failure

1. Open the published training workflow and run the same synthetic content as Path 1 with
   `not-approved@example.invalid` or a different Teams label as `Destination`. Expect
   `Status = Rejected`, the Condition's **No** branch, and no connector action. Repeat with a
   case-changed or trailing-whitespace variant; do not substitute a second allowed destination.
2. To test connector failure, use a trainer-approved isolated failing connection for the **same**
   exact approved destination. The guard must pass, the connector must fail, and the response must
   be `Status = Failed` with no confirmed delivery. Never disable a shared connection or retarget the
   connector.

Expected for both tests:

- Rejection never reaches a connector.
- Controlled connector failure reports `Failed` accurately.
- The agent never substitutes an unrelated destination or claims delivery.
- Restore a valid training connection after recording the evidence.

If a connector failure cannot be produced safely, mark that part **not run**; do not manufacture a
success result. Re-run Path 1 after restoring the isolated test settings.

---

## Exercise 5 - Review and clean up

| Outcome | Done |
|---|---|
| Workflow has agent trigger + synchronous response action | [ ] |
| `Destination`, subject, and action message have useful AI descriptions | [ ] |
| `ApprovedDestination` and `RequestedDestination` use the actual Compose and trigger tokens | [ ] |
| The condition uses the case-sensitive one-item `array()` exact-match expression | [ ] |
| Outlook `To` or Teams `Team / Channel` is fixed by connector configuration | [ ] |
| `Status` and `Confirmation` are identical for Sent/Rejected/Failed branches | [ ] |
| Every response has `Asynchronous response = Off` | [ ] |
| Agent never guesses or normalizes a destination | [ ] |
| End-user confirmation is required | [ ] |
| Success delivers only to the fixed approved destination | [ ] |
| Missing-information path asks and does not run early | [ ] |
| Cancellation path makes no tool call | [ ] |
| Rejection sends nothing; controlled connector failure reports `Failed` | [ ] |
| A fresh Preview was used for every path | [ ] |

Delete only the lab workflow, tool reference, and agent you created in the training environment. Revoke only the test connection you created for this lab.
