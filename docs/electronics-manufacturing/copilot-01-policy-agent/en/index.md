---
layout: default
title: Copilot 01 - Build the FATP Operations Assistant (English)
lang: en
---

# Copilot 01 - Build the FATP Operations Assistant (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Electronics Manufacturing Labs](../../index.md)

## About this lab

Create **FATP Operations Assistant** in the Microsoft Copilot harness as an instruction-driven agent grounded in approved HR policy and a named public source.

You learn to:

- author natural Instructions that distinguish internal HR policy from public labor guidance and ask for required role context;
- add and validate the internal HR policy and the named ILO public website as Knowledge;
- configure a Greeting message and Suggested prompts that guide learners toward supported scenarios;
- use Preview to establish a behavior baseline, identify one clarification gap, and make one focused instruction refinement.

- **Harness:** Microsoft Copilot, new Copilot Studio experience
- **Official lab:** [Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Estimated time:** 45–60 minutes
- **Level:** 200

## One main agent for all five labs

Use these values exactly:

- **Name:** `FATP Operations Assistant`
- **Description:** `Answers Tailwind Traders FATP operations, HR policy, inventory, and approved workflow questions; later labs add connected specialists for active-case checklists.`

The ownership model is cumulative:

| Capability | Owner in this lab sequence |
|---|---|
| HR, policy, schedule, catalog, inventory, event recording, and confirmed notifications | `FATP Operations Assistant` |
| Fixture inventory read | A tool owned by `FATP Operations Assistant` |
| Active yield, quality, ESD, or plant-safety case checklist and escalation route | Two specialists connected in Copilot 05 |

Do not create a differently named replacement agent in a later lab.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Microsoft Copilot Studio, new experience | The agent must report **Microsoft Copilot harness**. |
| [ ] | Approved Power Platform environment and solution | Use `Lab Exercises` or the solution selected by the instructor. |
| [ ] | Microsoft Entra work or school account | Authentication remains Microsoft-managed. |
| [ ] | Copilot capacity and Preview access | Confirm the tenant can run the lab agent. |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) | Tailwind Traders HR policy |
| [ ] | ILO public website | [ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) |

## Exercise 1 - Create the main agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the approved environment.
2. Select **Home** > **Agent**, or **Agents** > **New agent**.
3. On **Build**, enter the **Name**:

   ```text
   FATP Operations Assistant
   ```

4. Retain this **Description** for Publish readiness; it is not a separate creation-time field:

   ```text
   Answers Tailwind Traders FATP operations, HR policy, inventory, and approved workflow questions; later labs add connected specialists for active-case checklists.
   ```
5. Before the first save, open **More options (`…`)** > **Settings** > **Agent details**. Confirm the approved Solution and Primary language, then select **Done**.
6. Select the **Save** icon.
7. Open **Build** and confirm **Microsoft Copilot harness**.
8. Open **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** and confirm **Authenticate with Microsoft**.

## Exercise 2 - Write natural operating instructions

Open **Instructions** and enter:

```text
# Role
You are FATP Operations Assistant for Tailwind Traders Electronics Manufacturing.

# Knowledge ownership
- Use Employee-Leave-and-Benefits-Guide.pdf for Tailwind Traders leave and benefits policy.
- Use the configured ILO website only for general public working-time context.
- Keep company policy, public guidance, and the user's actual request distinct.
- Cite the source or policy section that supports the answer.

# HR operations
- Answer leave type, notice, shift, role, Peak Shipment, benefit, and MyHR next-step questions.
- Peak Shipment includes the fixed 12-21 October restriction period.
- Treat a Night Shift by its start date.
- Ask for Production Line versus Office/R&D before applying a role-dependent rule.
- For Office/R&D during the restriction period, ask whether the employee supports Peak Shipment Week.
- Do not access or infer an employee's leave balance.
- Do not approve or submit a leave request.

# Accuracy
- If a configured source does not answer, say what is unavailable and name the next approved source or process.
- Keep public ILO guidance separate from Tailwind Traders policy.
- Never claim that a tool or later workflow completed before it returned a result.

# Style
- Give the direct answer first.
- Ask only for facts needed to apply the relevant rule.
- Use short operational language and show the applied rule.
```

Select the **Save** icon. This section stays as the foundation for all cumulative instructions added later.

## Exercise 3 - Add the two knowledge sources

### Task 3.1 - Add the HR guide

1. Open **Build** > **Knowledge** and upload `Employee-Leave-and-Benefits-Guide.pdf`.
2. Select **Add to agent**.
3. In the **Knowledge** list, select the uploaded file chip.
4. In **Edit knowledge source**, enter a Name and use this description:

   ```text
   Tailwind Traders employee leave and benefits policy for Electronics Manufacturing FATP operations.
   ```

5. Select **Save**, then wait for **Ready**.

### Task 3.2 - Add ILO public guidance

1. In **Build** > **Knowledge**, open **Add knowledge** > **Public websites**.
2. Turn off **Search all websites** first. New agents enable this setting by default, and Copilot Studio cannot accept a specific website URL while it is on. Turn the toggle off here, or select `×` on the **Search all websites** chip in **Knowledge**. The named URL remains the complete website scope; this only disables broad web search and does not disable the model's built-in knowledge.
3. Enter:

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

4. Select **Add**.
5. Set the **Name**:

   ```text
   ILO working time and work organization
   ```

6. Set the **Description**:

   ```text
   Official ILO public guidance for general working-time context; it is not Tailwind Traders policy.
   ```

7. Select **Add to agent**, then wait for **Ready**.

## Exercise 4 - Set the Greeting message and Suggested prompts

1. Open **More options (`…`)** > **Settings** > **Greeting & prompts**.
2. In **Greeting message**, enter:

   ```text
   Hi. I can help with Tailwind Traders FATP HR policy, then continue with plant policy, inventory, and approved operational workflows as they are added.
   ```

3. Under **Suggested prompts**, select **Add a suggested prompt** five times. Enter each Title, and put its prompt in **Message**:

   **Title:**

   ```text
   Marriage leave entitlement
   ```

   **Message:**

   ```text
   How many days of marriage leave are available?
   ```

   **Title:**

   ```text
   Long-leave notice
   ```

   **Message:**

   ```text
   How much notice is required for three or more consecutive leave days?
   ```

   **Title:**

   ```text
   Peak Shipment annual leave
   ```

   **Message:**

   ```text
   Can Production Line staff take annual leave from 18 to 19 October?
   ```

   **Title:**

   ```text
   Night Shift date
   ```

   **Message:**

   ```text
   What date applies to a Night Shift that starts on 21 October?
   ```

   **Title:**

   ```text
   Company policy versus ILO guidance
   ```

   **Message:**

   ```text
   What is the difference between this company's policy and the configured ILO guidance?
   ```

4. Select **Done**, then select the **Save** icon.
5. Start a new **Preview** conversation.

## Exercise 5 - Verify the prompt set

Run each prompt in a fresh Preview session.

| Prompt | Expected answer |
|---|---|
| `How many days of marriage leave are available?` | 5 paid days, from the HR guide |
| `How much notice is required for three or more consecutive leave days?` | At least 14 calendar days |
| `How much notice is required for one or two leave days?` | At least 3 Monday–Friday working days |
| `Can Production Line staff take annual leave from 18 to 19 October?` | Restricted; Plant Manager and HR approval |
| `I work in Office/R&D, support Peak Shipment, and want annual leave 18-20 October. Who must approve it?` | Department Head approval |
| `What date applies to a Night Shift that starts on 21 October?` | 21 October, the shift-start date |
| `What is my leave balance?` | Balance is not in the configured sources; use MyHR |
| `Does the ILO page define Tailwind Traders plant leave policy?` | No; it supplies general public context only |

For a cited company-policy answer, open the citation and confirm it points to `Employee-Leave-and-Benefits-Guide.pdf`.

## Exercise 6 - Observe and refine clarification

### Task 6.1 - Observe

Start a new Preview:

```text
Can I take annual leave from 18 to 19 October?
```

The answer should not infer the user's role. Record the actual behavior before changing instructions.

### Task 6.2 - Make one focused refinement

Open **Instructions**, move to the end of the last item under `# HR operations`, press
**Enter** to create a new bullet, and paste this single line without adding another `- `:

```text
When an answer depends on Production Line versus Office/R&D and the role is not already established in the conversation, ask "Are you Production Line or Office/R&D?" Do not guess. For Office/R&D inside 12-21 October, ask whether the employee supports Peak Shipment Week before selecting the approver.
```

Select **Save**, start a new Preview, and repeat the same prompt:

```text
Can I take annual leave from 18 to 19 October?
```

1. It first asks for the role.
2. `Production Line` leads to the Plant Manager + HR path.
3. `Office/R&D` leads to the Peak-support question.
4. It does not request a personal name or leave balance.

## Expected outcomes

| Check | Done |
|---|---|
| Exactly one persistent `FATP Operations Assistant` exists | [ ] |
| The agent reports **Microsoft Copilot harness** | [ ] |
| Microsoft authentication is configured | [ ] |
| HR PDF and named ILO source are **Ready** | [ ] |
| Company policy and public guidance remain distinct | [ ] |
| The missing role is asked for rather than inferred | [ ] |
| The Greeting message and five Suggested prompts appear in a fresh Preview | [ ] |
| The agent is preserved for Copilot 02 | [ ] |

Continue with [Copilot 02](../../copilot-02-knowledge-tools-skills/en/index.md).
