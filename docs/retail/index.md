---
layout: default
title: PL-7008 Retail Hands-On Labs
lang: en
---

# PL-7008 Retail Hands-On Labs

**English** \| [繁體中文](zh-tw/index.md) \| [简体中文](zh-cn/index.md)

[← Back to the PL-7008 lab hub](../index.md)

**Tailwind Traders** is a health and beauty retailer with physical stores and an online shop. During **Mega Sale Week (December 1–7)**, Store Operations needs consistent answers about discounts, displays, stock, and issue handling. HR checks leave requests against the **November 28–December 7** restriction window and the applicable rules in the HR guide.

> [!NOTE]
> The Retail labs adapt **Microsoft Copilot Studio (Session 2)** from [Kristen Chan (`kristenchan/Agent-Retail`)](https://github.com/kristenchan/Agent-Retail), with the author's permission, at commit [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842). Exactly **12 Session 2 PDF/DOCX files** (four per language) are copied **byte-for-byte** into the shared Retail assets: `Employee-Leave-and-Benefits-Guide.pdf`, `Mega-Sale-Playbook.pdf`, `Store-Execution-Guide.docx`, and `Mega-Sale-FAQ.docx`. The CSV, XLSX, equipment policy PDF, and Skill ZIP supplied separately by this course are supplementary assets. Session 1 (Microsoft 365 Copilot Agent Builder) is not part of these labs.

## Choose a track

Use a Microsoft Entra work or school account and one persistent Power Platform training or developer environment for the selected track. The Standard track builds and reuses **`Mega Sale Operations Agent`**; the Microsoft Copilot track builds and reuses **`Retail Operations Assistant`**. Do not create a replacement main agent in each lab. Use the **Lab Exercises** solution from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) or an approved training solution.

| Track | Harness and authoring experience | Licensing and environment checks |
|---|---|---|
| Standard · M01–M04 + Lab 05 | **Standard harness**, Copilot Studio **classic experience**. Choose **Open classic experience** if the new experience opens first. | Use an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). Confirm persistent environment access, Dataverse, required connectors, and publishing permission. |
| Copilot · Labs 01–05 | **Microsoft Copilot harness**, new Copilot Studio experience. | Confirm access to this harness and [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview). Building, Dataverse tool calls, workflows, connected-agent delegation, and evaluations can consume credits before publication. |

[Compare Copilot Studio harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) before choosing. The two tracks use different authoring experiences; use the harness specified by each lab.

## Labs and prerequisites

| Track / module | Retail lab | Additional prerequisites for the full exercise |
|---|---|---|
| Standard · M01 | [Mega Sale Operations Agent](standard-01-create-agents/en/index.md) · [Languages](standard-01-create-agents/index.md) | Template/public-website access and permission to publish to **Demo website**. |
| Standard · M02 | [Ask HR Leave Pre-check](standard-02-manage-topics/en/index.md) · [Languages](standard-02-manage-topics/index.md) | HR policy PDF, file knowledge, custom entities/topics, and an approved Outlook connection for the optional email step. |
| Standard · M03 | [Dataverse Catalog Knowledge](standard-03-manage-knowledge/en/index.md) · [Languages](standard-03-manage-knowledge/index.md) | **Environment Maker**, Dataverse access, and permission to import and search the 1,500-row catalog; Microsoft authentication and Teams publication. |
| Standard · M04 | [Issue Reporting and Agent Flows](standard-04-workflow-tools/en/index.md) · [Languages](standard-04-workflow-tools/index.md) | Agent-flow permission, an approved Teams or Outlook destination, OneDrive for Business, and **Excel Online (Business)** for the 1,500-row tracker. |
| Standard · Lab 05 | [Connected Agents A2A Capstone](standard-05-multi-agent-a2a/en/index.md) · [Languages](standard-05-multi-agent-a2a/index.md) | Keep the same `Mega Sale Operations Agent`, create two same-environment specialists, and publish/test them in Teams. |
| Copilot · Lab 01 | [Retail Operations Assistant Foundations](copilot-01-policy-agent/en/index.md) · [Languages](copilot-01-policy-agent/index.md) | HR policy PDF, file/public-website knowledge, and persistent access to the selected environment. |
| Copilot · Lab 02 | [Dataverse Inventory, OData, and Skill](copilot-02-knowledge-tools-skills/en/index.md) · [Languages](copilot-02-knowledge-tools-skills/index.md) | Dataverse table/import permission for the 1,500-row inventory; **Microsoft Dataverse** `List rows`; Skill upload; verified connector/DLP policy. |
| Copilot · Lab 03 | [Retail Alert Workflow](copilot-03-workflow-automation/en/index.md) · [Languages](copilot-03-workflow-automation/index.md) | Workflow permission and one exact approved Teams channel or Outlook mailbox. |
| Copilot · Lab 04 | [Evaluate and Publish](copilot-04-evaluate-publish/en/index.md) · [Languages](copilot-04-evaluate-publish/index.md) | **Evaluate** with **Classification** and **Capability use**, a working Dataverse inventory tool, and Teams publication permission. |
| Copilot · Lab 05 | [Connected Agents A2A Capstone](copilot-05-multi-agent-a2a/en/index.md) · [Languages](copilot-05-multi-agent-a2a/index.md) | Keep the same `Retail Operations Assistant`, connect two published specialists, rerun Lab 04 tests, and verify delegation in Preview and Teams. |

> [!NOTE]
> Keep the supplied 1,500-row datasets, agents, connections, and action destinations in an approved persistent environment. Verify every Teams, Outlook, Dataverse, or OneDrive target before an action.
