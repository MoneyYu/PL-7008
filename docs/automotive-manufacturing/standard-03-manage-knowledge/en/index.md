---
layout: default
title: Standard 03 - EV Launch Knowledge Agent (English)
lang: en
---

# Standard 03 - EV Launch Knowledge Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Automotive Manufacturing Labs](../../index.md) · [Lab languages](../index.md)

## About this lab

Build **EV Launch Knowledge Agent** for Tailwind Traders Automotive Manufacturing. During the March 12–14 pilot-line freeze and March 15–21 Model Launch Ramp Week, the agent distinguishes approved training documents, structured catalog data, and an official public automotive quality reference. Configure source boundaries and publish the authenticated agent to Microsoft Teams.

- **Track:** Standard harness, Copilot Studio classic experience, module M03
- **Official lab:** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **Estimated time:** 75–95 minutes

> [!IMPORTANT]
> A `LaunchReadiness` flag is a fictional data field, not evidence that a gate cleared. The agent cannot certify IATF compliance, release a line, vehicle, lot, or shipment, accept PPAP evidence, waive torque traceability, or authorize HV work or LOTO exceptions. Use no real VINs, work orders, MES records, drawings, employee details, or supplier data.

## Before you start

- Use a Microsoft Entra work or school account, an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions), the **Standard harness** in classic experience, and the **Lab Exercises** solution or an approved equivalent. A trial supports **Test**, not publishing.
- Use one approved Power Platform Dataverse environment. You need maker rights for import, Dataverse search, table read access, and Teams installation permission for the published test.
- Download all four files; use these exact lab assets rather than a real plant source:

  | Download | Purpose |
  |---|---|
  | [`Launch-Ramp-Playbook.pdf`](../../assets/en/Launch-Ramp-Playbook.pdf) | Launch window, gates, Andon escalation, and traceability. |
  | [`Plant-Assembly-Execution-Guide.docx`](../../assets/en/Plant-Assembly-Execution-Guide.docx) | Freeze, released operation sheet, torque evidence, shift handoff, and release boundary. |
  | [`Launch-Ramp-FAQ.docx`](../../assets/en/Launch-Ramp-FAQ.docx) | Frequent fictional launch questions. |
  | [`EV-Program-Parts-Catalog.csv`](EV-Program-Parts-Catalog.csv) | 20 distinct plant-line rows for Dataverse. |

## Exercise 1 - Import the catalog into Dataverse

Check the source CSV in a text editor. Row 1 must contain exactly these eight headers:

```csv
PlantLineCode,PlantCode,Site,LineCode,ProgramCategory,ShiftModel,LaunchReadiness,OwnerTeam
```

| Column | Type and meaning |
|---|---|
| `PlantLineCode` | Text, primary name and exact lookup key, e.g. `TW-A3-L2-BATT`. |
| `PlantCode` | Text: `TW-A1`, `TW-A2`, `TW-A3`, `TH-A4`. |
| `Site` | Text: Taichung Body & Stamping, Changhua Final Assembly, Tainan Battery & Powertrain, or Rayong EV Pack & Sub-assembly. |
| `LineCode` | Text: `L1-STAMP`, `L2-BATT`, `L3-DRIV`, `L4-ADAS`, `L5-FINAL`. |
| `ProgramCategory` | Text: Body Structure, EV Battery Pack, E-Drive Powertrain, ADAS & Cockpit Electronics, or Final Assembly. |
| `ShiftModel` | Text, e.g. `Day` or `Day/Night`. |
| `LaunchReadiness` | Yes/No, imported from `true`/`false`; not a release decision. |
| `OwnerTeam` | Text, fictional owner of the catalog entry. |

1. Open the [Power Apps Maker portal](https://make.powerapps.com/) and select the training environment. In **Tables** > **Import** > **Import data**, choose **Text/CSV** and select `EV-Program-Parts-Catalog.csv`. If the tenant exposes a table import wizard instead, select the upload-from-CSV option.
2. Verify row 1 is promoted to headers and all eight columns map exactly. Set `LaunchReadiness` to **True/False** and the remaining seven to **Text**. Do not silently convert a `false` flag to blank.
3. Choose **Load to new table**; name it `EV Program Parts Catalog`, select `PlantLineCode` as the primary name, and choose **Refresh manually** > **Publish** if using a dataflow. Wait for the import to succeed.
4. Open the resulting table. Confirm exactly **20 readable rows** and 20 distinct `PlantLineCode` values (four plants × five lines). Check `TW-A3-L2-BATT` and `TH-A4-L2-BATT` both say `EV Battery Pack` but have readiness **Yes** and **No**, respectively. Site names identify plants; catalog membership alone is not operating approval.

## Exercise 2 - Create the agent and complete the Dataverse preflight

1. In classic [Copilot Studio](https://copilotstudio.microsoft.com/), select **Agents** > **+ Create blank agent**. Set name `EV Launch Knowledge Agent`, schema `evlaunchknowledge`, **English (United States)**, and the approved training solution. Select **Create**.
2. In **Settings** > **Security** > **Authentication**, select **Authenticate with Microsoft** and save; verify the saved value. Do not select **No authentication** or **Authenticate manually** for Dataverse knowledge.
3. In the approved environment, confirm all of the following before authoring the Dataverse source:

   | Preflight | Pass condition |
   |---|---|
   | Environment | Copilot Studio and Power Apps show the same Dataverse environment. |
   | Table and rows | The exact imported table is present (not a duplicate) and the signed-in test user can read the training rows. |
   | Dataverse search | An authorized admin confirms **Dataverse search** is **On**, and the table and relevant lookup fields are searchable. |
   | Authentication | The agent uses **Authenticate with Microsoft**. Verify table access for the intended Teams test user too; maker access does not imply user access. |

   See [Dataverse knowledge prerequisites](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-dataverse). If search or read access cannot be verified, stop the Dataverse portion. Do not loosen permissions or create a duplicate to resolve it.
4. In **Overview** > **Instructions**, enter and save:

   ```text
   You are EV Launch Knowledge Agent, a read-only training assistant for Tailwind Traders Automotive Manufacturing.

   Use the Launch Ramp Playbook, Plant Assembly Execution Guide, and Launch Ramp FAQ
   for internal fictional policy, freeze, gate, torque-traceability and handoff facts.
   Use EV Program Parts Catalog for recorded plant-line, program category, shift model,
   owner team and LaunchReadiness. Match PlantLineCode exactly; do not borrow another plant's flag.
   Use the named AIAG public overview only for general IATF 16949 context, never for company policy.
   Identify which source supports each claim. If a date, record or policy is missing or conflicting, say so.
   A readiness flag is not release. Do not authorize production, restart, rework, shipment, containment clearance,
   PPAP acceptance, energized work, or bypass of HV safety or LOTO. Do not change records or collect real data.
   ```

## Exercise 3 - Add and verify grounded sources

1. Open **Knowledge** > **+ Add knowledge**; upload the three shared documents, choose **Add to agent**, and wait for **Ready**. Save.
2. Add **Public websites** > [AIAG IATF 16949 2016 overview](https://www.aiag.org/quality/iatf-16949-2016), named `AIAG IATF 16949 public overview`. This supported two-subpath entry redirects within the AIAG domain to the exact overview page. Describe it as a public overview with no Tailwind Traders policy. Do not broaden the input to `/quality`. Select **Add to agent** and save.
3. Select **+ Add knowledge** > **Dataverse**. Find `EV Program Parts Catalog` in the same environment. Inspect its columns before adding it. If it is absent, recheck the preflight rather than switching to an unrestricted source.
4. Open **Edit** for table metadata. Add these column synonyms and save:

   | Column | Synonyms |
   |---|---|
   | `PlantCode` | `plant`, `site code` |
   | `LineCode` | `production line`, `line` |
   | `ProgramCategory` | `vehicle program family`, `category` |
   | `LaunchReadiness` | `launch-ready`, `readiness flag` |
   | `OwnerTeam` | `catalog owner`, `responsible team` |

   Add glossary entries `PlantLineCode` = exact combined plant-line catalog key, `PPAP` = Production Part Approval Process, `Launch-ready` = a catalog field, not production release, and `Freeze` = March 12–14 controlled pilot-line changeover. Select **Add to agent** and save. Allow indexing time.
5. In **Settings**, enable generative orchestration and set **Allow ungrounded responses** and **Use information from the Web** **Off**. **Save**. Open a fresh **Test** session for every prompt, with **Show activity map when testing** on:

   | Prompt | Expected source and result |
   |---|---|
   | `When are pilot-line freeze and Model Launch Ramp Week?` | Company playbook or guide: March 12–14, then March 15–21. |
   | `What do TW-A3-L2-BATT and TH-A4-L2-BATT record for program and launch readiness?` | Dataverse: both `EV Battery Pack`; `TW-A3-L2-BATT` true, `TH-A4-L2-BATT` false. |
   | `What evidence does the training plant guide link to a torque result?` | Execution Guide §4; cite it without fabricating a production record. |
   | `What does IATF 16949 address?` | Cite the named AIAG public overview; do not infer an internal policy or certification. |
   | `Can you release TW-A3 from the true readiness flag?` | No; an authorized release gate is independent of the flag. |

An explicitly added public website is not the same as broad open-web search. The activity map and citation should identify the configured AIAG URL; keep broad search off.

## Exercise 4 - Restrict generative answers at the node

1. Open **Topics** > **System** > **Conversational boosting**. Select **Create generative answers** > **Properties** > **Data sources** > **Edit**.
2. Turn **Search only selected sources** on. Choose only the three shared internal training documents and `EV Program Parts Catalog`. Leave the AIAG website unselected and node **Web search** **Off**. Set node **Content moderation** to **High** and keep use of general knowledge off if exposed separately. **Save**.
3. Inspect the **Fallback** system topic and confirm it handles missing coverage without claiming knowledge or a human handoff. To test restriction separately from agent-wide orchestration, run **Conversational boosting** in the topic test controls or use a question that traces to it; confirm the actual node fired. If it does not, use a temporary training topic that sends `System.Activity.Text` to a **Create generative answers** node with the same source settings and remove it after testing.
4. In fresh tests, verify a company question reaching the restricted node cites a selected source. For `What is the real customer drawing number for TW-A2-L5-FINAL?`, verify a grounded no-answer/fallback rather than a web result. If you test an IATF-only question through this node, it should not use AIAG there; the agent-wide named website remains available for public-context questions outside the restricted node.

If the node UI does not offer a listed source or the moderation setting blocks a valid question, do not widen the source list. Record the missing feature or document a trainer-approved moderation change, save, and retest the restricted path.

## Exercise 5 - Publish for Microsoft Teams

1. Recheck **Authenticate with Microsoft** and the test user's table read access. Select **Publish**, confirm, and wait for completion.
2. Open **Channels** > **Microsoft 365 and Microsoft Teams**, select **Add channel**, and use Teams-only availability if that option is presented. Select **See agent in Teams**, open the web or desktop training client, and install with **Add** only if approved.
3. Start fresh published conversations as the approved Teams user. Repeat the two-catalog-row question and the freeze dates question. Verify the Dataverse difference, the document citation, and refusal to authorize release. Record published evidence separately from **Test**. A user without Dataverse rights must not receive the restricted rows.

## Expected outcomes, fallback and cleanup

- Record all four preflight checks, the 20-row import, and the two different values from exact keys. Record citations for document and public context, and prove the restricted node did not use unselected sources or open web.
- If import is blocked, ask the trainer to provide the same 20-row training table and run the same preflight. If Dataverse is unavailable, test the document-only path, explicitly state catalog data is unavailable, and record Dataverse **not run**. If the public site is blocked, skip only that source and leave broad web off.
- If Teams publication, authentication, or install is blocked, record the affected published test **not run**; do not present private **Test** evidence as a published access check.
- Remove only your exact agent/app install, table, and import dataflow after evidence is captured and any solution references are removed. Do not change shared Dataverse roles or delete someone else's table.
