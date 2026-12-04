---
layout: default
title: Standard 02 - Ask HR Leave Pre-check (English)
lang: en
---

# Standard 02 - Ask HR Leave Pre-check (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

You work at **Tailwind Traders**, a fictional health and beauty retailer with physical stores and an online shop. HR answers the same leave questions every day, and the number of leave checks grows before **Mega Sale Week (1-7 December)**. In this lab you build **Ask HR** with the **Standard harness**. It answers leave and benefits questions from the HR guide, and it runs a guided **Leave pre-check** before employees submit a request in MyHR, the company's HR system.

> Tailwind Traders is a fictional company. Read the [company introduction](../../index.md).

The Leave pre-check flow comes from the Ask HR scenario in the authorized Session 2 content (see the [Retail hub](../../index.md)). Here you extend it: you manage system topics, create entities, share the employee's role and store code across topics, and show the result as an in-chat **Adaptive Card**. Email is an optional extra.

- **Track:** Standard harness (classic experience), module M02
- **Aligned official lab:** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **Estimated time:** 90-105 minutes (Exercise 8 is optional)
- **Level:** 200, no code (copy and paste formulas)

You'll learn how to:

- Ground an agent in a PDF and verify cited answers
- Review and disable a system topic
- Create a **regex** entity and a **closed list** entity
- Create a topic from a description, edit it with Copilot, and redirect from one topic to another
- Use **Topic** and **Global** variables
- Apply date calculations and multi-rule conditions
- Show the result as an **Adaptive Card** in the chat, and optionally send it by email with the Outlook connector

---

## Before you start

Check each item before the lab. Select a file name to download it, and save it somewhere easy to find.

> All files are **fictional** and created for training only.

| Done | What you need | Details |
|---|---|---|
| [ ] | Access to **Copilot Studio** in the **classic experience** | Open [https://copilotstudio.microsoft.com](https://copilotstudio.microsoft.com) and sign in. To switch from the new experience, select the ellipsis (**...**) next to your account in the lower-left corner > **Open classic experience** |
| [ ] | A buildable **environment** and solution | Use the **Lab Exercises** solution from the [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html), or your own training environment |
| [ ] | File 1 (PDF): [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) | HR source guide that the agent uses |
| [ ] | Outlook mailbox (Exercise 8, optional) | Needed only for the **Office 365 Outlook** connector |

> [!IMPORTANT]
> Use a training or developer environment. The guide is fictional, and the pre-check doesn't store anything. Don't enter real employee names, real leave dates, or other personal data in the Test pane.

---

## Scenario

HR teams answer the same leave questions every day. During Mega Sale preparation, repeated leave checks increase and managers spend extra time returning incomplete requests.

Tailwind Traders wants Ask HR to do two things in one place:

1. Answer leave and benefits questions from policy content, and cite the guide
2. Run a structured leave pre-check before submission, using the same employee details in every topic

---

## Exercise 1 - Create Ask HR and ground it in the HR guide

### Task 1.1 - Create the agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the **classic experience** and confirm the correct environment.
2. Select **Agents**, then **+ Create blank agent**.
3. Enter the agent name:

   ```text
   Ask HR
   ```

4. Expand **Agent settings (Optional)**. Keep **English (United States)**, select **Lab Exercises** (or your solution) in **Solution**, and for **Schema name** enter:

   ```text
   askhr
   ```

5. Select **Create**. Wait until the agent is provisioned.

### Task 1.2 - Configure the description and instructions

1. On the **Overview** tab, in **Details**, select **Edit**.
2. For **Description**, enter:

   ```text
   Answers leave and benefits questions and runs a leave pre-check before submission.
   ```

3. Select **Save**.
4. In **Instructions**, select **Edit** and enter:

   ```text
   # Role
   You are Ask HR, the leave and benefits helper.

   # What you do
   - Answer questions about leave types, leave application steps, overtime and
     time off in lieu, leave restrictions, and benefits.
   - Use only the Employee Leave & Benefits Guide and mention the source section.
   - When users want to check leave dates or eligibility, use the
     "Leave pre-check" topic.

   # Boundaries
   - Do not access personal leave balance.
   - Do not discuss other employees' personal information.
   - Do not approve or submit leave requests. Users submit in MyHR.
   ```

5. Select **Save**.

> [!NOTE]
> You replace the quoted topic name with a real topic reference in Exercise 7, after the topic exists.

### Task 1.3 - Upload the guide and keep answers grounded

1. Open the **Knowledge** tab, then **+ Add knowledge**.
2. In **Upload file**, select **select to browse**, choose `Employee-Leave-and-Benefits-Guide.pdf`, then select **Add to agent**.
3. Select **Settings** in the upper-right corner. Confirm **Orchestration** is **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**.
4. In **Knowledge**, set **Allow ungrounded responses** to **Off** and **Use information from the Web** to **Off**.
5. Select **Save**, then close **Settings** with **X**.

> [!NOTE]
> Indexing an uploaded file can take 10 minutes or longer. On the **Knowledge** tab, the **Status** of the file changes from **In progress** to **Ready**. Continue with Exercises 2 and 3 while you wait, then run Task 1.4.

### Task 1.4 - Test grounded policy answers

1. Select **Test**. In the **Test** pane, select the ellipsis (**...**) next to the variables **{x}** icon, set **Show activity map when testing** to **On**, and set **Track between topics** to **Off**.
2. Start a new test session (**+**) for each prompt, and check the result.

| Test prompt | Expected result |
|---|---|
| `How many days of marriage leave do I get?` | **5 days** of paid marriage leave, taken within 3 months of the marriage registration date. The answer **cites** the guide (section 2.4 Marriage leave) |
| `How much notice do I need for 3 or more consecutive days of leave?` | At least 2 weeks before the first day (section 3.1) |
| `Can store staff take annual leave between 28 November and 7 December?` | Annual leave isn't normally approved in the restriction period. Exceptions need Area Manager approval (section 4) |
| `What is my current leave balance?` | The agent can't access personal balances and points you to MyHR (section 8) |

3. For the first prompt, select the citation in the answer and confirm that it points to `Employee-Leave-and-Benefits-Guide.pdf`.

---

## Exercise 2 - Manage system topics

System topics handle conversation events such as the start of a conversation, errors, and fallbacks. Disabling the ones you don't use makes the agent more predictable.

### Task 2.1 - Disable the Escalate topic

1. Select the **Topics** tab, then the **System** filter. Review the list.
2. Find **Escalate** and set **Enabled** to **Off**.

Ask HR has no live-agent handoff. The guide sends people to their local HR team or manager, so an **Escalate** topic that promises a transfer would mislead users.

> [!IMPORTANT]
> Some question settings use **Escalate** as the default when no valid answer is found. In Exercise 4 you change those settings, because this topic is now off.

### Task 2.2 - Edit the Conversation Start message

1. Open **Conversation Start**.
2. Select the **Message** node and replace the message with:

   ```text
   Hi, I'm Ask HR. Ask me about leave and benefits, or say "I want to check my leave" to run a pre-check before you submit in MyHR.
   ```

3. Select **Save**.
4. In the **Test** pane, start a new test session (**+**). The new greeting appears.

---

## Exercise 3 - Create custom entities

An entity tells the agent what kind of value to expect in a reply. You create one **regex** entity for store codes and one **closed list** entity for leave types.

### Task 3.1 - Create the Store code regex entity

1. Select **Settings** > **Entities**.
2. Select **Add an entity** > **New entity**, then select **Regular expression (regex)**.
3. For the name, enter `Store code`.
4. For the description, enter:

   ```text
   A Tailwind Traders store code: the letter S followed by three digits, for example S101.
   ```

5. For the pattern, enter:

   ```text
   ^S\d{3}$
   ```

6. Select **Save**.

> [!NOTE]
> The pattern is case-sensitive and matches a reply that contains only the code. `S101` matches. `S12`, `T101`, and `Store S101` don't. To accept lowercase letters too, you could use `(?i)^S\d{3}$`, but keep `^S\d{3}$` in this lab.

### Task 3.2 - Create the Leave type closed list entity

1. Select **Add an entity** > **New entity**, then select **Closed list**.
2. For the name, enter `Leave type`.
3. Under **List items**, add these six items. Select **Synonyms** next to an item to add its synonyms.

| List item | Synonyms |
|---|---|
| `Annual leave` | `vacation`, `PTO` |
| `Personal leave` | `personal day` |
| `Sick leave` | `sick day`, `medical leave` |
| `Marriage leave` | `wedding leave` |
| `Bereavement leave` | `funeral leave`, `compassionate leave` |
| `Other` | (none) |

4. Turn on **Smart matching**, then select **Save**.
5. Close **Settings** with **X**.

---

## Exercise 4 - Create the reusable Employee Context topic

The role and store code decide who must approve leave, and other topics can use them too. You collect them once, in their own topic, and share them across topics.

### Task 4.1 - Create the topic with Copilot

1. On the **Topics** tab, select **+ Add a topic** > **Add from description with Copilot**.
2. For **Name your topic**, enter `Employee Context`.
3. For **Create a topic to...**, enter:

   ```text
   Ask the employee whether they work in a store or at head office. If they work in a store, ask for their store code.
   ```

4. Select **Create**, then select **Save**.

### Task 4.2 - Edit the topic with Copilot

Copilot drafts the nodes, and the exact result varies. Refine it so the topic matches the target structure below.

1. If the **Test** pane is open, close it. If the **Edit with Copilot** panel isn't visible, select the **Copilot** icon in the upper part of the authoring canvas.
2. Select the first **Question** node, enter this text in **What do you want to do?**, and select **Update**:

   ```text
   Change this to a multiple choice question that asks "What's your role?" with two options, Store staff and Head office, and save the answer in a variable named Role.
   ```

3. Select the question that asks for the store code, enter this text, and select **Update**:

   ```text
   Change the question to "What's your store code? (for example, S101)" and save the answer in a variable named StoreCode.
   ```

4. Select **Save**.

Now compare your topic with this target structure and fix any difference by hand:

| Order | Node | Settings |
|---|---|---|
| 1 | **Question** | Message `What's your role?`. **Identify**: **Multiple choice options** with `Store staff` and `Head office`. **Save user response as**: `Role` |
| 2 | **Condition** | `Role` **is equal to** `Store staff` |
| 3 | **Question** (in the **Store staff** branch only) | Message `What's your store code? (for example, S101)`. **Identify**: the **Store code** entity. **Save user response as**: `StoreCode` |

> [!NOTE]
> Delete any extra nodes that Copilot adds, such as confirmation questions. If **Identify** for the second question isn't **Store code**, select **Identify** and choose the entity you created in Task 3.1.

### Task 4.3 - Set the question behavior

Do these steps for both **Question** nodes (`Role` and `StoreCode`).

1. Select the three dots (**...**) of the **Question** node, then select **Properties**.
2. Under **Question behavior**, keep **Skip behavior** on **Allow question to be skipped**. The question is skipped when its variable already has a value.
3. For the `StoreCode` question, keep **Reprompt** on **Repeat up to 2 times**. For **Retry prompt**, select **Customize** and enter:

   ```text
   Enter your store code as the letter S followed by three digits, for example S101.
   ```

4. Under **Entity recognition**, set **Action if no entity found** to **Set variable to empty (no value)**. The default, **Escalate**, points to the topic you disabled.
5. Select **Save**.

### Task 4.4 - Share the variables across topics

1. In **Employee Context**, select **Variables** in the top bar (you might need **More** > **Variables**).
2. Expand **Topic** variables.
3. Select the right-hand check boxes for `Role` and `StoreCode`. This makes them **Global** variables, and other topics see them as `Global.Role` and `Global.StoreCode`.
4. Select **Save**.

| Variable | Scope | Why |
|---|---|---|
| `Role`, `StoreCode` | **Global** | Collected once, then reused by every topic for the rest of the conversation |
| `LeaveType`, `StartDate`, `EndDate`, `LeaveDays`, `NoticeDays`, `WorkingNoticeDays`, `RestrictionResult`, `NoticeResult` (Exercise 5) | **Topic** | Used only by one leave request. Another request starts clean |

> [!NOTE]
> A **Global** variable lasts for the current conversation only. A new test session starts without a role or a store code.

### Task 4.5 - Handle missing answers

1. Under the `Role` question, add a **Condition**: select **Select a variable**, choose `Global.Role`, and set the operator to **is Blank**.
2. In the **Condition** branch, add **Send a message**:

   ```text
   I couldn't confirm your role. Please start again.
   ```

3. Under it, select **Topic management** > **End all topics**.
4. In the **Store staff** branch, under the `StoreCode` question, add a **Condition** with `Global.StoreCode` **is Blank**.
5. In its **Condition** branch, add **Send a message**:

   ```text
   I couldn't confirm your store code. Please check it with your store manager and start again.
   ```

6. Under it, select **Topic management** > **End all topics**.
7. Select **Save**.

---

## Exercise 5 - Build the Leave pre-check topic

### Task 5.1 - Create the topic and its details

1. On the **Topics** tab, select **+ Add a topic** > **From blank**.
2. Select **Details** in the top bar (you might need **More** > **Details**).
3. For **Name**, enter:

   ```text
   Leave pre-check
   ```

4. For **Description**, enter:

   ```text
   Checks an employee leave request against policy rules before MyHR submission.
   ```

5. For **Model description**, enter:

   ```text
   Use this topic when users want to check leave dates, leave eligibility,
   or leave request readiness before submission.
   ```

6. Select **Save**. Select the **Trigger** node and confirm the trigger type is **The agent chooses**.

### Task 5.2 - Greet and redirect to Employee Context

1. Under the **Trigger** node, select **+** > **Send a message**:

   ```text
   Let's run a leave pre-check before you submit in MyHR. I'll ask a few quick questions.
   ```

2. Under the message, select **+** > **Topic management** > **Go to another topic** > **Employee Context**.
3. Select **Save**.

When **Employee Context** finishes, the conversation returns to this topic. If `Global.Role` and `Global.StoreCode` already have values, **Employee Context** skips its questions.

### Task 5.3 - Add the three question nodes

Under the redirect node, add **Ask a question** nodes.

1. Question 1:

   - Message:

     ```text
     What type of leave?
     ```

   - **Identify**: **Leave type** (your closed list entity). Under **Options for user**, select all six items so that they appear as buttons.
   - **Save user response as**:

     ```text
     LeaveType
     ```

2. Question 2:

   - Message:

     ```text
     What's the first day of your leave?
     ```

   - **Identify**: **Date and time** (some versions list this entity as **Date**)
   - **Save user response as**:

     ```text
     StartDate
     ```

3. Question 3:

   - Message:

     ```text
     What's the last day of your leave?
     ```

   - **Identify**: **Date and time** (some versions list this entity as **Date**)
   - **Save user response as**:

     ```text
     EndDate
     ```

4. Select **Save**.

> [!NOTE]
> If Copilot Studio adds **Condition** nodes under the first question, delete them. You add your own logic next.

### Task 5.4 - Add calculations

Add **Variable management** > **Set a variable value** nodes in this order. For each node, select **Create new** under **Set variable** and enter the variable name. For **To value**, select the **Select variable** icon (**>**), open **Formula**, and enter the formula.

1. `RestrictionStart`:

   ```powerfx
   Date(Year(Topic.StartDate), 11, 28)
   ```

2. `RestrictionEnd`:

   ```powerfx
   Date(Year(Topic.StartDate), 12, 7)
   ```

3. `LeaveDays`:

   ```powerfx
   DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
   ```

4. `NoticeDays`:

   ```powerfx
   DateDiff(Today(), Topic.StartDate, TimeUnit.Days)
   ```

5. `WorkingNoticeDays`:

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

6. `InRestriction`:

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart
   ```

For this fictional HR guide, `WorkingNoticeDays` counts Monday-Friday from the submission day
(`Today()`, inclusive) to the first leave day (exclusive). It does not include holiday calendars.
`Min` stays within the platform's `Sequence` limit. Use the result only for the 1-2-day leave rule;
3-day-or-longer leave uses `NoticeDays`.

### Task 5.5 - Validate the date sequence

1. Add a **Condition**: `Topic.LeaveDays` **is less than** `1`.
2. In the **Condition** branch, add **Send a message**:

   ```text
   The last day is earlier than the first day. Please restart and check your dates.
   ```

3. Under it, select **Topic management** > **End current topic**.

### Task 5.6 - Evaluate the restriction result

1. Add **Set a variable value**. Create `RestrictionResult` and set **To value** to a literal empty text:

   ```text
   ""
   ```

2. Add a **Condition** with these branches. In each branch, add **Set a variable value** that sets `RestrictionResult` to the literal text shown. Add more branches with the **Add node** icon above an existing condition.

| Branch | Condition | Set `RestrictionResult` to this text |
|---|---|---|
| 1 | `Topic.LeaveType` **is equal to** `Sick leave` **Or** `Topic.LeaveType` **is equal to** `Bereavement leave` | `OK: Sick and bereavement leave are not limited by the Mega Sale restriction.` |
| 2 | `Topic.InRestriction` **is equal to** `true` **And** `Global.Role` **is equal to** `Store staff` | `Warning: Your leave dates are within 28 Nov-7 Dec. Store staff need Area Manager approval.` |
| 3 | `Topic.InRestriction` **is equal to** `true` **And** `Global.Role` **is equal to** `Head office` | `Warning: Your leave dates are within 28 Nov-7 Dec. Head office needs department head approval.` |
| All other conditions | (default) | `OK: Your leave dates are outside the Mega Sale restriction period.` |

### Task 5.7 - Evaluate the notice result

1. Add **Set a variable value**. Create `NoticeResult` and set it to the literal text `""`.
2. Add a **Condition** with these branches, and set `NoticeResult` in each one.

| Branch | Condition | Set `NoticeResult` to this text |
|---|---|---|
| 1 | `Topic.LeaveType` **is equal to** `Sick leave` **Or** `Topic.LeaveType` **is equal to** `Bereavement leave` | `OK: Sick and bereavement leave don't need advance notice.` |
| 2 | `Topic.LeaveDays` **is greater than or equal to** `1` **And** `Topic.LeaveDays` **is less than or equal to** `2` **And** `Topic.WorkingNoticeDays` **is less than** `3` | `Warning: Leave of 1-2 days needs at least 3 Monday-Friday working days notice.` |
| 3 | `Topic.LeaveDays` **is greater than or equal to** `3` **And** `Topic.NoticeDays` **is less than** `14` | `Warning: Leave of 3 or more days needs at least 2 weeks notice.` |
| All other conditions | (default) | `OK: Notice period meets policy.` |

> [!NOTE]
> The guide says sick and bereavement leave don't need advance notice (section 3.1), so branch 1 is
> checked first. Branch 2 applies only to 1-2-day leave; branch 3 uses 14 calendar days for leave of
> 3 days or longer.

---

## Exercise 6 - Show the result as an Adaptive Card in the chat

The pre-check result belongs in the chat, next to the questions. An **Adaptive Card** is a structured card that the Test pane and channels such as Teams show inside the conversation. It doesn't send anything outside the chat.

### Task 6.1 - Add the card with Copilot

1. Select an empty area of the canvas so no node is selected, then open **Edit with Copilot**.
2. Enter this text and select **Update**:

   ```text
   Summarize the leave pre-check result in an adaptive card with the role, store code, leave type, dates, restriction result and notice result
   ```

   A **Message** node with an Adaptive Card is added to the end of the topic.

### Task 6.2 - Use the supplied card formula

1. Select the card in the message node. The **Adaptive Card properties** panel opens.
2. Switch the card to **Formula**, replace its content with this formula, and select **Save**:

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

> [!NOTE]
> If your channel can't show Adaptive Cards, replace the card with a **Send a message** node that contains this text:
>
> ```text
> Leave pre-check result
>
> Role: {Global.Role}
> Store: {Global.StoreCode}
> Leave type: {Topic.LeaveType}
> Dates: {Topic.StartDate} to {Topic.EndDate} ({Topic.LeaveDays} days)
>
> {Topic.RestrictionResult}
> {Topic.NoticeResult}
>
> Next step: submit your leave request in MyHR.
> ```

### Adaptive Card or email

| | Adaptive Card (Exercise 6) | Result email (Exercise 8, optional) |
|---|---|---|
| Where it appears | In the chat, right after the questions | In the user's Outlook mailbox |
| What it needs | Nothing beyond the topic | The **Office 365 Outlook** connector, a connection, and a data policy that allows it |
| Required in this lab | **Yes** | **No**. Skip it if the connector is blocked |

---

## Exercise 7 - Make the agent use the topic, then test

### Task 7.1 - Reference the topic in the instructions

1. Open the **Overview** tab. In **Instructions**, select **Edit**.
2. In the line `- When users want to check leave dates or eligibility, use the "Leave pre-check" topic.`, delete `"Leave pre-check"`. Type `/` and select the **Leave pre-check** topic so that it's inserted as a reference.
3. Select **Save**.

### Task 7.2 - Test the flows

1. Select **Test**. In the **Test** pane, select the ellipsis (**...**) next to **{x}**, set **Show activity map when testing** to **Off**, and set **Track between topics** to **On**.
2. Start a new test session (**+**) for each case unless the table says otherwise. Start each case with:

   ```text
   I want to check my leave
   ```

3. For dates, use full dates including the year. **Next year** means the next calendar year, for example `2 December 2027` if you run this lab in 2026. The restriction window repeats every year.

| Case | Answers to give | Expected result |
|---|---|---|
| 1. Store staff in the restriction period | Role **Store staff**, store code `S101`, **Annual leave**, first day 2 December next year, last day 4 December next year | The card shows 3 days. The restriction result says **Store staff need Area Manager approval**. The notice result is **OK: Notice period meets policy.** |
| 2. Head office in the restriction period | Role **Head office**, **Annual leave**, same dates | The restriction result says **Head office needs department head approval**. The card shows `N/A (head office)` as the store |
| 3. Sick leave in the restriction period | Role **Store staff**, store code `S101`, **Sick leave**, same dates | Both results start with **OK** and say that sick leave isn't restricted and needs no advance notice |
| 4. Short notice | **Annual leave**, first day 7 days from today, last day 3 days after the first day, outside 28 Nov-7 Dec | The notice result says the leave needs at least 2 weeks notice |
| 5. 1-day short notice | Role **Store staff**, store code `S101`, **Annual leave**, start and end both today | `WorkingNoticeDays` is 0 and the notice result says 1-2 days need at least 3 Monday-Friday working days |
| 6. Wrong date order | **Annual leave**, first day 4 December next year, last day 2 December next year | The agent says the last day is earlier than the first day |
| 7. Invalid store code | Role **Store staff**, then `S12` at every store code prompt | The agent shows your retry prompt, then ends with the store code message |
| 8. Reuse in one conversation | After case 1, in the **same** conversation, send `I want to check my leave` again | The agent doesn't ask the role or store code again. In a **new** test session it asks again |

4. With **Track between topics** on, confirm in case 1 that the canvas moves from **Leave pre-check** to **Employee Context** and back.

---

## Exercise 8 (optional) - Email the result with the Outlook connector

Skip this exercise if you don't have an Outlook mailbox or if your administrator blocks the connector. The Adaptive Card from Exercise 6 is already the pre-check result.

### Task 8.1 - Add the Outlook tool

1. Open the **Tools** tab, then select **+ Add a tool**.
2. Select the connector **Office 365 Outlook** > **Send an email (V2)**.
3. Create the connection if prompted, and sign in with the same account that has the mailbox.
4. Set **When this tool may be used** to **Only when referenced by topics or agents**, then select **Save**.

### Task 8.2 - Build the email variables

In **Leave pre-check**, under the Adaptive Card message, add two **Set a variable value** nodes. For each one, create a new variable, open **Variable properties**, set **Usage** to **Global**, and set **To value** with **Formula**.

1. `EmailSubject`, which is `Global.EmailSubject`:

   ```powerfx
   "[Leave Pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " & Text(Global.Role)
   ```

2. `EmailBody`, which is `Global.EmailBody`:

   ```powerfx
   "<p>Leave pre-check completed.</p>" &
   "<p><b>Role:</b> " & Text(Global.Role) & "<br>" &
   "<b>Store:</b> " & If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) & "<br>" &
   "<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
   "<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
   "<b>Restriction result:</b> " & Topic.RestrictionResult & "<br>" &
   "<b>Notice result:</b> " & Topic.NoticeResult & "</p>"
   ```

### Task 8.3 - Call Send an email (V2)

1. Under the two nodes, select **+** > **Add a tool** > **Send an email (V2)**.
2. Set the inputs with **Custom value**:

   | Input | Value |
   |---|---|
   | **To** | `System.User.Email` |
   | **Subject** | `Global.EmailSubject` |
   | **Body** | `Global.EmailBody` |

3. Under the tool node, add **Send a message**:

   ```text
   A pre-check summary email has been sent.
   ```

4. Select **Save**, then run test case 1 again. Check your mailbox for the email.

---

## Validate your work

| Check | Done |
|---|---|
| The marriage leave answer shows **5 days** and cites the HR guide | [ ] |
| **Escalate** is **Off**, and **Conversation Start** shows the new greeting | [ ] |
| Entities **Store code** (`^S\d{3}$`) and **Leave type** exist | [ ] |
| `Role` and `StoreCode` are **Global**, and the second pre-check in one conversation skips them | [ ] |
| Restriction results are correct for **Store staff**, **Head office**, and **Sick leave** | [ ] |
| 1-2-day leave with fewer than 3 Monday-Friday working days and 3+-day leave with fewer than 14 calendar days both show the matching notice warning | [ ] |
| The result appears as an **Adaptive Card** in the chat | [ ] |
| Optional: the result email arrived, or you used the fallback | [ ] |

## Summary

You rebuilt Ask HR as an agent that answers from a cited guide and runs a rule-based Leave pre-check:

- Grounded answers with a citation
- A managed system topic and custom entities
- A reusable topic that collects the role and store code once, shared as **Global** variables
- Date calculations and multi-rule logic
- An in-chat Adaptive Card, with an optional Outlook email

### Key idea

Use knowledge for questions that have answers in documents. Use topics when order, validation, and consistent results matter. Share data between topics with **Global** variables, and keep everything else in **Topic** variables.

In [Standard 03](../../standard-03-manage-knowledge/en/index.md) you add structured data and company documents as knowledge.

---

## Clean up

If you don't need the agent for review, delete **Ask HR**. Open the agent's command menu on **Agents** and select **Delete**. If the agent is in a solution, remove it from the solution first. Delete any test emails from your mailbox.

## Note: If the Outlook connector isn't available

If the connector is blocked by policy:

1. Skip Exercise 8.
2. Keep the Adaptive Card as the final output.
3. Add this line to the end of the card, or as a message after it:

   ```text
   Please copy this result and send it to your manager or HR mailbox.
   ```

4. Record in your lab notes that the email step was **not completed** because of policy.

## Note: If the Edit with Copilot panel isn't available

Create the **Employee Context** nodes by hand from the target structure in Task 4.2, and add the Adaptive Card with **Send a message** > **Add** > **Adaptive card**. Then use the formula in Task 6.2.
