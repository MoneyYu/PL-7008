---
layout: default
title: PL-7008 汽车制造业动手实验
lang: zh-Hans
---

# PL-7008 汽车制造业动手实验

[English](../index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 PL-7008 实验首页](../../zh-cn/index.md)

**Tailwind Traders Automotive Manufacturing BU** 是虚构的汽车和电动汽车制造业务部门，有四座工厂以及 HQ / Vehicle Engineering。

| 工厂 | 地点和职能 |
|---|---|
| `TW-A1` | 台中，车身与冲压 |
| `TW-A2` | 彰化，总装 |
| `TW-A3` | 台南，电池与动力总成 |
| `TH-A4` | 泰国罗勇，EV 电池包与分总成 |

**3 月 12–14 日**是试制线冻结与换线期，随后是 **Model Launch Ramp Week（3 月 15–21 日）**。实验涵盖人事政策、量产爬坡准备知识、质量停线事件上报、工装与高压（HV）安全、遏制告警和升级分流。

> [!NOTE]
> **来源记录（append-only）：**所有共享和实验专用资源都是为本培训生成的 deterministic、original PL-7008 Automotive assets。Tailwind Traders 的工厂、车型项目、政策、库存、联系方式和事件均为虚构。链接的公开参考资料独立于虚构资源，不代表 Tailwind Traders 政策。

> [!IMPORTANT]
> 只在获准的培训环境中操作。不要上传真实客户、员工、车辆、供应商、生产或安全数据。实验不得用于批准生产、产品放行、重启、返工、出货、带电作业或安全处置。实际工作须遵循工厂批准的质量和安全流程，包括 IATF 16949 控制、扭矩追溯和 lockout/tagout（LOTO）。

## 选择轨道

请使用 Microsoft Entra 工作或学校帐户，以及具有 maker 权限的 Power Platform 培训或开发环境。使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 中的 **Lab Exercises** solution，或讲师批准的 solution。

| 轨道 | 创作体验 | 许可和环境检查 |
|---|---|---|
| Standard · M01–M04 | **Standard harness**，Copilot Studio **classic experience**。如果首先打开新体验，请选择 **Open classic experience**。 | 需要符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。试用版可创作和 **Test**，不能发布。请另外确认 Dataverse、connector 和 channel 权限。 |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**，Copilot Studio 新体验。 | 确认可使用此 harness、Dataverse 环境和 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。构建、运行 workflow、测试和评估可能在发布前就消耗额度。 |

[比较 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。请使用各实验指定的 harness，二者的创作界面和功能不可互换。

## 实验与先决条件

| 轨道 / 模块 | Automotive Manufacturing 实验 | 其他必要条件 |
|---|---|---|
| Standard · M01 | [EV Plant Info Agent](../standard-01-create-agents/zh-cn/index.md) · [语言](../standard-01-create-agents/index.md) | 公开网站 knowledge 和 **Demo website** 发布权限 |
| Standard · M02 | [Ask HR — EV Plant Leave Pre-check](../standard-02-manage-topics/zh-cn/index.md) · [语言](../standard-02-manage-topics/index.md) | 共享 HR PDF、自定义 entity 和 topic、可选的获准 Outlook 连接 |
| Standard · M03 | [EV Launch Knowledge Agent](../standard-03-manage-knowledge/zh-cn/index.md) · [语言](../standard-03-manage-knowledge/index.md) | Dataverse search、创建 table 和读取数据行的权限、Microsoft authentication 和 Teams |
| Standard · M04 | [Andon & Quality Escalation Agent](../standard-04-workflow-tools/zh-cn/index.md) · [语言](../standard-04-workflow-tools/index.md) | Agent flow、获准的 Teams/Outlook 目标、OneDrive for Business 和 Excel Online (Business) |
| Copilot · Lab 01 | [EV Plant Benefits & Leave Assistant](../copilot-01-policy-agent/zh-cn/index.md) · [语言](../copilot-01-policy-agent/index.md) | 共享 HR PDF 和公开劳动参考资料 |
| Copilot · Lab 02 | [Assembly Tooling & HV Safety Advisor](../copilot-02-knowledge-tools-skills/zh-cn/index.md) · [语言](../copilot-02-knowledge-tools-skills/index.md) | 培训 SharePoint site、list 权限、**Get items**、Skill 上传或创建 |
| Copilot · Lab 03 | [Launch Gate Containment Alert Agent](../copilot-03-workflow-automation/zh-cn/index.md) · [语言](../copilot-03-workflow-automation/index.md) | Workflow 权限和一个明确获准的 Outlook 邮箱或 Teams channel |
| Copilot · Lab 04 | [Plant Quality Policy Agent + IATF Escalation Specialist](../copilot-04-evaluate-publish/zh-cn/index.md) · [语言](../copilot-04-evaluate-publish/index.md) | 发布和连接 agent、**Evaluate** 方法、Teams + Microsoft 365 channel 权限 |

## 数据、安全与 connector 规则

- 将文件、agent、连接、Dataverse table、SharePoint list 和 workflow 保留在培训环境中。不要把 VIN、作业指导书、图纸、credentials 或真实事件详情放进对话、评估数据或屏幕截图。
- Agent 可以汇总提供的来源、记录培训上报或提供虚构的升级联系方式；不得认证合规、解除遏制、绕过 LOTO、认定扭矩记录已验证，或批准生产和安全作业。
- 执行前逐项固定并核对获准的邮箱、site、list、workbook、Team/channel 和安装目标。不要绕过 connector 或发布策略；使用实验的 fallback，将未执行的集成记录为 **not run**。
- 编辑后按说明 **Save** 或 **Publish**，然后打开新的 **Test** 或 **Preview** 对话。单独记录发布后的 channel 结果。清理时只移除自己创建且已核实的实验资源。
