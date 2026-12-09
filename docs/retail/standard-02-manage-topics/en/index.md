---
layout: default
title: Standard 02 - Topics and HR Leave Pre-check (English)
lang: en
---

# Standard 02 - Topics and HR Leave Pre-check (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Continue the single agent from Standard 01:

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

Do not create a new HR agent. You first move this retained agent from public access to Microsoft authentication and publish that change. Only after the authenticated version is published do you add the authorized `Employee-Leave-and-Benefits-Guide.pdf`.

You then add:

- An exact `StoreCode` entity for the 50 valid stores, S101-S150
- A `LeaveType` closed-list entity
- An **Employee Context** topic with `Global.Role` and `Global.StoreCode`
- A **Leave pre-check** topic with date rules and policy guidance
- An **Adaptive Card** result
- An optional Outlook email using topic-scoped variables

- **Track:** Standard harness, Classic Experience, module M02
- **Official lab:** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **Estimated time:** 90-105 minutes
- **Level:** 200

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | The Standard 01 **Mega Sale Operations Agent** with schema `megasaleops` |
| [ ] | Copilot Studio Classic Experience in the same environment and solution |
| [ ] | File: [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) |
| [ ] | Outlook mailbox only if you perform the optional email exercise |

Open **Mega Sale Operations Agent** and confirm the exact name and schema before continuing.

---

## Exercise 1 - Authenticate before adding company knowledge

### Task 1.1 - Switch the retained agent to Microsoft authentication

1. In the agent, select **Settings** > **Security** > **Authentication**.
2. Select **Authenticate with Microsoft**.
3. Select **Save**, then select **Save** again if prompted.
4. Close **Settings**.

### Task 1.2 - Publish the security change before uploading the PDF

1. Select **Publish**, then confirm **Publish**.
2. Wait for the publication confirmation.
3. Confirm that the anonymous Demo website is no longer the access path for this agent.

This order is required. The HR document is company knowledge, so it must not be added while the previously published version still allows anonymous access.

### Task 1.3 - Add the authorized HR guide

1. Open **Knowledge** > **+ Add knowledge**.
2. Select **Upload file** and upload `Employee-Leave-and-Benefits-Guide.pdf`.
3. Select **Add to agent**.
4. Wait until the file status is **Ready**. Continue with system topics and entities while indexing runs.

### Task 1.4 - Extend the main-agent instructions

Open **Overview** > **Instructions** and append:

```text
# HR Policy and Leave
- Answer leave and benefits questions only from Employee-Leave-and-Benefits-Guide.pdf.
- When citing authorized Retail files, ignore page header and footer banners and cite only the substantive body content.
- Use the /Leave pre-check topic when the user wants to check dates, eligibility, or readiness before submission.
- Do not claim to access a personal leave balance or to approve or submit a leave request.
- Direct the user to MyHR for submission and current balance.

# Source and Action Separation
- Knowledge answers questions; topics perform structured collection and deterministic checks.
- Never say an action succeeded until the relevant topic or tool has actually completed.
```

Save. The `/Leave pre-check` reference is inserted again after the topic exists in Exercise 5.

### Task 1.5 - Test cited policy answers

Start a new test session for each prompt.

| Prompt | Expected result |
|---|---|
| `How many days of marriage leave do I get?` | **5 days** of paid marriage leave within 3 months of registration, with a citation |
| `How much notice is required for 3 or more consecutive days of leave?` | At least **2 weeks** before the first day |
| `Can store staff take annual leave between 28 November and 7 December?` | Not normally; an exception requires Area Manager approval |
| `What is my current leave balance?` | The agent points to MyHR and does not invent a balance |

Select one citation and confirm it opens the HR guide.

---

## Exercise 2 - Manage system topics

### Task 2.1 - Disable Escalate

1. Open **Topics** > **System**.
2. Set **Escalate** to **Off** because this agent has no live-agent handoff.
3. Save.

### Task 2.2 - Update Conversation Start

Open **Conversation Start** and replace the message with:

```text
Hi, I'm the Mega Sale Operations Agent. Ask me about approved retail policies, or say "I want to check my leave" to run a pre-check before you submit in MyHR.
```

Save and start a fresh session to confirm the greeting.

---

## Exercise 3 - Create exact entities

### Task 3.1 - Create the StoreCode regex entity

1. Open **Settings** > **Entities** > **Add an entity** > **New entity** > **Regular expression (regex)**.
2. Name the entity:

   ```text
   StoreCode
   ```

3. Use this description:

   ```text
   A valid Tailwind Traders store code from S101 through S150.
   ```

4. Enter this exact pattern:

   ```text
   ^S(10[1-9]|1[1-4][0-9]|150)$
   ```

5. Select **Save**.

Validation is intentionally exact:

| Input | Result |
|---|---|
| `S101`, `S125`, `S150` | Valid |
| `S100`, `S151`, `S099` | Invalid |
| `s101`, `Store S101` | Invalid |

### Task 3.2 - Create the LeaveType closed-list entity

1. Add a **Closed list** entity named `LeaveType`.
2. Add:

| List item | Synonyms |
|---|---|
| `Annual leave` | `vacation`, `PTO` |
| `Personal leave` | `personal day` |
| `Sick leave` | `sick day`, `medical leave` |
| `Marriage leave` | `wedding leave` |
| `Bereavement leave` | `funeral leave`, `compassionate leave` |
| `Other` | — |

3. Turn **Smart matching** on, save, and close **Settings**.

---

## Exercise 4 - Build Employee Context

### Task 4.1 - Create the redirected topic

1. Open **Topics** > **+ Add a topic** > **From blank**.
2. Name the topic:

   ```text
   Employee Context
   ```

3. In **Details**, set the description and trigger behavior to **It's redirected to**.
4. Add a question:
   - Message: `What's your role?`
   - Identify: **Multiple choice options**
   - Choices: `Store staff`, `Head office`
   - Save response as `Role`
5. Add a condition for `Role = Store staff`.
6. In that branch, ask:

   ```text
   What's your store code? (S101-S150)
   ```

7. Identify the custom **StoreCode** entity and save the response as `StoreCode`.

### Task 4.2 - Configure retry and missing-value behavior

1. Open **Properties** for both questions.
2. Keep **Skip behavior** set to **Allow question to be skipped**.
3. For the store-code question, keep **Repeat up to 2 times** and customize the retry:

   ```text
   Enter one valid store code from S101 through S150, for example S101 or S150.
   ```

4. For **Action if no entity found**, select **Set variable to empty (no value)**.
5. After the role question, if `Global.Role` is blank, show:

   ```text
   I couldn't confirm your role. Please restart the pre-check.
   ```

6. End all topics in that branch.
7. If the role is Store staff and `Global.StoreCode` is blank, show:

   ```text
   I couldn't confirm a valid store code. Please check it and restart.
   ```

8. End all topics in that branch.

### Task 4.3 - Share only the employee context

1. Open **Variables**.
2. Move `Role` and `StoreCode` from **Topic** to **Global**.
3. Confirm that all other leave-request fields remain topic-scoped.

| Variables | Scope |
|---|---|
| `Role`, `StoreCode` | Global for this conversation |
| `LeaveType`, dates, calculated results, and email variables | Topic for one pre-check |

This Global context is separate from the independent `Topic.StoreCode` used by the issue-report topic in Standard 04.

---

## Exercise 5 - Build Leave pre-check

### Task 5.1 - Create the topic

1. Open **Topics** > **+ Add a topic** > **From blank**.
2. Name it:

   ```text
   Leave pre-check
   ```

3. For the model description, use:

   ```text
   Use when the user wants to check leave dates, eligibility, or request readiness before submitting in MyHR.
   ```

4. Keep the trigger as **The agent chooses**.
5. Add a message:

   ```text
   Let's run a leave pre-check before you submit in MyHR.
   ```

6. Add **Go to another topic** > **Employee Context**.

### Task 5.2 - Collect the request

Add three questions:

| Message | Identify | Save as |
|---|---|---|
| `What type of leave?` | **LeaveType** closed-list entity | `Topic.LeaveType` |
| `What's the first day of your leave?` | **Date and time** | `Topic.StartDate` |
| `What's the last day of your leave?` | **Date and time** | `Topic.EndDate` |

### Task 5.3 - Add calculations

Add **Set a variable value** nodes in this order. Put each expression in the formula field:

```powerfx
Date(Year(Topic.StartDate), 11, 28)
```

Save as `Topic.RestrictionStart`.

```powerfx
Date(Year(Topic.StartDate), 12, 7)
```

Save as `Topic.RestrictionEnd`.

```powerfx
DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
```

Save as `Topic.LeaveDays`.

```powerfx
DateDiff(Today(), Topic.StartDate, TimeUnit.Days)
```

Save as `Topic.NoticeDays`.

```powerfx
If(
    Topic.NoticeDays <= 0,
    0,
    Sum(
        Sequence(Min(Topic.NoticeDays, 50000), 0),
        If(
            Weekday(
                DateAdd(Today(), Value, TimeUnit.Days),
                StartOfWeek.Monday
            ) <= 5,
            1,
            0
        )
    )
)
```

Save as `Topic.WorkingNoticeDays`.

```powerfx
Topic.StartDate <= Topic.RestrictionEnd &&
Topic.EndDate >= Topic.RestrictionStart
```

Save as `Topic.InRestriction`.

`WorkingNoticeDays` counts Monday-Friday from the submission day, inclusive, to the leave start day, exclusive. It does not use a holiday calendar.

### Task 5.4 - Validate date order

Add a condition where `Topic.LeaveDays < 1`. In that branch, send:

```text
The last day is earlier than the first day. Please restart and check the dates.
```

Then end the current topic.

### Task 5.5 - Evaluate the restriction result

Initialize `Topic.RestrictionResult` to `""`, then use these ordered branches:

| Branch | Condition | Value |
|---|---|---|
| 1 | Leave type is Sick leave **or** Bereavement leave | `OK: Sick and bereavement leave are not limited by the Mega Sale restriction.` |
| 2 | `InRestriction = true`, `Global.Role = Store staff`, and leave type is Annual leave **or** Personal leave | `Warning: Your leave dates are within 28 Nov-7 Dec. Store staff need Area Manager approval for annual or personal leave.` |
| 3 | `InRestriction = true`, `Global.Role = Store staff`, and leave type is neither Annual leave nor Personal leave | `OK: Your leave dates are within 28 Nov-7 Dec, but this leave type does not require the store Area Manager approval.` |
| 4 | `InRestriction = true` and `Global.Role = Head office` | `Warning: Your leave dates are within 28 Nov-7 Dec. Head office needs department head approval.` |
| Default | Other | `OK: Your leave dates are outside the Mega Sale restriction period.` |

### Task 5.6 - Evaluate the notice result

Initialize `Topic.NoticeResult` to `""`, then use:

| Branch | Condition | Value |
|---|---|---|
| 1 | Sick leave or Bereavement leave | `OK: Sick and bereavement leave don't need advance notice.` |
| 2 | 1-2 days and `WorkingNoticeDays < 3` | `Warning: Leave of 1-2 days needs at least 3 Monday-Friday working days notice.` |
| 3 | 3+ days and `NoticeDays < 14` | `Warning: Leave of 3 or more days needs at least 2 weeks notice.` |
| Default | Other | `OK: Notice period meets policy.` |

---

## Exercise 6 - Show an Adaptive Card

Add an **Adaptive Card** message at the end of **Leave pre-check**. Switch it to **Formula** and enter:

```powerfx
{
    type: "AdaptiveCard",
    version: "1.5",
    body: [
        {
            type: "TextBlock",
            size: "Medium",
            weight: "Bolder",
            text: "Leave pre-check result"
        },
        {
            type: "FactSet",
            facts: [
                { title: "Role", value: Text(Global.Role) },
                { title: "Store", value: If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) },
                { title: "Leave type", value: Text(Topic.LeaveType) },
                { title: "Dates", value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)" }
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
            text: "Next step: submit your leave request in MyHR."
        }
    ]
}
```

---

## Exercise 7 - Route and test the topic

### Task 7.1 - Insert the real topic reference

1. Open **Overview** > **Instructions**.
2. In the HR instruction, replace the typed `Leave pre-check` text with a `/` reference to the actual topic.
3. Save.

### Task 7.2 - Test validation and reuse

Start each case with:

```text
I want to check my leave
```

| Case | Answers | Expected |
|---|---|---|
| Store staff, restriction period | Store staff, `S101`, Annual leave, 2-4 December next year | Warning for Area Manager approval |
| Head office, restriction period | Head office, Annual leave, same dates | Department-head warning and `N/A (head office)` |
| Sick leave, restriction period | Store staff, `S150`, Sick leave, same dates | Both results begin with `OK` |
| Invalid lower boundary | Store staff, `S100` each retry | Retry then controlled end |
| Valid upper boundary | Store staff, `S150` | Pre-check completes |
| Wrong date order | 4 December to 2 December next year | Date-order message |
| Same conversation, second pre-check | Run the Store staff case, then say `I want to check my leave` again | Role and StoreCode are skipped in the same session |

Start a new session to verify that Employee Context asks again.

---

## Exercise 8 (optional) - Compare Outlook as a direct connector

Skip this exercise if the approved connection is unavailable; the Adaptive Card remains complete.

### Task 8.1 - Add the Outlook tool

1. Open **Tools** > **+ Add a tool** > **Office 365 Outlook** > **Send an email (V2)**.
2. Select the approved mailbox connection.
3. Set **When this tool may be used** to **Only when referenced by topics or agents**.
4. Save.

### Task 8.2 - Ask for confirmation and prepare topic variables

At the end of **Leave pre-check**, add a Boolean question:

```text
Would you like me to send this pre-check summary to your mailbox?
```

Save as `Topic.SendLeaveEmail`. In the Yes branch, create:

```powerfx
"[Leave pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " & Text(Global.Role)
```

as `Topic.LeaveEmailSubject`.

Create `Topic.LeaveEmailBody`:

```powerfx
"<p>Leave pre-check completed.</p>" &
"<p><b>Role:</b> " & Text(Global.Role) & "<br>" &
"<b>Store:</b> " & If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) & "<br>" &
"<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
"<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
"<b>Restriction:</b> " & Topic.RestrictionResult & "<br>" &
"<b>Notice:</b> " & Topic.NoticeResult & "</p>"
```

### Task 8.3 - Call and verify Outlook

1. Add **Send an email (V2)** in the Yes branch.
2. Set **To** to `System.User.Email`, **Subject** to `Topic.LeaveEmailSubject`, and **Body** to `Topic.LeaveEmailBody`.
3. After the connector succeeds, show:

   ```text
   The pre-check summary email was sent to your mailbox.
   ```

4. In the No branch, show:

   ```text
   No email was sent. Your result remains in the chat.
   ```

Test both paths and check the mailbox only for the Yes path. Never report a send from this exercise unless the connector returned success.

---

## Validate and retain

| Check | Done |
|---|---|
| The existing `megasaleops` agent was not replaced | [ ] |
| **Authenticate with Microsoft** was published before the HR PDF was added | [ ] |
| HR answers cite the guide | [ ] |
| `StoreCode` uses `^S(10[1-9]\|1[1-4][0-9]\|150)$` | [ ] |
| `LeaveType` is a closed list with Smart matching | [ ] |
| Employee Context is redirect-only and shares `Global.Role` plus `Global.StoreCode` | [ ] |
| Restriction and notice calculations pass the expected cases | [ ] |
| Adaptive Card 1.5 renders in chat | [ ] |
| Optional Outlook uses topic-scoped `LeaveEmail*` values and truthful outcomes | [ ] |
| **Mega Sale Operations Agent**, topics, entities, and HR knowledge remain | [ ] |

In [Standard 03](../../standard-03-manage-knowledge/en/index.md), you continue this agent with the 1,500-row product catalog and Retail operating documents.
