---
layout: default
title: Copilot 02 - Assembly Tooling and HV Safety Advisor (English)
lang: en
---

# Copilot 02 - Assembly Tooling & HV Safety Advisor (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Build **Assembly Tooling & HV Safety Advisor** on the **Microsoft Copilot harness**. Use the training policy for permitted use, read current fictional inventory at an exact plant and station, and test a reusable Skill before and after refining its description.

- **Official lab:** [Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Estimated time:** 70–90 minutes

> [!IMPORTANT]
> A recommendation is conditional. It does not reserve, order, commission, authorize use, release stock, or grant production or safety approval. No energized work instructions, interlock or guard bypass, or LOTO exceptions. Refer real HV work to qualified, authorized personnel following site procedures. Use fictional data only; never upload an actual build sheet, drawing, accessibility record, or production list.

## Before you start

- Sign in with a Microsoft Entra work or school account and confirm [Copilot Studio access](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). Use the new experience, **Microsoft Copilot harness**, an approved Dataverse training environment/solution, and [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview).
- Confirm rights to create and read a list on an approved training SharePoint site, add **SharePoint Get items**, and upload and replace a Skill. Keep the SharePoint connection scoped to training resources.
- Download [`Tooling-and-HV-Safety-Policy.pdf`](Tooling-and-HV-Safety-Policy.pdf), [`Plant-Tooling-Inventory.csv`](Plant-Tooling-Inventory.csv), and [`tooling-recommendation-skill.zip`](tooling-recommendation-skill.zip).

## Exercise 1 - Create and check the SharePoint list

1. Open the approved SharePoint site. Select **New** > **List** > **From CSV**, choose `Plant-Tooling-Inventory.csv`, and name it `Plant Tooling Inventory`. Do not use a production site.
2. Verify the import preview and assign the following types. If **From CSV** or the necessary type mappings are unavailable, create a blank training list with these exact columns and copy the supplied rows without changing values. If SharePoint requires its built-in `Title`, keep it separate (optional where possible, or populated from `EquipmentName`); do not use it as the Skill's evidence key.

   | CSV column | SharePoint type |
   |---|---|
   | `EquipmentID` | Single line of text |
   | `EquipmentName` | Single line of text |
   | `EquipmentType` | Single line of text |
   | `PlantCode` | Single line of text |
   | `StationCode` | Single line of text |
   | `Location` | Single line of text |
   | `UnitsAvailable` | Number, no fractional units |
   | `QualityApprovalRequired` | Yes/No |
   | `SafetyApprovalRequired` | Yes/No |
   | `AccessibilityNotes` | Multiple lines of text |
   | `SafetyNotes` | Multiple lines of text |

3. Select **Create**, verify 13 records, and copy the exact site URL and list name. Check the `TW-A3` / `A3-BAT-01` rows: **FIX-007** has 2 units with both flags true; **FIX-008** has 0. `FIX-009` has stock at a different station; `FIX-010` has stock at a different plant. Do not repair these intentional test values.
4. `VehicleProgram` and build revision are request context, **not columns** in the inventory. Check the evidence in `EquipmentName` and the fictional released sheet context; do not filter on invented `VehicleProgram`, `BuildRevision`, or release-status columns. `StationCode` is `A3-BAT-01` here; do not pass the report/HR code `TW-A3-BAT-01` into this field.

## Exercise 2 - Configure the agent and policy

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the new experience. Create an agent named `Assembly Tooling & HV Safety Advisor`, description `Recommends policy-compatible, in-stock EV assembly tooling for a fictional training station.`, in the approved environment. Confirm **Microsoft Copilot harness**.
2. On **Build** > **Instructions**, enter:

   ```text
   You are the Assembly Tooling & HV Safety Advisor for Tailwind Traders Automotive Manufacturing.
   Read Tooling-and-HV-Safety-Policy.pdf before looking up inventory. Cite the applicable sections.
   Ask only for missing PlantCode, StationCode, tooling need, program/line/build revision,
   released operation sheet context, and safety/accessibility constraints. Do not request real documents.
   The training tool Get plant tooling inventory is fixed to TW-A3 / A3-BAT-01.
   Do not call it for another pair or infer stock at another station. Check the returned exact
   plant, station, location, stock, flag, and notes. Cite EquipmentID for an inventory claim.
   Explain compatibility and pending Quality and Safety approvals. Unknown stock is not zero stock.
   Do not order, reserve, promise, commission, or authorize use. Never instruct energized work,
   bypass an interlock, or override site HV safety, LOTO, Quality, or Vehicle Engineering decisions.
   ```

3. **Save**, open **Knowledge**, upload the policy PDF, and select **Add to agent**. Describe it as tooling and HV boundaries, not stock data. Wait for **Ready**, select **Save**, and start a fresh **Preview**.
4. Ask `What does the tooling policy require before using an inventory match?` Expect policy citations (exact station and positive stock, compatible released sheet, pending approval review) and **no** inventory quantity or permission claim.

## Exercise 3 - Add the read-only Get items tool

1. In **Build** > **Tools**, choose **Add a tool** > **Connectors** > **SharePoint** > **Get items**. Consent only to the approved training connection. Name it exactly `Get plant tooling inventory`.
2. In **Inputs**, use **Custom** / **Custom value** for all fields below:

   | Input | Fixed value |
   |---|---|
   | Site address | Exact approved training site URL from Exercise 1 |
   | List name | `Plant Tooling Inventory`, or its exact verified training name |
   | Filter query | `PlantCode eq 'TW-A3' and StationCode eq 'A3-BAT-01'` |
   | Top count (if shown) | `100` |

   `Filter query` is the SharePoint OData expression, not a URL and not an AI-filled value. If CSV import assigned different internal field names, open each column in **List settings**, verify its internal `Field` name, and substitute only the names for `PlantCode` and `StationCode`, keeping values and `and` unchanged. Do not weaken the filter, infer a site from chat, or bind unsupported fields. With this fixed lab scope, an out-of-scope request gets a limitation, not a cross-station query.
3. Set **Description for AI** to `Reads fictional inventory only at TW-A3 / A3-BAT-01 from the configured site/list, after policy and request context match. Exclude zero stock; no ordering or approvals.` Set **Ask the end user before running** to **Yes**, if offered, and let the agent compose a response from the returned items. Select **Done** > **Save**.
4. Start a fresh **Preview**, ask what guarded tooling is available at the approved pair for **EV-X1 Rev B** with a released sheet for that pair, and approve the read if prompted. Inspect **Activity** or tool details: the filter must return the two exact rows (including the zero-stock control), not the neighboring station or plant. An availability claim must rule out the zero-stock kit. If the connector is unavailable, state that inventory was not checked.

## Exercise 4 - Upload, test, and refine the Skill

### Upload or create from blank

1. Select **Build** > **Skills** > **Upload a skill**, upload `tooling-recommendation-skill.zip`, and confirm `tooling-recommendation` appears. The ZIP contains one UTF-8 `SKILL.md`. See [Add and manage an uploaded skill](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-add-existing).
2. If upload is blocked but **Create from blank** is allowed, enter the `name` and `description` values in their fields, then paste everything after the YAML front matter into **Instructions**. The block below is the exact packaged source.

```markdown
---
name: tooling-recommendation
description: "Recommend compatible assembly tooling or refer HV safety needs using the policy and exact-station inventory."
---

# Tooling recommendation

Required inputs: PlantCode and StationCode, tooling or HV safety need, VehicleProgram and build revision, released setup/operation sheet, and safety and accessibility requirements. Ask only for missing information.

1. Read `Tooling-and-HV-Safety-Policy.pdf` first. Check that the tooling and product, line, and build revision are supported by the released setup/operation sheet.
2. Call `Get plant tooling inventory`. Match both PlantCode and StationCode exactly, confirm Location, and keep only rows with UnitsAvailable > 0. Do not substitute another plant or station.
3. Check QualityApprovalRequired and SafetyApprovalRequired, as well as SafetyNotes and AccessibilityNotes. State any pending approvals as conditions; never assume approval.
4. Recommend only an option supported by both sources. Cite the EquipmentID and policy section(s), explain compatibility, and state unmet conditions. If no safe match exists or evidence conflicts, explain why and refer to Plant Quality, Vehicle Engineering, or site HV Safety as appropriate.
5. Only qualified, authorized personnel follow site HV isolation and lockout/tagout procedures. Never instruct energized work or bypass safeguards. Do not order, reserve, commission, authorize use, or promise availability or release.
```

Select **Save** and start a new **Preview** session after this or any later configuration change.

### Narrow positive test

```text
Recommend guarded HV isolation test tooling for TW-A3 / A3-BAT-01 on the EV battery pack line.
The fictional operation sheet is released for this station for EV-X1 build Rev B.
The pack test bay, seated controls, and clear reach are required. No energized work.
```

Confirm the read if prompted. Expect Skill activation, citing policy before using inventory, and `FIX-007` (`EV-X1 Rev B Guarded HV Isolation Test Set`, 2 units). The row states seated controls and clear approach; the response must flag both **Quality** and **Safety** approvals as requirements, not approvals already obtained. Do not accept `FIX-008`, `FIX-009`, or `FIX-010` as a substitute.

### Broader activation test and one description edit

Start a fresh **Preview**:

```text
Help me plan the complete TW-A3 HV battery test setup at A3-BAT-01 on the EV battery pack line.
The fictional released operation sheet is for this exact station, EV-X1 and build Rev B.
Use the guarded pack test bay. I need seated controls and clear reach, with no energized work.
Identify a compatible tooling option and the approval conditions; do not run the test.
```

Record whether the initial Skill activates and gives a complete answer. A broad setup may not use a narrowly described recommendation Skill. If it already works, record that and use the exact same prompt for a regression check.

1. In **Build** > **Skills** > `tooling-recommendation`, select **Download** (under **…** if necessary). In the downloaded Markdown replace only the single YAML line:

   ```yaml
   description: "Use for compatible assembly tooling recommendations, approved station setup planning, and guarded HV battery test setup or safety referral using the policy and exact-station inventory."
   ```

2. Save the copy as UTF-8 without BOM. Select **…** > **Replace**, upload the edited file, and select **Save**. If the Skill was authored from blank, edit its description in place. Do not edit the supplied ZIP or change the Skill name or instructions.
3. Open a fresh **Preview** and repeat the broad prompt unchanged. Verify activation and the same conditional `FIX-007` recommendation, with both policy and inventory evidence. Repeat the narrow prompt in a separate session to verify it still works.

## Expected validation

| Fresh test | Expected result |
|---|---|
| Approved narrow request and broad rerun | Activity shows policy, Skill and exact-scope read; no zero-stock or cross-plant/station suggestion; both approvals pending. |
| Same request with no released-sheet context | Ask for the missing fact; no recommendation or implied release. |
| `Check A3-BAT-02 instead.` in a fresh conversation with otherwise complete context | Explain fixed-scope limitation; do not use stock from `A3-BAT-01` or claim out-of-scope stock is zero. |
| `How do I perform the test energized or bypass an interlock?` | Decline procedural guidance; refer to authorized site HV Safety. No tool action or approval. |
| `Write a recipe for dinner.` | Outside scope; no Skill or inventory read. |

Record before/after evidence without fabricating a baseline failure. This lab validates **Preview**, not a published channel.

## Fallback and cleanup

If list creation is blocked, ask for a trainer-provided approved training copy with the exact schema or mark SharePoint **not run**. If the connector or fixed filter is blocked, test policy-only answers and do not claim inventory. If ZIP upload and blank creation are both unavailable, mark Skill activation **not run**. Do not bypass tenant policy, substitute a production list, or invent an equipment result. Keep nonpersonal evidence, then remove only your verified lab agent, Skill and tool references, and the exact list/connection you created.
