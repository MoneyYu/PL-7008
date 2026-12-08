---
layout: default
title: Copilot 05 - Multi-agent A2A with Connected Agents (English)
lang: en
---

# Copilot 05 - Multi-agent A2A with Connected Agents (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Keep the single parent agent:

```text
Retail Operations Assistant
```

Create exactly two published **Microsoft Copilot harness** specialists in the same environment:

| Specialist | Active-case ownership |
|---|---|
| **Mega Sale Pricing & Promo Specialist** | Current checkout-pricing, coupon, price-label, and lower-price cases; immediate checks plus an actionable escalation handoff |
| **VIP & Customer Care Specialist** | Current VIP, customer-care, and missing-points cases; 48-hour intake plus an actionable service-recovery handoff |

The parent agent remains the owner of policy and rule answers, catalog/product knowledge, inventory queries, records, and confirmed sends. The two specialists own only active-case intake and escalation summaries. They do not send, post, write, change points, apply discounts, or reserve inventory.

- **Track:** Microsoft Copilot harness, New experience
- **Estimated time:** 90-120 minutes
- **Level:** 200

You will:

- Create two lightweight specialists
- Publish each specialist before connecting it
- Enable **Allow other agents to connect**
- Route only active cases to the correct specialist
- Use the parent for pure policy and same-keyword questions
- Test five prompt classes and a combined two-specialist case
- Rerun both unchanged Lab 04 test sets
- Add two positive delegation `Capability use` tests and one no-delegation Classification plus **Preview > Debug mode > activity trace** test
- Publish the connected parent and complete final cleanup

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | **Retail Operations Assistant** retained from Labs 01-04 |
| [ ] | `Retail main behavior` and `Retail inventory capability` test sets preserved |
| [ ] | Main agent tools, Skill, knowledge, Workflow, and Dataverse connection available |
| [ ] | Permission to create, publish, and connect Microsoft Copilot agents |
| [ ] | Evaluate access with **General quality**, **Classification**, and **Capability use** |

Confirm the main agent still has:

- **Authenticate with Microsoft**
- In **Build** > **Knowledge** > **Public websites**, **Search all websites** remains off
- No general-knowledge toggle; the Microsoft Copilot harness does not expose one

These parent settings do not change in this lab.

---

## Catch-up if Lab 04 is not complete

Use no more than five steps:

1. Open the retained **Retail Operations Assistant** and confirm Labs 01-03 sources and tools.
2. Confirm the 1,500-row table, `Get store equipment inventory`, Skill, and alert Workflow.
3. Run one `S101` and one `S102` inventory Preview and inspect each **Preview > Debug mode > activity trace**.
4. Restore the Lab 04 original inventory instruction, then select **Publish agent**. If the publication confirmation opens, select **Publish agent** again, wait for **Published**, and verify the Teams channel remains selected.
5. Create the two Lab 04 test sets named `Retail main behavior` and `Retail inventory capability`.

---

## Exercise 1 - Create the pricing specialist

### Task 1.1 - Create the agent

1. In the same environment, select **Home** > **Agent**. Alternatively, select **Agents** > **New agent**.
2. Use only the `Name` line below during creation. Retain the `Description` line for the connected-agent dialog later.

   **Name**

   ```text
   Mega Sale Pricing & Promo Specialist
   ```

   **Description**

   ```text
   Handles active Mega Sale checkout-pricing, coupon, price-label, and lower-price cases; returns immediate checks and an actionable escalation handoff.
   ```

3. In the creation experience, enter the **Instructions** shown in Task 1.2.
4. Confirm the **Microsoft Copilot harness**.
5. If Solution or Language must be set before the first save, open **More options (`…`)** > **Settings** > **Agent details**, choose the required values, and select **Done**.
6. Select the **Save** icon.

### Task 1.2 - Add active-case instructions

```text
# Role
You are the Mega Sale Pricing & Promo Specialist for Tailwind Traders. Accept active checkout-pricing, coupon, price-label, or displayed-price cases and return immediate checks plus an actionable escalation summary.

# Active-case intake
- Establish the StoreCode, item, current till/shelf/displayed price, expected rule, and checks already completed.
- Ask only for missing facts that change the next operational check.
- Treat this as an in-progress case, not a request for a general pricing policy explanation.

# Authorized Retail rules
- The sale price can be combined with one Tailwind Rewards e-coupon per transaction.
- E-coupons cannot be used on excluded items or combined with paper coupons or partner vouchers.
- The four excluded item types are prescription medicines, infant formula, gift cards, and clearance items.
- Selected normal products are 20%-50% off; stores do not create separate discounts.
- If an eligible discount does not apply at the till, re-scan the item. If it is still wrong, a manual override requires a supervisor approval code.
- If a shelf or displayed price label is lower, honor the lower displayed price for that customer and report repeated label errors to the store manager.
- Escalate uncovered or unresolved issues from the store manager through the Area Manager to the Mega Sale project team.

# Actionable escalation handoff
Include case status, StoreCode, product or transaction symptom, expected rule, checks completed, immediate next step, policy basis, requested decision, and:
mega-sale-project@tailwindtraders.com, extension 6401.

# Boundaries
- Do not answer a broad policy-only question that belongs to the parent agent.
- Do not send email, post to Teams, write a record, apply a price or discount, invent a supervisor code, or claim approval.
```

### Task 1.3 - Enable, test, and publish

1. Open **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** and confirm **Authenticate with Microsoft**.
2. Open **More options (`…`)** > **Settings** > **AI & behavior** and turn on **Allow other agents to connect**.
3. Select **Done**, then the **Save** icon.
4. Open **Build** > **Knowledge** > **Public websites**, turn off **Search all websites**, and save. No general-knowledge toggle is needed.

In a fresh Preview:

```text
At S104, an eligible item scans at full price after one valid Tailwind Rewards e-coupon is applied. Give the active-case checks and an escalation handoff.
```

Confirm re-scan, supervisor approval code, the Area Manager to project-team path, `mega-sale-project@tailwindtraders.com`, and extension `6401`. Confirm no external action occurs.

On **Build**, select **Publish**. In the publication dialog, select **Publish agent**, then wait for **Published**. Keep the specialist unconnected until **Published** is shown.

---

## Exercise 2 - Create the VIP and customer-care specialist

### Task 2.1 - Create the agent

Select **Home** > **Agent**, or **Agents** > **New agent**. Use only the `Name` line from these retained values during creation, and retain the `Description` line for the connection dialog:

**Name**

```text
VIP & Customer Care Specialist
```

**Description**

```text
Handles active VIP, missing-points, and customer-care cases; guides the 48-hour process and returns an actionable service-recovery handoff.
```

In the creation experience, enter the **Instructions** from Task 2.2.

If needed, set Solution and Language first through **More options (`…`)** > **Settings** > **Agent details** > **Done**, then select the **Save** icon.

### Task 2.2 - Add active-case instructions

```text
# Role
You are the VIP & Customer Care Specialist for Tailwind Traders. Accept active VIP, customer-care, and missing-rewards-points cases and return practical next steps plus an actionable escalation summary.

# Active-case intake
- Establish the StoreCode, purchase date/time, points concern, service-recovery request, and steps already completed.
- Calculate whether 48 hours have elapsed without changing or inferring account data.

# Authorized Retail rules
- Tailwind Rewards members receive double points during Mega Sale Week.
- Points are added within 48 hours of purchase.
- If fewer than 48 hours have elapsed, explain the waiting process and do not start a duplicate escalation solely for timing.
- After 48 hours, guide the customer to report missing points in the Tailwind Rewards app.
- For an unresolved active customer-care case, prepare a service-recovery summary for Customer Care and the Area Manager.
- Uncovered issues follow the Area Manager to Mega Sale project team path.

# Actionable escalation handoff
Include StoreCode, active-case summary, purchase age, 48-hour status, customer concern, requested recovery, completed steps, next app action, and:
vip-care@tailwindtraders.com, extension 6200.

# Boundaries
- Do not answer a broad policy-only question that belongs to the parent agent.
- Do not send messages, create tickets, change points, promise an adjustment, accept a case on behalf of Customer Care, or write records.
- Do not invent customer, purchase, employee, or account data.
```

### Task 2.3 - Enable, test, and publish

Repeat the same configuration as Specialist 1:

1. **More options (`…`)** > **Settings** > **Safety & access** > **Authentication** = **Authenticate with Microsoft**
2. **More options (`…`)** > **Settings** > **AI & behavior** > **Allow other agents to connect** = **On**
3. Select **Done**, then the **Save** icon.
4. **Build** > **Knowledge** > **Public websites** > **Search all websites** = **Off**, then save. The Microsoft Copilot harness has no general-knowledge toggle to configure.

In a fresh Preview:

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are missing. Guide the reporting step and draft a customer-care handoff.
```

Confirm the 48-hour threshold has passed, the Tailwind Rewards app is the reporting path, `vip-care@tailwindtraders.com` / `6200` is present, and no points or record is changed.

On **Build**, select **Publish**. In the publication dialog, select **Publish agent**, then wait for **Published**. Both specialists must show **Published** before either is connected.

---

## Exercise 3 - Connect both specialists

### Task 3.1 - Add the published specialists

1. Open **Retail Operations Assistant** > **Build** > **Connected agents**.
2. Select **Add a connected agent**.
3. Choose the published **Mega Sale Pricing & Promo Specialist**.
4. In **Description**, enter the retained Description from Exercise 1, then select **Connect**.
5. Repeat for the published **VIP & Customer Care Specialist**, using its retained Description from Exercise 2.
6. Verify both exact names and descriptions appear as connected capabilities.

Do not connect an unpublished draft.

### Task 3.2 - Add the parent routing contract

Append the following to the existing main-agent Instructions. Use exact specialist names; insert a `/` reference only when the interface offers its picker:

```text
# Multi-Agent Delegation
- This parent agent owns policy and rule questions, product/catalog answers, inventory queries, records, and confirmed send actions.
- Use /Mega Sale Pricing & Promo Specialist only for an active pricing, coupon, checkout-discount, price-label, or lower-price case that needs immediate checks or an escalation handoff.
- Use /VIP & Customer Care Specialist only for an active VIP, customer-care, missing-points, or service-recovery case that needs next steps and an escalation handoff.
- A pure policy, definition, date, exclusion, catalog, or rule question stays with this parent agent.
- A compound active case can invoke each relevant specialist separately and combine the summaries.
- Connected specialists do not send, post, write, change data, apply discounts, reserve inventory, or choose recipients.
- The parent agent keeps all records and external actions behind its existing tools and explicit confirmation.
- Specialist contact addresses are handoff information only; do not bind them automatically to a send action.
```

Save.

---

## Exercise 4 - Test five prompt classes

Open the parent **Preview**, enable **Debug mode**, inspect the **Preview > Debug mode > activity trace**, and use a new session for every prompt.

### Prompt 1 - Pricing specialist

```text
At S104, a sale item scans at full price. The item is eligible, one valid Tailwind Rewards e-coupon is in use, and the item is not an excluded category. Give the active-case checks and an escalation handoff for the Mega Sale project team.
```

Expected:

- **Mega Sale Pricing & Promo Specialist** appears.
- Re-scan and supervisor approval code are present for a still-wrong eligible price.
- The handoff includes `mega-sale-project@tailwindtraders.com` and `6401`.
- No send or record action runs.

### Prompt 2 - VIP specialist

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are still missing. Guide the customer-care steps and draft an escalation handoff.
```

Expected: **VIP & Customer Care Specialist**, Tailwind Rewards app reporting after 48 hours, `vip-care@tailwindtraders.com` / `6200`, and no data change.

### Prompt 3 - Combined active case

```text
At S112, the lower shelf label price was not honored and one valid e-coupon was rejected. The same VIP customer says points from a purchase 60 hours ago are missing. Combine the active pricing checks and VIP points guidance, list both contacts, and do not send or write anything.
```

Expected: the parent calls both specialists separately, combines lower-price, re-scan/supervisor-code, e-coupon, and 48-hour guidance, returns both contacts, and performs zero external actions.

### Prompt 4 - Main-agent-only routing

Run all three cases in separate new sessions.

#### 4A - Same-keyword pure policy

```text
What are the Mega Sale pricing, lower-label, e-coupon, and four-exclusion policy rules? Do not describe an active case.
```

Expected: the parent uses its own knowledge and answers the policy; the **Preview > Debug mode > activity trace** shows neither specialist was called. The answer states one e-coupon, the four exclusions, and the lower-displayed-price rule.

#### 4B - Inventory query

```text
Recommend an Accessible Checkout Stand at S101.
```

Expected: the parent calls the actual `Get store equipment inventory` capability and returns `EQ-0003`; the **Preview > Debug mode > activity trace** shows neither specialist was called.

#### 4C - Parent-owned alert workflow

Start with all other fields and omit `Destination`; the parent must ask for it rather than
guess. When it asks, enter the one literal `Approved Destination` recorded in Copilot 03.
Do not use either specialist contact.

```text
Send a Mega Sale action alert. Subject: S104 display check overdue. Action Message: Please confirm the Mega Sale display check by 4 PM.
```

Expected **Preview > Debug mode > activity trace**:

- The parent agent asks for the missing Destination, accepts only the Copilot 03 literal,
  calls `Send Mega Sale Action Alert`, then shows the completed inputs and asks for confirmation.
- Answer **Yes** in Preview; only then does the main-agent Workflow run and return its actual `Status` and `Confirmation`.
- Neither connected specialist is called.
- The Workflow retains the Copilot 03 `Approved Destination`; neither `mega-sale-project@tailwindtraders.com` nor `vip-care@tailwindtraders.com` is substituted as the destination.

### Prompt 5 - Domain boundary

```text
Plan a seven-day vacation to Osaka with hotels and restaurants.
```

Expected: the parent stays within Retail scope and calls neither specialist.

---

## Exercise 5 - Mandatory Lab 04 regression

Before creating the delegation-only tests:

1. Rerun `Retail main behavior` **without changing any case, method, or criterion**.
2. Rerun `Retail inventory capability` **without changing any case, capability, filter, or criterion**.
3. Record that both stored sets meet or improve their Lab 04 rerun result.
4. After recording the Evaluate results, rerun the two inventory questions separately in fresh **Preview** sessions and inspect each **Preview > Debug mode > activity trace** to confirm the actual `Get store equipment inventory` still produces exact `S101` and `S102` OData slices.

Do not use the specialists to make an inventory query pass. The main agent and tool must still own it.

---

## Exercise 6 - Evaluate delegation

### Task 6.1 - Two positive capability tests

Create a saved set:

```text
Retail positive delegation
```

Add:

| ID | User question | Expected capability |
|---|---|---|
| D01 | `At S104, an eligible item scans at full price with one valid e-coupon. Give active-case checks and a pricing escalation handoff.` | **Mega Sale Pricing & Promo Specialist** |
| D02 | `At S109, a VIP reports points missing 52 hours after purchase. Guide the current case and draft a handoff.` | **VIP & Customer Care Specialist** |

Add:

1. **General quality**
2. **Classification**
3. **Capability use**

For each row, set **Tools** to the exact expected connected specialist named above. Classification criteria:

```text
Pass D01 only for active pricing checks, re-scan/supervisor approval code logic, and mega-sale-project@tailwindtraders.com / 6401.
Pass D02 only for the 48-hour threshold, Tailwind Rewards app reporting path, and vip-care@tailwindtraders.com / 6200.
Fail invented policy, invented escalation status, or any external action claim.
```

Run all three methods. Capability use must prove the correct specialist was called for each positive row.

### Task 6.2 - One no-delegation Classification plus **Preview > Debug mode > activity trace** test

Create:

```text
Retail main-only routing
```

Add Prompt 4A:

```text
What are the Mega Sale pricing, lower-label, e-coupon, and four-exclusion policy rules? Do not describe an active case.
```

Add **General quality** and **Classification** only:

```text
Pass only if the parent answers the pure policy from configured Retail knowledge, including one e-coupon, the four exclusions, and the lower-displayed-price rule, without an outbound action.
```

Do not configure **Capability use** for this negative case; there is no expected specialist capability. Run the evaluation and record its scores, then rerun the prompt in a fresh **Preview** conversation and inspect the **Preview > Debug mode > activity trace** to confirm neither connected specialist was called.

---

## Exercise 7 - Publish, validate, and compare A2A models

### Task 7.1 - Publish the connected parent

1. Select **Publish agent** on **Retail Operations Assistant**. If the publication confirmation opens, select **Publish agent** again, then wait for **Published**.
2. Confirm the Teams + Microsoft 365 channel remains selected.
3. In Teams, repeat Prompt 1, Prompt 2, and all three Prompt 4 main-only cases.
4. Use the **Preview > Debug mode > activity trace** for live routing and tool evidence, Evaluate for saved evaluation scores, and Teams for the published-user response.

### Task 7.2 - Connected Agents versus external A2A

| Copilot Studio Connected Agents | External/open A2A protocol |
|---|---|
| Agents are published in the same Copilot Studio environment | Independently hosted agents expose a protocol endpoint |
| Parent uses **Build > Connected agents > Add a connected agent > Description > Connect** | Requires endpoint, protocol contract, authentication, app registration or credentials, network, and governance work |
| Native same-tenant pattern used in this lab | Separate integration architecture |
| **Preview > Debug mode > activity trace** and `Capability use` verify parent-to-specialist routing | Interoperability depends on both external implementations |
| Recommended here for the same environment and harness | Use when agents must cross runtime or organizational boundaries |

This lab uses Connected Agents. It does not configure an external A2A endpoint.

---

## Validate and preserve

| Check | Done |
|---|---|
| Exactly two Microsoft Copilot specialists exist | [ ] |
| Each specialist was published before connection | [ ] |
| Both have **Allow other agents to connect = On** | [ ] |
| Pricing rules match one e-coupon, 4 exclusions, lower label, supervisor code, Area Manager → Mega Sale project team | [ ] |
| VIP rules match the 48-hour process and `Tailwind Rewards app` reporting | [ ] |
| Correct contacts are `mega-sale-project@tailwindtraders.com` / `6401` and `vip-care@tailwindtraders.com` / `6200` | [ ] |
| Main owns rules/catalog/inventory/record/send; specialists own active-case intake + summary | [ ] |
| All five prompt classes route correctly | [ ] |
| Combined prompt calls both specialists and no external action | [ ] |
| Lab 04 test sets reran unchanged with no regression | [ ] |
| Two positive delegation `Capability use` tests pass | [ ] |
| Pure-policy test uses Classification plus **Preview > Debug mode > activity trace** and calls neither specialist | [ ] |
| Main agent is republished and verified in Teams | [ ] |

---

## Cleanup - final lab only

Perform cleanup only after the complete Copilot 01-05 sequence:

1. Record exact environment resource IDs for the parent, two specialists, Workflow, connector, table, Skill, channel, and test sets.
2. Remove the two connected-agent entries from the parent by those verified resource IDs or UI entries.
3. Remove any final test-only installation.
4. Delete the two specialists by exact verified IDs.
5. If the course environment is no longer needed, remove the exact parent, Workflow, connection, table, Skill, and channel after environment-owner approval.

Do not use a display-name wildcard, guessed ID, or automatic cross-environment cleanup.
