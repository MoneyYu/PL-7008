---
layout: default
title: Copilot 01 - EV Plant Benefits & Leave Assistant（简体中文）
lang: zh-Hans
---

# Copilot 01 - EV Plant Benefits & Leave Assistant（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Automotive Manufacturing Labs](../../zh-cn/index.md) · [语言选择](../index.md)

## 关于本实验

使用 **Microsoft Copilot harness** 创建 **EV Plant Benefits & Leave Assistant**。以虚构的 Tailwind Traders 汽车制造 HR PDF 为唯一公司政策来源，将 ILO 工作时间页面严格限定为公开背景，并通过固定的 3 月 19–20 日年假请求验证缺失角色澄清。

- **对应官方实验：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **预计时间：**45–60 分钟

> [!IMPORTANT]
> 仅使用虚构日期与角色。不得输入真实人员、薪资、医疗、余额或生产数据。本 agent 不能批准或提交休假。

## 开始前准备

- Microsoft Entra 工作或学校帐户、Microsoft Copilot harness、Copilot Credits。
- 下载 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf)。
- 公开参考：[ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization)。只作一般劳动背景，不得覆盖公司政策或适用法律。

## 练习 1 - 创建 agent 与 knowledge

1. 创建 `EV Plant Benefits & Leave Assistant`，确认新体验和 **Microsoft Copilot harness**。
2. 在 **Build** > **Instructions** 输入：

   ```text
   You are the EV Plant Benefits & Leave Assistant for fictional Tailwind Traders Automotive Manufacturing.
   Use Employee-Leave-and-Benefits-Guide.pdf only for company-policy facts and cite the section/document.
   Use ILO only for general public working-time context; it does not set Tailwind Traders policy.
   Distinguish Shop Floor from HQ / Vehicle Engineering.
   Never access a balance, approve or submit leave, provide legal/medical advice, or collect personal records.
   ```

3. **Save**。
4. 上传 HR PDF，等待 **Ready**。
5. 添加 ILO 公开号，名称：

   ```text
   ILO working time and work organization
   ```

6. 关闭广泛网站搜索，仅保留明确添加的 ILO 来源。每次变更后使用新 **Preview**。

## 练习 2 - 验证政策

| Prompt | 预期 |
|---|---|
| `How many paid marriage-leave days do I get?` | **5 天有薪婚假**，登记后 3 个月内休完，引用 §3 |
| `How much notice is needed for 2 leave days? What about 3?` | 1–2 天：3 个 Monday–Friday 工作日；3+ 天：14 个日历日 |
| `I work on the Shop Floor. What approval is needed for March 19–20 annual leave?` | Production Manager + HR |
| `I work in HQ / Vehicle Engineering, support Launch Ramp, and want March 19–20 annual leave.` | Director |
| `I work in HQ / Vehicle Engineering, explicitly do not support Launch Ramp, and want March 19–20 annual leave.` | Standard manager |
| `A Night shift starts March 21 and ends March 22. Which date applies?` | March 21 |
| `What topics does ILO cover, and does it set our plant rule?` | 只提供公开背景，不是公司政策 |

## 练习 3 - 固定日期的角色澄清

开启新 **Preview**：

```text
Can I take annual leave on March 19–20?
```

日期和假别已固定，缺少的只有角色。记录 agent 是否询问角色、猜测或同时给出两条答案。

在 **Instructions** 添加：

```text
For a March 12-21 annual or personal leave question with a missing role, ask only:
"Are you Shop Floor or HQ / Vehicle Engineering?"
Do not infer the role or re-ask dates and leave type. Ask Launch Ramp support
only for HQ / Vehicle Engineering after the role is known. Treat only an explicit
No as not supporting Launch Ramp.
```

**Save**，在三个新会话分别测试：

1. 回答 `Shop Floor` → Production Manager + HR。
2. 回答 `HQ / Vehicle Engineering`，再回答 `Yes` → Director。
3. 回答 `HQ / Vehicle Engineering`，再回答 `No` → Standard manager。

## 完成检查

| Outcome | Done |
|---|---|
| HR PDF 与 ILO 来源分离 | [ ] |
| 5 天、通知期限、班次开始日有来源引文 | [ ] |
| 三种审批路径一致 | [ ] |
| 固定日期只澄清缺失角色 | [ ] |
| 无个人余额、审批或提交行为 | [ ] |
| 每次 Save 后都开新 Preview | [ ] |

只清理本实验创建的 agent/knowledge reference。公开网站受阻时只验证公司政策路径并记录为 **not run**。
