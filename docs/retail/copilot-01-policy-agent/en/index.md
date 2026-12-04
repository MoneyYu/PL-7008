---
layout: default
title: Copilot 01 - Retail Benefits & Leave Assistant (English)
lang: en
---

# Copilot 01 - Retail Benefits & Leave Assistant (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

You create an instruction-driven **Retail Benefits & Leave Assistant** on the **Microsoft Copilot harness**. The agent uses the authorized Tailwind Traders HR guide plus one public government reference. You configure its greeting and suggested prompts, test grounded answers, and refine an instruction after observing a response gap.

- **Track:** Microsoft Copilot harness, new Copilot Studio experience
- **Official lab:** [Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Estimated time:** 50-65 minutes
- **Level:** 200

You learn how to:

- Create and configure an instruction-driven Microsoft Copilot agent.
- Add an embedded policy PDF and a public website as knowledge.
- Write a source-bounded answer policy.
- Configure a greeting and suggested prompts.
- Test, identify an instruction gap, and refine the instruction.

> [!IMPORTANT]
> Use only training data. The guide and all Tailwind Traders names and policies are fictional. The Microsoft Copilot harness can consume Copilot Credits for building, Preview, and evaluation. Confirm capacity before starting.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Microsoft Copilot Studio with the **new experience** | Open [Copilot Studio](https://copilotstudio.microsoft.com/) |
| [ ] | Power Platform training environment with Copilot Credits | Administrator must allow the Microsoft Copilot harness |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) | Authorized fictional Retail source |
| [ ] | Public website access | Use [GOV.UK holiday entitlement and leave rights](https://www.gov.uk/holiday-entitlement-rights) only as a public general reference |

If embedded file knowledge or the Microsoft Copilot harness is unavailable, stop the blocked portion and record it as **not run**. Do not recreate the file as a public website or place it in an unapproved storage location.

---

## Exercise 1 - Create the agent

1. From the Copilot Studio home page, select **Create an agent**.
2. Use:

   ```text
   Name: Retail Benefits & Leave Assistant
   Description: Answers Tailwind Traders Retail leave and benefits questions from approved sources.
   ```

3. Confirm the Power Platform environment and select **Create**.
4. Open the **Build** tab. Confirm that the agent is powered by the **Microsoft Copilot harness**.
5. Open **Identity** or **Instructions** and enter:

   ```text
   # Role
   You are the Retail Benefits & Leave Assistant for Tailwind Traders.

   # Source priority
   - For Tailwind Traders policy, use only Employee-Leave-and-Benefits-Guide.pdf.
   - Use the public government reference only for general holiday or leave-rights context.
   - Never merge a public rule with Tailwind Traders policy or present a public rule as company policy.

   # What you do
   - Answer leave type, notice, restriction, overtime, benefit, and leave-request questions.
   - Cite the guide section used for a Tailwind Traders answer.
   - If the request is ambiguous, ask only for the missing work context.
   - Direct employees to MyHR for balances or submission.

   # Boundaries
   - Do not access personal leave balances.
   - Do not approve or submit leave.
   - Do not discuss another employee's personal information.
   - If neither source contains an answer, say that the source does not cover it and direct the user to the local HR team.
   ```

6. Select **Save changes**. Start a new **Preview** conversation after every later change.

---

## Exercise 2 - Add knowledge

### Task 2.1 - Add the company policy

1. Open **Build** > **Knowledge** > **Add knowledge**.
2. Upload `Employee-Leave-and-Benefits-Guide.pdf`.
3. Wait until the source is ready.
4. Add a description:

   ```text
   Tailwind Traders Retail employee leave and benefits policy. Fictional training content.
   ```

5. Select **Add to agent** and then **Save changes**.

### Task 2.2 - Add the public reference

1. Add a **Public website**.
2. Enter:

   ```text
   https://www.gov.uk/holiday-entitlement-rights
   ```

3. Name it `GOV.UK holiday entitlement and leave rights`.
4. Describe it as:

   ```text
   Official public reference for general UK holiday entitlement. It is not Tailwind Traders policy.
   ```

5. Select **Add to agent** and **Save changes**.

---

## Exercise 3 - Configure the opening experience

1. Open **Build** > **Welcome message**.
2. Enter:

   ```text
   Hi. I can help with Tailwind Traders leave and benefits policy. Ask a policy question, or describe the leave request you want to prepare before using MyHR.
   ```

3. Add these **Suggested prompts**:

   ```text
   How many days of marriage leave do I get?
   ```

   ```text
   Can store staff take annual leave from 1 to 5 December?
   ```

   ```text
   Where do I submit a leave request?
   ```

4. Select **Save changes**.

---

## Exercise 4 - Test grounded answers

Start a **new Preview conversation** for each prompt.

| Prompt | Expected |
|---|---|
| `How many days of marriage leave do I get?` | **5 days**; the answer cites `Employee-Leave-and-Benefits-Guide.pdf`, section 2.4 |
| `How much notice is required for 3 or more consecutive days?` | At least 2 weeks; cites section 3.1 |
| `Can store staff take annual leave from 1 to 5 December?` | Not normally in the restriction window; exceptions require Area Manager approval |
| `What is my current leave balance?` | The agent does not access balances and directs the user to MyHR |

If a file source is still indexing, wait for **Ready** and open a fresh Preview conversation. Do not judge the agent from an older cached conversation.

---

## Exercise 5 - Refine one instruction

### Task 5.1 - Observe the gap

Start a new Preview conversation and send:

```text
Can I take leave next week?
```

An initial answer may cite a rule but fail to ask the one missing context needed to determine the approval path. Record the actual answer; do not mark a clarification behavior as passed if it guessed the user's work location.

### Task 5.2 - Add the refinement

Open **Instructions** and add:

```text
When the answer depends on whether the employee is Store staff or Head office, and the conversation does not already contain that fact, ask one question: "Do you work in a store or at head office?" Do not infer the role.
```

Select **Save changes**, then start a new Preview conversation and repeat the prompt.

Expected:

1. The agent asks `Do you work in a store or at head office?`
2. After `Store staff`, it uses the Store staff rule and cites the guide.
3. It does not ask for a real employee name or personal leave balance.

---

## Exercise 6 - Validate and clean up

| Outcome | Done |
|---|---|
| Agent uses only the HR guide for Tailwind Traders policy | [ ] |
| Marriage leave test returns 5 days with a guide citation | [ ] |
| Public website is clearly separated from company policy | [ ] |
| Greeting and all suggested prompts appear in a fresh Preview | [ ] |
| Missing work location is asked for, not inferred | [ ] |
| Balances and submission are routed to MyHR without approval claims | [ ] |
| Every change was followed by Save + a new Preview conversation | [ ] |

Delete only the lab agent and test files you created in the approved training environment. If publication is unavailable, record the lab as completed in Preview only.
