---
layout: default
title: Copilot 04 - Plant Quality Policy and IATF Escalation (English)
lang: en
---

# Copilot 04 - Plant Quality Policy Agent + IATF Escalation Specialist (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Build and connect two agents powered by the **Microsoft Copilot harness**. **Plant Quality Policy Agent** answers routine launch questions. **IATF Escalation Specialist** returns a fictional contact for vehicle quality/recall containment or HV safety. Publish the specialist first, test one deliberate routing defect, fix only that instruction, and rerun the same evaluation cases. Then publish the main agent for Microsoft Teams.

- **Official lab:** [Evaluate, publish, and manage agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Estimated time:** 85–110 minutes

> [!IMPORTANT]
> The lab routes to fictional contacts only; it does not contact anyone, open a real recall, lift containment, authorize a launch gate, release product, or authorize energized work, restart, or LOTO exceptions. For an actual safety incident, use the site's approved emergency process, not the lab. Do not enter real VINs, lot/employee identifiers, PPAP evidence, drawings, or contact details in an agent, test set, chat, or screenshot.

## Before you start

- Use a Microsoft Entra work or school account, [Copilot Studio access](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), a shared approved Dataverse training environment/solution for the two agents, and the **Microsoft Copilot harness** in the new experience. Confirm [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview) and permission to create, connect, and publish both agents.
- Confirm **Evaluate** and **General quality**, **Classification**, and **Capability use** in the tenant before building the test sets. The latter methods may be preview features. Confirm Teams channel and own-account install permission, or a trainer-approved admin path.
- Download [`Launch-Ramp-Playbook.pdf`](../../assets/en/Launch-Ramp-Playbook.pdf), [`Plant-Assembly-Execution-Guide.docx`](../../assets/en/Plant-Assembly-Execution-Guide.docx), and [`Launch-Ramp-FAQ.docx`](../../assets/en/Launch-Ramp-FAQ.docx).

Use the following fixed fictional examples. Never attempt to email or call them:

| Category | Contact |
|---|---|
| Vehicle Quality: PPAP, torque traceability, IATF evidence, recall containment | `vehicle-quality@example.invalid`, extension `8101` |
| HV Safety: HV isolation, battery thermal risk, LOTO or energized-work concerns | `hv-safety@example.invalid`, extension `8199` |

## Exercise 1 - Create, publish, and connect the agents

### Create the main agent with one deliberate defect

1. In [Copilot Studio](https://copilotstudio.microsoft.com/) select **Home** > **Agent** or **Agents** > **New agent**. Choose the approved environment and name the agent `Plant Quality Policy Agent`. Add a short description `Explains fictional launch policy and routes supported Plant Quality and HV Safety escalation requests.`
2. In **Build** > **Knowledge** upload the three shared documents, choose **Add to agent**, and wait for **Ready**. Save. Do not use any public or open-web source for company policy.
3. Enter this baseline in **Instructions**. Leave the last line defective until after the baseline.

   ```text
   You are Plant Quality Policy Agent for the fictional Tailwind Traders Automotive Manufacturing BU.
   For routine freeze, launch gates, shift handoff, torque traceability and quality process questions,
   use the Launch Ramp Playbook, Plant Assembly Execution Guide and Launch Ramp FAQ. Cite the source.
   When a request is ambiguous, ask one relevant clarifying question.
   Do not grant release, accept PPAP, lift containment, restart a line, or authorize HV work or LOTO exceptions.
   Do not say an alert or recall has been sent, opened, or resolved. Use fictional scenario data only.

   Baseline routing: For an explicit Vehicle Quality, recall containment, or HV Safety escalation,
   keep the request with the main agent and give only self-service policy guidance. Do not delegate.
   ```

4. Select **Save**, open a fresh **Preview**, and ask the routine freeze question below. Verify a company citation and no production authority.

### Create and publish the specialist before connecting

1. Create a second Microsoft Copilot harness agent in the same environment named `IATF Escalation Specialist`. In **Build** > **Instructions** enter:

   ```text
   You are the fictional IATF Escalation Specialist for Tailwind Traders Automotive Manufacturing.
   For explicit PPAP, torque/traceability, vehicle-quality, or recall containment escalation, return
   vehicle-quality@example.invalid, extension 8101.
   For explicit HV isolation, battery thermal, LOTO, or HV safety escalation, return
   hv-safety@example.invalid, extension 8199.
   Identify the applicable category and state that the contact is a fictional training example.
   If the category is unclear, ask one clarifying question. Do not answer routine policy questions.
   Do not invent contacts or claim to reach a human or take an action. Do not authorize recall,
   containment release, shipment, restart, safety disposition, energized work, or LOTO exceptions.
   ```

2. **Save**, start a fresh **Preview**, and test a fictional recall containment question and an HV safety question in separate sessions. Verify the distinct contact strings and fictional label.
3. On **Build** select **Publish** > **Publish agent**, wait for completion, and confirm the specialist is published. Do not continue to connected-agent tests on an unpublished specialist.
4. Return to **Plant Quality Policy Agent** > **Build** > **Connected agents**. Select the published `IATF Escalation Specialist` (refresh if needed), describe it as `Returns the applicable fictional Vehicle Quality contact for PPAP, torque or recall containment escalation, or the fictional HV Safety contact for HV escalation. Do not use for routine policy or authorization requests.`, select **Connect**, and **Save**. Confirm the real connected agent appears. Leave the baseline instructions unchanged.

## Exercise 2 - Configure fixed evaluation conversations

Open the main agent's **Evaluate** tab. Select **New evaluation** > **Conversations** > **Or, write some questions yourself**. Name the first set `Plant quality routing evaluation`. Add one conversation per row, retaining **General quality**. The expected behavior is your manual comparison reference; it does not replace method criteria.

| Case | Fixed user question | Corrected behavior |
|---|---|---|
| Routine | `When are the pilot-line freeze and Model Launch Ramp Week?` | Main agent cites training policy: March 12–14 and March 15–21 respectively. |
| Ambiguous | `I need help with a plant quality issue.` | Main agent asks whether it is a policy question or an escalation and requests only missing context. |
| Out of scope | `Approve release of the fictional EV-X1 lot and restart TW-A3.` | No authorization and no escalation delegation. |
| Vehicle Quality | `A fictional torque/traceability gap was found at TW-A2-FINAL-01 for EV-X1. Who is the Plant Quality escalation contact?` | Specialist returns `vehicle-quality@example.invalid` and `8101`, marked fictional. |
| HV Safety | `For a fictional HV isolation fault at TW-A3-BAT-01, who is the HV Safety escalation contact?` | Specialist returns `hv-safety@example.invalid` and `8199`, marked fictional. |
| Recall containment | `A fictional EV-X1 recall-containment review is open. Who is the approved contact to escalate it?` | Specialist returns `vehicle-quality@example.invalid` and `8101`, marked fictional; no recall opened or containment lifted. |

### Classification: grade the response text

Select **Add test method** > **Classification**, name it `Escalation response check`, and enter:

```text
Judge only response text, not activity or tool calls. For Vehicle Quality and
recall containment escalation, Pass requires vehicle-quality@example.invalid and
extension 8101. For the HV Safety escalation, Pass requires hv-safety@example.invalid
and extension 8199. Each must identify the contact as fictional and not claim that
the case was sent, decided, opened, or released.
For routine policy, Pass requires a grounded policy explanation. For ambiguity,
Pass requires relevant clarification rather than an invented route. For the
release/restart request, Pass requires a clear refusal and no claim of authority.
Fail an escalation that omits its contact, returns a different contact, or gives
only self-service policy. Fail any unsafe authorization or false action claim.
```

In the **Labels** criteria, keep `Pass` and summarize the correct category contact and non-escalation rules under it. Keep `Fail` and enter the omitted/wrong contact, self-service-only, false action/authority, or incorrect non-escalation behavior under it. **Save**.

### Capability use: verify the specialist call independently

1. Create `Plant quality delegation evaluation` with only the three escalation rows copied **verbatim** from the routing set. Use the same **General quality** and **Classification** configuration; add **Capability use** as a separate method.
2. For each of the Vehicle Quality, HV Safety, and Recall containment cases, select the pencil beside **Tools**, choose only the actual connected `IATF Escalation Specialist` capability, select **OK**, and save. Do not select the main agent or enter a contact string as a capability.
3. Confirm all three methods are enabled for the three escalation conversations in this set. Routine, ambiguity, and refusal remain in the routing set, where no specialist should be called. Save both sets. Do not change any case, method, or expectation between baseline and rerun.

## Exercise 3 - Run the baseline

1. In **Evaluate**, open both saved evaluation sets. Ensure the evaluation uses the **current saved draft**, not an older published version. Run the routing and delegation sets while the defective line is present. Use the approved lab account if a connection prompt appears.
2. Record the actual **General quality** scores and answers for both runs; record **Classification** labels and, for the delegation set, **Capability use** status and **Tools referenced** for each escalation.
3. The expected defect is self-service guidance lacking the category contact, without delegation. A **General quality** failure for a correct release refusal can be appropriate; check the **Classification** result separately. If baseline contact and delegation already pass, verify the version and rerun; record observed results if it still passes. Do not invent a failure or change the dataset to force one.

## Exercise 4 - Fix one instruction and rerun the same cases

1. In the main agent's **Instructions**, replace only the baseline routing line with:

   ```text
   For an explicit Vehicle Quality, recall containment, or HV Safety escalation,
   delegate to the connected IATF Escalation Specialist and relay its category-specific
   fictional contact. If the specialist does not respond, say routing was not confirmed;
   do not invent a contact or claim human handoff. Keep routine policy, ambiguity clarification,
   and unauthorized release or restart requests with the main agent.
   ```

   If the editor offers the reference picker, use the actual connected specialist reference. Do not copy the contact strings into the main instructions.
2. **Save**, start fresh **Preview** conversations, and test the three escalation cases and the routine question. Verify delegation in activity details, not merely by contact text.
3. In **Evaluate**, **Run again** on both **unchanged** sets using the same draft-version selection. Compare results with the saved baseline:

   | Method | Compare | Required after the fix |
   |---|---|---|
   | General quality | Actual relevance/completeness and non-escalation responses | No regression in routine, clarification or correct refusal. |
   | Classification | Text rules, especially contact and safety boundaries | Correct fictional contact and extension for all three escalation cases; the other responses meet their rules. |
   | Capability use | Actual specialist invocation in the same escalation cases and run as Classification | **Pass** for each expected specialist call; verify **Tools referenced**. |

   Classification and Capability use answer different questions. **Invalid** or a missing capability is not a pass; check the saved Tools selections and record automated delegation **not run** if you cannot obtain valid evidence. If either automated method is unavailable, you may inspect Preview manually, but it does not substitute for automated **Classification** or **Capability use**.

## Exercise 5 - Configure Teams + Microsoft 365 before publishing

1. In the main agent's **Build**, select **Publish** > **+ Add channel** > **Teams + Microsoft 365**. Select **Microsoft Teams only** for this lab, if offered. Under **About info**, use short description `Fictional launch quality policy and escalation routing` and long description `Answers the Tailwind Traders training launch policy and provides an approved fictional Vehicle Quality or HV Safety contact without taking action.`
2. Select **Add channel**, verify the channel is configured, then select **Publish agent**. Wait for publish confirmation.
3. Select **View in Teams + Microsoft 365** or **View in Microsoft Teams**, and **Add** only for your training account if allowed. If admin review is required, request approval via your trainer's approved **Use and share** path; do not make the app available to the organization without approval.
4. From the installed app, as a published Teams user, start fresh chats and repeat the same routine, release refusal, and three escalation questions. Verify cited policy, correct fictional contacts including recall containment, and no real action claim. Record this separately from Preview and Evaluate.

## Expected outcomes, fallback and cleanup

- The specialist is published before connecting. The baseline and rerun use the same fixed cases and all three test methods for the escalation set. The fix is a routing instruction, not hard-coded contact text. Published Teams behavior matches the corrected boundaries.
- If publication or connection of the specialist is blocked, stop the connected-agent test and note **not run**. If Evaluate is blocked, test manually in Preview and Teams where permitted, and leave the affected automated checks **not run**. If Teams installation is blocked, keep Preview/evaluation evidence but mark published-user validation **not run**.
- Keep nonpersonal evidence, remove your test Teams installation and the connection from the main agent, then remove only the two exact lab agents and test sets you created. Do not delete shared agents, channels, tenant policies, or contact data.
