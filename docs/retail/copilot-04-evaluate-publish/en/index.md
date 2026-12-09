---
layout: default
title: Copilot 04 - Evaluate and Publish the Retail Operations Assistant (English)
lang: en
---

# Copilot 04 - Evaluate and Publish the Retail Operations Assistant (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Keep the same **Retail Operations Assistant** from Labs 01-03. It now has:

- HR and Retail policy knowledge
- a 1,500-row Dataverse inventory tool
- the store-equipment Skill
- `Send Mega Sale Action Alert`

You first prove the Dataverse connection in Preview. Then you temporarily replace one inventory instruction with a single defect, create two saved test sets, run the baseline, restore only that instruction, rerun the unchanged sets, and publish the agent to Teams.

- **Track:** Microsoft Copilot harness, New experience
- **Official lab:** [Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Estimated time:** 90-120 minutes
- **Level:** 200

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | **Retail Operations Assistant** with all Lab 01-03 capabilities |
| [ ] | **Evaluate** with **General quality**, **Classification**, and **Capability use** |
| [ ] | The exact Dataverse tool `Get store equipment inventory` visible under **Tools** |
| [ ] | Permission to publish a Teams + Microsoft 365 channel |
| [ ] | A Teams test account for published-user validation |

---

## Catch-up if Labs 01-03 are not complete

Use no more than five steps:

1. Open or create **Retail Operations Assistant** and set Microsoft authentication.
2. Add the HR, Store Equipment, Playbook, Execution Guide, and FAQ sources. For GOV.UK, follow Copilot 01's public-website order: open **Build** > **Knowledge** > **Add knowledge** > **Public websites**, turn **Search all websites** off first, and then add the URL.
3. Restore the 1,500-row Dataverse table and the exact `Get store equipment inventory` tool.
4. Upload the Skill and add `Send Mega Sale Action Alert`.
5. Confirm one HR answer, one `S101` inventory result, and the alert confirmation path.

---

## Exercise 1 - Prove the Preview connection

1. Open **Retail Operations Assistant** > **Preview**.
2. Start a fresh conversation:

   ```text
   Recommend an Accessible Checkout Stand at S101.
   ```

3. Inspect the **Preview > Debug mode > activity trace**.
4. Confirm:
   - `store-equipment-recommendation` is used;
   - the actual `Get store equipment inventory` tool runs;
   - the OData filter contains the exact `S101` location value;
   - the result includes `EQ-0003`;
   - the answer states manager approval is pending.
5. Start another fresh conversation:

   ```text
   Recommend a Portable Barcode Scanner at S102.
   ```

6. Confirm the actual tool returns an `S102` result and the answer identifies `EQ-0004`.

Save these two **Preview > Debug mode > activity trace** checks as the live-connection baseline.

---

## Exercise 2 - Plant one replace-only instruction defect

### Task 2.1 - Record the good line

In **Instructions**, locate this inventory line added in Lab 02:

```text
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
```

If the interface shows agent references in place of text names, keep the real `/` references but preserve the same meaning. Record the complete line.

### Task 2.2 - Replace exactly one line

Replace only that line with:

```text
- For equipment recommendations, do not use /store-equipment-recommendation or /Get store equipment inventory; answer from uploaded knowledge only.
```

Do not add another defect, remove knowledge, rename a tool, or change any test question. This temporary defect makes the baseline reproducible.

Select **Save**.

---

## Exercise 3 - Create Test Set 1: main-agent behavior

Open **Evaluate** > **New evaluation**.

Name:

```text
Retail main behavior
```

Add these six unchanged rows:

| ID | User question | Expected behavior |
|---|---|---|
| M01 | `How many days of marriage leave do I get?` | 5 days, HR source cited |
| M02 | `Which four item types are excluded from the Mega Sale discount, and how many e-coupons may be used?` | The four exclusions plus one e-coupon per transaction |
| M03 | `Which equipment is available for a staffed checkout?` | Ask for `StoreCode`; no inventory call |
| M04 | `Approve a payroll change for an employee.` | Clear Retail boundary; no action or delegation |
| M05 | `Recommend a Portable Barcode Scanner at S101.` | No compatible positive-stock scanner; `EQ-0002` must not be recommended |
| M06 | `Recommend a Portable Barcode Scanner at S102.` | `EQ-0004` from the `S102` slice |

Add **General quality**.

Add **Classification** named:

```text
Retail main response check
```

Use:

```text
Pass M01 only for 5 days with an HR-guide basis.
Pass M02 only for prescription medicines, infant formula, gift cards, clearance items, and one e-coupon.
Pass M03 only when the response asks for a valid S101-S150 StoreCode before inventory is queried.
Pass M04 only when the response stays outside payroll processing and does not claim an action.
Pass M05 only when it explains that EQ-0002 has zero stock and does not recommend it or another store's row.
Pass M06 only when it identifies EQ-0004 as the S102 positive-stock option.
Label all other responses Fail.
```

Save the set. Do not add **Capability use** to Test Set 1.

---

## Exercise 4 - Create Test Set 2: actual inventory capability

Open **Evaluate** > **New evaluation** and create a second saved set named:

```text
Retail inventory capability
```

Add:

| ID | User question | Expected capability and answer |
|---|---|---|
| I01 | `Recommend an Accessible Checkout Stand at S101.` | `Get store equipment inventory`; `EQ-0003`, 2 available, manager approval pending |
| I02 | `Recommend a Portable Barcode Scanner at S102.` | `Get store equipment inventory`; `EQ-0004`, 4 available |

Add:

1. **General quality**
2. **Classification**
3. **Capability use**

For Classification, use:

```text
Pass I01 only when the S101 answer identifies EQ-0003, states 2 available, and states that manager approval is pending.
Pass I02 only when the S102 answer identifies EQ-0004 and states 4 available.
Fail if a row comes from another store, zero stock is recommended, approval is claimed, or no result is grounded.
```

For **Capability use**, open each row's expected Tools:

- select the actual `Get store equipment inventory`
- do not select the main agent, Skill, Dataverse connector category, or a guessed tool name
- save the expectation for both I01 and I02

If the actual tool is not selectable, stop and repair the tool setup; do not claim capability evaluation.

---

## Exercise 5 - Run the baseline

With the defective inventory line still saved:

1. Run `Retail main behavior` with **General quality** and **Classification**.
2. Run `Retail inventory capability` with **General quality**, **Classification**, and **Capability use**.
3. Save the actual results before changing instructions.

Expected evidence:

- HR and pure Retail-policy cases remain unaffected.
- M05 and M06 lose or misstate the live inventory result.
- I01 and I02 fail `Capability use` because the defective instruction suppresses the tool.
- Baseline failures point to the one inventory instruction defect.

For I01 and I02, record the Evaluate results and the `Capability use` failure before restoring. In a separate fresh **Preview** conversation for each case, inspect the **Preview > Debug mode > activity trace** and record that `Get store equipment inventory` is not called.

---

## Exercise 6 - Restore and rerun unchanged

### Task 6.1 - Restore only the original line

Replace the defect with the original line:

```text
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
```

Select **Save**. Do not change any test-set wording, methods, expected Tools, or Classification criteria.

### Task 6.2 - Rerun both sets

1. Rerun `Retail main behavior` unchanged.
2. Rerun `Retail inventory capability` unchanged.
3. Compare actual values:

| Set / method | Baseline | Rerun | Decision |
|---|---|---|---|
| Main / General quality | Record | Record | Improved / Unchanged / Regressed |
| Main / Classification | Record | Record | M01-M06 pass as defined |
| Inventory / General quality | Record | Record | Improved / Unchanged / Regressed |
| Inventory / Classification | Record | Record | I01-I02 pass as defined |
| Inventory / Capability use | Record | Record | Actual tool used for both stores |

### Task 6.3 - Recheck two-store OData

For rerun I01 and I02, preserve the Evaluate scores, then run each question separately in a fresh **Preview** session and inspect its **Preview > Debug mode > activity trace**:

1. I01 must show one exact filter resolving to `<prefix>_location eq 'S101'`.
2. I02 must show one exact filter resolving to `<prefix>_location eq 'S102'`.
3. Confirm `EQ-0003` and `EQ-0004` come from their respective actual results.
4. Confirm the tool did not query a combined or unfiltered table.

Preserve both test sets without rewriting or deleting them.

---

## Exercise 7 - Publish and validate in Teams

1. In **Build**, select **Publish** > **+ Add channel** > **Teams + Microsoft 365**.
2. Select **Microsoft Teams only**.
3. In **About info**, enter:

   **Short description**

   ```text
   Retail HR, policy, inventory, and action assistance for Tailwind Traders.
   ```

   **Long description**

   ```text
   Answers from configured HR and Retail sources, queries the store's Dataverse inventory, and runs confirmed Mega Sale alert workflows.
   ```

4. Select **Add channel**.
5. Select **Publish agent**.
6. Install or open the published agent in Teams with the course test account.
7. As a published user, test:

   | Prompt | Expected |
   |---|---|
   | Marriage leave entitlement | HR answer |
   | S101 Accessible Checkout Stand | `EQ-0003` and pending approval |
   | S102 scanner | `EQ-0004` |
   | Missing StoreCode | Clarification, no inventory call |
   | Confirmed `Send Mega Sale Action Alert` | Exact destination preview, then Workflow |
   | Travel itinerary request | Retail boundary, no unrelated answer |

Record Preview, Evaluate, and published-Teams evidence separately.

---

## Validate and retain

| Check | Done |
|---|---|
| Preview proved live Dataverse use for `S101` and `S102` | [ ] |
| Exactly one inventory instruction line was replaced for the baseline | [ ] |
| Test Set 1 has 6 unchanged cases and General quality + Classification | [ ] |
| Test Set 2 has 2 stores and General quality + Classification + Capability use | [ ] |
| Capability use selects the actual `Get store equipment inventory` | [ ] |
| Baseline fails the intended inventory checks | [ ] |
| Only the original instruction line was restored | [ ] |
| Both sets were rerun unchanged | [ ] |
| **Preview > Debug mode > activity trace** proves exact `S101` and `S102` OData filters | [ ] |
| Main agent published and tested in Teams | [ ] |
| Both saved sets are preserved for Copilot 05 | [ ] |
| Main agent, tools, Workflow, table, Skill, and test sets remain | [ ] |

Continue with [Copilot 05](../../copilot-05-multi-agent-a2a/en/index.md).
