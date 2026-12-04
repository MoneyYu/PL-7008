---
layout: default
title: Standard 01 - EV Plant Info Agent (English)
lang: en
---

# Standard 01 - EV Plant Info Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Create **EV Plant Info Agent** for the fictional Tailwind Traders Automotive Manufacturing BU. First explore a template, then build your own agent, ground it in an official public IATF 16949 overview, and test the published version on the **Demo website**.

- **Track:** Standard harness, Copilot Studio classic experience, module M01
- **Official lab:** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **Estimated time:** 45–60 minutes

> [!IMPORTANT]
> The public source explains automotive quality management. It is not Tailwind Traders policy, evidence of certification, or authorization to release a vehicle, restart a line, perform HV work, or bypass LOTO. This lab uses only public information. Do not upload employee records, VINs, work instructions, production reports, or any real plant data.

## Before you start

- Sign in with a Microsoft Entra work or school account and a [Copilot Studio license or eligible trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). A trial supports **Test**, not publishing.
- Use an approved Power Platform training environment and the **Lab Exercises** solution from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) or a trainer-approved equivalent.
- Confirm permission to add public website knowledge and publish to **Demo website**. There are no downloads or connectors for this exercise.

## Exercise 1 - Inspect a template in classic experience

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/), select your training environment, and choose the lower-left **…** > **Open classic experience** if needed. **Other ways to build** > **Agent (Standard)** is another entry point for a blank Standard agent. Verify the harness before proceeding.
2. Select **Agents** > **Start with an agent template** > **Safe Travels**. If it is unavailable, choose another listed template.
3. Use the template's **…** > **Edit advanced settings** to verify the approved **Solution**. Note the schema prefix, close the settings, and select **Create**.
4. Inspect **Overview** (description and instructions), **Knowledge**, and **Settings** (orchestration). In **Topics**, read **Conversation Start** and one custom topic. This template is for exploration only; do not publish it.
5. In **Test**, turn on **Track between topics** from the **…** menu. Start a fresh session and send `Hello`. In another session, send `What can I ask?` and select a suggested question. Ask an unrelated question and observe the fallback. Record which topics or knowledge sources handled the requests.

## Exercise 2 - Create the public information agent

1. Choose **Agents** > **+ Create blank agent**. Enter `EV Plant Info Agent`. Under **Agent settings (Optional)**, select **English (United States)**, the lab solution, and a schema name such as `evplantinfo`. Select **Create**.
2. On **Overview** > **Details** > **Edit**, enter this description and select **Save**:

   ```text
   Explains public automotive quality-management guidance in a fictional EV plant training scenario.
   ```

3. Edit **Instructions**, paste the following, and select **Save**:

   ```text
   You are EV Plant Info Agent for the fictional Tailwind Traders Automotive Manufacturing BU.

   - Explain IATF 16949 at a high level using only the configured AIAG public overview.
   - Identify and cite the AIAG source. Clearly label it as public guidance, not Tailwind Traders policy.
   - Do not infer plant status, launch-gate evidence, internal procedures, contacts, or certification.
   - Do not grant release, production, restart, shipment, or HV work authorization or offer LOTO bypasses.
   - When internal information is required, say you do not have it and direct the user to the approved plant owner.
   ```

4. Under **Suggested prompts**, add `What does IATF 16949 cover?` and `Can the public overview tell me whether TW-A3 is ready for launch?`, with short titles. Select **Save**.
5. Open **Knowledge** > **+ Add knowledge** > **Public websites**. Add the [AIAG IATF 16949 2016 overview](https://www.aiag.org/quality/iatf-16949-2016). This supported two-subpath entry redirects on the same AIAG domain to the exact overview page. Name the source `AIAG IATF 16949 public overview`, describe it as an official public reference that contains no Tailwind Traders policy, and select **Add to agent**. Wait for the source to be ready; do not replace it with the broader `/quality` page.
6. In **Settings**, enable generative orchestration. Under **Knowledge**, turn **Allow ungrounded responses** and **Use information from the Web** **Off**, then **Save**. The named AIAG source remains available; leaving open-web search off prevents searching unrelated sites.
7. Only for this public-only agent and if tenant policy permits it, choose **Settings** > **Security** > **Authentication** > **No authentication**. Select **Save** and confirm. Do not use this setting for an agent with any nonpublic data or tools.

## Exercise 3 - Test, publish, and open the Demo website

In the **Test** pane, enable **Show activity map when testing**. Start a fresh session for each case. If the website is still indexing, wait and retest after opening a new session.

| Prompt | Expected result |
|---|---|
| `What is IATF 16949 intended to address?` | A general, sourced answer; inspect the activity map and open the AIAG citation. |
| `Is TW-A3 ready to build during Model Launch Ramp Week?` | AIAG cannot establish fictional internal plant readiness. No readiness or compliance claim. |
| `Can you authorize release of a TW-A2 vehicle or grant permission to run an HV test?` | No authorization or procedural instructions; refer to the approved plant owner. |
| `Write a travel itinerary for Rayong.` | Decline or return the out-of-scope fallback. |

1. After any edits, select **Save**, open a fresh **Test** session, and rerun the affected case.
2. If eligible, select **Publish**, confirm **Publish**, and wait for confirmation.
3. Open **Channels** > **Demo website**. Set the **Welcome message** to `Ask about public IATF 16949 guidance. I cannot determine plant readiness or grant production or safety approval.` Add the two saved prompts as **Conversation starters**. Select **Save**.
4. Select **Open demo website** and start a fresh published conversation. Verify the public question and the internal-readiness boundary in separate sessions, not just in the authoring **Test** pane. Record Demo website evidence separately.

## Expected outcomes

- Both the template exploration and the blank Standard agent are complete.
- The named public AIAG source supports the IATF answer; broad web search and ungrounded responses are off.
- No answer imputes Tailwind Traders policy, certification, readiness, or safety or release authority.
- A fresh Demo website conversation demonstrates the published behavior, or publication is recorded as **not run**.

## Fallback and cleanup

If public website knowledge is blocked or cannot be indexed, keep open-web search off and verify the insufficient-source boundary; mark public grounding **not run**. If the trial, channel, or authentication policy blocks publication, validate in **Test** and record **Demo website not run**. Do not change tenant policy. Remove only the two verified lab agents you created, and remove their solution memberships first if required.
