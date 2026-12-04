---
layout: default
title: Copilot 02 - Store Equipment & Display Advisor (English)
lang: en
---

# Copilot 02 - Store Equipment & Display Advisor (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Retail Labs](../../index.md)

## About this lab

You create **Store Equipment & Display Advisor** on the **Microsoft Copilot harness**. It combines four components:

- policy knowledge from `Store-Equipment-Policy.pdf`
- current training inventory in a SharePoint list
- the SharePoint **Get items** connector
- the uploaded `store-equipment-recommendation-skill.zip`

You then test a narrow equipment request and a broader setup request. If the broader request does not activate the Skill, you refine only the Skill description and retest.

- **Official lab:** [Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Estimated time:** 75-90 minutes
- **Level:** 200

> [!IMPORTANT]
> The SharePoint site, list, policy, inventory, and Skill are fictional training resources. Use an approved training site. Do not read a production equipment list or upload employee/customer records.

## Before you start

| Done | Requirement |
|---|---|
| [ ] | Microsoft Copilot Studio new experience and Copilot Credits |
| [ ] | A training SharePoint site where you can create and read a list |
| [ ] | Permission to add the SharePoint **Get items** connector |
| [ ] | Permission to upload a Skill |
| [ ] | [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf) |
| [ ] | [`Store-Equipment-Inventory.csv`](Store-Equipment-Inventory.csv) |
| [ ] | [`store-equipment-recommendation-skill.zip`](store-equipment-recommendation-skill.zip) |

If SharePoint or connector access is blocked, do not bypass tenant policy. Keep the policy-only result in Preview and record the live inventory step as **not run**.

---

## Exercise 1 - Create the SharePoint inventory

### Task 1.1 - Create the list from CSV

1. Open [Microsoft 365](https://www.microsoft365.com/) and select **SharePoint**.
2. Open the approved training site. Do not use a production site.
3. Select **New** > **List** > **From CSV**.
4. Upload `Store-Equipment-Inventory.csv`.
5. Name the list:

   ```text
   Store Equipment Inventory
   ```

6. Confirm or set these column types:

   | Column | Type |
   |---|---|
   | `EquipmentID` | Single line of text |
   | `EquipmentName` | Single line of text |
   | `EquipmentType` | Single line of text |
   | `Location` | Single line of text |
   | `UnitsAvailable` | Number |
   | `ManagerApprovalRequired` | Yes/No |
   | `AccessibilityNotes` | Multiple lines of text |

7. Select **Create**. Confirm 8 rows exist.
8. Copy the exact site URL and note the exact list name:

   ```text
   Store Equipment Inventory
   ```

### Task 1.2 - Test the key rows

Open the list and verify:

| Equipment | Expected condition |
|---|---|
| `EQ-002` at `S101` | `UnitsAvailable = 0` |
| `EQ-003` at `S101` | `UnitsAvailable = 2` and `ManagerApprovalRequired = true` |
| `EQ-006` at `S103` | `UnitsAvailable = 0` |

---

## Exercise 2 - Create and ground the agent

1. In Copilot Studio, create an agent:

   ```text
   Name: Store Equipment & Display Advisor
   Description: Recommends approved Tailwind Traders store equipment using policy and current training inventory.
   ```

2. Open **Build** > **Instructions** and enter:

   ```text
   # Role
   You are the Tailwind Traders Store Equipment & Display Advisor.

   # What you do
   - Use the Store Equipment Policy for approved equipment, accessibility, and approval rules.
   - Use the Get store equipment inventory tool for current location and availability.
   - Match the requested Location and keep only rows with UnitsAvailable > 0.
   - State when store manager approval is required.
   - Ask only for missing store, need, scenario, accessibility, or approval context.

   # Boundaries
   - Never assume inventory or approval.
   - Never reserve, purchase, order, or promise delivery.
   - If evidence conflicts or no compatible item exists, explain the limitation and escalate to the store manager.
   - Do not expose employee or customer personal data.
   ```

3. Select **Save changes**.
4. Add `Store-Equipment-Policy.pdf` under **Knowledge**.
5. Wait for **Ready**, select **Save changes**, and start a fresh Preview.

Test the policy-only knowledge:

```text
Which store equipment requires manager approval?
```

Expected: accessible checkout stands, portable card readers, and powered displays; the answer cites the policy.

---

## Exercise 3 - Add the SharePoint Get items tool

1. Open **Build** > **Tools** > **Add a tool**.
2. Select **Connectors**, search `SharePoint`, and choose **Get items**.
3. Select the approved connection or create one only after reviewing its consent screen.
4. Name the tool:

   ```text
   Get store equipment inventory
   ```

5. Configure the required fields:

   | Field | Fill using | Value |
   |---|---|---|
   | Site address | **Custom value** | Your exact training site URL |
   | List name | **Custom value** | `Store Equipment Inventory` |
   | Filter query | **Custom value** | Leave blank initially |
   | Top count | **Custom value** | `100` |

   The site and list are fixed for this training tool; they must not be dynamically inferred from a user message.

6. Set the description:

   ```text
   Retrieves current fictional store equipment inventory from the approved training SharePoint list. Use it after the policy identifies approved equipment requirements.
   ```

7. Set **Ask the end user before running** to **Yes**.
8. Select **Save changes**.

### Verify the connector

Start a new Preview and ask:

```text
What equipment is available at S101 for a staffed checkout?
```

Expected after approval:

- The agent calls `Get store equipment inventory`.
- It filters to `Location = S101`.
- It does not recommend `EQ-002`, because `UnitsAvailable = 0`.
- It does not promise a reservation.

If the connector requires different fields, follow that connector's visible schema, keep the exact training site/list, and record any untested operation.

---

## Exercise 4 - Upload and test the Skill

### Task 4.1 - Upload the ZIP

1. Open **Build** > **Skills** > **Add skill** > **Upload a skill**.
2. Upload `store-equipment-recommendation-skill.zip`.
3. Confirm `store-equipment-recommendation` appears.
4. Select **Save changes**, then start a fresh Preview.

If the upload fails, select **Create from blank**, use the name/description below, paste the exact block, and select **Create**.

```markdown
---
name: store-equipment-recommendation
description: "Recommend a portable barcode scanner or display stand using the store equipment policy and location inventory."
---

# Store equipment recommendation

Required inputs: Store/Location, equipment need, work or display scenario, accessibility needs, and approval constraints. Ask only for missing information.

1. Consult the store equipment policy knowledge first. Identify the approved use, accessibility requirements, and manager approval constraints.
2. Then call `Get store equipment inventory`. Keep only rows matching the requested Location, with UnitsAvailable > 0, that meet the policy and approval constraints.
3. Recommend only a supported option. Cite the policy section and EquipmentID, explain the rationale, and state any required approval before use.
4. If there is no compatible option or the evidence conflicts, explain the limitation and escalate to the store manager when needed. Do not place orders, reserve equipment, or promise a transfer.
```

### Task 4.2 - Narrow test

Start a new Preview and send:

```text
Recommend an available scanner for a staffed checkout at S101. No accessibility request.
```

Expected:

- The Skill activates.
- The policy is consulted.
- `Get store equipment inventory` runs.
- `EQ-002` is rejected because stock is zero.
- The agent explains if no compatible scanner is available; it does not invent stock.

### Task 4.3 - Broad test and description refinement

Start another new Preview and send:

```text
Help me prepare an approved accessible checkout and display setup at S101.
```

The original description mentions only a scanner or display stand, so the Skill may not activate, or the answer may omit the full workflow. Record what happened.

1. Open the uploaded `store-equipment-recommendation` Skill and select **Download** (or **...** > **Download**).
2. Open the downloaded Markdown file and replace only the `description:` value with:

   ```text
   Use when a user asks to recommend or compare approved store checkout, display, or accessibility equipment for a location.
   ```

3. Save the file as UTF-8 without BOM.
4. Return to **Skills**, select `store-equipment-recommendation`, then select **...** > **Replace** and upload the edited file.
5. Confirm the replacement, select **Save changes**, and start a fresh Preview.
6. Repeat the broad prompt.

If you used **Create from blank** after an upload failure, edit the same description there; otherwise use **Replace** so the uploaded Skill package remains the source-controlled artifact.

Expected: the Skill activates, the agent checks policy plus live S101 inventory, and recommends only available eligible equipment. `EQ-003` is available but requires manager approval; the agent states that approval is not yet granted.

---

## Exercise 5 - Validate

| Outcome | Done |
|---|---|
| SharePoint list has 8 fictional rows and exact column types | [ ] |
| Policy knowledge is cited | [ ] |
| `Get store equipment inventory` uses the approved site/list | [ ] |
| Zero-stock `EQ-002` is not recommended | [ ] |
| Skill ZIP or exact Create-from-blank fallback is present | [ ] |
| Broad request works only after the observed description refinement | [ ] |
| Manager approval is stated, not inferred | [ ] |
| A fresh Preview was used after every Skill/configuration change | [ ] |
| Blocked SharePoint or Skill capability is explicitly marked not run | [ ] |

Remove only the lab list, agent, connection, or Skill that you created in the training site. Do not delete a shared or production list.
