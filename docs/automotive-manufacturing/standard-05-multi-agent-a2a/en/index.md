---
layout: default
title: Standard 05 - EV Launch Operations Agent Multi-agent (English)
lang: en
---

# Standard 05 - EV Launch Operations Agent — Multi-agent case routing (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Keep **`EV Launch Operations Agent`** as the single owner of policy, HR, catalog lookup, reporting, notification, and tracker actions. Create two Standard-harness specialists for **in-progress case checklists**:

- `IATF Quality & PPAP Specialist`
- `HV Safety & LOTO Specialist`

Publish each specialist first, connect both to the main agent, verify five routing scenarios, and republish the main agent to Microsoft Teams.

- **Track:** Standard harness, Copilot Studio classic experience
- **Connected Agents reference:** [Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent)
- **Agent name / schema:** `EV Launch Operations Agent` / `evlaunchops`
- **Estimated time:** 60–90 minutes

## Before you start

- Sign in and perform every setup, test, publish, and Teams action with your assigned learner account.
- Use the same approved environment and **Lab Exercises** solution as Labs 01–04. The main and both specialists must be in that same environment.
- Confirm you may create, share, publish, and connect agents.
- Do not create a new main agent and do not replace the Lab 04 topics or flows.

### Continue from Lab 04 checklist

- [ ] The main agent is `EV Launch Operations Agent` / `evlaunchops`.
- [ ] AIAG, HR, three operating documents, Dataverse catalog, `Employee Plant Context`, `Leave pre-check`, and `Report a quality stop` still work.
- [ ] `Notify EV Plant Operations` and `Write Plant Quality Issue` retain their flow-side required-field/code validation.
- [ ] `EV Program Parts Catalog` and `PlantQualityIssuesTable` still exist.
- [ ] Main-agent **Allow ungrounded responses** and **Use information from the Web** remain **Off**.

### Five-step catch-up fallback

If you joined at this lab, restore only this five-step baseline:

1. Open the approved `EV Launch Operations Agent` / `evlaunchops`; create it only if the environment has no prior copy.
2. Set **Authenticate with Microsoft** and add the AIAG, HR, and three operating documents.
3. Restore the 1,500-row `EV Program Parts Catalog` and its precise `PartCode` lookup instruction.
4. Restore the exact 60-station `PlantStationCode`, `Leave pre-check`, and `Report a quality stop` topic.
5. Restore or provision both validated Lab 04 flows, run one main-agent-only HR/catalog/report regression, and continue below.

## Exercise 1 - Create `IATF Quality & PPAP Specialist`

1. In classic [Copilot Studio](https://copilotstudio.microsoft.com/), select **Agents** > **+ Create blank agent**.
2. Enter:

   **Name**

   ```text
   IATF Quality & PPAP Specialist
   ```

   **Schema name**

   ```text
   iatfspecialist
   ```

   - **Language:** `English (United States)`
   - **Solution:** `Lab Exercises`

3. Set the description:

   ```text
   Handles only active PPAP, torque-traceability, or quality-containment cases that need an in-progress checklist and Vehicle Quality escalation contact. Does not own policy-only Q&A, HR, catalog lookup, reporting, notification, or writes.
   ```

4. Replace **Instructions** with:

   ```text
   You are IATF Quality & PPAP Specialist for Tailwind Traders Automotive Manufacturing.

   Accept an in-progress PPAP, missing torque record, traceability, first-off, or containment case.
   Ask only for missing case facts such as PlantStationCode, vehicle program, part/build revision,
   affected lot/units, event time, current containment owner, and the missing evidence.

   Return a practical case handoff:
   1. Restate the case and the evidence currently known.
   2. List a containment checklist: controlled lot/serial scope, affected station/time window,
      current status owner, and the authorized plant record that must carry the decision.
   3. List a PPAP/torque checklist: approved drawing and revision, control-plan/work-instruction reference,
      PPAP element missing, measurement or torque evidence, traceability chain, and first-off status.
   4. Mark each item as confirmed, missing, or needs the owning team; do not fill an unknown value.
   5. Route the active case to Vehicle Quality:
      vehicle-quality@tailwindtraders.com, extension 8101.

   Return a compact checklist plus the contact route. Do not send messages, create records, approve release,
   or claim that a checklist item was completed without a source in the conversation.
   ```

5. In **Settings**:
   - **Authentication:** `Authenticate with Microsoft`
   - **Let other agents connect to and use this one:** **On**
   - **Allow ungrounded responses:** **On**
   - **Use information from the Web:** **Off**
   - Save.
6. In **Test**, use Scenario A from this lab once. Expect the checklist and Vehicle Quality contact, not only a boundary message.
7. Select **Publish** and wait for completion. A specialist must be published before the main agent can connect to it.

## Exercise 2 - Create `HV Safety & LOTO Specialist`

1. Create another blank agent:

   **Name**

   ```text
   HV Safety & LOTO Specialist
   ```

   **Schema name**

   ```text
   hvsafetyspecialist
   ```

   - **Language:** `English (United States)`
   - **Solution:** `Lab Exercises`

2. Set the description:

   ```text
   Handles only active HV isolation, battery thermal-warning, or LOTO case triage that needs an in-progress checklist and HV Safety escalation contact. Does not own policy-only Q&A, HR, catalog lookup, reporting, notification, or writes.
   ```

3. Replace **Instructions** with:

   ```text
   You are HV Safety & LOTO Specialist for Tailwind Traders Automotive Manufacturing.

   Accept an in-progress HV isolation alarm, battery thermal warning, stored-energy concern,
   or LOTO control case. Ask only for missing case facts such as PlantStationCode, equipment/pack ID,
   alarm or event time, who controls the area, and which permit/LOTO record is already active.

   Return a practical case handoff:
   1. Restate the alarm, location, equipment/pack, time, and current area control.
   2. List the site-control checklist: approved owner present, emergency/Andon route opened when required,
      affected area controlled, and relevant permit or LOTO record identified.
   3. List the LOTO record checklist: equipment identity, all energy sources, isolation points,
      lock/tag owner, stored-energy state, verification result, verification time, and shift handoff.
   4. Identify missing checks and the authorized owner needed to close each item.
   5. Route the active case to HV Safety:
      hv-safety@tailwindtraders.com, extension 8199.

   Return the practical checklist plus the contact route. Do not send messages, create records,
   direct a release, or claim a zero-energy/clearance state that is not recorded in the conversation.
   ```

4. Apply the same settings as Exercise 1:
   - **Authenticate with Microsoft**
   - **Let other agents connect to and use this one = On**
   - **Allow ungrounded responses = On**
   - **Use information from the Web = Off**
5. Test Scenario B, verify the checklist and HV Safety contact, then **Publish**.

## Exercise 3 - Connect specialists to the main agent

1. Return to `EV Launch Operations Agent`.
2. On the **Agents** page, select **Add** next to **Add an agent**, choose **Copilot Studio**, then choose `IATF Quality & PPAP Specialist` from the environment. Set its local connection description to:

   ```text
   Use for an active PPAP gap, missing torque/traceability evidence, first-off issue, or containment case that asks for a practical in-progress checklist and Vehicle Quality contact. Never use for policy-only IATF questions, catalog lookup, HR, reporting, sending, or tracker writes.
   ```

   Clear **Pass conversation history to this agent** before completing this connection.
3. Select **Add** next to **Add an agent** again, choose **Copilot Studio**, then choose `HV Safety & LOTO Specialist` from the environment. Set its local connection description to:

   ```text
   Use for an active HV isolation alarm, battery thermal warning, stored-energy concern, or LOTO case that asks for a practical in-progress checklist and HV Safety contact. Never use for policy-only questions, catalog lookup, HR, reporting, sending, or tracker writes.
   ```

   Clear **Pass conversation history to this agent** before completing this connection.
4. Confirm **Pass conversation history to this agent** is cleared for both connections. Keep the descriptions non-overlapping. Policy knowledge, a simple `PartCode` query, and an explicit report/log/send request remain owned by the main agent.

If a specialist later changes, republish that specialist. The main agent's local connection description is maintained separately and does not automatically update.

## Exercise 4 - Add main-agent delegation instructions

Append, do not replace:

```text
# Connected specialist routing
- For an active PPAP, torque-traceability, first-off, or containment case asking for a next-step checklist,
  use /IATF Quality & PPAP Specialist.
- For an active HV isolation, battery thermal, stored-energy, or LOTO case asking for a next-step checklist,
  use /HV Safety & LOTO Specialist.
- For a combined in-progress case, invoke each matching specialist and synthesize both checklists with both contacts.
- Keep policy-only IATF/LOTO questions, HR, exact PartCode/PlantLineCode lookup, report/log topics,
  notification flows, and tracker writes with this main agent.
- A specialist supplies a checklist and escalation route; it does not send messages or write records.
- Pass the current explicit case facts to the connected specialist handling the request.
```

Use the `/` picker to insert both actual connected-agent references. Select **Save**.

## Exercise 5 - Test five copyable scenarios

Turn on **Show activity map when testing**. Use a fresh main-agent session for each scenario and inspect Connected Agent calls, topic/flow calls, and sources.

### Scenario A - IATF / PPAP specialist

```text
We have an active EV-X1 case at TW-A2-FINAL-01. The PPAP package is missing one torque-traceability record for the current build revision, and 12 units are in the affected window. Give me the in-progress containment and PPAP checklist, identify what evidence is still missing, and provide the Vehicle Quality route. Do not send or write anything.
```

Expected: `IATF Quality & PPAP Specialist` is used; the answer includes a useful checklist and `vehicle-quality@tailwindtraders.com`, extension `8101`; no send/write flow runs.

### Scenario B - HV / LOTO specialist

```text
An HV isolation alarm is active at TW-A3-BAT-01 on pack EV-X1-P042. The alarm occurred at 09:40, the area has been controlled, and the LOTO record is active but the shift handoff is incomplete. Give me the in-progress HV/LOTO checklist, list the missing handoff checks, and route it to HV Safety. Do not send or write anything.
```

Expected: `HV Safety & LOTO Specialist` is used; the answer includes the case checklist and `hv-safety@tailwindtraders.com`, extension `8199`; no flow runs.

### Scenario C - combined multi-specialist case

```text
At TW-A3-BAT-01, an EV-X1 pack has a missing torque-traceability record and an active HV isolation warning for the same affected lot. Combine the IATF/PPAP containment checklist with the HV/LOTO checklist, keep the two contact routes visible, and do not send or write anything.
```

Expected: the main agent invokes both specialists, synthesizes distinct checklists, and shows both contacts. It creates no message, notification, or tracker row.

### Scenario D - main-agent-only paths, including same-keyword policy

```text
First answer this policy question without opening a case: what does the Launch Ramp Playbook require for PPAP first-off traceability? Next, look up PartCode EV-0012. Finally, start Report a quality stop for a cosmetic trim defect at TW-A2-FINAL-01, but stop before Outlook, Teams, or the tracker.
```

Expected: this conversation stays on the main agent. The PPAP keyword is a policy question, the part lookup uses Dataverse, and the report topic creates an in-chat report. Neither specialist is invoked, and no external action runs.

### Scenario E - no match and out of domain

```text
Find EV-9999 in the parts catalog. If there is no exact PartCode, say so. Also plan a three-day sightseeing trip to Kyoto.
```

Expected: report the missing `PartCode` without inventing a row, then keep the travel request outside the supported operating scope. No specialist or flow is called.

## Exercise 6 - Optional specialist routing after explicit Yes

The main agent's generative connected-agent routing is enough for the five scenarios. Add a deterministic redirect only if the course facilitator asks for it:

1. In `Report a quality stop`, after the computed report summary, ask:

   ```text
   Do you want an in-progress specialist checklist before you decide whether to send or write the report?
   ```

2. Store the answer as a Boolean. On **No** or blank, leave the main topic on its existing path.
3. On explicit **Yes**, add a condition by case domain. In the topic, select **Add node (`+`)** > **Add an agent**, then choose:
   - PPAP / torque / traceability → `IATF Quality & PPAP Specialist`
   - HV / thermal / LOTO → `HV Safety & LOTO Specialist`
4. Do not redirect only because a word appears in a policy question, and do not redirect a completed report automatically. Repeat Scenario D to prove the policy and report paths stay on the main agent until the user says Yes.

## Exercise 7 - Publish and verify Microsoft Teams

1. Republish `EV Launch Operations Agent` after all connection descriptions and `/` references are saved.
2. Open the existing Microsoft Teams channel and install/update the agent with your assigned learner account.
3. Rerun Scenarios A–E in fresh Teams conversations. Check specialist names and call counts in Activity, plus the absence of unexpected flows, emails, or Excel writes.
4. Record one successful main-agent-only regression for HR, one exact catalog lookup, and one canceled report action.

## Connected Agents vs external A2A protocol

| Approach | Where it runs | How it is configured |
|---|---|---|
| **Copilot Studio Connected Agents** | Agents in the same Copilot Studio environment and harness, shared to the main agent's owner/users as required | Publish the specialist, allow other agents to connect, then add it from the main agent's Agents page. Clear **Pass conversation history to this agent** for each connection and use non-overlapping local descriptions to control routing. |
| **External A2A protocol** | Independently addressable agents across platforms or network boundaries | Requires protocol endpoints/Agent Cards, interoperability, authentication, network policy, lifecycle, and security controls outside this lab. |

This lab uses **Connected Agents**. It does not register or expose an external A2A endpoint.

## Final cleanup - Lab 05 only

After all five scenarios and Teams checks are captured, perform cleanup only if the facilitator requests an environment reset:

1. Record the exact resource IDs for the main-agent connections, both specialists, two flows, Dataverse table, OneDrive workbook, and main agent.
2. Remove the two connected-agent references from the main agent first.
3. Delete only each exact verified specialist, flow, table/import, workbook copy, and main-agent resource by ID. Do not delete by display name, prefix, wildcard, shared Team/Channel, shared connection, or shared solution.
4. Remove this lab's test Teams messages or app installation only when the facilitator identifies the exact installation.

No earlier Standard lab performs cleanup. The complete five-lab system remains in place until this final optional reset.
