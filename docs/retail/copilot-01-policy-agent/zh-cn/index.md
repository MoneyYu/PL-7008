---
layout: default
title: Copilot 01 - Retail Benefits & Leave Assistant（简体中文）
lang: zh-Hans
---

# Copilot 01 - Retail Benefits & Leave Assistant（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

本实验使用 **Microsoft Copilot harness** 创建指令驱动的 **Retail Benefits & Leave Assistant**。agent 以已获授权的 Tailwind Traders HR 指南和一个公开政府来源作为 knowledge；你将配置欢迎消息和建议提示、测试带引用的回答，并根据实际测试缺口修改一条 instruction。

- **对应官方实验：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **预计时间：**50–65 分钟
- **级别：**200

> [!IMPORTANT]
> 仅使用培训数据。Microsoft Copilot harness 的创建、Preview 和评测可能消耗 Copilot Credits。

## 开始前准备

| Done | 所需条件 | 说明 |
|---|---|---|
| [ ] | Microsoft Copilot Studio 新体验 | 打开 [Copilot Studio](https://copilotstudio.microsoft.com/) |
| [ ] | 含 Copilot Credits 的 Power Platform 培训 environment | 管理员允许 Microsoft Copilot harness |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) | 已授权的虚构 Retail 政策 |
| [ ] | 公开网站访问 | [GOV.UK holiday entitlement and leave rights](https://www.gov.uk/holiday-entitlement-rights)，仅作一般公开信息 |

如果嵌入文件 knowledge 或 Microsoft Copilot harness 不可用，停止受限步骤并记录为**未执行**。

## 练习 1 - 创建 agent

1. 在 Copilot Studio 首页选择 **Create an agent**。
2. 设置：

   ```text
   Name: Retail Benefits & Leave Assistant
   Description: Answers Tailwind Traders Retail leave and benefits questions from approved sources.
   ```

3. 确认培训 environment 后选择 **Create**。
4. 打开 **Build**，确认 powered by **Microsoft Copilot harness**。
5. 打开 **Instructions**，输入：

   ```text
   # Role
   You are the Retail Benefits & Leave Assistant for Tailwind Traders.

   # Source priority
   - For Tailwind Traders policy, use only Employee-Leave-and-Benefits-Guide.pdf.
   - Use the public government source only for general rights context.
   - Never present a public rule as Tailwind Traders policy.

   # What you do
   - Answer leave, notice, restriction, overtime, benefit, and request questions.
   - Cite the guide section for Tailwind Traders policy answers.
   - Ask only for missing work context.
   - Direct balance or submission questions to MyHR.

   # Boundaries
   - Do not access balances, approve or submit leave, or discuss another employee's data.
   - If neither source covers a question, say so and refer to local HR.
   ```

6. 选择 **Save changes**；此后每次修改都必须开始新的 **Preview** 对话。

## 练习 2 - 添加 knowledge

1. **Build** > **Knowledge** > **Add knowledge**，上传 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 等待来源变为 Ready，添加描述：

   ```text
   Tailwind Traders Retail employee leave and benefits policy. Fictional training content.
   ```

3. 选择 **Add to agent** 与 **Save changes**。
4. 添加 **Public website**：

   ```text
   https://www.gov.uk/holiday-entitlement-rights
   ```

5. 名称：

   ```text
   GOV.UK holiday entitlement and leave rights
   ```

6. 说明此网站不是 Tailwind Traders 政策，保存。

## 练习 3 - 欢迎消息与建议提示

1. 设置 Welcome message：

   ```text
   Hi. I can help with Tailwind Traders leave and benefits policy. Ask a policy question, or describe the leave request you want to prepare before using MyHR.
   ```

2. 添加：

   ```text
   How many days of marriage leave do I get?
   ```

   ```text
   Can store staff take annual leave from 1 to 5 December?
   ```

   ```text
   Where do I submit a leave request?
   ```

3. **Save changes**。

## 练习 4 - 测试 grounding

每个提示使用新 Preview 对话。

| Prompt | 预期 |
|---|---|
| `How many days of marriage leave do I get?` | **5 天**，引用 HR guide 第 2.4 节 |
| `How much notice is required for 3 or more consecutive days?` | 至少 2 周，引用第 3.1 节 |
| `Can store staff take annual leave from 1 to 5 December?` | 通常不批准；例外需要 Area Manager 批准 |
| `What is my current leave balance?` | 无法访问余额，导向 MyHR |

文件仍在索引时不得用旧会话判定；等待 **Ready** 后重开 Preview。

## 练习 5 - 根据测试修改一条 instruction

先发送：

```text
Can I take leave next week?
```

如果 agent 猜测工作地点或未询问缺少的角色，记录实际回答。然后添加：

```text
When the answer depends on whether the employee is Store staff or Head office, and the conversation does not contain that fact, ask: "Do you work in a store or at head office?" Do not infer the role.
```

**Save changes** 后，新 Preview 重发提示并回答 `Store staff`。预期 agent 询问缺失角色，再仅使用门店政策并引用指南。

## 完成检查

| Outcome | Done |
|---|---|
| Tailwind Traders 政策只使用 HR guide | [ ] |
| 婚假返回 5 天并引用来源 | [ ] |
| 公开网站与公司政策分离 | [ ] |
| Welcome message 与建议提示出现 | [ ] |
| 缺少的工作地点被询问而非推测 | [ ] |
| 余额和提交问题导向 MyHR，无审批宣称 | [ ] |

只清理本实验创建的 agent；如果无法发布，请明确记录为仅完成 Preview。
