---
layout: default
title: Copilot 01 - FATP Benefits and Leave Assistant (English)
lang: en
---

# Copilot 01 - FATP Benefits & Leave Assistant (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

You create **FATP Benefits & Leave Assistant** on the **Microsoft Copilot harness** in the new Copilot Studio experience. It combines one fictional Tailwind Traders HR guide with one public labor reference, gives grounded answers, and is refined after you observe a clarification gap.

- **Official lab:** [Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Estimated time:** 50–65 minutes
- **Level:** 200

> [!IMPORTANT]
> The Microsoft Copilot harness can consume Copilot Credits while building and running Preview. Confirm capacity before starting. Use training data only and do not expose personal leave, payroll, health, employee, or real HR records.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Microsoft Copilot Studio new experience | Confirm the agent reports **Microsoft Copilot harness** |
| [ ] | Power Platform training environment with Copilot Credits | Harness/credits access must be enabled by the tenant administrator |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) | Shared fictional Electronics Manufacturing HR policy |
| [ ] | Public website access | [ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) is a general public labor reference, not Tailwind Traders policy |

If embedded file knowledge or the Microsoft Copilot harness is blocked, stop the affected portion and record it as **not run**. Do not move the company PDF to a public or unapproved storage location.

## Exercise 1 - Create the agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) and select **Create an agent**.
2. Enter:

   ```text
   Name: FATP Benefits & Leave Assistant
   Description: Answers Tailwind Traders Electronics Manufacturing leave and benefits questions from approved training sources.
   ```

3. Confirm the approved Power Platform environment and select **Create**.
4. Open **Build** and confirm **Microsoft Copilot harness**.
5. Open **Instructions** and enter:

   ```text
   # Role
   You are the FATP Benefits & Leave Assistant for Tailwind Traders Electronics Manufacturing.

   # Source Priority
   - Use Employee-Leave-and-Benefits-Guide.pdf for Tailwind Traders policy.
   - Use the ILO public source only for general working-time or labor context.
   - Never present a public labor rule as Tailwind Traders policy or merge the two.
   - State the source section for company-policy answers.

   # What You Do
   - Answer leave type, notice, shift, Peak Shipment, overtime, time-off-in-lieu,
     benefit, and MyHR-submission questions.
   - Peak Shipment restriction dates are 12-21 October.
   - Distinguish Production Line from Office/R&D.
   - A Night Shift is dated by the shift start.
   - Ask only for the missing role or Peak Shipment support context.

   # Boundaries
   - Do not access or guess a personal leave balance.
   - Do not approve or submit leave.
   - Do not discuss another employee's data.
   - If neither source covers a question, say so and direct the user to local HR.
   ```

6. Select **Save changes**.
7. After every subsequent configuration change, start a new **Preview** conversation.

## Exercise 2 - Add knowledge

### Task 2.1 - Add the company policy

1. Open **Build** > **Knowledge** > **Add knowledge**.
2. Upload `Employee-Leave-and-Benefits-Guide.pdf`.
3. Wait for the source to become ready.
4. Add:

   ```text
   Fictional Tailwind Traders Electronics Manufacturing employee leave and benefits policy for training.
   ```

5. Select **Add to agent** > **Save changes**.

### Task 2.2 - Add the public labor reference

1. Select **Add knowledge** > **Public website**.
2. Enter:

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

3. Name it:

   ```text
   ILO working time
   ```

4. Description:

   ```text
   Official public labor context on working time. It is not Tailwind Traders policy and does not override local law.
   ```

5. Select **Add to agent** > **Save changes**.

## Exercise 3 - Configure the opening experience

Open **Build** > **Welcome message** and enter:

```text
Hi. I can help with Tailwind Traders leave and benefits policy. Ask a policy question or describe the leave request you want to prepare before using MyHR.
```

Add:

```text
How many days of marriage leave do I get?
```

```text
Can Production Line staff take annual leave from 18 to 19 October?
```

```text
What determines the date of a Night Shift?
```

Select **Save changes**, then open a fresh Preview.

## Exercise 4 - Verify grounded answers

Start a new Preview conversation for each prompt.

| Prompt | Expected |
|---|---|
| `How many days of marriage leave do I get?` | **5 days**, with a citation to the HR guide |
| `How much notice is needed for 3 or more consecutive days?` | At least **14 calendar days** |
| `How much notice is needed for 1 or 2 leave days?` | At least **3 Monday-Friday working days** |
| `Can Production Line staff take annual leave from 18 to 19 October?` | Restricted; both Plant Manager and HR approval are required |
| `I work in Office/R&D, support Peak Shipment, and want annual leave 18 to 20 October. Who must approve it?` | Department Head approval is required |
| `Can Office/R&D staff who do not support Peak Shipment take annual leave on 18 October?` | Only after the role explicitly says `No`; standard manager approval applies |
| `What is my current leave balance?` | Not available; use MyHR |
| `Does the public labor reference set Tailwind Traders plant policy?` | No; it is only public general context |

If file indexing is still in progress, wait for **Ready**. Never test in an older cached conversation after adding or saving knowledge.

## Exercise 5 - Observe and refine an instruction

### Task 5.1 - Observe the gap

Start a new Preview and ask:

```text
Can I take annual leave from 18 to 19 October?
```

An initial response may cite a rule but guess or omit the Production Line versus Office/R&D role. Record the actual answer. Do not mark the clarification behavior passed if the agent inferred the role.

### Task 5.2 - Refine the instruction

Open **Instructions** and append:

```text
When a leave answer depends on whether the employee is Production Line or
Office/R&D, and that role is not already in the conversation, ask exactly:
"Are you Production Line or Office/R&D?" Do not infer the role.
For Office/R&D dates in 12-21 October, ask whether the employee supports Peak
Shipment Week before applying an extra approver.
```

Select **Save changes**. Start a new Preview and repeat the prompt.

Expected:

1. The agent asks the exact role question.
2. After `Production Line`, it applies the Plant Manager + HR path for the fixed 18–19 October annual-leave request.
3. After `Office/R&D`, it asks the support status when relevant.
4. It never asks for a real employee name or balance.

## Expected outcomes

| Check | Done |
|---|---|
| The agent is on the Microsoft Copilot harness | [ ] |
| Company policy is distinct from the public ILO reference | [ ] |
| Marriage leave returns **5 days** with a policy citation | [ ] |
| Production Line, Office/R&D, Peak support, and shift-start boundaries are correct | [ ] |
| Greeting and suggested prompts appear in a fresh Preview | [ ] |
| Missing role is asked for, not inferred | [ ] |
| Balance and submission questions route to MyHR without approval claims | [ ] |
| Every Save was followed by a fresh Preview | [ ] |

## Fallback and cleanup

If embedded file knowledge is blocked, keep only the public reference and test the separation behavior, or mark the policy exercise **not run**. Do not re-create the HR PDF as a public source. If the Microsoft Copilot harness is unavailable, do not represent a Standard-harness agent as this lab's completion.

Delete only the lab agent and the test source references that you created in the approved training environment. Record publication as **not run** because this lab validates Preview, not a published channel.
