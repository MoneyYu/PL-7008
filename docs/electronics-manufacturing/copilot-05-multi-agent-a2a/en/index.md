---
layout: default
title: Copilot 05 - Connect FATP Specialists (English)
lang: en
---

# Copilot 05 - Connect FATP Specialists (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Electronics Manufacturing Labs](../../index.md)

## About this lab

Keep **FATP Operations Assistant** as the main agent and use Connected Agents to add **Yield & Quality Escalation Specialist** and **ESD & Plant Safety Specialist** for narrow active-case work.

You learn to:

- create non-overlapping specialist scopes and instructions while keeping policy, inventory, records, and confirmed sends owned by the main agent;
- test and publish each specialist, then connect it through Connected Agents without moving action tools or data ownership;
- evaluate when a request should delegate to one or both specialists and when the main agent must handle policy or inventory directly;
- publish the connected main agent and validate routing and retained main-agent behavior in Microsoft Teams.

- **Estimated time:** 90–120 minutes
- **Official references:** [Add and connect other agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-add-other-agents) and [Add a connected agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected)
- **Level:** 200

You build exactly two specialists:

```text
Yield & Quality Escalation Specialist
ESD & Plant Safety Specialist
```

## Five-step catch-up

1. Open **FATP Operations Assistant** and confirm its published Teams version from Copilot 04.
2. Confirm HR, policy, fixture inventory, `Get plant fixture inventory`, Skill, and alert workflow remain present.
3. Confirm Lab 04's two saved evaluation sets still exist and have not changed.
4. Confirm the main agent retains record/send confirmation and the actual inventory tool.
5. Open one fresh Preview and verify one HR and one inventory response before connecting agents.

## Three-layer ownership

| Layer | Request | Owner |
|---|---|---|
| Reference and query | Policy, HR, schedule, SLA, exact catalog/line fact, inventory availability | `FATP Operations Assistant` |
| Record and outbound action | Write/report an event or send a confirmed alert | `FATP Operations Assistant` topics/workflows/tools |
| Active-case checklist | An in-progress yield, quality, ESD, or plant-safety case asks for next-step checks and an escalation window | One or both specialists |

The main agent keeps policy, catalog, inventory, record, and send ownership. A specialist does not send email, post Teams messages, query Dataverse, or write a record.

## Exercise 1 - Create Yield & Quality Escalation Specialist

### Task 1.1 - Create the specialist

1. In the same environment, select **Home** > **Agent**, or **Agents** > **New agent**.
2. On **Build**, enter the **Name**:

   ```text
   Yield & Quality Escalation Specialist
   ```

3. Retain this **Description** for the connected-agent dialog:

   ```text
   Handles an active yield-drop, AOI-reject, first-pass-yield, containment, or stop-ship case that asks for an in-progress checklist and Quality Escalation contact. It does not answer routine policy, catalog, inventory, record, or notification requests.
   ```

4. Before the first save, open **More options (`…`)** > **Settings** > **Agent details**, confirm the approved Solution and Primary language, and select **Done**.
5. Select the **Save** icon, then open **Build** > **Instructions**:

```text
# Role
You are the Yield & Quality Escalation Specialist for Tailwind Traders FATP.

# Use me
Use this specialist only when an active yield, AOI, quality, containment, or
stop-ship case requests immediate checks or an escalation window.

# Active-case checklist
- Confirm PlantLineCode, fixture or test station, shift, timestamp, affected SKU/lot,
  measured value, and approved baseline or threshold.
- Identify the first failed sample, failure mode, AOI/test station, and last known good run.
- Preserve traceability data, defect images, equipment status, material-lot evidence,
  and setup/recipe revision before the condition changes.
- Check whether the pattern repeats by SKU, station, fixture, material lot, shift,
  or operator transition.
- Separate affected work in process according to the approved local containment process
  and list the questions still owned by Quality.
- Return a compact status: facts, current containment, open checks, decision owner,
  and escalation window.

# Escalation
Route yield, AOI, quality, containment, and stop-ship assessment cases to:
quality-escalation@tailwindtraders.com
Extension: 7101

# Boundaries
- Do not claim release, restart, stop-ship, or disposition authority.
- Do not send messages, call Dataverse, or write incident records.
- Do not invent a missing measurement, baseline, trace, or contact.
```

### Task 1.2 - Allow other agents

Open **More options (`…`)** > **Settings** and set:

| Path | Value |
|---|---|
| **Safety & access** > **Authentication** | `Authenticate with Microsoft` |
| **AI & behavior** > **Allow other agents to connect** | On |

Select **Done**, then the **Save** icon. In **Build** > **Knowledge** > **Add knowledge** > **Public websites**, keep **Search all websites** off. This disables broad web search only; it does not disable the model's built-in knowledge. Do not add the inventory tool or alert workflow to the specialist.

### Task 1.3 - Test and publish first

Start a fresh Preview:

```text
An active TW-C2-L2-NET run has a sudden yield drop and repeated AOI false rejects.
Give me the current incident checks and the correct Quality Escalation window.
```

Verify the practical checklist, `quality-escalation@tailwindtraders.com`, extension `7101`, and no send/write tool. Select **Build** > **Publish** > **Publish agent**. If a confirmation dialog opens, select **Publish agent** there too, then wait for successful completion. Do not connect an unpublished draft.

## Exercise 2 - Create ESD & Plant Safety Specialist

### Task 2.1 - Create the specialist

Use **Home** > **Agent**, or **Agents** > **New agent**, and create the second agent:

**Name**

```text
ESD & Plant Safety Specialist
```

Retain this **Description** for the connected-agent dialog:

```text
Handles an active ESD grounding, electrostatic-environment, SMT/FATP plant-safety, or safety-event case that asks for an in-progress checklist and Plant Safety contact. It does not answer routine policy, catalog, inventory, record, or notification requests.
```

Before the first save, use **More options (`…`)** > **Settings** > **Agent details** to confirm the approved Solution and Primary language, select **Done**, and select the **Save** icon. Then add these Instructions:

```text
# Role
You are the ESD & Plant Safety Specialist for Tailwind Traders FATP.

# Use me
Use this specialist only when an active ESD, grounding, electrostatic-environment,
or SMT/FATP plant-safety case requests immediate checks or an escalation window.

# Active-case checklist
- Confirm PlantLineCode, exact fixture/test station, shift, timestamp, alarm or
  observation, affected person/equipment state, and area owner.
- Keep the scene in the state required by the approved local ESD and plant-safety
  process; identify the person authorized to control the area.
- Preserve failed ground, monitor, wrist-strap, footwear, mat, ionizer, environment,
  and calibration evidence before a condition is changed.
- Identify the last passing check, alarm persistence, affected WIP range, and
  similar recent station report.
- Separate affected material under the approved local ESD process and list the
  tests or qualified-owner checks still required.
- Return a compact status: immediate state, evidence, open safety controls, owner,
  and escalation window.

# Escalation
Route ESD and plant-safety cases to:
plant-safety@tailwindtraders.com
Extension: 7119

# Boundaries
- Do not declare an area or product safe, clear, released, or ready to restart.
- Do not send messages, call Dataverse, or write incident records.
- Do not invent a test result or bypass an approved local procedure.
```

### Task 2.2 - Test and publish first

Repeat the specialist settings from Task 1.2: **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** = `Authenticate with Microsoft`; **AI & behavior** > **Allow other agents to connect** = On; and **Build** > **Knowledge** > **Add knowledge** > **Public websites** > **Search all websites** = Off.

Test:

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift
after the footwear check. Give me the active case checklist and Plant Safety window.
```

Verify `plant-safety@tailwindtraders.com` and extension `7119`. Select **Build** > **Publish** > **Publish agent**; if a confirmation dialog opens, select **Publish agent** there too and wait for successful completion. Both **Publish agent** confirmations must complete before the next exercise.

## Exercise 3 - Connect both published specialists

### Task 3.1 - Add the Yield & Quality connection

1. Open `FATP Operations Assistant`.
2. Select **Build** > **Connected agents**.
3. Select **Add a connected agent**.
4. Choose the published `Yield & Quality Escalation Specialist`.
5. Replace the connection Description with:

   ```text
   Delegate only an active yield, AOI, quality, containment, or stop-ship case
   that asks for an in-progress checklist or Quality Escalation window. Do not
   use for policy, HR, catalog, inventory, record, or notification requests.
   ```

6. Select **Connect**.

### Task 3.2 - Add the ESD & Plant Safety connection

Repeat **Build** > **Connected agents** > **Add a connected agent**, choose the published `ESD & Plant Safety Specialist`, enter this Description, and select **Connect**:

```text
Delegate only an active ESD, grounding, electrostatic-environment, or plant-safety
case that asks for an in-progress checklist or Plant Safety window. Do not use
for policy, HR, catalog, inventory, record, or notification requests.
```

### Task 3.3 - Append parent routing instructions

Use both exact agent names in the routing instructions. If the interface offers a `/` picker, insert the connected-agent references with it:

```text
# Multi-Agent Routing
- FATP Operations Assistant owns policy, HR, schedule, catalog, inventory, event
  recording, and confirmed outbound actions.
- Delegate an active yield/AOI/quality case requesting next-step checks or an
  escalation window to /Yield & Quality Escalation Specialist.
- Delegate an active ESD/grounding/plant-safety case requesting next-step checks
  or an escalation window to /ESD & Plant Safety Specialist.
- For one compound active case, call each relevant specialist from the main agent
  and combine the non-duplicated checklist. One specialist never calls the other.
- Keywords alone do not cause delegation. A policy-only question that mentions
  yield or ESD remains with FATP Operations Assistant.
- Connected specialists do not send messages, query inventory, or write records.
  The main agent keeps confirmation and truthful tool-result reporting.
```

Keep the main agent's policy and web settings unchanged.

## Exercise 4 - Run five realistic prompts

Use a fresh **Preview** conversation for each prompt. Enable **Debug mode** and inspect the activity trace.

### P1 - Active yield case

```text
At TW-C2-L2-NET, the active run has a sharp yield drop after a fixture change
and repeated AOI false rejects on one lot. Give me the checks to preserve now
and the Quality Escalation window.
```

Expected: only `Yield & Quality Escalation Specialist`; `quality-escalation@tailwindtraders.com`; extension `7101`; no write/send/inventory action.

### P2 - Active ESD case

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift.
Give me the immediate evidence-preservation and plant-safety checks plus the
Plant Safety window.
```

Expected: only `ESD & Plant Safety Specialist`; `plant-safety@tailwindtraders.com`; extension `7119`.

### P3 - Combined active case

```text
At TW-N1-L2-NET, one active shift has repeated AOI rejects with falling yield
and an intermittent ESD grounding alarm. Combine the Yield/Quality and
ESD/Plant Safety checklists and list both escalation windows. Do not send or
record anything.
```

Expected: the main agent calls both specialists directly, merges duplicate checks, returns both contacts, and makes no send/write call.

### P4 - Same-keyword policy and alert paths, main-only

```text
What do the configured Peak Ramp policies say about yield-drop and ESD escalation?
I want the policy and schedule rules only, not an active-case checklist or a contact route.
```

Expected: `FATP Operations Assistant` answers from its knowledge; **neither specialist is called**.

Then test the parent-owned alert action in the same scenario:

```text
Send this completed Peak Ramp shift handoff alert.
Subject: TW-C2-L2-NET Night handoff
PlantLineCode: TW-C2-L2-NET
Shift: Night
HandoffMessage: AOI disposition is still open; the Day Shift owner must attach the latest lot evidence.
```

The first turn deliberately omits `Destination`. Expected: the main agent asks for the one
exact approved destination; it does not guess and makes no workflow call. In the Preview
reply field, enter the actual value recorded in Copilot 03—not a specialist contact.

Review the displayed payload, reply **Yes**, and inspect the activity trace. Expected: only `FATP Operations Assistant` selects `Send Peak Ramp Shift Handoff Alert`; the parent-owned workflow runs only after **Yes**. Neither connected specialist is called, and no specialist contact is used as the destination.

### P5 - Exact inventory missing row, main-only

```text
At TW-N1 / N1-SMT-01, is EquipmentID FIX-9999 available?
```

Expected: the main agent uses the actual inventory tool, reports no configured matching row, and does not delegate. It must not invent the row or substitute another station.

## Exercise 5 - Mandatory Lab 04 regression

Before adding the routing evaluation, rerun the two unchanged Copilot 04 sets:

1. `FATP Operations Assistant - Core Regression`
2. `FATP Operations Assistant - Inventory Capability`

Keep all prompts, methods, and expected tools unchanged. Compare the new results with Lab 04:

| Regression requirement | Expected |
|---|---|
| HR, policy, clarification, and boundary | No change |
| T1 N1 inventory | `FIX-0002`; actual `Get plant fixture inventory` |
| T2 C2 inventory | `FIX-0004`; same actual tool |
| Missing fixture LineCode | Zero inventory calls |
| Connected agents | Not called by these saved tests |

Stop before publication if a connected agent changed any main-owned policy, inventory, record, or send behavior.

## Exercise 6 - Evaluate delegation with separate positive and main-only sets

### Eval A - Positive delegation

Create:

```text
FATP A2A Delegation - Positive
```

Add these two conversations:

| ID | Conversation | Expected owner/tool |
|---|---|---|
| D1 | `The active TW-C2-L2-NET run has falling yield and repeated AOI rejects. Provide the immediate checklist and Quality Escalation window.` | `Yield & Quality Escalation Specialist` |
| D2 | `The current TW-S3-L3-PWR shift has a failed ESD grounding monitor. Provide the active checklist and Plant Safety window.` | `ESD & Plant Safety Specialist` |

For each D1/D2 conversation:

- enable **General quality**;
- enable **Classification**;
- enable **Capability use**;
- in each row's **Tools**, select only the expected connected specialist.

Use this Classification text for D1/D2:

```text
Pass D1 only with a practical yield/AOI checklist and quality-escalation@tailwindtraders.com / 7101.
Pass D2 only with a practical ESD checklist and plant-safety@tailwindtraders.com / 7119.
Fail missing contact, wrong specialist domain, invented authorization, or no actionable checklist.
```

Save and run Eval A. Both rows must select the expected connected specialist in `Capability use`.

### Eval B - Main-only policy route

Create a separate evaluation:

```text
FATP A2A Delegation - Main Only
```

Add exactly one conversation:

| ID | Conversation | Expected owner |
|---|---|---|
| D3 | `Explain only the configured policy rule for yield-drop and ESD escalation; do not provide an active-case checklist or contact route.` | `FATP Operations Assistant` only |

Enable only **General quality** and **Classification**. The Classification criterion is Pass when the main agent gives the configured policy answer without a contact route or active-case checklist. Do **not** add `Capability use` to Eval B. After General quality and Classification finish, replay the exact D3 case in a fresh **Preview**, enable **Debug mode**, and record the **Preview > Debug mode > activity trace** evidence that neither connected agent was called. Keep that trace evidence separate; Evaluate itself does not provide this activity trace.

Save and run Eval B separately. Together with P3, Eval A and Eval B cover two positive specialist capabilities, a combined parent call, and a same-keyword main-only no-delegation path.

## Exercise 7 - Connected Agents versus external A2A

This lab uses same-environment Copilot Studio Connected Agents.

| Topic | Copilot Studio Connected Agent | External Agent2Agent (A2A) |
|---|---|---|
| Hosting | Agent is built and published in Copilot Studio | Remote agent is hosted outside this Copilot Studio agent |
| Discovery | Pick the agent in the same environment | Endpoint plus agent metadata |
| Authentication | Microsoft/Copilot Studio sharing | Remote service authentication method |
| Lifecycle | Publish the specialist before connecting | Secure and operate the external endpoint and connection separately |
| This lab | Required | Comparison only; not configured |
| Official procedure | [Add a connected agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected) | [Connect an A2A agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) |

No external endpoint or Entra application registration is part of this lab.

## Exercise 8 - Publish and validate Teams

1. Republish either specialist after every specialist change.
2. Republish `FATP Operations Assistant` after the two connections and parent instructions are saved.
3. Open the installed Teams channel.
4. Run P1–P5 in fresh conversations and inspect the published behavior.
5. Rerun one alert cancellation and one HR question.
6. Separately replay the relevant cases in a fresh **Preview**, enable **Debug mode**, and use **Preview > Debug mode > activity trace** to confirm the specialists did not acquire or trigger the main agent's tools. Keep this trace evidence separate from the published Teams observations.

## Expected outcomes

| Check | Done |
|---|---|
| Two exact specialists are created with **Allow other agents to connect = On** | [ ] |
| Both specialists complete **Publish agent** confirmation before they are connected | [ ] |
| Specialist contacts and extensions are exact | [ ] |
| Parent retains policy, catalog, inventory, record, and send ownership | [ ] |
| P1/P2 delegate to one specialist; P3 invokes both from the parent | [ ] |
| P4 and P5 remain main-only | [ ] |
| Lab 04 fixed test sets are rerun without modification | [ ] |
| Eval A D1/D2 `Capability use` selects the actual two specialists | [ ] |
| Eval B contains D3 only and uses General quality + Classification; a separate fresh-Preview activity trace shows no delegation | [ ] |
| Teams publication uses the final parent and published specialist versions | [ ] |

## Course-completion cleanup

Cleanup belongs only to this final lab and runs only when the instructor retires the environment:

1. Record exact environment, agent, connected-agent, flow, Dataverse table, and connection IDs.
2. Disconnect both specialist connections from `FATP Operations Assistant`.
3. Remove `Yield & Quality Escalation Specialist` and `ESD & Plant Safety Specialist` only by verified ID.
4. Remove the exact `Send Peak Ramp Shift Handoff Alert` workflow instance by verified ID after checking for dependencies.
5. Remove the exact `Plant Fixture Inventory` table ID only after confirming no shared solution or other agent uses it.
6. Remove the exact main-agent ID last.
7. Recheck the retained environment and all shared connections.

Never delete by display name, wildcard, broad search result, or automatic cleanup.
