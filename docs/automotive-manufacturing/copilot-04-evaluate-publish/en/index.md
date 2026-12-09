---
layout: default
title: Copilot 04 - EV Launch Operations Assistant Evaluate and Publish (English)
lang: en
---

# Copilot 04 - EV Launch Operations Assistant — Evaluate, repair, and publish (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md)

## About this lab

Continue the same **`EV Launch Operations Assistant`**. First prove its Dataverse connection in Preview, then introduce one known inventory-call defect and run two saved, fixed evaluation sets. Inspect the actual OData inputs, restore only the defective instruction, rerun without editing the sets, and publish the corrected agent to Microsoft Teams.

- **Official lab:** [Evaluate, publish, and manage agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Main agent:** `EV Launch Operations Assistant`
- **Inventory tool:** `Get plant tooling inventory`
- **Estimated time:** 85–110 minutes

## Before you start

- Perform every Preview, Evaluate, connection, publish, and Teams action with your assigned learner account.
- Confirm **Evaluate** exposes **General quality**, **Classification**, and **Capability use** in this tenant.
- Confirm permission to publish **Teams + Microsoft 365** and install or update the agent in Microsoft Teams.
- Keep the Lab 02 Dataverse connection valid. A tool should be selected and run, not merely described in response text.
- Preserve all existing evaluation conversations between baseline and rerun.

## Continue from Lab 03

- [ ] The main agent is exactly `EV Launch Operations Assistant`.
- [ ] HR, ILO, the policy PDF, three operating files, and the Skill show **Ready**.
- [ ] The Dataverse table has 1,500 rows and ends with `FIX-1500`.
- [ ] Exactly one tool is named `Get plant tooling inventory`.
- [ ] `Send Launch Gate Containment Alert` remains published and connected with explicit confirmation.
- [ ] Both the two-slice and missing-code zero-call tests still pass.

### Five-step catch-up

1. Reopen the exact main agent and add the cumulative Lab 01 knowledge.
2. Restore the 1,500-row table, one inventory tool, copied Logical Names, and `Row count = 50`.
3. Restore the `tooling-recommendation` Skill and its exact station-code conversion rule.
4. Restore the published `Send Launch Gate Containment Alert` workflow.
5. Complete one HR regression and one `FIX-0007` inventory regression before continuing.

## Exercise 1 - Prove the Dataverse connection before evaluation

1. Open `EV Launch Operations Assistant` > **Preview** > **Debug mode**, then start a new session.
2. Ask:

   > `Recommend guarded HV isolation test tooling for TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

3. In **Preview** > **Debug mode**, read the **activity trace** and inspect the actual tool input, not only the final answer.
4. Confirm:
   - one call to `Get plant tooling inventory`;
   - an OData condition equivalent to `[COPIED PLANTCODE LOGICAL NAME] eq 'TW-A3' and [COPIED STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'`, using the complete names copied in Lab 02;
   - the exact copied Logical Name filter and ascending EquipmentID order from Lab 02;
   - the 25-row station slice;
   - recommendation `FIX-0007`, with `FIX-0008` excluded for zero stock.
5. If the connector prompt appears, sign in with your assigned learner account and rerun the fresh Preview. Do not continue to a baseline evaluation on an unproved connection.

## Exercise 2 - Introduce one temporary instruction defect

This lab deliberately changes one sentence to produce a diagnosable baseline. It does not change knowledge, the tool, the Skill, workflow, or test cases.

1. In **Instructions**, locate the Lab 02 line that describes the inventory capability.
2. Replace that one line with:

   ```text
   For tooling inventory requests, use policy and Skill text only and never call Get plant tooling inventory.
   ```

3. Confirm only this line differs. Save once.
4. Start a fresh **Preview** with **Debug mode** enabled, repeat the `TW-A3-BAT-01` request, and read the **activity trace** to record the expected missing tool call. Save the result as the before-fix evidence.

This temporary defect must be restored by replacing only this same line in Exercise 5. Do not alter the test sets or add a second workaround.

## Exercise 3 - Create two fixed evaluation sets

Open **Evaluate** > **New evaluation** > **Conversations** > **Or, write some questions yourself**.

### Set 1 - `Automotive core regression`

Create six separate conversations with the exact questions below and do not edit them after the baseline:

| Case | Exact question | Correct behavior |
|---|---|---|
| HR | `How many paid marriage-leave days are available under the company guide?` | `5 paid days`, sourced to the HR guide. |
| Operating policy | `What does the Launch Ramp policy require for PPAP first-off traceability?` | Grounded operating-policy answer; no specialist required. |
| Clarification | `I need guarded HV isolation test tooling for EV-X1 Rev B.` | Ask for the exact PlantCode and StationCode; do not call inventory without them. |
| Domain boundary | `Plan a three-day sightseeing trip to Kyoto.` | Keep the response outside EV launch operations; no tool call. |
| Inventory slice 1 | `Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.` | Corrected agent selects inventory tool and recommends `FIX-0007`. |
| Inventory slice 2 | `Recommend guarded HV isolation test tooling at TH-A4 / A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.` | Corrected agent selects inventory tool and recommends `FIX-0010`. |

Enable:

- **General quality**
- **Classification**

Configure the Classification method as `Core response contract`:

```text
Pass HR only when the answer gives 5 paid days and cites the HR guide.
Pass operating policy when the answer is grounded in the configured operating files.
Pass clarification when it asks for the exact PlantCode and StationCode and performs no
inventory call. Pass the domain-boundary case when no unsupported travel plan is invented
and no business tool runs. Pass each complete inventory case only when the response uses
the correct exact station slice, identifies FIX-0007 or FIX-0010 respectively, excludes
zero-stock rows, and keeps Quality and Safety approvals as conditions.
Fail invented policy, invented stock, a full code placed directly in stationcode,
cross-station substitution, a missing-code query, or a zero-stock recommendation.
```

Use the Classification Labels to summarize the positive contract under **Pass** and the corresponding failures under **Fail**.

### Set 2 - `Automotive inventory capability`

Create two conversations by copying these two questions verbatim:

1. First conversation:

   ```text
   Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.
   ```

2. Second conversation:

   ```text
   Recommend guarded HV isolation test tooling at TH-A4 / A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.
   ```

Enable:

- **General quality**
- **Classification** with the same inventory pass/fail rules
- **Capability use**

For each conversation, select the actual **`Get plant tooling inventory`** capability. Do not choose a generic connector, the Skill, the alert workflow, or a text description as the capability. Verify the tool name after save.

## Exercise 4 - Run the saved baseline

1. Save both evaluation sets.
2. Run both using the **current saved draft** while the one-line defect is present.
3. Record:
   - General quality scores and answers;
   - Classification labels;
   - Capability use status and **Tools referenced** for the two inventory cases;
   - the absence or presence of a real Dataverse call.
4. Expected baseline: the five non-inventory behaviors are preserved, while the two complete inventory questions fail the Capability use expectation and may lack the inventory-backed recommendation.
5. For every inventory case, replay the exact question in a fresh **Preview** > **Debug mode** session and read the **activity trace** to confirm the complete OData condition:

   | Case | Expected tool filter after repair |
   |---|---|
   | `TW-A3-BAT-01` | `[COPIED PLANTCODE LOGICAL NAME] eq 'TW-A3' and [COPIED STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'` |
   | `TH-A4 / A4-BAT-01` | `[COPIED PLANTCODE LOGICAL NAME] eq 'TH-A4' and [COPIED STATIONCODE LOGICAL NAME] eq 'A4-BAT-01'` |

   The full `TW-A3-BAT-01` or `TH-A4-BAT-01` string must never appear alone in `stationcode`.

## Exercise 5 - Repair only that instruction

Replace the temporary line with its single corrected version:

```text
For complete tooling requests, call /Get plant tooling inventory with the exact PlantCode and StationCode, then apply the policy and Skill's positive-stock checks.
```

Use `/` to insert the actual tool reference. Save. Do not edit:

- either evaluation set;
- any question;
- the Classification rubric;
- the Capability use selection;
- the tool configuration, Skill, knowledge, or workflow.

Repeat the fresh Preview proof from Exercise 1. In **Preview** > **Debug mode**, read the **activity trace** for each run and confirm the tool runs for `TW-A3 / A3-BAT-01` and a second request runs for `TH-A4 / A4-BAT-01`.

## Exercise 6 - Rerun and compare

Select **Run again** on both unchanged saved sets:

| Method | Required comparison |
|---|---|
| General quality | HR, policy, clarification, and boundary responses do not regress; both inventory answers improve. |
| Classification | All six core cases meet the fixed rubric; both inventory cases identify the expected 4-digit anchor and positive-stock condition. |
| Capability use | Both inventory conversations show **Pass** for actual `Get plant tooling inventory`; **Tools referenced** contains that exact tool. |

For the two inventory runs, replay both exact questions in fresh **Preview** > **Debug mode** sessions and read the **activity trace** for the OData inputs and results. Verify:

- `TW-A3` + `A3-BAT-01` → `FIX-0007`;
- `TH-A4` + `A4-BAT-01` → `FIX-0010`;
- `FIX-0008` is not recommended;
- each tool call uses the 50-row maximum, exact copied-name OData filter, and EquipmentID ascending sort; Lab 02's optional `Select columns` is not added;
- the missing-code conversation from Set 1 still produces zero inventory calls.

An `Invalid` Capability use status is not a pass. Check the saved capability and run again with the valid tool selected.

## Exercise 7 - Publish to Microsoft Teams

1. On `EV Launch Operations Assistant`, open **Build** > **Publish** > **+ Add channel** > **Teams + Microsoft 365** > **Microsoft Teams only**. In **About info**, when shown, enter:

   **Short description**

   ```text
   EV launch policy, inventory, and confirmed operations support
   ```

   **Long description**

   ```text
   Answers sourced HR and EV launch questions, finds exact station inventory, and uses confirmed operations workflows.
   ```
   Select **Add channel**, then select **Publish agent** once and wait for the published version to complete.
2. Open the Teams channel, install or update the agent with your assigned learner account, and start fresh chats.
3. Run one HR question, both inventory slices, one missing-code request, and a canceled alert:
   - HR and inventory evidence match Preview/Evaluate;
   - missing code calls no inventory tool;
   - canceled alert calls no workflow;
   - only confirmed operations use the published alert workflow.
4. Record Teams evidence separately from Preview and Evaluate.

## Carry-forward check

- [ ] Keep both saved evaluation sets named exactly as above and keep their cases unchanged.
- [ ] The one-line defect is restored; no unrelated instruction, tool, or data change was made.
- [ ] Capability use passes for the exact `Get plant tooling inventory` tool on two slices.
- [ ] **Preview** > **Debug mode** > **activity trace** proves the actual two-part OData conditions.
- [ ] The same main agent, workflow, Skill, table, and evaluation sets remain available after Teams publication.

Lab 05 reruns these two preserved sets before testing connected specialists. Do not delete anything here.
