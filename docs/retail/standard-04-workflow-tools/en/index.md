---
layout: default
title: Standard 04 - Mega Sale Issue & Operations Agent (English)
lang: en
---

# Standard 04 - Mega Sale Issue & Operations Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

During **Mega Sale Week**, stores report stock, checkout, label, and customer issues through calls and chat. Store Operations receives incomplete reports and cannot reliably separate pricing problems from normal requests.

In this lab, you extend the authorized `Report a store issue` scenario into a complete **Standard harness** agent. The agent collects the same structured fields, assigns a deterministic priority, and uses two workflows:

1. **Notify Mega Sale Operations** — selected by generative orchestration as an agent tool.
2. **Write Store Issue** — called explicitly by a topic after the report is complete.

- **Track:** Standard harness (classic experience), module M04
- **Official lab:** [Use workflows as tools with the standard harness](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **Estimated time:** 90-120 minutes
- **Level:** 200

You learn how to:

- Preserve a fixed issue-intake topic and Power Fx priority rules.
- Build `When an agent calls the flow` workflows with synchronous `Respond to the agent`.
- Add one workflow as an agent tool for generative orchestration.
- Add another workflow to a topic with **Custom value** inputs.
- Pass typed Text, Number, and Boolean parameters.
- Use Excel Online (Business) and an existing table in OneDrive.
- Compare an agent flow with a direct Office 365 Outlook connector.

---

## Before you start

> [!IMPORTANT]
> Use only a training or developer environment. All stores, products, contacts, and reports are fictional. Use a training Teams channel, your own test mailbox, or `example.invalid` addresses. Do not post to a production operations channel or a real operations mailbox.

| Done | Requirement | Purpose |
|---|---|---|
| [ ] | Copilot Studio in the **classic experience** | Open [Copilot Studio](https://copilotstudio.microsoft.com/) |
| [ ] | **Lab Exercises** solution or another approved training solution | Stores the agent and workflows |
| [ ] | File: [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) | Upload to OneDrive; includes the `StoreIssuesTable` table |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/en/Mega-Sale-Playbook.pdf) | Sale policy knowledge |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/en/Store-Execution-Guide.docx) | Store procedure knowledge |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/en/Mega-Sale-FAQ.docx) | FAQ knowledge |
| [ ] | OneDrive for Business and Excel Online (Business) | Required for Workflow 2 |
| [ ] | A training Teams channel or Outlook mailbox | Required to verify notification actions |

If Outlook, Teams, OneDrive, Excel, or a connector is blocked by policy, do not bypass the policy. Complete the in-chat path, use the explicit fallback in this lab, and record the blocked integration as **not run**.

---

## Exercise 1 - Create and ground the agent

### Task 1.1 - Create the agent

1. Open Copilot Studio and select **Open classic experience** if needed.
2. Confirm the training environment and select **Agents** > **+ Create blank agent**.
3. Create the agent with:

   ```text
   Name: Mega Sale Issue & Operations Agent
   Schema name: megasaleops
   Solution: Lab Exercises
   Language: English (United States)
   ```

4. Select **Create**.

### Task 1.2 - Add instructions

On **Overview** > **Instructions**, enter:

```text
# Role
You are Tailwind Traders' Mega Sale operations assistant.

# What you do
- Answer store policy questions only from the uploaded Mega Sale documents.
- When a user reports a store issue, use the "Report a store issue" topic.
- Collect store code, issue type, product, and details before summarizing a report.
- Use "Notify Mega Sale Operations" when the user requests notification or the issue is Urgent.
- Never claim a notification or tracker write succeeded until the corresponding tool returns success.

# Boundaries
- Do not guess missing policy information.
- Do not expose employee or customer personal data.
- Do not send to production Teams channels or mailboxes.
```

Select **Save**, then start a fresh **Test** session.

### Task 1.3 - Add knowledge

1. Open **Knowledge** and upload the Playbook, Execution Guide, and FAQ.
2. Wait for every source to show **Ready**.
3. Turn **Allow ungrounded responses** off in **Settings**.
4. Select **Save**.
5. Start a fresh **Test** session and ask:

   ```text
   Which items are excluded from the sale discount?
   ```

Expected: the answer comes from the uploaded files and names or links the source.

---

## Exercise 2 - Create the Report a store issue topic

### Task 2.1 - Collect the issue fields

1. Open **Topics** > **+ Add a topic** > **From blank**.
2. Name it `Report a store issue`.
3. Set the trigger description:

   ```text
   Use when a store employee wants to report stockout, price label errors, checkout discounts, or customer complaints.
   ```

4. Add a **Message** node:

   ```text
   I can help report this store issue. I need four details.
   ```

5. Add these **Ask a question** nodes in order.

| Node | Identify | Variable |
|---|---|---|
| `What is your store code? (for example, S012)` | User's entire response | `StoreCode` |
| `What type of issue is it?` | Multiple choice: `Out of stock`, `Price label error`, `Discount not applied at checkout`, `Customer complaint`, `Other` | `IssueType` |
| `Which product is affected? Enter the product name, or N/A.` | User's entire response | `ProductName` |
| `Describe the issue in one or two sentences.` | User's entire response | `IssueDetails` |

Delete any conditions that the multiple-choice question creates automatically; you add the rule in the next task.

### Task 2.2 - Generate the report ID and priority

1. Add **Set a variable value** > `ReportID`.
2. Set the value using **Formula**:

   ```powerfx
   "MS-" & Text(Now(), "mmdd-hhmmss")
   ```

3. Add a second variable `Priority` with an initial value of `Standard`.
4. Add a condition:

   ```powerfx
   Or(
     Text(Topic.IssueType) = "Price label error",
     Text(Topic.IssueType) = "Discount not applied at checkout"
   )
   ```

5. In that branch, set `Topic.Priority` to `Urgent` and add:

   ```text
   This issue is urgent because it can change the price a customer pays.
   ```

6. Select **Save**.

### Task 2.3 - Show the report

Add a **Message**:

```text
Your report is ready.

Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
Store: {Topic.StoreCode}
Issue type: {Topic.IssueType}
Product: {Topic.ProductName}
Details: {Topic.IssueDetails}
```

Start a new test session and enter `I need to report a store issue`. Use the urgent test:

```text
Store: S012
Issue type: Discount not applied at checkout
Product: HydraGlow Hydrating Toner 200ml
Details: The discount is not applied at checkout.
```

Expected: the report ID starts with `MS-`, and `Priority` is `Urgent`.

---

## Exercise 3 - Add an optional direct Outlook connector

This is the direct-connector comparison. The agent calls Office 365 Outlook from the topic without a reusable workflow.

### Task 3.1 - Add the connector

1. Open **Tools** > **Add a tool**.
2. Select **Office 365 Outlook** > **Send an email (V2)**.
3. Create or select the approved training connection.
4. Set **When this tool may be used** to **Only when referenced by topics or agents**.
5. Select **Save**.

### Task 3.2 - Add Global email values

In `Report a store issue`, add two **Set a variable value** nodes. For `Global.EmailSubject` and `Global.EmailBody`, open **Variable properties**, set **Usage** to **Global**, and set **To value** to **Formula**. Paste only the right-hand expression below into each node; `Global.Name =` is not part of the executable Formula field.

```powerfx
"[Store Issue] " & Topic.ReportID & " - " & Topic.Priority &
" - Store " & Topic.StoreCode
```

```powerfx
"<p>A new store issue has been reported.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>Store:</b> " & Topic.StoreCode & "<br>" &
"<b>Issue type:</b> " & Text(Topic.IssueType) & "<br>" &
"<b>Product:</b> " & Topic.ProductName & "<br>" &
"<b>Details:</b> " & Topic.IssueDetails & "</p>"
```

### Task 3.3 - Call the connector

1. Add **Send an email (V2)** below the Global variables.
2. Set:

   | Input | Value |
   |---|---|
   | To | Your approved training mailbox or an approved `example.invalid` test mailbox |
   | Subject | `Global.EmailSubject` |
   | Body | `Global.EmailBody` |

3. Select **Save**, start a new test session, and run the urgent case.
4. Verify the mailbox only if the approved connection permits delivery.

> [!NOTE]
> If the Outlook connector is unavailable, leave the summary in chat and record this exercise as **not run**. Do not claim an email was sent.

---

## Exercise 4 - Workflow 1: notify as an agent tool

### Task 4.1 - Create the workflow

1. Open **Tools** > **+ Add a tool** > **Agent flow**.
2. Confirm the trigger and response action:

   ```text
   When an agent calls the flow
   -> (notification action)
   -> Respond to the agent
   ```

3. In the trigger, add these inputs:

   | Name | Type | Description for AI |
   |---|---|---|
   | `ReportID` | Text | Unique report ID beginning with MS- |
   | `StoreCode` | Text | Store code such as S012 |
   | `Priority` | Text | Urgent or Standard |
   | `Summary` | Text | One or two sentence issue summary |
   | `NeedsFollowUp` | Boolean | True when a human follow-up is required |
   | `EstimatedImpact` | Number | Fictional estimated impact in units |

4. Select **Save draft**.
5. On **Overview** > **Details**, set:

   ```text
   Flow name: Notify Mega Sale Operations
   Description: Posts a complete Retail store issue to the approved training channel.
   ```

6. Select **Save**.

### Task 4.2 - Add the Teams action

1. Open **Designer**.
2. Between the trigger and response, add **Microsoft Teams** > **Post message in a chat or channel**.
3. Select the approved training Team and channel only.
4. For **Message**, enter:

   ```text
   {ReportID} | {Priority} | Store {StoreCode}
   {Summary}
   Follow-up required: {NeedsFollowUp}
   Estimated impact: {EstimatedImpact}
   ```

5. Replace the placeholders with the matching **Dynamic content** from the trigger.
6. In **Respond to the agent**, add output `NotificationResult` as Text:

   ```text
   The issue notification was sent to the approved training channel.
   ```

7. Select **Save draft**, then **Publish**. Confirm the flow is **Ready**.

> [!IMPORTANT]
> The response action is synchronous. The workflow must complete and respond within the platform's response limit (100 seconds). Do not replace it with an asynchronous-only response.

### Task 4.3 - Add it to the agent

1. Open the agent > **Tools** > **+ Add a tool** > **Flow**.
2. Select `Notify Mega Sale Operations` > **Add and configure**.
3. Set:

   | Setting | Value |
   |---|---|
   | When this tool may be used | Agent may use this tool at any time |
   | Ask the end user before running | Yes |
   | Inputs > Fill using | Dynamically fill with AI |
   | After running | Write the response with generative AI |

4. Select **Save**.

### Task 4.4 - Reference the tool in instructions

Open **Overview** > **Instructions** and add:

```text
# Notification tool
- Use the /Notify Mega Sale Operations tool after the report is complete
  when the user explicitly asks for notification or Priority is Urgent.
- Ask for confirmation before the tool runs.
- Do not infer a destination; the approved destination is configured in the flow.
```

Use `/` to insert the real tool reference instead of typing the slash and tool name as plain text. Select **Save** and start a new test session.

Test:

```text
Report a checkout discount issue at S012 for product HydraGlow Hydrating Toner 200ml. Details: the discount is not applied at checkout. Notify operations.
```

Confirm the action sequence shows the workflow and the approved Teams channel receives the fictional report. Start a fresh chat for every test.

---

## Exercise 5 - Workflow 2: write the Excel tracker from a topic

### Task 5.1 - Upload the tracker

1. Open OneDrive and upload [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx).
2. Open it in Excel and confirm:
   - worksheet: `StoreIssues`
   - table: `StoreIssuesTable`
   - columns: `ReportID`, `CreatedAt`, `StoreCode`, `IssueType`, `ProductName`, `Priority`, `Details`, `OwnerEmail`, `Status`
3. Close the workbook.

### Task 5.2 - Create the workflow

1. In Copilot Studio, open **Tools** > **+ Add a tool** > **Agent flow**.
2. Confirm `When an agent calls the flow` and `Respond to the agent`.
3. Add:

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

4. Name the flow:

   ```text
   Write Store Issue
   ```

5. Select **Save**.

### Task 5.3 - Add the Excel action

1. Add **Excel Online (Business)** > **Add a row into a table**.
2. Select **OneDrive for Business**, **OneDrive**, the uploaded workbook, and `StoreIssuesTable`.
3. Map the trigger inputs to the matching columns.
4. Set values that don't come from the user directly:

   | Column | Value |
   |---|---|
   | CreatedAt | `utcNow()` |
   | OwnerEmail | An approved training value such as `retail-ops@example.invalid` |
   | Status | `Open` |

5. Before the Excel action, add **Initialize variable** named `TrackerResult` with Type **String** and an empty value. Add a second String variable named `Validation`.
6. Add a condition after both variables: `UserConfirmed` is equal to `true`.
7. In the **No** branch:
   - Add **Set variable** `TrackerResult` to `The report was not written because the user did not confirm.`
   - Add **Set variable** `Validation` to `No row was added.`
   - Do not add an Excel action.
8. Move the Excel **Add a row into a table** action into the **Yes** branch. After it succeeds, add:
   - **Set variable** `TrackerResult` to `The confirmed report was added to StoreIssuesTable.`
   - **Set variable** `Validation` to `One row was added.`
9. After the condition branches converge, configure the existing **Respond to the agent** action with two Text outputs:
   - `TrackerResult` = the `TrackerResult` variable
   - `Validation` = the `Validation` variable

Both branches now return populated outputs; the No branch cannot imply that a row was added.

### Task 5.4 - Prepare all topic values before adding the tool

1. Select **Save draft** > **Publish**.
2. Open `Report a store issue`.
3. After the summary, add a Boolean question:

   ```text
   Would you like me to add this report to the training issue tracker?
   ```

4. Save the response as `UserConfirmed`.
5. Add another question:

   ```text
   How many units might be affected? Enter 0 if unknown.
   ```

6. Identify **Number** and save as `EstimatedUnits`.
7. Select **Save**. The report variables, `UserConfirmed`, and `EstimatedUnits` now exist before tool registration or binding.

### Task 5.5 - Add, bind, and call the topic-only tool

1. Open the agent > **Tools** > **+ Add a tool** and add `Write Store Issue`.
2. Configure it:

   | Setting | Value |
   |---|---|
   | When this tool may be used | Only when referenced by topics or agents |
   | Ask the end user before running | No (the topic already asks for explicit confirmation) |
   | Fill using | Custom value for each input |

3. Select **Save**.
4. Reopen `Report a store issue` and add **Add a tool** > `Write Store Issue` below the two new questions.
5. In that topic action, bind each input so the values are resolved only after the questions complete:

   | Tool input | Source |
   |---|---|
   | `ReportID` | `Topic.ReportID` |
   | `StoreCode` | `Topic.StoreCode` |
   | `IssueType` | `Topic.IssueType` |
   | `ProductName` | `Topic.ProductName` |
   | `Priority` | `Topic.Priority` |
   | `Details` | `Topic.IssueDetails` |
   | `UserConfirmed` | `Topic.UserConfirmed` |
   | `EstimatedUnits` | `Topic.EstimatedUnits` |

6. If the choice is not accepted as Text, configure `IssueType` with:

   ```powerfx
   Text(Topic.IssueType)
   ```

   Agent workflow inputs support only String/Text, Number, and Boolean.
7. In the tool action's **Outputs**, save the `TrackerResult` output as `Topic.TrackerResult` and the `Validation` output as `Topic.TrackerValidation`.
8. Add a final **Message**:

   ```text
   {Topic.TrackerResult}
   {Topic.TrackerValidation}
   ```

9. Select **Save**, start a new test, and choose **Yes**. Confirm one row appears in `StoreIssuesTable` and the final message uses the success output. Repeat with **No**; confirm no row is added and the final message uses the No-branch output.

---

## Exercise 6 - Validate and compare

Run each scenario in a fresh test session.

| Test | Expected |
|---|---|
| Discount not applied | `Priority = Urgent`; notification flow can run after confirmation |
| Price label error | `Priority = Urgent` |
| Out of stock | `Priority = Standard` |
| Confirm tracker = No | No Excel row is added; no success claim |
| Confirm tracker = Yes | One row with a complete `ReportID`, `Priority`, and issue fields |
| Knowledge-only question | No workflow runs; answer cites uploaded documents |
| Connector unavailable | Summary stays in chat; missing integration is explicitly unverified |

Keep **Track between topics** on while testing the topic-to-workflow route. Open the **activity map** for the generative tool route.

---

## Review checklist

| Outcome | Done |
|---|---|
| Issue report collects all four source fields and generates an `MS-` report ID | [ ] |
| Price/discount issues are Urgent; other issues are Standard | [ ] |
| Direct Outlook connector is compared with a reusable agent flow | [ ] |
| `Notify Mega Sale Operations` is selected by the agent and responds synchronously | [ ] |
| `Write Store Issue` is explicitly called from the topic with Custom values | [ ] |
| Text, Number, and Boolean values reach the flow correctly | [ ] |
| Excel receives one row after confirmation and no row after cancellation | [ ] |
| No blocked integration is falsely reported as successful | [ ] |

## Cleanup

Delete only lab resources you created in this training session:

1. Remove the lab tools from the agent.
2. Delete the two lab workflows.
3. Remove the uploaded test workbook from OneDrive.
4. Delete the agent if the instructor no longer needs it.

Use exact resource IDs or resource names shown in your own training environment. Do not delete shared or production resources.
