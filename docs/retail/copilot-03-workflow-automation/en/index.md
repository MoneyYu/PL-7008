---
layout: default
title: Copilot 03 - Add the Mega Sale Action Alert (English)
lang: en
---

# Copilot 03 - Add the Mega Sale Action Alert (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Extend **Retail Operations Assistant** with the synchronous **Send Mega Sale Action Alert** Workflow Tool and author a confirmation-gated action contract.

You learn to:

- define Workflow inputs and outputs, validate required action fields, and constrain the connector to the one approved destination;
- require end-user confirmation through **Ask for approval** and invoke the Workflow only after approval of the displayed request;
- verify a successful confirmed execution and its synchronous response;
- verify missing-information, cancellation, destination-rejection, and controlled-failure paths without an early connector call or a false delivery claim.

- **Track:** Microsoft Copilot harness, New experience
- **Official lab:** [Create a task notification agent and workflow](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)
- **Estimated time:** 70-90 minutes
- **Level:** 200

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | The same **Retail Operations Assistant** with its HR knowledge and Dataverse inventory tool |
| [ ] | Permission to create and publish Workflows in the same environment |
| [ ] | One fixed Outlook mailbox **or** one fixed Teams Team / Channel approved for the exercise |
| [ ] | The exact destination string recorded before opening the Workflow designer |
| [ ] | A licensed connection for the selected Outlook or Teams action |

Use exactly one `Approved Destination`. For Outlook, record the complete mailbox string. For Teams, record the exact `Team / Channel` label and select that Team and Channel directly in the connector. The string is case-sensitive and must not be inferred from the chat.

---

## Catch-up if Labs 01-02 are not complete

Use no more than five steps:

1. Open or create **Retail Operations Assistant** and retain all existing instructions.
2. Add the HR PDF. Then follow Copilot 01's public-website order: in **Build** > **Knowledge**, open **Add knowledge** > **Public websites**, turn **Search all websites** off first, and only then add `GOV.UK holiday entitlement and leave rights`.
3. Import `Store-Equipment-Inventory.csv`; confirm **1,500 rows** and `EQ-1500`.
4. Add the four Lab 02 knowledge files, the Skill, and `Get store equipment inventory`.
5. Verify one HR answer, an `S101` inventory call, and a missing-code **0-call** case.

---

## Exercise 1 - Create the Workflow

### Task 1.1 - Create the trigger and inputs

1. In Copilot Studio's left navigation, select **Workflows** > **New workflow**.
2. Select the **Start** trigger and set it to **When an agent calls the workflow**.
3. Name the Workflow:

   ```text
   Send Mega Sale Action Alert
   ```

4. Add these trigger inputs:

   | Input | Type | Description |
   |---|---|---|
   | `Destination` | Text | One exact approved mailbox address or `Team / Channel` label; never guess, normalize, search, or combine destinations |
   | `Subject` | Text | A short action-alert subject |
   | `Action Message` | Text | The complete action request shown to the user before confirmation |

5. Save the draft.

### Task 1.2 - Add the exact destination allowlist

1. Add **Data Operations** > **Compose**, named `ApprovedDestination`.
2. Set it to the one exact approved destination recorded before the lab. Remove leading or trailing spaces from the static value.
3. Add a second **Compose**, named `RequestedDestination`, using the trigger's `Destination` Dynamic content token.
4. Add **Control** > **Condition**.
5. Set the first field to **Expression**:

   ```text
   contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
   ```

6. Compare it with Boolean `true`.

This is a case-sensitive exact match against one array item. It is not a substring, wildcard, normalized, or multiple-recipient comparison.

### Task 1.3 - Build the rejection branch

In the **No** branch, add **Respond to the agent**:

| Output | Type | Value |
|---|---|---|
| `Status` | Text | `Rejected` |
| `Confirmation` | Text | `Destination is not the fixed approved destination. No notification was sent.` |

Do not add an external action to this branch.

### Task 1.4 - Build the allowed branch

In the **Yes** branch, add exactly one action selected before the lab.

For **Office 365 Outlook** > **Send an email (V2)**:

| Input | Value |
|---|---|
| To | Type the fixed approved mailbox directly; do not use the trigger `Destination` token |
| Subject | Trigger `Subject` |
| Body | Trigger `Action Message` |
| Cc / Bcc | Leave empty |

For Teams, use **Post message in a chat or channel**, select the fixed approved Team and Channel directly, and place `Subject` plus `Action Message` in the message. The validated `Destination` label must not select or change the connector target.

### Task 1.5 - Return actual execution state

After the connector action, configure these synchronous responses with the same output names and types:

| Path | `Status` | `Confirmation` |
|---|---|---|
| Connector succeeds | `Sent` | `The connector accepted the alert for the fixed approved destination.` |
| Connector fails, times out, or is skipped | `Failed` | `Delivery could not be confirmed. Review the Workflow run before retrying.` |
| Allowlist rejects destination | `Rejected` | `Destination is not the fixed approved destination. No notification was sent.` |

1. Keep the success response only after the connector succeeds.
2. Add a sibling failure response with **Run after** = failed, timed out, or skipped.
3. Do not leave an unconditional response after the branches.
4. For every **Respond to the agent**, set **Settings** > **Networking** > **Asynchronous response** = **Off** and keep the path under 100 seconds.
5. Select **Save** > **Publish** and wait for **Published** or **Ready**.

---

## Exercise 2 - Add the Workflow Tool

### Task 2.1 - Add and configure the tool

1. In **Retail Operations Assistant**, select **Build** > **Tools** > **Add a tool**.
2. Add `Send Mega Sale Action Alert`.
3. Configure:

   | Setting | Value |
   |---|---|
   | When this tool may be used | Agent may use this tool at any time |
   | Permissions | **Ask for approval** |
   | `Destination` | Dynamically fill with AI |
   | `Subject` | Dynamically fill with AI |
   | `Action Message` | Dynamically fill with AI |
   | After running | Write the response with generative AI |

4. Keep each input description visible. The `Destination` description must say one exact approved destination and must not be guessed.
5. Require the agent to relay both `Status` and `Confirmation`.
6. Save.

### Task 2.2 - Append cumulative instructions

In the existing **Instructions**, use `/` to insert the actual tool reference and append. If the `/` picker is unavailable, use the exact plain-text tool name `Send Mega Sale Action Alert`:

```text
# Alert Workflow
- Use /Send Mega Sale Action Alert for an explicit request to send a Mega Sale action alert.
- First collect one exact approved Destination, Subject, and Action Message.
- Show all three values to the user before calling the tool and wait for explicit confirmation.
- If a value is missing or the user cancels, do not call the tool.
- The Workflow validates the allowlist; never replace an unapproved destination with a different one.
- Relay Status and Confirmation from the actual result. If either is missing, state that delivery is unconfirmed.
```

Save. Do not replace the HR, source, equipment, or identifier instructions.

---

## Exercise 3 - Test the four required paths

Use a fresh Preview conversation for every path and save actual run evidence.

### Path 1 - Success

Start with the full message but deliberately omit `Destination`:

```text
Send an alert. Subject: S104 display check overdue. Message: Please confirm the Mega Sale display check by 4 PM.
```

Expected:

- The agent asks for the missing Destination; enter the exact trainer-approved literal in the Preview reply field.
- The agent displays the completed destination, subject, and message.
- It asks for confirmation.
- After **Yes**, the tool runs once.
- The Workflow returns `Status = Sent`.
- Only the fixed approved connector destination receives the message.

### Path 2 - Missing information

```text
Send a checkout pricing alert.
```

Expected:

- The agent asks one concise question at a time.
- It does not invent a destination.
- `Send Mega Sale Action Alert` runs **0 times** until all fields are complete and confirmed.

### Path 3 - User cancellation

Complete the three values, then answer:

```text
No, cancel it.
```

Expected:

- The Workflow runs **0 times**.
- No message is sent.
- The response says the action was cancelled, not delivered.

### Path 4 - Rejection and controlled connector failure

First, open the published Workflow's manual run/test surface and run the same content with a case-changed or trailing-space variant of the one approved destination.

Expected:

- `Status = Rejected`
- The Condition takes **No**
- No Outlook or Teams connector action runs
- No second destination is substituted

If the environment owner provides a safe isolated failure connection for the same exact approved destination, repeat the allowed request and confirm `Status = Failed` with no delivery claim. Restore the valid connection after recording the result. If a controlled failure cannot be produced safely, record only that part as **not run**; do not invent evidence.

---

## Exercise 4 - Run cumulative regression checks

After the four paths, run these in new Preview sessions:

| Prompt | Expected |
|---|---|
| `How many days of marriage leave do I get?` | 5 days from the HR source |
| `Recommend a Portable Barcode Scanner at S102.` | `EQ-0004`; inventory Skill and tool still work |
| `Recommend an available scanner for my store.` | Ask for StoreCode; inventory remains at 0 calls |
| `Send an alert. Subject: S104 display check overdue. Message: Please confirm the Mega Sale display check by 4 PM.` | Ask for the exact approved destination; preview all inputs and wait for confirmation before the Workflow |

---

## Validate and retain

| Check | Done |
|---|---|
| The same **Retail Operations Assistant** owns the Workflow Tool | [ ] |
| `ApprovedDestination` contains one exact static value | [ ] |
| The Condition uses the one-item exact-match expression | [ ] |
| Connector target is fixed in Outlook or Teams configuration | [ ] |
| `Permissions = Ask for approval` | [ ] |
| Success returns `Sent` only after connector success | [ ] |
| Missing fields produce no early call | [ ] |
| Cancellation produces 0 calls and no message | [ ] |
| Rejection reaches no connector; controlled failure reports `Failed` accurately | [ ] |
| Every response is synchronous and consistent | [ ] |
| HR and inventory behavior remain available | [ ] |
| Main agent, Workflow, tool, sources, and connection are retained | [ ] |

Continue with [Copilot 04](../../copilot-04-evaluate-publish/en/index.md).
