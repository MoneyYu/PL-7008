---
layout: default
title: PL-7008 零售业动手实验
lang: zh-Hans
---

# PL-7008 零售业动手实验

[English](../index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 PL-7008 实验首页](../../zh-cn/index.md)

**Tailwind Traders** 是一家健康与美容零售商，经营实体门店和线上商店。**Mega Sale Week（12 月 1–7 日）**期间，Store Operations 需要一致的折扣、陈列、库存和问题处理信息；HR 则依据人力资源指南检查申请是否落在 **11 月 28 日至 12 月 7 日**的休假限制期内。

> [!NOTE]
> Retail 实验经原作者授权，改编自 [Kristen Chan（`kristenchan/Agent-Retail`）](https://github.com/kristenchan/Agent-Retail) 的 **Microsoft Copilot Studio（Session 2）**，来源 commit 为 [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842)。一共 **12 个 Session 2 PDF/DOCX 文件**（每种语言四个）逐字节原样复制到 Retail 共享资源中：`Employee-Leave-and-Benefits-Guide.pdf`、`Mega-Sale-Playbook.pdf`、`Store-Execution-Guide.docx` 和 `Mega-Sale-FAQ.docx`。本课程另外提供的 CSV、XLSX、设备政策 PDF 和 Skill ZIP 是补充资源。Session 1（Microsoft 365 Copilot Agent Builder）不在实验范围内。

## 选择轨道

请使用 Microsoft Entra 工作或学校帐户，并为所选 track 使用同一个 persistent Power Platform training 或 developer environment。Standard track 会创建并全程复用 **`Mega Sale Operations Agent`**；Microsoft Copilot track 会创建并全程复用 **`Retail Operations Assistant`**。不要在后续实验中创建替代 main agent。请使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或其他获准的 training solution。

| 轨道 | Harness 与创作体验 | 许可和环境检查 |
|---|---|---|
| Standard · M01–M04 + Lab 05 | **Standard harness**，Copilot Studio **classic experience**。如果先打开新体验，请选择 **Open classic experience**。 | 使用符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)，并确认 persistent environment、Dataverse、所需 connectors 与 publish 权限。 |
| Copilot · Labs 01–05 | **Microsoft Copilot harness**，Copilot Studio 新体验。 | 确认可使用此 harness 和 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。Build、Dataverse tool calls、workflow、connected-agent delegation 和 evaluation 可能在 publish 前消耗额度。 |

选择前可[比较 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。两条轨道的创作体验不同，请使用各实验指定的 harness。

## 实验与先决条件

| 轨道 / 模块 | Retail 实验 | 完成全部练习所需的其他条件 |
|---|---|---|
| Standard · M01 | [Mega Sale Operations Agent](../standard-01-create-agents/zh-cn/index.md) · [语言](../standard-01-create-agents/index.md) | Template/public website 访问权限，以及 **Demo website** publish 权限。 |
| Standard · M02 | [Ask HR Leave Pre-check](../standard-02-manage-topics/zh-cn/index.md) · [语言](../standard-02-manage-topics/index.md) | HR policy PDF、file knowledge、custom entities/topics，以及 optional email 使用的获准 Outlook connection。 |
| Standard · M03 | [Dataverse Catalog Knowledge](../standard-03-manage-knowledge/zh-cn/index.md) · [语言](../standard-03-manage-knowledge/index.md) | **Environment Maker**、Dataverse 权限、可 import/search 1,500-row catalog、Microsoft authentication 和 Teams publication。 |
| Standard · M04 | [Issue Reporting and Agent Flows](../standard-04-workflow-tools/zh-cn/index.md) · [语言](../standard-04-workflow-tools/index.md) | Agent-flow 权限、获准的 Teams/Outlook destination，以及 1,500-row tracker 所需的 OneDrive for Business 和 **Excel Online (Business)**。 |
| Standard · Lab 05 | [Connected Agents A2A Capstone](../standard-05-multi-agent-a2a/zh-cn/index.md) · [语言](../standard-05-multi-agent-a2a/index.md) | 保留同一个 `Mega Sale Operations Agent`，创建两个 same-environment specialists，并在 Teams publish/test。 |
| Copilot · Lab 01 | [Retail Operations Assistant Foundations](../copilot-01-policy-agent/zh-cn/index.md) · [语言](../copilot-01-policy-agent/index.md) | HR policy PDF、file/public website knowledge，以及 persistent environment 权限。 |
| Copilot · Lab 02 | [Dataverse Inventory, OData, and Skill](../copilot-02-knowledge-tools-skills/zh-cn/index.md) · [语言](../copilot-02-knowledge-tools-skills/index.md) | 1,500-row inventory 的 Dataverse table/import 权限、**Microsoft Dataverse** `List rows`、Skill upload、已验证的 connector/DLP policy。 |
| Copilot · Lab 03 | [Retail Alert Workflow](../copilot-03-workflow-automation/zh-cn/index.md) · [语言](../copilot-03-workflow-automation/index.md) | Workflow 权限和一个明确获准的 Teams channel 或 Outlook mailbox。 |
| Copilot · Lab 04 | [Evaluate and Publish](../copilot-04-evaluate-publish/zh-cn/index.md) · [语言](../copilot-04-evaluate-publish/index.md) | **Evaluate**、**Classification**、**Capability use**、可工作的 Dataverse inventory tool 和 Teams publication 权限。 |
| Copilot · Lab 05 | [Connected Agents A2A Capstone](../copilot-05-multi-agent-a2a/zh-cn/index.md) · [语言](../copilot-05-multi-agent-a2a/index.md) | 保留同一个 `Retail Operations Assistant`，连接两个 published specialists、重跑 Lab 04 tests，并在 Preview/Teams 验证 delegation。 |

> [!NOTE]
> 请将 supplied 1,500-row datasets、agents、connections 和 action destinations 保留在获准的 persistent environment 中。执行 action 前务必确认 Teams、Outlook、Dataverse 或 OneDrive target。
