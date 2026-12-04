---
layout: default
title: Standard 02 - Ask HR Leave Pre-check（简体中文）
lang: zh-Hans
---

# Standard 02 - Ask HR Leave Pre-check（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

你在虚构的健康与美容零售商 **Tailwind Traders**（拥有实体门店和线上商店）工作。HR 每天都在回答相同的请假问题，而 **Mega Sale Week（12 月 1–7 日）** 之前，请假检查的数量更是大增。你将使用 **Standard harness** 构建 **Ask HR**：它会依据人力资源指南回答请假与福利问题，并在员工把申请提交到 MyHR（公司的人力资源系统）之前，运行引导式的 **Leave pre-check**。

> Tailwind Traders 是虚构公司。请阅读[公司简介](../../zh-cn/index.md)。

Leave pre-check 流程来自已授权 Session 2 内容中的 Ask HR 场景（请参阅 [Retail hub](../../zh-cn/index.md)）。本实验在此基础上扩展：你会管理 system topic、创建 entity、在多个 topic 之间共享员工的角色和门店代码，并把结果以聊天中的 **Adaptive Card** 呈现。电子邮件则是可选的额外步骤。

- **轨道：**Standard harness（classic experience），模块 M02
- **对应的官方 Lab：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **预计时间：**90–105 分钟（Exercise 8 为可选）
- **难度：**200，不需要编写代码（复制粘贴公式）

你将学会：

- 以 PDF 作为 agent 的依据，并验证带引用的回答
- 查看并禁用 system topic
- 创建 **regex** entity 和 **closed list** entity
- 通过描述创建 topic、用 Copilot 编辑，并从一个 topic 转到另一个 topic
- 使用 **Topic** 变量和 **Global** 变量
- 应用日期计算和多规则条件
- 把结果以 **Adaptive Card** 显示在聊天中，并可选择通过 Outlook connector 以电子邮件发送

---

## 开始前准备

开始前请逐项确认。点击文件名可下载，建议保存到容易找到的位置。

> 所有文件均为**虚构内容**，仅用于培训。

| Done | 你需要准备 | 说明 |
|---|---|---|
| [ ] | 在 **classic experience** 中使用 **Copilot Studio** | 打开 [https://copilotstudio.microsoft.com](https://copilotstudio.microsoft.com) 并登录。若要从新体验切换，请选择左下角帐户旁的省略号（**...**）> **Open classic experience** |
| [ ] | 可创建内容的 **environment** 和 solution | 使用 [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或你自己的培训环境 |
| [ ] | 文件 1（PDF）：[`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) | agent 使用的人力资源来源指南 |
| [ ] | Outlook 邮箱（Exercise 8，可选） | 只有使用 **Office 365 Outlook** connector 时才需要 |

> [!IMPORTANT]
> 请使用培训或开发环境。指南是虚构的，而且 pre-check 不会保存任何数据。请勿在 Test pane 中输入真实的员工姓名、真实的请假日期或其他个人信息。

---

## 场景

HR 团队每天都会重复回答请假问题。Mega Sale 前后，重复的请假检查变多，经理也要花额外时间退回信息不完整的申请。

Tailwind Traders 希望 Ask HR 在同一个地方做到两件事：

1. 依据政策内容回答请假与福利问题，并引用指南
2. 在提交申请前运行结构化的请假预检，且所有 topic 都使用同一份员工信息

---

## Exercise 1 - 创建 Ask HR，并以人力资源指南作为依据

### Task 1.1 - 创建 agent

1. 在 **classic experience** 中打开 [Copilot Studio](https://copilotstudio.microsoft.com/)，并确认 environment 正确。
2. 选择 **Agents**，再选择 **+ Create blank agent**。
3. 输入 agent 名称：

   ```text
   Ask HR
   ```

4. 展开 **Agent settings (Optional)**。保留 **English (United States)**，在 **Solution** 中选择 **Lab Exercises**（或你的 solution），并在 **Schema name** 中输入：

   ```text
   askhr
   ```

5. 选择 **Create**。等待 agent 预配完成。

### Task 1.2 - 配置描述和 instructions

1. 在 **Overview** 选项卡的 **Details** 中选择 **Edit**。
2. 在 **Description** 中输入：

   ```text
   Answers leave and benefits questions and runs a leave pre-check before submission.
   ```

3. 选择 **Save**。
4. 在 **Instructions** 中选择 **Edit**，输入：

   ```text
   # Role
   You are Ask HR, the leave and benefits helper.

   # What you do
   - Answer questions about leave types, leave application steps, overtime and
     time off in lieu, leave restrictions, and benefits.
   - Use only the Employee Leave & Benefits Guide and mention the source section.
   - When users want to check leave dates or eligibility, use the
     "Leave pre-check" topic.

   # Boundaries
   - Do not access personal leave balance.
   - Do not discuss other employees' personal information.
   - Do not approve or submit leave requests. Users submit in MyHR.
   ```

5. 选择 **Save**。

> [!NOTE]
> 等 topic 创建好之后，你会在 Exercise 7 把引号中的 topic 名称换成真正的 topic 引用。

### Task 1.3 - 上传指南并让回答保持有据可依

1. 打开 **Knowledge** 选项卡，再选择 **+ Add knowledge**。
2. 在 **Upload file** 中选择 **select to browse**，选择 `Employee-Leave-and-Benefits-Guide.pdf`，再选择 **Add to agent**。
3. 选择右上角的 **Settings**。确认 **Orchestration** 是 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
4. 在 **Knowledge** 中，将 **Allow ungrounded responses** 设置为 **Off**，并将 **Use information from the Web** 设置为 **Off**。
5. 选择 **Save**，再选择 **X** 关闭 **Settings**。

> [!NOTE]
> 为上传的文件建立索引可能需要 10 分钟或更久。在 **Knowledge** 选项卡中，文件的 **Status** 会从 **In progress** 变成 **Ready**。等待期间可以继续做 Exercise 2 和 3，之后再执行 Task 1.4。

### Task 1.4 - 测试有据可依的政策回答

1. 选择 **Test**。在 **Test** pane 中，选择变量 **{x}** 图标旁的省略号（**...**），将 **Show activity map when testing** 设置为 **On**，并将 **Track between topics** 设置为 **Off**。
2. 每个提示都开启新的测试 session（**+**），并检查结果。

| 测试提示 | 预期结果 |
|---|---|
| `How many days of marriage leave do I get?` | 带薪婚假 **5 天**，需在结婚登记之日起 3 个月内休完。回答会**引用**指南（第 2.4 节婚假） |
| `How much notice do I need for 3 or more consecutive days of leave?` | 至少在请假首日前 2 周（第 3.1 节） |
| `Can store staff take annual leave between 28 November and 7 December?` | 限制期内原则上不批准年假。例外需经区域经理（Area Manager）批准（第 4 节） |
| `What is my current leave balance?` | agent 无法访问个人余额，并指引你到 MyHR 查看（第 8 节） |

3. 针对第一个提示，选择回答中的引用，确认它指向 `Employee-Leave-and-Benefits-Guide.pdf`。

> [!TIP]
> zh-CN 版指南的内容是简体中文。你也可以用中文询问同样的问题，例如 `婚假有几天？`，并确认回答仍是 5 天且有引用。

---

## Exercise 2 - 管理 system topic

System topic 负责处理对话事件，例如对话开始、错误和 fallback。禁用用不到的 system topic，可以让 agent 的行为更可预期。

### Task 2.1 - 禁用 Escalate topic

1. 选择 **Topics** 选项卡，再选择 **System** 筛选器。查看列表。
2. 找到 **Escalate**，将 **Enabled** 设置为 **Off**。

Ask HR 没有转接真人的机制。指南会引导员工联系当地人力资源团队或主管，所以承诺转接的 **Escalate** topic 会误导用户。

> [!IMPORTANT]
> 有些问题的设置在找不到有效答案时，默认会使用 **Escalate**。由于这个 topic 已关闭，你会在 Exercise 4 修改这些设置。

### Task 2.2 - 编辑 Conversation Start 消息

1. 打开 **Conversation Start**。
2. 选择 **Message** 节点，将消息改为：

   ```text
   Hi, I'm Ask HR. Ask me about leave and benefits, or say "I want to check my leave" to run a pre-check before you submit in MyHR.
   ```

3. 选择 **Save**。
4. 在 **Test** pane 中开启新的测试 session（**+**）。新的问候消息会出现。

---

## Exercise 3 - 创建自定义 entity

Entity 会告诉 agent 回复中预期是哪一种值。你要为门店代码创建一个 **regex** entity，并为假期类型创建一个 **closed list** entity。

### Task 3.1 - 创建 Store code regex entity

1. 选择 **Settings** > **Entities**。
2. 选择 **Add an entity** > **New entity**，再选择 **Regular expression (regex)**。
3. 名称输入 `Store code`。
4. 描述输入：

   ```text
   A Tailwind Traders store code: the letter S followed by three digits, for example S101.
   ```

5. 模式（pattern）输入：

   ```text
   ^S\d{3}$
   ```

6. 选择 **Save**。

> [!NOTE]
> 此模式区分大小写，而且只匹配只包含代码的回复。`S101` 匹配；`S12`、`T101` 和 `Store S101` 不匹配。若也要接受小写，可以使用 `(?i)^S\d{3}$`，但本实验请保持 `^S\d{3}$`。

### Task 3.2 - 创建 Leave type closed list entity

1. 选择 **Add an entity** > **New entity**，再选择 **Closed list**。
2. 名称输入 `Leave type`。
3. 在 **List items** 下添加这六个项目。选择项目旁的 **Synonyms** 来添加同义词。

| List item | Synonyms |
|---|---|
| `Annual leave` | `vacation`、`PTO` |
| `Personal leave` | `personal day` |
| `Sick leave` | `sick day`、`medical leave` |
| `Marriage leave` | `wedding leave` |
| `Bereavement leave` | `funeral leave`、`compassionate leave` |
| `Other` | （无） |

4. 开启 **Smart matching**，再选择 **Save**。
5. 选择 **X** 关闭 **Settings**。

---

## Exercise 4 - 创建可重复使用的 Employee Context topic

角色和门店代码决定谁必须批准请假，其他 topic 也可能用到。你只需在独立的 topic 中收集一次，再在各 topic 之间共享。

### Task 4.1 - 用 Copilot 创建 topic

1. 在 **Topics** 选项卡选择 **+ Add a topic** > **Add from description with Copilot**。
2. 在 **Name your topic** 中输入 `Employee Context`。
3. 在 **Create a topic to...** 中输入：

   ```text
   Ask the employee whether they work in a store or at head office. If they work in a store, ask for their store code.
   ```

4. 选择 **Create**，再选择 **Save**。

### Task 4.2 - 用 Copilot 编辑 topic

Copilot 会起草节点，实际结果每次可能不同。请修改到符合下方的目标结构。

1. 如果 **Test** pane 是打开的，请关闭它。如果看不到 **Edit with Copilot** 面板，请选择编辑画布上方的 **Copilot** 图标。
2. 选择第一个 **Question** 节点，在 **What do you want to do?** 中输入下列文字，然后选择 **Update**：

   ```text
   Change this to a multiple choice question that asks "What's your role?" with two options, Store staff and Head office, and save the answer in a variable named Role.
   ```

3. 选择询问门店代码的问题，输入下列文字，然后选择 **Update**：

   ```text
   Change the question to "What's your store code? (for example, S101)" and save the answer in a variable named StoreCode.
   ```

4. 选择 **Save**。

接着把你的 topic 与下列目标结构比对，并手动修正差异：

| 顺序 | 节点 | 设置 |
|---|---|---|
| 1 | **Question** | 消息 `What's your role?`。**Identify**：**Multiple choice options**，选项为 `Store staff` 和 `Head office`。**Save user response as**：`Role` |
| 2 | **Condition** | `Role` **is equal to** `Store staff` |
| 3 | **Question**（只在 **Store staff** 分支） | 消息 `What's your store code? (for example, S101)`。**Identify**：**Store code** entity。**Save user response as**：`StoreCode` |

> [!NOTE]
> 请删除 Copilot 额外加入的节点，例如确认问题。如果第二个问题的 **Identify** 不是 **Store code**，请选择 **Identify**，并选择你在 Task 3.1 创建的 entity。

### Task 4.3 - 设置问题行为

请对两个 **Question** 节点（`Role` 和 `StoreCode`）都执行下列步骤。

1. 选择 **Question** 节点的三个点（**...**），再选择 **Properties**。
2. 在 **Question behavior** 下，让 **Skip behavior** 保持 **Allow question to be skipped**。当问题的变量已经有值时，就会跳过这个问题。
3. 针对 `StoreCode` 问题，让 **Reprompt** 保持 **Repeat up to 2 times**。在 **Retry prompt** 中选择 **Customize**，输入：

   ```text
   Enter your store code as the letter S followed by three digits, for example S101.
   ```

4. 在 **Entity recognition** 下，将 **Action if no entity found** 设置为 **Set variable to empty (no value)**。默认值 **Escalate** 会指向你已禁用的 topic。
5. 选择 **Save**。

### Task 4.4 - 在各 topic 之间共享变量

1. 在 **Employee Context** 中，选择顶部栏的 **Variables**（可能需要选择 **More** > **Variables**）。
2. 展开 **Topic** variables。
3. 选中 `Role` 和 `StoreCode` 右侧的复选框。这会把它们变成 **Global** 变量，其他 topic 会看到 `Global.Role` 和 `Global.StoreCode`。
4. 选择 **Save**。

| 变量 | 范围 | 原因 |
|---|---|---|
| `Role`、`StoreCode` | **Global** | 只收集一次，之后在整个对话中供每个 topic 重复使用 |
| `LeaveType`、`StartDate`、`EndDate`、`LeaveDays`、`NoticeDays`、`WorkingNoticeDays`、`RestrictionResult`、`NoticeResult`（Exercise 5） | **Topic** | 只用于单个请假申请。下一次申请会重新开始 |

> [!NOTE]
> **Global** 变量只在当前对话中有效。新的测试 session 一开始不会有角色或门店代码。

### Task 4.5 - 处理没有答案的情况

1. 在 `Role` 问题下方添加 **Condition**：选择 **Select a variable**，选择 `Global.Role`，并将运算符设置为 **is Blank**。
2. 在 **Condition** 分支中，添加 **Send a message**：

   ```text
   I couldn't confirm your role. Please start again.
   ```

3. 在其下方选择 **Topic management** > **End all topics**。
4. 在 **Store staff** 分支中，于 `StoreCode` 问题下方添加 **Condition**，设置为 `Global.StoreCode` **is Blank**。
5. 在它的 **Condition** 分支中，添加 **Send a message**：

   ```text
   I couldn't confirm your store code. Please check it with your store manager and start again.
   ```

6. 在其下方选择 **Topic management** > **End all topics**。
7. 选择 **Save**。

---

## Exercise 5 - 构建 Leave pre-check topic

### Task 5.1 - 创建 topic 及其详细信息

1. 在 **Topics** 选项卡选择 **+ Add a topic** > **From blank**。
2. 选择顶部栏的 **Details**（可能需要选择 **More** > **Details**）。
3. **Name** 输入：

   ```text
   Leave pre-check
   ```

4. **Description** 输入：

   ```text
   Checks an employee leave request against policy rules before MyHR submission.
   ```

5. **Model description** 输入：

   ```text
   Use this topic when users want to check leave dates, leave eligibility,
   or leave request readiness before submission.
   ```

6. 选择 **Save**。选择 **Trigger** 节点，确认触发类型是 **The agent chooses**。

### Task 5.2 - 问候并转到 Employee Context

1. 在 **Trigger** 节点下方选择 **+** > **Send a message**：

   ```text
   Let's run a leave pre-check before you submit in MyHR. I'll ask a few quick questions.
   ```

2. 在消息下方选择 **+** > **Topic management** > **Go to another topic** > **Employee Context**。
3. 选择 **Save**。

当 **Employee Context** 结束后，对话会回到这个 topic。如果 `Global.Role` 和 `Global.StoreCode` 已经有值，**Employee Context** 会跳过它的问题。

### Task 5.3 - 添加三个问题节点

在转到另一个 topic 的节点下方，添加 **Ask a question** 节点。

1. 问题 1：

   - 消息：

     ```text
     What type of leave?
     ```

   - **Identify**：**Leave type**（你的 closed list entity）。在 **Options for user** 下选中全部六个项目，让它们以按钮呈现。
   - **Save user response as**：

     ```text
     LeaveType
     ```

2. 问题 2：

   - 消息：

     ```text
     What's the first day of your leave?
     ```

   - **Identify**：**Date and time**（部分版本会把这个 entity 显示为 **Date**）
   - **Save user response as**：

     ```text
     StartDate
     ```

3. 问题 3：

   - 消息：

     ```text
     What's the last day of your leave?
     ```

   - **Identify**：**Date and time**（部分版本会把这个 entity 显示为 **Date**）
   - **Save user response as**：

     ```text
     EndDate
     ```

4. 选择 **Save**。

> [!NOTE]
> 如果 Copilot Studio 在第一个问题下方自动添加 **Condition** 节点，请删除它们。接下来你会自行添加逻辑。

### Task 5.4 - 添加计算

按下列顺序添加 **Variable management** > **Set a variable value** 节点。每个节点都先在 **Set variable** 下选择 **Create new** 并输入变量名称。在 **To value** 中选择 **Select variable** 图标（**>**），打开 **Formula**，再输入公式。

1. `RestrictionStart`：

   ```powerfx
   Date(Year(Topic.StartDate), 11, 28)
   ```

2. `RestrictionEnd`：

   ```powerfx
   Date(Year(Topic.StartDate), 12, 7)
   ```

3. `LeaveDays`：

   ```powerfx
   DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
   ```

4. `NoticeDays`：

   ```powerfx
   DateDiff(Today(), Topic.StartDate, TimeUnit.Days)
   ```

5. `WorkingNoticeDays`：

   ```powerfx
   If(
       Topic.NoticeDays <= 0,
       0,
       Sum(
           Sequence(Min(Topic.NoticeDays, 50000), 0),
           If(
               Weekday(
                   DateAdd(Today(), Value, TimeUnit.Days),
                   StartOfWeek.Monday
               ) <= 5,
               1,
               0
           )
       )
   )
   ```

6. `InRestriction`：

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart
   ```

此虚构 HR 指南的 `WorkingNoticeDays` 计算提交日（`Today()`，含）到休假首日（不含）的
Monday-Friday 工作日，且不考虑节假日历。`Min` 用于避免超过平台 `Sequence` 上限。此结果只适用
1–2 天休假规则；3 天及以上使用 `NoticeDays`。

### Task 5.5 - 验证日期先后顺序

1. 添加 **Condition**：`Topic.LeaveDays` **is less than** `1`。
2. 在 **Condition** 分支中，添加 **Send a message**：

   ```text
   The last day is earlier than the first day. Please restart and check your dates.
   ```

3. 在其下方选择 **Topic management** > **End current topic**。

### Task 5.6 - 判断 restriction 结果

1. 添加 **Set a variable value**。创建 `RestrictionResult`，并将 **To value** 设置为字面的空文本：

   ```text
   ""
   ```

2. 添加 **Condition**，并按下表设置分支。在每个分支中添加 **Set a variable value**，把 `RestrictionResult` 设置为表中的字面文本。要添加分支，请使用现有 condition 上方的 **Add node** 图标。

| 分支 | 条件 | 将 `RestrictionResult` 设置为这段文本 |
|---|---|---|
| 1 | `Topic.LeaveType` **is equal to** `Sick leave` **Or** `Topic.LeaveType` **is equal to** `Bereavement leave` | `OK: Sick and bereavement leave are not limited by the Mega Sale restriction.` |
| 2 | `Topic.InRestriction` **is equal to** `true` **And** `Global.Role` **is equal to** `Store staff` | `Warning: Your leave dates are within 28 Nov-7 Dec. Store staff need Area Manager approval.` |
| 3 | `Topic.InRestriction` **is equal to** `true` **And** `Global.Role` **is equal to** `Head office` | `Warning: Your leave dates are within 28 Nov-7 Dec. Head office needs department head approval.` |
| All other conditions | （默认） | `OK: Your leave dates are outside the Mega Sale restriction period.` |

### Task 5.7 - 判断 notice 结果

1. 添加 **Set a variable value**。创建 `NoticeResult`，并设置为字面文本 `""`。
2. 添加 **Condition**，按下表设置分支，并在每个分支中设置 `NoticeResult`。

| 分支 | 条件 | 将 `NoticeResult` 设置为这段文本 |
|---|---|---|
| 1 | `Topic.LeaveType` **is equal to** `Sick leave` **Or** `Topic.LeaveType` **is equal to** `Bereavement leave` | `OK: Sick and bereavement leave don't need advance notice.` |
| 2 | `Topic.LeaveDays` **is greater than or equal to** `1` **And** `Topic.LeaveDays` **is less than or equal to** `2` **And** `Topic.WorkingNoticeDays` **is less than** `3` | `Warning: Leave of 1-2 days needs at least 3 Monday-Friday working days notice.` |
| 3 | `Topic.LeaveDays` **is greater than or equal to** `3` **And** `Topic.NoticeDays` **is less than** `14` | `Warning: Leave of 3 or more days needs at least 2 weeks notice.` |
| All other conditions | （默认） | `OK: Notice period meets policy.` |

> [!NOTE]
> 指南指出病假和丧假不需提前申请（第 3.1 节），因此分支 1 优先。分支 2 只适用 1–2 天休假；
> 分支 3 对 3 天及以上使用 14 个自然日。

---

## Exercise 6 - 把结果以 Adaptive Card 显示在聊天中

预检结果应该显示在聊天中，紧接在问题之后。**Adaptive Card** 是结构化的卡片，Test pane 和 Teams 等 channel 会把它显示在对话里面。它不会把任何内容发送到聊天之外。

### Task 6.1 - 用 Copilot 添加卡片

1. 选择画布上的空白处，让没有任何节点被选中，然后打开 **Edit with Copilot**。
2. 输入下列文字，然后选择 **Update**：

   ```text
   Summarize the leave pre-check result in an adaptive card with the role, store code, leave type, dates, restriction result and notice result
   ```

   topic 的末尾会添加一个包含 Adaptive Card 的 **Message** 节点。

### Task 6.2 - 使用提供的卡片公式

1. 选择消息节点中的卡片。**Adaptive Card properties** 面板会打开。
2. 将卡片切换为 **Formula**，用下列公式替换它的内容，然后选择 **Save**：

   ```powerfx
   {
       type: "AdaptiveCard",
       version: "1.5",
       body: [
           {
               type: "TextBlock",
               size: "Medium",
               weight: "Bolder",
               text: "Leave pre-check result"
           },
           {
               type: "FactSet",
               facts: [
                   { title: "Role", value: Text(Global.Role) },
                   { title: "Store", value: If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) },
                   { title: "Leave type", value: Text(Topic.LeaveType) },
                   { title: "Dates", value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)" }
               ]
           },
           {
               type: "TextBlock",
               wrap: true,
               text: Topic.RestrictionResult
           },
           {
               type: "TextBlock",
               wrap: true,
               text: Topic.NoticeResult
           },
           {
               type: "TextBlock",
               wrap: true,
               weight: "Bolder",
               text: "Next step: submit your leave request in MyHR."
           }
       ]
   }
   ```

> [!NOTE]
> 如果你的 channel 无法显示 Adaptive Card，请把卡片换成一个包含下列文本的 **Send a message** 节点：
>
> ```text
> Leave pre-check result
>
> Role: {Global.Role}
> Store: {Global.StoreCode}
> Leave type: {Topic.LeaveType}
> Dates: {Topic.StartDate} to {Topic.EndDate} ({Topic.LeaveDays} days)
>
> {Topic.RestrictionResult}
> {Topic.NoticeResult}
>
> Next step: submit your leave request in MyHR.
> ```

### Adaptive Card 与电子邮件

| | Adaptive Card（Exercise 6） | 结果电子邮件（Exercise 8，可选） |
|---|---|---|
| 显示位置 | 聊天中，紧接在问题之后 | 用户的 Outlook 邮箱 |
| 需要什么 | 只需要 topic 本身 | **Office 365 Outlook** connector、连接，以及允许它的数据策略 |
| 本实验是否必做 | **必做** | **不必做**。如果 connector 被禁用，请跳过 |

---

## Exercise 7 - 让 agent 使用 topic，然后测试

### Task 7.1 - 在 instructions 中引用 topic

1. 打开 **Overview** 选项卡。在 **Instructions** 中选择 **Edit**。
2. 在 `- When users want to check leave dates or eligibility, use the "Leave pre-check" topic.` 这一行中，删除 `"Leave pre-check"`。输入 `/`，再选择 **Leave pre-check** topic，将它以引用的方式插入。
3. 选择 **Save**。

### Task 7.2 - 测试各个流程

1. 选择 **Test**。在 **Test** pane 中，选择 **{x}** 旁的省略号（**...**），将 **Show activity map when testing** 设置为 **Off**，并将 **Track between topics** 设置为 **On**。
2. 除非下表另有说明，每个案例都开启新的测试 session（**+**）。每个案例都以下列提示开始：

   ```text
   I want to check my leave
   ```

3. 日期请使用包含年份的完整日期。**Next year** 指下一个日历年，例如如果你在 2026 年进行本实验，就用 `2 December 2027`。限制期每年都会重复。

| 案例 | 要给的答案 | 预期结果 |
|---|---|---|
| 1. 门店员工，限制期内 | 角色 **Store staff**，门店代码 `S101`，**Annual leave**，首日为明年 12 月 2 日，末日为明年 12 月 4 日 | 卡片显示 3 天。restriction 结果显示 **Store staff need Area Manager approval**。notice 结果为 **OK: Notice period meets policy.** |
| 2. 总部员工，限制期内 | 角色 **Head office**，**Annual leave**，日期相同 | restriction 结果显示 **Head office needs department head approval**。卡片的门店显示 `N/A (head office)` |
| 3. 限制期内请病假 | 角色 **Store staff**，门店代码 `S101`，**Sick leave**，日期相同 | 两个结果都以 **OK** 开头，并说明病假不受限制且不需提前申请 |
| 4. 通知时间太短 | **Annual leave**，首日为从今天起 7 天后，末日为首日后 3 天，且不在 28 Nov-7 Dec 内 | notice 结果指出请假需要至少 2 周的通知 |
| 5. 1 天短通知 | 角色 **Store staff**，门店代码 `S101`，**Annual leave**，起止日期均为今天 | `WorkingNoticeDays` 为 0；notice 结果指出 1–2 天休假至少需要提前 3 个 Monday-Friday 工作日 |
| 6. 日期顺序错误 | **Annual leave**，首日为明年 12 月 4 日，末日为明年 12 月 2 日 | agent 说明最后一天早于第一天 |
| 7. 无效的门店代码 | 角色 **Store staff**，之后每次询问门店代码都回答 `S12` | agent 显示你的重试提示，然后以门店代码消息结束 |
| 8. 同一个对话中重复使用 | 案例 1 之后，在**同一个**对话中再次发送 `I want to check my leave` | agent 不会再询问角色或门店代码。在**新的**测试 session 中则会再次询问 |

4. 开启 **Track between topics** 后，在案例 1 中确认画布会从 **Leave pre-check** 移到 **Employee Context**，再移回来。

---

## Exercise 8（可选）- 通过 Outlook connector 以电子邮件发送结果

如果你没有 Outlook 邮箱，或管理员禁用了 connector，请跳过这个 Exercise。Exercise 6 的 Adaptive Card 已经是预检结果。

### Task 8.1 - 添加 Outlook 工具

1. 打开 **Tools** 选项卡，再选择 **+ Add a tool**。
2. 选择 connector **Office 365 Outlook** > **Send an email (V2)**。
3. 如有提示，请创建连接，并使用拥有该邮箱的同一个帐户登录。
4. 将 **When this tool may be used** 设置为 **Only when referenced by topics or agents**，再选择 **Save**。

### Task 8.2 - 构建电子邮件变量

在 **Leave pre-check** 中，于 Adaptive Card 消息下方添加两个 **Set a variable value** 节点。每个节点都要创建新变量，打开 **Variable properties**，将 **Usage** 设置为 **Global**，并以 **Formula** 设置 **To value**。

1. `EmailSubject`，也就是 `Global.EmailSubject`：

   ```powerfx
   "[Leave Pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " & Text(Global.Role)
   ```

2. `EmailBody`，也就是 `Global.EmailBody`：

   ```powerfx
   "<p>Leave pre-check completed.</p>" &
   "<p><b>Role:</b> " & Text(Global.Role) & "<br>" &
   "<b>Store:</b> " & If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) & "<br>" &
   "<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
   "<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
   "<b>Restriction result:</b> " & Topic.RestrictionResult & "<br>" &
   "<b>Notice result:</b> " & Topic.NoticeResult & "</p>"
   ```

### Task 8.3 - 调用 Send an email (V2)

1. 在这两个节点下方，选择 **+** > **Add a tool** > **Send an email (V2)**。
2. 以 **Custom value** 设置输入：

   | 输入 | 值 |
   |---|---|
   | **To** | `System.User.Email` |
   | **Subject** | `Global.EmailSubject` |
   | **Body** | `Global.EmailBody` |

3. 在工具节点下方添加 **Send a message**：

   ```text
   A pre-check summary email has been sent.
   ```

4. 选择 **Save**，然后再次运行测试案例 1。到你的邮箱确认是否收到电子邮件。

---

## 验证你的成果

| 检查项目 | Done |
|---|---|
| 婚假的回答显示 **5 天**，并引用人力资源指南 | [ ] |
| **Escalate** 为 **Off**，且 **Conversation Start** 显示新的问候消息 | [ ] |
| 已创建 entity **Store code**（`^S\d{3}$`）和 **Leave type** | [ ] |
| `Role` 和 `StoreCode` 是 **Global**，而且同一个对话中的第二次预检会跳过它们 | [ ] |
| **Store staff**、**Head office** 和 **Sick leave** 的 restriction 结果都正确 | [ ] |
| 1–2 天休假少于 3 个 Monday-Friday 工作日，及 3 天及以上休假少于 14 个自然日，都显示对应的 notice 警示 | [ ] |
| 结果以 **Adaptive Card** 显示在聊天中 | [ ] |
| 可选：结果电子邮件已收到，或你已使用备用方案 | [ ] |

## 总结

你把 Ask HR 重建为一个 agent：它依据带引用的指南回答，并运行以规则为基础的 Leave pre-check：

- 带引用、有据可依的回答
- 受管理的 system topic 和自定义 entity
- 只收集一次角色和门店代码、并以 **Global** 变量共享的可重复使用 topic
- 日期计算和多规则逻辑
- 聊天中的 Adaptive Card，以及可选的 Outlook 电子邮件

### 关键结论

答案存在于文档中的问题，使用 knowledge。当顺序、验证和一致的结果很重要时，使用 topic。需要在 topic 之间共享的数据用 **Global** 变量，其他一律使用 **Topic** 变量。

在 [Standard 03](../../standard-03-manage-knowledge/zh-cn/index.md) 中，你会把结构化数据和公司文档添加为 knowledge。

---

## 清理

如果审核时不需要，请删除 **Ask HR**。在 **Agents** 页面打开 agent 的命令菜单，选择 **Delete**。如果 agent 在 solution 中，请先从 solution 中移除。请从你的邮箱删除测试用的电子邮件。

## Note: If the Outlook connector isn't available

如果 connector 被策略禁用：

1. 跳过 Exercise 8。
2. 保留 Adaptive Card 作为最终输出。
3. 把下列这一行加到卡片末尾，或加成卡片之后的一条消息：

   ```text
   Please copy this result and send it to your manager or HR mailbox.
   ```

4. 在你的 Lab 笔记中记录：由于策略限制，电子邮件步骤**未完成**。

## Note: If the Edit with Copilot panel isn't available

请按 Task 4.2 的目标结构，手动创建 **Employee Context** 的节点，并通过 **Send a message** > **Add** > **Adaptive card** 添加 Adaptive Card，再使用 Task 6.2 的公式。
