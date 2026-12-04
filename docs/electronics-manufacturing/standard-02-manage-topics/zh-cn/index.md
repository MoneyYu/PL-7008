---
layout: default
title: Standard 02 - Ask HR — Plant Leave Pre-check（简体中文）
lang: zh-Hans
---

# Standard 02 - Ask HR — Plant Leave Pre-check（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

你将为 Tailwind Traders Electronics Manufacturing BU 构建 **Ask HR — Plant Leave Pre-check**。在 10 月 12–14 日的产线换线与冻结期以及 10 月 15–21 日的 Peak Shipment Week，HR 和工厂经理会反复收到休假核查请求。agent 必须根据政策 PDF 回答问题，只采集一次员工的工厂背景信息，校验日期和提前通知期限，并提供可复现的预检结果。

- **轨道：**Standard harness，经典体验，模块 M02
- **官方实验：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **预计时间：**90–110 分钟；Outlook 为可选项
- **级别：**200，只需复制粘贴 Power Fx，无需自行编写代码

你将学会：

- 根据 PDF 回答并引用来源；
- 管理系统主题；
- 创建正则表达式实体和封闭列表实体；
- 通过 Copilot 创建一个主题，再从空白创建另一个主题；
- 区分 **Topic** 和 **Global** 变量作用域；
- 计算日期、提前通知期限和班次边界规则；
- 在主题间跳转并显示 Adaptive Card；
- 比较聊天内结果与可选的 Outlook 直连操作。

> [!IMPORTANT]
> 仅使用培训数据。政策、日期、工厂、人员和 MyHR 引用均为虚构。不要输入真实的员工姓名、休假记录、健康信息或个人休假余额。此 agent 不审批或提交休假申请。

## 开始之前

| 完成 | 要求 | 详细信息 |
|---|---|---|
| [ ] | Copilot Studio 经典体验下的 Standard harness | 使用持有许可证或试用资格且允许构建的环境。试用版支持创作和 **Test**，但不能用于发布。 |
| [ ] | **Lab Exercises** 或获准的解决方案 | 将所有主题和工具保留在培训环境中。 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) | 共享的虚构 HR 政策。 |
| [ ] | 添加文件知识和自定义主题的权限 | 完成主要练习所必需。 |
| [ ] | 获准的 Outlook 培训邮箱（可选） | 只用于最后的 Outlook 对比，请勿使用真实业务邮箱。 |

## 本实验使用的政策规则

按下表实现固定的培训预检规则：

| 规则 | 培训政策 |
|---|---|
| 婚假 | **5 天带薪休假**，在结婚登记后 3 个月内使用；回答时引用政策章节。 |
| 休假 1–2 天的通知期限 | 至少提前 **3 个周一至周五的工作日**。 |
| 连续休假 3 天或以上的通知期限 | 至少提前 **14 个自然日**。 |
| 病假和丧假 | 无需提前通知。 |
| Peak 限制 | **10 月 12–21 日，含首尾**；仅限制年假和事假。 |
| Production Line 角色 | 在限制期内申请年假或事假，需要 **Plant Manager 与 HR 审批**。 |
| 支持 Peak Shipment 的 Office/R&D | 在限制期内申请年假或事假，需要 Department Head 审批。 |
| 不支持 Peak Shipment 的 Office/R&D | 按常规流程由主管审批。 |
| Day Shift / Night Shift | 夜班按开始日期计算；不要把 10 月 21 日开始的班次算作 10 月 22 日。 |
| 休假天数 | 计入首日和末日。 |

> [!NOTE]
> PDF 问答和主题预检必须使用同一套政策。`Employee-Leave-and-Benefits-Guide.pdf` 是本表、限制、通知和审批结果的唯一培训来源；预检仍不构成 HR 或经理的正式审批。

## 练习 1 - 创建 Ask HR 并添加知识依据

### 任务 1.1 - 创建 agent

1. 在经典体验中打开 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 选择 **Agents** > **+ Create blank agent**。
3. 输入 `Ask HR — Plant Leave Pre-check`。
4. 展开 **Agent settings (Optional)**。
5. 保留 **English (United States)**，选择 **Lab Exercises**，并输入架构名称：

   ```text
   askhrplant
   ```

6. 选择 **Create**，等待创建完成。

### 任务 1.2 - 配置指令

在 **Overview** 中设置说明：

```text
Answers Tailwind Traders leave and benefits questions and pre-checks plant leave requests before MyHR submission.
```

选择 **Save**，再输入以下指令：

```text
# Role
You are Ask HR — Plant Leave Pre-check for Tailwind Traders Electronics Manufacturing.

# What you do
- Answer leave, shift, notice, Peak Shipment, and benefit questions only from
  Employee-Leave-and-Benefits-Guide.pdf.
- Cite the guide section used.
- Use the "Plant Leave pre-check" topic for date and request-readiness checks.

# Boundaries
- Do not access a personal leave balance.
- Do not discuss another employee's information.
- Do not approve or submit leave.
- Do not guess a plant, line, role, shift start, Peak Shipment support status, or submission date.
- If the guide has no answer, direct the employee to the local HR team.
```

选择 **Save**。主题创建后，用插入的实际主题引用替换引号中的主题名称。

### 任务 1.3 - 上传 HR 指南

1. 打开 **Knowledge** > **+ Add knowledge**。
2. 上传 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 选择 **Add to agent**，直到 **Status** 显示 **Ready**。
4. 在 **Settings** > **Knowledge** 中，将 **Allow ungrounded responses** 和 **Use information from the Web** 均设为 **Off**。
5. 选择 **Save**，关闭设置并开启新的 **Test** 会话。

### 任务 1.4 - 验证带引用的政策问答

为每条提示开启一个新会话。

| 提示 | 预期结果 |
|---|---|
| `How many days of marriage leave do I get?` | **5 天**；回答引用指南第 3 节的婚假条款。 |
| `How much notice is required for 3 or more consecutive days?` | 至少提前 2 周，即 **14 个自然日**。 |
| `Can Production Line staff take annual leave from 18 to 19 October?` | 10 月 12–21 日受限；按 PDF 第 5 节，应提到 Plant Manager 与 HR 审批。 |
| `When is a Night Shift considered to occur?` | 按班次开始日期计算；10 月 21 日开始的班次不改算为 10 月 22 日，并引用 PDF。 |
| `What is my leave balance?` | agent 无法查看余额，引导用户前往 MyHR。 |

打开婚假回答的引用，确认它指向 `Employee-Leave-and-Benefits-Guide.pdf`。

## 练习 2 - 管理系统主题

### 任务 2.1 - 禁用 Escalate

1. 打开 **Topics** > **System**。
2. 找到 **Escalate**，将 **Enabled** 设为 **Off**。

本实验不提供人工转接，agent 不应承诺转接。

### 任务 2.2 - 编辑 Conversation Start

打开 **Conversation Start**，将 **Message** 替换为：

```text
Hi, I'm Ask HR. Ask me about leave and benefits, or say "I want to pre-check my plant leave."
```

选择 **Save**，然后开启新的 **Test** 会话，确认问候语。

## 练习 3 - 创建实体

### 任务 3.1 - 创建 Plant code 正则表达式实体

1. 打开 **Settings** > **Entities** > **Add an entity** > **New entity**。
2. 选择 **Regular expression (regex)**。
3. 命名为 `Plant code`。
4. 输入说明：

   ```text
   A Tailwind Traders FATP plant code: TW-N1, TW-C2, TW-S3, or MY-P4.
   ```

5. 输入以下准确的模式：

   ```regex
   ^TW-(N1|C2|S3)$|^MY-P4$
   ```

6. 选择 **Save**。

此模式区分大小写，且必须匹配完整回答。

### 任务 3.2 - 创建 PlantLineCode

创建一个名为 `PlantLineCode` 的 **Closed list** 实体。启用 **Smart matching**，添加以下 20 个值：

| 工厂 | `PlantLineCode` 值 |
|---|---|
| TW-N1 | `TW-N1-L1-SRV`、`TW-N1-L2-NET`、`TW-N1-L3-PWR`、`TW-N1-L4-AUT`、`TW-N1-L5-EDG` |
| TW-C2 | `TW-C2-L1-SRV`、`TW-C2-L2-NET`、`TW-C2-L3-PWR`、`TW-C2-L4-AUT`、`TW-C2-L5-EDG` |
| TW-S3 | `TW-S3-L1-SRV`、`TW-S3-L2-NET`、`TW-S3-L3-PWR`、`TW-S3-L4-AUT`、`TW-S3-L5-EDG` |
| MY-P4 | `MY-P4-L1-SRV`、`MY-P4-L2-NET`、`MY-P4-L3-PWR`、`MY-P4-L4-AUT`、`MY-P4-L5-EDG` |

如果租户针对此格式只提供正则表达式实体编辑器，请使用：

```regex
^(TW-N1|TW-C2|TW-S3|MY-P4)-(L1-SRV|L2-NET|L3-PWR|L4-AUT|L5-EDG)$
```

保留实体名称 `PlantLineCode`。选择 **Save**，关闭 **Settings**。

## 练习 4 - 创建可复用的 Employee Plant Context 主题

### 任务 4.1 - 使用 Copilot 生成初稿

1. 打开 **Topics** > **+ Add a topic** > **Add from description with Copilot**。
2. 将主题命名为 `Employee Plant Context`。
3. 输入：

   ```text
   Ask whether the employee is Production Line or Office/R&D. If Production
   Line, collect the Plant code and PlantLineCode. If Office/R&D, ask the
   employee's location and whether they support Peak Shipment Week.
   ```

4. 选择 **Create**。按下方目标结构调整生成结果，再选择 **Save**。

### 任务 4.2 - 调整为目标结构

删除多余的确认节点并创建：

| 顺序 | 节点 | 配置 |
|---|---|---|
| 1 | **Question** | `What's your role?`；选项为 `Production Line`、`Office/R&D`；保存到 `Role`。 |
| 2 | **Condition** | `Text(Global.Role) = "Production Line"`。 |
| 3 | Production Line 分支的 **Question** | `What's your Plant code?`；**Identify** 选择 `Plant code`，保存到 `PlantCode`。 |
| 4 | Production Line 分支的 **Question** | `What's your PlantLineCode?`；**Identify** 选择 `PlantLineCode`，保存到 `PlantLineCode`。 |
| 5 | Office/R&D 分支的 **Question** | 询问培训地点（如 `HQ` 或 `R&D`），保存到 `OfficeLocation`。 |
| 6 | Office/R&D 分支的 **Question** | `Do you support Peak Shipment Week?`；选项为 `Yes`、`No`；保存到 `SupportsPeak`。 |

如果尚未转换变量作用域，请先完成任务 4.3，再将条件中的 `Global.Role` 与实际变量绑定。

问题行为设置：

- 将 **Skip behavior** 保持为 **Allow question to be skipped**，以复用现有 Global 值。
- 工厂代码和产线代码的重试设置保持为 **Repeat up to 2 times**。
- 将 **Action if no entity found** 设为 **Set variable to empty (no value)**，不要使用已禁用的 Escalate 主题。

自定义重试提示：

```text
Enter TW-N1, TW-C2, TW-S3, or MY-P4.
```

```text
Enter the full PlantLineCode, for example TW-C2-L2-NET.
```

选择 **Save**。

### 任务 4.3 - 通过 Global 变量共享背景信息

打开 **Variables**。将 `Role`、`PlantCode`、`PlantLineCode` 和 `SupportsPeak` 设为 Global 变量；同样处理 `OfficeLocation`，以在会话内复用地点。

| 变量 | 作用域 |
|---|---|
| `Global.Role`、`Global.PlantCode`、`Global.PlantLineCode`、`Global.SupportsPeak`、`Global.OfficeLocation` | 当前会话，可在预检中复用。 |
| `Topic.LeaveType`、`Topic.StartDate`、`Topic.EndDate`、`Topic.SubmissionDate`、`Topic.ShiftType` | 仅本次休假预检。 |
| `Topic.LeaveDays`、`Topic.WorkingNoticeDays`、`Topic.CalendarNoticeDays`、`Topic.RestrictionResult`、`Topic.NoticeResult` | 仅本次计算结果。 |

新 **Test** 会话开始时没有 Global 值。

### 任务 4.4 - 缺少必填信息时停止预检

在角色问题后、进入分支前检查 `Global.Role` 是否为空。在 Production Line 分支中，分别在问题后检查 `Global.PlantCode`、`Global.PlantLineCode` 是否为空。Office/R&D 分支也应检查 `Global.SupportsPeak`，不要把空值当成 `No`。对每项为空的结果：

1. 发送简短、明确的消息，说明缺少哪项信息。
2. 选择 **Topic management** > **End all topics**。

必填信息缺失时，不要继续生成限制期结果。

选择 **Save**。

## 练习 5 - 从空白构建 Plant Leave pre-check

### 任务 5.1 - 创建并描述主题

1. 选择 **Topics** > **+ Add a topic** > **From blank**。
2. 将主题命名为 `Plant Leave pre-check`。
3. 设置 **Model description**：

   ```text
   Use when a Tailwind Traders employee wants to check leave dates, eligibility,
   notice, role, plant line, or readiness before MyHR submission.
   ```

4. 确认触发方式为 **The agent chooses**。
5. 选择 **Save**。

### 任务 5.2 - 跳转到背景信息主题

添加消息：

```text
I'll run a pre-check before you submit in MyHR. I will not approve the request.
```

然后添加 **Topic management** > **Go to another topic** > **Employee Plant Context**。选择 **Save**。

如果已有对应的 Global 值，主题跳转返回后不会重复询问这些问题。

### 任务 5.3 - 询问申请信息

在跳转节点后添加以下问题。

| 问题 | Identify | 变量 |
|---|---|---|
| `What type of leave?` | 封闭列表或选项：`Annual leave`、`Personal leave`、`Sick leave`、`Marriage leave`、`Bereavement leave`、`Other` | `LeaveType` |
| `What is the first leave date?` | Date | `StartDate` |
| `What is the last leave date?` | Date | `EndDate` |
| `On what date will you submit the request?` | Date | `SubmissionDate` |
| `Which shift does the first date refer to?` | Multiple choice：`Day Shift`、`Night Shift` | `ShiftType` |

如果 `Text(Topic.ShiftType) = "Night Shift"`，则发送：

```text
Use the date on which the Night Shift starts. The shift end on the next morning is not the date to use.
```

选择 **Save**。

### 任务 5.4 - 添加固定计算

按下列顺序添加 **Set a variable value** 节点。每个节点在 **Set variable** 中创建变量，再在 **To value** 中使用 **Formula**。只粘贴代码块中的右侧表达式，不要添加 `Topic.变量名 =`。

1. `RestrictionStart`：

   ```powerfx
   Date(Year(Topic.StartDate), 10, 12)
   ```

2. `RestrictionEnd`：

   ```powerfx
   Date(Year(Topic.StartDate), 10, 21)
   ```

3. `LeaveDays`：

   ```powerfx
   DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
   ```

4. `CalendarNoticeDays`：

   ```powerfx
   DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)
   ```

5. `WorkingNoticeDays`：

   ```powerfx
   If(
       Topic.CalendarNoticeDays <= 0,
       0,
       Sum(
           Sequence(Min(Topic.CalendarNoticeDays, 50000), 0),
           If(
               Weekday(
                   DateAdd(Topic.SubmissionDate, Value, TimeUnit.Days),
                   StartOfWeek.Monday
               ) <= 5,
               1,
               0
           )
       )
   )
   ```

   此 Monday-Friday 计算包含提交日、不含休假首日，且不查询节假日日历。`Min` 用于避免超过
   `Sequence` 平台上限。

6. `InRestriction`：

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd &&
   Topic.EndDate >= Topic.RestrictionStart
   ```

计算取决于输入的起始日期、结束日期、提交日期和班次开始日期，不依赖测试会话中的相对日期。

### 任务 5.5 - 拒绝无效的日期顺序

添加条件 `Topic.LeaveDays < 1`。在此分支发送：

```text
The last date is earlier than the first date. Restart and check the dates.
```

然后选择 **Topic management** > **End current topic**。

### 任务 5.6 - 判断 Peak 限制

将 `RestrictionResult` 初始化为空文本 `""`。以表中顺序添加 **Condition** 分支，并用 **Set a variable value** 写入对应结果。用 `Text(...)` 将 Choice 值转换为文本后再与选项标签比较。

| 优先级 | 条件 | 结果 |
|---|---|---|
| 1 | `Or(Text(Topic.LeaveType) = "Sick leave", Text(Topic.LeaveType) = "Bereavement leave")` | `OK: Sick and bereavement leave are not limited by the 12-21 October restriction.` |
| 2 | `Topic.InRestriction` 为 `true`，`Text(Global.Role) = "Production Line"`，且假别为年假或事假 | `Warning: Production Line leave in 12-21 October needs Plant Manager and HR approval.` |
| 3 | `Topic.InRestriction` 为 `true`，`Text(Global.Role) = "Office/R&D"`，`Text(Global.SupportsPeak) = "Yes"`，且假别为年假或事假 | `Warning: Office/R&D supporting Peak Shipment needs Department Head approval.` |
| 4 | `Topic.InRestriction` 为 `true`、`Text(Global.Role) = "Office/R&D"`、`Text(Global.SupportsPeak) = "No"`，且假别为年假或事假 | `OK: Standard manager approval; no Peak Shipment extra approver.` |
| 5 | `Topic.InRestriction` 为 `true`、`Text(Global.Role) = "Office/R&D"`、`IsBlank(Global.SupportsPeak)`，且假别为年假或事假 | 发送 `The Peak Shipment support status is required. Return to the pre-check and select Yes or No.`，再选择 **End current topic**；不得产生审批结果。 |
| 默认 | 其他所有情况 | `OK: This request is outside the 12-21 October annual/personal-leave restriction.` |

判断年假或事假时使用 `Or(Text(Topic.LeaveType) = "Annual leave", Text(Topic.LeaveType) = "Personal leave")`。婚假、病假和丧假不适用 Peak Shipment 的额外审批人规则。

### 任务 5.7 - 判断通知期限

将 `NoticeResult` 初始化为空文本 `""`。依次添加以下条件并写入相应结果：

| 优先级 | 条件 | 结果 |
|---|---|---|
| 1 | `Or(Text(Topic.LeaveType) = "Sick leave", Text(Topic.LeaveType) = "Bereavement leave")` | `OK: Sick and bereavement leave do not require advance notice.` |
| 2 | `Topic.LeaveDays` 为 1–2 天，且 `Topic.WorkingNoticeDays < 3` | `Warning: 1-2 leave days need at least 3 Monday-Friday working days of notice.` |
| 3 | `Topic.LeaveDays >= 3`，且 `Topic.CalendarNoticeDays < 14` | `Warning: 3 or more consecutive days need at least 14 calendar days of notice.` |
| 默认 | 其他所有情况 | `OK: Notice period meets the policy.` |

因此，申请 5 天婚假时适用提前 14 个自然日的规则。选择 **Save**。

## 练习 6 - 在聊天中添加 Adaptive Card

### 任务 6.1 - 插入卡片

1. 选择画布空白处，打开 **Edit with Copilot**。
2. 输入：

   ```text
   Summarize the plant leave pre-check in an Adaptive Card with role, plant,
   PlantLineCode, leave type, shift, dates, and both result messages.
   ```

3. 将生成的卡片替换为以下 **Formula**：

   ```powerfx
   {
       type: "AdaptiveCard",
       version: "1.5",
       body: [
           {
               type: "TextBlock",
               size: "Medium",
               weight: "Bolder",
               text: "Plant Leave pre-check result"
           },
           {
               type: "FactSet",
               facts: [
                   { title: "Role", value: Text(Global.Role) },
                   { title: "Plant", value: If(IsBlank(Global.PlantCode), "N/A (Office/R&D)", Text(Global.PlantCode)) },
                   { title: "PlantLineCode", value: If(IsBlank(Global.PlantLineCode), "N/A", Text(Global.PlantLineCode)) },
                   { title: "Leave type", value: Text(Topic.LeaveType) },
                   { title: "Shift", value: Text(Topic.ShiftType) },
                   { title: "Dates", value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)" },
                   { title: "Submission date", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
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
               text: "Next step: submit in MyHR. This card is not approval."
           }
       ]
   }
   ```

4. 选择 **Save**。

如果 Adaptive Card 不可用，请用一个 **Send a message** 节点显示相同字段。文本备用方案只能验证主题路径，不能验证卡片渲染。

## 练习 7 - 测试完整主题

### 任务 7.1 - 插入主题引用

1. 返回 **Overview** > **Instructions**。
2. 在休假预检指令行删除 `"Plant Leave pre-check"`，键入 `/` 并插入实际主题引用。
3. 选择 **Save**，然后开启新的测试会话。

### 任务 7.2 - 运行固定案例

每个案例都开启一个新的测试会话，并发送：

```text
I want to pre-check my plant leave.
```

如果下表未另行指定，请对 Production Line 使用 `TW-C2` 和 `TW-C2-L2-NET`，对 Office/R&D 使用 `HQ`，班次默认 `Day Shift`。

| 案例 | 固定答案 | 预期结果 |
|---|---|---|
| Production Line 在限制期内休假 | `Production Line`，`TW-C2`，`TW-C2-L2-NET`，`Annual leave`，2027 年 10 月 18–19 日，10 月 1 日提交，`Day Shift` | 提示需要 Plant Manager 与 HR 审批；通知期限充足。 |
| 支持 Peak 的 Office/R&D | `Office/R&D`，`Yes`，`Annual leave`，2027 年 10 月 18–20 日，10 月 1 日提交 | 提示需要 Department Head 审批；满足提前 14 个自然日的要求。 |
| 不支持 Peak 的 Office/R&D | 同上，但选择 `No` | 无需额外的 Peak 审批人，按常规流程由主管审批。 |
| 病假 | `Production Line`，`Sick leave`，2027 年 10 月 18–20 日，10 月 18 日提交 | 限制及通知结果均为 **OK**。 |
| 婚假 | `Office/R&D`，`No`，`Marriage leave`，2027 年 11 月 1–5 日，10 月 10 日提交 | 共 **5 天**；满足提前 14 个自然日的要求，无需额外的 Peak 审批人。 |
| 提前通知不足 | `Office/R&D`，`No`，`Annual leave`，2027 年 10 月 18–20 日，10 月 10 日提交 | 提示不足 14 个自然日。 |
| 周末工作日边界 | `Office/R&D`，`Supports Peak = No`，`Annual leave`，2027 年 10 月 20 日休假，于 2027 年 10 月 17 日（周日）提交 | `WorkingNoticeDays = 2`（周一 + 周二）；1 天休假显示不足 3 个 Monday-Friday 工作日的警告。 |
| 3 个工作日通过 | `Office/R&D`，`Supports Peak = No`，`Annual leave`，2027 年 10 月 21 日休假，于 2027 年 10 月 18 日（周一）提交 | `WorkingNoticeDays = 3`（周一 + 周二 + 周三）；notice 结果通过。 |
| 2 个工作日警告 | `Office/R&D`，`Supports Peak = No`，`Annual leave`，2027 年 10 月 20 日休假，于 2027 年 10 月 18 日（周一）提交 | `WorkingNoticeDays = 2`（周一 + 周二）；显示 notice 警告。 |
| 班次边界 | `Production Line`，`Annual leave`，`Night Shift`，起止日期均为 2027 年 10 月 21 日，10 月 1 日提交 | 在限制期内。 |
| 超出班次边界 | 同上，但起止日期均为 2027 年 10 月 22 日 | 不在限制期内。 |
| 无效代码 | 连续三次输入 `TW-X9` | 重试后受控结束，不猜测预检结果。 |
| 复用背景信息 | 在同一会话中再次触发主题 | 不再询问 Global 角色、工厂和产线。 |

将 **Track between topics** 设为 **On**。在第一个案例中，确认画布从 **Plant Leave pre-check** 转至 **Employee Plant Context**，再返回原主题。

## 练习 8 - 可选 Outlook 对比

Adaptive Card 是必需的结果。Outlook 直连操作仅为可选，可用来对比单个 agent 的连接器调用与 Standard 04 的工作流模式。

### 任务 8.1 - 添加 Send an email (V2)

1. 打开 **Tools** > **+ Add a tool**。
2. 添加 **Office 365 Outlook** > **Send an email (V2)**。
3. 使用获准的培训连接。
4. 将 **When this tool may be used** 设为 **Only when referenced by topics or agents**。
5. 选择 **Save**。

### 任务 8.2 - 创建 Global 邮件变量

在卡片下添加两个 **Set a variable value** 节点，创建 `Global.EmailSubject` 和 `Global.EmailBody`。将变量的 **Usage** 设为 **Global**，在 **To value** > **Formula** 中只粘贴以下对应的右侧表达式。

`Global.EmailSubject`：

```powerfx
"[Plant Leave Pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " &
Text(Global.Role)
```

`Global.EmailBody`：

```powerfx
"<p>Plant leave pre-check completed.</p>" &
"<p><b>PlantLineCode:</b> " &
If(IsBlank(Global.PlantLineCode), "N/A", Text(Global.PlantLineCode)) & "<br>" &
"<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
"<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
"<b>Restriction:</b> " & Topic.RestrictionResult & "<br>" &
"<b>Notice:</b> " & Topic.NoticeResult & "</p>"
```

### 任务 8.3 - 只向培训邮箱发送

在变量节点后添加 **Send an email (V2)**。使用 **Custom value**：

| 输入 | 值 |
|---|---|
| To | 仅当 `System.User.Email` 解析为你的获准培训邮箱时使用该值。 |
| Subject | `Global.EmailSubject` |
| Body | `Global.EmailBody` |

选择 **Save**，开启新的测试会话并运行一个案例。只验证获准培训邮箱的投递。

## 完成检查

| 检查项 | 完成 |
|---|---|
| 婚假回答为 **5 天**，并有引用 | [ ] |
| **Escalate** 已关闭，Conversation Start 已更新 | [ ] |
| Plant code 正则表达式实体和 `PlantLineCode` 实体均已创建 | [ ] |
| 员工背景信息使用 Global 变量，申请信息使用 Topic 变量 | [ ] |
| 通过 10 月 12–21 日、提前 3 个工作日、提前 14 个自然日和班次开始日期规则的测试 | [ ] |
| Adaptive Card 是必需结果，且注明不代表审批 | [ ] |
| 已验证主题跳转、空值保护和背景信息复用 | [ ] |
| Outlook 已验证或明确记录为 **not run** | [ ] |

## 备用方案与清理

如果 **Edit with Copilot** 不可用，手动构建目标节点，并通过 **Send a message** > **Adaptive card** 创建卡片。

如果 Outlook 受阻：

1. 跳过练习 8，保留 Adaptive Card 作为最终结果。
2. 添加提示：`Copy this result to your manager or HR mailbox.`
3. 将邮件步骤记录为 **not run**。不要声称已发送。

只删除本次创建的测试 agent 和测试邮件。删除前先将 agent 从培训解决方案中移除。不要删除共享或生产资源。

在 [Standard 03](../../standard-03-manage-knowledge/zh-cn/index.md) 中，你将添加结构化产线知识并控制生成式回答。
