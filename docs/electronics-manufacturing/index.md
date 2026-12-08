---
layout: default
title: PL-7008 Electronics Manufacturing Hands-On Labs
lang: en
---

# PL-7008 Electronics Manufacturing Hands-On Labs

**English** \| [繁體中文](zh-tw/index.md) \| [简体中文](zh-cn/index.md)

[← Back to the PL-7008 lab hub](../index.md)

**Tailwind Traders Electronics Manufacturing BU** is an EMS-ODM serving AI server, 5G and networking, industrial power, automotive electronics, and edge/IoT programs. The business has four Final Assembly and Test (FATP) plants—`TW-N1` Taoyuan, `TW-C2` Hsinchu, `TW-S3` Kaohsiung, and `MY-P4` Penang—plus HQ/R&D.

Every October, line changeover and production freeze run **12–14 October**, followed by **Peak Shipment Week, 15–21 October**. These labs use that controlled period to practice grounded HR answers, line knowledge, incident intake, fixture and ESD advice, shift-handoff alerts, and quality escalation.

## Choose a track

Use a Microsoft Entra work or school account and one persistent Power Platform training or developer environment for the selected track. The Standard track builds and reuses **`FATP Operations Agent`**; the Microsoft Copilot track builds and reuses **`FATP Operations Assistant`**. Use the **Lab Exercises** solution from [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) or another approved training solution.

| Track | Harness and authoring experience | Licensing and environment checks |
|---|---|---|
| Standard · M01–M04 + Lab 05 | **Standard harness**, Copilot Studio **classic experience**. Select **Open classic experience** if the new experience opens first. | Use an eligible [Copilot Studio license or trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions). Confirm persistent environment access, Dataverse, connectors, and publishing permission. |
| Copilot · Labs 01–05 | **Microsoft Copilot harness**, new Copilot Studio experience. | Confirm access to the harness and [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview). Build, Dataverse tool calls, workflows, connected-agent delegation, and evaluations can consume credits before publication. |

The tracks use different authoring experiences; use the harness named in each lab. [Compare Copilot Studio harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview).

## Labs and prerequisites

| Track / module | Electronics Manufacturing lab | Additional prerequisites for the complete exercise |
|---|---|---|
| Standard · M01 | [FATP Operations Agent](standard-01-create-agents/en/index.md) · [Languages](standard-01-create-agents/index.md) | Template/public-website access and permission to publish to **Demo website**. |
| Standard · M02 | [Ask HR — Plant Leave Pre-check](standard-02-manage-topics/en/index.md) · [Languages](standard-02-manage-topics/index.md) | HR PDF, file knowledge, custom entities/topics, and an approved Outlook connection for the optional email step. |
| Standard · M03 | [Dataverse Catalog Knowledge](standard-03-manage-knowledge/en/index.md) · [Languages](standard-03-manage-knowledge/index.md) | **Environment Maker**, Dataverse permission to import/search the 1,500-row line catalog, Microsoft authentication, and Teams publication. |
| Standard · M04 | [Incident Reporting and Agent Flows](standard-04-workflow-tools/en/index.md) · [Languages](standard-04-workflow-tools/index.md) | Agent-flow permission, an approved Teams/Outlook destination, OneDrive for Business, and **Excel Online (Business)** for the 1,500-row tracker. |
| Standard · Lab 05 | [Connected Agents A2A Capstone](standard-05-multi-agent-a2a/en/index.md) · [Languages](standard-05-multi-agent-a2a/index.md) | Keep the same `FATP Operations Agent`, add two published same-environment specialists, and verify controlled routing in Teams. |
| Copilot · Lab 01 | [FATP Operations Assistant Foundations](copilot-01-policy-agent/en/index.md) · [Languages](copilot-01-policy-agent/index.md) | HR PDF, file/public-website knowledge, and persistent access to the selected environment. |
| Copilot · Lab 02 | [Dataverse Inventory, OData, and Skill](copilot-02-knowledge-tools-skills/en/index.md) · [Languages](copilot-02-knowledge-tools-skills/index.md) | Dataverse table/import permission for the 1,500-row fixture inventory; **Microsoft Dataverse** `List rows`; Skill upload; verified connector/DLP policy. |
| Copilot · Lab 03 | [Shift Handoff Alert Workflow](copilot-03-workflow-automation/en/index.md) · [Languages](copilot-03-workflow-automation/index.md) | Workflow permission and one exact approved Teams channel or Outlook mailbox. |
| Copilot · Lab 04 | [Evaluate and Publish](copilot-04-evaluate-publish/en/index.md) · [Languages](copilot-04-evaluate-publish/index.md) | **Evaluate** with **Classification** and **Capability use**, a working Dataverse inventory tool, and Teams publication permission. |
| Copilot · Lab 05 | [Connected Agents A2A Capstone](copilot-05-multi-agent-a2a/en/index.md) · [Languages](copilot-05-multi-agent-a2a/index.md) | Keep the same `FATP Operations Assistant`, connect two published specialists, rerun Lab 04 tests, and verify delegation in Preview and Teams. |

> [!NOTE]
> Keep the supplied 1,500-row datasets, agents, connections, and action destinations in an approved persistent environment. Verify every Teams, Outlook, Dataverse, or OneDrive target before an action.
