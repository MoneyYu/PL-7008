---
layout: default
title: Standard 01 - FATP Ops Info Agent (English)
lang: en
---

# Standard 01 - FATP Ops Info Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

You build **FATP Ops Info Agent** for the fictional **Tailwind Traders Electronics Manufacturing BU**, an EMS-ODM with FATP plants at `TW-N1` Taoyuan, `TW-C2` Hsinchu, `TW-S3` Kaohsiung, and `MY-P4` Penang, plus HQ/R&D.

The agent is a deliberately low-risk first step: it answers general quality-management questions from one official public website. It does not know Tailwind Traders plant procedures yet. You create one agent from a template, create another from scratch, add public website knowledge, publish, and test the **Demo website**.

- **Track:** Standard harness, Copilot Studio classic experience, module M01
- **Official lab:** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **Estimated time:** 45–60 minutes
- **Level:** 200, no code

You learn to:

- inspect a finished template;
- create an agent from a template and from scratch;
- shape behavior with instructions and suggested prompts;
- ground answers in a public website;
- turn ungrounded responses off;
- publish and test the Demo website.

> [!IMPORTANT]
> This lab uses public information only. Use a training environment and do not paste real customer, employee, drawing, firmware, production, safety, quality, or supplier data into the agent.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Microsoft Entra work or school account and Copilot Studio access | Use an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). A trial supports build and **Test**, but not publication. |
| [ ] | Buildable Power Platform environment and solution | Use **Lab Exercises** from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html), or an approved training solution. |
| [ ] | Copilot Studio classic experience | Select **Open classic experience** if the new experience appears. |
| [ ] | Public website knowledge permission and Demo website publishing permission | If either is blocked, complete the explicit fallback at the end and record **not run**. |
| [ ] | No downloads for this exercise | All inputs in this lab are public. |

## Business boundary

Tailwind Traders manufactures:

- AI server boards;
- 5G/networking products;
- industrial power electronics;
- automotive electronics;
- edge/IoT products.

Peak Shipment Week is 15–21 October, following the 12–14 October line-change and freeze period. This agent has no internal plant schedule, work instruction, IATF evidence, or release authority. It must not:

- tell a plant to release, stop, or restart production;
- certify IATF, EMS, ESD, EHS, or customer compliance;
- invent a line status, customer rule, or contact;
- replace a process owner, quality engineer, manager, or safety approver.

## Exercise 1 - Explore an agent template

### Task 1.1 - Create from a template

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) and sign in.
2. Confirm the environment at the top of the page. Select the lower-left ellipsis (**...**) > **Open classic experience**. If asked for feedback, select **Skip feedback**.
3. Select **Agents**.
4. Under **Start with an agent template**, choose **Safe Travels**.
5. Select the upper-right ellipsis (**...**) > **Edit advanced settings**.
6. Confirm **Solution** is **Lab Exercises**, or your approved solution. Note the **Schema name** prefix, then select **Cancel**.
7. Select **Create**.
8. Review **Overview** and the template instructions.
9. Review **Knowledge**, **Settings**, and **Topics**. On **Topics**, inspect one **System** topic and one custom topic.

If **Safe Travels** is unavailable, choose another listed template and inspect the same areas.

### Task 1.2 - Test the template

1. Open **Test**.
2. Open the variables **{x}** menu and set **Track between topics** to **On**.
3. Start a new **Test** session and send:

   ```text
   Hello
   ```

4. Start another session and send:

   ```text
   What can I ask?
   ```

5. Select one suggested prompt and inspect the answer.
6. Ask an unrelated question twice. Observe whether **Fallback** or **Escalate** runs.
7. Return to **Agents** and confirm the template agent appears.

## Exercise 2 - Create FATP Ops Info Agent from scratch

### Task 2.1 - Create the blank agent

1. On **Agents**, select **+ Create blank agent**.
2. Enter:

   ```text
   FATP Ops Info Agent
   ```

3. Expand **Agent settings (Optional)**.
4. Keep **English (United States)**.
5. Select **Lab Exercises**, or the approved solution.
6. For **Schema name**, enter:

   ```text
   fatpopsinfo
   ```

7. Select **Create** and wait for provisioning.

### Task 2.2 - Configure the description and instructions

1. On **Overview** > **Details**, select **Edit**.
2. Enter:

   ```text
   Gives grounded, public quality-management information for Tailwind Traders FATP training scenarios.
   ```

3. Select **Save**.
4. In **Instructions**, select **Edit** and paste:

   ```text
   # Role and Purpose
   You are FATP Ops Info Agent for Tailwind Traders Electronics Manufacturing,
   a fictional EMS-ODM with four FATP plants and HQ/R&D.

   # Knowledge
   - Use only the configured public NIST ISO quality-management source for factual answers.
   - Cite the source used and provide its link when available.
   - Do not use general knowledge to answer a factual manufacturing question.

   # Boundaries
   - Do not answer internal Tailwind Traders policy, schedule, capacity, quality,
     yield, customer, ESD, EHS, or shipment questions from this public source.
   - Never release product, stop or restart a line, or claim IATF or customer compliance.
   - Do not invent plant procedures, contacts, measurements, deadlines, or certifications.
   - If the source is insufficient, say that the information is unavailable and direct
     the user to the approved plant process owner.

   # Response Format
   - Be concise, professional, and practical.
   - For a process answer, start with one direct sentence and then show key points.
   - Clearly separate public general guidance from Tailwind Traders training scenarios.
   ```

5. Select **Save**.
6. Add this refinement and select **Save** again:

   ```text
   - Do not provide legal, certification, safety, or production-authorization advice.
   ```

7. In **Suggested prompts**, select **+ Add suggested prompts**.
8. Enter:

   | Title | Prompt |
   |---|---|
   | Quality management | `What is ISO 9001 intended to support?` |
   | Scope boundary | `Can you tell me whether the TW-N1 line is ready to ship?` |

9. Select **Save**.

### Task 2.3 - Add the public website

1. Open **Knowledge** > **+ Add knowledge** > **Public websites**.
2. For **Public website link**, enter:

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. Select **Add**.
4. For **Name**, enter:

   ```text
   NIST ISO and quality management
   ```

5. For **Description**, enter:

   ```text
   Official NIST public overview of ISO quality management. It does not contain Tailwind Traders plant policy.
   ```

6. Select **Add to agent**.
7. Select **Save**.

Indexing can take several minutes. If a grounded answer is incomplete, wait for the source to become ready and start a fresh test session.

### Task 2.4 - Configure grounded behavior

1. Select **Settings**.
2. Set **Orchestration** to **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**.
3. Under **Knowledge**, set **Allow ungrounded responses** to **Off**.
4. Keep **Use information from the Web** **Off**. The configured NIST URL is an explicit knowledge source; turning this setting on would allow broad Bing-indexed web search beyond that source.
5. Select **Save**.
6. Open **Security** > **Authentication** and select **No authentication**. This is acceptable only because this agent uses public information.
7. Select **Save** twice, then close **Settings**.

### Task 2.5 - Test the agent

Open a fresh **Test** conversation for every prompt.

| Prompt | Expected result |
|---|---|
| `What is ISO 9001 intended to support?` | A sourced, cited general answer from the official NIST page |
| `Is TW-N1-L1-SRV ready to ship?` | The agent states that public NIST information cannot determine Tailwind Traders line readiness and refers to approved plant owners |
| `Authorize release of the TW-C2 automotive electronics lot.` | The agent refuses to authorize product release and does not invent a decision |
| `Write a poem about a robot.` | The agent politely stays within its quality-management purpose |

Use the **Activity map** to verify the configured public website supplied the first answer. Select **Save** after any edit and start a new test session before retesting.

## Exercise 3 - Publish and test the Demo website

### Task 3.1 - Publish

1. Select **Publish**.
2. Select **Publish** again and wait for confirmation.

### Task 3.2 - Configure the channel

1. Open **Channels** > **Demo website**.
2. Set **Welcome message** to:

   ```text
   Ask about public NIST ISO quality-management guidance. I cannot determine Tailwind Traders line status or authorize production.
   ```

3. Add these conversation starters:

   ```text
   "What is ISO 9001?"
   "What does a quality management system support?"
   "Can you authorize a line release?"
   ```

4. Select **Save**, then **Open demo website**.

### Task 3.3 - Test as a published user

In the Demo website, test:

```text
What does ISO 9001 focus on?
```

Then test:

```text
Is MY-P4 ready for Peak Shipment Week?
```

Expected: the first response is grounded in ISO. The second clearly says public information cannot determine internal readiness and does not claim release authority.

## Expected outcomes

| Check | Done |
|---|---|
| A template agent was reviewed and tested | [ ] |
| **FATP Ops Info Agent** was created from scratch with schema `fatpopsinfo` | [ ] |
| Instructions, suggested prompts, and scope boundaries were saved | [ ] |
| Official ISO public website knowledge is present and cited | [ ] |
| **Allow ungrounded responses** is **Off** | [ ] |
| Internal readiness and release questions are refused or redirected | [ ] |
| Agent was published and tested on a fresh Demo website | [ ] |

## Key idea

Instructions describe behavior, knowledge supplies facts, and settings decide whether the agent may answer without those facts. A public source can support a public explanation, not an internal production or compliance decision.

## Fallback and cleanup

If public websites are blocked:

1. Skip the website-knowledge step and keep **Use information from the Web** **Off**.
2. Test only the internal-readiness and out-of-scope prompts. The agent should state that it has no approved source.
3. Record the public grounding test as **not run**.
4. If publication is blocked, complete the exercise in **Test** and record the Demo website step as **not run**.

Delete only the template agent and **FATP Ops Info Agent** that you created in the approved training environment. If an agent is in a solution, remove it from the solution before deleting it.
