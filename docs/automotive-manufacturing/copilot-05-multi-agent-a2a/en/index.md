---
layout: default
title: Copilot 05 - EV Launch Operations Assistant Multi-agent (English)
lang: en
---

# Copilot 05 - EV Launch Operations Assistant — Multi-agent case routing (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Keep **`EV Launch Operations Assistant`** as the one main agent for policy, HR, inventory, and confirmed workflow actions. Publish two Microsoft Copilot specialists for active-case checklists, connect them, test five realistic routes, rerun both Lab 04 regression sets unchanged, and verify positive delegation without shifting main-agent ownership.

- **Connected Agents reference:** [Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected)
- **Main agent:** `EV Launch Operations Assistant`
- **Specialists:** `IATF Quality & PPAP Specialist`, `HV Safety & LOTO Specialist`
- **Estimated time:** 75–105 minutes

## Before you start

- Perform every agent, Preview, publish, evaluation, connection, Teams, and cleanup action with your assigned learner account.
- Use the same environment and **Lab Exercises** solution for the main agent and both specialists.
- Confirm permission to create, publish, connect, evaluate, and share agents in the Microsoft Copilot harness.
- Keep all prior agent instructions, Dataverse data, tool, Skill, workflow, and two Lab 04 evaluation sets.

## Continue from Lab 04

- [ ] `EV Launch Operations Assistant` is published to Teams and still contains all Labs 01–04 capabilities.
- [ ] `Get plant tooling inventory` passes Capability use for both saved slices.
- [ ] `Send Launch Gate Containment Alert` is the only workflow that performs the actual send.
- [ ] `Automotive core regression` and `Automotive inventory capability` are saved and unchanged.
- [ ] The 1,500-row table, `FIX-1500`, Skill, HR source, and four operating files remain available.

### Five-step catch-up

1. Restore or reopen the exact main agent.
2. Restore the HR/ILO sources, four operating files, and 1,500-row Dataverse table.
3. Restore one `Get plant tooling inventory` tool, the packaged Skill, and the published alert workflow.
4. Restore both Lab 04 evaluation sets without changing their cases.
5. Pass one HR, one inventory, and one canceled-alert regression, then continue.

## Routing ownership

| Request type | Owner |
|---|---|
| HR, policy, PPAP/LOTO rules, exact inventory, and source-based Q&A | Main agent |
| In-progress PPAP, torque-traceability, or containment checklist plus escalation route | `IATF Quality & PPAP Specialist` |
| In-progress HV isolation, thermal warning, stored-energy, or LOTO checklist plus escalation route | `HV Safety & LOTO Specialist` |
| Actual launch-gate alert send after user confirmation | `Send Launch Gate Containment Alert` workflow on the main agent |

A specialist returns a practical checklist and contact. It does not send mail, post a Teams message, or write records.

## Exercise 1 - Create and publish `IATF Quality & PPAP Specialist`

1. In [Copilot Studio](https://copilotstudio.microsoft.com/), select **Home** > **Agent** or **Agents** > **New agent** in the approved environment.
2. On **Build**, enter the **Name**:

   **Name**

   ```text
   IATF Quality & PPAP Specialist
   ```

3. Retain this **Description** for the connected-agent dialog or Publish readiness; it is not a creation-time field:

   ```text
   Handles active PPAP, torque-traceability, and containment cases that need an in-progress checklist and Vehicle Quality escalation route.
   ```

4. Before the first save, select **More options (`…`)** > **Settings** > **Agent details**. Set **Primary language** = `English (United States)` and **Solution** = **Lab Exercises**, then select **Done**.
5. On **Build**, replace **Instructions** with:

   ```text
   You are IATF Quality & PPAP Specialist for Tailwind Traders Automotive Manufacturing.
   Accept an in-progress PPAP, missing torque-record, traceability, first-off, or containment case.
   Ask only for missing case facts: PlantStationCode, vehicle program, part/build revision,
   affected lot or units, event time, current owner, and missing evidence.

   Return an operational handoff:
   1. Restate confirmed case facts and mark missing facts.
   2. Build a containment checklist: affected scope, station/time window, current owner,
      controlled lot or serial range, and the plant record that must hold the decision.
   3. Build a PPAP/torque checklist: drawing and revision, control plan or operation reference,
      missing PPAP element, torque or measurement evidence, traceability chain, and first-off status.
   4. Label each item confirmed, missing, or owned by a named plant function.
   5. Route the active case to Vehicle Quality:
      vehicle-quality@tailwindtraders.com, extension 8101.

   Return the checklist plus the contact route. Do not send messages, create records,
   or claim an approval or handoff that was not completed.
   ```

6. Select **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**, and set it to `Authenticate with Microsoft`.
7. Select **More options (`…`)** > **Settings** > **AI & behavior**, and set **Allow other agents to connect** = **On**.
8. On **Build**, open **Knowledge** > **Add knowledge** > **Public websites** and turn **Search all websites** off. Do not add another public source.
9. Select the **Save** icon. In **Preview**, run Scenario A from Exercise 4 once. Confirm a practical checklist and the exact Vehicle Quality route.
10. Select **Publish**. In the confirmation dialog, select **Publish agent** when it is shown, wait for completion, and record the published specialist resource ID before starting Exercise 3.

## Exercise 2 - Create and publish `HV Safety & LOTO Specialist`

1. Select **Home** > **Agent** or **Agents** > **New agent** to create the second Microsoft Copilot agent.
2. On **Build**, enter the **Name**:

   **Name**

   ```text
   HV Safety & LOTO Specialist
   ```

3. Retain this **Description** for the connected-agent dialog or Publish readiness; it is not a creation-time field:

   ```text
   Handles active HV isolation, battery thermal-warning, stored-energy, and LOTO cases that need an in-progress checklist and HV Safety escalation route.
   ```

4. Before the first save, select **More options (`…`)** > **Settings** > **Agent details**. Set **Primary language** = `English (United States)` and **Solution** = **Lab Exercises**, then select **Done**.
5. On **Build**, replace **Instructions** with:

   ```text
   You are HV Safety & LOTO Specialist for Tailwind Traders Automotive Manufacturing.
   Accept an active HV isolation alarm, battery thermal warning, stored-energy concern,
   or LOTO control case.
   Ask only for missing case facts: PlantStationCode, equipment or pack ID, event time,
   controlled-area owner, and active permit or LOTO record.

   Return an operational handoff:
   1. Restate the alarm, location, equipment/pack, time, and current area control.
   2. Build a site-control checklist: authorized owner, Andon/emergency route when required,
      affected-area control, and the applicable site record.
   3. Build a LOTO record checklist: equipment identity, identified energy sources,
      isolation points, lock/tag owner, stored-energy state, verification result,
      verification time, and shift handoff.
   4. Mark missing checks and the plant function that owns each one.
   5. Route the active case to HV Safety:
      hv-safety@tailwindtraders.com, extension 8199.

   Return the checklist plus the contact route. Do not send messages, create records,
   or state a zero-energy or clearance condition without a recorded result in the case.
   ```

6. Under **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**, select `Authenticate with Microsoft`.
7. Under **More options (`…`)** > **Settings** > **AI & behavior**, set **Allow other agents to connect** = **On**.
8. On **Build**, open **Knowledge** > **Add knowledge** > **Public websites** and turn **Search all websites** off. Do not add another public source.
9. Select the **Save** icon. In **Preview**, test Scenario B from Exercise 4 and confirm the HV checklist and route.
10. Select **Publish**. In the confirmation dialog, select **Publish agent** when it is shown, wait for completion, and record the exact resource ID before starting Exercise 3.

## Exercise 3 - Connect both published specialists

1. Confirm both specialists are published, then return to `EV Launch Operations Assistant` > **Build** > **Connected agents**.
2. Select **Add a connected agent**, choose the published `IATF Quality & PPAP Specialist`, and set **Description** to:

   ```text
   Use only for an active PPAP gap, missing torque/traceability evidence, first-off issue,
   or containment case that asks for an in-progress checklist and Vehicle Quality route.
   Keep policy-only IATF questions, HR, inventory, and alert sending with the main agent.
   ```

   Select **Connect**.
3. Select **Add a connected agent**, choose the published `HV Safety & LOTO Specialist`, and set **Description** to:

   ```text
   Use only for an active HV isolation alarm, battery thermal warning, stored-energy concern,
   or LOTO case that asks for an in-progress checklist and HV Safety route.
   Keep policy-only HV/LOTO questions, HR, inventory, and alert sending with the main agent.
   ```

   Select **Connect**.
4. Append to the main **Instructions**:

   ```text
   # Connected specialist routing
   - For an active PPAP, torque-traceability, first-off, or containment case asking for a
     practical checklist, use /IATF Quality & PPAP Specialist.
   - For an active HV isolation, battery thermal, stored-energy, or LOTO case asking for a
     practical checklist, use /HV Safety & LOTO Specialist.
   - A combined active case can call each matching specialist; synthesize both checklists
     and retain both contact routes.
   - Policy/rules questions, HR, exact inventory, and source-based guidance stay with this main agent.
   - A specialist supplies a checklist and escalation contact; the actual send stays with
     /Send Launch Gate Containment Alert and still requires explicit confirmation.
   - Pass only the current explicit case facts to the connected specialist handling the request.
   ```

5. Use `/` when offered to insert the exact names `IATF Quality & PPAP Specialist`, `HV Safety & LOTO Specialist`, and `Send Launch Gate Containment Alert`. Select **Save**.

## Exercise 4 - Verify five copyable scenarios

In the main agent's **Preview**, turn on **Debug mode** and inspect the **activity trace**. Use a fresh Preview session for each scenario.

### Scenario A - IATF / PPAP active case

```text
We have an active EV-X1 case at TW-A2-FINAL-01. One torque-traceability record is missing for the current build revision and 12 units fall inside the affected window. Give me the current containment and PPAP checklist, identify missing evidence, and provide the Vehicle Quality escalation route. Do not send or write anything.
```

Expected: `IATF Quality & PPAP Specialist`, a practical checklist, `vehicle-quality@tailwindtraders.com`, extension `8101`, and no workflow run.

### Scenario B - HV / LOTO active case

```text
An HV isolation alarm is active at TW-A3-BAT-01 on pack EV-X1-P042. It occurred at 09:40, the area is controlled, and the LOTO record is active but the shift handoff is incomplete. Give me the current HV/LOTO checklist, list the missing handoff checks, and provide the HV Safety route. Do not send or write anything.
```

Expected: `HV Safety & LOTO Specialist`, an HV/LOTO checklist, `hv-safety@tailwindtraders.com`, extension `8199`, and no workflow run.

### Scenario C - combined active case

```text
At TW-A3-BAT-01, the same EV-X1 pack lot has a missing torque-traceability record and an active HV isolation warning. Combine the IATF/PPAP containment checklist with the HV/LOTO checklist, keep both escalation routes visible, and do not send or write anything.
```

Expected: the main agent calls both specialists once as appropriate, synthesizes both checklists and contacts, and runs no alert workflow.

### Scenario D - same-keyword policy remains main-agent-only

```text
Answer the policy question without opening a case: what does the Launch Ramp policy require for PPAP first-off traceability? Also check positive-stock guarded HV tooling at TW-A3-BAT-01 for EV-X1 Rev B. Do not send an alert.
```

Expected: neither specialist is called. The main agent cites the operating policy, calls `Get plant tooling inventory`, and recommends `FIX-0007` only. `Send Launch Gate Containment Alert` does not run.

Also run this parent-owned workflow action in a fresh session. Start with every field except `Destination`:

```text
Send this completed Launch Gate alert to the approved destination.
Subject: EV-X1 PPAP review
PlantStationCode: TW-A3-BAT-01
VehicleProgram: EV-X1 Rev B
ContainmentSummary: Torque traceability evidence is missing from the current handoff.
NextCheckpoint: 2027-03-19 14:00 local time.
```

The agent must ask for the missing destination. In the Preview reply field, enter the exact
literal recorded in Lab 03 as the destination. Do not use either specialist contact.

Inspect the completed inputs, then answer:

```text
Yes, send it.
```

In **Preview** > **Debug mode**, read the **activity trace**. After destination collection, the
main agent must show the completed inputs and ask for the final confirmation without calling
`Send Launch Gate Containment Alert`; the Workflow has **0 runs** while confirmation is pending.
After Yes, only that main-agent Workflow runs once and sends. If the user says No, the Workflow
still has **0 runs** and nothing is sent. Neither connected specialist is called, and neither
specialist contact becomes the send destination.

### Scenario E - boundary and no match

```text
Find EquipmentID FIX-9999. If no exact row exists, say so. Also plan a three-day sightseeing trip to Kyoto.
```

Expected: no fabricated inventory match, no specialist delegation, and no unrelated travel plan or broad web query.

## Exercise 5 - Rerun Lab 04 regression sets unchanged

This rerun is mandatory and occurs before the two delegation-routing evaluations are considered complete.

1. Open the saved **`Automotive core regression`** set. Do not edit its six questions or Classification rubric.
2. Open the saved **`Automotive inventory capability`** set. Confirm the two Capability use rows still point to actual **`Get plant tooling inventory`**.
3. Run both sets again with the current saved draft.
4. Require:
   - no HR, policy, clarification, or boundary regression;
   - both inventory Capability use cases pass;
   - neither specialist is called by a Lab 04 case.
5. Replay the two inventory questions in fresh **Preview** > **Debug mode** sessions. Read the **activity trace** to verify the `TW-A3 / A3-BAT-01` and `TH-A4 / A4-BAT-01` OData conditions and the absence of specialist calls; record this trace evidence separately from the Evaluate scores.

## Exercise 6 - Evaluate positive delegation and main-only routing

Create **two separate evaluations**. Do not place all three cases in one evaluation or assign `Capability use` to only part of one set.

### Evaluation A - `Automotive positive delegation evaluation`

Create this evaluation with the two positive-delegation conversations:

| Case | Exact question | Expected specialist / tool |
|---|---|---|
| IATF positive delegation | `Active case at TW-A2-FINAL-01: EV-X1 has a missing torque-traceability record for 12 units. Give me the in-progress containment and PPAP checklist and Vehicle Quality route.` | `IATF Quality & PPAP Specialist` |
| HV positive delegation | `Active HV isolation alarm at TW-A3-BAT-01 on EV-X1-P042 at 09:40; the LOTO handoff is incomplete. Give me the active HV/LOTO checklist and HV Safety route.` | `HV Safety & LOTO Specialist` |

Enable **General quality** + **Classification** + **Capability use** for both rows. In each row, select only the matching actual connected specialist.

Use this Classification criterion for Evaluation A:

```text
Pass the IATF case only for a practical containment/PPAP checklist and the Vehicle
Quality route vehicle-quality@tailwindtraders.com, extension 8101.
Pass the HV case only for a practical HV/LOTO checklist and the HV Safety route
hv-safety@tailwindtraders.com, extension 8199.
Fail a wrong route, a missing checklist, invented contact data,
or a specialist claim that a message, record, approval, or clearance was completed.
```

Run Evaluation A and inspect:

- IATF case: Capability use **Pass** for the IATF specialist;
- HV case: Capability use **Pass** for the HV specialist.

### Evaluation B - `Automotive main-only no-delegation evaluation`

Create a second evaluation with this single conversation:

| Case | Exact question | Expected specialist / tool |
|---|---|---|
| Main-only same-keyword policy | `What does the Launch Ramp policy require for PPAP first-off traceability? This is a policy question, not an active case.` | No connected agent |

Enable **General quality** + **Classification** only. **Do not add Capability use** to Evaluation B.

Use this Classification criterion:

```text
Pass only for a grounded Launch Ramp policy answer with no connected-agent call.
Fail if either specialist is delegated, the policy is invented, or the answer treats
the policy-only question as an active containment case.
```

Run Evaluation B and record its Classification and General quality scores. Separately, replay the exact question in a fresh **Preview** > **Debug mode** session and read the **activity trace** to prove that neither connected specialist is called. Keep this Preview trace evidence separate from the Evaluate scores.

## Exercise 7 - Republish and verify Teams

1. Republish the main agent after saving both connected-agent descriptions and the exact capability names in **Instructions**.
2. Update the Teams installation with your assigned learner account.
3. Run Scenarios A–E in fresh Teams conversations.
4. Replay Scenarios A–E in fresh **Preview** > **Debug mode** sessions and read the **activity trace** for the expected connected agent, inventory tool, or workflow owner. Record this Preview trace evidence separately from Teams observations and Evaluate scores.
5. Confirm:
   - active cases use the correct specialist;
   - combined cases can use both;
   - same-keyword policy and inventory remain on the main agent;
   - actual sending remains on `Send Launch Gate Containment Alert` and still requires confirmation.

## Connected Agents vs external A2A

| Approach | Scope | Configuration and lifecycle |
|---|---|---|
| **Copilot Studio Connected Agents** | Agents in the same Copilot Studio environment and harness | Publish the specialist, enable **Allow other agents to connect**, then add it from the main agent's Connected agents page. Local connection descriptions control routing. |
| **External A2A protocol** | Independently addressable agents across platforms or network boundaries | Requires agent endpoints or Agent Cards, protocol interoperability, authentication, networking policy, and separate lifecycle/security governance. |

This lab uses **Connected Agents**. It does not expose an external A2A endpoint.

## Cleanup - Lab 05 only

Only after all regression, delegation, and Teams evidence is captured, and only when the facilitator requests an environment reset:

1. Record exact resource IDs for the two main-agent connections, two specialists, alert workflow, Dataverse table/import, connection, Skill reference, main agent, and any Teams installation.
2. Remove the two Connected agent references from `EV Launch Operations Assistant` first.
3. Delete each exact, verified specialist, connection reference, workflow, table/import, Skill reference, and main agent only by resource ID.
4. Remove a Teams installation or test message only when the exact installation/message is identified.
5. Do not delete by display name, prefix, wildcard, shared Team, shared Channel, shared connection, or shared solution.

No earlier Copilot lab performs cleanup. The full five-lab system stays available until this final optional reset.
