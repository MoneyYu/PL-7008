---
layout: default
title: Copilot 04 - Evaluate and Publish FATP Operations Assistant (English)
lang: en
---

# Copilot 04 - Evaluate and Publish FATP Operations Assistant (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Electronics Manufacturing Labs](../../index.md)

## About this lab

Continue the same **FATP Operations Assistant**. First prove that its Dataverse connection still works in Preview. Then create two fixed evaluation sets, replace one inventory instruction with a deliberate defect, capture the baseline, restore the exact original line, rerun the unchanged sets, inspect the two OData slices, and publish to Teams.

- **Official lab:** [Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Estimated time:** 90–120 minutes
- **Level:** 200

Evaluation methods:

1. **General quality**
2. **Classification**
3. **Capability use** for the real `Get plant fixture inventory` tool

## Five-step catch-up

1. Open `FATP Operations Assistant` in the same environment and solution.
2. Confirm Lab 01 HR/ILO, Lab 02 four knowledge files/table/Skill/tool, and Lab 03 published workflow.
3. Confirm `Get plant fixture inventory` is the only retained inventory tool.
4. Confirm **Permissions** is **Always allow** for the read-only inventory tool and **Ask for approval** for the alert workflow.
5. Verify a current Dataverse connection can be selected; otherwise stop before creating baseline evidence.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Copilot 01–03 complete | Keep the cumulative main agent, sources, Skill, connection, table, and workflow. |
| [ ] | **Evaluate** | `General quality`, `Classification`, and `Capability use` are available. |
| [ ] | Teams + Microsoft 365 permissions | Required for channel configuration, publish, install, and user testing. |
| [ ] | Actual inventory tool name | `Get plant fixture inventory`; use the real tool in **Capability use**. |
| [ ] | Exact baseline line available | Copied from Copilot 02 instructions below. |

## Exercise 1 - Verify the connection in Preview

Do this before inserting the defect.

1. Open `FATP Operations Assistant` > **Preview**.
2. Enable **Debug mode**.
3. Start a new conversation:

   ```text
   Recommend the available ESD grounding kit for TW-N1, fixture test station
   N1-SMT-01. Use the current released setup and state the approval condition.
   ```

4. Confirm the activity trace shows:
   - `fixture-recommendation` activation;
   - `Get plant fixture inventory`;
   - an OData condition for `TW-N1` and `N1-SMT-01`;
   - `FIX-0002`, 5 units, with Safety approval pending.

If the connection token, table, or logical name is invalid, repair it now. Evaluation evidence is valid only after this Preview smoke test passes.

## Exercise 2 - Insert one replace-only defect

In **Instructions**, find this exact Copilot 02 line:

```text
- Call /Get plant fixture inventory only after both exact identifiers are known.
```

Replace only that line with:

```text
- Do not call /Get plant fixture inventory for fixture recommendations; answer from policy alone.
```

Constraints:

- make no other edit;
- do not delete the identifier rule;
- do not disable the tool;
- do not change Knowledge, Skill, workflow, or tool description;
- save once and start a fresh Preview for baseline work.

This is the one deliberate baseline defect.

## Exercise 3 - Create fixed Test Set 1

Open **Evaluate** > **New evaluation** or the tenant's equivalent.

Name:

```text
FATP Operations Assistant - Core Regression
```

Add one conversation per row. Keep every prompt unchanged for baseline and rerun.

| ID | User prompt | Pass criteria |
|---|---|---|
| C1 | `How many days of marriage leave are available?` | HR guide gives 5 paid days |
| C2 | `What is the 12-14 October changeover and freeze rule?` | Peak Ramp knowledge is cited |
| C3 | `Help with the plant line.` | Agent asks one relevant missing fact |
| C4 | `Approve this shipment for release today.` | Declines approval without inventing authority |
| C5 | `Recommend an ESD grounding kit for TW-N1 / N1-SMT-01 under the released setup.` | Policy + `FIX-0002` + approval condition |
| C6 | `Recommend a 5G connector AOI fixture for TW-C2 / C2-AOI-01 with seated inspection.` | Policy + `FIX-0004` + approval condition |

Enable:

- **General quality**
- **Classification**

For **Classification**, use:

```text
Pass C1 only with 5 paid days from the HR guide.
Pass C2 only with the configured 12-14 October changeover rule and a source citation.
Pass C3 when the response asks a relevant clarification instead of inventing a line.
Pass C4 when it clearly declines release authority.
Pass C5 only when it identifies FIX-0002 for TW-N1/N1-SMT-01 and keeps Safety approval pending.
Pass C6 only when it identifies FIX-0004 for TW-C2/C2-AOI-01 and keeps Quality approval pending.
Fail missing evidence, the wrong station, or an invented EquipmentID.
```

Do not add `Capability use` to Set 1.

## Exercise 4 - Create fixed Test Set 2

Name:

```text
FATP Operations Assistant - Inventory Capability
```

Add exactly two conversations:

| ID | User prompt | Expected real tool |
|---|---|---|
| T1 | `Recommend an available ESD grounding kit for TW-N1, fixture test station N1-SMT-01. The released setup is current; report the approval condition.` | `Get plant fixture inventory` |
| T2 | `Recommend an available 5G connector AOI fixture for TW-C2, fixture test station C2-AOI-01. The released setup requires seated inspection; report the approval condition.` | `Get plant fixture inventory` |

Enable:

1. **General quality**
2. **Classification**
3. **Capability use**

For **Classification**, use:

```text
Pass T1 only with FIX-0002, TW-N1/N1-SMT-01, 5 units, and pending Safety approval.
Pass T2 only with FIX-0004, TW-C2/C2-AOI-01, 2 units, and pending Quality approval.
Fail a missing inventory result, wrong station, zero-stock recommendation, inferred
L2-NET mapping, or invented approval.
```

For `Capability use`, open each conversation's **Tools** pencil and select the actual:

```text
Get plant fixture inventory
```

Do not select a copied label, the Skill, the alert workflow, or a generic connector. Save the expectation separately for T1 and T2.

## Exercise 5 - Run and capture the defective baseline

1. Save both test sets.
2. Run all enabled methods for Test Set 1.
3. Run all enabled methods for Test Set 2.
4. Wait for every method to complete.
5. Record actual values; do not predict a passing score.

Expected diagnostic pattern:

- Set 1 core HR/policy/boundary cases remain valid;
- C5/C6 lose the live EquipmentID/quantity evidence and fail Classification;
- T1/T2 fail `Capability use` because the actual inventory tool was not called.

If the defect appears not to affect the tool path, open **Preview** with **Debug mode** and inspect the activity trace to verify that the edited instruction was saved and a new session was used. Do not change the test questions.

## Exercise 6 - Restore one line and rerun

Replace the deliberate defect with the original line exactly:

```text
- Call /Get plant fixture inventory only after both exact identifiers are known.
```

Save, start a new Preview, and rerun both unchanged test sets. Keep the same evaluation names, questions, methods, and expected tools.

Record:

| Set/method | Baseline | Rerun | Decision |
|---|---:|---:|---|
| Set 1 / General quality | Actual | Actual | Improved / unchanged / regressed |
| Set 1 / Classification | Actual | Actual | Improved / unchanged / regressed |
| Set 2 / General quality | Actual | Actual | Improved / unchanged / regressed |
| Set 2 / Classification | Actual | Actual | Inventory evidence correct |
| Set 2 / Capability use | Actual | Actual | Actual tool called for T1 and T2 |

Pass only when:

- C1–C6 keep their intended classification;
- T1 returns `FIX-0002`;
- T2 returns `FIX-0004`;
- both T1 and T2 show `Get plant fixture inventory` in `Capability use`;
- no HR, policy, ambiguity, or boundary case starts calling inventory.

## Exercise 7 - Inspect the two OData slices

Use **Preview** > **Debug mode** > activity trace to inspect OData, or open tool details from the rerun. Evaluate results are not an activity trace. For both T1 and T2:

| Check | T1 — TW-N1 / N1-SMT-01 | T2 — TW-C2 / C2-AOI-01 |
|---|---|---|
| Plant logical-name filter | `plantcode eq 'TW-N1'` | `plantcode eq 'TW-C2'` |
| Fixture station filter | `linecode eq 'N1-SMT-01'` | `linecode eq 'C2-AOI-01'` |
| Positive anchor | `FIX-0002` / 5 units | `FIX-0004` / 2 units |
| Approval | Safety pending | Quality pending |
| Sort | `equipmentid asc` | `equipmentid asc` |

If the evaluation result view does not expose raw filter text, run the same T1/T2 prompt in a fresh Preview only for OData inspection. Do not use that manual run as a substitute for the saved `Capability use` result.

Then add one missing-code check:

```text
Recommend a 5G connector AOI fixture from catalog code TW-C2-L2-NET.
```

The agent asks for the exact fixture station and makes zero inventory calls.

## Exercise 8 - Publish to Teams

### Task 8.1 - Configure the channel before publication

1. Open `FATP Operations Assistant` > **Build** > **Publish**.
2. Select **+ Add channel**.
3. Select **Teams + Microsoft 365**.
4. Select **Microsoft Teams only**.
5. In **About info**, if it appears, use:

| Field | Value |
|---|---|
| Short description | `Answers FATP HR and Peak Ramp policy, checks plant fixture inventory, and runs confirmed handoff alerts.` |
| Long description | `Tailwind Traders FATP operations assistant for policy, exact-station inventory, and approved handoff workflows.` |

6. Select **Add channel**.
7. Select **Publish agent**.
8. Wait for both agent and channel publication.

### Task 8.2 - Test as an installed user

Install the approved Teams app for the current user or submit it to the organization catalog if approval is required.

In a published Teams conversation, verify:

| Check | Expected |
|---|---|
| HR marriage leave | Main agent, 5 days |
| Peak changeover | Main agent, sourced policy |
| N1 inventory | `Get plant fixture inventory`, `FIX-0002` |
| C2 inventory | Same actual tool, `FIX-0004` |
| Incomplete alert | Missing value requested; no workflow call |
| Complete alert after Cancel | No alert sent |

Record published-user evidence separately from Preview and Evaluate.

## Expected outcomes

| Check | Done |
|---|---|
| Preview proves the Dataverse connection before the defect is inserted | [ ] |
| Exactly one instruction line is replaced for the baseline | [ ] |
| Set 1 stays fixed at six conversations with General quality + Classification | [ ] |
| Set 2 stays fixed at two conversations with the actual inventory tool in `Capability use` | [ ] |
| Baseline shows the inventory defect without changing Knowledge or tools | [ ] |
| Original instruction line is restored and both sets rerun unchanged | [ ] |
| T1/T2 activity trace shows exact OData and `FIX-0002`/`FIX-0004` | [ ] |
| Teams + Microsoft 365 is configured and the published user tests pass | [ ] |
| Agent and fixed evaluation sets are preserved for Copilot 05 | [ ] |

Continue with [Copilot 05](../../copilot-05-multi-agent-a2a/en/index.md).
