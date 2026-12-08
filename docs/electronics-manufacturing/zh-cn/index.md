---
layout: default
title: PL-7008 电子制造业动手实验
lang: zh-Hans
---

# PL-7008 电子制造业动手实验

[English](../index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 PL-7008 实验首页](../../zh-cn/index.md)

**Tailwind Traders Electronics Manufacturing BU** 是一家涵盖 AI server、5G/networking、industrial power、automotive electronics 和 edge/IoT 产品的 EMS-ODM。该业务有 4 座 Final Assembly and Test（FATP）工厂：桃园 `TW-N1`、新竹 `TW-C2`、高雄 `TW-S3`、槟城 `MY-P4`，以及 HQ/R&D。

每年 10 月 **12–14 日**是产线换线与生产冻结期，随后进入 **Peak Shipment Week（10 月 15–21 日）**。这些实验将使用这段受控周期，练习基于来源的人事回答、产线知识、事件上报、test fixture/ESD 建议、班次交接告警和质量升级。

## 选择轨道

请使用 Microsoft Entra 工作或学校帐户，并为所选 track 使用同一个 persistent Power Platform training 或 developer environment。Standard track 会创建并全程复用 **`FATP Operations Agent`**；Microsoft Copilot track 会创建并全程复用 **`FATP Operations Assistant`**。请使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 中的 **Lab Exercises** solution，或其他获准的 training solution。

| 轨道 | Harness 与创作体验 | 许可和环境检查 |
|---|---|---|
| Standard · M01–M04 + Lab 05 | **Standard harness**，Copilot Studio **classic experience**。如果先打开新体验，请选择 **Open classic experience**。 | 使用符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)，并确认 persistent environment、Dataverse、connectors 和 publish 权限。 |
| Copilot · Labs 01–05 | **Microsoft Copilot harness**，Copilot Studio 新体验。 | 确认可使用此 harness 和 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。Build、Dataverse tool calls、workflow、connected-agent delegation 和 evaluation 可能在 publish 前消耗额度。 |

两条轨道使用不同创作体验；请使用各实验指定的 harness。[比较 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。

## 实验与先决条件

| 轨道 / 模块 | Electronics Manufacturing 实验 | 完成全部练习所需条件 |
|---|---|---|
| Standard · M01 | [FATP Operations Agent](../standard-01-create-agents/zh-cn/index.md) · [语言](../standard-01-create-agents/index.md) | Template/public website 权限，以及 **Demo website** publish 权限。 |
| Standard · M02 | [Ask HR — Plant Leave Pre-check](../standard-02-manage-topics/zh-cn/index.md) · [语言](../standard-02-manage-topics/index.md) | HR PDF、file knowledge、custom entities/topics，以及 optional email 使用的获准 Outlook connection。 |
| Standard · M03 | [Dataverse Catalog Knowledge](../standard-03-manage-knowledge/zh-cn/index.md) · [语言](../standard-03-manage-knowledge/index.md) | **Environment Maker**、import/search 1,500-row line catalog 的 Dataverse 权限、Microsoft authentication 和 Teams publication。 |
| Standard · M04 | [Incident Reporting and Agent Flows](../standard-04-workflow-tools/zh-cn/index.md) · [语言](../standard-04-workflow-tools/index.md) | Agent-flow 权限、获准的 Teams/Outlook destination，以及 1,500-row tracker 所需的 OneDrive for Business 和 **Excel Online (Business)**。 |
| Standard · Lab 05 | [Connected Agents A2A Capstone](../standard-05-multi-agent-a2a/zh-cn/index.md) · [语言](../standard-05-multi-agent-a2a/index.md) | 保留同一个 `FATP Operations Agent`，添加两个 published same-environment specialists，并在 Teams 验证 routing。 |
| Copilot · Lab 01 | [FATP Operations Assistant Foundations](../copilot-01-policy-agent/zh-cn/index.md) · [语言](../copilot-01-policy-agent/index.md) | HR PDF、file/public website knowledge，以及 persistent environment 权限。 |
| Copilot · Lab 02 | [Dataverse Inventory, OData, and Skill](../copilot-02-knowledge-tools-skills/zh-cn/index.md) · [语言](../copilot-02-knowledge-tools-skills/index.md) | 1,500-row fixture inventory 的 Dataverse table/import 权限、**Microsoft Dataverse** `List rows`、Skill upload、已验证的 connector/DLP policy。 |
| Copilot · Lab 03 | [Shift Handoff Alert Workflow](../copilot-03-workflow-automation/zh-cn/index.md) · [语言](../copilot-03-workflow-automation/index.md) | Workflow 权限和一个明确获准的 Teams channel 或 Outlook mailbox。 |
| Copilot · Lab 04 | [Evaluate and Publish](../copilot-04-evaluate-publish/zh-cn/index.md) · [语言](../copilot-04-evaluate-publish/index.md) | **Evaluate**、**Classification**、**Capability use**、可工作的 Dataverse inventory tool 和 Teams publication 权限。 |
| Copilot · Lab 05 | [Connected Agents A2A Capstone](../copilot-05-multi-agent-a2a/zh-cn/index.md) · [语言](../copilot-05-multi-agent-a2a/index.md) | 保留同一个 `FATP Operations Assistant`，连接两个 published specialists、重跑 Lab 04 tests，并在 Preview/Teams 验证 delegation。 |

> [!NOTE]
> 请将 supplied 1,500-row datasets、agents、connections 和 action destinations 保留在获准的 persistent environment 中。执行 action 前务必确认 Teams、Outlook、Dataverse 或 OneDrive target。
