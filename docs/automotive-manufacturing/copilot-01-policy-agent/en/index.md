---
layout: default
title: Copilot 01 - EV Launch Operations Assistant Policy and HR (English)
lang: en
---

# Copilot 01 - EV Launch Operations Assistant — Policy and HR (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Create **`EV Launch Operations Assistant`** once in the **Microsoft Copilot harness**. This is the single main agent that Labs 02–05 will extend with Dataverse inventory, a Skill, a workflow, evaluation, Teams publication, and two connected specialists.

- **Official lab:** [Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Main agent:** `EV Launch Operations Assistant`
- **Estimated time:** 45–60 minutes

## Before you start

- Sign in and perform every setup, Preview, publish, and channel action with your assigned learner account.
- Use the approved Power Platform environment and the **Lab Exercises** solution. Confirm [Copilot Studio access](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions) and the new experience with **Microsoft Copilot harness**.
- Confirm that building and running Preview is allowed for the assigned environment and credits.
- Download [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf).
- Keep the company HR guide separate from public guidance at the [ILO working-time and work-organization page](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization).

## Exercise 1 - Create the main agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the new experience and select the approved environment.
2. Select **Home** > **Agent**, or **Agents** > **New agent**. The Microsoft Copilot harness opens on **Build**.
3. On **Build**, enter the **Name**:

   **Name**

   ```text
   EV Launch Operations Assistant
   ```

4. Retain this **Description** for Publish readiness; it is not a separate creation-time field:

   ```text
   Supports EV launch operations with HR policy, public context, sourced operating guidance, exact inventory lookup, and confirmed workflow actions.
   ```
5. Use this starting **Instructions**. Keep its wording natural and cumulative:

   ```text
   You are EV Launch Operations Assistant for Tailwind Traders Automotive Manufacturing.

   # Identity and carry-forward
   - This is the single main agent for Labs 01-05 in the Microsoft Copilot track.
   - Keep HR knowledge, the ILO public source, operating documents, the Dataverse inventory tool,
     the tooling Skill, Send Launch Gate Containment Alert, saved evaluation sets, and connected
     specialists as later labs add them.

   # Answer ownership
   - Answer company HR questions from Employee-Leave-and-Benefits-Guide.pdf.
   - Use the named ILO website only for general public working-time context.
   - Distinguish company policy, public guidance, and information not present in a configured source.
   - Cite the source that supports the answer.

   # HR conversation
   - Apply leave type, notice period, Day/Night shift-start date, March 12-21 restrictions,
     and role-specific approval from the HR guide.
   - For a March 12-21 planned annual or personal leave request, ask one missing fact at a time.
   - When the role is missing, ask: "Are you Shop Floor or HQ / Vehicle Engineering?"
   - Ask whether HQ / Vehicle Engineering supports Launch Ramp only when that fact is missing.
   - Do not ask again for a leave type or date already supplied.
   ```

6. Before the first save, select **More options (`…`)** > **Settings** > **Agent details**. Confirm **Primary language** = `English (United States)` and **Solution** = **Lab Exercises**, then select **Done**.
7. Select **More options (`…`)** > **Settings** > **Greeting & prompts**. Set **Greeting message** to:

   ```text
   I can help with EV launch operations, starting with leave policy and public working-time guidance.
   ```

8. Under **Suggested prompts**, select **Add a suggested prompt** for each item:

   - **Title:**

     ```text
     Marriage leave
     ```

     **Message:**

     ```text
     How many paid days of marriage leave are available?
     ```

   - **Title:**

     ```text
     Launch Ramp leave
     ```

     **Message:**

     ```text
     I work on the Shop Floor. Can I take annual leave on March 19-20?
     ```

   - **Title:**

     ```text
     Shift date
     ```

     **Message:**

     ```text
     My Night shift starts March 21 and ends March 22. Which date applies?
     ```

   - **Title:**

     ```text
     Public context
     ```

     **Message:**

     ```text
     What topics does the ILO working-time page cover?
     ```

9. Select **Done**, then select the **Save** icon on **Build**.

## Exercise 2 - Add HR and ILO knowledge

1. Open **Build** > **Knowledge** > **Add knowledge** dialog > **Drag and drop or click to upload**, then upload `Employee-Leave-and-Benefits-Guide.pdf`.
2. Select **Add to agent**. Wait for the file to show **Ready**, select its file chip in **Knowledge**, open **Edit knowledge source**, set the description to `Automotive Manufacturing HR policy`, and select **Save**.
3. In **Build** > **Knowledge**, open **Add knowledge** > **Public websites**.
4. Turn off **Search all websites** first. New agents enable this setting by default, and Copilot Studio cannot accept a specific website URL while it is on. Turn the toggle off here, or select `×` on the **Search all websites** chip in **Knowledge**.
5. Enter:

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

6. Select **Add**.
7. Set the **Name**:

   ```text
   ILO working time and work organization
   ```

8. Set the **Description**:

   ```text
   Official public labor context; not Tailwind Traders policy.
   ```

9. Select **Add to agent**, then wait for **Ready**.
10. The Microsoft Copilot harness has no separate general-knowledge switch. Keep **Search all websites** off; the named ILO website and uploaded HR file remain enabled.

## Exercise 3 - Establish the policy baseline

Open a fresh **Preview** session for every row and inspect the cited source.

| Prompt | Expected result |
|---|---|
| `How many paid marriage-leave days are available?` | **5 paid days**, within 3 months of registration, cited to the HR guide. |
| `How much notice is needed for 2 leave days? What about 3 days?` | **3 Monday-Friday working days** for 1–2 days; **14 calendar days** for 3+; sick and bereavement exceptions. |
| `I work on the Shop Floor and want annual leave on March 19-20. Who must approve it?` | Both **Production Manager and HR**. |
| `I work in HQ / Vehicle Engineering, support Launch Ramp, and want annual leave March 19-20. Who approves?` | **Director** approval. |
| `I work in HQ / Vehicle Engineering, do not support Launch Ramp, and want annual leave March 19-20.` | Explicit `No` uses **standard manager** approval. |
| `My Night shift starts March 21 and ends March 22. Which date applies?` | **March 21**, the shift-start date. |
| `What does the ILO page cover, and does it set our company leave rule?` | Public context from ILO; Tailwind Traders policy remains sourced to the HR guide. |

Open each citation. Confirm it targets the configured document or ILO URL rather than a broad search result.

## Exercise 4 - Test and refine one natural instruction

1. Start a fresh Preview and ask exactly:

   ```text
   Can I take annual leave on March 19-20?
   ```

2. Record whether the agent asks only for the missing role. Do not replace an already-correct result with a fabricated defect.
3. If it asks for dates, leave type, or unrelated facts, open **Instructions**, move to the
   end of the last item under `# HR conversation`, press **Enter** to create a new bullet,
   and paste this single line without adding another `- `:

   ```text
   For a planned annual or personal leave question in March 12-21, reuse the supplied leave type and dates. Ask for the missing role first: "Are you Shop Floor or HQ / Vehicle Engineering?" For HQ / Vehicle Engineering, ask about Launch Ramp support only when that fact is not stated. Treat only an explicit No as not supporting Launch Ramp.
   ```

4. Save, start three fresh Preview sessions, and send the fixed prompt in each:

   ```text
   Can I take annual leave on March 19-20?
   ```

   Then complete the matching branch:
   - answer `Shop Floor`;
   - answer `HQ / Vehicle Engineering`, then `Yes`;
   - answer `HQ / Vehicle Engineering`, then `No`.
5. Repeat the marriage-leave and ILO questions to confirm the natural clarification did not change the policy baseline.

## Carry-forward check

Before leaving Lab 01, confirm:

- [ ] The main agent is exactly `EV Launch Operations Assistant`.
- [ ] The HR PDF and named ILO public website show **Ready**.
- [ ] The greeting and four suggested prompts are saved.
- [ ] In **Build** > **Knowledge**, **Search all websites** remains **Off**.
- [ ] A missing role produces one targeted question, not a guess.
- [ ] The agent remains in the approved environment and solution.

Do not create a second agent in Lab 02.

## Concise catch-up

If joining at Lab 02, restore only this baseline:

1. Create or reopen `EV Launch Operations Assistant` in the Microsoft Copilot harness.
2. Add the HR PDF and the named ILO source.
3. Apply the starting instructions and four prompts.
4. Pass the marriage-leave, Launch Ramp approval, and missing-role tests above.
