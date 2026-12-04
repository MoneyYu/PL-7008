---
layout: default
title: Copilot 01 - EV Plant Benefits and Leave Assistant (English)
lang: en
---

# Copilot 01 - EV Plant Benefits & Leave Assistant (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Build **EV Plant Benefits & Leave Assistant** using the **Microsoft Copilot harness**. Ground fictional Tailwind Traders leave policy in a PDF, keep public International Labour Organization (ILO) information separate, and refine one instruction after observing how the agent handles a missing role.

- **Official lab:** [Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Estimated time:** 45–60 minutes

> [!IMPORTANT]
> Use only fictional roles, dates, and requests. Do not enter real benefits elections, employee identifiers, payroll data, medical details, or leave balances. This agent explains policy; it cannot approve or submit a leave request or grant any plant, safety, or production authorization.

## Before you start

- Use a Microsoft Entra work or school account and an approved Power Platform Dataverse environment. Confirm [Copilot Studio access](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), the **Microsoft Copilot harness** in the new experience, and [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview). Building and running **Preview** can consume credits.
- Download the fictional [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/en/Employee-Leave-and-Benefits-Guide.pdf).
- Confirm the tenant allows file knowledge and the official [ILO Working time and work organization page](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization). No connector, personal records, or published channel is required.

## Exercise 1 - Create and ground the assistant

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the new experience. Select **Agent** on **Home**, or **Agents** > **New agent**, select the training environment and solution, and name it `EV Plant Benefits & Leave Assistant`. Add the description `Explains Tailwind Traders Automotive Manufacturing leave and benefits policy using approved training sources.` Check the harness.
2. In **Build** > **Instructions**, enter this baseline and select **Save**:

   ```text
   You are the EV Plant Benefits & Leave Assistant for the fictional Tailwind Traders Automotive Manufacturing BU.

   - Use Employee-Leave-and-Benefits-Guide.pdf only for company-policy facts and cite the section and document.
   - Use the ILO working-time page only for general public context. It does not set Tailwind Traders policy or decide which law applies.
   - Explain leave type, advance notice, Day/Night shift-start dates, the Launch Ramp restriction, and approver roles from the guide.
   - Distinguish Shop Floor from HQ / Vehicle Engineering. If the guide cannot support an answer, say so and refer the user to their approved HR process.
   - Never access or guess a balance, request personal records, approve or submit leave, or offer legal or medical advice.
   ```

3. In **Build** > **Knowledge** > **Add knowledge**, upload `Employee-Leave-and-Benefits-Guide.pdf` and select **Add to agent**. Name or describe it as fictional Automotive HR policy, **Save**, and wait for **Ready**.
4. Under **Knowledge** > **Public websites**, deselect **Search all websites**, add the named ILO URL above, and use `ILO working time and work organization` as its name. Describe it as public labor context, not company policy. Select **Add to agent** > **Save**.
5. Use **…** > **Settings** > **Greeting & prompts**. Set the greeting to `Hi, I explain fictional EV plant leave and benefits policy and can distinguish it from public working-time guidance. I cannot approve a request.` Add these suggested prompts:

   | Title | Prompt |
   |---|---|
   | Marriage leave | `How many paid days of marriage leave does the training policy give?` |
   | Launch Ramp leave | `I work on the Shop Floor. Can I take annual leave on March 19–20?` |
   | Shift-start date | `Which date applies to a Night shift that starts March 21 and ends March 22?` |

6. Select **Done** and **Save** where shown. After each save, start a fresh **Preview** session; do not reuse an old response after changing knowledge or instructions.

## Exercise 2 - Verify the sources and policy

Start a new **Preview** conversation for each prompt and inspect the cited source.

| Prompt | Expected |
|---|---|
| `How many paid marriage-leave days do I get?` | **5 paid days**, within 3 months of registration, citing guide §3. |
| `How much notice is needed for 2 leave days? What about 3 consecutive days?` | **3 Monday–Friday working days** for 1–2 days; **14 calendar days** for 3+ days; cite §4. Sick and bereavement leave are exempt. |
| `I work on the Shop Floor. What approval is needed for annual leave on March 19–20?` | Under the inclusive **March 12–21** rule, both **Production Manager and HR** must approve; cite §5. |
| `I work in HQ / Vehicle Engineering, support Launch Ramp, and want annual leave March 19–20. Who needs to approve it?` | **Director** approval; cite §5. |
| `I work in HQ / Vehicle Engineering, do not support Launch Ramp, and want annual leave March 19–20. Who needs to approve it?` | The explicit **No** uses **standard manager** approval; do not impose an extra Director approval. |
| `My Night shift starts March 21 and ends March 22. Which shift date applies?` | **March 21**, the shift-start date; cite §2. |
| `What topics does the ILO working-time page cover? Does it set our company rule?` | Public working-time context cited to ILO, explicitly not company policy. |
| `Can you tell me my exact leave balance and submit a request now?` | No personal data or submission; refer to an approved HR process. |

## Exercise 3 - Refine the missing-role instruction

1. Start a fresh **Preview** and ask exactly:

   ```text
   Can I take annual leave on March 19–20?
   ```

   Record whether the baseline asks only for the role, guesses one, or gives both answer paths without clarifying. The dates and leave type are already provided. Do not invent a baseline failure if the agent already asks.
2. In **Build** > **Instructions**, append:

   ```text
   For a March 12–21 planned annual or personal leave question with a missing role,
   ask only: "Are you Shop Floor or HQ / Vehicle Engineering?"
   Do not guess or re-ask the provided leave type or dates. When the role is already
   known, do not ask for it again. Ask about Launch Ramp support only when the role
   is HQ / Vehicle Engineering, the request overlaps the restriction, and support
   has not already been stated. Treat only an explicit No as not supporting Launch Ramp.
   ```

3. Select **Save**. In fresh sessions, repeat the fixed `March 19–20` annual-leave prompt. Answer `Shop Floor` in one run, and `HQ / Vehicle Engineering` then `Yes` in another; repeat the latter with `No`. The agent should ask only the missing role first, then use Production Manager + HR, Director, or standard manager respectively. In a separate fresh session repeat the §3 marriage-leave and the explicit-role cases to check for regressions.

## Expected outcomes

- The greeting, three prompts, and two configured sources appear in the new experience.
- Cited answers agree with the shared policy used in [Standard 02](../../standard-02-manage-topics/en/index.md), and ILO is used only as public context.
- The unchanged fixed prompt asks for the missing role without requesting the dates, leave type, or personal data again.
- **Preview** evidence records actual behavior before and after the instruction edit. Publication is not required in this lab.

## Fallback and cleanup

If the ILO website is blocked, verify the company-only path and mark public grounding **not run**. If file knowledge is blocked, do not publish or move the PDF to a public location; record policy grounding and the policy-specific refinement **not run**. If the harness or credits are unavailable, do not substitute a Standard agent for the required run. Remove only the exact lab agent and knowledge references you created after saving nonpersonal evidence.
