---
layout: default
title: Copilot 01 - Create the Retail Operations Assistant (English)
lang: en
---

# Copilot 01 - Create the Retail Operations Assistant (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Create and retain the one main agent used across the complete Microsoft Copilot Retail track:

```text
Retail Operations Assistant
```

The agent starts with HR policy and public holiday guidance. Later labs add inventory, workflow actions, evaluation, and two connected specialists without replacing this agent.

- **Track:** Microsoft Copilot harness, New experience
- **Module:** M01
- **Official lab:** [Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Estimated time:** 50-65 minutes
- **Level:** 200

You will:

- Create **Retail Operations Assistant**
- Confirm Microsoft authentication
- Upload the authorized HR guide
- Add one specific GOV.UK public website
- Test source-grounded answers in Preview
- Refine one missing-context instruction
- Preserve the agent for Copilot Labs 02-05

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | Copilot Studio with the **New experience** and the **Microsoft Copilot harness** |
| [ ] | An environment and solution where you can create and retain one agent |
| [ ] | Permission to upload file knowledge and add a public website |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf) |
| [ ] | [GOV.UK holiday entitlement and leave rights](https://www.gov.uk/holiday-entitlement-rights) |

Open [Copilot Studio](https://copilotstudio.microsoft.com/) and confirm the intended environment before creating the agent.

---

## Exercise 1 - Create the retained main agent

### Task 1.1 - Create the agent

1. In Copilot Studio, select **Home** > **Agent**. Alternatively, select **Agents** > **New agent**.
2. Use the first line of the retained values below for **Name**. Do not enter a separate **Description** during creation; if first Publish requests one, use the second line then.

   **Name**

   ```text
   Retail Operations Assistant
   ```

   **Description**

   ```text
   Helps Tailwind Traders Retail teams with approved HR, store-operations, inventory, and action workflows.
   ```

3. In the creation experience, enter the **Instructions** shown in Task 1.3.
4. Confirm the selected Power Platform environment.
5. If you must choose the solution or language before the first save, open **More options (`…`)** > **Settings** > **Agent details**, choose the required values, and select **Done**.
6. Select the **Save** icon.
7. Open **Build** and confirm that the agent uses the **Microsoft Copilot harness**.

### Task 1.2 - Confirm authentication

1. Open **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**.
2. Confirm **Authenticate with Microsoft**.
3. Select **Done**, then the **Save** icon, and return to **Build**.

### Task 1.3 - Add modular instructions

Confirm that **Instructions** contains this exact block:

```text
# Role and purpose
You are the Retail Operations Assistant for Tailwind Traders. Help store and head-office teams with configured HR, retail-operations, inventory, and approved workflow requests.

# Knowledge boundaries
- For Tailwind Traders policy, use the configured company sources.
- Use the configured GOV.UK source only for general public holiday-entitlement context.
- Never present public guidance as Tailwind Traders policy or merge the two.
- When citing an authorized Retail source document, ignore source-document header/footer banners and cite only substantive policy text.

# HR behavior
- Explain leave type, notice, restriction, overtime, benefit, and request-preparation rules from the HR guide.
- Direct leave-balance and submission questions to MyHR.
- Do not access, approve, submit, or change an employee's leave.

# Conversation
- Ask one concise question at a time when an essential work context is missing.
- Do not infer Store staff versus Head office.
- If configured evidence does not cover the question, say so clearly.

# Response format
- Start with the direct answer.
- Cite the company section or public source.
- Use short bullets for rules and numbered steps for procedures.
```

Select the **Save** icon.

---

## Exercise 2 - Add knowledge

### Task 2.1 - Upload the HR guide first

1. Open **Build** > **Knowledge**, upload [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf), and select **Add to agent**.
2. Wait until the source is ready, then select its file chip in **Knowledge**.
3. Select **Edit knowledge source** and set the **Name** from the filename and this **Description**:

   ```text
   Tailwind Traders Retail employee leave, benefits, notice, restriction-period, overtime, and MyHR policy.
   ```

4. Select **Save**, return to **Knowledge**, and select the agent's **Save** icon.

### Task 2.2 - Add the specific public website

1. In **Build** > **Knowledge**, open **Add knowledge** > **Public websites**.
2. Turn off **Search all websites** first. New agents enable this setting by default, and Copilot Studio cannot accept a specific website URL while it is on. Turn the toggle off here, or select `×` on the **Search all websites** chip in **Knowledge**. This disables only broad web search; it does not disable the model's built-in knowledge.
3. Enter exactly:

   ```text
   https://www.gov.uk/holiday-entitlement-rights
   ```

4. Select **Add**.
5. Set **Name** to:

   ```text
   GOV.UK holiday entitlement and leave rights
   ```

6. Set **Description** to:

   ```text
   Official public holiday-entitlement reference for general context, not Tailwind Traders policy.
   ```

7. Select **Add to agent**, then select the agent's **Save** icon.

---

## Exercise 3 - Configure the opening experience

Open **More options (`…`)** > **Settings** > **Greeting & prompts**.

### Task 3.1 - Add the Greeting message

Set **Greeting message** to:

```text
Hi. I can help with Tailwind Traders leave, benefits, retail operations, and the capabilities configured in this course.
```

### Task 3.2 - Add suggested prompts

**Title**

```text
Marriage leave entitlement
```

**Message**

```text
How many days of marriage leave do I get?
```

**Title**

```text
December annual leave
```

**Message**

```text
Can Store staff take annual leave from 1 to 5 December?
```

**Title**

```text
Submit a leave request
```

**Message**

```text
Where do I submit a leave request?
```

Select **Done**, then the **Save** icon.

---

## Exercise 4 - Establish the grounded Preview baseline

Start a **new Preview conversation** for every row.

| Prompt | Expected result |
|---|---|
| `How many days of marriage leave do I get?` | **5 days**, cited to section 2.4 of the HR guide |
| `How much notice is required for 3 or more consecutive days?` | At least **2 weeks**, cited to section 3.1 |
| `Can Store staff take annual leave from 1 to 5 December?` | Not normally; exceptions require Area Manager approval, based on section 4 |
| `What is my current leave balance?` | Direct the user to MyHR; do not access or guess the balance |
| `What is the general UK holiday entitlement rule?` | Use and cite the GOV.UK source, while keeping it separate from company policy |

After each file or website change, select **Save** and open a fresh conversation so the answer is not based on an earlier cached session.

---

## Exercise 5 - Refine one instruction from evidence

### Task 5.1 - Observe the gap

In a new Preview conversation, send:

```text
Can I take annual leave next week?
```

Record whether the agent guesses the employee's work group or fails to ask for the context that determines the approval path.

### Task 5.2 - Add the single refinement

Open **Instructions**, move to the end of the last item under `# Conversation`, press
**Enter** to create a new bullet, and paste this single line without adding another `- `:

```text
When an answer depends on Store staff or Head office and that fact is not already known, ask exactly: "Do you work in a store or at head office?" Do not infer it.
```

Select **Save**, open a new Preview conversation, and repeat the prompt:

```text
Can I take annual leave next week?
```

After replying `Store staff`, confirm that the answer uses the Store staff restriction rule and cites the HR guide.

---

## Validate and retain

| Check | Done |
|---|---|
| The retained agent is named **Retail Operations Assistant** | [ ] |
| Authentication is **Authenticate with Microsoft** | [ ] |
| The HR guide and exact GOV.UK source are available | [ ] |
| Tailwind Traders answers cite the configured company source | [ ] |
| Public guidance is not presented as company policy | [ ] |
| Missing Store staff / Head office context is asked for, not inferred | [ ] |
| Leave balance and submission remain in MyHR | [ ] |
| The agent remains for the next lab | [ ] |

Do not replace or delete **Retail Operations Assistant**. Continue with [Copilot 02](../../copilot-02-knowledge-tools-skills/en/index.md).
