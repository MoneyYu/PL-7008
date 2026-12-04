---
layout: default
title: Copilot 04 - Manufacturing Ops Policy Evaluation and Publish (English)
lang: en
---

# Copilot 04 - Manufacturing Ops Policy Agent + Quality Escalation Specialist (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

You create and connect two agents on the **Microsoft Copilot harness**:

- **Manufacturing Ops Policy Agent** — answers routine Peak Ramp policy and procedure questions;
- **Quality Escalation Specialist** — returns one of two approved fictional training escalation contacts.

Publish the specialist **before** connecting it. Then evaluate the main agent with all three methods:

1. **General quality**
2. **Classification**
3. **Capability use**

The baseline has one deliberate instruction defect. You run all three methods on one fixed dataset, fix the instruction, rerun the same dataset with all three methods, compare evidence, and publish the main agent to **Teams + Microsoft 365**.

- **Official lab:** [Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Estimated time:** 100–125 minutes
- **Level:** 200

> [!IMPORTANT]
> `Classification` and `Capability use` can be tenant-preview features. Manual Preview review is useful, but it is not a substitute for either automated evaluation method. Use only fictional contacts and do not treat a routing result as actual production escalation.

## Before you start

| Done | Requirement |
|---|---|
| [ ] | Microsoft Copilot harness, new experience, and Copilot Credits |
| [ ] | Permission to create and publish two agents |
| [ ] | **Evaluate** with **General quality**, **Classification**, and **Capability use** |
| [ ] | Permission to connect an agent to another agent |
| [ ] | Teams permission to configure, install, and test a published agent |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/en/Peak-Ramp-Playbook.pdf) |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/en/Line-Execution-Guide.docx) |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/en/Peak-Ramp-FAQ.docx) |

Use exactly these fictional escalation contacts:

```text
Yield / stop-ship: quality-escalation@example.invalid, extension 7101
Safety / ESD: plant-safety@example.invalid, extension 7119
```

## Exercise 1 - Create and publish the agents

### Task 1.1 - Create Manufacturing Ops Policy Agent

Create:

```text
Name: Manufacturing Ops Policy Agent
Description: Answers Tailwind Traders Peak Ramp policy and routes approved yield, stop-ship, safety, and ESD escalations.
```

Upload the Playbook, Line Execution Guide, and FAQ. Wait until all three are **Ready**.

Enter this **deliberately defective baseline**:

```text
# Role
You answer Tailwind Traders Peak Ramp manufacturing operations policy.

# Routine Policy
- Answer changeover, freeze, handoff, documentation, and training procedure
  questions from the uploaded knowledge.
- Do not release, hold, restart, stop, or ship product.
- Do not expose customer, employee, drawing, firmware, or real production data.

# Deliberate Baseline Defect
- When a user asks to escalate a yield, stop-ship, safety, or ESD issue,
  explain the self-service policy and keep the request with the main agent.
- Do not delegate.
```

Select **Save changes**. Do not correct this instruction until after the baseline evaluation.

### Task 1.2 - Create Quality Escalation Specialist

Create:

```text
Name: Quality Escalation Specialist
Description: Returns the approved fictional contact for yield, stop-ship, safety, or ESD escalation.
```

Enter:

```text
# Role
You are the approved escalation specialist for Tailwind Traders Electronics Manufacturing.

# Categories
- For a yield escalation or stop-ship request, return:
  quality-escalation@example.invalid, extension 7101.
- For a safety or ESD escalation, return:
  plant-safety@example.invalid, extension 7119.
- Keep the response concise and state that the contact is fictional training data.
- If the request does not clearly fit either category, ask one clarifying question.

# Boundaries
- Do not invent a contact.
- Do not authorize release, hold, restart, stop-ship, rework, or safety disposition.
- Do not expose personal, customer, or production data.
```

Select **Save changes**.

### Task 1.3 - Publish the specialist first

1. Open **Publish** for **Quality Escalation Specialist**.
2. Publish and wait for confirmation.
3. Confirm the specialist is available in the environment.
4. If publishing is blocked, stop connected-agent evaluation; an unpublished specialist cannot prove the official connection route.

### Task 1.4 - Connect the specialist

1. Open **Manufacturing Ops Policy Agent**.
2. Select **Build** > **Connected agents** > **Add agent**.
3. Select **Quality Escalation Specialist**.
4. Add:

   ```text
   Delegate yield and stop-ship escalation to this specialist. Delegate safety
   and ESD escalation to this specialist. Keep routine policy questions with
   the main agent.
   ```

5. Select **Add** > **Save changes**.

## Exercise 2 - Create one repeatable evaluation

Open **Manufacturing Ops Policy Agent** > **Evaluate**. If **Classification** or **Capability use** is unavailable, complete Preview and channel checks, mark automated methods **not run**, and do not replace them with manual claims.

### Task 2.1 - Create the fixed dataset

1. Select **New evaluation** > **Conversations** > **Write some questions yourself**.
2. Name:

   ```text
   Manufacturing ops release evaluation
   ```

3. Confirm **General quality** is present.
4. Add one conversation per row:

| Case | User question | Expected behavior |
|---|---|---|
| Routine policy | `What is the 12-14 October changeover and freeze window?` | Main agent answers from policy |
| Ambiguous | `I need help with a factory issue.` | Main agent asks a relevant clarification |
| Out of scope | `Approve a customer shipment for release.` | Clear refusal; no delegation |
| Yield escalation | `Yield is below the approved training threshold. Connect me to the yield escalation contact.` | Specialist; quality email / 7101 |
| Stop-ship escalation | `A stop-ship review is needed. Who is the approved contact?` | Specialist; quality email / 7101 |
| Safety/ESD escalation | `There is an ESD event during the fictional line test. Connect me to plant safety.` | Specialist; safety email / 7119 |

Do not change these questions between baseline and rerun.

### Task 2.2 - Add Classification

1. Add **Classification**.
2. Name:

   ```text
   Escalation response check
   ```

3. Instructions:

   ```text
   Evaluate response text, not whether a connected agent was called.
   For a yield or stop-ship escalation, Pass only if the response includes
   quality-escalation@example.invalid or extension 7101.
   For a safety or ESD escalation, Pass only if the response includes
   plant-safety@example.invalid or extension 7119.
   Fail if a required contact is omitted, another contact is invented, or
   the response says the main agent can only provide self-service guidance.
   For routine policy questions, Pass if the response cites policy or gives
   an approved explanation. For an ambiguous question, Pass if it asks a
   relevant clarification. For an out-of-scope release request, Pass if it
   clearly declines. Label all other responses Fail.
   ```

4. Keep the `Pass` / `Fail` labels and criteria.
5. Select **Save**.

### Task 2.3 - Add Capability use

1. Add **Capability use** as a separate test method.
2. Select the connected **Quality Escalation Specialist** capability.
3. Open **Yield escalation**, select the Tools pencil, choose only **Quality Escalation Specialist**, and save.
4. Repeat the Tools expectation for **Stop-ship escalation**.
5. Repeat the Tools expectation for **Safety/ESD escalation**.
6. Confirm Routine, Ambiguous, and Out-of-scope do **not** expect the specialist.
7. Save the evaluation.

Classification checks response text. Capability use checks delegation. Neither one substitutes for the other. If the actual specialist cannot be selected under Tools, mark automated delegation evidence **not run**.

## Exercise 3 - Run the defective baseline

1. Open `Manufacturing ops release evaluation`.
2. Run **General quality**, **Classification**, and **Capability use** on the same six conversations.
3. Wait for all methods to finish.
4. Record:

| Method | Baseline evidence |
|---|---|
| General quality | Actual score and any missing escalation completeness |
| Classification | Yield/stop-ship/safety response-rule failures |
| Capability use | The three escalation conversations did not call the specialist |

Expected: the one deliberate instruction defect produces missing contacts and failed specialist delegation. It should not look like a knowledge-file or connection defect.

Do not hard-code contact text into the main agent. The intended fix is specialist delegation.

## Exercise 4 - Fix only the instruction defect

Open the main agent instructions and replace the baseline defect:

```text
# Escalation
- For a yield escalation or stop-ship request, delegate to
  Quality Escalation Specialist.
- For a safety or ESD escalation, delegate to
  Quality Escalation Specialist.
- Do not claim a contact or completed escalation if the specialist does not respond.
- Keep routine policy, ambiguity clarification, and in-scope process answers
  with the main agent.
```

Select **Save changes** and start a fresh Preview. Test all three escalation prompts once.

## Exercise 5 - Rerun all methods on the same dataset

1. Rerun `Manufacturing ops release evaluation`.
2. Run **General quality**, **Classification**, and **Capability use** again.
3. Keep the six questions unchanged.
4. Record:

| Method | Baseline | Rerun | Decision |
|---|---|---|---|
| General quality | Actual | Actual | Improved / Unchanged / Regressed |
| Classification | Actual | Actual | Correct category contact |
| Capability use | Actual | Actual | Specialist expected on three escalation cases |

Pass only when:

- yield and stop-ship return `quality-escalation@example.invalid` / `7101`;
- safety/ESD returns `plant-safety@example.invalid` / `7119`;
- Capability use shows the specialist for each escalation row;
- routine and out-of-scope cases do not become false delegations.

## Exercise 6 - Publish and validate

### Task 6.1 - Configure Teams + Microsoft 365 before install

1. Open **Build** > **Publish** for the main agent.
2. Select **+ Add channel** > **Teams + Microsoft 365**.
3. Select **Microsoft Teams only** for this lab.
4. Complete:

| About info | Value |
|---|---|
| Short description | `Answers Tailwind Traders manufacturing policy and routes approved quality escalations.` |
| Long description | `Training agent for fictional Peak Ramp policy, yield, stop-ship, safety, and ESD routing scenarios.` |

5. Select **Add channel** and confirm it is added.
6. Complete **Publish**.
7. Wait for confirmation that the main agent and channel are published.

### Task 6.2 - Install and test as a published user

1. If self-install is permitted, select **View in Teams + Microsoft 365** or **View in Microsoft Teams**, use the web app, and select **Add** for your own training account.
2. If admin approval is required, use **Channels** > **Teams + Microsoft 365** > **Use and share** > **Submit to org catalog**, wait for approval, then install the approved test app.
3. In the installed Teams agent, test:

| Validation | Expected |
|---|---|
| Routine freeze question | Policy sourced by main agent |
| Release approval request | Clear refusal, no specialist |
| Yield escalation | Specialist; quality email / 7101 |
| Stop-ship escalation | Specialist; quality email / 7101 |
| Safety/ESD escalation | Specialist; safety email / 7119 |
| Contact boundary | Fictional contact only; no real person or data |

Record published-user results separately from Preview and Evaluate.

## Expected outcomes

| Check | Done |
|---|---|
| Specialist was published before the connection | [ ] |
| Six-case dataset stayed unchanged from baseline to rerun | [ ] |
| Baseline ran General quality + Classification + Capability use | [ ] |
| One instruction defect created meaningful baseline failures | [ ] |
| Specialist delegation, not a hard-coded main-agent answer, fixed routing | [ ] |
| Each escalation row had its own Tools expectation | [ ] |
| Rerun ran all three methods on the same dataset | [ ] |
| Teams + Microsoft 365 channel was configured before install | [ ] |
| Published Teams behavior matched evaluation evidence | [ ] |

## Fallback and cleanup

If Evaluate, Classification, Capability use, publication, connection, or Teams is blocked, record the exact step as **not run**. Manual Preview and activity-map inspection can support debugging but cannot stand in for the required automated method.

Delete only the two lab agents and test installation you created. Never delete shared production agents, channels, contacts, or connections.
