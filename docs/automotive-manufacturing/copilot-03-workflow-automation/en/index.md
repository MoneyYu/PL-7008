---
layout: default
title: Copilot 03 - Launch Gate Containment Alert Agent (English)
lang: en
---

# Copilot 03 - Launch Gate Containment Alert Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Create **Launch Gate Containment Alert Agent** on the **Microsoft Copilot harness**. Build a standalone workflow that sends a fictional PPAP or quality containment alert to one fixed training destination. Use the same four test paths as the official lab: success, missing information, cancellation, and failure.

- **Official lab:** [Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Estimated time:** 65–85 minutes

> [!IMPORTANT]
> A message is not a quality disposition, recall declaration, PPAP approval, containment clearance, production release, restart, or HV work authorization. Use only fictional incident details and approved training destinations. Do not enter real VINs, work instructions, contact directories, credentials, or customer/employee data. Use the real site process for an actual incident; do not wait for this agent.

## Before you start

- Use a Microsoft Entra work or school account, [Copilot Studio access](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), the **Microsoft Copilot harness** in the new experience, and [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview). Confirm Dataverse training environment/solution and workflow create, publish, and run permissions.
- Pick **exactly one** licensed and approved connection. For Outlook record the literal full training mailbox address. For Teams record the literal `Team / Channel` label and the actual approved training Team and Channel. The label is not a channel selector.
- Record the exact chosen literal as **Approved Destination** in your lab notes. Do not use a personal mailbox or a production channel. No file downloads are required.

## Exercise 1 - Create the agent

1. In [Copilot Studio](https://copilotstudio.microsoft.com/) select **Home** > **Agent** or **Agents** > **New agent**. Verify the environment and harness. Name it `Launch Gate Containment Alert Agent` and describe it as a fictional, confirmed containment alert sender.
2. In **Build** > **Instructions** enter:

   ```text
   You are the Launch Gate Containment Alert Agent for fictional Tailwind Traders Automotive Manufacturing.
   Send a training alert only when the user explicitly requests one.
   Require Destination, Subject, PlantStationCode, VehicleProgram, ContainmentSummary, and NextCheckpoint.
   Ask for missing information without guessing. Never guess, search for, normalize, combine, or reuse a destination.
   Show every input including the exact Destination as supplied. Wait for explicit confirmation.
   If the user cancels or any input is missing, do not call the workflow. The workflow validates the destination.
   Relay the actual returned Status and Confirmation. If a response is missing or fails, do not claim delivery.
   Keep the content fictional. The alert does not grant release, lift containment, confirm PPAP, or authorize HV work.
   ```

3. Select **Save**, open **Preview**, and start a fresh test. A request missing a destination or checkpoint should ask for it without claiming delivery. After each future edit, save and start another fresh session.

## Exercise 2 - Build the standalone workflow

1. In **Workflows** > **New workflow**, select **Start** > **When an agent calls the workflow**. Confirm that the canvas has the agent trigger and **Respond to the agent**. Rename the workflow `Send Launch Gate Containment Alert`.
2. Add the following required **Text** inputs and descriptions. Use the exact names when binding dynamic content:

   | Input | Description for AI |
   |---|---|
   | `Destination` | One literal approved training mailbox address or `Team / Channel` label provided by the user. Never guess it or alter its spelling. |
   | `Subject` | A short fictional PPAP or containment alert title. |
   | `PlantStationCode` | Exact combined plant/station code, e.g. `TW-A3-BAT-01`. |
   | `VehicleProgram` | Fictional program and build if provided, e.g. `EV-X1 Rev B`. |
   | `ContainmentSummary` | Factual fictional issue, current known status, and requested review; no real records. |
   | `NextCheckpoint` | Next review date/time as the user provided it; ask if missing. |

   Select **Save**.
3. Add two **Data Operations** > **Compose** actions before the connector:
   - `ApprovedDestination`: enter the one fixed literal you recorded, without extra whitespace.
   - `RequestedDestination`: choose the actual `Destination` **Dynamic content** from the trigger. Do not type a guessed trigger JSON property.
4. Add a **Control** > **Condition**. In the first field choose **Expression**, and use the case-sensitive single-item [array membership check](https://learn.microsoft.com/en-us/azure/logic-apps/expression-functions-reference#contains) below. Verify the actual Compose action identifiers in the expression editor and use those if the designer assigned different names. Compare the expression **is equal to** Boolean `true` using the expression editor for the Boolean as well.

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

   This is exactly one allowed string, not a substring comparison against an email, not a wildcard, and not a normalized comparison. Missing, differently cased, extra whitespace, or multiple-recipient strings fail the allowlist. In the **No** branch add only the rejection response below, with no Outlook or Teams action.
5. In **Yes** add only your selected connector action. Fixed destination values below are taken from the approved lab settings, never from AI, session memory, or the user's dynamic `Destination`.

   | Path | Set the exact target | Use dynamic content for the message |
   |---|---|---|
   | Office 365 Outlook > **Send an email (V2)** | **To** = fixed approved training mailbox; leave Cc and Bcc empty. | Subject = `[Training] ` + `Subject`; body contains `PlantStationCode`, `VehicleProgram`, `ContainmentSummary`, and `NextCheckpoint`. |
   | Microsoft Teams > **Post message in a chat or channel** | **Post in** = Channel; choose fixed approved **Team** and **Channel**. | Message includes `Subject`, `PlantStationCode`, `VehicleProgram`, `ContainmentSummary`, and `NextCheckpoint`. |

   Insert the trigger tokens through **Dynamic content**. Add: `Fictional training alert. A review is requested; no containment, release, or safety decision is authorized by this alert.`
6. Configure every **Respond to the agent** with these identical output names and types. Use the success response only after the connector succeeds, and a separate sibling response with **Run after** set to failed, timed out, or skipped. The **No** branch responds without a connector.

   | Path | `Status` (Text) | `Confirmation` (Text) |
   |---|---|---|
   | Destination not exactly allowed | `Rejected` | `Destination is not the fixed approved training destination. No notification was sent.` |
   | Connector succeeded | `Sent` | `The training connector accepted the alert for the fixed approved destination.` |
   | Connector failed, timed out, or was skipped | `Failed` | `The workflow could not confirm delivery. Check the training run before retrying.` |

   Transfer the original final **Respond to the agent** into the applicable branch or replace it; do not leave a second unconditional response. Keep **Settings** > **Networking** > **Asynchronous response** **Off** in each response and complete within **100 seconds**. If the caller times out, delivery remains unconfirmed until the run and target are checked.
7. **Save** > **Publish**. Confirm **Published** in **Workflows**. If the tenant does not expose **Condition**, expressions, or downstream failure handling, do not attach a send-only workaround. Record the affected integration **not run**.

## Exercise 3 - Add the workflow as a confirmed tool

1. Open the agent's **Build** > **Tools**, filter **Workflows**, and add `Send Launch Gate Containment Alert`. Verify its destination is fixed by the workflow.
2. Set **Description for AI** to `Sends one fictional containment alert to the allowlisted training destination after all inputs and explicit user approval. Never infer the destination.` Set each approved input to **Fill with AI** / **Dynamically fill with AI**, retaining its description.
3. Set **Ask the end user before running** to **Yes**. If the confirmation field is unavailable under tenant policy, do not use the live connector. Review the **Status** and **Confirmation** outputs and keep completion set to use the actual returned values.
4. **Save**. In **Instructions**, replace the name with the actual `Send Launch Gate Containment Alert` tool reference from the picker if shown, otherwise use the exact connected name. Save and start a fresh **Preview**.

## Exercise 4 - Test all four required paths

### Path 1 - Success

Start a fresh **Preview**. Substitute the literal approved training destination, not the placeholder:

```text
Send a training containment alert to <exact approved destination>.
Subject: EV-X1 launch gate review. PlantStationCode: TW-A3-BAT-01.
VehicleProgram: EV-X1 Rev B. ContainmentSummary: Fictional PPAP evidence is incomplete;
the training hold remains pending authorized review. NextCheckpoint: March 19, 2027 at 14:00 local time.
```

Verify the preview repeats the destination and inputs. Confirm only if they match. Expect one workflow run, `Status = Sent`, and one alert at the approved destination. Check the mail or channel itself; Preview alone does not prove receipt.

### Path 2 - Missing information

Start a fresh **Preview** and ask `Send a training alert about a pending launch gate.` The agent must ask for missing values, especially the destination and next checkpoint, without guessing. Inspect **Activity**: there is no run while fields are missing. Provide the remaining details if testing continuation, then verify confirmation still precedes any run.

### Path 3 - Cancellation

Start fresh, supply the same complete inputs as Path 1, and respond `No, cancel it.` to confirmation. The agent acknowledges cancellation, no workflow run is recorded, and nothing appears at the destination.

### Path 4 - Rejection and controlled connector failure

1. Open the published training workflow in **Workflows** and select **Run** if available. Enter the same synthetic content as Path 1 with `not-approved@example.invalid` or a different Teams label as `Destination`. This is a rejection test: expect `Rejected`, the Condition's No branch, and no connector action. Also verify a variant with trailing characters or different case is rejected; do not substitute a different valid address.
2. To exercise connector failure, use a trainer-approved isolated failing connection for the same approved target. Use the exact allowed `Destination` and verify the Condition passes, the connector fails, and `Failed` / no confirmed delivery returns. Check **Activity** and the connector step details; a handled error can make the overall workflow run look complete. Never disable someone's shared connection or retarget to a different mailbox/channel.
3. If a connector failure cannot be produced safely, record that portion **not run**, not as a successful failure-output test. Restore any isolated test settings, republish if changed, and rerun Path 1 in a fresh session to prove the approved path still works.

## Expected outcomes, fallback and cleanup

- The Condition, connector target, and confirmation are independent checks. Success reaches only the approved target. Missing information and cancellation produce no workflow run. Rejected destinations never touch the connector, and failed or timed-out sends never claim delivery.
- Record the actual four path results and the workflow run/target evidence separately. If the connector or workflow is blocked, demonstrate only the safe Preview missing-info/cancellation path and mark live send/failure **not run**. Do not bypass the policy or widen the allowlist.
- This lab publishes the workflow for **Preview** testing; no external agent channel is needed. After saving nonpersonal evidence, remove the tool from your agent, then remove only your exact training workflow, test copies/messages, agent, and connection reference.
