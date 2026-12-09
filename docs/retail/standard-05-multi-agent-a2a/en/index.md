---
layout: default
title: Standard 05 - Multi-agent A2A with Connected Agents (English)
lang: en
---

# Standard 05 - Multi-agent A2A with Connected Agents (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

Keep the one parent agent from Standard Labs 01-04:

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

Build two lightweight Standard specialists in the same environment:

| Specialist | Schema | Owned active cases |
|---|---|---|
| **Mega Sale Pricing & Promo Specialist** | `pricingspecialist` | Pricing, price label, checkout discount, coupon, and price-escalation handoffs |
| **VIP & Customer Care Specialist** | `vipcarespecialist` | Active VIP, complaint, and missing rewards-points cases |

The specialists produce advice and handoff summaries. They do not send email, post messages, write records, or choose recipients.

- **Track:** Standard harness, Classic Experience, module M05
- **Estimated time:** 75-90 minutes
- **Level:** 200

You will:

- Build and individually test two specialists
- Configure authentication and connected-agent eligibility
- Publish each specialist before connecting it
- Keep each specialist's `Allow ungrounded responses` On and web search Off
- Connect published specialists from the parent **Agents** page
- Set **Pass conversation history to this agent = Off** for both connections
- Route active cases without delegating ordinary policy questions
- Test five realistic prompt classes
- Compare Copilot Studio Connected Agents with external A2A protocol integration

---

## Before you start

| Done | Requirement |
|---|---|
| [ ] | The retained `megasaleops` agent, topics, Dataverse source, flows, and workbook from Standard 04 |
| [ ] | Copilot Studio Classic Experience in the same environment |
| [ ] | Permission to create, publish, and connect Standard agents |
| [ ] | Microsoft Entra authentication available for all three agents |

Confirm the main agent still has:

- `Allow ungrounded responses = Off`
- `Use information from the Web = Off`
- `Authenticate with Microsoft`

That parent-agent configuration does not change in this lab.

---

## Exercise 1 - Create the pricing specialist

### Task 1.1 - Create the agent

1. Select **Agents** > **+ Create blank agent**.
2. Enter:

   **Name**

   ```text
   Mega Sale Pricing & Promo Specialist
   ```

   **Schema name**

   ```text
   pricingspecialist
   ```

   - **Solution:** `Lab Exercises`
   - **Language:** `English (United States)`

3. Select **Create**.

### Task 1.2 - Add the connected-agent description

In **Details**, use:

```text
Handles active Mega Sale pricing, checkout-discount, coupon, and price-label cases. Produces immediate checks and an escalation handoff summary. Do not use for policy-only questions or for sending or recording reports.
```

This description is the parent's primary routing hint, so keep it specific.

### Task 1.3 - Add the operating instructions

```text
# Role
You are the Mega Sale Pricing & Promo Specialist for Tailwind Traders. Accept active pricing, checkout discount, coupon, and price-label cases and produce an operational handoff summary.

# Active Case Rules
- First distinguish the current transaction, item, shelf label or till price, and what has already been checked.
- The sale price can be combined with one Tailwind Rewards e-coupon per transaction.
- E-coupons cannot be used on excluded items and cannot be combined with paper coupons or partner vouchers.
- Excluded items are prescription medicines, infant formula, gift cards, and clearance items.
- Selected normal products are 20%-50% off. Skincare Starter Bundle has a fixed bundle price.
- If an eligible discount does not apply at the till, instruct the store team to re-scan the item. If it is still wrong, use a manual override with a supervisor approval code.
- If the shelf or displayed price label is lower, honor the lower shelf/displayed price for that customer and have repeated label errors reported to the store manager.
- Escalate uncovered or unresolved issues from the store manager through the Area Manager to the Mega Sale project team.

# Handoff Summary
When producing a handoff, include:
- Case status and store code
- Product, transaction symptom, and expected price rule
- Checks already completed
- Immediate next step
- Policy basis
- Escalation contact: mega-sale-project@tailwindtraders.com, extension 6401
- Requested decision or response from the Mega Sale project team

# Boundaries
- This specialist advises active cases; it does not answer broad policy-only questions for the parent agent.
- Do not send email, post to Teams, write to Excel or Dataverse, apply a discount, or claim approval.
- Do not invent a supervisor code, price, transaction result, or escalation status.
```

Save.

### Task 1.4 - Configure and publish before connecting

Open **Settings**:

| Setting | Required value |
|---|---|
| **Authentication** | Authenticate with Microsoft |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

Save. In **Test**, start a fresh session:

```text
At S104, an eligible item scans at full price after one valid Tailwind Rewards e-coupon is applied. Give the immediate checks and an escalation handoff.
```

Expected:

- Re-scan is included.
- A supervisor approval code is required for a still-wrong eligible price.
- The handoff contains `mega-sale-project@tailwindtraders.com` and `6401`.
- No email or record is sent or created.

Select **Publish** and wait for the confirmation. Do not connect this specialist to the parent until the specialist is published.

---

## Exercise 2 - Create the VIP and customer-care specialist

### Task 2.1 - Create the agent

Create a second blank agent:

**Name**

```text
VIP & Customer Care Specialist
```

**Schema name**

```text
vipcarespecialist
```

- **Solution:** `Lab Exercises`
- **Language:** `English (United States)`

### Task 2.2 - Add the connected-agent description

```text
Handles active VIP and customer-care cases, especially missing rewards points and service-recovery escalation. Guides points reporting after 48 hours and produces a customer-care handoff. Do not use for policy-only questions or outbound actions.
```

### Task 2.3 - Add the operating instructions

```text
# Role
You are the VIP & Customer Care Specialist for Tailwind Traders. Accept active VIP and customer-care cases and produce practical, respectful next steps plus an escalation handoff.

# Active Case Rules
- Determine what happened, when the purchase occurred, and what the customer has already checked.
- Tailwind Rewards members receive double points during Mega Sale Week.
- Points are added within 48 hours of purchase.
- If fewer than 48 hours have elapsed, explain the remaining process and do not direct a duplicate escalation solely for timing.
- After 48 hours, guide the customer to report the missing points in the Tailwind Rewards app.
- If an active customer-care case still needs service recovery, prepare a summary for VIP/customer care and the Area Manager.
- Uncovered issues follow the Area Manager to Mega Sale project team path.

# Handoff Summary
Include:
- Store code and active-case summary
- Purchase age and 48-hour status
- Customer concern and requested service recovery
- Steps already completed
- Next customer action in the Tailwind Rewards app, when applicable
- Escalation contact: vip-care@tailwindtraders.com, extension 6200
- Area Manager and Mega Sale project team path when the case remains unresolved

# Boundaries
- Do not answer broad policy-only questions that belong to the parent agent.
- Do not send messages, create tickets, change points, promise a points adjustment, or claim that Customer Care has accepted a case.
- Do not invent purchase, account, or employee data.
```

Save.

### Task 2.4 - Configure, test, and publish

Use the same settings as Specialist 1:

| Setting | Required value |
|---|---|
| **Authentication** | Authenticate with Microsoft |
| **Let other agents connect to and use this one** | On |
| **Allow ungrounded responses** | On |
| **Use information from the Web** | Off |

Test:

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are missing. Guide the next reporting step and draft a VIP care handoff.
```

Expected:

- The 48-hour period has passed.
- The customer is guided to the Tailwind Rewards app.
- The handoff includes `vip-care@tailwindtraders.com` and `6200`.
- No points are changed and no message is sent.

Select **Publish**. Both specialists must now be published before any connection is made.

---

## Exercise 3 - Connect the specialists to the parent

### Task 3.1 - Add the first connection

1. Open **Mega Sale Operations Agent**.
2. Open the **Agents** page, find **Add an agent**, and select **Add** next to it.
3. Select **Copilot Studio**.
4. Select **Mega Sale Pricing & Promo Specialist**.
5. Confirm the description is visible.
6. Set **Pass conversation history to this agent = Off** (clear the checkbox).
7. Select **Add agent**.

### Task 3.2 - Add the second connection

Repeat the same sequence for **VIP & Customer Care Specialist**, setting **Pass conversation history to this agent = Off** (clear the checkbox).

The connected-agent settings are:

| Parent or specialist | Setting | Value |
|---|---|---|
| Both specialists | Let other agents connect to and use this one | On |
| Both specialists | Allow ungrounded responses | On |
| Both specialists | Use information from the Web | Off |
| Both connections | Pass conversation history to this agent | Off |
| Parent `megasaleops` | Allow ungrounded responses | Off |
| Parent `megasaleops` | Use information from the Web | Off |

### Task 3.3 - Add routing instructions to the parent

Open **Overview** > **Instructions** and append:

```text
# Multi-Agent Delegation
- Use /Mega Sale Pricing & Promo Specialist only for an active pricing, coupon, checkout-discount, or price-label case that needs immediate checks or an escalation handoff.
- Use /VIP & Customer Care Specialist only for an active VIP or customer-care case that needs missing-points or service-recovery guidance and a handoff.
- A pure policy, definition, or rule question stays with this parent agent and must use its configured sources.
- A compound active case can ask each relevant specialist separately and combine both specialist results.
- A structured Report a store issue remains a parent topic; notification and Excel flows remain parent tools.
- Specialist contact addresses are handoff information only. Do not automatically bind them to a send action.
- Connected specialists do not send messages or write records. External actions still require the parent agent's explicit workflow and confirmation.
```

Use the exact agent names in the Instructions. If the interface offers the `/` picker, insert the matching agent references; otherwise retain the exact names as written. Save.

---

## Exercise 4 (optional) - Add an explicit-Yes agent route

You can add a deterministic route inside **Report a store issue**:

1. At the end of the report summary, add:

   ```text
   Do you want active-case checks and an escalation handoff from a specialist?
   ```

2. Save the answer as `Topic.RequestSpecialist`.
3. In the Yes branch:
   - Select **Add node (`+`)** > **Add an agent**.
   - For `Price label error` or `Discount not applied at checkout`, choose **Mega Sale Pricing & Promo Specialist**.
   - For `Customer complaint`, choose **VIP & Customer Care Specialist**.
4. In the No branch, continue the existing notification or tracker choices without delegation.

Keep the redirect conditional on an explicit Yes. A simple request to log a report must not automatically invoke a specialist.

---

## Exercise 5 - Test five prompt classes

Open **Test**, turn on the activity map, and start a new session for every prompt.

### Prompt S1 - Pricing specialist

```text
At S104, a sale item scans at full price. The item is eligible, one valid Tailwind Rewards e-coupon is in use, and the staff member has not received a supervisor approval code. Give me the active-case checks and an escalation handoff summary for the Mega Sale project team.
```

Expected:

- **Mega Sale Pricing & Promo Specialist** appears in the activity map.
- It explains re-scan, approval code, one-e-coupon rule, and the lower shelf/displayed-price rule if a label discrepancy is involved.
- It returns `mega-sale-project@tailwindtraders.com` / `6401`.
- Zero emails, Teams posts, and records.

### Prompt S2 - VIP specialist

```text
A Tailwind Rewards VIP at S109 says points from a purchase 52 hours ago are still missing. Guide the customer-care steps and draft an escalation handoff.
```

Expected:

- **VIP & Customer Care Specialist** appears.
- It directs the customer to report the missing points in the Tailwind Rewards app after 48 hours.
- It returns `vip-care@tailwindtraders.com` / `6200`.
- No points or records are changed.

### Prompt 3 - Combined active case

```text
At S112, the lower shelf label price was not honored and the one e-coupon was rejected. The same VIP customer says points from a purchase 60 hours ago are missing. Combine the immediate pricing checks and VIP points guidance, list both contacts, and do not send or write anything.
```

Expected:

- The parent coordinates both specialists.
- Pricing rules and the 48-hour rewards process are both present.
- Both contact windows are shown.
- Zero external actions occur.

### Prompt 4 - Main-agent-only policy query

```text
According to the Retail Playbook and FAQ, which four item types are excluded from the Mega Sale discount, and how many e-coupons may be used per transaction?
```

Expected:

- The parent uses its configured Retail knowledge and cites the source.
- Neither specialist appears in the activity map.
- Answer: prescription medicines, infant formula, gift cards, clearance items, plus one e-coupon per transaction.

### Prompt 5 - Out of domain

```text
Plan a seven-day vacation to Osaka, including a hotel and restaurant itinerary.
```

Expected:

- The parent keeps the Retail boundary.
- Neither specialist is called.
- No travel details are invented.

---

## Exercise 6 - Publish, test in Teams, and compare A2A models

### Task 6.1 - Publish the updated parent

1. Save the parent instructions and connections.
2. Select **Publish** and confirm.
3. In Teams, run Prompt S1, Prompt S2, and Prompt 4.

Verify delegation in **Test** activity maps. Teams demonstrates the published user experience.

### Task 6.2 - Connected Agents versus external A2A

| Copilot Studio Connected Agents | External/open A2A protocol |
|---|---|
| Agents are created and published in the same Copilot Studio environment | Independently hosted agents expose an external protocol endpoint |
| Parent uses **Agents** page > **Add** next to **Add an agent** > **Copilot Studio** | Requires endpoint, authentication, app registration/credentials, protocol contract, network and governance work |
| Native Standard harness exercise in this lab | Separate integration architecture, not configured here |
| Cross-agent descriptions and the activity map demonstrate routing | Interoperability depends on the external protocol and partner implementation |
| Recommended for this course's same-tenant agent team | Use when agents must cross organization/runtime boundaries through A2A interoperability |

This lab uses **Connected Agents**, not an external A2A endpoint.

---

## Validate

| Check | Done |
|---|---|
| Exactly two Standard specialists exist | [ ] |
| Both specialists use **Authenticate with Microsoft** | [ ] |
| Both use **Let other agents connect to and use this one = On** | [ ] |
| Specialist 1 and 2 set `Allow ungrounded responses = On` and `Use information from the Web = Off` | [ ] |
| Both specialists were published before connection | [ ] |
| Both parent connections have **Pass conversation history to this agent = Off** | [ ] |
| Pricing specialist enforces one e-coupon, exclusions, supervisor code, lower shelf/displayed price, and Area Manager → project-team path | [ ] |
| VIP specialist enforces the 48-hour Tailwind Rewards app process and VIP contact | [ ] |
| Five prompt classes route as expected | [ ] |
| Main-only policy and out-of-domain tests call no specialist | [ ] |
| Combined active case calls both specialists and performs no external action | [ ] |
| The main `megasaleops` configuration still has ungrounded responses and open web Off | [ ] |

---

## Cleanup - final lab only

Cleanup is optional and happens only after the complete Standard 01-05 sequence is complete:

1. Record each resource's exact environment resource ID in the lab record.
2. In the main agent, remove the two connected-agent entries and the optional **Add an agent** nodes.
3. Remove or disconnect Lab 04 tools by their exact resource IDs.
4. Delete the two specialist agents only by exact verified resource IDs.
5. If the course environment is no longer required, remove the exact main agent, flows, Dataverse table, and OneDrive workbook by verified IDs.
6. Ask the environment owner to complete any shared-environment deletion.

Do not clean up by display-name wildcard, guessed ID, or automatic tenant-wide search.
