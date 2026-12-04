---
layout: default
title: PL-7008 零售业动手实验
lang: zh-Hans
---

# PL-7008 零售业动手实验

[English](../index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 PL-7008 实验首页](../../zh-cn/index.md)

**Tailwind Traders** 是一家虚构的健康与美容零售商，经营实体门店和线上商店。**Mega Sale Week（12 月 1–7 日）**期间，Store Operations 需要一致的折扣、陈列、库存和问题处理信息。HR 则依据人力资源指南中的适用规则，检查申请是否落在 **11 月 28 日至 12 月 7 日**的休假限制期内。通过这些场景，你将在 Copilot Studio 中练习两种 agent 构建方式。

> [!NOTE]
> Retail 实验经原作者授权，改编自 [Kristen Chan（`kristenchan/Agent-Retail`）](https://github.com/kristenchan/Agent-Retail) 的 **Microsoft Copilot Studio（Session 2）**，来源 commit 为 [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842)。一共 **12 个 Session 2 PDF/DOCX 文件**（每种语言四个）逐字节原样复制到 Retail 共享资源中：`Employee-Leave-and-Benefits-Guide.pdf`、`Mega-Sale-Playbook.pdf`、`Store-Execution-Guide.docx` 和 `Mega-Sale-FAQ.docx`。本课程另外提供的 CSV、XLSX、设备政策 PDF 和 Skill ZIP 是补充资源。Session 1（Microsoft 365 Copilot Agent Builder）不在实验范围内。

## 选择轨道

准备 Microsoft Entra 工作或学校帐户，以及可以创建 agent 和所需资源的 Power Platform 培训或开发环境。Standard 轨道使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 创建的 **Lab Exercises** solution，或其他获准的培训 solution。请下载各实验页面列出的文件。

| 轨道 | Harness 与创作体验 | 许可和环境检查 |
|---|---|---|
| Standard · M01–M04 | **Standard harness**，Copilot Studio **classic experience**。如果当前处于新体验，请选择 **Open classic experience**。 | 使用 [Copilot Studio 许可证或符合条件的试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。试用版可创建 agent 并使用 **Test**，但不能发布 agent。请确认容量、连接和发布权限；功能受限的 Teams 计划不提供 generative orchestration。 |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**，Copilot Studio 新体验。 | 确认租户可以使用此 harness，并为培训环境分配了 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。创建、测试、运行 workflow 和评估都可能在发布前消耗额度。请管理员确认容量和功能可用性。 |

选择前可[比较 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。两条轨道的创作体验不同，请使用各实验指定的 harness。

## 实验与先决条件

| 轨道 / 模块 | Retail 实验 | 完成全部练习所需的其他条件 |
|---|---|---|
| Standard · M01 | [Mega Sale Info Agent](../standard-01-create-agents/zh-cn/index.md) · [语言](../standard-01-create-agents/index.md) | 可以使用模板和公开网站 knowledge，并有权发布到 **Demo website**。 |
| Standard · M02 | [Ask HR Leave Pre-check](../standard-02-manage-topics/zh-cn/index.md) · [语言](../standard-02-manage-topics/index.md) | 人力资源政策 PDF 和添加文件 knowledge 的权限；可选邮件步骤需要培训邮箱和获准的 Outlook 连接器。 |
| Standard · M03 | [Mega Sale Knowledge Agent](../standard-03-manage-knowledge/zh-cn/index.md) · [语言](../standard-03-manage-knowledge/index.md) | **Environment Maker** 和导入目录所需的 Dataverse 权限；公开网站访问权限；Microsoft Entra ID 和发布到 Microsoft Teams 的权限。 |
| Standard · M04 | [Mega Sale Issue & Operations Agent](../standard-04-workflow-tools/zh-cn/index.md) · [语言](../standard-04-workflow-tools/index.md) | 可以创建和发布 agent flow；培训用 Teams 频道或 Outlook 邮箱；访问跟踪表所需的 OneDrive for Business 和 **Excel Online (Business)**。 |
| Copilot · Lab 01 | [Retail Benefits & Leave Assistant](../copilot-01-policy-agent/zh-cn/index.md) · [语言](../copilot-01-policy-agent/index.md) | 人力资源政策 PDF 和添加文件及公开网站 knowledge 的权限。 |
| Copilot · Lab 02 | [Store Equipment & Display Advisor](../copilot-02-knowledge-tools-skills/zh-cn/index.md) · [语言](../copilot-02-knowledge-tools-skills/index.md) | 培训用 SharePoint 站点、创建和读取列表的权限、使用 **Get items** 的权限，以及 Skills 访问权限。 |
| Copilot · Lab 03 | [Mega Sale Action Alert Agent](../copilot-03-workflow-automation/zh-cn/index.md) · [语言](../copilot-03-workflow-automation/index.md) | 创建和运行 workflow 的权限，以及发送通知所需的获准 Teams 频道或 Outlook 邮箱。 |
| Copilot · Lab 04 | [Retail Support Policy Agent + Escalation Specialist](../copilot-04-evaluate-publish/zh-cn/index.md) · [语言](../copilot-04-evaluate-publish/index.md) | 可以发布和连接 agent、可以使用 **Evaluate**（包括可用的 **Classification** 和 **Capability use**），以及用于发布验证的培训 Teams 频道。 |

## 培训数据与连接器策略

> [!IMPORTANT]
> 公司、人物、政策示例和记录均为虚构，仅供培训使用。将实验的 agent、连接、Dataverse 表、SharePoint 列表和 OneDrive 工作簿保存在获准的培训环境或租户中，与生产数据隔离。使用自己的实验工作簿以及获准的培训收件人或频道。不要上传员工或客户记录、复用生产凭据，或将邮件发到实际运营邮箱。

- 如果权限、许可或租户数据策略限制了连接器或功能，不要绕过策略。发送前核对目标，仅使用管理员允许的连接器和连接。如果 Outlook 或 Teams 受限，使用实验允许的替代方案，或只在聊天中显示摘要，不要声称已发送。如果 OneDrive/Excel 受限，在聊天中保留报告，并将跟踪表步骤标为未运行。
- 如果连接器、Dataverse、SharePoint 列表创建或 Skill 上传不可用，使用实验中的获准替代方案，或跳过并记录受影响的练习。只有在允许 **Create from blank** 时才手动创建 Skill。使用替代方案不代表已验证受限的集成。
- 如果不能发布，使用 **Test** 窗格，并将频道检查记录为未完成。如果 **Classification** 或 **Capability use** 不可用，请记录为未运行；手动预览可用于检查，但不能替代这两种自动评估。
