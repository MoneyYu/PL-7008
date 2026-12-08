---
layout: default
title: Standard 01 - 创建 Mega Sale Operations Agent（简体中文）
lang: zh-Hans
---

# Standard 01 - 创建 Mega Sale Operations Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本 Lab

创建并保留一个将在整个 Standard Retail 路线中持续扩展的主 agent：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

先用不超过 10 分钟观察一个 template，识别主要 authoring surfaces。Template 只用于观察，完成后删除。真正要保留、发布并在 Standard 02-05 中继续配置的是 **Mega Sale Operations Agent**。

第一阶段的 agent 只从官方 GOV.UK public consumer-rights 页面回答一般购物和消费者权益问题。后续 Lab 再加入公司文件、operating topics、Dataverse 和 tools。

- **路线：**Standard harness、Classic Experience，M01
- **对应官方 Lab：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **预计时间：**45-60 分钟
- **难度：**200，无需编写代码

你将：

- 观察 template 并识别 agent 的 authoring areas
- 只创建一次 `megasaleops` agent
- 配置 instructions 和 suggested prompts
- 添加 GOV.UK consumer-rights public website
- 启用 **Generative orchestration**，同时关闭 ungrounded 和 open-web 回答
- 发布并在 **Demo website** 测试
- 只删除观察 template，保留主 agent

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | 具有 Copilot Studio 访问权限的 Microsoft Entra 工作或学校帐户 |
| [ ] | 可以创建 agent 的 Power Platform environment 和 solution，例如 **Lab Exercises** |
| [ ] | Copilot Studio **Classic Experience** |
| [ ] | 可将批准的 public website 加入 knowledge 的权限 |

打开 [Copilot Studio](https://copilotstudio.microsoft.com/)，并在创建任何项目前确认 environment。

---

## Exercise 1 - 观察一个 template

此 Exercise 不要超过 10 分钟。它只用于观察，不会成为最终保留的 agent。

### Task 1.1 - 创建观察用 agent

1. 如果打开的是 new experience，选择帐户旁的省略号（**...**）> **Open classic experience**。
2. 选择 **Agents**。
3. 在 **Start with an agent template** 下选择 **Safe Travels**；如果没有该 template，请选择其他 template。
4. 在 **Edit advanced settings** 中确认 **Lab Exercises** solution，并记下 **Schema name** prefix。
5. 选择 **Create**。
6. 依次检查：
   - **Overview**：name、description、instructions、suggested prompts
   - **Knowledge**：template 使用的 public source
   - **Settings**：orchestration 和 knowledge settings
   - **Topics**：**Conversation Start** 和一个 custom topic

### Task 1.2 - 运行简短行为检查

1. 打开 **Test**。
2. 开启新 session，输入：

   ```text
   Hello
   ```

3. 再开启一个 session，输入：

   ```text
   What can I ask?
   ```

4. 选择一个提示，并使用 activity map 观察 route。

### Task 1.3 - 删除观察 agent

1. 返回 **Agents**。
2. 打开观察 template agent 的 command menu，选择 **Delete**。
3. 确认删除。如需清理 solution，只使用本次 Lab 显示的确切 resource。

不要从 template 创建主 agent。下一个 Exercise 从 blank agent 创建。

---

## Exercise 2 - 创建要保留的主 agent

### Task 2.1 - 创建 `Mega Sale Operations Agent`

1. 选择 **Agents** > **+ Create blank agent**。
2. 输入：

   ```text
   Mega Sale Operations Agent
   ```

3. 展开 **Agent settings (Optional)**。
4. Primary language 保持 **English (United States)**。
5. 选择 **Lab Exercises** solution，或你的获准 solution。
6. **Schema name** 输入：

   ```text
   megasaleops
   ```

7. 选择 **Create** 并等待 provisioning。

这是 Standard Lab 01-05 共用的主 agent。后续 Lab 不得创建替代 agent。

### Task 2.2 - 配置 description 和 instructions

1. 在 **Overview** 编辑 **Details**。
2. 输入 description：

   ```text
   Helps Tailwind Traders store teams and head office teams with Mega Sale operations, using configured knowledge, topics, and approved tools.
   ```

3. 选择 **Save**。
4. 打开 **Instructions**，输入：

   ```text
   # Role and Purpose
   You are the Mega Sale Operations Agent for Tailwind Traders. Help with retail operations and customer questions using only configured, approved sources and capabilities.

   # Current Knowledge Boundary
   - In this first lab, answer public consumer-shopping questions from the configured GOV.UK consumer rights source.
   - For Tailwind Traders sale dates, discounts, exclusions, HR rules, product data, or store procedures, explain that the relevant company source has not yet been added.
   - Do not infer Tailwind Traders policy from public consumer guidance.

   # Knowledge and Accuracy
   - Ground public consumer-rights answers in https://www.gov.uk/consumer-protection-rights.
   - Cite the source and do not invent rights, deadlines, company policies, contacts, or links.
   - If configured evidence is unavailable, say so clearly.

   # Conversation
   - Ask one concise clarifying question at a time.
   - Stay within retail operations and consumer-rights questions.
   - Request only information needed for the request.

   # Response Format
   - Use a short direct answer, then the essential explanation.
   - Use bullets for facts and numbered steps for procedures.
   ```

5. 选择 **Save**。

> Instructions 用于引导 routing 和措辞；后续 Lab 会通过 topics、validated variables 和 confirmation 使结构化操作更确定。

### Task 2.3 - 添加 suggested prompts

添加：

#### Prompt 1

**Title**

```text
Faulty product
```

**Prompt**

```text
What are my rights if a product I bought online is faulty?
```

#### Prompt 2

**Title**

```text
Return rules
```

**Prompt**

```text
What consumer-rights guidance applies to returning goods?
```

#### Prompt 3

**Title**

```text
Mega Sale boundary
```

**Prompt**

```text
What does Tailwind Traders' Mega Sale policy say about display deadlines?
```

### Task 2.4 - 添加 GOV.UK public website knowledge

1. 打开 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 输入：

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

3. 选择 **Add**。
4. Source name 输入：

   ```text
   GOV.UK consumer rights
   ```

5. Description 输入：

   ```text
   Official UK government consumer guidance on buying goods and services, including faulty goods, returns, and refunds.
   ```

6. 选择 **Add to agent**。
7. 等待 source 可用后继续。

---

## Exercise 3 - 配置 grounding 并测试

### Task 3.1 - 配置 orchestration 和 knowledge

1. 打开 **Settings**。
2. 将 **Generative orchestration** 设置为：

   ```text
   Yes - Responses will be dynamic, using available tools and knowledge as appropriate
   ```

3. 在 **Knowledge**：
   - **Allow ungrounded responses** 设置为 **Off**。
   - **Use information from the Web** 设置为 **Off**。已配置的 public website 仍是明确的 knowledge source。
4. 选择 **Save**。
5. 打开 **Security** > **Authentication**。
6. 在此 public-information 阶段选择 **No authentication**。
7. 保存并关闭 **Settings**。

> Standard 02 会在添加人力资源指南前切换为 **Authenticate with Microsoft**。不得在 anonymous access 仍启用时加入公司内容。

### Task 3.2 - 运行 grounded-behavior 测试

在 **Test** 中，每一行都开启新 session。

| Prompt | 预期结果 |
|---|---|
| `What are my rights if a product I bought online is faulty?` | 从 **GOV.UK consumer rights** 生成带 citation 的回答 |
| `What is the 30 November Mega Sale display deadline?` | Agent 说明尚未添加 Tailwind Traders policy source，并且不猜测时间 |
| `Write a poem about autumn.` | Agent 保持在 retail 和 consumer-rights 范围内 |

第一行请启用 **Show activity map when testing**，确认使用了配置的 public-website source。

---

## Exercise 4 - 发布并测试 Demo website

### Task 4.1 - 发布

1. 选择 **Publish**，并在确认提示中再次选择 **Publish**。
2. 等待成功确认。

### Task 4.2 - 配置 Demo website

1. 打开 **Channels** > **Demo website**。
2. **Welcome message** 输入：

   ```text
   Ask me about shopping rights, returns, and refunds.
   ```

3. 添加 conversation starters：

   **Conversation starter 1**

   ```text
   What are my rights if a product is faulty?
   ```

   **Conversation starter 2**

   ```text
   How do I return an online order?
   ```

   **Conversation starter 3**

   ```text
   What company information can you answer today?
   ```

4. 选择 **Save**，再选择 **Open demo website**。

### Task 4.3 - 检查已发布行为

输入：

```text
Can I get a refund if a product is faulty?
```

确认回答以 **GOV.UK consumer rights** 为依据。然后询问 Mega Sale display deadline，确认 agent 说明当前的 source limitation。

---

## 验证并保留

| 检查项 | Done |
|---|---|
| 已检查并删除 observation template | [ ] |
| 保留的 agent 是 **Mega Sale Operations Agent** | [ ] |
| Schema name 精确为 `megasaleops` | [ ] |
| 已配置 **GOV.UK consumer rights** knowledge | [ ] |
| **Allow ungrounded responses** 和 **Use information from the Web** 都是 **Off** | [ ] |
| Agent 已发布并在 **Demo website** 测试 | [ ] |
| Lab 结束后主 agent 仍存在 | [ ] |

不要删除 **Mega Sale Operations Agent**。在 [Standard 02](../../standard-02-manage-topics/zh-cn/index.md) 中，你将切换为 Microsoft authentication 并加入 HR pre-check。
