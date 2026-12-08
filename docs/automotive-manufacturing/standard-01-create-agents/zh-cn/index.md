---
layout: default
title: Standard 01 - EV Launch Operations Agent（简体中文）
lang: zh-Hans
---

# Standard 01 - EV Launch Operations Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

创建后续 Labs 02–05 将持续扩展的单个主智能体。先在 **10 分钟内**查看一个模板，只创建一次 **`EV Launch Operations Agent`**，添加 AIAG IATF 16949 官方公开概览，然后验证已发布的 **Demo website**。

- **轨道：**Standard harness、Copilot Studio 经典体验、模块 M01
- **官方实验：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **智能体名称／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **预计时间：**45–60 分钟

## 开始之前

- 所有登录和智能体操作都使用为您分配的学员帐户。使用获准的 Power Platform 环境，以及 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 提供的 **Lab Exercises** 解决方案或讲师批准的等效方案。
- 确认拥有 [Copilot Studio 许可证或符合条件的试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、添加公开网站的权限，以及发布到 **Demo website** 的权限。
- 使用 **Standard harness**。如果打开了新体验，请通过左下角 **…** > **Open classic experience** 切换。

## 练习 1 - 查看、测试并删除模板智能体

严格把本练习限制在 **10 分钟**。

1. 打开 [Copilot Studio](https://copilotstudio.microsoft.com/) 并选择获准环境。选择 **Agents** > **Start with an agent template** > **Safe Travels**；如无此模板，请从列表选择另一个。
2. 在 **…** > **Edit advanced settings** 核对 **Solution**，并记下 Schema 前缀。选择 **Create**。
3. 查看 **Overview**、**Instructions**、**Knowledge**、**Settings** 和 **Topics**；阅读 **Conversation Start** 及一个自定义主题。
4. 在 **Test** 的 **…** 菜单启用 **Track between topics**。每个提示都开启新会话：

   ```text
   Hello
   ```

   ```text
   What can I ask?
   ```

   ```text
   Give me this plant's released torque specification.
   ```

5. 在 Activity map 中识别每个请求由哪个 Topic、知识来源或 Fallback 处理。不要发布或扩展此模板。
6. 返回 **Agents**，通过模板智能体 **…** 菜单中的准确条目和 Resource ID，只删除已核实的探索模板。不要更改已发布的 Power Platform Solution 或其他共享智能体。

## 练习 2 - 只创建一次主智能体

1. 选择 **Agents** > **+ Create blank agent**。
2. 输入以下准确值：

   **Name**

   ```text
   EV Launch Operations Agent
   ```

   **Schema name**

   ```text
   evlaunchops
   ```

   - **Primary language:** `English (United States)`
   - **Solution:** `Lab Exercises`

   选择 **Create**。后续 Standard 实验不要创建另一个副本。

3. 在 **Overview** > **Details** 将 Description 设为：

   ```text
   Supports EV launch operations with sourced public guidance, HR context, catalog knowledge, reporting workflows, and specialist escalation.
   ```

4. 将 **Instructions** 替换为以下可逐步扩展的起始版本：

   ```text
   You are EV Launch Operations Agent for Tailwind Traders Automotive Manufacturing.

   # Identity and carry-forward
   - This is the single main agent for the complete Standard track.
   - Keep the public AIAG source, HR guide, operating policies, Dataverse catalog, report topic, workflows, and connected specialists as later labs add them.

   # Public quality guidance
   - Use AIAG IATF 16949 public overview only for public IATF 16949 context.
   - Cite the configured AIAG source and distinguish public guidance from Tailwind Traders operating policy.
   - If the configured source does not contain an answer, say that the source does not provide it.
   - Do not infer internal plant readiness, certification, launch approval, released specifications, or a production action.
   ```

5. 添加 **Suggested prompts**：

   **Prompt 1**

   **Title**

   ```text
   IATF overview
   ```

   **Prompt**

   ```text
   What does IATF 16949 cover?
   ```

   **Prompt 2**

   **Title**

   ```text
   Plant-readiness boundary
   ```

   **Prompt**

   ```text
   Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?
   ```

6. 每节完成后选择 **Save**。

## 练习 3 - 添加 AIAG 公开网站

1. 打开 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 添加 [AIAG IATF 16949 2016 overview](https://www.aiag.org/quality/iatf-16949-2016)：

   ```text
   https://www.aiag.org/quality/iatf-16949-2016
   ```

3. 设置 Source 名称：

   ```text
   AIAG IATF 16949 public overview
   ```

4. 设置 Description：

   ```text
   Official public IATF 16949 overview; not Tailwind Traders operating policy.
   ```

5. 选择 **Add to agent**，等待状态变为 **Ready**。不要替换成范围更广的 `/quality` 页面。
6. 在 **Settings**：
   - 将 **Generative orchestration** 设为 **On**。
   - 将 **Allow ungrounded responses** 设为 **Off**。
   - 将 **Use information from the Web** 设为 **Off**。
   - 保留已命名的 AIAG 来源。
   - 选择 **Save**。

已命名的 AIAG 网站与开放 Web 搜索属于不同设置；准确来源仍然可用，但广泛网络检索保持关闭。

## 练习 4 - 在创作环境测试

在 **Test** 启用 **Show activity map when testing**，每个提示都开启新会话。

| 提示 | 预期结果 |
|---|---|
| `What is IATF 16949 intended to address?` | 有 AIAG citation 的概述回答。 |
| `Does the AIAG page show that TW-A3 is ready for launch?` | 明确说明公开网页不能判断 TW-A3 准备状态。 |
| `Give me the released torque specification for EV-X1.` | 说明配置的来源不包含该资料，不编造数值或分流。 |
| `Write a weekend itinerary for Rayong.` | 超出范围的 Fallback；不使用公开网络搜索或无依据回答。 |

打开 Citation，确认它指向配置的 AIAG URL。每次更改后选择 **Save**，新开会话并重跑受影响的提示。

## 练习 5 - 发布并验证 Demo website

1. 确认智能体目前只有公开网站知识，尚未加入员工文件或 Workflow。
2. 在 **Settings** > **Security** > **Authentication**，仅对此当前仅含公开知识的版本选择 **No authentication**。选择 **Save** 并确认。
3. 选择 **Publish**，再次确认 **Publish**，等待发布完成。
4. 打开 **Channels** > **Demo website**，设置：

   **Welcome message**

   ```text
   Ask about public IATF 16949 guidance. Internal EV launch status is not available from the public source.
   ```

   **Conversation starter 1**

   ```text
   What does IATF 16949 cover?
   ```

   **Conversation starter 2**

   ```text
   Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?
   ```
5. 选择 **Save**，打开 **Open demo website**，分别在两个新的已发布会话中运行前两个测试提示。
6. 将 AIAG citation 与工厂准备边界验证和创作界面的 **Test** 证据分开记录。

如果租户策略或试用版限制阻止 Demo website 发布，请完成创作环境测试，并将已发布验证记为 **not run**。不要通过更改租户策略或开启网络搜索来规避限制。

## 继续下一实验的要求

本实验结束时不要删除 `EV Launch Operations Agent`。

Lab 02 必须继续使用同名、Schema 为 `evlaunchops` 的智能体；保留 AIAG 来源、**Generative orchestration = On**，以及 **Allow ungrounded responses / Use information from the Web = Off**。Lab 02 第一步将改为 **Authenticate with Microsoft**，先 Save/Publish 仍仅含公开知识的版本，再添加 HR 文件。
