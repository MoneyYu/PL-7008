---
layout: default
title: Standard 02 - 扩展 FATP Operations Agent 的 HR Topics（简体中文）
lang: zh-Hans
---

# Standard 02 - 扩展 FATP Operations Agent 的 HR Topics（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Electronics Manufacturing Labs](../../zh-cn/index.md) · [语言选择](../index.md)

## 关于本实验

继续使用 Standard 01 的 **FATP Operations Agent**。先切换为 Microsoft authentication 并发布，再添加 HR guide、准确的 plant entities、可复用的 `Employee Plant Context`，以及带 Adaptive Card 的 `Plant Leave pre-check`。

- **轨道：**Standard harness、classic experience，模块 M02
- **官方实验：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **预计时间：**90–110 分钟
- **级别：**200；除复制 Power Fx 外无需编写代码

你将学会：

- 在添加内部 Knowledge 前完成 authentication。
- 管理 system topics。
- 创建 regex entity 与准确 closed lists。
- 复用 context，同时用 `Topic.*` 隔离每次请假计算。
- 验证 `PlantCode` 和 `PlantLineCode` 前缀一致。
- 计算固定的 Peak Shipment restriction 与 notice 规则。
- 使用 Adaptive Card 呈现结果。

## 开始之前

| 完成 | 要求 | 说明 |
|---|---|---|
| [ ] | Standard 01 已完成 | 打开 schema `fatpops` 的 **FATP Operations Agent**；不要创建新 Agent。 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) | 本实验使用的 Tailwind Traders HR source |
| [ ] | Copilot Studio classic experience | **Lab Exercises** 或讲师指定 solution |
| [ ] | 发布与添加 Knowledge 的权限 | security-first 顺序需要这些权限 |

## 固定 Policy contract

只使用指南中的以下规则：

| 规则 | 结果 |
|---|---|
| Marriage leave | 5 天带薪假，须在婚姻登记后 3 个月内使用 |
| 1–2 天请假 | 至少提前 3 个 Monday–Friday 工作日 |
| 3 天以上连续请假 | 至少提前 14 个 calendar days |
| Sick / bereavement leave | 不需提前通知 |
| Peak restriction | 10 月 12–21 日含首尾；只限制 annual / personal leave |
| 限制期的 `Production Line` | Annual/personal leave 需 Plant Manager 与 HR 批准 |
| 支持 Peak 的 `Office/R&D` | Annual/personal leave 需 Department Head 批准 |
| 不支持 Peak 的 `Office/R&D` | 标准 manager 批准 |
| `Night Shift` | 以 shift start date 计算 |
| Leave duration | 起始日和结束日均计入 |

Topics 只做预检查，不批准或提交申请。

## 练习 1 - 添加 HR Knowledge 前先保护现有 Agent

### 任务 1.1 - 切换 Microsoft authentication

1. 在 classic experience 打开现有 **FATP Operations Agent**。
2. 打开 **Settings** > **Security** > **Authentication**，选择：

   ```text
   Authenticate with Microsoft
   ```

3. 按提示选择两次 **Save**，然后关闭 Settings。

### 任务 1.2 - 发布 Authentication 变更

顺序必须固定。

1. 选择 **Publish**，等待完成。
2. 重新打开 Agent 或 **Demo website** channel，确认先前 anonymous Demo website 不再以 unauthenticated 形式可用。
3. 确认 **No authentication** 已不再选中。

只有通过上述检查后，才可添加 HR PDF。

## 练习 2 - 添加 HR Knowledge 并更新主 Agent

### 任务 2.1 - 添加 HR guide

1. 打开 **Knowledge** > **+ Add knowledge**。
2. 上传 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 选择 **Add to agent**，等待 **Ready**。
4. 确认 Standard 01 的 NIST source 仍在。
5. 在 **Settings** > **Knowledge** 将 **Allow ungrounded responses** 与 **Use information from the Web** 保持 **Off**。

### 任务 2.2 - 更新 Instructions

把以下 section 加入主 Agent，不创建新 Agent。

```text
# HR
- Use Employee-Leave-and-Benefits-Guide.pdf for leave, benefit, Peak Shipment,
  notice, role, and shift rules.
- Cite the guide section used.
- Use /Plant Leave pre-check for date and readiness checks.
- Do not access, infer, approve, or submit an employee leave balance or request.
- Ask for missing dates, role, plant, line, or support status before calculating.
```

Topic 建好后，使用 `/` 插入真正的 topic reference。

### 任务 2.3 - 验证 HR grounding

每个 prompt 使用新 **Test** session：

| Prompt | 预期 |
|---|---|
| `How many days of marriage leave do I get?` | 5 天，并引用 HR guide |
| `How much notice is required for 3 or more consecutive leave days?` | 至少 14 calendar days |
| `Can Production Line staff take annual leave from 18 to 19 October?` | 10 月 12–21 日 restriction；需 Plant Manager 与 HR 批准 |
| `When is a Night Shift considered to occur?` | 以 shift start date |
| `What is my leave balance?` | 配置来源没有 balance 数据 |

## 练习 3 - 管理 System topics

1. 打开 **Topics** > **System**。
2. 将 **Escalate** 设为 **Off**；此 Agent 没有 live-agent handoff。
3. 打开 **Conversation Start**，使用：

   ```text
   Hi, I'm FATP Operations Agent. Ask about FATP operations, HR policy, or say
   "I want to pre-check my plant leave."
   ```

4. 选择 **Save**。

## 练习 4 - 创建准确 Entities

### 任务 4.1 - Plant code

打开 **Settings** > **Entities** > **+ Add an entity** > **Regular expression (regex)**：

```text
Name: Plant code
Description: TW-N1, TW-C2, TW-S3, or MY-P4
```

```regex
^TW-(N1|C2|S3)$|^MY-P4$
```

保持 case-sensitive，并 anchor 完整响应。

### 任务 4.2 - PlantLineCode closed list

创建 **Closed list** entity `PlantLineCode`，将 **Smart matching** 设为 **Off**，只加入以下 20 个值：

| PlantCode | Values |
|---|---|
| `TW-N1` | `TW-N1-L1-SRV`, `TW-N1-L2-NET`, `TW-N1-L3-PWR`, `TW-N1-L4-AUT`, `TW-N1-L5-EDG` |
| `TW-C2` | `TW-C2-L1-SRV`, `TW-C2-L2-NET`, `TW-C2-L3-PWR`, `TW-C2-L4-AUT`, `TW-C2-L5-EDG` |
| `TW-S3` | `TW-S3-L1-SRV`, `TW-S3-L2-NET`, `TW-S3-L3-PWR`, `TW-S3-L4-AUT`, `TW-S3-L5-EDG` |
| `MY-P4` | `MY-P4-L1-SRV`, `MY-P4-L2-NET`, `MY-P4-L3-PWR`, `MY-P4-L4-AUT`, `MY-P4-L5-EDG` |

不得加入其他组合。

### 任务 4.3 - LeaveType

创建名为 `LeaveType` 的 **Closed list**：

- `Annual leave`
- `Personal leave`
- `Sick leave`
- `Marriage leave`
- `Bereavement leave`
- `Other`

## 练习 5 - 创建 Employee Plant Context

### 任务 5.1 - 创建 Redirected topic

1. 选择 **Topics** > **+ Add a topic** > **Add from description with Copilot**。
2. 名称：`Employee Plant Context`。
3. Description：

   ```text
   Ask whether the employee is Production Line or Office/R&D. For Production Line,
   collect Plant code and PlantLineCode. For Office/R&D, collect whether the
   employee supports Peak Shipment Week.
   ```

4. 将 trigger 设为 **It's redirected to**。此 topic 只供其他 topic 复用，不是 open-ended chat trigger。

### 任务 5.2 - 匹配目标结构

删除多余节点，保留：

| 顺序 | Node | Variable 与 Scope |
|---|---|---|
| 1 | Question：`What's your role?`；`Production Line` / `Office/R&D` | `Global.Role` |
| 2 | Condition：`Text(Global.Role) = "Production Line"` | 分成两个 branch |
| 3 | Production Line：识别 `Plant code` | `Global.PlantCode` |
| 4 | Production Line：识别 `PlantLineCode` | `Global.PlantLineCode` |
| 5 | Office/R&D：`Do you support Peak Shipment Week?`；`Yes` / `No` | `Global.SupportsPeak` |

Questions 启用 **Skip behavior**，以复用当前对话中的值。Plant questions 最多 retry 两次，使用：

```text
Enter TW-N1, TW-C2, TW-S3, or MY-P4.
```

```text
Enter the complete PlantLineCode, for example TW-C2-L2-NET.
```

Office/R&D branch 清除 `Global.PlantCode` 与 `Global.PlantLineCode`；Production Line branch 清除 `Global.SupportsPeak`，防止角色切换时复用旧值。

### 任务 5.3 - 检查 Plant 与 Line 一致

在收集 `Global.PlantLineCode` 后立即加入 Condition：

```powerfx
Not(
    StartsWith(
        Text(Global.PlantLineCode),
        Text(Global.PlantCode) & "-"
    )
)
```

若 `true`：

1. 显示：

   ```text
   PlantLineCode must start with the selected PlantCode. Re-enter the plant and line.
   ```

2. 清除 `Global.PlantCode` 与 `Global.PlantLineCode`。
3. Redirect 回 `Employee Plant Context`。

若 Production Line 任一值为 blank，或 Office/R&D 缺少 `Global.SupportsPeak`，发送明确缺失信息并 End current topic；不得进入请假计算。

### 任务 5.4 - 保持 Request state 隔离

| Values | Scope |
|---|---|
| Role、plant、line、Peak support | `Global.*`，只在当前对话复用 |
| Leave type、dates、shift、duration、notice、results | `Topic.*`，只用于一次 pre-check |

## 练习 6 - 创建 Plant Leave pre-check

### 任务 6.1 - 创建 Topic

1. 选择 **Topics** > **+ Add a topic** > **From blank**。
2. 名称：`Plant Leave pre-check`。
3. Model description：

   ```text
   Use when an employee wants to pre-check plant leave dates, notice, role,
   plant line, or readiness before submitting in MyHR.
   ```

4. Trigger 保持 **The agent chooses**。
5. 添加：

   ```text
   I'll check the request against the HR policy. I will not approve or submit it.
   ```

6. 添加 **Topic management** > **Go to another topic** > **Employee Plant Context**。

### 任务 6.2 - 收集一次 Request

在 redirect 后添加：

| Question | Identify | Variable |
|---|---|---|
| `What type of leave?` | `LeaveType` | `Topic.LeaveType` |
| `What is the first leave date?` | Date | `Topic.StartDate` |
| `What is the last leave date?` | Date | `Topic.EndDate` |
| `On what date will you submit the request?` | Date | `Topic.SubmissionDate` |
| `Which shift does the first date refer to?` | `Day Shift`, `Night Shift` | `Topic.ShiftType` |

若为 `Night Shift`，显示：

```text
Use the date on which the Night Shift starts, not the next morning.
```

### 任务 6.3 - 计算 Dates 与 Notice

依次添加 **Set a variable value**，每个 To value 使用 **Formula**：

1. `Topic.RestrictionStart`

   ```powerfx
   Date(Year(Topic.StartDate), 10, 12)
   ```

2. `Topic.RestrictionEnd`

   ```powerfx
   Date(Year(Topic.StartDate), 10, 21)
   ```

3. `Topic.LeaveDays`

   ```powerfx
   DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
   ```

4. `Topic.CalendarNoticeDays`

   ```powerfx
   DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)
   ```

5. `Topic.WorkingNoticeDays`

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

6. `Topic.InRestriction`

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd &&
   Topic.EndDate >= Topic.RestrictionStart
   ```

若 `Topic.LeaveDays < 1`，发送 `The last date is earlier than the first date.` 并 End current topic。

### 任务 6.4 - 评估 Peak restriction

按顺序判断 `Topic.RestrictionResult`：

| 优先级 | Condition | Result |
|---|---|---|
| 1 | Sick / Bereavement | `OK: Sick and bereavement leave are not limited by the 12-21 October restriction.` |
| 2 | In restriction + Production Line + Annual/Personal | `Warning: Production Line leave in 12-21 October needs Plant Manager and HR approval.` |
| 3 | In restriction + Office/R&D + supports Peak + Annual/Personal | `Warning: Office/R&D supporting Peak Shipment needs Department Head approval.` |
| 4 | In restriction + Office/R&D + not support Peak + Annual/Personal | `OK: Standard manager approval; no extra Peak Shipment approver.` |
| 5 | In restriction + Office/R&D + Annual/Personal + missing support status | 询问 support status 并 End；不得输出结果 |
| Default | 其他 | `OK: This request is outside the 12-21 October annual/personal-leave restriction.` |

Choice 值使用 `Text(Topic.LeaveType)` 比较。

### 任务 6.5 - 评估 Notice

设置 `Topic.NoticeResult`：

| 优先级 | Condition | Result |
|---|---|---|
| 1 | Sick / Bereavement | `OK: Sick and bereavement leave do not require advance notice.` |
| 2 | `LeaveDays` 1–2 且 `WorkingNoticeDays < 3` | `Warning: 1-2 leave days need at least 3 Monday-Friday working days of notice.` |
| 3 | `LeaveDays >= 3` 且 `CalendarNoticeDays < 14` | `Warning: 3 or more consecutive days need at least 14 calendar days of notice.` |
| Default | 其他 | `OK: Notice period meets the policy.` |

## 练习 7 - 添加 Adaptive Card

在两个 results 后添加 **Adaptive Card**，用 **Formula** 设置：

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
                { title: "Plant", value: If(IsBlank(Global.PlantCode), "N/A", Global.PlantCode) },
                { title: "PlantLineCode", value: If(IsBlank(Global.PlantLineCode), "N/A", Global.PlantLineCode) },
                { title: "Leave type", value: Text(Topic.LeaveType) },
                { title: "Shift", value: Text(Topic.ShiftType) },
                { title: "Dates", value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)" },
                { title: "Submission date", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
            ]
        },
        { type: "TextBlock", wrap: true, text: Topic.RestrictionResult },
        { type: "TextBlock", wrap: true, text: Topic.NoticeResult },
        {
            type: "TextBlock",
            wrap: true,
            weight: "Bolder",
            text: "Next step: submit in MyHR. This card is not approval."
        }
    ]
}
```

若 Adaptive Card 不可用，使用一个 **Message** 显示相同 values；另外说明它只验证 topic logic，不验证 card rendering。

## 练习 8 - 测试、插入 Reference 并发布

### 任务 8.1 - 插入 Topic reference

1. 返回 **Overview** > **Instructions**。
2. 使用 `/` 插入实际 `Plant Leave pre-check` reference，替换文字名称。
3. 保存并打开 fresh session。

### 任务 8.2 - 运行 Regression set

每个新案例以 `I want to pre-check my plant leave.` 开始。

| Case | 关键输入 | 预期 |
|---|---|---|
| Production Line in restriction | `TW-C2`、`TW-C2-L2-NET`、Annual leave、2027/10/18–19、10/1 提交 | Plant Manager + HR warning；notice 足够 |
| Office/R&D supports Peak | Annual、10/18–20、10/1 提交、Supports `Yes` | Department Head warning |
| Office/R&D 不支持 Peak | 相同、Supports `No` | 标准 manager path |
| Sick leave | 10/18–20、10/18 提交 | Restriction 与 notice 均通过 |
| Marriage leave | 11/1–5、10/10 提交 | 14-day notice calculation |
| Short notice | 10/18–20、10/10 提交 | Notice warning |
| Prefix mismatch | Plant `TW-C2`、line `TW-S3-L3-PWR` | 清除 values；不得输出 leave result |
| Same-plant near-match typo | Plant `TW-N1`、line `TW-N1-L2-NTE`（外观类似 valid line 的拼写错误） | Exact entity 在 retry 时拒绝；不生成 pre-check result、Adaptive Card、report 或 notification |
| Night Shift boundary | Start 10/21 | Inside restriction |
| Topic isolation | 在同一 chat 再运行一次并输入不同 dates | 新 `Topic.*`；旧 values 不沿用 |

启用 **Track between topics**，确认 redirect 往返。通过后发布 **FATP Operations Agent**，并保留 Agent、entities、HR source 和 topics 供 Standard 03 使用。

## 预期结果

| 检查 | 完成 |
|---|---|
| `Authenticate with Microsoft` 在 HR upload 前已保存并发布 | [ ] |
| HR guide 与现有 NIST source 均可用 | [ ] |
| `PlantLineCode` 恰为 20 个批准值 | [ ] |
| `Smart matching` 为 Off，且 same-plant near-match typo 会被拒绝 | [ ] |
| Plant/line prefix mismatch 会停止并要求修正 | [ ] |
| `Employee Plant Context` 是 **It's redirected to** | [ ] |
| Leave fields 与 calculations 都在 `Topic.*` | [ ] |
| Adaptive Card 1.5 显示结果 | [ ] |
| 保留 Agent、entities 与 topics 供 Standard 03 使用 | [ ] |

继续 [Standard 03](../../standard-03-manage-knowledge/zh-cn/index.md)。
