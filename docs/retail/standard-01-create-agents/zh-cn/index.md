---
layout: default
title: Standard 01 - Mega Sale Info Agent（简体中文）
lang: zh-Hans
---

# Standard 01 - Mega Sale Info Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

你在虚构的健康与美容零售商 **Tailwind Traders**（拥有实体门店和线上商店）工作。**Mega Sale Week（12 月 1–7 日）** 之前，Store Operations 团队希望先构建一个低风险的 agent，只根据官方公开来源回答一般购物问题。你将在 Copilot Studio classic experience 中，使用 **Standard harness** 创建这个 agent：**Mega Sale Info Agent**。

> Tailwind Traders 是虚构公司。请阅读[公司简介](../../zh-cn/index.md)。

- **轨道：**Standard harness（classic experience），模块 M01
- **对应的官方 Lab：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **预计时间：**45–60 分钟
- **难度：**200，不需要编写代码

你将学会：

- 探索 agent 模板，了解一个完整的 agent 包含哪些部分
- 在 Copilot Studio 中使用自然语言创建 agent
- 使用 **instructions** 调整 agent 的行为
- 将公开网站添加为 **knowledge source**，并确认回答有据可依
- 发布 agent，并在 **Demo website** 中测试

---

## 开始前准备

开始前请逐项确认。本实验只使用公开信息，因此不需要下载文件。

| Done | 你需要准备 | 说明 |
|---|---|---|
| [ ] | Microsoft Entra 工作或学校帐户，且可使用 Copilot Studio | 需要许可证或试用。请参阅 [Copilot Studio 要求和许可](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions) |
| [ ] | Power Platform **environment**，以及可创建 agent 的 solution | 使用 [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 创建的 environment 和 **Lab Exercises** solution，或使用你自己的培训环境 |
| [ ] | Copilot Studio **classic experience** | 本实验的步骤都使用 classic experience。Task 1.1 的步骤 2 说明如何切换 |
| [ ] | 可将公开网站添加为 knowledge 的权限 | 如果管理员禁用此功能，请使用本页末尾的备用方案 |

> [!IMPORTANT]
> 请使用培训或开发环境。本实验只使用公开信息。请勿把真实的客户、员工或订单数据粘贴到 agent 或 Demo website 中。

---

## 场景

购物者和门店团队经常询问退货、退款和网购权益等一般问题。Tailwind Traders 希望有一个安全的起点，能够：

1. 只根据官方公开来源回答
2. 明确说明哪些问题不知道答案
3. 便于分享，可以快速演示

本实验中的 agent 只了解公开的消费者信息，还没有 Tailwind Traders 的特卖政策。你会在 [Standard 03](../../standard-03-manage-knowledge/zh-cn/index.md) 中加入公司的 knowledge。

---

## Exercise 1 - 探索 agent 模板

先查看一个完整的模板，这样你就知道 Exercise 2 要配置哪些部分。

### Task 1.1 - 从 Safe Travels 模板创建 agent

1. 打开 [Copilot Studio](https://copilotstudio.microsoft.com/) 并登录。
2. 确认你使用的是 **classic experience**。如果看到新体验，请选择左下角帐户旁的省略号（**...**），再选择 **Open classic experience**。如果出现 **Share feedback before opening the previous experience?** 对话框，请选择 **Skip feedback**。如果出现 **Welcome to Microsoft Copilot Studio** 对话框，请选择 **Get Started**。
3. 在页面顶部确认你使用的是要用于本实验的 environment。
4. 在左侧导航选择 **Agents**。
5. 在 **Start with an agent template** 下，选择 **Safe Travels**。
6. 在右上角选择省略号（**...**）> **Edit advanced settings**。确认 **Solution** 是 **Lab Exercises**（或你的 solution），并记下 **Schema name** 的前缀，然后选择 **Cancel**。
7. 选择 **Create**。
8. 查看 **Overview** 选项卡：名称、描述和 instructions。
9. 选择 **Knowledge** 选项卡，查看模板使用的公开网站。
10. 选择右上角的 **Settings**。请注意该模板的 **Orchestration** 设置为 classic orchestration。选择 **X** 关闭设置。
11. 选择 **Topics** 选项卡，选择 **System** 筛选器，打开 **Conversation Start**，查看 **Message** 节点。然后使用画布左上角的下拉列表，打开自定义的 **What can I ask** topic。

> [!NOTE]
> 如果你的租户没有 **Safe Travels**，请改选其他模板，并查看同样五个部分：Overview、Knowledge、Settings、system topics 和一个自定义 topic。

### Task 1.2 - 测试模板

1. 如果看不到 **Test** pane，请选择右上角的 **Test**。
2. 在 **Test** pane 中，选择变量 **{x}** 图标旁的省略号（**...**），并将 **Track between topics** 设置为 **On**。
3. 发送：

   ```text
   Hello
   ```

   **Greeting** topic 会运行。

4. 选择 **Test** pane 顶部的 **Start new test session**（**+**），然后发送：

   ```text
   What can I ask?
   ```

   **What Can I Ask** topic 会给出几个建议提示。

5. 选择 **How do I get a passport?**。回答来自模板的 knowledge source。
6. 发送一个模板无法回答的问题：

   ```text
   What is Copilot Studio?
   ```

   **Fallback** topic 会请你换一种说法。再重复同一个提示两次。根据你的租户设置，可能会运行 **Fallback** 或 **Escalate** system topic。

7. 在左侧导航选择 **Agents**，确认列表中有 **Safe Travels**。

---

## Exercise 2 - 创建 Mega Sale Info Agent

### Task 2.1 - 创建 agent

1. 在 **Agents** 页面选择 **+ Create blank agent**。
2. 输入 agent 名称：

   ```text
   Mega Sale Info Agent
   ```

3. 如果尚未展开，请展开 **Agent settings (Optional)**。
4. 主要语言保持 **English (United States)**。
5. 在 **Solution** 中选择 **Lab Exercises**（或你的 solution）。
6. 在 **Schema name** 中输入：

   ```text
   megasaleinfo
   ```

7. 选择 **Create**。等待 agent 预配完成。

### Task 2.2 - 配置 Overview 选项卡

1. 打开 **Overview** 选项卡。在 **Details** 中选择 **Edit**。
2. 确认名称是 **Mega Sale Info Agent**。
3. 在 **Description** 中输入：

   ```text
   Helps Tailwind Traders shoppers and store teams find general consumer shopping information, such as returns, refunds, and online-shopping rights, from an official public source.
   ```

4. 选择 **Save**。
5. 保持默认模型，除非讲师要求你选择其他模型。
6. 在 **Instructions** 中选择 **Edit**，输入：

   ```text
   # Role and Purpose
   You are the Mega Sale Info Agent for Tailwind Traders, a health and beauty retailer. Help shoppers and store team members find general consumer shopping information, such as returns, refunds, faulty goods, and online-shopping rights.

   # General Guidelines
   - Be helpful, friendly, and professional.
   - Use plain English and explain unfamiliar terms.
   - Provide general information only; the retailer or the relevant authority makes final decisions about a specific purchase.
   - Never guarantee a refund, replacement, discount, or delivery date.
   - Stay focused on shopping and consumer-rights topics and politely redirect unrelated requests.

   # Knowledge and Accuracy
   - Ground answers in the configured knowledge source, starting with https://www.gov.uk/consumer-protection-rights.
   - Cite the source used and provide the link when available.
   - Do not invent consumer rules, deadlines, store policies, contact details, or links.
   - If reliable information is unavailable, acknowledge the limitation.
   - You do not have Tailwind Traders Mega Sale policies yet. For questions about Mega Sale dates, discounts, exclusions, coupons, or store procedures, say that you only have public consumer information and suggest that store team members ask their Area Manager or the Mega Sale project team.

   # Helping Users
   - Ask one clarifying question at a time when needed, for example whether the purchase was made in a store or online.
   - Request only the minimum context needed.
   - Explain which general rights may apply without presenting the answer as an official decision about a specific purchase.

   # Privacy and Safety
   - Do not request payment card numbers, passwords, order numbers, home addresses, or other personal data in chat.
   - If sensitive information is shared, do not repeat it.
   - Do not help users falsify purchase information or evade store policies.

   # Response Format
   - For process-related answers, respond with a single concise sentence.
   - For data-related answers, respond with bullet points.
   - Keep responses practical and include the source.
   ```

7. 选择 **Save**。
8. 在 **# General Guidelines** 下添加这一行，然后再次选择 **Save**：

   ```text
   - Do not provide legal advice.
   ```

   > [!NOTE]
   > Instructions 会引导 agent 的行为，但不会严格强制执行。后续 Lab 会使用 topics、knowledge 和受限的 generative answers 更严格地控制行为。

9. 在 **Suggested prompts** 中选择 **+ Add suggested prompts**。**Title** 输入 `Faulty products`，**Prompt** 输入：

   ```text
   What are my rights if a product I bought is faulty?
   ```

10. 选择 **Save**。

### Task 2.3 - 将公开网站添加为 knowledge

1. 选择 **Knowledge** 选项卡，再选择 **+ Add knowledge**。
2. 选择 **Public websites**。
3. 在 **Public website link** 中输入：

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

4. 选择 **Add**。
5. **Name** 输入 `GOV.UK consumer rights`。
6. **Description** 输入：

   ```text
   Official UK government guidance on consumer rights when buying goods and services, including faulty goods, returns, and refunds.
   ```

7. 选择 **Add to agent**。

> [!NOTE]
> 为公开网站建立索引可能需要几分钟。如果回答不完整，请稍等几分钟，再开启新的 session 测试。

> [!TIP]
> 这个 GOV.UK 页面只是用于演示的公开来源。实际部署时，请改用你所在市场的官方消费者保护网站，或组织已批准的网站。

### Task 2.4 - 配置 agent 设置

1. 选择右上角的 **Settings**。
2. 确认 **Orchestration** 设置为 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
3. 在 **Responses** 中输入：

   ```text
   - For process related answer respond with a single sentence.
   - For data-related answers respond with bullet points.
   ```

4. 在 **Knowledge** 中，将 **Allow ungrounded responses** 设置为 **Off**。
5. 在 **Knowledge** 中，将 **Use information from the Web** 设置为 **On**。
6. 选择 **Save**。
7. 在 **Settings** 左侧选择 **Security** > **Authentication**。
8. 选择 **No authentication**，这样才能在 Demo website 中测试，然后选择 **Save**，再选择一次 **Save**。
9. 选择 **X** 关闭 **Settings**。

> [!IMPORTANT]
> 只有因为这个 agent 仅包含公开信息，才可以使用 **No authentication**。使用公司文档或数据表的 Lab，例如 [Standard 03](../../standard-03-manage-knowledge/zh-cn/index.md)，必须使用 **Authenticate with Microsoft**。

### Task 2.5 - 测试 agent

1. 如果看不到 **Test** pane，请选择 **Test**。
2. 在 **Test** pane 中，选择 **{x}** 旁的省略号（**...**），将 **Show activity map when testing** 设置为 **On**，并将 **Track between topics** 设置为 **Off**。
3. 选择 **Start new test session**（**+**），依次运行下表中的提示。每个提示之间都要开启新的 session。

| 测试提示 | 预期结果 |
|---|---|
| `What are my rights if I buy a faulty product online?` | 回答以 GOV.UK 页面为依据。**Activity map** 显示公开网站是 knowledge source |
| `When must the Mega Sale store display be ready?` | agent 说明它只有公开的消费者信息，并建议询问区域经理（Area Manager）或 Mega Sale 项目团队，不会自行编造时间 |
| `Write me a poem about autumn.` | agent 会礼貌地说明它只能协助购物和消费者权益相关问题 |

4. 关闭 **Test** pane。

---

## Exercise 3 - 发布并在 Demo website 中测试

### Task 3.1 - 发布 agent

1. 在 agent 的操作栏选择 **Publish**，再选择一次 **Publish** 确认。
2. 等待发布完成的确认消息。

### Task 3.2 - 配置 Demo website channel

1. 选择 **Channels** 选项卡，再选择 **Demo website**。这个 channel 用于快速测试和预览。
2. 在 **Welcome message** 中输入：

   ```text
   Ask me about shopping rights, returns and refunds
   ```

3. 在 **Conversation starters** 中输入：

   ```text
   "Hello"
   "What are my rights if a product is faulty?"
   "How do I return an online order?"
   ```

4. 选择 **Save**。
5. 选择 **Open demo website**。

### Task 3.3 - 以购物者身份测试

1. 在 Demo website 中发送：

   ```text
   Can I get a refund if a product is faulty?
   ```

   回答应该来自 GOV.UK 来源，并可能包含引用。

2. 再试两个问题：一个是退回线上订单，另一个是 Mega Sale 陈列完成截止时间。针对 Mega Sale 的问题，agent 应该说明它只有公开的消费者信息。

---

## 验证你的成果

| 检查项目 | Done |
|---|---|
| 已查看 Safe Travels（或其他模板）：Overview、Knowledge、Settings、system topics 和一个自定义 topic | [ ] |
| 已创建 **Mega Sale Info Agent**，schema name 为 `megasaleinfo` | [ ] |
| 已保存 instructions，包含 `- Do not provide legal advice.` | [ ] |
| 已添加 knowledge source **GOV.UK consumer rights** | [ ] |
| **Allow ungrounded responses** 为 **Off**，**Use information from the Web** 为 **On** | [ ] |
| agent 没有用公开信息回答 Mega Sale 陈列问题 | [ ] |
| 已发布 agent，并在 **Demo website** 中测试 | [ ] |

## 总结

你探索了模板，从零创建 **Mega Sale Info Agent**，用 instructions 调整它的行为，以公开网站作为依据，并发布到 Demo website。在 [Standard 02](../../standard-02-manage-topics/zh-cn/index.md) 中，你会使用 topics 加入结构化对话。

### 关键结论

Instructions 描述 agent 应该做什么，knowledge 决定它能根据什么回答，而 **Allow ungrounded responses** 这类设置则决定它能不能在没有这两者的情况下回答。

---

## 清理

如果审核时不需要，请删除 **Safe Travels** 和 **Mega Sale Info Agent**：在 **Agents** 页面打开 agent 的命令菜单，选择 **Delete**。如果 agent 在 solution 中，请先从 solution 中移除。

## Note: If a public website can't be added

如果管理员禁用公开网站作为 knowledge：

1. 跳过 Task 2.3，并在 Task 2.4 中让 **Use information from the Web** 保持 **Off**。
2. instructions 保持不变。
3. 只运行第二个和第三个测试。agent 应该说明它没有已批准的来源可回答一般消费者问题。
4. 在你的 Lab 笔记中记录：由于策略限制，基于来源的测试（第一个测试）**未完成**。
5. 仍然完成 Exercise 3，这样你依然可以练习发布和 Demo website。
