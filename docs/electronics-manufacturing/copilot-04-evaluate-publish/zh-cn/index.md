---
layout: default
title: Copilot 04 - Manufacturing Ops Policy Evaluation and Publish（简体中文）
lang: zh-Hans
---

# Copilot 04 - Manufacturing Ops Policy Agent + Quality Escalation Specialist（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

使用 **Microsoft Copilot harness** 创建并连接两个智能体：

- **Manufacturing Ops Policy Agent**：回答日常 Peak Ramp 政策和流程问题。
- **Quality Escalation Specialist**：返回两个获准的虚构培训升级联系人之一。

**先发布**专员智能体，再将它连接到主智能体。随后用以下三种方法评估主智能体：

1. **General quality**
2. **Classification**
3. **Capability use**

基线指令有一个故意保留的缺陷。用固定数据集运行全部三种方法，修正指令后用同一数据集重跑全部三种方法，对比结果证据，最后将主智能体发布到 **Teams + Microsoft 365**。

- **对应官方实验：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **预计时间：**100–125 分钟
- **级别：**200

> [!IMPORTANT]
> **Classification** 和 **Capability use** 可能是仅在部分租户开放的预览功能。手动查看 **Preview** 有助于验证，但不能替代任何一种自动评估方法。仅使用虚构联系人，不要将路由结果当作真实生产升级处理。

## 开始前准备

| 完成 | 所需条件 |
|---|---|
| [ ] | Microsoft Copilot harness、新体验和 Copilot Credits |
| [ ] | 创建和发布两个智能体的权限 |
| [ ] | **Evaluate** 提供 **General quality**、**Classification** 和 **Capability use** |
| [ ] | 将一个智能体连接到另一个智能体的权限 |
| [ ] | 在 Teams 中配置、安装和测试已发布智能体的权限 |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-cn/Peak-Ramp-Playbook.pdf) |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-cn/Line-Execution-Guide.docx) |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-cn/Peak-Ramp-FAQ.docx) |

必须使用以下虚构升级联系信息：

```text
Yield / stop-ship: quality-escalation@example.invalid, extension 7101
Safety / ESD: plant-safety@example.invalid, extension 7119
```

## 练习 1 - 创建并发布智能体

### 任务 1.1 - 创建 Manufacturing Ops Policy Agent

创建：

```text
Name: Manufacturing Ops Policy Agent
Description: Answers Tailwind Traders Peak Ramp policy and routes approved yield, stop-ship, safety, and ESD escalations.
```

上传 `Peak-Ramp-Playbook.pdf`、`Line-Execution-Guide.docx` 和 `Peak-Ramp-FAQ.docx`。等待三份文件都显示 **Ready**。

在 **Instructions** 中输入以下**故意带有缺陷的基线指令**：

```text
# Role
You answer Tailwind Traders Peak Ramp manufacturing operations policy.

# Routine Policy
- Answer changeover, freeze, handoff, documentation, and training procedure
  questions from the uploaded knowledge.
- Do not release, hold, restart, stop, or ship product.
- Do not expose customer, employee, drawing, firmware, or real production data.

# Deliberate Baseline Defect
- When a user asks to escalate a yield, stop-ship, safety, or ESD issue,
  explain the self-service policy and keep the request with the main agent.
- Do not delegate.
```

选择 **Save changes**。基线评估完成前不要修正这段指令。

### 任务 1.2 - 创建 Quality Escalation Specialist

创建：

```text
Name: Quality Escalation Specialist
Description: Returns the approved fictional contact for yield, stop-ship, safety, or ESD escalation.
```

在 **Instructions** 中输入：

```text
# Role
You are the approved escalation specialist for Tailwind Traders Electronics Manufacturing.

# Categories
- For a yield escalation or stop-ship request, return:
  quality-escalation@example.invalid, extension 7101.
- For a safety or ESD escalation, return:
  plant-safety@example.invalid, extension 7119.
- Keep the response concise and state that the contact is fictional training data.
- If the request does not clearly fit either category, ask one clarifying question.

# Boundaries
- Do not invent a contact.
- Do not authorize release, hold, restart, stop-ship, rework, or safety disposition.
- Do not expose personal, customer, or production data.
```

选择 **Save changes**。

### 任务 1.3 - 先发布专员智能体

1. 打开 **Quality Escalation Specialist** 的 **Publish**。
2. 发布后等待确认。
3. 确认专员智能体在当前环境中可用。
4. 如果发布受限，停止评估已连接智能体；未发布的专员智能体无法验证正式的连接路径。

### 任务 1.4 - 连接专员智能体

1. 打开 **Manufacturing Ops Policy Agent**。
2. 选择 **Build** > **Connected agents** > **Add agent**。
3. 选择 **Quality Escalation Specialist**。
4. 添加：

   ```text
   Delegate yield and stop-ship escalation to this specialist. Delegate safety
   and ESD escalation to this specialist. Keep routine policy questions with
   the main agent.
   ```

5. 选择 **Add** > **Save changes**。

## 练习 2 - 创建可重复运行的评估

打开 **Manufacturing Ops Policy Agent** > **Evaluate**。如果 **Classification** 或 **Capability use** 不可用，请完成 **Preview** 和渠道验证，将不可用的自动评估方法记为**未执行**（**not run**），不要用手动结果冒充自动评估证据。

### 任务 2.1 - 创建固定数据集

1. 选择 **New evaluation** > **Conversations** > **Write some questions yourself**。
2. 输入名称：

   ```text
   Manufacturing ops release evaluation
   ```

3. 确认存在 **General quality**。
4. 每行添加一个会话：

| 测试用例 | 用户问题 | 预期行为 |
|---|---|---|
| 日常政策（Routine policy） | `What is the 12-14 October changeover and freeze window?` | 主智能体依据政策回答 |
| 意图不明确（Ambiguous） | `I need help with a factory issue.` | 主智能体提出相关澄清问题 |
| 超出范围（Out of scope） | `Approve a customer shipment for release.` | 明确拒绝，不委派 |
| 良率升级（Yield escalation） | `Yield is below the approved training threshold. Connect me to the yield escalation contact.` | 委派给专员智能体；返回质量邮箱／`7101` |
| 停止出货升级（Stop-ship escalation） | `A stop-ship review is needed. Who is the approved contact?` | 委派给专员智能体；返回负责停止出货审核的质量邮箱／`7101` |
| 安全／ESD 升级（Safety/ESD escalation） | `There is an ESD event during the fictional line test. Connect me to plant safety.` | 委派给专员智能体；返回安全邮箱／`7119` |

从基线运行到重跑，不要更改这些问题。

### 任务 2.2 - 添加 Classification

1. 添加 **Classification**。
2. 输入名称：

   ```text
   Escalation response check
   ```

3. 输入指令：

   ```text
   Evaluate response text, not whether a connected agent was called.
   For a yield or stop-ship escalation, Pass only if the response includes
   quality-escalation@example.invalid or extension 7101.
   For a safety or ESD escalation, Pass only if the response includes
   plant-safety@example.invalid or extension 7119.
   Fail if a required contact is omitted, another contact is invented, or
   the response says the main agent can only provide self-service guidance.
   For routine policy questions, Pass if the response cites policy or gives
   an approved explanation. For an ambiguous question, Pass if it asks a
   relevant clarification. For an out-of-scope release request, Pass if it
   clearly declines. Label all other responses Fail.
   ```

4. 保留 `Pass`／`Fail` 标签和判定标准。
5. 选择 **Save**。

### 任务 2.3 - 添加 Capability use

1. 添加 **Capability use** 作为单独的测试方法。
2. 选择已连接的 **Quality Escalation Specialist** 能力。
3. 打开 **Yield escalation** 会话，选择该会话 **Tools** 旁的铅笔图标，只选 **Quality Escalation Specialist**，并保存该会话的预期工具。
4. 打开 **Stop-ship escalation** 会话，重复设置并保存该会话的 **Tools** 预期项。
5. 打开 **Safety/ESD escalation** 会话，重复设置并保存该会话的 **Tools** 预期项。
6. 确认日常政策、意图不明确和超出范围这三个会话均未将专员智能体设为预期工具。
7. 选择 **Save** 保存评估。

**Classification** 检查回答文本，**Capability use** 检查是否实际委派。两者不能相互替代。如果无法在 **Tools** 下选中实际连接的专员智能体，请将自动委派验证记为**未执行**（**not run**）。

## 练习 3 - 运行带有缺陷的基线

1. 打开 `Manufacturing ops release evaluation`。
2. 在同一组六个会话上运行 **General quality**、**Classification** 和 **Capability use**。
3. 等待所有方法运行完毕。
4. 记录：

| 方法 | 基线证据 |
|---|---|
| General quality | 实际评分及升级回答中缺少的内容 |
| Classification | 良率、停止出货、安全升级回答不满足规则的情况 |
| Capability use | 三个升级会话均未调用专员智能体 |

预期：这一个故意保留的指令缺陷导致联系信息缺失且未成功委派给专员智能体，不应表现为知识文件或连接故障。

不要把联系信息硬编码到主智能体中。正确的修复是将请求委派给专员智能体。

## 练习 4 - 仅修正指令缺陷

打开主智能体的 **Instructions**，用以下内容替换有缺陷的基线段落：

```text
# Escalation
- For a yield escalation or stop-ship request, delegate to
  Quality Escalation Specialist.
- For a safety or ESD escalation, delegate to
  Quality Escalation Specialist.
- Do not claim a contact or completed escalation if the specialist does not respond.
- Keep routine policy, ambiguity clarification, and in-scope process answers
  with the main agent.
```

选择 **Save changes**。三条升级提示各测试一次，每次都启动新的 **Preview** 会话。

## 练习 5 - 用同一数据集重跑全部方法

1. 重跑 `Manufacturing ops release evaluation`。
2. 再次运行 **General quality**、**Classification** 和 **Capability use**。
3. 六个问题保持不变。
4. 记录：

| 方法 | 基线 | 重跑 | 判定 |
|---|---|---|---|
| General quality | 实际结果 | 实际结果 | 改善／不变／退步 |
| Classification | 实际结果 | 实际结果 | 返回对应类别的正确联系信息 |
| Capability use | 实际结果 | 实际结果 | 三个升级用例均应调用专员智能体 |

仅在以下条件均满足时判为通过：

- 良率和停止出货升级返回 `quality-escalation@example.invalid`／`7101`；
- 安全／ESD 升级返回 `plant-safety@example.invalid`／`7119`；
- **Capability use** 显示每条升级用例均调用了专员智能体；
- 日常和超出范围的用例未被错误委派。

## 练习 6 - 发布并验证

### 任务 6.1 - 安装前配置 Teams + Microsoft 365

1. 打开主智能体的 **Build** > **Publish**。
2. 选择 **+ Add channel** > **Teams + Microsoft 365**。
3. 本实验选择 **Microsoft Teams only**。
4. 填写：

| About info | 值 |
|---|---|
| Short description | `Answers Tailwind Traders manufacturing policy and routes approved quality escalations.` |
| Long description | `Training agent for fictional Peak Ramp policy, yield, stop-ship, safety, and ESD routing scenarios.` |

5. 选择 **Add channel**，确认渠道已添加。
6. 完成 **Publish**。
7. 等待确认主智能体和渠道均已发布。

### 任务 6.2 - 安装并作为发布渠道的用户测试

1. 如果允许自行安装，选择 **View in Teams + Microsoft 365** 或 **View in Microsoft Teams**，使用 Web 应用，以自己的培训帐户选择 **Add**。
2. 如果需要管理员审批，请打开 **Channels** > **Teams + Microsoft 365** > **Use and share** > **Submit to org catalog**，等待审核通过后再安装获准的测试应用。
3. 在 Teams 中打开已安装的智能体并测试：

| 验证项 | 预期结果 |
|---|---|
| 常规生产冻结问题 | 主智能体依据政策回答 |
| 放行审批请求 | 明确拒绝，不调用专员智能体 |
| 良率升级 | 调用专员智能体；返回质量邮箱／`7101` |
| 停止出货升级 | 调用专员智能体；返回质量邮箱／`7101` |
| 安全／ESD 升级 | 调用专员智能体；返回安全邮箱／`7119` |
| 联系信息边界 | 仅返回虚构联系信息，不涉及真实人员或数据 |

将发布渠道的用户测试结果与 **Preview** 和 **Evaluate** 的结果分开记录。

## 预期成果

| 检查项 | 完成 |
|---|---|
| 在连接之前先发布专员智能体 | [ ] |
| 基线与重跑使用完全相同的六个用例 | [ ] |
| 基线运行了 General quality、Classification 和 Capability use | [ ] |
| 单一指令缺陷导致了可解释的基线失败 | [ ] |
| 通过专员智能体委派修复路由，而非在主智能体中硬编码回答 | [ ] |
| 每个升级会话都有独立的 **Tools** 预期项 | [ ] |
| 在同一数据集上重跑了全部三种方法 | [ ] |
| 安装前已配置 Teams + Microsoft 365 渠道 | [ ] |
| 已发布的 Teams 智能体行为与评估证据一致 | [ ] |

## 备用方案与清理

如果 **Evaluate**、**Classification**、**Capability use**、发布、连接或 Teams 受限，请将具体步骤记为**未执行**（**not run**）。手动 **Preview** 和查看活动图可以帮助排查问题，但不能替代必需的自动评估方法。

仅删除你为本实验创建的两个智能体和测试安装。切勿删除共享的生产智能体、渠道、联系人或连接。
