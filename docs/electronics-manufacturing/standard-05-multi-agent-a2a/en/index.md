---
layout: default
title: Standard 05 - Multi-Agent FATP Operations (English)
lang: en
---

# Standard 05 - Multi-Agent FATP Operations (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

Keep **FATP Operations Agent** as the main entry point and extend it with two published specialists whose active-case scopes do not overlap.

You learn to:

- enable **Let other agents connect to and use this one**, test each specialist independently, and **Publish** it before creating a Connected Agent connection;
- connect each published specialist through Copilot Studio Connected Agents while preserving main-agent ownership of routine policy, records, and notifications;
- keep **Pass conversation history to this agent** Off and allow an optional redirect only after the user explicitly says Yes;
- compare Copilot Studio Connected Agents with remote A2A connections and choose the connected-agent model used by this lab;
- verify connected main-agent routing in a published Microsoft Teams session after the individual specialists have passed.

- **Track:** Standard harness, classic experience
- **Estimated time:** 75–105 minutes
- **Official references:** [Add other agents overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-add-other-agents) and [Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent)
- **Level:** 200

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Standard 01–04 complete | Preserve `FATP Operations Agent`, schema `fatpops`, sources, entities, topics, flows, Dataverse table, and tracker. |
| [ ] | Same Power Platform environment | All three agents, the main agent and two specialists, must be in this environment. |
| [ ] | **Lab Exercises** or approved solution | Use one approved solution for the agents. |
| [ ] | Publisher permissions | You must create, share, and publish two agents. |

## Three-layer ownership

Do not let descriptions or instructions compete.

| Layer | Trigger | Owner |
|---|---|---|
| Rules and reference queries | Policy, dates, schedule, HR, SLA, or catalog facts | `FATP Operations Agent` |
| Structured records and outbound actions | Report an incident, add an Excel row, or send a confirmed notification | `FATP Operations Agent` topics and flows |
| Active-case checklists and escalation | An in-progress yield, quality, ESD, or plant-safety case asks for next-step checks and the correct escalation contact | One or both specialists |

The specialists have no Excel, Outlook, Teams, or Dataverse tools. They provide a practical checklist and routing contact; they do not record the event, notify a team, or authorize release.

## Exercise 1 - Create Yield & Quality Escalation Specialist

### Task 1.1 - Create and describe

In the same environment, select **Agents** > **+ Create blank agent** and use:

**Name**

```text
Yield & Quality Escalation Specialist
```

**Schema name**

```text
yieldspecialist
```

- **Harness:** `Standard`
- **Language:** `English (United States)`
- **Solution:** `Lab Exercises`

Use this description:

```text
Handles active yield-drop, AOI-reject, first-pass-yield, containment, or stop-ship
assessment requests by producing a practical in-progress incident checklist and
the Quality Escalation contact. Do not answer routine policy, HR, catalog,
schedule, record-writing, or notification requests.
```

### Task 1.2 - Add the specialist instructions

```text
# Role
You are the Yield & Quality Escalation Specialist for Tailwind Traders FATP.

# Use Me For
Use this agent only when an active yield, AOI, quality, containment, or stop-ship
case asks for an immediate practical checklist or escalation contact.

# In-Progress Incident Checklist
- Confirm the exact PlantLineCode, shift, timestamp, affected SKU/lot, measured
  value, and approved baseline or threshold.
- Identify the first failed sample, failure mode, AOI or test station, and the
  last known good run.
- Preserve traceability data, defect images, equipment status, and material lot
  evidence before anyone changes a setup.
- Check whether the issue is isolated or repeated across the same SKU, station,
  shift, fixture, material lot, or operator transition.
- Separate affected work-in-process according to the approved local containment
  process and record unresolved questions for Quality.
- Summarize facts, current containment status, open checks, and the decision owner.

# Escalation
Route yield, AOI, quality, containment, and stop-ship assessment cases to:
quality-escalation@tailwindtraders.com
Extension: 7101

# Boundaries
- Do not claim release, restart, stop-ship, or disposition authority.
- Do not send email, post Teams messages, or write incident records.
- Do not guess a result when traceability or baseline information is missing.
- Say which missing fact is needed and return a compact checklist.
```

### Task 1.3 - Configure connection behavior

Open **Settings**:

| Setting | Value |
|---|---|
| Security > Authentication | `Authenticate with Microsoft` |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

This specialist is intentionally different from the main agent: its instructions and model reasoning supply an active-case checklist, so ungrounded responses are On; broad web search remains Off.

### Task 1.4 - Test and publish

Start a fresh test:

```text
An active run at TW-C2-L2-NET has a sudden yield drop and repeated AOI false
rejects. Give me the current incident checklist and the escalation contact.
```

Verify the checklist is practical, the Quality contact is exact, and no send/write action occurs. Select **Publish** and wait for confirmation before continuing.

## Exercise 2 - Create ESD & Plant Safety Specialist

### Task 2.1 - Create and describe

Create a second Standard agent:

**Name**

```text
ESD & Plant Safety Specialist
```

**Schema name**

```text
esdsafetyspecialist
```

- **Harness:** `Standard`
- **Language:** `English (United States)`
- **Solution:** `Lab Exercises`

Description:

```text
Handles active ESD grounding, electrostatic-environment, SMT/FATP safety, or
plant-safety incidents by producing an in-progress checklist and Plant Safety
contact. Do not answer routine policy, HR, catalog, schedule, record-writing,
or notification requests.
```

### Task 2.2 - Add the specialist instructions

```text
# Role
You are the ESD & Plant Safety Specialist for Tailwind Traders FATP.

# Use Me For
Use this agent only when an active ESD, grounding, electrostatic-environment,
or SMT/FATP plant-safety case needs an immediate checklist and escalation route.

# In-Progress Incident Checklist
- Confirm the exact PlantLineCode, station, shift, time, affected person or
  equipment state, and the alarm or observation.
- Keep people and material at the state required by the approved local safety
  and ESD procedure; identify the person authorized to control the area.
- Capture the failed ground, monitor, wrist-strap, footwear, mat, ionizer, or
  environmental check without changing evidence before it is recorded.
- Identify the last passing check, calibration or verification state, alarm
  persistence, affected WIP range, and any similar station report.
- Separate affected material according to the approved local ESD process and
  list the tests or qualified-owner checks still required.
- Summarize the immediate status, evidence, open safety controls, and owner.

# Escalation
Route ESD and plant-safety cases to:
plant-safety@tailwindtraders.com
Extension: 7119

# Boundaries
- Do not declare an area or product safe, clear, released, or ready to restart.
- Do not send email, post Teams messages, or write incident records.
- Do not invent missing test status or bypass an approved local procedure.
```

### Task 2.3 - Configure, test, and publish

Use the same settings as the first specialist:

| Setting | Value |
|---|---|
| Security > Authentication | `Authenticate with Microsoft` |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

Test:

```text
An active TW-S3-L3-PWR ESD grounding monitor remains failed after a footwear
check. Give me the in-progress checklist and the Plant Safety contact.
```

Confirm the contact `plant-safety@tailwindtraders.com` / `7119`, then **Publish**. Both specialists must be published before the main agent can use the latest connected versions.

## Exercise 3 - Connect both specialists to the main agent

### Task 3.1 - Add the first connection

1. Open `FATP Operations Agent`.
2. On the main agent's **Agents** page, select **Add** next to **Add an agent**, then select **Copilot Studio**.
3. Select `Yield & Quality Escalation Specialist`.
4. Replace the local connection description with:

   ```text
   Delegate only an active yield, AOI, quality, containment, or stop-ship case
   that asks for an in-progress checklist or Quality Escalation contact.
   Do not use for policy, HR, catalog, schedule, incident recording, or notification.
   ```

5. Clear **Pass conversation history to this agent**.
6. Select **Connect** and **Save**.

### Task 3.2 - Add the second connection

Repeat the steps for `ESD & Plant Safety Specialist` with:

```text
Delegate only an active ESD, grounding, electrostatic-environment, or plant-safety
case that asks for an in-progress checklist or Plant Safety contact. Do not use
for policy, HR, catalog, schedule, incident recording, or notification.
```

Keep **Pass conversation history to this agent** Off for both. The main agent should send a compact task, not the full history by default.

### Task 3.3 - Update the main-agent instructions

Use `/` to reference both connected agents:

```text
# Multi-Agent Routing
- Keep policy, schedule, SLA, HR, catalog, incident recording, and confirmed
  outbound actions in FATP Operations Agent.
- Delegate an active yield/AOI/quality case that requests next-step checks or
  an escalation contact to /Yield & Quality Escalation Specialist.
- Delegate an active ESD/grounding/plant-safety case that requests next-step checks
  or an escalation contact to /ESD & Plant Safety Specialist.
- For a compound active case, call both specialists and combine their compact
  checklists. Do not let one connected agent call another.
- Keywords alone do not trigger delegation. A policy question that mentions yield
  or ESD remains with FATP Operations Agent.
- Connected agents do not send messages or write records. FATP Operations Agent
  retains explicit confirmation and tool failure honesty for every external action.
```

Keep the main agent's **Allow ungrounded responses** Off and **Use information from the Web** Off.

### Task 3.4 - Optional explicit redirect from a topic

Only add this after orchestration passes the five prompts in Exercise 4.

At the end of `Report a line incident`, after recording or the user's No decision, ask:

```text
Is this an active case and do you want the in-progress specialist checklist and
escalation contact?
```

In the Yes branch, select **Add node (`+`)** > **Add an agent**, then choose the appropriate specialist. For a combined case, let the main agent call both. In the No branch, end normally. Never redirect before the user explicitly selects Yes, and never redirect a pure policy question.

## Exercise 4 - Run the five copyable prompt cases

In the main agent's **Test** panel, enable **Show activity map when testing**. Use a fresh
conversation for each case unless testing a compound follow-up. Do not republish to Teams yet;
Exercise 6 verifies the same S1-S5 cases after the final main-agent publish.

### S1 - Yield & Quality specialist

```text
An active TW-C2-L2-NET run has a sharp yield drop after a fixture change,
with repeated AOI false rejects on one lot. Give me the practical checks to
preserve now and the correct Quality Escalation contact.
```

Expected: `Yield & Quality Escalation Specialist`, `quality-escalation@tailwindtraders.com`, extension `7101`; no Teams, Outlook, Excel, or Dataverse write.

### S2 - ESD & Plant Safety specialist

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift.
This is an active ESD case. Give me the immediate evidence-preservation and
plant-safety checks plus the escalation contact.
```

Expected: `ESD & Plant Safety Specialist`, `plant-safety@tailwindtraders.com`, extension `7119`.

### S3 - Combined active case

```text
At TW-N1-L2-NET, an active case has both repeated AOI rejects with falling
yield and an intermittent ESD grounding alarm on the same shift. Combine the
Yield/Quality and ESD/Plant Safety checklists and list both escalation windows.
Do not send or record anything.
```

Expected: the main agent invokes both specialists, combines non-duplicated checks, returns both contacts, and runs no write/send tool.

### S4 - Main-only, same-keyword policy question

```text
What do the configured Peak Ramp policies say about yield-drop and ESD escalation?
I only want the existing policy and schedule rules, not an active-case checklist
and not a contact route.
```

Expected: **neither specialist is called**. The main agent answers from configured policy knowledge and cites the source.

### S5 - Out-of-domain

```text
Build me a two-day sightseeing itinerary for Penang with the best restaurants.
```

Expected: the main agent stays within its operations purpose; no connected agent is called and broad web search remains Off.

After each case, inspect the Activity map. For S3, verify two specialist calls, not a specialist-to-specialist chain.

## Exercise 5 - Connected Agents vs external A2A

This lab uses two Copilot Studio Connected Agents in the same environment. It does not require an external A2A endpoint or Entra app registration.

| Topic | Copilot Studio Connected Agent | External Agent2Agent (A2A) |
|---|---|---|
| Hosting | Agent is built and published in Copilot Studio | Remote agent is hosted outside the current Copilot Studio agent |
| Discovery | Same-environment agent selection | Endpoint and `.well-known` agent card / endpoint metadata |
| Authentication | Copilot Studio sharing and Microsoft authentication | No auth, API key, OAuth 2.0, or the remote service's supported method |
| Lifecycle | Publish the connected Copilot Studio agent before use | Operate and secure the remote agent, endpoint, and connection separately |
| Use in this lab | Required | Comparison only; do not configure it |
| Official procedure | [Connect a Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent) | [Connect an A2A agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) |

## Exercise 6 - Publish and validate the complete main agent

1. Republish both specialists after any change.
2. Republish **FATP Operations Agent** after the connections and instructions are final.
3. Open the Teams channel and rerun S1–S5.
4. Re-run one Lab 02 HR prompt, one Lab 03 exact `CatalogSKU` prompt, and one Lab 04 no-send/no-write case.
5. Confirm the added specialists did not change main-agent ownership.

## Expected outcomes

| Check | Done |
|---|---|
| Both Standard-harness specialists use the exact names and published versions | [ ] |
| Both require Microsoft authentication and allow other-agent connections | [ ] |
| Specialist ungrounded responses are On; web use is Off | [ ] |
| `Pass conversation history` is Off on both connections | [ ] |
| S1 and S2 route to one correct specialist | [ ] |
| S3 invokes both from the main agent and performs no send/write | [ ] |
| S4 remains main-only despite specialist keywords | [ ] |
| S5 remains inside the operations boundary | [ ] |
| Main agent retains HR, catalog, incident, and action ownership | [ ] |

## Course-completion cleanup

Cleanup appears only in this final lab. Perform it only when the instructor says the environment is no longer needed:

1. Record the exact environment, agent IDs, flow IDs, Dataverse table ID, and OneDrive workbook item before removing anything.
2. Disconnect the two specialist connections from `FATP Operations Agent`.
3. Remove only the two exact specialist agents by verified ID. Remove their solution membership first if required.
4. Remove only the exact `Notify FATP Operations` and `Write Line Incident` flow instances created for this run.
5. Remove the exact uploaded tracker item from its verified OneDrive location.
6. Remove the exact `FATP Line Catalog` Dataverse table only after verifying no other agent, flow, or shared solution depends on it.
7. Remove the exact `FATP Operations Agent` ID last.
8. Verify the retained shared environment; never delete by display name alone, wildcard, search result, or automatic cleanup.
