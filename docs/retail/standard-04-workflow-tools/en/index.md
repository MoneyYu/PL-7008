---
layout: default
title: Standard 04 - Store Issues, Notifications, and Excel Tracking (English)
lang: en
---

# Standard 04 - Store Issues, Notifications, and Excel Tracking (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Continue the single retained agent:

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

Standard 04 adds three operating patterns to that agent:

1. **Report a store issue** — a deterministic topic using independent `Topic.*` state
2. **Notify Mega Sale Operations** — an agent flow with confirmation plus flow-side required-field and store-code validation
3. **Write Store Issue** — a topic-only flow that appends one confirmed report to the 1,500-row Excel table

You also compare a direct Office 365 Outlook connector with a reusable Agent flow.

- **Track:** Standard harness, Classic Experience, module M04
- **Official lab:** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **Estimated time:** 105-135 minutes
- **Level:** 200

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | The retained authenticated **Mega Sale Operations Agent** from Standard 03 |
| [ ] | Exact `StoreCode` entity with pattern `^S(10[1-9]\|1[1-4][0-9]\|150)$` |
| [ ] | [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) |
| [ ] | OneDrive for Business and Excel Online (Business) |
| [ ] | An approved training Teams channel and your own mailbox for connector tests |

Reuse the exact `StoreCode` entity pattern from Standard 02:

```text
^S(10[1-9]|1[1-4][0-9]|150)$
```

The workbook has:

- Worksheet: `StoreIssues`
- Table: `StoreIssuesTable`
- Historical rows: exactly **1,500**
- Columns: `ReportID`, `CreatedAt`, `StoreCode`, `IssueType`, `ProductName`, `Priority`, `Details`, `OwnerEmail`, `Status`

Every historical `OwnerEmail` uses an `@tailwindtraders.com` address. The new row in this lab uses `retail-ops@tailwindtraders.com`.

---

## Exercise 1 - Build Report a store issue

### Task 1.1 - Create the topic

1. Open **Topics** > **+ Add a topic** > **From blank**.
2. Name it:

   ```text
   Report a store issue
   ```

3. Set the model description:

   ```text
   Use when a store employee wants to report a stockout, a price label error, a checkout discount issue, or a customer-care issue.
   ```

4. Keep the trigger as **The agent chooses**.
5. Add:

   ```text
   I can help prepare a structured store issue report. I need the store, issue type, product, and a short description.
   ```

### Task 1.2 - Start with clean topic state

At the beginning of the topic, add **Set a variable value** nodes so a second report in the same conversation cannot reuse the first report:

```text
Topic.ReportID = Blank()
Topic.StoreCode = Blank()
Topic.IssueType = Blank()
Topic.ProductName = Blank()
Topic.IssueDetails = Blank()
Topic.Priority = Blank()
```

Use `Blank()` in each formula field.

Do not use `Global.StoreCode` here. The issue topic must collect its own **Topic.StoreCode** so a report for S101 cannot leak into a later S150 report.

### Task 1.3 - Collect the four core fields

Add questions in this order:

| Message | Identify | Save as |
|---|---|---|
| `What is the store code? (S101-S150)` | **StoreCode** entity | `Topic.StoreCode` |
| `What type of issue is it?` | Multiple choice: `Out of stock`, `Price label error`, `Discount not applied at checkout`, `Customer complaint`, `Other` | `Topic.IssueType` |
| `Which product is affected? Enter the product name, or N/A.` | User's entire response | `Topic.ProductName` |
| `Describe the issue in one or two sentences.` | User's entire response | `Topic.IssueDetails` |

For the StoreCode question, customize retry:

```text
Enter one valid store code from S101 through S150. S100 and S151 are not valid.
```

If recognition fails after retries, end the current topic rather than writing a report.

### Task 1.4 - Set a deterministic report ID and priority

Create `Topic.ReportID`:

```powerfx
"MS-" & Text(Now(), "yyyymmdd-hhmmss")
```

Initialize `Topic.Priority`:

```text
Standard
```

Add a condition:

```powerfx
Or(
    Text(Topic.IssueType) = "Price label error",
    Text(Topic.IssueType) = "Discount not applied at checkout"
)
```

In the True branch, set `Topic.Priority` to `Urgent` and show:

```text
This issue is urgent because it can change the price a customer pays.
```

### Task 1.5 - Show the completed report

Add:

```text
Your report is ready.

Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
Store: {Topic.StoreCode}
Issue type: {Topic.IssueType}
Product: {Topic.ProductName}
Details: {Topic.IssueDetails}
```

Save and test an urgent case at `S101` and a standard case at `S150`.

---

## Exercise 2 - Compare a direct Outlook connector

The direct connector runs only from this topic. It is useful for a one-off mailbox action; the reusable notification flow in Exercise 3 adds centralized validation and a shared destination.

### Task 2.1 - Add the direct Outlook tool

1. Open **Tools** > **+ Add a tool** > **Office 365 Outlook** > **Send an email (V2)**.
2. Select the approved connection for the test mailbox.
3. Set **When this tool may be used** to **Only when referenced by topics or agents**.
4. Select **Save**.

### Task 2.2 - Ask before sending

Under the report summary, add a Boolean question:

```text
Would you like me to send this report directly to your mailbox for comparison?
```

Save as `Topic.SendDirectEmail`.

In the Yes branch, set `Topic.DirectEmailSubject`:

```powerfx
"[Store Issue] " & Topic.ReportID & " - " & Topic.Priority &
" - Store " & Topic.StoreCode
```

Set `Topic.DirectEmailBody`:

```powerfx
"<p>A store issue report is ready.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>Store:</b> " & Topic.StoreCode & "<br>" &
"<b>Issue type:</b> " & Text(Topic.IssueType) & "<br>" &
"<b>Product:</b> " & Topic.ProductName & "<br>" &
"<b>Details:</b> " & Topic.IssueDetails & "</p>"
```

### Task 2.3 - Bind and report the real outcome

Add **Send an email (V2)** only in the Yes branch:

| Input | Value |
|---|---|
| **To** | `System.User.Email` |
| **Subject** | `Topic.DirectEmailSubject` |
| **Body** | `Topic.DirectEmailBody` |

Only after the connector returns, show:

```text
The direct email was sent to your mailbox.
```

In the No branch, show:

```text
No direct email was sent.
```

Run both paths. Compare this connector with the reusable flow:

| Direct Outlook connector | Agent flow |
|---|---|
| Topic configures the destination for one action | Flow contains shared destination and validation |
| Useful for a narrow direct test | Reusable across agent routes |
| No shared pre-connector guard unless you add it in the topic | Required fields and StoreCode are enforced inside the flow before the outbound action |

---

## Exercise 3 - Build Notify Mega Sale Operations

### Task 3.1 - Create the flow

1. Open **Tools** > **+ Add a tool** > **Agent flow**.
2. Confirm the trigger is **When an agent calls the flow**.
3. Add:

| Input | Type | Description |
|---|---|---|
| `ReportID` | Text | Unique report ID beginning `MS-` |
| `StoreCode` | Text | Exact store code S101-S150 |
| `Priority` | Text | Urgent or Standard |
| `Summary` | Text | One or two sentence report summary |
| `NeedsFollowUp` | Boolean | Whether operations follow-up is required |
| `EstimatedImpact` | Number | Estimated units affected; use 0 if unknown |

4. Name the flow:

   ```text
   Notify Mega Sale Operations
   ```

5. Set the description:

   ```text
   Validates a complete Mega Sale store report and posts it to the approved operations channel.
   ```

### Task 3.2 - Add flow-side validation

Before any connector action:

1. Add **Initialize variable** `AllowedStoreCodes` of type **Array** with the exact values:

   ```json
   ["S101","S102","S103","S104","S105","S106","S107","S108","S109","S110","S111","S112","S113","S114","S115","S116","S117","S118","S119","S120","S121","S122","S123","S124","S125","S126","S127","S128","S129","S130","S131","S132","S133","S134","S135","S136","S137","S138","S139","S140","S141","S142","S143","S144","S145","S146","S147","S148","S149","S150"]
   ```

2. Add variables:
   - `NotificationResult` (String, blank)
   - `Validation` (String, blank)
   - `NotificationSucceeded` (Boolean, false)
3. Add a **Condition** named `RequestIsValid`.
4. Require:
   - `ReportID` is not empty
   - `StoreCode` is not empty
   - `contains(variables('AllowedStoreCodes'), triggerBody()?['StoreCode'])` is true
   - `Priority` is `Urgent` or `Standard`
   - `Summary` is not empty
5. In the **No** branch, set:

   | Variable | Value |
   |---|---|
   | `NotificationResult` | `Rejected: required fields or StoreCode are invalid.` |
   | `Validation` | `No notification was sent.` |
   | `NotificationSucceeded` | false |

6. Do not add an outbound action to the No branch.

The flow itself must reject an invalid store even if an agent or external caller bypasses the topic entity.

### Task 3.3 - Add the approved Teams action

In the **Yes** branch:

1. Add **Microsoft Teams** > **Post message in a chat or channel**.
2. Select the exact approved course Team and channel.
3. Use:

   ```text
   {ReportID} | {Priority} | Store {StoreCode}
   {Summary}
   Follow-up required: {NeedsFollowUp}
   Estimated impact: {EstimatedImpact}
   ```

4. Replace each placeholder with trigger dynamic content.
5. After the action returns successfully, set:

   | Variable | Value |
   |---|---|
   | `NotificationResult` | `The issue notification was sent to the approved operations channel.` |
   | `Validation` | `One validated notification was posted.` |
   | `NotificationSucceeded` | true |

If the Teams action fails, allow the flow to fail; do not overwrite failure with a success response.

### Task 3.4 - Respond synchronously

After the branches converge, add **Respond to the agent** with:

| Output | Type | Value |
|---|---|---|
| `NotificationResult` | Text | `NotificationResult` variable |
| `Validation` | Text | `Validation` variable |
| `Succeeded` | Boolean | `NotificationSucceeded` variable |

Save, publish, and confirm the flow is **Ready**. The response must stay synchronous and complete within the platform response limit.

### Task 3.5 - Add and reference the flow

1. In the agent, open **Tools** > **+ Add a tool** > **Flow**.
2. Add **Notify Mega Sale Operations**.
3. Configure:

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs | Dynamically fill with AI |
| After running | Write the response with generative AI |

4. Open **Instructions** and append:

```text
# Store Issue Notification
- Use /Notify Mega Sale Operations only after a complete report exists and the user explicitly asks for notification, or a validated Urgent report requires follow-up.
- Ask the user before running the tool.
- Use Topic.ReportID, Topic.StoreCode, Topic.Priority, Topic.IssueDetails, and the relevant follow-up fields.
- Do not bypass the flow-side required-field or StoreCode validation.
- Never say a notification was posted unless the flow output Succeeded is true.
- Do not infer another destination; the flow owns the approved destination.
```

Use `/` to insert the actual tool reference.

### Task 3.6 - Prove both flow paths

Prompt:

```text
Report a checkout discount issue at S101 for Skincare Starter Bundle. The eligible sale price is not applied at checkout. Notify operations and mark follow-up as required.
```

Confirm, then verify:

- The activity map shows **Notify Mega Sale Operations**.
- The flow validates S101 and posts one message.
- The response uses `Succeeded = true`.

Use a direct flow test with `StoreCode = S100` and confirm the No branch responds `Rejected` and no Teams action runs.

---

## Exercise 4 - Write to the 1,500-row Excel tracker

### Task 4.1 - Upload and verify the tracker

1. Upload `Store-Issues-Tracker.xlsx` to your OneDrive for Business.
2. Open it in Excel for the web.
3. Confirm:
   - Worksheet `StoreIssues`
   - Table `StoreIssuesTable`
   - Exactly **1,500 data rows**
   - Every `OwnerEmail` ends in `@tailwindtraders.com`
4. Close the workbook.

### Task 4.2 - Create Write Store Issue

1. Open **Tools** > **+ Add a tool** > **Agent flow**.
2. Use **When an agent calls the flow** and add:

| Input | Type |
|---|---|
| `ReportID` | Text |
| `StoreCode` | Text |
| `IssueType` | Text |
| `ProductName` | Text |
| `Priority` | Text |
| `Details` | Text |
| `UserConfirmed` | Boolean |
| `EstimatedUnits` | Number |

3. Name the flow `Write Store Issue`.
4. Add the same exact `AllowedStoreCodes` array and validation used by the notification flow.
5. Add a Condition requiring `UserConfirmed = true` and a valid complete request.
6. In the No/invalid branch, return `No row was added.` and do not run Excel.
7. In the Yes branch, add **Excel Online (Business)** > **Add a row into a table**.

Configure the action:

| Setting | Value |
|---|---|
| Location | OneDrive for Business |
| Document | Uploaded tracker |
| Table | `StoreIssuesTable` |

Map:

| Column | Value |
|---|---|
| `ReportID` | Flow input |
| `CreatedAt` | `utcNow()` |
| `StoreCode` | Flow input |
| `IssueType` | Flow input |
| `ProductName` | Flow input |
| `Priority` | Flow input |
| `Details` | Flow input |
| `OwnerEmail` | `retail-ops@tailwindtraders.com` |
| `Status` | `Open` |

After Excel succeeds, return:

```text
The confirmed report was added to StoreIssuesTable.
```

Publish the flow and confirm it is **Ready**.

### Task 4.3 - Prepare all topic values

In **Report a store issue**, after the direct-Outlook and notification-capable steps, add:

```text
Would you like me to add this report to the store issue tracker?
```

Save as `Topic.UserConfirmed`.

Add:

```text
How many units might be affected? Enter 0 if unknown.
```

Identify **Number** and save as `Topic.EstimatedUnits`.

### Task 4.4 - Add the topic-only tool

1. Add **Write Store Issue** as an agent tool.
2. Configure:

| Setting | Value |
|---|---|
| When this tool may be used | Only when referenced by topics or agents |
| Ask the end user before running | No, because the topic already requested confirmation |
| Fill using | Custom value for every input |

3. In the topic below the two questions, add the tool and bind:

| Flow input | Topic source |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `StoreCode` | `Topic.StoreCode` |
| `IssueType` | `Text(Topic.IssueType)` |
| `ProductName` | `Topic.ProductName` |
| `Priority` | `Topic.Priority` |
| `Details` | `Topic.IssueDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |
| `EstimatedUnits` | `Topic.EstimatedUnits` |

4. Save the outputs as `Topic.TrackerResult` and `Topic.TrackerValidation`.
5. Add:

   ```text
   {Topic.TrackerResult}
   {Topic.TrackerValidation}
   ```

### Task 4.5 - Verify one truthful row

Run a new test at S101 and choose Yes.

Within about 30 seconds, find the row by `ReportID` and verify:

- `StoreCode = S101`
- `Priority` and `IssueType` are present
- `OwnerEmail = retail-ops@tailwindtraders.com`
- `Status = Open`
- Exactly one new row was added to the 1,500 historical rows

Before any retry, search for the same `ReportID` in the workbook. Do not retry a write blindly.

Repeat with No and confirm no row is added.

---

## Exercise 5 - Cross-store regression and knowledge separation

Run all tests in fresh sessions except the same-session regression.

| Test | Expected |
|---|---|
| Price label error | Priority `Urgent` |
| Discount not applied | Priority `Urgent` |
| Out of stock | Priority `Standard` |
| Invalid S100 | Topic retries, then ends; no flow or tracker write |
| Invalid notification flow input S100 | Flow rejects before Teams |
| Tracker No | No Excel row |
| Tracker Yes | One complete row |
| Knowledge-only policy question | Documents answer; no flow runs |
| Connector failure | Agent reports the failure and never claims success |

### Same-conversation, cross-store regression

1. Start a new session and complete a report for `S101`.
2. In the same session, say `Report another store issue`.
3. Complete the second report for `S150`.
4. Confirm the second summary, Teams message, and Excel row all contain `S150` and not `S101`.
5. Repeat in a new session in the reverse order, `S150` then `S101`.

This proves the topic is using independent `Topic.*` state and that neither `Global.StoreCode` nor a stale prior report controls the destination fields.

---

## Validate and retain

| Check | Done |
|---|---|
| The main agent remains **Mega Sale Operations Agent** / `megasaleops` | [ ] |
| Store issue state is independent `Topic.*` state | [ ] |
| Exact StoreCode entity accepts S101 and S150 and rejects S100/S151 | [ ] |
| Direct Outlook and reusable Agent flow are both tested and compared | [ ] |
| `Notify Mega Sale Operations` validates required fields and StoreCode inside the flow | [ ] |
| Invalid flow input cannot reach the Teams action | [ ] |
| `StoreIssuesTable` starts with 1,500 rows | [ ] |
| New row owner is `retail-ops@tailwindtraders.com` | [ ] |
| No row is written on cancellation; one row is written on confirmation | [ ] |
| S101→S150 and S150→S101 regressions pass in one conversation | [ ] |
| Agent, flows, connections, Dataverse table, and workbook are retained | [ ] |

Continue to [Standard 05](../../standard-05-multi-agent-a2a/en/index.md). Do not delete the resources built so far.
