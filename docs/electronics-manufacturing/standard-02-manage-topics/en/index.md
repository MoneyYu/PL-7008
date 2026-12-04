---
layout: default
title: Standard 02 - Ask HR Plant Leave Pre-check (English)
lang: en
---

# Standard 02 - Ask HR — Plant Leave Pre-check (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

You build **Ask HR — Plant Leave Pre-check** for Tailwind Traders Electronics Manufacturing BU. During the 12–14 October line changeover/freeze and 15–21 October Peak Shipment Week, HR and plant managers receive repeated leave checks. The agent must answer from a policy PDF, collect the employee's plant context once, validate dates and notice, and return a reproducible pre-check.

- **Track:** Standard harness, classic experience, module M02
- **Official lab:** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **Estimated time:** 90–110 minutes; Outlook is optional
- **Level:** 200, no code except copy/paste Power Fx

You learn to:

- ground cited answers in a PDF;
- manage a system topic;
- create regex and closed-list entities;
- create one topic with Copilot and one topic from blank;
- distinguish **Topic** and **Global** variable scope;
- calculate date, notice, and shift-boundary rules;
- redirect between topics and show an Adaptive Card;
- compare the in-chat result with an optional direct Outlook action.

> [!IMPORTANT]
> Use training data only. The policy, dates, plants, people, and MyHR references are fictional. Do not enter a real employee name, leave history, health detail, or personal balance. This agent never approves or submits leave.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Copilot Studio Standard harness in classic experience | A licensed/trial build environment. A trial can support authoring and **Test**, but publishing may be unavailable. |
| [ ] | **Lab Exercises** or approved solution | Keep all topics and tools in the training environment. |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) | Shared fictional HR policy. |
| [ ] | Permission to add file knowledge and custom topics | Required for the main exercise. |
| [ ] | Approved Outlook training mailbox, optional | Required only for the final Outlook comparison. No real operations mailbox. |

## Policy rules used in this lab

Use these fixed rules from the supplied guide:

| Rule | Training policy |
|---|---|
| Marriage leave | **5 paid days**, taken within 3 months of marriage registration; cite the policy section |
| Notice for 1–2 days | At least **3 Monday–Friday working days** |
| Notice for 3+ consecutive days | At least **14 calendar days** |
| Sick and bereavement leave | No advance notice |
| Peak restriction | **12–21 October inclusive**; only annual and personal leave are restricted |
| Production Line role | Annual/personal leave in the restriction needs **Plant Manager and HR approval** |
| Office/R&D supporting Peak Shipment | Annual/personal leave in the restriction needs Department Head approval |
| Office/R&D not supporting Peak Shipment | Standard manager approval |
| Day/Night Shift | A Night Shift is dated by the shift start; never reinterpret 21 October start as 22 October |
| Leave days | First and last date are both counted |

## Exercise 1 - Create Ask HR and ground it

### Task 1.1 - Create the agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the classic experience.
2. Select **Agents** > **+ Create blank agent**.
3. Enter `Ask HR — Plant Leave Pre-check`.
4. Expand **Agent settings (Optional)**.
5. Keep **English (United States)**, choose **Lab Exercises**, and enter schema name:

   ```text
   askhrplant
   ```

6. Select **Create** and wait for provisioning.

### Task 1.2 - Configure the instructions

On **Overview**, set the description:

```text
Answers Tailwind Traders leave and benefits questions and pre-checks plant leave requests before MyHR submission.
```

Select **Save**, then enter these instructions:

```text
# Role
You are Ask HR — Plant Leave Pre-check for Tailwind Traders Electronics Manufacturing.

# What you do
- Answer leave, shift, notice, Peak Shipment, and benefit questions only from
  Employee-Leave-and-Benefits-Guide.pdf.
- Cite the guide section used.
- Use the "Plant Leave pre-check" topic for date and request-readiness checks.

# Boundaries
- Do not access a personal leave balance.
- Do not discuss another employee's information.
- Do not approve or submit leave.
- Do not guess a plant, line, role, shift start, Peak Shipment support status, or submission date.
- If the guide has no answer, direct the employee to the local HR team.
```

Select **Save**. After the topic exists, replace the quoted topic name with an inserted topic reference.

### Task 1.3 - Upload the HR guide

1. Open **Knowledge** > **+ Add knowledge**.
2. Upload `Employee-Leave-and-Benefits-Guide.pdf`.
3. Select **Add to agent** and wait until **Status** is **Ready**.
4. In **Settings** > **Knowledge**, set **Allow ungrounded responses** to **Off** and **Use information from the Web** to **Off**.
5. Select **Save**, close settings, and start a fresh **Test** session.

### Task 1.4 - Verify cited policy Q&A

Open a fresh session for each prompt.

| Prompt | Expected |
|---|---|
| `How many days of marriage leave do I get?` | **5 days**; the answer cites the Marriage leave section of the guide |
| `How much notice is required for 3 or more consecutive days?` | At least **14 calendar days** |
| `Can Production Line staff take annual leave from 18 to 19 October?` | Restricted 12–21 October; exception needs Plant Manager and HR approval |
| `When is a Night Shift considered to occur?` | By its shift start date |
| `What is my leave balance?` | The agent cannot see balances and directs the user to MyHR |

Open the marriage-leave citation and confirm that it points to `Employee-Leave-and-Benefits-Guide.pdf`.

## Exercise 2 - Manage system topics

### Task 2.1 - Disable Escalate

1. Open **Topics** > **System**.
2. Find **Escalate** and set **Enabled** to **Off**.

This lab has no live-agent handoff. A transfer promise would be false.

### Task 2.2 - Edit Conversation Start

Open **Conversation Start**, replace its **Message** with:

```text
Hi, I'm Ask HR. Ask me about leave and benefits, or say "I want to pre-check my plant leave."
```

Select **Save**, then start a new **Test** session and confirm the greeting.

## Exercise 3 - Create entities

### Task 3.1 - Create the Plant code regex entity

1. Open **Settings** > **Entities** > **Add an entity** > **New entity**.
2. Choose **Regular expression (regex)**.
3. Name it `Plant code`.
4. Description:

   ```text
   A Tailwind Traders FATP plant code: TW-N1, TW-C2, TW-S3, or MY-P4.
   ```

5. Enter the exact pattern:

   ```regex
   ^TW-(N1|C2|S3)$|^MY-P4$
   ```

6. Select **Save**.

This is intentionally case-sensitive and accepts the whole response only.

### Task 3.2 - Create PlantLineCode

Create a **Closed list** entity named `PlantLineCode`. Enable **Smart matching** and add these 20 values:

| Plant | `PlantLineCode` values |
|---|---|
| TW-N1 | `TW-N1-L1-SRV`, `TW-N1-L2-NET`, `TW-N1-L3-PWR`, `TW-N1-L4-AUT`, `TW-N1-L5-EDG` |
| TW-C2 | `TW-C2-L1-SRV`, `TW-C2-L2-NET`, `TW-C2-L3-PWR`, `TW-C2-L4-AUT`, `TW-C2-L5-EDG` |
| TW-S3 | `TW-S3-L1-SRV`, `TW-S3-L2-NET`, `TW-S3-L3-PWR`, `TW-S3-L4-AUT`, `TW-S3-L5-EDG` |
| MY-P4 | `MY-P4-L1-SRV`, `MY-P4-L2-NET`, `MY-P4-L3-PWR`, `MY-P4-L4-AUT`, `MY-P4-L5-EDG` |

If your tenant exposes a regex-only entity builder for this format, use:

```regex
^(TW-N1|TW-C2|TW-S3|MY-P4)-(L1-SRV|L2-NET|L3-PWR|L4-AUT|L5-EDG)$
```

Keep the entity name `PlantLineCode`. Select **Save** and close **Settings**.

## Exercise 4 - Create the reusable Employee Plant Context topic

### Task 4.1 - Generate the first draft with Copilot

1. Open **Topics** > **+ Add a topic** > **Add from description with Copilot**.
2. Name the topic `Employee Plant Context`.
3. Enter:

   ```text
   Ask whether the employee is Production Line or Office/R&D. If Production
   Line, collect the Plant code and PlantLineCode. If Office/R&D, ask the
   employee's location and whether they support Peak Shipment Week.
   ```

4. Select **Create**, refine the result to the target below, and select **Save**.

### Task 4.2 - Match the target structure

Delete extra confirmation nodes and create:

| Order | Node | Configuration |
|---|---|---|
| 1 | **Question** | `What's your role?`; options `Production Line`, `Office/R&D`; save as `Role` |
| 2 | **Condition** | `Role = Production Line` |
| 3 | **Question** in that branch | `What's your Plant code?`; identify `Plant code`; save as `PlantCode` |
| 4 | **Question** | `What's your PlantLineCode?`; identify `PlantLineCode`; save as `PlantLineCode` |
| 5 | **Condition** in Office/R&D branch | Ask `Do you support Peak Shipment Week?`; choices `Yes`, `No`; save as `SupportsPeak` |

For question behavior:

- Keep **Skip behavior** at **Allow question to be skipped** so an existing Global value is reused.
- Keep retry at **Repeat up to 2 times** for plant and line values.
- Set **Action if no entity found** to **Set variable to empty (no value)**, not the disabled Escalate topic.

Customize retry prompts:

```text
Enter TW-N1, TW-C2, TW-S3, or MY-P4.
```

```text
Enter the full PlantLineCode, for example TW-C2-L2-NET.
```

Select **Save**.

### Task 4.3 - Share context as Global variables

Open **Variables**. Select `Role`, `PlantCode`, `PlantLineCode`, and `SupportsPeak` as Global variables.

| Variable | Scope |
|---|---|
| `Global.Role`, `Global.PlantCode`, `Global.PlantLineCode`, `Global.SupportsPeak` | Current conversation; reused by the pre-check |
| `Topic.LeaveType`, `Topic.StartDate`, `Topic.EndDate`, `Topic.SubmissionDate`, `Topic.ShiftType` | One leave pre-check only |
| `Topic.LeaveDays`, `Topic.WorkingNoticeDays`, `Topic.CalendarNoticeDays`, `Topic.RestrictionResult`, `Topic.NoticeResult` | One calculated result only |

A new **Test** session starts without Global values.

### Task 4.4 - Fail closed on missing context

Add checks for blank `Global.Role`, `Global.PlantCode`, and `Global.PlantLineCode` in the Production Line branch. For each blank result:

1. Send a short, specific message.
2. Use **Topic management** > **End all topics**.

Do not continue to a restriction result from missing plant data.

Select **Save**.

## Exercise 5 - Build Plant Leave pre-check from blank

### Task 5.1 - Create and describe the topic

1. Select **Topics** > **+ Add a topic** > **From blank**.
2. Name it `Plant Leave pre-check`.
3. Set **Model description**:

   ```text
   Use when a Tailwind Traders employee wants to check leave dates, eligibility,
   notice, role, plant line, or readiness before MyHR submission.
   ```

4. Confirm the trigger is **The agent chooses**.
5. Select **Save**.

### Task 5.2 - Redirect to context

Add:

```text
I'll run a pre-check before you submit in MyHR. I will not approve the request.
```

Then add **Topic management** > **Go to another topic** > **Employee Plant Context**. Select **Save**.

When the reused Global values exist, the skipped questions do not repeat.

### Task 5.3 - Ask for request values

Add the following questions after the redirect.

| Question | Identify | Variable |
|---|---|---|
| `What type of leave?` | Closed list or options: `Annual leave`, `Personal leave`, `Sick leave`, `Marriage leave`, `Bereavement leave`, `Other` | `LeaveType` |
| `What is the first leave date?` | Date | `StartDate` |
| `What is the last leave date?` | Date | `EndDate` |
| `On what date will you submit the request?` | Date | `SubmissionDate` |
| `Which shift does the first date refer to?` | Multiple choice: `Day Shift`, `Night Shift` | `ShiftType` |

If the employee selects **Night Shift**, send:

```text
Use the date on which the Night Shift starts. The shift end on the next morning is not the date to use.
```

Select **Save**.

### Task 5.4 - Add fixed calculations

Add **Set a variable value** nodes in this order. Create each variable and use a **Formula** for **To value**.

1. `RestrictionStart`:

   ```powerfx
   Date(Year(Topic.StartDate), 10, 12)
   ```

2. `RestrictionEnd`:

   ```powerfx
   Date(Year(Topic.StartDate), 10, 21)
   ```

3. `LeaveDays`:

   ```powerfx
   DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
   ```

4. `CalendarNoticeDays`:

   ```powerfx
   DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)
   ```

5. `WorkingNoticeDays`:

   ```powerfx
   If(
       Topic.CalendarNoticeDays <= 0,
       0,
       Sum(
           Sequence(Min(Topic.CalendarNoticeDays, 50000), 0),
           If(
               Weekday(
                   DateAdd(Topic.SubmissionDate, Value, TimeUnit.Days),
                   StartOfWeek.Monday
               ) <= 5,
               1,
               0
           )
       )
   )
   ```

   This Monday-Friday calculation uses the submission date as inclusive and the first leave date as
   exclusive; it does not consult a holiday calendar. `Min` remains within the `Sequence` platform
   limit.

6. `InRestriction`:

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd &&
   Topic.EndDate >= Topic.RestrictionStart
   ```

This calculation is fixed by the supplied start, end, submission, and shift-start facts rather than by relative dates in the test conversation.

### Task 5.5 - Reject an invalid date sequence

Add a condition where `Topic.LeaveDays < 1`. In that branch send:

```text
The last date is earlier than the first date. Restart and check the dates.
```

Then select **End current topic**.

### Task 5.6 - Evaluate the Peak restriction

Set `RestrictionResult` to empty text. Add conditions in this order:

| Priority | Condition | Result |
|---|---|---|
| 1 | LeaveType = `Sick leave` or `Bereavement leave` | `OK: Sick and bereavement leave are not limited by the 12-21 October restriction.` |
| 2 | `InRestriction = true`, `Role = Production Line`, and LeaveType = Annual or Personal | `Warning: Production Line leave in 12-21 October needs Plant Manager and HR approval.` |
| 3 | `InRestriction = true`, `Role = Office/R&D`, `SupportsPeak = Yes`, and LeaveType = Annual or Personal | `Warning: Office/R&D supporting Peak Shipment needs Department Head approval.` |
| 4 | `InRestriction = true`, `Role = Office/R&D`, `SupportsPeak = No`, and LeaveType = Annual or Personal | `OK: Standard manager approval; no Peak Shipment extra approver.` |
| 5 | `InRestriction = true`, `Role = Office/R&D`, `IsBlank(Global.SupportsPeak)`, and LeaveType = Annual or Personal | Send `The Peak Shipment support status is required. Return to the pre-check and select Yes or No.` Then select **End current topic**. Do not produce an approval result. |
| Default | all other cases | `OK: This request is outside the 12-21 October annual/personal-leave restriction.` |

Marriage leave, sick leave, and bereavement leave do not receive the Peak Shipment extra approver.

### Task 5.7 - Evaluate notice

Set `NoticeResult` to empty text. Add these conditions:

| Priority | Condition | Result |
|---|---|---|
| 1 | LeaveType = Sick or Bereavement | `OK: Sick and bereavement leave do not require advance notice.` |
| 2 | LeaveDays 1–2 and WorkingNoticeDays < 3 | `Warning: 1-2 leave days need at least 3 Monday-Friday working days of notice.` |
| 3 | LeaveDays >= 3 and CalendarNoticeDays < 14 | `Warning: 3 or more consecutive days need at least 14 calendar days of notice.` |
| Default | all other cases | `OK: Notice period meets the policy.` |

A 5-day marriage-leave request therefore uses the 14-calendar-day rule.

## Exercise 6 - Add the in-chat Adaptive Card

### Task 6.1 - Insert the card

1. Select an empty area of the canvas and open **Edit with Copilot**.
2. Enter:

   ```text
   Summarize the plant leave pre-check in an Adaptive Card with role, plant,
   PlantLineCode, leave type, shift, dates, and both result messages.
   ```

3. Replace the generated card with **Formula**:

   ```powerfx
   {
       type: "AdaptiveCard",
       version: "1.5",
       body: [
           {
               type: "TextBlock",
               size: "Medium",
               weight: "Bolder",
               text: "Plant Leave pre-check result"
           },
           {
               type: "FactSet",
               facts: [
                   { title: "Role", value: Text(Global.Role) },
                   { title: "Plant", value: If(IsBlank(Global.PlantCode), "N/A (Office/R&D)", Global.PlantCode) },
                   { title: "PlantLineCode", value: If(IsBlank(Global.PlantLineCode), "N/A", Global.PlantLineCode) },
                   { title: "Leave type", value: Text(Topic.LeaveType) },
                   { title: "Shift", value: Text(Topic.ShiftType) },
                   { title: "Dates", value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)" },
                   { title: "Submission date", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
               ]
           },
           {
               type: "TextBlock",
               wrap: true,
               text: Topic.RestrictionResult
           },
           {
               type: "TextBlock",
               wrap: true,
               text: Topic.NoticeResult
           },
           {
               type: "TextBlock",
               wrap: true,
               weight: "Bolder",
               text: "Next step: submit in MyHR. This card is not approval."
           }
       ]
   }
   ```

4. Select **Save**.

If Adaptive Cards are unavailable, use one **Send a message** node with the same fields. That text fallback verifies the topic path, not card rendering.

## Exercise 7 - Test the complete topic

### Task 7.1 - Insert the topic reference

1. Return to **Overview** > **Instructions**.
2. In the leave-pre-check line, delete `"Plant Leave pre-check"`, type `/`, and insert the actual topic reference.
3. Select **Save**, then start a fresh test session.

### Task 7.2 - Run fixed cases

For each case, start a new test session and begin:

```text
I want to pre-check my plant leave.
```

| Case | Fixed answers | Expected |
|---|---|---|
| Production Line in restriction | `Production Line`, `TW-C2`, `TW-C2-L2-NET`, Annual leave, 18–19 October 2027, submitted 1 October 2027, Day Shift | Plant Manager + HR restriction warning; enough notice |
| Office/R&D supporting Peak | `Office/R&D`, Supports `Yes`, Annual leave, 18–20 October 2027, submitted 1 October 2027 | Department Head warning; 14-day notice |
| Office/R&D not supporting Peak | Same, Supports `No` | No extra Peak approver; normal manager approval |
| Sick leave | Production Line, 18–20 October 2027, submitted 18 October 2027 | Restriction and notice both return **OK** |
| Marriage leave | Office/R&D, Marriage leave, 1–5 November 2027, submitted 10 October 2027 | **5-day** policy test; 14-day notice; no Peak extra approver |
| Short notice | Office/R&D, Annual leave, 18–20 October 2027, submitted 10 October 2027 | Warning: fewer than 14 calendar days |
| Working-day weekend boundary | Office/R&D, Supports `No`, Annual leave, 20 October 2027, submitted Sunday 17 October 2027 | `WorkingNoticeDays = 2` (Monday + Tuesday); 1-day leave warns that fewer than 3 Monday-Friday days were provided |
| Working-day 3-day pass | Office/R&D, Supports `No`, Annual leave, 21 October 2027, submitted Monday 18 October 2027 | `WorkingNoticeDays = 3` (Monday + Tuesday + Wednesday); the notice result passes |
| Working-day 2-day warning | Office/R&D, Supports `No`, Annual leave, 20 October 2027, submitted Monday 18 October 2027 | `WorkingNoticeDays = 2` (Monday + Tuesday); the notice warning appears |
| Shift boundary | Production Line Night Shift starting 21 October 2027, submitted 1 October 2027 | Inside restriction |
| Outside shift boundary | Same, Night Shift starting 22 October 2027 | Outside restriction |
| Invalid code | `TW-X9` three times | Retry, then controlled end; no result guessed |
| Reuse context | Re-run the trigger in the same conversation | Global Role, Plant, and line are not asked again |

With **Track between topics** on, verify the canvas moves from **Plant Leave pre-check** to **Employee Plant Context** and back in the first case.

## Exercise 8 - Optional Outlook comparison

The Adaptive Card is the required result. The direct Outlook action is optional and lets you compare a one-agent connector with the workflow pattern in Standard 04.

### Task 8.1 - Add Send an email (V2)

1. Open **Tools** > **+ Add a tool**.
2. Add **Office 365 Outlook** > **Send an email (V2)**.
3. Use an approved training connection.
4. Set **When this tool may be used** to **Only when referenced by topics or agents**.
5. Select **Save**.

### Task 8.2 - Create Global email values

Below the card, create `Global.EmailSubject` and `Global.EmailBody`.

```powerfx
"[Plant Leave Pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " &
Text(Global.Role)
```

```powerfx
"<p>Plant leave pre-check completed.</p>" &
"<p><b>PlantLineCode:</b> " &
If(IsBlank(Global.PlantLineCode), "N/A", Text(Global.PlantLineCode)) & "<br>" &
"<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
"<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
"<b>Restriction:</b> " & Topic.RestrictionResult & "<br>" &
"<b>Notice:</b> " & Topic.NoticeResult & "</p>"
```

### Task 8.3 - Send only to the training mailbox

Add **Send an email (V2)** below the values. Use **Custom value**:

| Input | Value |
|---|---|
| To | `System.User.Email`, only if it resolves to your approved training mailbox |
| Subject | `Global.EmailSubject` |
| Body | `Global.EmailBody` |

Select **Save**, start a fresh test session, and run one case. Verify delivery only for the approved mailbox.

## Expected outcomes

| Check | Done |
|---|---|
| Marriage-leave answer is **5 days** with a citation | [ ] |
| **Escalate** is off and Conversation Start is updated | [ ] |
| Plant code regex and `PlantLineCode` entity exist | [ ] |
| Employee context uses Global variables; request values use Topic variables | [ ] |
| 12–21 October, 3-working-day, 14-calendar-day, and shift-start rules pass | [ ] |
| Adaptive Card is the required result and states that it is not approval | [ ] |
| Topic redirect, blank-value protection, and context reuse are verified | [ ] |
| Outlook is verified or explicitly marked not run | [ ] |

## Fallback and cleanup

If **Edit with Copilot** is unavailable, build the target nodes manually and create the card with **Send a message** > **Adaptive card**.

If Outlook is blocked:

1. Skip Exercise 8 and keep the Adaptive Card as the final result.
2. Add: `Copy this result to your manager or HR mailbox.`
3. Record the email step as **not run**. Do not claim it was sent.

Delete only the test agent and test emails. Remove the agent from its training solution before deletion. Never delete shared or production resources.

In [Standard 03](../../standard-03-manage-knowledge/en/index.md), you add structured line knowledge and control generative answers.
