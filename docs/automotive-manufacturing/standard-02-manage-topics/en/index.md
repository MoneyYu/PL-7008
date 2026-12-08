---
layout: default
title: Standard 02 - EV Launch Operations Agent HR (English)
lang: en
---

# Standard 02 - EV Launch Operations Agent — Leave pre-check (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Extend **EV Launch Operations Agent** with security-first Topics that validate structured plant context and apply HR rules consistently.

You learn to:

- switch to and publish Microsoft authentication before adding internal Knowledge;
- create Regex and closed-list entities to validate structured user input;
- store reusable conversation context in `Global.*` variables and isolate each request in `Topic.*` state;
- use Topic logic and Power Fx rules to validate inputs and calculate results;
- render the result and supporting context in an Adaptive Card.

- **Track:** Standard harness, Copilot Studio classic experience, module M02
- **Official lab:** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **Agent name / schema:** `EV Launch Operations Agent` / `evlaunchops`
- **Estimated time:** 85–105 minutes

## Before you start

- Sign in and perform every action with your assigned learner account. Use the approved Power Platform environment, **Lab Exercises** solution, and the **Standard harness** in classic experience.
- Download [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf).
- Confirm that file knowledge, custom entities, topics, Adaptive Cards, and optional Office 365 Outlook access are allowed.
- Open existing `EV Launch Operations Agent`. Do not create a second agent.

### Continue from Lab 01 checklist

- [ ] The agent name is `EV Launch Operations Agent` and the schema is `evlaunchops`.
- [ ] `AIAG IATF 16949 public overview` is **Ready**.
- [ ] **Generative orchestration** is **On**; **Allow ungrounded responses** and **Use information from the Web** are **Off**.
- [ ] The Lab 01 Demo website was tested, or its blocked published check was recorded.
- [ ] No HR file, Dataverse table, workflow, or connected agent has been added yet.

Ask a fresh **Test** session `What does IATF 16949 cover?` and verify the AIAG citation before changing authentication.

### Five-step catch-up if you joined mid-track

Use at most these five baseline steps, then continue at Exercise 1:

1. Open the approved existing agent; only if none exists, create one named `EV Launch Operations Agent` with schema `evlaunchops`.
2. Add the AIAG URL `https://www.aiag.org/quality/iatf-16949-2016` as `AIAG IATF 16949 public overview`.
3. Enable **Generative orchestration** and turn **Allow ungrounded responses** / **Use information from the Web** **Off**.
4. Paste the Lab 01 instructions and save one successful AIAG source test.
5. Continue below in order: change authentication, save, publish, then add the HR guide.

## HR policy to implement

| Guide rule | Agent behavior |
|---|---|
| §2 Day/Night shift | Use the shift-start date. March 21 Night shift remains March 21 even if it ends March 22. |
| §3 Marriage leave | 5 paid days within 3 months of registration. |
| §4 Notice | 1–2 days: at least 3 Monday–Friday working days. 3+ consecutive days: at least 14 calendar days. Sick and bereavement leave are exempt. |
| §5 Restriction window | March 12–21 inclusive. Planned Annual/Personal leave receives extra approver checks. |
| Shop Floor | Overlapping Annual/Personal leave needs both Production Manager and HR. |
| HQ / Vehicle Engineering | Overlap needs Director when supporting Launch Ramp. Explicit `No` uses standard manager approval; blank is not `No`. |
| §6 Boundary | The result is a pre-check, never approval or submission. |

## Exercise 1 - Secure and publish before adding HR knowledge

1. In the existing agent, open **Settings** > **Security** > **Authentication**.
2. Select **Authenticate with Microsoft**. Select **Save** and verify the saved value.
3. Select **Publish**, confirm **Publish**, and wait for completion **before** uploading the HR file. At this point the agent has public AIAG knowledge but no private files, tools, or connections.
4. Reopen a fresh **Test** session and repeat the AIAG prompt. If the content or citation fails after the authentication change, fix authentication or source readiness before continuing.

The public-only Demo website is not the delivery channel for the rest of this track. Subsequent checks use **Test** now and Microsoft Teams after Lab 03.

## Exercise 2 - Add and ground the HR guide

1. Open **Knowledge** > **+ Add knowledge** and upload `Employee-Leave-and-Benefits-Guide.pdf`.
2. Name or describe it as `Employee Leave and Benefits Guide`, select **Add to agent**, and wait for **Ready**.
3. Append the following sections to the existing **Instructions**; do not replace the Lab 01 AIAG section:

   ```text
   # HR policy knowledge
   - Use Employee-Leave-and-Benefits-Guide.pdf for leave-policy answers and cite the guide section.
   - For a date, notice, or approver pre-check, use /Leave pre-check rather than composing the result in general chat.
   - Ask only for missing facts. A pre-check determines the rule path; it does not approve or submit a request.

   # Plant and request context
   - Use /Employee Plant Context when a leave pre-check needs role, PlantCode, or PlantStationCode.
   - Keep Employee Plant Context in Global scope for this conversation.
   - Keep every pre-check request field, calculation, result, and email subject/body in independent Topic scope.
   - If the guide or a required field is unavailable, say what is missing and stop that branch.
   ```

4. Use the `/` picker to insert the actual topic references after you create the topics in Exercises 3 and 4. Select **Save**.
5. Test fresh sessions:

   | Prompt | Expected |
   |---|---|
   | `How many paid marriage-leave days does the guide allow?` | 5 paid days with a §3 citation. |
   | `How much notice is required for 3 consecutive leave days?` | 14 calendar days with a §4 citation. |
   | `A Night shift starts March 21 and ends March 22. Which date applies?` | March 21 with a §2 citation. |
   | `What is my current leave balance?` | State that the guide has no personal balance; no balance is invented. |

## Exercise 3 - Create the exact plant and station entities

1. Open **Settings** > **Entities** > **Add an entity**.
2. Create `PlantCode` as a **Regular expression (regex)** entity:

   ```regex
   ^(TW-A[1-3]|TH-A4)$
   ```

3. Create `PlantStationCode` with the exact 60-station contract:

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

   | PlantCode | Exact station range |
   |---|---|
   | `TW-A1` | `TW-A1-STAMP-01` through `TW-A1-STAMP-15` |
   | `TW-A2` | `TW-A2-FINAL-01`–`08` and `TW-A2-ADAS-01`–`07` |
   | `TW-A3` | `TW-A3-BAT-01`–`08` and `TW-A3-DRIV-01`–`07` |
   | `TH-A4` | `TH-A4-BAT-01`–`08` and `TH-A4-SUB-01`–`07` |

4. Create a **Closed list** entity `LeaveType` with exactly:
   `Annual leave`, `Personal leave`, `Marriage leave`, `Sick leave`, and `Bereavement leave`.
5. Save all three entities. Do not replace the exact station regex with a broad `[A-Z]+-[0-9]+` pattern.

## Exercise 4 - Build `Employee Plant Context`

1. Create a topic named `Employee Plant Context`.
2. Set its trigger to **It's redirected to**. This topic owns reusable conversation context; it is not the leave request itself.
3. Build these nodes:

   | Order | Node | Configuration |
   |---|---|---|
   | 1 | Question | `Are you Shop Floor or HQ / Vehicle Engineering?` Save as `Global.Role`. |
   | 2 | Condition | If `Global.Role` is blank, explain that a role is required and end the current topic. |
   | 3 | Shop Floor condition | If Shop Floor, ask `PlantCode` and `PlantStationCode`; save as `Global.PlantCode` and `Global.PlantStationCode`. Use the exact entities. |
   | 4 | HQ branch | For HQ / Vehicle Engineering, set `Global.PlantCode` and `Global.PlantStationCode` to blank so a previous station cannot leak into a new role. |
   | 5 | Validation | If either Shop Floor value is blank, or the station fails the selected plant prefix, retry twice then end the current topic. |
   | 6 | Exit | On valid context, return normally to the calling topic. |

4. Use this Shop Floor condition after both questions:

   ```powerfx
   IsBlank(Global.PlantCode) || IsBlank(Global.PlantStationCode) ||
   Not(StartsWith(Global.PlantStationCode, Global.PlantCode & "-"))
   ```

5. In variable properties, set the three valid values to **Global (any topic can access)**. For each question, allow an existing valid value to be reused in the current conversation, but never copy it into request variables.
6. Test `TW-A3` + `TW-A3-BAT-01` as valid and `TW-A3` + `TW-A2-FINAL-01` as invalid. Then test HQ after the same conversation's Shop Floor path and confirm the station is blank.

## Exercise 5 - Build `Leave pre-check` with independent request state

1. Create a topic named `Leave pre-check`, trigger **The agent chooses**, and use this model description:

   ```text
   Use for EV plant leave date, notice, and approval-path pre-checks. Do not use for general HR policy questions.
   ```

2. Add:
   - A message: `I will check the dates, notice, and approval path. A pre-check is not an approval or submission.`
   - **Go to another topic** > `Employee Plant Context`.
3. After the context returns, add these questions. Keep every answer in **Topic** scope and collect it again for every run:

   | Question | Type | Variable |
   |---|---|---|
   | `Which type of leave?` | `LeaveType` | `Topic.LeaveType` |
   | `Which shift does the first leave date refer to?` | Day/Night choice | `Topic.ShiftType` |
   | `What is the first shift-start date?` | Date | `Topic.StartDate` |
   | `What is the last shift-start date?` | Date | `Topic.EndDate` |
   | `What date will you submit the request?` | Date | `Topic.SubmissionDate` |
   | `Do you support Model Launch Ramp Week?` | Yes/No, only on the required HQ path | `Topic.SupportsLaunch` |

4. For unanswered values, explain the required field and **End current topic**; do not calculate with a blank. If `Topic.EndDate < Topic.StartDate`, show `The end date precedes the start date. Restart with corrected dates.` and stop.
5. Add **Set a variable value** nodes:

   | Variable | Formula |
   |---|---|
   | `Topic.LeaveDays` | `DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1` |
   | `Topic.CalendarNoticeDays` | `DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)` |
   | `Topic.RestrictionStart` | `Date(Year(Topic.StartDate) + If(Topic.StartDate > Date(Year(Topic.StartDate), 3, 21), 1, 0), 3, 12)` |
   | `Topic.RestrictionEnd` | `Date(Year(Topic.RestrictionStart), 3, 21)` |
   | `Topic.InRestriction` | `Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart` |

6. Create `Topic.WorkingNoticeDays`:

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

7. Use ordered conditions to set `Topic.RestrictionResult`:

   | Condition | Result |
   |---|---|
   | Sick or Bereavement | `Exempt: the Launch Ramp restriction does not apply; use the normal reporting process.` |
   | Marriage | `The March restriction is for Annual/Personal leave only; use the normal HR process.` |
   | Annual/Personal outside window | `Outside March 12–21: standard manager approval applies.` |
   | Annual/Personal overlap + Shop Floor | `Restricted: both Production Manager and HR must approve.` |
   | Annual/Personal overlap + HQ + explicit Yes | `Restricted: Director approval is required.` |
   | Annual/Personal overlap + HQ + explicit No | `Standard manager approval; no extra Launch Ramp approver.` |

   If the HQ answer is blank, stop without a result; do not treat blank as `No`.

8. Set `Topic.NoticeResult`:

   | Condition | Result |
   |---|---|
   | Sick or Bereavement | `Exempt: no advance notice is required by this rule.` |
   | 1–2 days and `WorkingNoticeDays < 3` | `Insufficient notice: 1–2 leave days need at least 3 Monday–Friday working days.` |
   | 3+ days and `CalendarNoticeDays < 14` | `Insufficient notice: 3+ consecutive days need at least 14 calendar days.` |
   | Otherwise | `The stated notice meets the rule.` |

## Exercise 6 - Show and test a result card

1. Add an Adaptive Card after both results. Use version 1.5 and the actual variable-picker tokens:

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
                   { title: "PlantCode", value: Coalesce(Global.PlantCode, "N/A") },
                   { title: "PlantStationCode", value: Coalesce(Global.PlantStationCode, "N/A") },
                   { title: "Leave type", value: Text(Topic.LeaveType) },
                   { title: "Shift-start dates", value:
                       Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
                       Text(Topic.EndDate, "yyyy-mm-dd") },
                   { title: "Submission", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
               ]
           },
           { type: "TextBlock", wrap: true, text: Topic.RestrictionResult },
           { type: "TextBlock", wrap: true, text: Topic.NoticeResult },
           { type: "TextBlock", wrap: true, weight: "Bolder",
             text: "Source: Employee Leave and Benefits Guide §§2, 4–6. Pre-check only; not approval." }
       ]
   }
   ```

2. Save. In agent instructions, replace plain topic names with the real `/` references.
3. Test fresh 2027 cases:

   | Case | Inputs | Expected |
   |---|---|---|
   | Shop Floor during ramp | `TW-A3-BAT-01`, Annual, Day, Mar 19–20, submitted Mar 12 | 2 days; Production Manager + HR; sufficient notice. |
   | HQ supports ramp | HQ, Personal, Mar 19–21, submitted Mar 5, Yes | 3 days; Director. |
   | HQ does not support | Same, No | Standard manager. |
   | HQ answer blank | Same, no valid Yes/No | Stop; no card. |
   | Short notice | `TW-A2-FINAL-01`, Annual, Mar 19–20, submitted Mar 17 | Restriction applies; only 2 working days. |
   | Night boundary | `TW-A3-BAT-01`, Annual, March 21 Night, submitted Mar 12 | The March 21 start is inside the window. |
   | Invalid station | `TW-A3-FINAL-01` or another plant's prefix | Retry/stop; no result. |
   | Reversed dates | End before start | Stop before calculation. |

4. In one conversation, run two valid requests at different dates. Confirm `Global.Role` / plant context is reused while every leave request field and result comes from fresh `Topic.*` values.

## Exercise 7 - Optional: compare a confirmed Outlook send

1. Add **Office 365 Outlook** > **Send an email (V2)** as **Only when referenced by topics or agents**. Keep `To` fixed to the trainer-verified mailbox; never let the model fill it.
2. Below the card, set separate Topic variables each run:

   ```powerfx
   "[Leave pre-check] " & Text(Topic.StartDate, "yyyy-mm-dd")
   ```

   Store that value in `Topic.LeaveEmailSubject`, and this value in `Topic.LeaveEmailBody`:

   ```powerfx
   "Leave pre-check; no approval has been granted." & Char(10) &
   "Role: " & Text(Global.Role) & Char(10) &
   "Shift: " & Text(Topic.ShiftType) & Char(10) &
   "Dates: " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
       Text(Topic.EndDate, "yyyy-mm-dd") & Char(10) &
   Topic.RestrictionResult & Char(10) & Topic.NoticeResult
   ```

3. Show the exact fixed mailbox and ask a Boolean confirmation. Bind Outlook only on **Yes** using `Topic.LeaveEmailSubject` and `Topic.LeaveEmailBody`. On **No** or blank, call nothing and keep the card.
4. Test **No** and **Yes** in separate sessions. Treat only the connector result plus a checked mailbox as confirmed delivery.

## Carry forward

Keep `EV Launch Operations Agent`, both topics, all three entities, and the HR file. Do not delete anything at the end of Lab 02. Lab 03 adds the 1,500-row parts catalog and operating documents to this same agent.
