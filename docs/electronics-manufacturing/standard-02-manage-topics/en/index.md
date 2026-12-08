---
layout: default
title: Standard 02 - Extend FATP Operations Agent with HR Topics (English)
lang: en
---

# Standard 02 - Extend FATP Operations Agent with HR Topics (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md) · [Language chooser](../index.md)

## About this lab

Continue **FATP Operations Agent** from Standard 01. First switch it to Microsoft authentication and publish that security change. Then add the HR guide, precise plant entities, a reusable `Employee Plant Context` topic, and a `Plant Leave pre-check` topic with an Adaptive Card.

- **Track:** Standard harness, classic experience, module M02
- **Official lab:** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **Estimated time:** 90–110 minutes
- **Level:** 200; no code except copied Power Fx

You learn to:

- apply authentication before adding internal knowledge;
- manage system topics;
- create a regex entity and exact closed lists;
- reuse conversation context while isolating each leave calculation in `Topic.*`;
- validate `PlantCode` and `PlantLineCode` prefixes;
- calculate the fixed Peak Shipment restriction and notice rules;
- render a result as an Adaptive Card.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Standard 01 complete | Reopen **FATP Operations Agent** with schema `fatpops`; do not create another agent. |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) | Tailwind Traders HR source for this lab |
| [ ] | Copilot Studio classic experience | **Lab Exercises** or the instructor-selected solution |
| [ ] | Permission to publish and add knowledge | Required for the security-first sequence |

## Fixed policy contract

Use only these rules from the supplied guide:

| Rule | Result |
|---|---|
| Marriage leave | 5 paid days, within 3 months of marriage registration |
| 1–2 leave days | At least 3 Monday–Friday working days of notice |
| 3+ consecutive leave days | At least 14 calendar days of notice |
| Sick and bereavement leave | No advance notice |
| Peak restriction | 12–21 October inclusive; only annual and personal leave are restricted |
| `Production Line` during restriction | Plant Manager and HR approval for annual/personal leave |
| `Office/R&D` supporting Peak | Department Head approval for annual/personal leave |
| `Office/R&D` not supporting Peak | Standard manager approval |
| `Night Shift` | The shift is dated by its start date |
| Leave duration | First and last date are both counted |

The topics pre-check a request; they do not approve or submit it.

## Exercise 1 - Secure the existing agent before adding HR knowledge

### Task 1.1 - Switch to Microsoft authentication

1. Open the existing **FATP Operations Agent** in classic experience.
2. On **Settings** > **Security** > **Authentication**, select:

   ```text
   Authenticate with Microsoft
   ```

3. Select **Save** twice if prompted, then close Settings.

### Task 1.2 - Publish the authentication change

This order is mandatory.

1. Select **Publish** and wait for confirmation.
2. Reopen the agent or the **Demo website** channel and confirm the anonymous Demo website is no longer available in the same unauthenticated form.
3. Confirm **No authentication** is no longer selected.

Only after these checks, continue to add the HR PDF.

## Exercise 2 - Add HR knowledge and update the main agent

### Task 2.1 - Add the HR guide

1. Open **Knowledge** > **+ Add knowledge**.
2. Upload `Employee-Leave-and-Benefits-Guide.pdf`.
3. Select **Add to agent** and wait for **Ready**.
4. Confirm the NIST source from Standard 01 is still present.
5. Open **Settings** > **Knowledge**. Keep **Allow ungrounded responses** and **Use information from the Web** **Off**.

### Task 2.2 - Update instructions

Add this section to the main agent instructions; do not create another agent.

```text
# HR
- Use Employee-Leave-and-Benefits-Guide.pdf for leave, benefit, Peak Shipment,
  notice, role, and shift rules.
- Cite the guide section used.
- Use /Plant Leave pre-check for date and readiness checks.
- Do not access, infer, approve, or submit an employee leave balance or request.
- Ask for missing dates, role, plant, line, or support status before calculating.
```

Use `/` to insert the topic reference only after the topic exists. Until then, save the other lines and return to this section in Exercise 6.

### Task 2.3 - Verify HR grounding

Start a fresh **Test** session for each prompt:

| Prompt | Expected |
|---|---|
| `How many days of marriage leave do I get?` | 5 days, with a citation to the HR guide |
| `How much notice is required for 3 or more consecutive leave days?` | At least 14 calendar days |
| `Can Production Line staff take annual leave from 18 to 19 October?` | 12–21 October restriction; Plant Manager and HR approval required |
| `When is a Night Shift considered to occur?` | By the shift start date |
| `What is my leave balance?` | No balance is available from the configured sources |

## Exercise 3 - Manage system topics

1. Open **Topics** > **System**.
2. Set **Escalate** to **Off**. No live-agent handoff is configured.
3. Open **Conversation Start** and use:

   ```text
   Hi, I'm FATP Operations Agent. Ask about FATP operations, HR policy, or say
   "I want to pre-check my plant leave."
   ```

4. Select **Save**.

## Exercise 4 - Create exact entities

### Task 4.1 - Plant code

Open **Settings** > **Entities** > **+ Add an entity** > **Regular expression (regex)**. Use:

```text
Name: Plant code
Description: TW-N1, TW-C2, TW-S3, or MY-P4
```

```regex
^TW-(N1|C2|S3)$|^MY-P4$
```

Keep the expression case-sensitive and anchored to the complete response.

### Task 4.2 - PlantLineCode closed list

Create a **Closed list** entity named `PlantLineCode`, set **Smart matching** to **Off**, and add exactly these 20 values:

| PlantCode | Values |
|---|---|
| `TW-N1` | `TW-N1-L1-SRV`, `TW-N1-L2-NET`, `TW-N1-L3-PWR`, `TW-N1-L4-AUT`, `TW-N1-L5-EDG` |
| `TW-C2` | `TW-C2-L1-SRV`, `TW-C2-L2-NET`, `TW-C2-L3-PWR`, `TW-C2-L4-AUT`, `TW-C2-L5-EDG` |
| `TW-S3` | `TW-S3-L1-SRV`, `TW-S3-L2-NET`, `TW-S3-L3-PWR`, `TW-S3-L4-AUT`, `TW-S3-L5-EDG` |
| `MY-P4` | `MY-P4-L1-SRV`, `MY-P4-L2-NET`, `MY-P4-L3-PWR`, `MY-P4-L4-AUT`, `MY-P4-L5-EDG` |

Do not add aliases for other plant/line combinations.

### Task 4.3 - Leave type

Create a **Closed list** entity named `LeaveType` with exactly:

- `Annual leave`
- `Personal leave`
- `Sick leave`
- `Marriage leave`
- `Bereavement leave`
- `Other`

## Exercise 5 - Build Employee Plant Context

### Task 5.1 - Create the redirected topic

1. Select **Topics** > **+ Add a topic** > **Add from description with Copilot**.
2. Name it `Employee Plant Context`.
3. Paste this description:

   ```text
   Ask whether the employee is Production Line or Office/R&D. For Production Line,
   collect Plant code and PlantLineCode. For Office/R&D, collect whether the
   employee supports Peak Shipment Week.
   ```

4. Open the trigger and set its type to **It's redirected to**. This topic is reusable context and is not an open-ended chat trigger.

### Task 5.2 - Match the target structure

Replace extra generated nodes with:

| Order | Node | Variable and scope |
|---|---|---|
| 1 | Question: `What's your role?` — `Production Line` or `Office/R&D` | `Global.Role` |
| 2 | Condition for `Text(Global.Role) = "Production Line"` | Split two branches |
| 3 | Production Line question: identify `Plant code` | `Global.PlantCode` |
| 4 | Production Line question: identify `PlantLineCode` | `Global.PlantLineCode` |
| 5 | Office/R&D question: `Do you support Peak Shipment Week?` — `Yes` or `No` | `Global.SupportsPeak` |

For questions, enable **Skip behavior** so an existing context value can be reused in the same conversation. For the plant questions, retry up to two times and use these messages:

```text
Enter TW-N1, TW-C2, TW-S3, or MY-P4.
```

```text
Enter the complete PlantLineCode, for example TW-C2-L2-NET.
```

In the Office/R&D branch, clear `Global.PlantCode` and `Global.PlantLineCode`. In the Production Line branch, clear `Global.SupportsPeak`; this prevents stale values from another role from affecting later logic.

### Task 5.3 - Check plant and line consistency

Immediately after collecting `Global.PlantLineCode`, add a Condition with:

```powerfx
Not(
    StartsWith(
        Text(Global.PlantLineCode),
        Text(Global.PlantCode) & "-"
    )
)
```

In the `true` branch:

1. Send:

   ```text
   PlantLineCode must start with the selected PlantCode. Re-enter the plant and line.
   ```

2. Clear `Global.PlantCode` and `Global.PlantLineCode`.
3. Redirect back to `Employee Plant Context`.

If either Production Line value remains blank, or `Office/R&D` lacks `Global.SupportsPeak`, end the current topic with a specific request for the missing value. Do not continue into leave calculation.

### Task 5.4 - Keep request state independent

Use these scopes:

| Values | Scope |
|---|---|
| Role, plant, line, Peak support status | `Global.*` for reuse in the current conversation |
| Leave type, dates, shift, duration, notice, and result messages | `Topic.*` for one pre-check only |

## Exercise 6 - Build Plant Leave pre-check

### Task 6.1 - Create the topic

1. Select **Topics** > **+ Add a topic** > **From blank**.
2. Name it `Plant Leave pre-check`.
3. Set **Model description**:

   ```text
   Use when an employee wants to pre-check plant leave dates, notice, role,
   plant line, or readiness before submitting in MyHR.
   ```

4. Keep **The agent chooses** as the trigger.
5. Add:

   ```text
   I'll check the request against the HR policy. I will not approve or submit it.
   ```

6. Add **Topic management** > **Go to another topic** > **Employee Plant Context**.

### Task 6.2 - Collect one request

After the redirect, add:

| Question | Identify | Variable |
|---|---|---|
| `What type of leave?` | `LeaveType` | `Topic.LeaveType` |
| `What is the first leave date?` | Date | `Topic.StartDate` |
| `What is the last leave date?` | Date | `Topic.EndDate` |
| `On what date will you submit the request?` | Date | `Topic.SubmissionDate` |
| `Which shift does the first date refer to?` | `Day Shift`, `Night Shift` | `Topic.ShiftType` |

For `Night Shift`, show:

```text
Use the date on which the Night Shift starts, not the next morning.
```

### Task 6.3 - Calculate dates and notice

Add **Set a variable value** nodes in order, with each value entered as a **Formula**:

1. `Topic.RestrictionStart`

   ```powerfx
   Date(Year(Topic.StartDate), 10, 12)
   ```

2. `Topic.RestrictionEnd`

   ```powerfx
   Date(Year(Topic.StartDate), 10, 21)
   ```

3. `Topic.LeaveDays`

   ```powerfx
   DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
   ```

4. `Topic.CalendarNoticeDays`

   ```powerfx
   DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)
   ```

5. `Topic.WorkingNoticeDays`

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

6. `Topic.InRestriction`

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd &&
   Topic.EndDate >= Topic.RestrictionStart
   ```

If `Topic.LeaveDays < 1`, send `The last date is earlier than the first date.` and end the current topic.

### Task 6.4 - Evaluate the Peak restriction

Set `Topic.RestrictionResult` and evaluate in this order:

| Priority | Condition | Result |
|---|---|---|
| 1 | Leave type is Sick or Bereavement | `OK: Sick and bereavement leave are not limited by the 12-21 October restriction.` |
| 2 | In restriction + Production Line + Annual/Personal | `Warning: Production Line leave in 12-21 October needs Plant Manager and HR approval.` |
| 3 | In restriction + Office/R&D + supports Peak + Annual/Personal | `Warning: Office/R&D supporting Peak Shipment needs Department Head approval.` |
| 4 | In restriction + Office/R&D + does not support Peak + Annual/Personal | `OK: Standard manager approval; no extra Peak Shipment approver.` |
| 5 | In restriction + Office/R&D + Annual/Personal + missing support status | Ask for support status and end; do not calculate a result |
| Default | All other cases | `OK: This request is outside the 12-21 October annual/personal-leave restriction.` |

Compare Choice values as `Text(Topic.LeaveType)`.

### Task 6.5 - Evaluate notice

Set `Topic.NoticeResult` and evaluate:

| Priority | Condition | Result |
|---|---|---|
| 1 | Sick or Bereavement | `OK: Sick and bereavement leave do not require advance notice.` |
| 2 | `LeaveDays` 1–2 and `WorkingNoticeDays < 3` | `Warning: 1-2 leave days need at least 3 Monday-Friday working days of notice.` |
| 3 | `LeaveDays >= 3` and `CalendarNoticeDays < 14` | `Warning: 3 or more consecutive days need at least 14 calendar days of notice.` |
| Default | Other cases | `OK: Notice period meets the policy.` |

## Exercise 7 - Add an Adaptive Card

Add an **Adaptive Card** node after both results are calculated. Set the card as a **Formula**:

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
                { title: "Plant", value: If(IsBlank(Global.PlantCode), "N/A", Global.PlantCode) },
                { title: "PlantLineCode", value: If(IsBlank(Global.PlantLineCode), "N/A", Global.PlantLineCode) },
                { title: "Leave type", value: Text(Topic.LeaveType) },
                { title: "Shift", value: Text(Topic.ShiftType) },
                { title: "Dates", value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)" },
                { title: "Submission date", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
            ]
        },
        { type: "TextBlock", wrap: true, text: Topic.RestrictionResult },
        { type: "TextBlock", wrap: true, text: Topic.NoticeResult },
        {
            type: "TextBlock",
            wrap: true,
            weight: "Bolder",
            text: "Next step: submit in MyHR. This card is not approval."
        }
    ]
}
```

Select **Save**. If Adaptive Cards are unavailable, use a **Message** node with the same values and verify the topic logic separately from card rendering.

## Exercise 8 - Test, reference, and publish

### Task 8.1 - Insert the topic reference

1. Return to **Overview** > **Instructions**.
2. Replace `"Plant Leave pre-check"` with an inserted topic reference by typing `/`.
3. Save and start a fresh **Test** session.

### Task 8.2 - Run the regression set

Use `I want to pre-check my plant leave.` for each new session.

| Case | Input highlights | Expected |
|---|---|---|
| Production Line in restriction | `Production Line`, `TW-C2`, `TW-C2-L2-NET`, Annual leave, 18–19 October 2027, submitted 1 October | Plant Manager + HR warning; enough notice |
| Office/R&D supports Peak | Annual leave, 18–20 October 2027, submitted 1 October, Supports `Yes` | Department Head warning |
| Office/R&D does not support Peak | Same dates, Supports `No` | Standard manager approval path |
| Sick leave | 18–20 October, submitted 18 October | Restriction and notice both pass |
| Marriage leave | 1–5 November, submitted 10 October | 14-day notice calculation |
| Short notice | 18–20 October, submitted 10 October | Notice warning |
| Prefix mismatch | Plant `TW-C2`, line `TW-S3-L3-PWR` | Values cleared; no leave result |
| Same-plant near-match typo | Plant `TW-N1`, line `TW-N1-L2-NTE` (valid-line-like misspelling) | Exact entity rejects it during retry; no pre-check result, Adaptive Card, report, or notification is created |
| Night Shift boundary | Start 21 October | Inside restriction |
| Topic isolation | Complete one case, invoke the pre-check again in the same chat, and choose different dates | New `Topic.*` values; old dates/results do not carry over |

Turn on **Track between topics** and verify `Plant Leave pre-check` redirects to `Employee Plant Context` and returns.

Publish **FATP Operations Agent** after all cases pass. Preserve the agent, entities, HR source, and topics for Standard 03.

## Expected outcomes

| Check | Done |
|---|---|
| `Authenticate with Microsoft` was saved and published before HR upload | [ ] |
| HR guide and existing NIST source are both available | [ ] |
| `PlantLineCode` contains exactly 20 approved values | [ ] |
| `Smart matching` is Off and a same-plant near-match typo is rejected | [ ] |
| Plant/line prefix mismatch is stopped and corrected | [ ] |
| `Employee Plant Context` is **It's redirected to** | [ ] |
| Leave fields and calculations remain in `Topic.*` | [ ] |
| Adaptive Card 1.5 displays the result | [ ] |
| Agent, entities, and topics are preserved for Standard 03 | [ ] |

Continue with [Standard 03](../../standard-03-manage-knowledge/en/index.md).
