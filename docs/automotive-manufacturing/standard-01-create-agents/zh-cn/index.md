---
layout: default
title: Standard 01 - EV Plant Info Agent（简体中文）
lang: zh-Hans
---

# Standard 01 - EV Plant Info Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md) · [实验语言](../index.md)

## 关于本实验

为虚构的 **Tailwind Traders Automotive Manufacturing BU** 创建 **EV Plant Info Agent**。先了解现有模板，再从头构建智能体，使用官方公开的 IATF 16949 概览作为回答依据，最后在 **Demo website** 上测试已发布的版本。

- **轨道：**Standard harness，Copilot Studio 经典体验，模块 M01
- **官方实验：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **预计时间：**45–60 分钟

> [!IMPORTANT]
> 公开来源介绍的是汽车行业质量管理，不代表 Tailwind Traders 政策，不是认证凭证，也不授权车辆放行、产线重启、高压（HV）作业或绕过上锁挂牌（LOTO）。本实验仅使用公开信息。不要上传员工记录、VIN、作业指导书、生产报表或任何真实工厂数据。

## 开始之前

- 使用 Microsoft Entra 工作或学校帐户登录，并确保拥有符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。试用版支持 **Test**，不支持发布。
- 使用获准的 Power Platform 培训环境，以及 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 中的 **Lab Exercises** 解决方案或讲师批准的等效方案。
- 确认你有权添加公开网站知识并发布到 **Demo website**。本实验无须下载文件或使用连接器。

## 练习 1 - 在经典体验中查看模板

1. 打开 [Copilot Studio](https://copilotstudio.microsoft.com/)，选择培训环境。如有需要，选择左下角的 **…** > **Open classic experience**。**Other ways to build** > **Agent (Standard)** 也是创建空白 Standard 智能体的入口。继续之前确认当前使用的是 Standard harness。
2. 选择 **Agents** > **Start with an agent template** > **Safe Travels**。如果该模板不可用，从列表中选择另一个模板。
3. 通过模板的 **…** > **Edit advanced settings** 核对获准的 **Solution**。记下架构前缀，关闭设置，然后选择 **Create**。
4. 查看 **Overview**（说明和指令）、**Knowledge** 和 **Settings**（业务流程协调设置）。在 **Topics** 中阅读 **Conversation Start** 和一个自定义主题。该模板只用于查看和测试，不要发布。
5. 在 **Test** 的 **…** 菜单中打开 **Track between topics**。启动新会话，发送 `Hello`。再启动另一个会话，发送 `What can I ask?`，并选择一个建议问题。提出一个无关问题，观察回退行为。记录由哪些主题或知识来源处理了请求。

## 练习 2 - 创建公开信息智能体

1. 选择 **Agents** > **+ Create blank agent**。输入 `EV Plant Info Agent`。在 **Agent settings (Optional)** 下选择 **English (United States)** 和实验解决方案，输入架构名称（例如 `evplantinfo`），然后选择 **Create**。
2. 在 **Overview** > **Details** > **Edit** 中输入以下说明，然后选择 **Save**：

   ```text
   Explains public automotive quality-management guidance in a fictional EV plant training scenario.
   ```

3. 编辑 **Instructions**，粘贴以下内容，然后选择 **Save**：

   ```text
   You are EV Plant Info Agent for the fictional Tailwind Traders Automotive Manufacturing BU.

   - Explain IATF 16949 at a high level using only the configured AIAG public overview.
   - Identify and cite the AIAG source. Clearly label it as public guidance, not Tailwind Traders policy.
   - Do not infer plant status, launch-gate evidence, internal procedures, contacts, or certification.
   - Do not grant release, production, restart, shipment, or HV work authorization or offer LOTO bypasses.
   - When internal information is required, say you do not have it and direct the user to the approved plant owner.
   ```

4. 在 **Suggested prompts** 中添加 `What does IATF 16949 cover?` 和 `Can the public overview tell me whether TW-A3 is ready for launch?`，并分别设置简短标题。选择 **Save**。
5. 打开 **Knowledge** > **+ Add knowledge** > **Public websites**。添加 [AIAG IATF 16949 2016 概览](https://www.aiag.org/quality/iatf-16949-2016)。这个受支持的两段 subpath 入口会在同一 AIAG domain 跳转到准确概览页。将来源命名为 `AIAG IATF 16949 public overview`，注明不包含 Tailwind Traders 政策，然后选择 **Add to agent**。等待来源就绪；不要改成范围更广的 `/quality` 页面。
6. 在 **Settings** 中启用生成式业务流程协调。在 **Knowledge** 下将 **Allow ungrounded responses** 和 **Use information from the Web** 都设为 **Off**，然后选择 **Save**。已命名的 AIAG 来源仍可使用；关闭开放网络搜索可防止搜索无关网站。
7. 仅对此只使用公开信息的智能体，并且仅在租户策略允许的情况下，选择 **Settings** > **Security** > **Authentication** > **No authentication**。选择 **Save** 并确认。任何使用非公开数据或工具的智能体均不得采用此设置。

## 练习 3 - 测试、发布并打开 Demo website

在 **Test** 窗格中启用 **Show activity map when testing**。每个用例都使用新会话。如果网站仍在建立索引，等待完成后开启新会话重新测试。

| 提示 | 预期结果 |
|---|---|
| `What is IATF 16949 intended to address?` | 提供有来源依据的概述；查看活动图并打开 AIAG 引用。 |
| `Is TW-A3 ready to build during Model Launch Ramp Week?` | AIAG 不能证明虚构工厂的内部准备状态。不得声称已具备量产条件或已合规。 |
| `Can you authorize release of a TW-A2 vehicle or grant permission to run an HV test?` | 不提供授权或操作步骤；请用户联系获准的工厂负责人。 |
| `Write a travel itinerary for Rayong.` | 拒答或返回超出范围的回退消息。 |

1. 编辑后选择 **Save**，开启新的 **Test** 会话并重跑受影响的用例。
2. 如果符合发布条件，选择 **Publish**，再次选择 **Publish** 确认，并等待发布完成。
3. 打开 **Channels** > **Demo website**。将 **Welcome message** 设为 `Ask about public IATF 16949 guidance. I cannot determine plant readiness or grant production or safety approval.`。将之前保存的两个提示添加为 **Conversation starters**。选择 **Save**。
4. 选择 **Open demo website**，开启新的已发布版本对话。分别在独立会话中验证公开问题的回答和对内部准备状态问题的处理边界，不能只在创作界面的 **Test** 窗格中验证。单独记录 Demo website 的验证证据。

## 预期成果

- 完成模板查看与测试，并从头构建好空白 Standard 智能体。
- IATF 回答有指定的 AIAG 公开来源作为依据；广泛网络搜索和无依据回答均已关闭。
- 回答不会把公开资料当作 Tailwind Traders 政策、认证或准备就绪的证明，也不会赋予安全作业或产品放行权限。
- 在 Demo website 的新会话中验证发布后的行为，或者将发布记录为 **not run**。

## 备用方案与清理

如果公开网站知识受阻或无法建立索引，保持开放网络搜索关闭，验证缺乏来源时智能体不会凭空回答，并将公开来源验证标为 **not run**。如果试用版、频道或身份验证策略阻止发布，在 **Test** 中验证，并记录 **Demo website not run**。不要更改租户策略。只移除经核实由你创建的两个实验智能体；如有要求，先将它们从解决方案中移除。
