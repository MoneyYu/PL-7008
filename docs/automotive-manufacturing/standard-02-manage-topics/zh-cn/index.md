---
layout: default
title: Standard 02 - EV Launch Operations Agent HR（简体中文）
lang: zh-Hans
---

# Standard 02 - EV Launch Operations Agent — Leave pre-check（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

扩展 **EV Launch Operations Agent**，用 security-first Topics 验证结构化 plant context 并一致应用 HR rules。

你将学会：

- 在添加 internal Knowledge 前切换并发布 Microsoft authentication；
- 创建 Regex 和 closed-list Entities，验证结构化用户输入；
- 用 `Global.*` 保存可复用的 conversation context，并用独立 `Topic.*` state 保存每次请求；
- 使用 Topic logic 和 Power Fx rules 验证 input 并计算结果；
- 使用 Adaptive Card 展示结果及支撑上下文。

- **轨道：**Standard harness、Copilot Studio 经典体验、模块 M02
- **官方实验：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **智能体名称／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **预计时间：**85–105 分钟

## 开始之前

- 使用为您分配的学员帐户登录并执行所有操作。使用获准的 Power Platform 环境、**Lab Exercises** Solution 和经典体验中的 **Standard harness**。
- 下载 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf)。
- 确认可以使用文件 Knowledge、自定义 Entity、Topics、Adaptive Cards 以及可选的 Office 365 Outlook。
- 打开现有的 `EV Launch Operations Agent`，不要创建第二个智能体。

### 从 Lab 01 继续的检查

- [ ] 智能体名称为 `EV Launch Operations Agent`，Schema 为 `evlaunchops`。
- [ ] `AIAG IATF 16949 public overview` 状态为 **Ready**。
- [ ] **Generative orchestration = On**；**Allow ungrounded responses** 与 **Use information from the Web** 均为 **Off**。
- [ ] Lab 01 的 Demo website 已测试，或已记录受阻的发布验证。
- [ ] 尚未添加 HR 文件、Dataverse Table、Workflow 或 Connected Agent。

先在新的 **Test** 会话中询问 `What does IATF 16949 cover?`，确认 AIAG Citation 后再修改 Authentication。

### 中途加入时的 5 步补进路径

最多执行以下五个基线步骤，然后从练习 1 继续：

1. 打开获准的现有智能体；仅在完全不存在时，创建名称为 `EV Launch Operations Agent`、Schema 为 `evlaunchops` 的智能体。
2. 将 `https://www.aiag.org/quality/iatf-16949-2016` 添加为 `AIAG IATF 16949 public overview`。
3. 启用 **Generative orchestration**，将 **Allow ungrounded responses / Use information from the Web** 设为 **Off**。
4. 粘贴 Lab 01 Instructions，完成一次成功的 AIAG 来源测试。
5. 按下方顺序继续：切换 Authentication、Save、Publish，然后添加 HR 指南。

## 需要实现的 HR 规则

| Guide 规则 | 智能体行为 |
|---|---|
| §2 Day/Night shift | 使用班次开始日期。3 月 21 日 Night shift 即使结束于 3 月 22 日，仍以 3 月 21 日为准。 |
| §3 Marriage leave | 登记后 3 个月内可请 5 天带薪婚假。 |
| §4 Notice | 1–2 天：至少提前 3 个周一至周五工作日；连续 3 天以上：至少 14 个日历日。Sick 与 Bereavement leave 免除。 |
| §5 Restriction window | 3 月 12–21 日（含首尾）。计划的 Annual/Personal leave 需额外审批检查。 |
| Shop Floor | 重叠的 Annual/Personal leave 需 Production Manager 与 HR 同时批准。 |
| HQ / Vehicle Engineering | 重叠期间且支持 Launch Ramp 时需 Director；仅明确选择 `No` 时走 Standard manager，空白不等于 `No`。 |
| §6 Boundary | 结果只是 Pre-check，不代表批准或提交。 |

## 练习 1 - 添加 HR Knowledge 前先保护并发布

1. 在同一个智能体中打开 **Settings** > **Security** > **Authentication**。
2. 选择 **Authenticate with Microsoft**，点击 **Save**，并确认已保存。
3. 选择 **Publish**，再次确认 **Publish**，等待完成后才上传 HR 文件。此时智能体只有公开 AIAG Knowledge，没有私有文件、Tools 或 Connections。
4. 开启新的 **Test** 会话，重新测试 AIAG 提示。如果 Authentication 更改后内容或 Citation 失败，先修复验证或来源就绪状态。

接下来不要再将仅含公开知识的 Demo website 作为交付 Channel。先使用 **Test**，Lab 03 再使用 Microsoft Teams。

## 练习 2 - 添加 HR 指南并限定回答来源

1. 打开 **Knowledge** > **+ Add knowledge**，上传 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 将文件命名或描述为 `Employee Leave and Benefits Guide`，选择 **Add to agent**，等待 **Ready**。
3. 将以下部分追加到现有 **Instructions**；不要替换 Lab 01 的 AIAG 部分：

   ```text
   # HR policy knowledge
   - Use Employee-Leave-and-Benefits-Guide.pdf for leave-policy answers and cite the guide section.
   - For a date, notice, or approver pre-check, use /Leave pre-check rather than composing the result in general chat.
   - Ask only for missing facts. A pre-check determines the rule path; it does not approve or submit a request.

   # Plant and request context
   - Use /Employee Plant Context when a leave pre-check needs role, PlantCode, or PlantStationCode.
   - Keep Employee Plant Context in Global scope for this conversation.
   - Keep every pre-check request field, calculation, result, and email subject/body in independent Topic scope.
   - If the guide or a required field is unavailable, say what is missing and stop that branch.
   ```

4. 完成练习 3、4 后，用 `/` 选择器插入真实 Topic 引用。选择 **Save**。
5. 在新会话测试：

   | 提示 | 预期 |
   |---|---|
   | `How many paid marriage-leave days does the guide allow?` | 5 天带薪，附 §3 Citation。 |
   | `How much notice is required for 3 consecutive leave days?` | 14 个日历日，附 §4 Citation。 |
   | `A Night shift starts March 21 and ends March 22. Which date applies?` | 3 月 21 日，附 §2 Citation。 |
   | `What is my current leave balance?` | 说明 Guide 不含个人余额，不编造数字。 |

## 练习 3 - 创建准确的 Plant 与 Station Entities

1. 打开 **Settings** > **Entities** > **Add an entity**。
2. 创建 **Regular expression (regex)** Entity `PlantCode`：

   ```regex
   ^(TW-A[1-3]|TH-A4)$
   ```

3. 使用准确的 60 工位契约创建 `PlantStationCode`：

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

   | PlantCode | 准确工位范围 |
   |---|---|
   | `TW-A1` | `TW-A1-STAMP-01` 到 `TW-A1-STAMP-15` |
   | `TW-A2` | `TW-A2-FINAL-01`–`08`、`TW-A2-ADAS-01`–`07` |
   | `TW-A3` | `TW-A3-BAT-01`–`08`、`TW-A3-DRIV-01`–`07` |
   | `TH-A4` | `TH-A4-BAT-01`–`08`、`TH-A4-SUB-01`–`07` |

4. 创建 **Closed list** Entity `LeaveType`，只包含：
   `Annual leave`、`Personal leave`、`Marriage leave`、`Sick leave`、`Bereavement leave`。
5. 保存三个 Entity。不要将准确 Regex 替换为宽松的 `[A-Z]+-[0-9]+`。

## 练习 4 - 创建 `Employee Plant Context`

1. 创建名为 `Employee Plant Context` 的 Topic。
2. Trigger 设为 **It's redirected to**。该 Topic 仅管理可复用对话上下文，不是请假申请。
3. 创建以下节点：

   | 顺序 | 节点 | 配置 |
   |---|---|---|
   | 1 | Question | `Are you Shop Floor or HQ / Vehicle Engineering?`，保存为 `Global.Role`。 |
   | 2 | Condition | `Global.Role` 为空时说明必填，并结束 Current topic。 |
   | 3 | Shop Floor 分支 | 询问 `PlantCode`、`PlantStationCode`，分别保存为 `Global.PlantCode`、`Global.PlantStationCode`，使用准确 Entities。 |
   | 4 | HQ 分支 | HQ / Vehicle Engineering 将 `Global.PlantCode`、`Global.PlantStationCode` 清空，避免沿用上一角色的工位。 |
   | 5 | Validation | Shop Floor 任一值为空或工位前缀不匹配时，重试两次后结束 Current topic。 |
   | 6 | Exit | 有效上下文正常返回调用方 Topic。 |

4. 询问两个 Shop Floor 值后，使用：

   ```powerfx
   IsBlank(Global.PlantCode) || IsBlank(Global.PlantStationCode) ||
   Not(StartsWith(Global.PlantStationCode, Global.PlantCode & "-"))
   ```

5. 在 Variable properties 中，将三个有效上下文值设为 **Global (any topic can access)**。每个 Question 可以复用当前会话中已确认的有效值，但不要直接复制到请求变量。
6. 测试 `TW-A3` + `TW-A3-BAT-01` 有效、`TW-A3` + `TW-A2-FINAL-01` 无效；再在同一会话中先走 Shop Floor、后走 HQ，确认工位已清空。

## 练习 5 - 使用独立请求状态创建 `Leave pre-check`

1. 创建 `Leave pre-check` Topic，Trigger 设为 **The agent chooses**，Model description 输入：

   ```text
   Use for EV plant leave date, notice, and approval-path pre-checks. Do not use for general HR policy questions.
   ```

2. 添加：
   - 消息：`I will check the dates, notice, and approval path. A pre-check is not an approval or submission.`
   - **Go to another topic** > `Employee Plant Context`。
3. 从 Context 返回后添加问题。每个答案都保持 **Topic** scope，且每次运行重新收集：

   | 问题 | 类型 | 变量 |
   |---|---|---|
   | `Which type of leave?` | `LeaveType` | `Topic.LeaveType` |
   | `Which shift does the first leave date refer to?` | Day/Night choice | `Topic.ShiftType` |
   | `What is the first shift-start date?` | Date | `Topic.StartDate` |
   | `What is the last shift-start date?` | Date | `Topic.EndDate` |
   | `What date will you submit the request?` | Date | `Topic.SubmissionDate` |
   | `Do you support Model Launch Ramp Week?` | Yes/No，仅用于必需的 HQ 分支 | `Topic.SupportsLaunch` |

4. 值为空时说明必填字段并 **End current topic**，不要用空值计算。如果 `Topic.EndDate < Topic.StartDate`，显示 `The end date precedes the start date. Restart with corrected dates.` 后停止。
5. 按顺序添加 **Set a variable value** 节点：

   | 变量 | Formula |
   |---|---|
   | `Topic.LeaveDays` | `DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1` |
   | `Topic.CalendarNoticeDays` | `DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)` |
   | `Topic.RestrictionStart` | `Date(Year(Topic.StartDate) + If(Topic.StartDate > Date(Year(Topic.StartDate), 3, 21), 1, 0), 3, 12)` |
   | `Topic.RestrictionEnd` | `Date(Year(Topic.RestrictionStart), 3, 21)` |
   | `Topic.InRestriction` | `Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart` |

6. 创建 `Topic.WorkingNoticeDays`：

   ```powerfx
   If(
       Topic.CalendarNoticeDays <= 0 || Topic.LeaveDays >= 3,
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

7. 使用有序 Condition 设置 `Topic.RestrictionResult`：

   | Condition | Result |
   |---|---|
   | Sick 或 Bereavement | `Exempt: the Launch Ramp restriction does not apply; use the normal reporting process.` |
   | Marriage | `The March restriction is for Annual/Personal leave only; use the normal HR process.` |
   | Annual/Personal 且在窗口外 | `Outside March 12–21: standard manager approval applies.` |
   | Annual/Personal 重叠 + Shop Floor | `Restricted: both Production Manager and HR must approve.` |
   | Annual/Personal 重叠 + HQ + 明确 Yes | `Restricted: Director approval is required.` |
   | Annual/Personal 重叠 + HQ + 明确 No | `Standard manager approval; no extra Launch Ramp approver.` |

   HQ 答案为空时停止且不返回结果；不要视为 `No`。

8. 设置 `Topic.NoticeResult`：

   | Condition | Result |
   |---|---|
   | Sick 或 Bereavement | `Exempt: no advance notice is required by this rule.` |
   | 1–2 天且 `WorkingNoticeDays < 3` | `Insufficient notice: 1–2 leave days need at least 3 Monday–Friday working days.` |
   | 3 天以上且 `CalendarNoticeDays < 14` | `Insufficient notice: 3+ consecutive days need at least 14 calendar days.` |
   | 其他 | `The stated notice meets the rule.` |

## 练习 6 - 显示并测试结果卡片

1. 在两个结果后添加 Adaptive Card，版本 1.5，并使用真实 Variable picker 标记：

   ```powerfx
   {
       type: "AdaptiveCard",
       version: "1.5",
       body: [
           { type: "TextBlock", size: "Medium", weight: "Bolder", text: "EV Plant Leave pre-check" },
           {
               type: "FactSet",
               facts: [
                   { title: "Role", value: Text(Global.Role) },
                   { title: "PlantCode", value: Coalesce(Global.PlantCode, "N/A") },
                   { title: "PlantStationCode", value: Coalesce(Global.PlantStationCode, "N/A") },
                   { title: "Leave type", value: Text(Topic.LeaveType) },
                   { title: "Shift-start dates", value:
                       Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
                       Text(Topic.EndDate, "yyyy-mm-dd") },
                   { title: "Submission", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
               ]
           },
           { type: "TextBlock", wrap: true, text: Topic.RestrictionResult },
           { type: "TextBlock", wrap: true, text: Topic.NoticeResult },
           { type: "TextBlock", wrap: true, weight: "Bolder",
             text: "Source: Employee Leave and Benefits Guide §§2, 4–6. Pre-check only; not approval." }
       ]
   }
   ```

2. 保存；在智能体 Instructions 中用真实 `/` 引用替换纯文本 Topic 名称。
3. 使用 2027 年固定日期测试：

   | 用例 | 输入 | 预期 |
   |---|---|---|
   | Ramp 期间的 Shop Floor | `TW-A3-BAT-01`、Annual、Day、3/19–20、3/12 提交 | 2 天；Production Manager + HR；通知充足。 |
   | HQ 支持 Ramp | HQ、Personal、3/19–21、3/5 提交、Yes | 3 天；Director。 |
   | HQ 不支持 Ramp | 同上、No | Standard manager。 |
   | HQ 答案为空 | 同上，但没有有效 Yes/No | 停止；不显示卡片。 |
   | 通知不足 | `TW-A2-FINAL-01`、Annual、3/19–20、3/17 提交 | 应用限制；仅 2 个工作日。 |
   | Night shift 边界 | `TW-A3-BAT-01`、Annual、3 月 21 日 Night、3/12 提交 | 3/21 的开始日位于窗口内。 |
   | 无效工位 | `TW-A3-FINAL-01` 或其他工厂前缀 | 重试／停止；不生成结果。 |
   | 日期倒置 | End 早于 Start | 计算前停止。 |

4. 在同一会话中运行两个日期不同的有效请求。确认 `Global.Role` / Plant Context 可复用，但每个请求字段和结果都来自重新创建的 `Topic.*` 值。

## 练习 7 - 可选：比较明确确认后的 Outlook 发送

1. 添加 **Office 365 Outlook** > **Send an email (V2)**，设为 **Only when referenced by topics or agents**。`To` 固定为讲师核实的邮箱，不让模型填写。
2. 在卡片下方，每次运行都将以下内容保存为独立 Topic 变量：

   ```powerfx
   "[Leave pre-check] " & Text(Topic.StartDate, "yyyy-mm-dd")
   ```

   保存到 `Topic.LeaveEmailSubject`；下面保存到 `Topic.LeaveEmailBody`：

   ```powerfx
   "Leave pre-check; no approval has been granted." & Char(10) &
   "Role: " & Text(Global.Role) & Char(10) &
   "Shift: " & Text(Topic.ShiftType) & Char(10) &
   "Dates: " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
       Text(Topic.EndDate, "yyyy-mm-dd") & Char(10) &
   Topic.RestrictionResult & Char(10) & Topic.NoticeResult
   ```

3. 显示固定邮箱，并以 Boolean 问题确认。仅在 **Yes** 分支使用 `Topic.LeaveEmailSubject` 与 `Topic.LeaveEmailBody` 绑定 Outlook；**No** 或空白不调用任何 Tool。
4. 分别在新会话测试 **No** 与 **Yes**。只有 Connector 结果加上已核查的邮箱才算确认送达。

## 继续下一实验

保留 `EV Launch Operations Agent`、两个 Topics、三个 Entities 和 HR 文件。本实验结束时不要删除任何项目；Lab 03 将在同一智能体中添加 1,500 行零件目录和运营文件。
