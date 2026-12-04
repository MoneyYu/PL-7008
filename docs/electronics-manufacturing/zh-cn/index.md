---
layout: default
title: PL-7008 电子制造业动手实验
lang: zh-Hans
---

# PL-7008 电子制造业动手实验

[English](../index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 PL-7008 实验首页](../../zh-cn/index.md)

**Tailwind Traders Electronics Manufacturing BU** 是一家虚构的 EMS-ODM，涵盖 AI server、5G/networking、industrial power、automotive electronics 和 edge/IoT 产品。该业务有 4 座 Final Assembly and Test（FATP）工厂：桃园 `TW-N1`、新竹 `TW-C2`、高雄 `TW-S3`、槟城 `MY-P4`，以及 HQ/R&D。

每年 10 月 **12–14 日**是产线换线与生产冻结期，随后进入 **Peak Shipment Week（10 月 15–21 日）**。这些实验将使用这段受控周期，练习基于来源的人事回答、产线知识、事件上报、test fixture/ESD 建议、班次交接告警和质量升级。

> [!NOTE]
> **来源记录（append-only）：**本 BU 使用的共享和实验专用资源，都是仅为这些训练实验生成的 deterministic、original PL-7008 Electronics assets。所有公司、工厂、产品、人员、政策、联系方式、库存和事件数据均为虚构。

> [!IMPORTANT]
> 内容仅供培训。请把所有 agent、文件、连接、Dataverse table、SharePoint list、workflow 和 tracker 保留在获准的培训环境中。不要上传真实客户、员工、生产、安全、质量或供应商数据。不要用这些实验批准放行、停止出货、绕过 IATF/EMS 控制或做出安全决策。

## 选择轨道

请使用 Microsoft Entra 工作或学校帐户，以及可以创建 agent 和实验资源的 Power Platform 培训或开发环境。Standard 轨道可使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 中的 **Lab Exercises** solution，或其他获准的培训 solution。

| 轨道 | Harness 与创作体验 | 许可和环境检查 |
|---|---|---|
| Standard · M01–M04 | **Standard harness**，Copilot Studio **classic experience**。如果首先打开新体验，请选择 **Open classic experience**。 | 需要 [Copilot Studio 许可证或符合条件的试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。试用版可以使用 **Test**，但不能发布；还需确认容量、Dataverse、connector 和 channel 权限。 |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**，Copilot Studio 新体验。 | 确认可使用此 harness 和 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。Build、Preview、workflow 和 evaluation 都可能在发布前消耗额度。 |

两条轨道使用不同创作体验；请使用各实验指定的 harness。[比较 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。

## 实验与先决条件

| 轨道 / 模块 | Electronics Manufacturing 实验 | 完成全部练习所需条件 |
|---|---|---|
| Standard · M01 | [FATP Ops Info Agent](../standard-01-create-agents/zh-cn/index.md) · [语言](../standard-01-create-agents/index.md) | 可使用 template 和公开网站；可发布并在 **Demo website** 测试 |
| Standard · M02 | [Ask HR — Plant Leave Pre-check](../standard-02-manage-topics/zh-cn/index.md) · [语言](../standard-02-manage-topics/index.md) | 共享 HR PDF、文件 knowledge，以及可选的获准 Outlook mailbox/connection |
| Standard · M03 | [Peak Ramp Knowledge Agent](../standard-03-manage-knowledge/zh-cn/index.md) · [语言](../standard-03-manage-knowledge/index.md) | Environment Maker、Dataverse search、可读取的 Dataverse rows、Microsoft authentication 和 Teams publication |
| Standard · M04 | [Factory Incident & Escalation Agent](../standard-04-workflow-tools/zh-cn/index.md) · [语言](../standard-04-workflow-tools/index.md) | agent flow、获准的 Teams/Outlook destination、OneDrive for Business 和 Excel Online (Business) |
| Copilot · Lab 01 | [FATP Benefits & Leave Assistant](../copilot-01-policy-agent/zh-cn/index.md) · [语言](../copilot-01-policy-agent/index.md) | 共享 HR PDF 与获准的公开 labor reference |
| Copilot · Lab 02 | [Test Fixture & ESD Advisor](../copilot-02-knowledge-tools-skills/zh-cn/index.md) · [语言](../copilot-02-knowledge-tools-skills/index.md) | 培训 SharePoint site、list 权限、**Get items** 和 Skill upload |
| Copilot · Lab 03 | [Peak Ramp Shift Handoff Alert Agent](../copilot-03-workflow-automation/zh-cn/index.md) · [语言](../copilot-03-workflow-automation/index.md) | workflow 权限和明确获准的培训收件人或 channel |
| Copilot · Lab 04 | [Manufacturing Ops Policy Agent + Quality Escalation Specialist](../copilot-04-evaluate-publish/zh-cn/index.md) · [语言](../copilot-04-evaluate-publish/index.md) | 发布／连接 agent、**Evaluate** 方法和 Teams + Microsoft 365 channel 权限 |

## 数据、安全与 connector 策略

- FATP 产线决策仍须遵循工厂批准的 process-control、quality、EHS 和 ESD 流程。实验 agent 只能汇总培训资料，不得批准产品、停止或重启产线、预留设备、承诺出货，或代替主管／质量／安全审批。
- 不要把客户名称、图纸、固件、credentials、设备标识或正式生产记录放入 chat、测试数据或屏幕截图。只使用提供的虚构 SKU 和 plant code。
- 如果 connector 或功能受限，不要绕过策略。采用实验明确的 fallback，并记录为 **not run**；fallback 仅验证对话路径，不能代替受限集成。
- 绝不可猜测收件人或目标。执行前逐项核对 mailbox、SharePoint site、OneDrive workbook、Teams channel、connected agent 和 app-install target。
- 每次 Save 或 Publish 后都要打开全新的 **Test** 或 **Preview** 对话。published-channel 结果要与创作时测试分开记录。
