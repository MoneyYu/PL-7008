---
layout: default
title: PL-7008 汽车制造业动手实验
lang: zh-Hans
---

# PL-7008 汽车制造业动手实验

[English](../index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 PL-7008 实验首页](../../zh-cn/index.md)

**Tailwind Traders Automotive Manufacturing BU** 是一家拥有四座工厂以及 HQ / Vehicle Engineering 的汽车和电动汽车制造业务部门。

| 工厂 | 地点和职能 |
|---|---|
| `TW-A1` | 台中，车身与冲压 |
| `TW-A2` | 彰化，总装 |
| `TW-A3` | 台南，电池与动力总成 |
| `TH-A4` | 泰国罗勇，EV 电池包与分总成 |

**3 月 12–14 日**是试制线冻结与换线期，随后是 **Model Launch Ramp Week（3 月 15–21 日）**。实验涵盖人事政策、量产爬坡准备知识、质量停线事件上报、工装与高压（HV）安全、遏制告警和升级分流。

## 选择轨道

请使用 Microsoft Entra 工作或学校帐户，并为所选 track 使用同一个 persistent Power Platform training 或 developer environment。Standard track 会创建并全程复用 **`EV Launch Operations Agent`**；Microsoft Copilot track 会创建并全程复用 **`EV Launch Operations Assistant`**。请使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 中的 **Lab Exercises** solution，或讲师批准的 solution。

| 轨道 | 创作体验 | 许可和环境检查 |
|---|---|---|
| Standard · M01–M04 + Lab 05 | **Standard harness**，Copilot Studio **classic experience**。如果先打开新体验，请选择 **Open classic experience**。 | 使用符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)，并确认 persistent environment、Dataverse、connectors 和 publish 权限。 |
| Copilot · Labs 01–05 | **Microsoft Copilot harness**，Copilot Studio 新体验。 | 确认可使用此 harness 和 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。Build、Dataverse tool calls、workflow、connected-agent delegation 和 evaluation 可能在 publish 前消耗额度。 |

[比较 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。请使用各实验指定的 harness，二者的创作界面和功能不可互换。

## 实验与先决条件

| 轨道 / 模块 | Automotive Manufacturing 实验 | 其他必要条件 |
|---|---|---|
| Standard · M01 | [EV Launch Operations Agent](../standard-01-create-agents/zh-cn/index.md) · [语言](../standard-01-create-agents/index.md) | Public website knowledge 和 **Demo website** publish 权限。 |
| Standard · M02 | [Ask HR — EV Plant Leave Pre-check](../standard-02-manage-topics/zh-cn/index.md) · [语言](../standard-02-manage-topics/index.md) | HR PDF、custom entities/topics，以及 optional email 使用的获准 Outlook connection。 |
| Standard · M03 | [Dataverse Catalog Knowledge](../standard-03-manage-knowledge/zh-cn/index.md) · [语言](../standard-03-manage-knowledge/index.md) | **Environment Maker**、import/search 1,500-row parts catalog 的 Dataverse 权限、Microsoft authentication 和 Teams publication。 |
| Standard · M04 | [Quality Reporting and Agent Flows](../standard-04-workflow-tools/zh-cn/index.md) · [语言](../standard-04-workflow-tools/index.md) | Agent-flow 权限、获准的 Teams/Outlook destination，以及 1,500-row tracker 所需的 OneDrive for Business 和 **Excel Online (Business)**。 |
| Standard · Lab 05 | [Connected Agents A2A Capstone](../standard-05-multi-agent-a2a/zh-cn/index.md) · [语言](../standard-05-multi-agent-a2a/index.md) | 保留同一个 `EV Launch Operations Agent`，添加两个 published same-environment specialists，并在 Teams 验证 routing。 |
| Copilot · Lab 01 | [EV Launch Operations Assistant Foundations](../copilot-01-policy-agent/zh-cn/index.md) · [语言](../copilot-01-policy-agent/index.md) | HR PDF、file/public website knowledge，以及 persistent environment 权限。 |
| Copilot · Lab 02 | [Dataverse Inventory, OData, and Skill](../copilot-02-knowledge-tools-skills/zh-cn/index.md) · [语言](../copilot-02-knowledge-tools-skills/index.md) | 1,500-row tooling inventory 的 Dataverse table/import 权限、**Microsoft Dataverse** `List rows`、Skill upload、已验证的 connector/DLP policy。 |
| Copilot · Lab 03 | [Launch Alert Workflow](../copilot-03-workflow-automation/zh-cn/index.md) · [语言](../copilot-03-workflow-automation/index.md) | Workflow 权限和一个明确获准的 Teams channel 或 Outlook mailbox。 |
| Copilot · Lab 04 | [Evaluate and Publish](../copilot-04-evaluate-publish/zh-cn/index.md) · [语言](../copilot-04-evaluate-publish/index.md) | **Evaluate**、**Classification**、**Capability use**、可工作的 Dataverse inventory tool 和 Teams publication 权限。 |
| Copilot · Lab 05 | [Connected Agents A2A Capstone](../copilot-05-multi-agent-a2a/zh-cn/index.md) · [语言](../copilot-05-multi-agent-a2a/index.md) | 保留同一个 `EV Launch Operations Assistant`，连接两个 published specialists、重跑 Lab 04 tests，并在 Preview/Teams 验证 delegation。 |

> [!NOTE]
> 请将 supplied 1,500-row datasets、agents、connections 和 action destinations 保留在获准的 persistent environment 中。执行 action 前务必确认 Teams、Outlook、Dataverse 或 OneDrive target。
