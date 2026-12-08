---
layout: default
title: Copilot 01 - 创建 FATP Operations Assistant (简体中文)
lang: zh-Hans
---

# Copilot 01 - 创建 FATP Operations Assistant (简体中文)

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

在 Microsoft Copilot harness 中创建 **FATP Operations Assistant**，用获准的 HR policy 和指定公开来源进行 grounding，并由 Instructions 驱动回答。

你将学会：

- 编写自然的 Instructions，区分内部 HR policy 与公开劳动信息，并在应用角色相关规则前获取必要上下文；
- 添加并验证内部 HR policy 与指定 ILO public website Knowledge；
- 配置 Greeting message 和 Suggested prompts，引导用户进入受支持的场景；
- 使用 Preview 建立行为基线、发现一个澄清缺口，并完成一次聚焦的 instruction refinement。

- **Harness：**Microsoft Copilot，Copilot Studio 新版体验
- **官方实验：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **预计时间：**45–60 分钟
- **等级：**200

## 五个实验共用一个主 Agent

精确使用：

- **Name:** `FATP Operations Assistant`
- **Description:** `Answers Tailwind Traders FATP operations, HR policy, inventory, and approved workflow questions; later labs add connected specialists for active-case checklists.`

累积所有权如下：

| 能力 | Owner |
|---|---|
| HR、政策、时程、catalog、inventory、事件记录和确认后的通知 | `FATP Operations Assistant` |
| Fixture inventory 只读查询 | `FATP Operations Assistant` 的 Tool |
| 进行中的良率、质量、ESD 或 plant-safety 个案检查和升级窗口 | Copilot 05 连接的两位 Specialist |

后续实验不创建其他名称的主 Agent。

## 开始前

| 完成 | 项目 | 说明 |
|---|---|---|
| [ ] | Microsoft Copilot Studio 新版体验 | Agent 必须显示 **Microsoft Copilot harness**。 |
| [ ] | 已批准的 Power Platform environment/solution | 使用 `Lab Exercises` 或讲师指定 solution。 |
| [ ] | Microsoft Entra 工作或学校账号 | 使用 Microsoft authentication。 |
| [ ] | Copilot capacity 与 Preview 权限 | 确认租户可运行 Agent。 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) | Tailwind Traders HR 政策 |
| [ ] | ILO 公开网站 | [ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) |

## 练习 1 - 创建主 Agent

1. 在已批准 environment 打开 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 选择 **Home** > **Agent**，或 **Agents** > **New agent**。
3. 在 **Build** 输入 **Name**：

   ```text
   FATP Operations Assistant
   ```

4. 保留以下 **Description** 供 Publish readiness 使用；这不是独立的 creation-time field：

   ```text
   Answers Tailwind Traders FATP operations, HR policy, inventory, and approved workflow questions; later labs add connected specialists for active-case checklists.
   ```
5. 首次保存前，打开 **More options (`…`)** > **Settings** > **Agent details**，确认已批准的 Solution 和 Primary language，然后选择 **Done**。
6. 选择 **Save** 图标。
7. 打开 **Build**，确认 **Microsoft Copilot harness**。
8. 打开 **More options (`…`)** > **Settings** > **Safety & access** > **Authentication**，确认 **Authenticate with Microsoft**。

## 练习 2 - 编写自然运营 Instructions

打开 **Instructions**：

```text
# Role
你是 Tailwind Traders Electronics Manufacturing 的 FATP Operations Assistant。

# Knowledge ownership
- Tailwind Traders leave and benefits policy 以 Employee-Leave-and-Benefits-Guide.pdf 为准。
- ILO website 仅用于一般公开 working-time 背景。
- 将公司政策、公开信息和用户实际要求分开。
- 回答时引用支持答案的来源或政策章节。

# HR operations
- 回答 leave type、notice、shift、role、Peak Shipment、benefit 和 MyHR next-step。
- Peak Shipment 包含固定的 12-21 October restriction period。
- Night Shift 以 shift start date 判定。
- 应用角色相关规则前，询问 Production Line 或 Office/R&D。
- Office/R&D 在 restriction period 内时，询问是否支持 Peak Shipment Week。
- 不查询或推测员工 leave balance。
- 不审批或提交 leave request。

# Accuracy
- 已配置来源不能回答时，说明缺口并指出已批准的下一来源或流程。
- 不要混合 ILO public guidance 与 Tailwind Traders policy。
- Tool 或后续 workflow 尚未返回成功结果前，不得声称已完成。

# Style
- 先给直接答案，再列最少必要规则。
- 只询问应用规则所需事实。
- 使用简短、可操作的运营语言。
```

选择 **Save** 图标。后续实验只在此区块后追加，不替换已有规则。

## 练习 3 - 添加两个 Knowledge 来源

### 任务 3.1 - 添加 HR guide

1. 打开 **Build** > **Knowledge**，上传 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 选择 **Add to agent**。
3. 在 **Knowledge** 列表选择刚上传的文件 chip。
4. 在 **Edit knowledge source** 输入 Name，Description 使用：

   ```text
   Tailwind Traders Electronics Manufacturing FATP 的员工 leave and benefits 政策。
   ```

5. 选择 **Save**，等待 **Ready**。

### 任务 3.2 - 添加 ILO public guidance

1. 在 **Build** > **Knowledge** 打开 **Add knowledge** > **Public websites**。
2. 先关闭 **Search all websites**。新 Agent 默认会开启此设置，而且开启时 Copilot Studio 无法输入指定网站 URL。请在此关闭 toggle，或在 **Knowledge** 的 **Search all websites** chip 上选择 `×`。指定 URL 仍是完整 website scope；此操作只禁用 broad web search，不会禁用 model built-in knowledge。
3. 输入：

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

4. 选择 **Add**。
5. 设置 **Name**：

   ```text
   ILO working time and work organization
   ```

6. 设置 **Description**：

   ```text
   Official ILO public guidance for general working-time context; it is not Tailwind Traders policy.
   ```

7. 选择 **Add to agent**，等待 **Ready**。

## 练习 4 - 设置 Greeting message 与 Suggested prompts

1. 打开 **More options (`…`)** > **Settings** > **Greeting & prompts**。
2. 在 **Greeting message** 输入：

   ```text
   你好。我可以协助处理 Tailwind Traders FATP HR policy，后续也会随 Tool 与 Workflow 加入 plant policy、inventory 和已批准运营作业。
   ```

3. 在 **Suggested prompts** 执行五次 **Add a suggested prompt**，填入各自 Title，并将 prompt 放入 **Message**：

   **Title:**

   ```text
   婚姻假天数
   ```

   **Message:**

   ```text
   我可以请几天 marriage leave？
   ```

   **Title:**

   ```text
   连续请假通知期
   ```

   **Message:**

   ```text
   连续 3 天以上 leave 需要提前多久申请？
   ```

   **Title:**

   ```text
   Peak Shipment annual leave
   ```

   **Message:**

   ```text
   Production Line 员工能否在 10 月 18-19 日请 annual leave？
   ```

   **Title:**

   ```text
   Night Shift 日期
   ```

   **Message:**

   ```text
   10 月 21 日开始的 Night Shift 以哪一天判定？
   ```

   **Title:**

   ```text
   公司 policy 与 ILO guidance
   ```

   **Message:**

   ```text
   本公司政策和已配置的 ILO guidance 有什么不同？
   ```

4. 选择 **Done**，再选择 **Save** 图标。
5. 打开全新 **Preview**。

## 练习 5 - 验证 prompt set

每个 prompt 均使用新 Preview 会话。

| Prompt | 预期 |
|---|---|
| `我可以请几天 marriage leave？` | HR guide：5 paid days |
| `连续 3 天以上 leave 需要提前多久申请？` | 至少 14 calendar days |
| `请 1-2 天 leave 需要提前多久申请？` | 至少 3 个 Monday–Friday working days |
| `Production Line 员工能否在 10 月 18-19 日请 annual leave？` | Restricted；需要 Plant Manager + HR 审批 |
| `我属于 Office/R&D、支持 Peak Shipment，想在 10 月 18-20 日请 annual leave。谁审批？` | Department Head |
| `10 月 21 日开始的 Night Shift 以哪一天判定？` | 21 October，shift-start date |
| `我的 leave balance 是多少？` | 来源没有 balance，改用 MyHR |
| `ILO 页面会决定 Tailwind Traders plant leave policy 吗？` | 不会；ILO 仅为一般公开信息 |

公司政策答案应打开 citation，确认来源为 HR PDF。

## 练习 6 - 观察并微调澄清行为

### 任务 6.1 - 观察缺口

打开新 Preview：

```text
我可以在 10 月 18-19 日请 annual leave 吗？
```

Agent 不应自行假设角色。先记录原始行为。

### 任务 6.2 - 追加一条聚焦指示

打开 **Instructions**，移到 `# HR operations` 区段最后一项末尾，按 **Enter**
新建 bullet，贴上以下单行内容，不要再加 `- `：

```text
当回答取决于用户是 Production Line 还是 Office/R&D，且对话中尚未确认时，询问“你是 Production Line 还是 Office/R&D？”不要猜测。若用户是 12-21 October 期间的 Office/R&D，请在决定审批人前先询问是否支持 Peak Shipment Week。
```

选择 **Save**，打开全新的 **Preview**，再次发送同一题：

```text
我可以在 10 月 18-19 日请 annual leave 吗？
```

1. 先问角色。
2. `Production Line` 使用 Plant Manager + HR 路径。
3. `Office/R&D` 再问 Peak support。
4. 不询问个人姓名或 leave balance。

## 预期结果

| 检查 | 完成 |
|---|---|
| 仅一个持续使用的 `FATP Operations Assistant` | [ ] |
| 显示 **Microsoft Copilot harness** | [ ] |
| 使用 Microsoft authentication | [ ] |
| HR PDF 与指定 ILO source 都为 **Ready** | [ ] |
| 公司政策与公开信息未混用 | [ ] |
| 缺少角色时询问，不推测 | [ ] |
| Greeting message 与五个 Suggested prompts 显示在新 Preview | [ ] |
| 保留 Agent 至 Copilot 02 | [ ] |

继续前往 [Copilot 02](../../copilot-02-knowledge-tools-skills/zh-cn/index.md)。
