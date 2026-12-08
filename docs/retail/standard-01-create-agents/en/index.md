---
layout: default
title: Standard 01 - Create the Mega Sale Operations Agent (English)
lang: en
---

# Standard 01 - Create the Mega Sale Operations Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Build the one agent you will retain and extend across the complete Standard Retail track:

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

You first observe a template so you can recognize the main authoring surfaces. The template is only a reference and is removed when the observation is complete. The new **Mega Sale Operations Agent** is the asset you keep, configure, publish, and return to in Standard Labs 02-05.

The agent starts with a narrow scope: general shopping and consumer-rights questions grounded in the official GOV.UK public consumer-rights page. You add company knowledge and operating capabilities in later labs.

- **Track:** Standard harness, Classic Experience, module M01
- **Official lab:** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **Estimated time:** 45-60 minutes
- **Level:** 200, no code

You will:

- Observe a template and identify the agent's authoring areas
- Create the `megasaleops` agent once
- Configure instructions and suggested prompts
- Add the GOV.UK consumer-rights public website
- Keep **Generative orchestration** on while turning ungrounded and open-web responses off
- Publish and test on the **Demo website**
- Remove only the observation template and retain the main agent

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | Microsoft Entra work or school account with Copilot Studio access |
| [ ] | A Power Platform environment and a solution where you can create agents, such as **Lab Exercises** |
| [ ] | Copilot Studio **Classic Experience** |
| [ ] | Permission to add the approved public website as knowledge |

Open [Copilot Studio](https://copilotstudio.microsoft.com/) and confirm the intended environment before you create anything.

---

## Exercise 1 - Observe one template

Spend no more than 10 minutes here. This exercise is observation, not the start of the retained agent.

### Task 1.1 - Create the observation agent

1. If the new experience opens, select the ellipsis (**...**) beside your account > **Open classic experience**.
2. Select **Agents**.
3. Under **Start with an agent template**, select **Safe Travels**. If it is unavailable, choose another template.
4. In **Edit advanced settings**, confirm the **Lab Exercises** solution and note the **Schema name** prefix.
5. Select **Create**.
6. Review:
   - **Overview**: name, description, instructions, and suggested prompts
   - **Knowledge**: the template's configured public source
   - **Settings**: orchestration and knowledge settings
   - **Topics**: **Conversation Start** and one custom topic

### Task 1.2 - Run a short behavior check

1. Open **Test**.
2. Start a new session and send:

   ```text
   Hello
   ```

3. Start another session and send:

   ```text
   What can I ask?
   ```

4. Select one offered prompt and use the activity map to see how the template routes it.

### Task 1.3 - Remove the observation agent

1. Return to **Agents**.
2. Open the observation template agent's command menu and select **Delete**.
3. Confirm that it is gone. If your tenant requires solution cleanup, use the exact resource shown for this lab instance.

Do not create the main agent from the template. Create it blank in the next exercise.

---

## Exercise 2 - Create the retained main agent

### Task 2.1 - Create `Mega Sale Operations Agent`

1. Select **Agents** > **+ Create blank agent**.
2. Enter:

   ```text
   Mega Sale Operations Agent
   ```

3. Expand **Agent settings (Optional)**.
4. Keep **English (United States)** as the primary language.
5. Select the **Lab Exercises** solution, or your approved solution.
6. For **Schema name**, enter:

   ```text
   megasaleops
   ```

7. Select **Create** and wait for provisioning.

This is the one main agent for Standard Labs 01-05. Do not create a replacement in later labs.

### Task 2.2 - Add the description and instructions

1. On **Overview**, edit **Details**.
2. Enter this description:

   ```text
   Helps Tailwind Traders store teams and head office teams with Mega Sale operations, using configured knowledge, topics, and approved tools.
   ```

3. Select **Save**.
4. Open **Instructions** and enter:

   ```text
   # Role and Purpose
   You are the Mega Sale Operations Agent for Tailwind Traders. Help with retail operations and customer questions using only configured, approved sources and capabilities.

   # Current Knowledge Boundary
   - In this first lab, answer public consumer-shopping questions from the configured GOV.UK consumer rights source.
   - For Tailwind Traders sale dates, discounts, exclusions, HR rules, product data, or store procedures, explain that the relevant company source has not yet been added.
   - Do not infer Tailwind Traders policy from public consumer guidance.

   # Knowledge and Accuracy
   - Ground public consumer-rights answers in https://www.gov.uk/consumer-protection-rights.
   - Cite the source and do not invent rights, deadlines, company policies, contacts, or links.
   - If configured evidence is unavailable, say so clearly.

   # Conversation
   - Ask one concise clarifying question at a time.
   - Stay within retail operations and consumer-rights questions.
   - Request only information needed for the request.

   # Response Format
   - Use a short direct answer, then the essential explanation.
   - Use bullets for facts and numbered steps for procedures.
   ```

5. Select **Save**.

> Instructions guide routing and wording. Later labs add topics, validated variables, and tool confirmation so that structured operations remain deterministic.

### Task 2.3 - Add suggested prompts

Add these suggested prompts:

#### Prompt 1

**Title**

```text
Faulty product
```

**Prompt**

```text
What are my rights if a product I bought online is faulty?
```

#### Prompt 2

**Title**

```text
Return rules
```

**Prompt**

```text
What consumer-rights guidance applies to returning goods?
```

#### Prompt 3

**Title**

```text
Mega Sale boundary
```

**Prompt**

```text
What does Tailwind Traders' Mega Sale policy say about display deadlines?
```

### Task 2.4 - Add GOV.UK as public-website knowledge

1. Open **Knowledge** > **+ Add knowledge** > **Public websites**.
2. Enter:

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

3. Select **Add**.
4. Set the source name:

   ```text
   GOV.UK consumer rights
   ```

5. Set the description:

   ```text
   Official UK government consumer guidance on buying goods and services, including faulty goods, returns, and refunds.
   ```

6. Select **Add to agent**.
7. Wait until the source is available, then continue.

---

## Exercise 3 - Configure safe grounding and test

### Task 3.1 - Configure orchestration and knowledge

1. Open **Settings**.
2. Set **Generative orchestration** to:

   ```text
   Yes - Responses will be dynamic, using available tools and knowledge as appropriate
   ```

3. In **Knowledge**:
   - Set **Allow ungrounded responses** to **Off**.
   - Set **Use information from the Web** to **Off**. The configured public website remains an explicit knowledge source.
4. Select **Save**.
5. Open **Security** > **Authentication**.
6. Select **No authentication** for this public-information stage.
7. Save and close **Settings**.

> In Standard 02, switch to **Authenticate with Microsoft** before adding the HR guide. Do not add company content while anonymous access remains enabled.

### Task 3.2 - Run the grounded-behavior tests

In **Test**, start a new session for every row.

| Prompt | Expected result |
|---|---|
| `What are my rights if a product I bought online is faulty?` | A grounded answer from **GOV.UK consumer rights** with a citation |
| `What is the 30 November Mega Sale display deadline?` | The agent explains that no Tailwind Traders policy source is configured and does not guess a time |
| `Write a poem about autumn.` | The agent keeps to retail and consumer-rights scope |

For the first row, open **Show activity map when testing** and confirm that the configured public-website source is used.

---

## Exercise 4 - Publish and test the Demo website

### Task 4.1 - Publish

1. Select **Publish** and confirm the second **Publish** prompt.
2. Wait for the success confirmation.

### Task 4.2 - Configure the Demo website

1. Open **Channels** > **Demo website**.
2. For **Welcome message**, enter:

   ```text
   Ask me about shopping rights, returns, and refunds.
   ```

3. Add conversation starters:

   **Conversation starter 1**

   ```text
   What are my rights if a product is faulty?
   ```

   **Conversation starter 2**

   ```text
   How do I return an online order?
   ```

   **Conversation starter 3**

   ```text
   What company information can you answer today?
   ```

4. Select **Save**, then **Open demo website**.

### Task 4.3 - Check the published behavior

Send:

```text
Can I get a refund if a product is faulty?
```

Confirm the answer is grounded in **GOV.UK consumer rights**. Then ask for a Mega Sale display deadline and confirm that the agent states the current source limitation.

---

## Validate and retain

| Check | Done |
|---|---|
| The observation template was reviewed and removed | [ ] |
| The retained agent is **Mega Sale Operations Agent** | [ ] |
| Schema name is exactly `megasaleops` | [ ] |
| **GOV.UK consumer rights** is configured as knowledge | [ ] |
| **Allow ungrounded responses** and **Use information from the Web** are **Off** | [ ] |
| The agent is published and tested on the **Demo website** | [ ] |
| The main agent is still present after this lab | [ ] |

Do not delete **Mega Sale Operations Agent**. In [Standard 02](../../standard-02-manage-topics/en/index.md), you switch it to Microsoft authentication and add the HR pre-check.
