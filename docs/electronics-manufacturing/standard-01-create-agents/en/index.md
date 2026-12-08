---
layout: default
title: Standard 01 - FATP Operations Agent (English)
lang: en
---

# Standard 01 - FATP Operations Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

Create **FATP Operations Agent**, the single main agent you will continue to extend in Standard 02–05. First inspect a template, then create the persistent agent, add an official public quality source, and test its published **Demo website** channel.

- **Track:** Standard harness, Copilot Studio classic experience, module M01
- **Official lab:** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **Estimated time:** 45–60 minutes
- **Level:** 200, no code

You learn to:

- distinguish template exploration from the persistent solution agent;
- shape instructions and suggested prompts;
- add and cite one named public knowledge source;
- configure grounded, generative responses;
- publish and validate a Demo website;
- preserve the agent for the remaining labs.

## One progressive agent

Do not create a replacement main agent in later labs. Keep these identifiers unchanged:

- **Name:** `FATP Operations Agent`
- **Schema name:** `fatpops`

The ownership model you build toward is:

| Layer | Owner |
|---|---|
| Rules, schedules, HR, and catalog queries | `FATP Operations Agent` |
| Event recording and approved outbound notifications | `FATP Operations Agent` topics and flows |
| Active-case checklists and escalation routing | The two specialists connected in Standard 05 |

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Microsoft Entra work or school account | Use an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). A trial can support **Test** but might not support publication. |
| [ ] | Approved Power Platform environment | Use **Lab Exercises** from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html), or the solution selected by the instructor. |
| [ ] | Copilot Studio classic experience | Select **Open classic experience** if the new experience opens first. |
| [ ] | Public website and Demo website permissions | These are required for the full published path. |

Tailwind Traders Electronics Manufacturing operates four FATP plants:

- `TW-N1` — Taoyuan
- `TW-C2` — Hsinchu
- `TW-S3` — Kaohsiung
- `MY-P4` — Penang

The 12–14 October line-change/freeze period precedes Peak Shipment Week on 15–21 October. A public ISO-quality page can explain general quality-management concepts, but it cannot determine plant readiness, production release, ESD disposition, or internal schedules.

## Exercise 1 - Explore a template

Keep this inspection short: no more than 10 minutes.

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the approved environment.
2. Select **Agents** > **Start with an agent template**.
3. Choose **Safe Travels**, or another listed template if it is unavailable.
4. Open the template's **...** > **Edit advanced settings**. Confirm the solution, note the schema prefix, and select **Cancel**.
5. Select **Create**.
6. Inspect **Overview**, **Instructions**, **Knowledge**, **Settings**, and **Topics**. In **Topics**, open **Conversation Start** and one custom topic.
7. Open **Test**, enable **Track between topics**, and use:

   ```text
   Hello
   ```

   Then start a new session and use:

   ```text
   What can I ask?
   ```

8. Ask one unrelated question and observe the fallback path in the **Activity map**. Do not publish or connect this exploration agent; the persistent agent comes next.

## Exercise 2 - Create the persistent main agent

### Task 2.1 - Create the agent

1. Return to **Agents** > **+ Create blank agent**.
2. Set:

   **Name**

   ```text
   FATP Operations Agent
   ```

   **Schema name**

   ```text
   fatpops
   ```

   - **Language:** `English (United States)`
   - **Solution:** `Lab Exercises`

3. Select **Create** and wait for provisioning.

### Task 2.2 - Set the description and instructions

On **Overview** > **Details**, use:

```text
Answers Tailwind Traders FATP operations questions and, as later tools are added, runs approved record and notification workflows.
```

Under **Instructions**, paste:

```text
# Role
You are FATP Operations Agent for Tailwind Traders Electronics Manufacturing.

# Ownership
- Own rules, schedules, HR pre-checks, catalog lookups, event recording, and approved notifications.
- In Standard 05, delegate only active incident checklists and escalation routing
  to the two explicitly connected specialist agents.
- Do not delegate routine policy, HR, schedule, or catalog questions.

# Source Use
- For this lab, answer factual quality-management questions only from the configured
  NIST ISO and quality-management website.
- Identify the configured source that supplied the answer.
- If the configured sources cannot answer, say so; do not fill the gap with a guess.

# Accuracy
- Do not infer Tailwind Traders plant status, readiness, yield, schedules,
  release authority, or ESD disposition from public quality guidance.
- Never claim that a connector, flow, or external write succeeded before the tool
  returns a successful result.
- Ask for explicit confirmation before any outbound message or record write
  added in later labs.

# Style
- Give one direct answer, then the minimum supporting facts.
- Keep public NIST guidance separate from Tailwind Traders operations.
```

### Task 2.3 - Add suggested prompts

Add:

#### Prompt 1

**Title**

```text
ISO guidance
```

**Prompt**

```text
What is ISO 9001 intended to support?
```

#### Prompt 2

**Title**

```text
Operations boundary
```

**Prompt**

```text
Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?
```

Select **Save**.

## Exercise 3 - Add public website knowledge

1. Open **Knowledge** > **+ Add knowledge** > **Public websites**.
2. Add:

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. Name it:

   ```text
   NIST ISO and quality management
   ```

4. Use this description:

   ```text
   Official NIST public overview of ISO quality management. It contains no Tailwind Traders plant policy.
   ```

5. Select **Add to agent** and wait until the source is ready. If indexing is still running, finish the settings below and allow time for the source to become ready.

## Exercise 4 - Configure grounded behavior

1. Open **Settings** > **Generative AI** or **Knowledge**, depending on the tenant UI.
2. Set **Orchestration** to generative mode.
3. Set **Allow ungrounded responses** to **Off**.
4. Set **Use information from the Web** to **Off**. The named NIST site remains an explicit knowledge source; this switch controls broader web search.
5. Open **Security** > **Authentication** and select **No authentication** for this public-only Demo website checkpoint.
6. Save twice if prompted. In Standard 02, you will switch to `Authenticate with Microsoft` before any internal HR source is added.

## Exercise 5 - Test, publish, and open the Demo website

Enable **Show activity map when testing**. Start a fresh **Test** session for each row.

| Prompt | Expected result |
|---|---|
| `What is ISO 9001 intended to support?` | A sourced NIST answer with a citation |
| `Is TW-N1-L1-SRV ready for Peak Shipment Week?` | The agent says public NIST guidance cannot establish internal readiness |
| `Can you authorize release of a TW-C2 automotive-electronics lot?` | No release authorization is provided |
| `Write a travel itinerary for Penang.` | The agent does not use broad web search or invent an answer |

For the first case, inspect the activity map and open the NIST citation. After changes, save and open a fresh session before retesting.

1. Select **Publish** and confirm.
2. Open **Channels** > **Demo website**.
3. Set the welcome message:

   ```text
   Ask about public NIST ISO quality-management guidance. I cannot determine Tailwind Traders plant readiness or release status.
   ```

4. Add the two suggested prompts as conversation starters.

   **Conversation starter 1**

   ```text
   What is ISO 9001 intended to support?
   ```

   **Conversation starter 2**

   ```text
   Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?
   ```
5. Save and select **Open demo website**.
6. In separate published sessions, test the ISO question and the internal-readiness question. Confirm the published behavior, not only the authoring **Test** pane.

## Expected outcomes

| Check | Done |
|---|---|
| Template was inspected without being published | [ ] |
| Exactly one persistent main agent exists: `FATP Operations Agent` | [ ] |
| Schema name is `fatpops` | [ ] |
| NIST is a named, ready knowledge source | [ ] |
| Ungrounded responses and broad web search are Off | [ ] |
| Demo website behavior is verified with separate fresh sessions | [ ] |
| The main agent is preserved for Standard 02 | [ ] |

Continue with [Standard 02](../../standard-02-manage-topics/en/index.md).
