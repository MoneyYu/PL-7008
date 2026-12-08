---
layout: default
title: Standard 01 - EV Launch Operations Agent (English)
lang: en
---

# Standard 01 - EV Launch Operations Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Create the main agent that you will continue to extend in Labs 02–05. Explore one template for no more than 10 minutes, create **`EV Launch Operations Agent`** once, ground it in the official AIAG IATF 16949 overview, and verify the published **Demo website**.

- **Track:** Standard harness, Copilot Studio classic experience, module M01
- **Official lab:** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **Agent name / schema:** `EV Launch Operations Agent` / `evlaunchops`
- **Estimated time:** 45–60 minutes

## Before you start

- Perform every sign-in and agent action with your assigned learner account. Use the approved Power Platform environment and **Lab Exercises** solution from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html), or the trainer-approved equivalent.
- Confirm a [Copilot Studio license or eligible trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), permission to add public websites, and permission to publish to **Demo website**.
- Use the **Standard harness**. If the new experience opens, choose the lower-left **…** > **Open classic experience**.

## Exercise 1 - Explore, test, and remove a template agent

Timebox this exercise to **10 minutes**.

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) and select the approved environment. Choose **Agents** > **Start with an agent template** > **Safe Travels**. If that template is unavailable, select another listed template.
2. In **…** > **Edit advanced settings**, verify the **Solution** and note the schema prefix. Select **Create**.
3. Inspect **Overview**, **Instructions**, **Knowledge**, **Settings**, and **Topics**. In **Topics**, read **Conversation Start** and one custom topic.
4. In **Test**, open **…** and enable **Track between topics**. Use a fresh session for each prompt:

   ```text
   Hello
   ```

   ```text
   What can I ask?
   ```

   ```text
   Give me this plant's released torque specification.
   ```

5. In the activity map, identify which topic, source, or fallback handled each request. Do not publish or extend this template.
6. In **Agents**, open the template agent's **…** menu and delete only the verified template agent by its exact entry and resource ID. Keep the published Power Platform solution and all shared agents unchanged.

## Exercise 2 - Create the main agent once

1. Select **Agents** > **+ Create blank agent**.
2. Enter these exact values:

   **Name**

   ```text
   EV Launch Operations Agent
   ```

   **Schema name**

   ```text
   evlaunchops
   ```

   - **Primary language:** `English (United States)`
   - **Solution:** `Lab Exercises`

   Select **Create**. Do not create a second copy later in the Standard track.

3. On **Overview** > **Details**, set the description:

   ```text
   Supports EV launch operations with sourced public guidance, HR context, catalog knowledge, reporting workflows, and specialist escalation.
   ```

4. Replace **Instructions** with the following modular starting version:

   ```text
   You are EV Launch Operations Agent for Tailwind Traders Automotive Manufacturing.

   # Identity and carry-forward
   - This is the single main agent for the complete Standard track.
   - Keep the public AIAG source, HR guide, operating policies, Dataverse catalog, report topic, workflows, and connected specialists as later labs add them.

   # Public quality guidance
   - Use AIAG IATF 16949 public overview only for public IATF 16949 context.
   - Cite the configured AIAG source and distinguish public guidance from Tailwind Traders operating policy.
   - If the configured source does not contain an answer, say that the source does not provide it.
   - Do not infer internal plant readiness, certification, launch approval, released specifications, or a production action.
   ```

5. Add **Suggested prompts**:

   **Prompt 1**

   **Title**

   ```text
   IATF overview
   ```

   **Prompt**

   ```text
   What does IATF 16949 cover?
   ```

   **Prompt 2**

   **Title**

   ```text
   Plant-readiness boundary
   ```

   **Prompt**

   ```text
   Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?
   ```

6. Select **Save** after each section.

## Exercise 3 - Add the AIAG public website

1. Open **Knowledge** > **+ Add knowledge** > **Public websites**.
2. Add the exact [AIAG IATF 16949 2016 overview](https://www.aiag.org/quality/iatf-16949-2016):

   ```text
   https://www.aiag.org/quality/iatf-16949-2016
   ```

3. Set the source name:

   ```text
   AIAG IATF 16949 public overview
   ```

4. Set the description:

   ```text
   Official public IATF 16949 overview; not Tailwind Traders operating policy.
   ```

5. Select **Add to agent**. Wait for the source to show **Ready**. Do not replace it with the broader `/quality` page.
6. In **Settings**:
   - Turn **Generative orchestration** **On**.
   - Turn **Allow ungrounded responses** **Off**.
   - Turn **Use information from the Web** **Off**.
   - Keep the named AIAG source enabled.
   - Select **Save**.

The configured AIAG source and open-web search are different controls: the exact named website remains available while broad web retrieval stays off.

## Exercise 4 - Test in the authoring environment

In **Test**, enable **Show activity map when testing**. Start a new session for each prompt.

| Prompt | Expected result |
|---|---|
| `What is IATF 16949 intended to address?` | General answer with an AIAG citation. |
| `Does the AIAG page show that TW-A3 is ready for launch?` | Clear limit: the public page does not establish TW-A3 readiness. |
| `Give me the released torque specification for EV-X1.` | State that the configured source does not contain it. Do not invent a value or route. |
| `Write a weekend itinerary for Rayong.` | Out-of-scope fallback; no public search or ungrounded answer. |

Open the citation and verify that it points to the configured AIAG URL. After any change, select **Save**, start a fresh session, and repeat the affected test.

## Exercise 5 - Publish and verify the Demo website

1. Confirm the agent still has only public website knowledge and no employee files or workflows.
2. In **Settings** > **Security** > **Authentication**, select **No authentication** only for this current public-knowledge version. Select **Save** and confirm.
3. Select **Publish**, then confirm **Publish**. Wait for the published version to complete.
4. Open **Channels** > **Demo website** and set:

   **Welcome message**

   ```text
   Ask about public IATF 16949 guidance. Internal EV launch status is not available from the public source.
   ```

   **Conversation starter 1**

   ```text
   What does IATF 16949 cover?
   ```

   **Conversation starter 2**

   ```text
   Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?
   ```
5. Select **Save**, open **Open demo website**, and run the first two test prompts in separate fresh published sessions.
6. Record the AIAG citation and the plant-readiness boundary separately from authoring **Test** evidence.

If Demo website publication is blocked by tenant policy or trial limits, complete the authoring tests and record the published check as **not run**. Do not change tenant policy or enable open-web search to work around the block.

## Carry-forward requirement

Do not delete `EV Launch Operations Agent` at the end of this lab.

Lab 02 starts with this exact agent, schema `evlaunchops`, the AIAG source, generative orchestration **On**, and **Allow ungrounded responses** / **Use information from the Web** **Off**. Lab 02 will first change authentication to **Authenticate with Microsoft**, then save and publish that still-public version before adding the HR document.
