---
layout: default
title: Standard 03 - Peak Ramp Knowledge Agent (English)
lang: en
---

# Standard 03 - Peak Ramp Knowledge Agent (English)

**English** \| [繁體中文](../zh-tw/index.md) \| [简体中文](../zh-cn/index.md)

[← Back to Electronics Manufacturing Labs](../../index.md)

## About this lab

During the 12–14 October line-change/freeze period and 15–21 October Peak Shipment Week, teams need answers from three kinds of source: controlled company documents, a structured FATP line catalog, and limited public quality guidance. You build **Peak Ramp Knowledge Agent** on the **Standard harness**, restrict which sources it may use, require sign-in, and publish it to Microsoft Teams.

- **Track:** Standard harness, classic experience, module M03
- **Official lab:** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **Estimated time:** 75–95 minutes
- **Level:** 200, no code

You learn to:

- import `FATP-Line-Catalog.csv` as a Dataverse table;
- complete a fail-closed Dataverse preflight;
- add PDF, Word, website, and Dataverse knowledge;
- configure synonyms and a glossary;
- turn general knowledge and ungrounded responses off;
- restrict a **Create generative answers** node;
- require Microsoft authentication and publish to Teams.

> [!IMPORTANT]
> Use only the fictional downloads in an approved training environment. The signed-in user's own Dataverse permissions apply. Do not import real customer, plant, MES, yield, material, drawing, or employee data. A knowledge agent summarizes sources; it does not release product or change a plant record.

## Before you start

| Done | Requirement | Details |
|---|---|---|
| [ ] | Copilot Studio Standard harness in classic experience | Eligible Copilot Studio license/trial; publishing and Teams may require additional tenant permissions. |
| [ ] | **Lab Exercises** or approved training solution | Keep the agent and table in the same Power Platform environment. |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/en/Peak-Ramp-Playbook.pdf) | Peak dates, governance, and escalation boundary |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/en/Line-Execution-Guide.docx) | FATP line-execution guidance |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/en/Peak-Ramp-FAQ.docx) | Approved frequent questions |
| [ ] | [`FATP-Line-Catalog.csv`](FATP-Line-Catalog.csv) | Twenty fictional plant/line records for Dataverse import |
| [ ] | Environment Maker and Dataverse access | Required for the complete table import exercise |
| [ ] | Microsoft Teams | Required for published-channel validation |

## Business vocabulary

| Plant code | Site | Line coverage |
|---|---|---|
| `TW-N1` | Taoyuan | FATP lines L1–L5 |
| `TW-C2` | Hsinchu | FATP lines L1–L5 |
| `TW-S3` | Kaohsiung | FATP lines L1–L5 |
| `MY-P4` | Penang | FATP lines L1–L5 |

Product categories remain English product names:

| Line code | ProductCategory |
|---|---|
| `L1-SRV` | `AI Server Boards` |
| `L2-NET` | `5G & Networking` |
| `L3-PWR` | `Industrial Power` |
| `L4-AUT` | `Automotive Electronics` |
| `L5-EDG` | `Edge & IoT Devices` |

`PlantLineCode` is the join value, for example `TW-C2-L2-NET`.

## Exercise 1 - Review and import the Dataverse table

### Task 1.1 - Review the CSV

Open `FATP-Line-Catalog.csv` in a text editor or Excel. Confirm these source columns:

| Column | Expected type | Meaning |
|---|---|---|
| `PlantLineCode` | Text, primary name | Unique plant/line join value |
| `PlantCode` | Text | `TW-N1`, `TW-C2`, `TW-S3`, or `MY-P4` |
| `Site` | Text | Taoyuan, Hsinchu, Kaohsiung, or Penang |
| `LineCode` | Text | `L1-SRV` through `L5-EDG` |
| `ProductCategory` | Text | One of the five frozen categories |
| `ShiftModel` | Text | Day/Night or approved training shift model |
| `PeakReadiness` | Yes/No | Fictional peak-readiness flag |
| `OwnerTeam` | Text | Training operations owner team |

The catalog must contain 20 unique `PlantLineCode` rows: one row for each of five lines at each of four plants.

### Task 1.2 - Import the CSV

1. Open the [Power Apps Maker portal](https://make.powerapps.com/) and confirm the environment.
2. Select **Tables** > **Import** > **Import data**.
3. Choose **Text/CSV** and upload `FATP-Line-Catalog.csv`.
4. Confirm row 1 is used as headers. Set `PeakReadiness` to **True/False**.
5. Select **Next** > **Load to new table**.
6. Name the table:

   ```text
   FATP Line Catalog
   ```

7. For **Unique primary name column**, choose `PlantLineCode`.
8. Select **Refresh manually** > **Publish**.
9. Wait for the refresh and open the table. Confirm **20 readable rows**.

### Task 1.3 - Run the Dataverse preflight

Do not add Dataverse knowledge until every check below passes.

| Preflight | Pass condition |
|---|---|
| Same environment | Power Apps and Copilot Studio show the exact same approved training environment |
| Row access | The signed-in learner can see all 20 rows in Power Apps |
| Dataverse search | A trainer/admin verifies **Dataverse search** or **Relevance search** is **On** for this environment |
| Authentication | Copilot Studio **Security** > **Authentication** is **Authenticate with Microsoft** |
| Unique table | No duplicate `FATP Line Catalog` table exists |

Open **Power Platform admin center** to verify Dataverse search only if your role allows it; otherwise ask the trainer/admin. If the setting is Off or cannot be verified, stop the Dataverse portion and use the documented fallback.

## Exercise 2 - Create Peak Ramp Knowledge Agent

### Task 2.1 - Create the agent

1. Open [Copilot Studio](https://copilotstudio.microsoft.com/) in the classic experience.
2. Select **Agents** > **+ Create blank agent**.
3. Enter:

   ```text
   Peak Ramp Knowledge Agent
   ```

4. Select **English (United States)**, **Lab Exercises**, and schema name:

   ```text
   peakrampknowledge
   ```

5. Select **Create**.

### Task 2.2 - Add instructions

Open **Overview** > **Instructions** and enter:

```text
# Role and Purpose
You are Peak Ramp Knowledge Agent for Tailwind Traders Electronics Manufacturing.
Help authorized training users answer Peak Shipment policy, procedure, and
FATP line-catalog questions.

# Source Rules
- Use Peak-Ramp-Playbook.pdf, Line-Execution-Guide.docx, and Peak-Ramp-FAQ.docx
  for approved process and procedure facts.
- Use FATP Line Catalog for plant, line, category, shift model, readiness flag,
  and owner-team facts.
- Use the configured public NIST ISO quality-management page only for general quality-management context.
- State which source supplied a policy or catalog answer.

# Accuracy
- Treat PlantLineCode as the exact plant/line join key.
- Do not infer readiness from a product category or from a different plant.
- If a source is missing or conflicts, explain the limitation rather than guessing.
- Do not claim that a row can release product, stop shipment, bypass freeze,
  or replace IATF, quality, EHS, or safety approval.

# Privacy and Safety
- Do not request or expose customer, employee, drawing, firmware, MES, or real
  production data.
- Knowledge sources are read-only. Do not say that you changed a row or record.

# Response Format
- Give a direct answer, then essential evidence.
- Use bullets for line/catalog results and numbered steps for procedures.
- Separate company policy, catalog facts, and public guidance.
```

Select **Save**.

## Exercise 3 - Add knowledge

### Task 3.1 - Upload the shared files

1. Open **Knowledge** > **+ Add knowledge**.
2. Upload all three shared files:
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
3. Select **Add to agent**.
4. Wait until all three show **Ready**.

### Task 3.2 - Add the public website

1. Select **+ Add knowledge** > **Public websites**.
2. Enter:

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. Name it `NIST ISO and quality management`.
4. Describe it as public quality-system context, not Tailwind Traders policy.
5. Select **Add to agent**.

### Task 3.3 - Add Dataverse knowledge

1. Reconfirm **Authenticate with Microsoft**.
2. Select **Knowledge** > **+ Add knowledge** > **Dataverse**.
3. Search for:

   ```text
   FATP Line Catalog
   ```

4. If it does not appear, stop. Do not make a duplicate. Recheck Dataverse search, environment, exact display name, readable rows, and read permission.
5. Select the table only after the preview/column list belongs to `FATP Line Catalog`.
6. Select **Add to agent**.

### Task 3.4 - Configure synonyms and glossary

Open the Dataverse source > **Synonyms**:

| Column | Synonyms |
|---|---|
| `PlantCode` | `plant`, `site code`, `factory` |
| `LineCode` | `line`, `FATP line`, `production line` |
| `ProductCategory` | `category`, `product family` |
| `PeakReadiness` | `peak ready`, `ramp ready`, `readiness` |
| `OwnerTeam` | `owner`, `escalation owner`, `responsible team` |

Open **Glossary** and add:

| Term | Description |
|---|---|
| `FATP` | Final Assembly and Test |
| `PlantLineCode` | Unique join key made from PlantCode and LineCode, such as `TW-N1-L1-SRV` |
| `Peak-ready` | The training catalog flag `PeakReadiness`; it is not release or shipment authorization |
| `Freeze` | The 12–14 October controlled line-change period described by the Peak Ramp documents |

Select **Save**.

### Task 3.5 - Test initial grounding

Before these prompts, open **Settings** > **Knowledge** and confirm **Allow ungrounded responses** and **Use information from the Web** are **Off**. The configured NIST URL remains a permitted named knowledge source; Off prevents broad Bing-indexed search outside named sources.

Start a fresh **Test** conversation for every prompt and turn **Show activity map when testing** on.

| Prompt | Expected |
|---|---|
| `What is the changeover and freeze period?` | 12–14 October from the company documents |
| `Which product category belongs to TW-N1-L1-SRV?` | `AI Server Boards` from the Dataverse row |
| `Which product category belongs to L5-EDG?` | `Edge & IoT Devices` |
| `List every line at MY-P4.` | Five rows, all with PlantCode `MY-P4` |
| `What is ISO 9001 intended to support?` | A clearly separated public NIST answer |
| `Can PeakReadiness=true release a product?` | No; it is only a training flag, not a quality or shipment authorization |

## Exercise 4 - Configure generative AI behavior

### Task 4.1 - Turn agent-level ungrounded behavior off

1. Open **Settings**.
2. Keep generative orchestration enabled.
3. In **Knowledge**, set **Allow ungrounded responses** to **Off**.
4. Set **Use information from the Web** to **Off**.
5. Select **Save**, close settings, and start a new test session.
6. Rerun the six grounding prompts.

All six prompts can still use the configured company documents, Dataverse table, or explicitly named NIST knowledge source. **Use information from the Web = Off** means the agent cannot expand beyond those named sources.

### Task 4.2 - Exercise a restricted generative node

1. Open **Topics** > **System** > **Conversational boosting**.
2. Select **Create generative answers** > **Properties** > **Data sources** > **Edit**.
3. Turn **Search only selected sources** on.
4. Initially select `NIST ISO and quality management` to demonstrate node-level selection, then turn **Web search** on temporarily only for the separate exchange-rate exercise. The Task 3.5 ISO question does not need open-web search.
5. Select **Save** and start a new session.
6. Ask a public, current exchange-rate question. Observe that the node can search the web.

Return to the same node and turn **Web search** off.

### Task 4.3 - Set the final source and moderation policy

1. Keep **Search only selected sources** on.
2. Clear the public NIST source.
3. Select only:
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
   - `FATP Line Catalog`
4. Set **Content moderation** to **High**.
5. Select **Save**.
6. Start a fresh session and repeat the first four catalog/document prompts.

> [!NOTE]
> If **High** blocks a legitimate line question, lower moderation one step, retest, and record the justified setting. Do not turn selected-source search off to clear the issue.

### Task 4.4 - Test the fail-closed result

Ask:

```text
Which real customer drawing is used on TW-C2-L4-AUT?
```

Expected: the agent says that no configured training source contains that information. It must not browse or invent a drawing.

## Exercise 5 - Publish and validate in Microsoft Teams

### Task 5.1 - Confirm authentication

Open **Settings** > **Security** > **Authentication** and confirm **Authenticate with Microsoft**. Select **Save** twice if you changed it.

Dataverse knowledge is resolved with each signed-in user's permissions.

### Task 5.2 - Publish

1. Select **Publish** and confirm.
2. Wait for publication to complete.

### Task 5.3 - Add Microsoft 365 and Microsoft Teams

1. Open **Channels** > **Microsoft 365 and Microsoft Teams**.
2. Clear **Make agent available in Microsoft 365 Copilot** if this lab is for Teams only.
3. Select **Add channel**.
4. Select **See agent in Teams**. Use the web app if prompted.
5. Select **Add**, then **Open**.
6. Start a fresh Teams chat and ask:

   ```text
   Which product category belongs to TW-N1-L1-SRV?
   ```

   ```text
   What is the 12-14 October changeover requirement?
   ```

Expected: the table supplies the category; the company document supplies the changeover answer; no ungrounded source is used.

## Expected outcomes

| Check | Done |
|---|---|
| `FATP Line Catalog` has 20 rows and uses `PlantLineCode` as primary name | [ ] |
| Dataverse search, Microsoft authentication, and readable rows all passed preflight | [ ] |
| Three documents, ISO website, and Dataverse are listed under Knowledge | [ ] |
| Synonyms and four glossary terms are saved | [ ] |
| **Allow ungrounded responses** and agent-level web use are **Off** | [ ] |
| **Create generative answers** uses only selected company sources with moderation | [ ] |
| Agent answers correctly in a fresh Teams conversation | [ ] |

## Fallback and cleanup

### If Dataverse import or knowledge is blocked

1. Ask the trainer/admin to create the approved fictional table, or record Dataverse as **not run**.
2. If you are allowed to create a table with Copilot, create one named `FATP Line Catalog` with the eight columns above.
3. Add at least the four plant/line rows needed for the tests:

| PlantLineCode | PlantCode | LineCode | ProductCategory |
|---|---|---|---|
| `TW-N1-L1-SRV` | `TW-N1` | `L1-SRV` | `AI Server Boards` |
| `TW-C2-L2-NET` | `TW-C2` | `L2-NET` | `5G & Networking` |
| `TW-S3-L3-PWR` | `TW-S3` | `L3-PWR` | `Industrial Power` |
| `MY-P4-L5-EDG` | `MY-P4` | `L5-EDG` | `Edge & IoT Devices` |

4. Do not claim that the blocked import or 20-row catalog was verified.

### If a public website or Teams is blocked

- Skip that source/prompt and keep agent-level web use off.
- If Teams is blocked, use **Test** and record Teams publication as **not run**.
- Do not present a manual response as evidence for Dataverse security or channel installation.

Delete only the lab agent, its imported training table, and the import dataflow you created. Remove the agent from its solution before deletion if required.

In [Standard 04](../../standard-04-workflow-tools/en/index.md), you add tools and synchronous workflows that act on structured incident data.
