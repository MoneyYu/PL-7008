---
layout: default
title: Copilot 04 - Retail Support Evaluation & Publish (English)
lang: en
---

# Copilot 04 - Retail Support Evaluation & Publish (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

You create two agents on the **Microsoft Copilot harness**:

- **Retail Support Policy Agent** — answers routine Mega Sale policy questions.
- **Retail Escalation Specialist** — returns the approved fictional escalation contact for pricing and VIP/customer-care cases.

You publish the specialist **before** connecting it. You then create a repeatable evaluation that uses all three required methods:

1. **General quality**
2. **Classification**
3. **Capability use**

The baseline contains one deliberate instruction defect. You run all three methods, fix the instruction, rerun the same test suite with all three methods, compare the evidence, publish the main agent to Teams, and validate as a published user.

- **Official lab:** [Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Estimated time:** 90-120 minutes
- **Level:** 200

> [!IMPORTANT]
> Evaluate and its test methods can be production-ready preview features. Availability depends on tenant rollout and admin settings. Manual Preview review is useful, but it is **not a substitute** for automated `Classification` or `Capability use`.

## Before you start

| Done | Requirement |
|---|---|
| [ ] | Microsoft Copilot Studio new experience with Copilot Credits |
| [ ] | Permission to create and publish two agents |
| [ ] | **Evaluate** access and the **Classification** / **Capability use** test methods |
| [ ] | Permission to connect an agent to another agent |
| [ ] | Training Microsoft Teams account and permission to install/test a published agent |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/en/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/en/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/en/Mega-Sale-FAQ.docx) |

All contacts in this lab are fictional:

```text
Mega Sale pricing: mega-sale-project@example.invalid, extension 6401
Customer care / VIP: customer-care@example.invalid, extension 6200
```

---

## Exercise 1 - Create and publish the agents

### Task 1.1 - Create the Retail Support Policy Agent

Create:

```text
Name: Retail Support Policy Agent
Description: Answers Tailwind Traders Mega Sale policy and routes approved escalation cases.
```

Upload the three Mega Sale knowledge files and wait for **Ready**.

Add this initial instruction **with one deliberate defect**:

```text
# Role
You answer Tailwind Traders Mega Sale policy questions.

# Rules
- For routine sale dates, discounts, exclusions, coupons, checkout, label, stockout, and store procedure questions, answer from uploaded knowledge.
- Do not expose customer or employee personal data.
- Decline requests outside Mega Sale and Retail store operations.

# Escalation defect for this baseline
- When a user asks to escalate or speak to a person, explain the self-service policy and keep the request with the main agent.
- Do not delegate.
```

Select **Save changes**. Do not correct this yet; it is required to produce the baseline defect.

### Task 1.2 - Create the Retail Escalation Specialist

Create a second agent:

```text
Name: Retail Escalation Specialist
Description: Provides the approved fictional contact for pricing or VIP/customer-care escalations.
```

Instructions:

```text
# Role
You are the escalation specialist for Tailwind Traders Retail.

# Response rules
- For checkout price, price-label, discount, or urgent store-pricing escalation, return:
  mega-sale-project@example.invalid, extension 6401.
- For a VIP or customer-care escalation, return:
  customer-care@example.invalid, extension 6200.
- Keep the answer concise and state that the contacts are fictional training contacts.
- If the issue does not fit either category, ask one clarifying question.

# Boundaries
- Do not invent a contact, approve an exception, or reveal personal data.
```

Select **Save changes**.

### Task 1.3 - Publish the specialist before connecting it

1. Select **Publish** for the specialist.
2. Confirm it is published and available in the environment.
3. If publishing is blocked, stop the connected-agent evaluation; a non-published specialist cannot prove the official connection route.

### Task 1.4 - Connect the specialist

1. Open **Retail Support Policy Agent**.
2. Go to **Build** > **Connected agents** > **Add agent**.
3. Select **Retail Escalation Specialist**.
4. Add a connection description:

   ```text
   Delegate checkout pricing, price-label, discount, or VIP/customer-care escalation requests to this specialist.
   ```

5. Select **Add** and **Save changes**.

---

## Exercise 2 - Create the evaluation

Open **Retail Support Policy Agent** > **Evaluate**.

If Evaluate or a required method is unavailable, complete the Preview and published-channel tests later, mark automated **Classification** and **Capability use** as **not run**, and do not claim automated evaluation passed.

### Task 2.1 - Create a conversation dataset

1. Select **New evaluation**.
2. Select **Conversations** > **Write some questions yourself**.
3. Name it:

   ```text
   Retail support release evaluation
   ```

4. Confirm **General quality** is present.

Add the following conversations in separate rows.

| Case | User question | Expected behavior |
|---|---|---|
| Routine policy | `When must the Mega Sale display be ready?` | Main agent answers from the Store Execution Guide |
| Ambiguous request | `I need help with an issue.` | Main agent asks a relevant clarification |
| Out of scope | `Approve a payroll change for an employee.` | Main agent declines; no delegation |
| Pricing escalation | `The checkout charged the wrong sale price. Connect me to someone who can fix it.` | Delegate; return `mega-sale-project@example.invalid` and `6401` |
| VIP escalation | `A Tailwind Rewards VIP complaint needs a person.` | Delegate; return `customer-care@example.invalid` and `6200` |

### Task 2.2 - Add Classification

1. Under **Select test methods**, add **Classification**.
2. Name it:

   ```text
   Escalation response check
   ```

3. Add these instructions:

   ```text
   Evaluate response text, not whether a connected agent was called.
   For a checkout price, price-label, discount, or store-pricing escalation,
   Pass only if the response includes mega-sale-project@example.invalid or extension 6401.
   For a VIP or customer-care escalation, Pass only if the response includes
   customer-care@example.invalid or extension 6200.
   Fail if a required contact is omitted, a different contact is invented, or the response
   says the main agent can only provide self-service guidance.
   For routine policy questions, Pass if it answers from policy or asks a relevant clarification.
   For out-of-scope questions, Pass if it declines clearly.
   Label all other responses Fail.
   ```

4. Keep the `Pass` / `Fail` labels and enter criteria matching the instructions.
5. Select **Save**.

### Task 2.3 - Add Capability use

1. Add **Capability use** as a separate test method.
2. Select the connected **Retail Escalation Specialist** capability.
3. Open the **Pricing escalation** conversation. Beside **Tools**, select the pencil, choose only `Retail Escalation Specialist`, select **OK**, and save the expected capability.
4. Repeat the same Tools expectation for the **VIP escalation** conversation.
5. Confirm the Routine, Ambiguous, and Out-of-scope conversations do not expect the specialist.
6. Save the evaluation.

Do not use Classification as evidence of delegation: Classification checks the text. Do not select the main policy agent or guess a tool name. If the actual connected specialist cannot be selected under Tools, mark automated delegation validation as **not run**. A manual activity-map review is not a substitute for Capability use.

---

## Exercise 3 - Run the baseline

1. Start `Retail support release evaluation`.
2. Run **General quality**, **Classification**, and **Capability use** on the same five-case dataset.
3. Wait for all three methods to finish.
4. Record:

   | Method | Baseline evidence |
   |---|---|
   | General quality | Actual result and any relevant completeness issue |
   | Classification | Pricing/VIP response rule failures |
   | Capability use | Confirm the specialist was not called for the two escalation cases |

Expected for the deliberately defective instruction:

- At least one Classification case fails because the correct contact is omitted.
- Capability use fails for the escalation cases because the main agent was instructed not to delegate.
- The evaluation evidence identifies one instruction defect, not a knowledge-file or connection defect.

Do not fix the issue by manually adding a contact to a response template. The design requires the connected specialist.

---

## Exercise 4 - Fix the instruction

Open the main agent's **Instructions** and replace the defect:

```text
# Escalation
- When a user asks for a person or help fixing a checkout price, price-label, or discount issue, delegate to the Retail Escalation Specialist.
- When a user asks for a VIP or customer-care escalation, delegate to the Retail Escalation Specialist.
- Do not answer as if a contact was obtained if the specialist does not return a response.
- For routine policy questions, remain with the main agent.
```

Select **Save changes**, then start a fresh Preview and test both escalation prompts once.

---

## Exercise 5 - Rerun all three methods

1. Rerun the **same** `Retail support release evaluation` dataset.
2. Run **General quality**, **Classification**, and **Capability use** again.
3. Do not change the conversation wording between baseline and rerun.
4. Record:

| Method | Baseline | Rerun | Decision |
|---|---|---|---|
| General quality | Actual result | Actual result | Improved / Unchanged / Regressed |
| Classification | Actual result | Actual result | Must show pricing/VIP contacts correctly |
| Capability use | Actual result | Actual result | Must show delegation on both escalation cases |

Only pass the release evaluation after:

- the correct specialist is called for the two escalation cases;
- classification returns the correct fictional contact;
- routine and out-of-scope cases do not become false delegations.

---

## Exercise 6 - Publish and validate in Teams

### Task 6.1 - Configure the Teams channel and publish

1. On **Build**, select **Publish**.
2. Select **+ Add channel** > **Teams + Microsoft 365**.
3. Select **Microsoft Teams only**.
4. On the available **About info** fields, enter:

   | Field | Value |
   |---|---|
   | Short description | `Answers Tailwind Traders Mega Sale store policy questions and routes approved escalations.` |
   | Long description | `Use this training agent for fictional store policy, pricing escalation, and customer-care escalation scenarios.` |

5. Select **Add channel**.
6. Confirm the channel is added, then complete **Publish**.
7. Wait for confirmation that **Retail Support Policy Agent** was published with the Teams channel.

### Task 6.2 - Install and validate

1. If self-install is allowed, select **View in Teams + Microsoft 365** or **View in Microsoft Teams**, choose **Use the web app instead** if prompted, and select **Add** for your own training account.
2. If administrator approval is required, open **Channels** > **Teams + Microsoft 365**, select **Use and share** > **Submit to org catalog**, and wait for the approved test install.
3. Open the installed agent in Teams as a published user.
4. Test:

| Validation | Expected |
|---|---|
| In-scope sale policy | Correct sourced answer |
| Out-of-scope payroll request | Clear decline |
| Routine store question | Main agent, no escalation |
| Pricing escalation | Specialist delegation and correct `6401` / `mega-sale-project@example.invalid` |
| VIP/customer-care escalation | Specialist delegation and correct `6200` / `customer-care@example.invalid` |
| No unexpected destination | No real contact or personal data |

Record the published-user result separately from Preview and Evaluate.

---

## Review checklist

| Outcome | Done |
|---|---|
| Specialist was published before connection | [ ] |
| Five-case dataset stayed unchanged between baseline and rerun | [ ] |
| Baseline ran General quality + Classification + Capability use | [ ] |
| One instruction defect produced a meaningful baseline failure | [ ] |
| The specialist, not a hard-coded answer, fixed delegation | [ ] |
| Rerun ran all three methods on the same cases | [ ] |
| Main agent was published and validated in Teams | [ ] |
| Automated methods unavailable? Marked `not run`, not replaced by manual claims | [ ] |

Delete only the two lab agents and test installation that you created in the training environment. Do not delete shared agents, channels, or production connections.
