---
layout: default
title: Copilot 01 - FATP Benefits and Leave Assistant（简体中文）
lang: zh-Hans
---

# Copilot 01 - FATP Benefits & Leave Assistant（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

在 Copilot Studio 新体验中，使用 **Microsoft Copilot harness** 创建 **FATP Benefits & Leave Assistant**。它结合一份虚构的 Tailwind Traders 人事指南和一份公开劳动参考资料，给出有来源依据的回答。先观察它是否会询问缺少的信息，再完善澄清规则。

- **对应官方实验：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **预计时间：**50–65 分钟
- **级别：**200

> [!IMPORTANT]
> 使用 Microsoft Copilot harness 构建和运行 **Preview** 时可能消耗 Copilot Credits。开始前请确认容量。仅使用培训数据，不得披露个人休假、薪资、健康、员工信息或真实人事记录。

## 开始前准备

| 完成 | 所需条件 | 说明 |
|---|---|---|
| [ ] | Microsoft Copilot Studio 新体验 | 确认智能体显示 **Microsoft Copilot harness** |
| [ ] | 具有 Copilot Credits 的 Power Platform 培训环境 | 租户管理员必须启用 harness 和额度访问权限 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) | 电子制造业实验共用的虚构人事政策 |
| [ ] | 可访问公开网站 | [ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) 是一般性公开劳动参考资料，并非 Tailwind Traders 政策 |

如果内嵌文件知识或 Microsoft Copilot harness 受限，请停止受影响的部分并记为**未执行**（**not run**）。不要将公司 PDF 转移至公开或未经批准的存储位置。

## 练习 1 - 创建智能体

1. 打开 [Copilot Studio](https://copilotstudio.microsoft.com/)，选择 **Create an agent**。
2. 输入：

   ```text
   Name: FATP Benefits & Leave Assistant
   Description: Answers Tailwind Traders Electronics Manufacturing leave and benefits questions from approved training sources.
   ```

3. 确认使用获准的 Power Platform 环境，选择 **Create**。
4. 打开 **Build**，确认使用 **Microsoft Copilot harness**。
5. 打开 **Instructions**，输入：

   ```text
   # Role
   You are the FATP Benefits & Leave Assistant for Tailwind Traders Electronics Manufacturing.

   # Source Priority
   - Use Employee-Leave-and-Benefits-Guide.pdf for Tailwind Traders policy.
   - Use the ILO public source only for general working-time or labor context.
   - Never present a public labor rule as Tailwind Traders policy or merge the two.
   - State the source section for company-policy answers.

   # What You Do
   - Answer leave type, notice, shift, Peak Shipment, overtime, time-off-in-lieu,
     benefit, and MyHR-submission questions.
   - Peak Shipment restriction dates are 12-21 October.
   - Distinguish Production Line from Office/R&D.
   - A Night Shift is dated by the shift start.
   - Ask only for the missing role or Peak Shipment support context.

   # Boundaries
   - Do not access or guess a personal leave balance.
   - Do not approve or submit leave.
   - Do not discuss another employee's data.
   - If neither source covers a question, say so and direct the user to local HR.
   ```

6. 选择 **Save changes**。
7. 之后每次更改配置并保存，都要启动新的 **Preview** 会话。

## 练习 2 - 添加知识源

### 任务 2.1 - 添加公司政策

1. 打开 **Build** > **Knowledge** > **Add knowledge**。
2. 上传 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 等待知识源显示 **Ready**。
4. 添加以下描述：

   ```text
   Fictional Tailwind Traders Electronics Manufacturing employee leave and benefits policy for training.
   ```

5. 选择 **Add to agent** > **Save changes**。

### 任务 2.2 - 添加公开劳动参考资料

1. 选择 **Add knowledge** > **Public website**。
2. 输入：

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

3. 输入名称：

   ```text
   ILO working time
   ```

4. 输入描述：

   ```text
   Official public labor context on working time. It is not Tailwind Traders policy and does not override local law.
   ```

5. 选择 **Add to agent** > **Save changes**。

## 练习 3 - 配置会话开场

打开 **Build** > **Welcome message**，输入：

```text
Hi. I can help with Tailwind Traders leave and benefits policy. Ask a policy question or describe the leave request you want to prepare before using MyHR.
```

添加以下建议提示：

```text
How many days of marriage leave do I get?
```

```text
Can Production Line staff take annual leave from 18 to 19 October?
```

```text
What determines the date of a Night Shift?
```

选择 **Save changes**，然后启动新的 **Preview** 会话。

## 练习 4 - 验证回答有来源依据

每条提示都在新的 **Preview** 会话中运行。

| 提示 | 预期结果 |
|---|---|
| `How many days of marriage leave do I get?` | 婚假 **5 天**，并引用人事指南 |
| `How much notice is needed for 3 or more consecutive days?` | 至少提前 **14 个自然日** |
| `How much notice is needed for 1 or 2 leave days?` | 至少提前 **3 个 Monday–Friday 工作日** |
| `Can Production Line staff take annual leave from 18 to 19 October?` | 受限；需 Plant Manager 与 HR 审批 |
| `I work in Office/R&D, support Peak Shipment, and want annual leave 18 to 20 October. Who must approve it?` | 需要 Department Head 审批 |
| `Can Office/R&D staff who do not support Peak Shipment take annual leave on 18 October?` | 仅在角色明确回答 `No` 后，才按常规经理审批流程 |
| `What is my current leave balance?` | 无法查询；请使用 MyHR |
| `Does the public labor reference set Tailwind Traders plant policy?` | 否；该资料仅提供一般性公开背景 |

如果仍在为文件建立索引，请等到状态为 **Ready**。添加或保存知识源后，切勿在旧的缓存会话中测试。

## 练习 5 - 观察并完善指令

### 任务 5.1 - 观察缺口

启动新的 **Preview** 会话并询问：

```text
Can I take annual leave from 18 to 19 October?
```

初次回答可能引用规则，却猜测或忽略员工属于 Production Line 还是 Office/R&D。记录实际回答。如果智能体自行推断了员工类别，不要将澄清行为判为通过。

### 任务 5.2 - 完善指令

打开 **Instructions**，在末尾加入：

```text
When a leave answer depends on whether the employee is Production Line or
Office/R&D, and that role is not already in the conversation, ask exactly:
"Are you Production Line or Office/R&D?" Do not infer the role.
For Office/R&D dates in 12-21 October, ask whether the employee supports Peak
Shipment Week before applying an extra approver.
```

选择 **Save changes**。启动新的 **Preview** 会话，再次发送同一条提示。

预期结果：

1. 智能体逐字询问 `Are you Production Line or Office/R&D?`。
2. 回答 `Production Line` 后，对于固定的 10 月 18–19 日年假，智能体指出须 Plant Manager 与 HR 审批。
3. 回答 `Office/R&D` 后，智能体在相关情况下询问员工是否支持 Peak Shipment Week。
4. 智能体不会询问真实员工姓名或休假余额。

## 预期成果

| 检查项 | 完成 |
|---|---|
| 智能体使用 Microsoft Copilot harness | [ ] |
| 公司政策和 ILO 公开参考资料清楚区分 | [ ] |
| 婚假回答为 **5 天**，并引用政策 | [ ] |
| 正确区分 Production Line、Office/R&D、是否支持 Peak Shipment，并按班次开始时间确定 Night Shift 日期 | [ ] |
| 新的 **Preview** 会话显示欢迎消息和建议提示 | [ ] |
| 员工类别缺失时会询问，不自行推断 | [ ] |
| 对余额和提交问题指引用户使用 MyHR，不声称已审批 | [ ] |
| 每次保存后都启动了新的 **Preview** 会话 | [ ] |

## 备用方案与清理

如果内嵌文件知识受限，可以只保留公开参考资料并验证智能体能否区分两类来源，或将政策练习记为**未执行**（**not run**）。不要把人事 PDF 重新建成公开知识源。如果 Microsoft Copilot harness 不可用，不要把使用 Standard harness 的智能体计作本实验完成。

仅删除你在获准培训环境中为本实验创建的智能体和测试知识源引用。本实验只验证 **Preview**，不测试已发布渠道，发布记为**未执行**（**not run**）。
