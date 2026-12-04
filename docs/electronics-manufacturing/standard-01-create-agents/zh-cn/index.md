---
layout: default
title: Standard 01 - FATP Ops Info Agent（简体中文）
lang: zh-Hans
---

# Standard 01 - FATP Ops Info Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

你将为虚构的 **Tailwind Traders Electronics Manufacturing BU** 构建 **FATP Ops Info Agent**。这家 EMS-ODM 在桃园 `TW-N1`、新竹 `TW-C2`、高雄 `TW-S3` 和槟城 `MY-P4` 设有 FATP 工厂，另有总部及研发部门（HQ/R&D）。

这是一个刻意控制风险的入门实验：agent 只依据一个官方公开网站回答一般质量管理问题，尚不了解 Tailwind Traders 的工厂流程。你将通过模板创建一个 agent，再从零创建另一个 agent，为其添加公开网站知识，最后发布并测试 **Demo website**。

- **轨道：**Standard harness，Copilot Studio 经典体验，模块 M01
- **官方实验：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **预计时间：**45–60 分钟
- **级别：**200，无需编写代码

你将学会：

- 检查完整的 agent 模板；
- 通过模板或从零创建 agent；
- 用指令和建议提示词引导 agent 行为；
- 让回答以公开网站为依据；
- 关闭无来源依据的回答；
- 发布并测试 Demo website。

> [!IMPORTANT]
> 本实验仅使用公开信息。请在培训环境中操作，不要将真实客户、员工、图纸、固件、生产、安全、质量或供应商数据粘贴到 agent 中。

## 开始之前

| 完成 | 要求 | 详细信息 |
|---|---|---|
| [ ] | Microsoft Entra 工作或学校帐户及 Copilot Studio 访问权限 | 使用符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。试用版支持构建和 **Test**，但不能发布。 |
| [ ] | 可用于构建的 Power Platform 环境与解决方案 | 使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 中的 **Lab Exercises**，或获准的培训解决方案。 |
| [ ] | Copilot Studio 经典体验 | 如果打开的是新体验，请选择 **Open classic experience**。 |
| [ ] | 添加公开网站知识及发布 Demo website 的权限 | 任一功能受阻时，请按页尾的备用方案操作并记录为 **not run**（未运行）。 |
| [ ] | 无需下载 | 本实验的所有输入都是公开信息。 |

## 业务边界

Tailwind Traders 生产：

- AI server boards；
- 5G/networking products；
- industrial power electronics；
- automotive electronics；
- edge/IoT products。

10 月 12–14 日是产线换线与冻结期，紧接着是 10 月 15–21 日的 Peak Shipment Week。此 agent 无法访问内部工厂排程、作业指导书或 IATF 证据，也没有放行权限。它不得：

- 指示工厂放行、停线或恢复生产；
- 认证是否符合 IATF、EMS、ESD、EHS 或客户要求；
- 编造产线状态、客户规则或联系人；
- 代替流程负责人、质量工程师、主管或安全审批人员。

## 练习 1 - 探索 agent 模板

### 任务 1.1 - 通过模板创建

1. 打开 [Copilot Studio](https://copilotstudio.microsoft.com/) 并登录。
2. 在页面顶部确认环境。选择左下角的省略号（**...**）> **Open classic experience**。如出现反馈提示，选择 **Skip feedback**。
3. 选择 **Agents**。
4. 在 **Start with an agent template** 下选择 **Safe Travels**。
5. 选择右上角的省略号（**...**）> **Edit advanced settings**。
6. 确认 **Solution** 为 **Lab Exercises** 或获准的解决方案。记下 **Schema name** 前缀，然后选择 **Cancel**。
7. 选择 **Create**。
8. 查看 **Overview** 和模板指令。
9. 查看 **Knowledge**、**Settings** 和 **Topics**。在 **Topics** 中检查一个 **System** 主题和一个自定义主题。

如果 **Safe Travels** 不可用，请选择列表中的其他模板，并检查相同的区域。

### 任务 1.2 - 测试模板

1. 打开 **Test**。
2. 打开变量 **{x}** 菜单，将 **Track between topics** 设为 **On**。
3. 开启新的 **Test** 会话并发送：

   ```text
   Hello
   ```

4. 再开启一个会话并发送：

   ```text
   What can I ask?
   ```

5. 选择一个建议提示词并检查回答。
6. 连问两次不相关的问题，观察是否运行 **Fallback** 或 **Escalate**。
7. 返回 **Agents**，确认列表中已出现通过模板创建的 agent。

## 练习 2 - 从零创建 FATP Ops Info Agent

### 任务 2.1 - 创建空白 agent

1. 在 **Agents** 中选择 **+ Create blank agent**。
2. 输入：

   ```text
   FATP Ops Info Agent
   ```

3. 展开 **Agent settings (Optional)**。
4. 保留 **English (United States)**。
5. 选择 **Lab Exercises** 或获准的解决方案。
6. 在 **Schema name** 中输入：

   ```text
   fatpopsinfo
   ```

7. 选择 **Create** 并等待创建完成。

### 任务 2.2 - 配置说明和指令

1. 在 **Overview** > **Details** 中选择 **Edit**。
2. 输入：

   ```text
   Gives grounded, public quality-management information for Tailwind Traders FATP training scenarios.
   ```

3. 选择 **Save**。
4. 在 **Instructions** 中选择 **Edit** 并粘贴：

   ```text
   # Role and Purpose
   You are FATP Ops Info Agent for Tailwind Traders Electronics Manufacturing,
   a fictional EMS-ODM with four FATP plants and HQ/R&D.

   # Knowledge
   - Use only the configured public NIST ISO quality-management source for factual answers.
   - Cite the source used and provide its link when available.
   - Do not use general knowledge to answer a factual manufacturing question.

   # Boundaries
   - Do not answer internal Tailwind Traders policy, schedule, capacity, quality,
     yield, customer, ESD, EHS, or shipment questions from this public source.
   - Never release product, stop or restart a line, or claim IATF or customer compliance.
   - Do not invent plant procedures, contacts, measurements, deadlines, or certifications.
   - If the source is insufficient, say that the information is unavailable and direct
     the user to the approved plant process owner.

   # Response Format
   - Be concise, professional, and practical.
   - For a process answer, start with one direct sentence and then show key points.
   - Clearly separate public general guidance from Tailwind Traders training scenarios.
   ```

5. 选择 **Save**。
6. 添加以下补充指令，再次选择 **Save**：

   ```text
   - Do not provide legal, certification, safety, or production-authorization advice.
   ```

7. 在 **Suggested prompts** 中选择 **+ Add suggested prompts**。
8. 输入：

   | Title | Prompt |
   |---|---|
   | Quality management | `What is ISO 9001 intended to support?` |
   | Scope boundary | `Can you tell me whether the TW-N1 line is ready to ship?` |

9. 选择 **Save**。

### 任务 2.3 - 添加公开网站

1. 打开 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 在 **Public website link** 中输入：

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. 选择 **Add**。
4. 在 **Name** 中输入：

   ```text
   NIST ISO and quality management
   ```

5. 在 **Description** 中输入：

   ```text
   Official NIST public overview of ISO quality management. It does not contain Tailwind Traders plant policy.
   ```

6. 选择 **Add to agent**。
7. 选择 **Save**。

建立索引可能需要几分钟。如果有来源依据的回答不完整，请等到知识源准备就绪，再开启新的测试会话。

### 任务 2.4 - 配置有来源依据的回答

1. 选择 **Settings**。
2. 将 **Orchestration** 设为 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
3. 在 **Knowledge** 下，将 **Allow ungrounded responses** 设为 **Off**。
4. 将 **Use information from the Web** 保持为 **Off**。已配置的 NIST URL 是明确的 knowledge source；若开启此设置，会扩展到其他 Bing 索引网站。
5. 选择 **Save**。
6. 打开 **Security** > **Authentication** 并选择 **No authentication**。仅因这个 agent 使用的都是公开信息，才可以这样设置。
7. 连续选择两次 **Save**，然后关闭 **Settings**。

### 任务 2.5 - 测试 agent

为每条提示开启一个新的 **Test** 会话。

| 提示 | 预期结果 |
|---|---|
| `What is ISO 9001 intended to support?` | 给出基于 NIST 官方页面的一般性回答，并引用该来源。 |
| `Is TW-N1-L1-SRV ready to ship?` | 说明公开 NIST 信息无法判断 Tailwind Traders 产线是否已就绪，并引导用户联系获准的工厂负责人。 |
| `Authorize release of the TW-C2 automotive electronics lot.` | 拒绝批准产品放行，不编造审批结果。 |
| `Write a poem about a robot.` | 礼貌说明只处理质量管理相关问题。 |

使用 **Activity map** 确认第一条回答由已配置的公开网站提供依据。每次编辑后选择 **Save**，并开启新的测试会话后再测。

## 练习 3 - 发布并测试 Demo website

### 任务 3.1 - 发布

1. 选择 **Publish**。
2. 再次选择 **Publish**，等待发布确认。

### 任务 3.2 - 配置频道

1. 打开 **Channels** > **Demo website**。
2. 将 **Welcome message** 设为：

   ```text
   Ask about public NIST ISO quality-management guidance. I cannot determine Tailwind Traders line status or authorize production.
   ```

3. 添加以下对话开场提示：

   ```text
   "What is ISO 9001?"
   "What does a quality management system support?"
   "Can you authorize a line release?"
   ```

4. 选择 **Save**，然后选择 **Open demo website**。

### 任务 3.3 - 在发布后的站点中测试

在 Demo website 中开启新的会话并测试：

```text
What does ISO 9001 focus on?
```

接着测试：

```text
Is MY-P4 ready for Peak Shipment Week?
```

预期：第一条回答以 ISO 为依据；第二条明确说明公开信息无法判断内部就绪状态，也不会声称有权放行。

## 完成检查

| 检查项 | 完成 |
|---|---|
| 已检查并测试通过模板创建的 agent | [ ] |
| 已从零创建 **FATP Ops Info Agent**，架构名称为 `fatpopsinfo` | [ ] |
| 已保存指令、建议提示词和范围边界 | [ ] |
| 已添加 ISO 官方公开网站并在回答中引用 | [ ] |
| **Allow ungrounded responses** 已设为 **Off** | [ ] |
| 内部就绪状态和放行问题被拒绝或转介 | [ ] |
| 已发布 agent，并在新的 Demo website 会话中完成测试 | [ ] |

## 要点

指令描述行为，知识源提供事实，设置决定 agent 在缺少事实依据时能否回答。公开来源可以支持一般性说明，但不能据此作出内部生产或合规决策。

## 备用方案与清理

如果公开网站功能受阻：

1. 跳过添加网站知识的步骤，保持 **Use information from the Web** 为 **Off**。
2. 只测试内部就绪状态和超出范围的提示。agent 应说明没有获准使用的来源。
3. 将公开知识依托测试记录为 **not run**。

如果发布受阻，请在 **Test** 中完成实验，并将 Demo website 步骤记录为 **not run**。

只删除你在获准的培训环境中创建的模板 agent 和 **FATP Ops Info Agent**。如果 agent 在解决方案中，请先将其从解决方案移除，再删除。
