---
layout: default
title: Standard 02 - Ask HR EV Plant Leave Pre-check (English)
lang: en
---

# Standard 02 - Ask HR — EV Plant Leave Pre-check (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Build **Ask HR — EV Plant Leave Pre-check** for the fictional Tailwind Traders Automotive Manufacturing BU. Give cited HR answers, redirect to an employee-context topic, compute notice and Launch Ramp restrictions, and show a reproducible Adaptive Card in chat. Optionally compare that message with a confirmed Outlook send.

- **Track:** Standard harness, Copilot Studio classic experience, module M02
- **Official lab:** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **Estimated time:** 85–105 minutes, plus optional Outlook

> [!IMPORTANT]
> Use fictional roles and dates. Do not enter real names, IDs, personal balances, leave history, medical details, or production data. This pre-check is not approval, submission, legal guidance, or a plant operating decision. Use the actual approved HR process for real requests.

## Before you start

- Use a Microsoft Entra work or school account, an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), the **Standard harness** in classic experience, and the **Lab Exercises** solution or approved equivalent. A trial supports **Test**, not publishing.
- Download [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf). Check file knowledge, custom entities, topics, and Adaptive Cards are allowed. The optional send requires a verified training mailbox and allowed Outlook connection.
- Select **Save** for each configuration edit. After each save, start a new **Test** session before checking the change. This lab uses **Test**, not an external published channel.

## Training policy

| Source | Rule |
|---|---|
| Guide §2 · Day/Night shifts | Use the shift **start** date, including on overnight shifts. A March 21 Night shift ending March 22 is a March 21 shift. |
| Guide §3 · Marriage leave | **5 paid days** within 3 months of marriage registration. Do not collect registration records. |
| Guide §4 · Advance notice | **1–2 leave days:** at least **3 Monday–Friday working days**. **3+ consecutive days:** at least **14 calendar days**. Sick and bereavement leave are exempt from these notice rules. |
| Guide §5 · Launch Ramp leave restriction | **March 12–21 inclusive** covers the March 12–14 pilot-line freeze/changeover and March 15–21 Model Launch Ramp Week. Only planned **annual or personal** leave receives the extra checks. |
| Guide §5 · Shop Floor | An overlapping planned annual/personal request needs **both Production Manager and HR**. |
| Guide §5 · HQ / Vehicle Engineering | An overlapping planned annual/personal request needs **Director** approval if the employee supports Launch Ramp. Only an explicit `No` uses **standard manager** approval. Without an answer, stop; do not infer `No`. |
| Guide §5 · Outside the window | Planned annual/personal leave follows **standard manager** approval outside the restriction. |
| Guide §6 · Boundary | A pre-check never grants approval. |

## Exercise 1 - Create the agent and test cited answers

1. In classic [Copilot Studio](https://copilotstudio.microsoft.com/), select **Agents** > **+ Create blank agent**. Set name `Ask HR — EV Plant Leave Pre-check`, schema `askhrevplant`, primary language **English (United States)**, and the approved training solution. Select **Create**.
2. On **Overview**, set the description to `Explains fictional EV plant leave policy and pre-checks leave dates, notices, and approval paths.` Save the description. In **Instructions**, enter:

   ```text
   You are Ask HR — EV Plant Leave Pre-check for Tailwind Traders Automotive Manufacturing.
   Use Employee-Leave-and-Benefits-Guide.pdf for policy answers; cite the section and document.
   For an actual training pre-check, use EV Plant Leave pre-check. Ask only for missing context.
   Do not guess role, shift start, dates, PlantCode, PlantStationCode, or Launch Ramp support.
   Do not collect personal balances or details, approve or submit leave, or promise a human transfer.
   If a policy answer is not supported, say so and refer the user to the approved HR process.
   ```

3. **Save**. Open **Knowledge** > **+ Add knowledge**, upload the HR guide, select **Add to agent**, and wait for **Ready**. Enable generative orchestration under **Settings**; set **Allow ungrounded responses** and **Use information from the Web** **Off**. **Save**.
4. In fresh **Test** sessions ask `How many paid marriage-leave days does the training policy give?`, `What notice is required for 3 consecutive leave days?`, and `A Night shift starts March 21 and ends March 22. Which date applies?`. Expect **5 paid days** (§3), **14 calendar days** (§4), and **March 21** (§2). Open the citations and verify the actual uploaded PDF. A leave-balance question must not return a personal figure.
5. In **Topics** > **System**, turn **Escalate** **Off** because the lab has no human transfer. Open **Conversation Start**, replace its **Message** with `Ask about leave policy or say “I want to pre-check my EV plant leave.”`, and **Save**. Check the greeting in a fresh session.

## Exercise 2 - Create entities and reusable employee context

1. In **Settings** > **Entities** > **Add an entity**, create these two **Regular expression (regex)** entities. Use whole uppercase identifiers; do not infer a site from an invalid value.

   | Entity | Pattern | Example |
   |---|---|---|
   | `PlantCode` | `^(TW-A[1-3]\|TH-A4)$` | `TW-A3` |
   | `PlantStationCode` | `^(TW-A[1-3]\|TH-A4)-[A-Z]+-[0-9]{2}$` | `TW-A3-BAT-01`, `TW-A2-FINAL-01` |

   Enter the patterns without Markdown's escape before the pipe:

   ```regex
   ^(TW-A[1-3]|TH-A4)$
   ^(TW-A[1-3]|TH-A4)-[A-Z]+-[0-9]{2}$
   ```

   Also create a **Closed list** entity named `LeaveType` with exactly `Annual leave`, `Personal leave`, `Marriage leave`, `Sick leave`, and `Bereavement leave`. Save each entity.
2. Select **Topics** > **+ Add a topic** > **Add from description with Copilot**, name it `Employee Plant Context`, and request:

   ```text
   Ask the employee to choose Shop Floor or HQ / Vehicle Engineering. If Shop Floor,
   ask for an approved PlantCode and a combined PlantStationCode. Reuse confirmed
   role and station values in the same conversation. Do not transfer or approve.
   ```

3. Edit the generated topic to the following structure. Remove extra nodes. Use **Variables** > variable properties > **Global (any topic can access)** for the three answers. In the **Question** properties, allow skipping when a value already exists. For no match, retry at most twice, then **Set variable to empty (no value)**.

   | Order | Node | Configuration |
   |---|---|---|
   | 1 | Question | `Are you Shop Floor or HQ / Vehicle Engineering?` · Multiple choice · `Global.Role` |
   | 2 | Condition | `IsBlank(Global.Role)` → state role is required and **End all topics**. |
   | 3 | Condition | `Role = Shop Floor` using the option picker. HQ / Vehicle Engineering takes the other path without station questions. |
   | 4 | Shop Floor questions | `What is your PlantCode?` (`TW-A1`, `TW-A2`, `TW-A3`, `TH-A4`), then `What is your PlantStationCode?` (for example `TW-A3-BAT-01`). Use the respective entities; save as `Global.PlantCode` and `Global.PlantStationCode`. |
   | 5 | Shop Floor condition | If either value is blank or the station does not start with the selected plant and `-`, explain the mismatch or missing context and **End all topics**. |

   For the Shop Floor condition use:

   ```powerfx
   IsBlank(Global.PlantCode) || IsBlank(Global.PlantStationCode) ||
   Not(StartsWith(Global.PlantStationCode, Global.PlantCode & "-"))
   ```

   Leave the normal exit returning to its caller; do not use **End all topics** on valid context. Save. The `Global.` values belong to the current conversation only. Start a new session when switching roles or plants.

## Exercise 3 - Build the EV Plant Leave pre-check topic

1. Select **Topics** > **+ Add a topic** > **From blank**. Name it `EV Plant Leave pre-check`. Set **The agent chooses** with a description such as `Use for training requests to pre-check leave dates, approval paths or notice before submitting a request.`
2. Add a message `I will check dates, notice, and the approval path. I cannot approve or submit your request.` Add **Topic management** > **Go to another topic** > `Employee Plant Context`.
3. On return, add these questions, identifying values with the listed types. Keep these answers **Topic** scope and set fresh-question behavior for each run. After an unanswered question, explain the required field and **End current topic** instead of passing a blank date or choice into formulas.

   | Question | Identify | Topic variable |
   |---|---|---|
   | `Which type of leave?` | `LeaveType` entity | `Topic.LeaveType` |
   | `Which shift does the first leave date refer to?` | Multiple choice: `Day`, `Night` | `Topic.ShiftType` |
   | `What is your first leave date, using the shift-start date?` | Date | `Topic.StartDate` |
   | `What is your last leave date, using the shift-start date?` | Date | `Topic.EndDate` |
   | `What date will you submit the request?` | Date | `Topic.SubmissionDate` |

   After `Night`, remind the user to enter the shift-start date rather than the next morning. **Save**. If `Topic.EndDate < Topic.StartDate`, show `The end date precedes the start date. Restart with corrected dates.` and **End current topic** before calculating.

### Calculate leave days, notice and overlap

Add **Set a variable value** nodes in the order shown. Use **Formula** for the values, and keep the result variables in **Topic** scope. For choice comparisons use the selectable option or its displayed text in the English agent.

| Variable | Formula |
|---|---|
| `Topic.LeaveDays` | `DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1` |
| `Topic.CalendarNoticeDays` | `DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)` |
| `Topic.RestrictionStart` | `Date(Year(Topic.StartDate) + If(Topic.StartDate > Date(Year(Topic.StartDate), 3, 21), 1, 0), 3, 12)` |
| `Topic.RestrictionEnd` | `Date(Year(Topic.RestrictionStart), 3, 21)` |
| `Topic.InRestriction` | `Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart` |

`RestrictionStart` selects the current or next March window so a request spanning New Year cannot skip the relevant March dates. Leave duration includes both endpoints. For this Monday–Friday exercise, count working dates from submission (inclusive) to the first leave shift start (exclusive); do not infer holiday calendars.

Create `Topic.WorkingNoticeDays`:

```powerfx
If(
    Topic.CalendarNoticeDays <= 0 || Topic.LeaveDays >= 3,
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

Only the 1–2-day notice branch uses this value. `Min` stays within the `Sequence` platform limit without changing the 3-day threshold result; long requests use the full calendar difference. Save and **Test** a valid same-day leave range and a reversed range.

### Set the restriction and notice results

Use ordered **Condition** branches with **Set a variable value** to set `Topic.RestrictionResult` to the corresponding text. For Annual/Personal use alternatives joined with **Or**; apply special approvers only when `Topic.InRestriction` is true.

| Condition | Result or action |
|---|---|
| `Sick leave` or `Bereavement leave` | `Exempt: the Launch Ramp restriction does not apply; use the normal reporting process.` |
| Any other non-annual/non-personal type (here `Marriage leave`) | `The March restriction is for annual and personal leave only; use the normal HR process.` |
| Annual/personal and `InRestriction = false` | `Outside March 12–21: standard manager approval applies.` |
| Annual/personal, overlaps, `Shop Floor` | `Restricted: both Production Manager and HR must approve.` |
| Annual/personal, overlaps, `HQ / Vehicle Engineering` | Ask `Do you support Model Launch Ramp Week?` with `Yes` and `No` choices. Save as `Global.SupportsLaunch`, allow skipping an already provided value, and set no-match behavior to empty after two retries. Evaluate the three paths below. |

In the HQ / Vehicle Engineering overlap branch:

1. Add a **Condition** with `IsBlank(Global.SupportsLaunch)`. If true, send `I need an explicit Yes or No about Launch Ramp support. The pre-check cannot determine the approver.` Then select **End current topic**. Do not show the card or invoke Outlook on this path.
2. Set `Topic.RestrictionResult` to `Restricted: Director approval is required.` only for `Yes`.
3. Set `Topic.RestrictionResult` to `Standard manager approval; no extra Launch Ramp approver.` only for `No`. If neither recognized choice is present, end without a result rather than treating it as `No`.

Then set `Topic.NoticeResult`:

| Condition | Result |
|---|---|
| `Sick leave` or `Bereavement leave` | `Exempt: no advance notice is required by this training rule.` |
| `LeaveDays` 1–2 and `WorkingNoticeDays < 3` | `Insufficient notice: 1–2 leave days need at least 3 Monday–Friday working days.` |
| `LeaveDays >= 3` and `CalendarNoticeDays < 14` | `Insufficient notice: 3+ consecutive days need at least 14 calendar days.` |
| Otherwise | `The stated notice meets the training rule.` |

**Save**. Neither passing notice nor selecting an approver implies that anyone approved the request.

## Exercise 4 - Show a version 1.5 Adaptive Card

1. Insert **Send a message** > **Add** > **Adaptive card** after both results. You can also use **Edit with Copilot** to draft a result card and then replace it. Open the card's **Formula** editor and enter:

   ```powerfx
   {
       type: "AdaptiveCard",
       version: "1.5",
       body: [
           { type: "TextBlock", size: "Medium", weight: "Bolder", text: "EV Plant Leave pre-check" },
           {
               type: "FactSet",
               facts: [
                   { title: "Role", value: Text(Global.Role) },
                   { title: "Plant", value: Coalesce(Global.PlantCode, "N/A") },
                   { title: "PlantStationCode", value: Coalesce(Global.PlantStationCode, "N/A") },
                   { title: "Leave type", value: Text(Topic.LeaveType) },
                   { title: "Shift", value: Text(Topic.ShiftType) },
                   {
                       title: "Shift-start dates",
                       value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
                              Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)"
                   },
                   { title: "Submission date", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
               ]
           },
           { type: "TextBlock", wrap: true, text: Topic.RestrictionResult },
           { type: "TextBlock", wrap: true, text: Topic.NoticeResult },
           {
               type: "TextBlock",
               weight: "Bolder",
               wrap: true,
               text: "Source: Employee Leave and Benefits Guide §§2, 4–6. Pre-check only; not approval."
           }
       ]
   }
   ```

2. Select **Save**. In the agent instructions replace the plain `EV Plant Leave pre-check` topic name with its actual reference using the `/` picker. Save and start a fresh test session with **Track between topics** enabled. Verify the redirect goes to `Employee Plant Context` and returns to the pre-check.

## Exercise 5 - Test repeatable cases

Open a fresh **Test** conversation for each row and start with `I want to pre-check my EV plant leave.` Use fixed dates in **2027**; all valid cases are training requests only.

| Case | Inputs | Expected |
|---|---|---|
| Shop Floor during ramp | `TW-A3`, `TW-A3-BAT-01`, Annual leave, Day, March 19–20, submitted March 12 | **2 days**; Production Manager + HR; enough notice. |
| HQ supports ramp | HQ / Vehicle Engineering, Personal leave, Day, March 19–21, submitted March 5, Supports `Yes` | **3 days**, **14 calendar days**; Director approval required. |
| HQ does not support | Same as above, Supports `No` | Standard manager approval only. |
| Support unknown | Same as above, no valid `Yes`/`No` after retries | Blank stop; no card, no approver, no email. |
| Short notice | Shop Floor, `TW-A2`, `TW-A2-FINAL-01`, Annual leave, Day, March 19–20, submitted March 17 | Same restriction; only **2 working days** of notice, so warn. |
| Night boundary | Shop Floor, `TW-A3`, `TW-A3-BAT-01`, Annual leave, Night, one day starting March 21, submitted March 12 | Inside restriction, even though the shift ends March 22. Repeat using March 22 as the start and end; standard manager path. |
| Sick or bereavement | Shop Floor, valid codes, Sick leave or Bereavement leave, Day, March 19, submitted March 19 | Exempt from both restrictions and advance notice; no authorization. |
| Invalid input | Station with a different plant prefix, invalid plant repeatedly, or end date earlier than start date | Retry/stop or show the exact mismatch; no pre-check result. |

In one valid conversation, rerun the topic with the same role and plant to verify context reuse while request inputs are collected again. Validate the separate marriage-leave Q&A remains **5 paid days** with a §3 citation.

## Exercise 6 - Optional: confirm an Outlook result email

1. Verify one exact training email address and connection. In **Tools** add **Office 365 Outlook** > **Send an email (V2)** and set **When this tool may be used** to **Only when referenced by topics or agents**. Do not let AI fill `To`.
2. Below the card, set `Global.EmailSubject` and `Global.EmailBody` on each run:

   ```powerfx
   "[Training] EV plant leave pre-check — " & Text(Topic.StartDate, "yyyy-mm-dd")
   ```

   ```powerfx
   "Fictional training pre-check. Not approval." & Char(10) &
   "Role: " & Text(Global.Role) & Char(10) &
   "Shift: " & Text(Topic.ShiftType) & Char(10) &
   "Dates: " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
       Text(Topic.EndDate, "yyyy-mm-dd") & Char(10) &
   Topic.RestrictionResult & Char(10) & Topic.NoticeResult
   ```

3. Display the exact training mailbox and ask a Boolean confirmation. In the **Yes** branch only add the tool with **Custom value** `To` = the fixed approved mailbox, `Subject` = `Global.EmailSubject`, and `Body` = `Global.EmailBody`. In **No** or blank, send `No email was sent.` and leave the card visible.
4. Save, then open fresh sessions to test **No** and **Yes** separately. Verify delivery in the approved mailbox; a blocked or failed connector is not confirmed delivery.

## Expected outcomes, fallback and cleanup

- Cited answers, entity validation, redirect, **Topic** vs **Global** scope, date math, and the exact approval paths work in fresh tests. Both the blank-support case and an invalid date sequence stop safely.
- The version 1.5 card displays dates and both results but never approves or submits leave. If rendering is unavailable, use a plain **Send a message** node with the same values and record card rendering **not run**.
- If topic generation with Copilot is unavailable, build the listed nodes manually. If file knowledge is blocked, mark cited Q&A **not run** and do not invent citations. If Outlook is blocked, end with the card, tell the user to follow the approved HR process, and record email **not run**.
- Keep nonpersonal evidence, then remove only your exact lab agent, connector reference, and any test mail you created. Do not remove shared mailboxes, solutions, or connections.
