---
layout: default
title: Copilot 02 - Test Fixture and ESD Advisor (English)
lang: en
---

# Copilot 02 - Test Fixture & ESD Advisor (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

You create **Test Fixture & ESD Advisor** on the **Microsoft Copilot harness**. It combines:

- policy from `Fixture-and-ESD-Policy.pdf`;
- current fictional inventory in a SharePoint list;
- the SharePoint **Get items** connector;
- the uploaded `fixture-recommendation-skill.zip`.

You verify a narrow request, try a broader setup request, and refine only the Skill description with **Replace** after observing its activation behavior.

- **Official lab:** [Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Estimated time:** 75–95 minutes
- **Level:** 200

> [!IMPORTANT]
> This advisor can recommend training equipment only. It cannot reserve, order, transfer, certify, commission, release, or promise equipment. Real fixture, ESD, quality, EHS, and accessibility decisions remain with approved plant personnel. Do not read a production SharePoint list.

## Before you start

| Done | Requirement |
|---|---|
| [ ] | Microsoft Copilot harness, new experience, and Copilot Credits |
| [ ] | Training SharePoint site where you can create and read a list |
| [ ] | Permission to add SharePoint **Get items** |
| [ ] | Permission to upload and replace a Skill |
| [ ] | [`Fixture-and-ESD-Policy.pdf`](Fixture-and-ESD-Policy.pdf) |
| [ ] | [`Plant-Fixture-Inventory.csv`](Plant-Fixture-Inventory.csv) |
| [ ] | [`fixture-recommendation-skill.zip`](fixture-recommendation-skill.zip) |

If SharePoint or Skill access is blocked, keep only the policy-grounded conversation path, use the explicit fallback, and record the blocked portion as **not run**.

## Exercise 1 - Create the SharePoint inventory

### Task 1.1 - Create the list from CSV

1. Open [Microsoft 365](https://www.microsoft365.com/) > **SharePoint**.
2. Open the exact approved training site.
3. Select **New** > **List** > **From CSV**.
4. Upload `Plant-Fixture-Inventory.csv`.
5. Name the list:

   ```text
   Plant Fixture Inventory
   ```

6. Confirm or set these columns:

| Column | Type |
|---|---|
| `EquipmentID` | Single line of text |
| `EquipmentName` | Single line of text |
| `EquipmentType` | Single line of text |
| `PlantCode` | Single line of text |
| `LineCode` | Single line of text |
| `Location` | Single line of text |
| `UnitsAvailable` | Number |
| `QualityApprovalRequired` | Yes/No |
| `SafetyApprovalRequired` | Yes/No |
| `AccessibilityNotes` | Multiple lines of text |
| `SafetyNotes` | Multiple lines of text |

7. Select **Create**.
8. Open the completed list and record the exact row count in your lab notes.
9. Copy the exact training site URL and the list name. Do not allow the agent to infer either value.

### Task 1.2 - Verify the inventory rules

Confirm that the list contains:

- at least one row with `UnitsAvailable = 0`;
- at least one row with a quality or safety approval flag;
- only the approved plant codes in `PlantCode`: `TW-N1`, `TW-C2`, `TW-S3`, `MY-P4`;
- `Location` contains a physical fixture/ESD area such as `SMT ESD cabinet`, not a plant code.

Do not "fix" zero-stock or approval-flag rows. They are test fixtures for safe recommendation behavior.

## Exercise 2 - Create and ground the agent

1. Create:

   ```text
   Name: Test Fixture & ESD Advisor
   Description: Recommends approved training fixtures and ESD controls from policy and current plant inventory.
   ```

2. Open **Build** > **Instructions** and enter:

   ```text
   # Role
   You are the Tailwind Traders Test Fixture & ESD Advisor.

   # Source Order
   - Consult Fixture-and-ESD-Policy.pdf first for permitted use, compatibility,
     safety, ESD, quality, and accessibility constraints.
   - Then use "Get plant fixture inventory" for current fictional availability.
   - Match the requested PlantCode and, when supplied, LineCode exactly; keep only UnitsAvailable > 0.

   # Recommendation
   - Collect only missing Plant, fixture/ESD need, line/product/scenario,
     safety, and accessibility context.
   - Cite the policy and EquipmentID.
   - State every required quality or safety approval as not yet granted
     unless a configured source explicitly confirms it.

   # Boundaries
   - Never order, reserve, transfer, commission, or promise equipment.
   - Do not override ESD, EHS, quality, IATF, or customer controls.
   - If evidence conflicts, no matching item has stock, or approval is missing,
     explain the limitation and direct the user to the approved plant owner.
   - Do not expose customer, employee, drawing, or production data.
   ```

3. Select **Save changes**.
4. Add `Fixture-and-ESD-Policy.pdf` as knowledge.
5. Wait for **Ready**, select **Save changes**, and start a fresh Preview.

Ask:

```text
Which fixture and ESD conditions require quality or safety approval?
```

Expected: a policy-cited answer with no inventory claim.

## Exercise 3 - Add Get items with fixed Custom values

1. Open **Build** > **Tools** > **Add a tool**.
2. Select **Connectors** > **SharePoint** > **Get items**.
3. Choose or create the approved connection only after reading the consent screen.
4. Name the tool:

   ```text
   Get plant fixture inventory
   ```

5. Configure the fixed fields:

| Field | Fill using | Value |
|---|---|---|
| Site address | **Custom value** | Your exact approved training site URL |
| List name | **Custom value** | `Plant Fixture Inventory` |
| Filter query | **Custom value** | Leave blank for the initial lab |
| Top count | **Custom value** | `100` |

The Site and List values must be fixed by Custom values. The user must not be able to redirect the connector by naming another site or list.

6. Tool description:

   ```text
   Retrieves current fictional fixture and ESD inventory from the exact approved
   Plant Fixture Inventory list. Use only after policy requirements are known.
   ```

7. Set **Ask the end user before running** to **Yes**.
8. Select **Save changes**, then start a new Preview.

Test:

```text
What fixture and ESD equipment is available at TW-N1 for an AI server board test station?
```

Expected after confirmation:

- policy is consulted;
- `Get plant fixture inventory` runs;
- results are limited to `PlantCode = TW-N1` and the supplied `LineCode`;
- rows with `UnitsAvailable = 0` are excluded;
- required quality or safety approvals are stated;
- no reservation or promise is made.

## Exercise 4 - Add and test the Skill

### Task 4.1 - Upload the ZIP

1. Open **Build** > **Skills** > **Add skill** > **Upload a skill**.
2. Upload `fixture-recommendation-skill.zip`.
3. Confirm `fixture-recommendation` appears.
4. Select **Save changes** and start a fresh Preview.

If upload is blocked but **Create from blank** is allowed, create the Skill with this name, description, and exact body:

```markdown
---
name: fixture-recommendation
description: "Recommend an approved plant fixture or ESD option using the fixture policy and plant inventory."
---

# Fixture recommendation

Required inputs: Plant/Line, fixture or ESD need, product/line scenario, safety requirements, and accessibility requirements. Ask only for missing information.

1. Read `Fixture-and-ESD-Policy.pdf` first. Identify the approved EquipmentType, compatibility, ESD, safety, and accessibility rules before considering inventory.
2. Call `Get plant fixture inventory`. Match the requested PlantCode and LineCode where one is provided, and keep only rows with UnitsAvailable > 0.
3. Apply QualityApprovalRequired and SafetyApprovalRequired. If an approval is pending, report it as a condition; never treat it as granted.
4. Recommend only an option supported by the policy and inventory. Cite the EquipmentID and the policy section, and explain the product/line fit.
5. If no compatible option exists or the evidence conflicts, explain the limitation and request only the missing fact. Do not order, reserve, substitute another plant, or promise availability.
```

### Task 4.2 - Narrow test

Start a new Preview and send:

```text
Recommend an available ESD grounding test station at TW-N1, LineCode N1-SMT-01. No accessibility request.
```

Expected:

- the Skill activates;
- policy is consulted before inventory;
- the exact `PlantCode` and `LineCode` are matched;
- zero-stock rows are not recommended;
- `FIX-002` is cited because the row has `UnitsAvailable = 5` and the stated compatibility;
- required Safety approval is stated;
- nothing is reserved or promised.

### Task 4.3 - Broad test, then Replace

Start another fresh Preview:

```text
Help me prepare an approved fixture and ESD setup for a 5G connector AOI run at TW-C2, LineCode C2-AOI-01. The released setup sheet and current board revision require the 5G connector AOI fixture; provide seated access and request the pending quality approval.
```

The initial description names only an ESD grounding verifier or test fixture, so the Skill may not activate for the full setup request. Record the actual behavior.

1. Open `fixture-recommendation`.
2. Select **Download**.
3. Open the Markdown file and change only the `description:` line to:

   ```text
   description: "Use when a user asks to recommend or compare approved test fixture, ESD, line setup, product scenario, safety, or accessibility equipment for a FATP plant."
   ```

4. Save as UTF-8 without BOM.
5. Return to **Skills** > `fixture-recommendation` > **...** > **Replace**.
6. Upload the edited Markdown, confirm the replacement, and select **Save changes**.
7. Start a fresh Preview and repeat the broad request.

Expected: the Skill activates, policy is consulted, live inventory is filtered by exact `PlantCode`/`LineCode` and positive units, and `FIX-004` is cited with its required quality approval.

If you used **Create from blank**, edit the same description there. Otherwise use **Replace** so the uploaded artifact remains the source-controlled Skill.

## Exercise 5 - Validate

| Outcome | Done |
|---|---|
| SharePoint list is in the approved training site with the listed columns | [ ] |
| `Fixture-and-ESD-Policy.pdf` is cited | [ ] |
| `Get plant fixture inventory` fixes Site and List by Custom value | [ ] |
| Exact `PlantCode`/`LineCode` and `UnitsAvailable > 0` are enforced | [ ] |
| Quality and safety approval requirements are not inferred or granted | [ ] |
| Skill ZIP or exact Create-from-blank fallback is present | [ ] |
| Narrow request succeeds before broad description refinement | [ ] |
| Broad request succeeds after one observed **Replace** change | [ ] |
| Every change is followed by Save and a fresh Preview | [ ] |

## Fallback and cleanup

If SharePoint Get items is blocked, test the policy-only questions and mark live inventory as **not run**. If Skill upload is blocked but **Create from blank** is allowed, paste the exact fallback and mark ZIP upload **not run**. If neither is available, record both capability checks as **not run**; do not manually fabricate an `EquipmentID` response.

Delete only the lab list, agent, tool reference, Skill, and training connection that you created. Never delete a shared or production SharePoint list.
