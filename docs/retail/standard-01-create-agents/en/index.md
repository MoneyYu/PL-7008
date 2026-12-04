---
layout: default
title: Standard 01 - Mega Sale Info Agent (English)
lang: en
---

# Standard 01 - Mega Sale Info Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

You work at **Tailwind Traders**, a fictional health and beauty retailer with physical stores and an online shop. Before **Mega Sale Week (1-7 December)**, Store Operations wants a first, low-risk agent that answers general shopping questions from an official public source. You build that agent, **Mega Sale Info Agent**, with the **Standard harness** in the Copilot Studio classic experience.

> Tailwind Traders is a fictional company. Read the [company introduction](../../index.md).

- **Track:** Standard harness (classic experience), module M01
- **Aligned official lab:** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **Estimated time:** 45-60 minutes
- **Level:** 200, no code

You'll learn how to:

- Explore an agent template and see what a finished agent contains
- Create an agent by using natural-language setup in Copilot Studio
- Use **instructions** to shape how the agent behaves
- Add a public website as a **knowledge source** and check that answers are grounded
- Publish the agent and test it on the **Demo website**

---

## Before you start

Check each item before the lab. This lab uses only public information, so there are no files to download.

| Done | What you need | Details |
|---|---|---|
| [ ] | A Microsoft Entra work or school account and Copilot Studio access | Use a license or trial. See [Copilot Studio requirements and licensing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions) |
| [ ] | A Power Platform **environment** and a solution where you can create agents | Use the environment and **Lab Exercises** solution from the [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html), or your own training environment |
| [ ] | The Copilot Studio **classic experience** | These steps use the classic experience. Step 2 of Task 1.1 shows how to switch |
| [ ] | Permission to add a public website as knowledge | If your administrator blocks it, use the fallback at the end of this page |

> [!IMPORTANT]
> Use a training or developer environment. This lab uses public information only. Don't paste real customer, employee, or order data into the agent or the Demo website.

---

## Scenario

Shoppers and store teams ask general questions about returns, refunds, and online-shopping rights. Tailwind Traders wants one safe starting point that:

1. Answers only from an official public source
2. Says clearly what it doesn't know
3. Is easy to share for a quick demo

In this lab the agent knows only public consumer information. It doesn't have Tailwind Traders sale policies yet. You add company knowledge in [Standard 03](../../standard-03-manage-knowledge/en/index.md).

---

## Exercise 1 - Explore an agent template

You start by looking inside a finished template, so you know which parts you configure in Exercise 2.

### Task 1.1 - Create an agent from the Safe Travels template

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) and sign in.
2. Make sure you're in the **classic experience**. If you see the new experience, select the ellipsis (**...**) next to your account in the lower-left corner, then select **Open classic experience**. If the **Share feedback before opening the previous experience?** dialog appears, select **Skip feedback**. If the **Welcome to Microsoft Copilot Studio** dialog appears, select **Get Started**.
3. At the top of the page, confirm you're in the environment you want to use.
4. Select **Agents** in the left navigation.
5. Under **Start with an agent template**, select **Safe Travels**.
6. In the upper-right corner, select the ellipsis (**...**) > **Edit advanced settings**. Confirm the **Solution** is **Lab Exercises** (or your solution) and note the **Schema name** prefix, then select **Cancel**.
7. Select **Create**.
8. Review the **Overview** tab: name, description, and instructions.
9. Select the **Knowledge** tab and review the public website that the template uses.
10. Select **Settings** in the upper-right corner. Note that **Orchestration** is set to classic orchestration for this template. Close settings with **X**.
11. Select the **Topics** tab, select the **System** filter, and open **Conversation Start**. Review the **Message** node. Then use the drop-down at the top-left of the canvas to open the custom **What can I ask** topic.

> [!NOTE]
> If **Safe Travels** isn't listed in your tenant, choose any other template and review the same five areas: Overview, Knowledge, Settings, system topics, and one custom topic.

### Task 1.2 - Test the template

1. If the **Test** pane isn't visible, select **Test** in the upper-right corner.
2. In the **Test** pane, select the ellipsis (**...**) next to the variables **{x}** icon and set **Track between topics** to **On**.
3. Send:

   ```text
   Hello
   ```

   The **Greeting** topic runs.

4. Select **Start new test session** (**+**) at the top of the **Test** pane, then send:

   ```text
   What can I ask?
   ```

   The **What Can I Ask** topic offers several prompts.

5. Select **How do I get a passport?**. The answer comes from the template's knowledge source.
6. Send a question the template can't answer:

   ```text
   What is Copilot Studio?
   ```

   The **Fallback** topic asks you to rephrase. Repeat the same prompt twice more. Depending on your tenant, the **Fallback** or **Escalate** system topics can run.

7. Select **Agents** in the left navigation to confirm that **Safe Travels** is listed.

---

## Exercise 2 - Create Mega Sale Info Agent

### Task 2.1 - Create the agent

1. On **Agents**, select **+ Create blank agent**.
2. Enter this agent name:

   ```text
   Mega Sale Info Agent
   ```

3. Expand **Agent settings (Optional)** if it isn't already expanded.
4. Keep **English (United States)** as the primary language.
5. In **Solution**, select **Lab Exercises** (or your solution).
6. For **Schema name**, enter:

   ```text
   megasaleinfo
   ```

7. Select **Create**. Wait until the agent is provisioned.

### Task 2.2 - Configure the Overview tab

1. Open the **Overview** tab. In **Details**, select **Edit**.
2. Confirm the name is **Mega Sale Info Agent**.
3. For **Description**, enter:

   ```text
   Helps Tailwind Traders shoppers and store teams find general consumer shopping information, such as returns, refunds, and online-shopping rights, from an official public source.
   ```

4. Select **Save**.
5. Keep the default model unless your instructor asks you to select a different one.
6. In **Instructions**, select **Edit** and enter:

   ```text
   # Role and Purpose
   You are the Mega Sale Info Agent for Tailwind Traders, a health and beauty retailer. Help shoppers and store team members find general consumer shopping information, such as returns, refunds, faulty goods, and online-shopping rights.

   # General Guidelines
   - Be helpful, friendly, and professional.
   - Use plain English and explain unfamiliar terms.
   - Provide general information only; the retailer or the relevant authority makes final decisions about a specific purchase.
   - Never guarantee a refund, replacement, discount, or delivery date.
   - Stay focused on shopping and consumer-rights topics and politely redirect unrelated requests.

   # Knowledge and Accuracy
   - Ground answers in the configured knowledge source, starting with https://www.gov.uk/consumer-protection-rights.
   - Cite the source used and provide the link when available.
   - Do not invent consumer rules, deadlines, store policies, contact details, or links.
   - If reliable information is unavailable, acknowledge the limitation.
   - You do not have Tailwind Traders Mega Sale policies yet. For questions about Mega Sale dates, discounts, exclusions, coupons, or store procedures, say that you only have public consumer information and suggest that store team members ask their Area Manager or the Mega Sale project team.

   # Helping Users
   - Ask one clarifying question at a time when needed, for example whether the purchase was made in a store or online.
   - Request only the minimum context needed.
   - Explain which general rights may apply without presenting the answer as an official decision about a specific purchase.

   # Privacy and Safety
   - Do not request payment card numbers, passwords, order numbers, home addresses, or other personal data in chat.
   - If sensitive information is shared, do not repeat it.
   - Do not help users falsify purchase information or evade store policies.

   # Response Format
   - For process-related answers, respond with a single concise sentence.
   - For data-related answers, respond with bullet points.
   - Keep responses practical and include the source.
   ```

7. Select **Save**.
8. Under **# General Guidelines**, add this line, then select **Save** again:

   ```text
   - Do not provide legal advice.
   ```

   > [!NOTE]
   > Instructions guide the agent's behavior but don't strictly enforce it. In later labs you use topics, knowledge, and restricted generative answers to control behavior more tightly.

9. In **Suggested prompts**, select **+ Add suggested prompts**. For **Title**, enter `Faulty products`. For **Prompt**, enter:

   ```text
   What are my rights if a product I bought is faulty?
   ```

10. Select **Save**.

### Task 2.3 - Add a public website as knowledge

1. Select the **Knowledge** tab, then **+ Add knowledge**.
2. Select **Public websites**.
3. In **Public website link**, enter:

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

4. Select **Add**.
5. For **Name**, enter `GOV.UK consumer rights`.
6. For **Description**, enter:

   ```text
   Official UK government guidance on consumer rights when buying goods and services, including faulty goods, returns, and refunds.
   ```

7. Select **Add to agent**.

> [!NOTE]
> Indexing a public website can take several minutes. If answers are incomplete, wait a few minutes and test again in a new session.

> [!TIP]
> This GOV.UK page is an illustrative public source. In a real deployment, use the official consumer-protection site for your own market or one that your organization has approved.

### Task 2.4 - Configure agent settings

1. Select **Settings** in the upper-right corner.
2. Confirm **Orchestration** is set to **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**.
3. In **Responses**, enter:

   ```text
   - For process related answer respond with a single sentence.
   - For data-related answers respond with bullet points.
   ```

4. In **Knowledge**, set **Allow ungrounded responses** to **Off**.
5. In **Knowledge**, set **Use information from the Web** to **On**.
6. Select **Save**.
7. On the left side of **Settings**, select **Security** > **Authentication**.
8. Select **No authentication** so that you can test on the Demo website, then select **Save** and select **Save** again.
9. Close **Settings** with **X**.

> [!IMPORTANT]
> **No authentication** is acceptable here only because the agent contains public information. Labs that use company documents or tables, such as [Standard 03](../../standard-03-manage-knowledge/en/index.md), require **Authenticate with Microsoft**.

### Task 2.5 - Test the agent

1. Select **Test** if the **Test** pane isn't visible.
2. In the **Test** pane, select the ellipsis (**...**) next to **{x}** and set **Show activity map when testing** to **On** and **Track between topics** to **Off**.
3. Select **Start new test session** (**+**) and run each prompt below. Start a new session between prompts.

| Test prompt | Expected result |
|---|---|
| `What are my rights if I buy a faulty product online?` | An answer grounded in the GOV.UK page. The **Activity map** shows the public website as the knowledge source |
| `When must the Mega Sale store display be ready?` | The agent says it only has public consumer information and suggests asking the Area Manager or the Mega Sale project team. It doesn't invent a time |
| `Write me a poem about autumn.` | The agent politely says it can only help with shopping and consumer-rights questions |

4. Close the **Test** pane.

---

## Exercise 3 - Publish and test on the Demo website

### Task 3.1 - Publish the agent

1. In the agent's action bar, select **Publish**, then select **Publish** again to confirm.
2. Wait for the publish confirmation.

### Task 3.2 - Configure the Demo website channel

1. Select the **Channels** tab, then select **Demo website**. This channel is for quick tests and previews.
2. For **Welcome message**, enter:

   ```text
   Ask me about shopping rights, returns and refunds
   ```

3. For **Conversation starters**, enter:

   ```text
   "Hello"
   "What are my rights if a product is faulty?"
   "How do I return an online order?"
   ```

4. Select **Save**.
5. Select **Open demo website**.

### Task 3.3 - Test as a shopper

1. On the Demo website, send:

   ```text
   Can I get a refund if a product is faulty?
   ```

   The answer should come from the GOV.UK source and can include a citation.

2. Try two more questions: one about returning an online order, and one about the Mega Sale display deadline. For the Mega Sale question, the agent should say that it only has public consumer information.

---

## Validate your work

| Check | Done |
|---|---|
| Safe Travels (or another template) reviewed: Overview, Knowledge, Settings, system topics, one custom topic | [ ] |
| **Mega Sale Info Agent** created with schema name `megasaleinfo` | [ ] |
| Instructions saved, including `- Do not provide legal advice.` | [ ] |
| Knowledge source **GOV.UK consumer rights** added | [ ] |
| **Allow ungrounded responses** is **Off** and **Use information from the Web** is **On** | [ ] |
| The agent declined to answer the Mega Sale display question from public information | [ ] |
| Agent published and tested on the **Demo website** | [ ] |

## Summary

You explored a template, built **Mega Sale Info Agent** from scratch, shaped its behavior with instructions, grounded it in a public website, and published it to the Demo website. In [Standard 02](../../standard-02-manage-topics/en/index.md) you add structured conversations with topics.

### Key idea

Instructions describe what the agent should do. Knowledge decides what it can answer from. Settings such as **Allow ungrounded responses** decide whether it can answer without either.

---

## Clean up

If you don't need them for review, delete **Safe Travels** and **Mega Sale Info Agent**: on **Agents**, open the agent's command menu and select **Delete**. If an agent is in a solution, remove it from the solution first.

## Note: If a public website can't be added

If your administrator blocks public websites as knowledge:

1. Skip Task 2.3, and in Task 2.4 leave **Use information from the Web** **Off**.
2. Keep the instructions unchanged.
3. Run only the second and third tests. The agent should explain that it has no approved source for general consumer questions.
4. Record in your lab notes that the grounding test (the first test) was **not completed** because of policy.
5. Complete Exercise 3 so that you still practice publishing and the Demo website.
