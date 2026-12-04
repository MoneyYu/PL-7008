---
layout: default
title: Standard 02 - Ask HR EV Plant Leave Pre-check（简体中文）
lang: zh-Hans
---

# Standard 02 - Ask HR — EV Plant Leave Pre-check（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md) · [实验语言](../index.md)

## 关于本实验

为虚构的 **Tailwind Traders Automotive Manufacturing BU** 构建 **Ask HR — EV Plant Leave Pre-check**。智能体回答带来源引用的 HR 问题，转到收集员工信息的主题，计算提前通知天数并检查 Launch Ramp 期间的请假限制，然后在聊天中显示可重复验证的 Adaptive Card。你还可以选择测试经用户确认后发送的 Outlook 邮件，并与聊天中的结果比较。

- **轨道：**Standard harness，Copilot Studio 经典体验，模块 M02
- **官方实验：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **预计时间：**85–105 分钟，另有可选的 Outlook 练习

> [!IMPORTANT]
> 使用虚构角色和日期。不要输入真实姓名、身份编号、个人假期余额、请假历史、医疗详情或生产数据。预检不代表审核批准、正式提交、法律建议或工厂运营决策。实际请假申请应遵循正式的 HR 流程。

## 开始之前

- 使用 Microsoft Entra 工作或学校帐户、符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、经典体验中的 **Standard harness**，以及 **Lab Exercises** 解决方案或获准的等效方案。试用版支持 **Test**，不支持发布。
- 下载 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf)。确认可以使用文件知识、自定义实体、主题和 Adaptive Card。可选发送步骤需要核实过的培训邮箱和获准的 Outlook 连接。
- 每次更改配置后选择 **Save**，再开启新的 **Test** 会话验证更改。本实验使用 **Test**，不使用对外发布的频道。

## 培训政策

| 来源 | 规则 |
|---|---|
| 指南第 2 节 · 白班／夜班 | 按班次**开始**日期计算，跨夜班次也一样。3 月 21 日开始、3 月 22 日结束的 `Night` 班次按 3 月 21 日计算。 |
| 指南第 3 节 · 婚假 | 婚姻登记后 3 个月内可休 **5 天带薪婚假**。不要收集登记记录。 |
| 指南第 4 节 · 提前通知 | **请假 1–2 天：**至少提前 **3 个周一至周五的工作日**。**连续请假 3 天或以上：**至少提前 **14 个自然日**。病假和丧假不受这些提前通知规则限制。 |
| 指南第 5 节 · Launch Ramp 请假限制 | **3 月 12–21 日（含首尾两天）**，涵盖 3 月 12–14 日的试制线冻结与换线期，以及 3 月 15–21 日的 Model Launch Ramp Week。仅对计划申请的**年假或事假**进行额外检查。 |
| 指南第 5 节 · Shop Floor | 若计划申请的年假或事假与限制期重叠，须由 **Production Manager 和 HR 双方**审核批准。 |
| 指南第 5 节 · HQ / Vehicle Engineering | 若计划申请的年假或事假与限制期重叠，且员工参与支持 Launch Ramp，须经 **Director** 审批。只有明确回答 `No` 才走**常规经理审批**。无有效回答则停止，不得推定为 `No`。 |
| 指南第 5 节 · 限制期外 | 在限制期外，计划申请的年假或事假遵循**常规经理审批**。 |
| 指南第 6 节 · 边界 | 预检不批准任何申请。 |

## 练习 1 - 创建智能体并测试带引用的回答

1. 在经典体验的 [Copilot Studio](https://copilotstudio.microsoft.com/) 中，选择 **Agents** > **+ Create blank agent**。将名称设为 `Ask HR — EV Plant Leave Pre-check`，架构设为 `askhrevplant`，主要语言设为 **English (United States)**，并选择获准的培训解决方案。选择 **Create**。
2. 在 **Overview** 中将说明设为 `Explains fictional EV plant leave policy and pre-checks leave dates, notices, and approval paths.`，然后保存。在 **Instructions** 中输入：

   ```text
   You are Ask HR — EV Plant Leave Pre-check for Tailwind Traders Automotive Manufacturing.
   Use Employee-Leave-and-Benefits-Guide.pdf for policy answers; cite the section and document.
   For an actual training pre-check, use EV Plant Leave pre-check. Ask only for missing context.
   Do not guess role, shift start, dates, PlantCode, PlantStationCode, or Launch Ramp support.
   Do not collect personal balances or details, approve or submit leave, or promise a human transfer.
   If a policy answer is not supported, say so and refer the user to the approved HR process.
   ```

3. 选择 **Save**。打开 **Knowledge** > **+ Add knowledge**，上传 HR 指南，选择 **Add to agent** 并等待状态变为 **Ready**。在 **Settings** 中启用生成式业务流程协调，将 **Allow ungrounded responses** 和 **Use information from the Web** 都设为 **Off**。选择 **Save**。
4. 分别在新的 **Test** 会话中询问 `How many paid marriage-leave days does the training policy give?`、`What notice is required for 3 consecutive leave days?` 和 `A Night shift starts March 21 and ends March 22. Which date applies?`。预期分别得到 **5 天带薪婚假**（第 3 节）、**14 个自然日**（第 4 节）和 **3 月 21 日**（第 2 节）。打开引用，核实链接确实指向已上传的 PDF。询问假期余额时，不得返回个人余额数字。
5. 本实验不提供转接人工服务，因此在 **Topics** > **System** 中将 **Escalate** 设为 **Off**。打开 **Conversation Start**，将其中的 **Message** 替换为 `Ask about leave policy or say “I want to pre-check my EV plant leave.”`，然后选择 **Save**。在新会话中检查问候语。

## 练习 2 - 创建实体和可复用的员工信息

1. 在 **Settings** > **Entities** > **Add an entity** 中创建以下两个 **Regular expression (regex)** 实体。使用完整的大写标识符；不要根据无效值推断工厂。

   | 实体 | 模式 | 示例 |
   |---|---|---|
   | `PlantCode` | `^(TW-A[1-3]\|TH-A4)$` | `TW-A3` |
   | `PlantStationCode` | `^(TW-A[1-3]\|TH-A4)-[A-Z]+-[0-9]{2}$` | `TW-A3-BAT-01`、`TW-A2-FINAL-01` |

   输入模式时，不要输入 Markdown 在竖线前使用的转义符：

   ```regex
   ^(TW-A[1-3]|TH-A4)$
   ^(TW-A[1-3]|TH-A4)-[A-Z]+-[0-9]{2}$
   ```

   再创建一个名为 `LeaveType` 的 **Closed list** 实体，仅包含 `Annual leave`、`Personal leave`、`Marriage leave`、`Sick leave` 和 `Bereavement leave`。保存每个实体。
2. 选择 **Topics** > **+ Add a topic** > **Add from description with Copilot**，将主题命名为 `Employee Plant Context`，并输入以下要求：

   ```text
   Ask the employee to choose Shop Floor or HQ / Vehicle Engineering. If Shop Floor,
   ask for an approved PlantCode and a combined PlantStationCode. Reuse confirmed
   role and station values in the same conversation. Do not transfer or approve.
   ```

3. 按下表编辑生成的主题，移除多余节点。通过 **Variables** > 变量属性，将三个答案设为 **Global (any topic can access)**。在 **Question** 属性中设置已有值时可跳过提问。遇到不匹配的回答时最多重试两次，然后选择 **Set variable to empty (no value)**。

   | 顺序 | 节点 | 配置 |
   |---|---|---|
   | 1 | Question | `Are you Shop Floor or HQ / Vehicle Engineering?` · Multiple choice · `Global.Role` |
   | 2 | Condition | `IsBlank(Global.Role)` → 说明必须提供角色，然后选择 **End all topics**。 |
   | 3 | Condition | 使用选项选取器判断 `Role = Shop Floor`。HQ / Vehicle Engineering 走另一条分支，不询问工位。 |
   | 4 | Shop Floor 提问 | 先问 `What is your PlantCode?`（`TW-A1`、`TW-A2`、`TW-A3`、`TH-A4`），再问 `What is your PlantStationCode?`（例如 `TW-A3-BAT-01`）。使用对应实体，并分别保存为 `Global.PlantCode` 和 `Global.PlantStationCode`。 |
   | 5 | Shop Floor 条件 | 如果任一值为空，或工位代码不是以所选工厂代码和 `-` 开头，说明不匹配或缺少信息，然后选择 **End all topics**。 |

   对 Shop Floor 条件使用以下公式：

   ```powerfx
   IsBlank(Global.PlantCode) || IsBlank(Global.PlantStationCode) ||
   Not(StartsWith(Global.PlantStationCode, Global.PlantCode & "-"))
   ```

   正常结束时返回调用方；信息有效时不要使用 **End all topics**。保存设置。`Global.` 变量值只在当前会话中有效。切换角色或工厂时请开启新会话。

## 练习 3 - 构建 EV Plant Leave pre-check 主题

1. 选择 **Topics** > **+ Add a topic** > **From blank**，将主题命名为 `EV Plant Leave pre-check`。将触发器设为 **The agent chooses**，并填写说明，例如 `Use for training requests to pre-check leave dates, approval paths or notice before submitting a request.`。
2. 添加消息 `I will check dates, notice, and the approval path. I cannot approve or submit your request.`，再添加 **Topic management** > **Go to another topic** > `Employee Plant Context`。
3. 从该主题返回后，添加下列问题，并按指定类型识别答案。将答案保留在 **Topic** 作用域，每次运行都重新提问。问题未回答时，说明哪个字段是必填项，再选择 **End current topic**，不要将空日期或空选项传入公式。

   | 问题 | Identify | Topic 变量 |
   |---|---|---|
   | `Which type of leave?` | `LeaveType` 实体 | `Topic.LeaveType` |
   | `Which shift does the first leave date refer to?` | Multiple choice：`Day`、`Night` | `Topic.ShiftType` |
   | `What is your first leave date, using the shift-start date?` | Date | `Topic.StartDate` |
   | `What is your last leave date, using the shift-start date?` | Date | `Topic.EndDate` |
   | `What date will you submit the request?` | Date | `Topic.SubmissionDate` |

   选中 `Night` 后，提醒用户输入班次开始日期，而不是次日早晨的日期。选择 **Save**。如果 `Topic.EndDate < Topic.StartDate`，显示 `The end date precedes the start date. Restart with corrected dates.`，并在计算之前选择 **End current topic**。

### 计算请假天数、提前通知天数和限制期重叠

按表中顺序添加 **Set a variable value** 节点。用 **Formula** 设置值，并将结果变量保留在 **Topic** 作用域。比较选项时，使用英文智能体中可选的选项或其显示文本。

| 变量 | 公式 |
|---|---|
| `Topic.LeaveDays` | `DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1` |
| `Topic.CalendarNoticeDays` | `DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)` |
| `Topic.RestrictionStart` | `Date(Year(Topic.StartDate) + If(Topic.StartDate > Date(Year(Topic.StartDate), 3, 21), 1, 0), 3, 12)` |
| `Topic.RestrictionEnd` | `Date(Year(Topic.RestrictionStart), 3, 21)` |
| `Topic.InRestriction` | `Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart` |

`RestrictionStart` 选取当年或下一年的 3 月限制期，避免跨年的请假申请漏掉相关日期。请假天数包含开始和结束日期。本实验仅计算周一至周五：从提交日期（含当天）计到首个请假班次开始日期（不含当天），不要自行推断节假日日历。

创建 `Topic.WorkingNoticeDays`：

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

只有请假 1–2 天的通知分支使用此值。`Min` 防止超出 `Sequence` 的平台上限，同时不影响是否达到 3 个工作日的判断；较长的请假申请使用完整的自然日差。保存后，在 **Test** 中测试开始与结束同一天的有效申请，以及结束日期早于开始日期的申请。

### 设置限制和提前通知结果

按顺序使用 **Condition** 分支和 **Set a variable value**，将 `Topic.RestrictionResult` 设置为对应文本。用 **Or** 连接年假和事假两个选项；只有 `Topic.InRestriction` 为真时才适用特别审批人。

| 条件 | 结果或操作 |
|---|---|
| `Sick leave` 或 `Bereavement leave` | `Exempt: the Launch Ramp restriction does not apply; use the normal reporting process.` |
| 其他非年假、非事假的类型（此处为 `Marriage leave`） | `The March restriction is for annual and personal leave only; use the normal HR process.` |
| 年假或事假，且 `InRestriction = false` | `Outside March 12–21: standard manager approval applies.` |
| 年假或事假，与限制期重叠，且为 `Shop Floor` | `Restricted: both Production Manager and HR must approve.` |
| 年假或事假，与限制期重叠，且为 `HQ / Vehicle Engineering` | 询问 `Do you support Model Launch Ramp Week?`，选项为 `Yes` 和 `No`。将答案保存在 `Global.SupportsLaunch` 中；如果已有有效答案，可跳过提问。不匹配时重试两次，仍不匹配则置空。按下列三种情况处理。 |

在 HQ / Vehicle Engineering 与限制期重叠的分支中：

1. 添加使用 `IsBlank(Global.SupportsLaunch)` 的 **Condition**。如果为真，发送 `I need an explicit Yes or No about Launch Ramp support. The pre-check cannot determine the approver.`，然后选择 **End current topic**。此分支不得显示卡片或调用 Outlook。
2. 仅在明确选中 `Yes` 时，将 `Topic.RestrictionResult` 设为 `Restricted: Director approval is required.`。
3. 仅在明确选中 `No` 时，将 `Topic.RestrictionResult` 设为 `Standard manager approval; no extra Launch Ramp approver.`。如果两个选项都未识别到，结束且不返回结果，不得当作 `No`。

然后设置 `Topic.NoticeResult`：

| 条件 | 结果 |
|---|---|
| `Sick leave` 或 `Bereavement leave` | `Exempt: no advance notice is required by this training rule.` |
| `LeaveDays` 为 1–2，且 `WorkingNoticeDays < 3` | `Insufficient notice: 1–2 leave days need at least 3 Monday–Friday working days.` |
| `LeaveDays >= 3`，且 `CalendarNoticeDays < 14` | `Insufficient notice: 3+ consecutive days need at least 14 calendar days.` |
| 其他情况 | `The stated notice meets the training rule.` |

选择 **Save**。满足提前通知要求或识别到审批人，都不意味着申请已获任何人批准。

## 练习 4 - 显示版本为 1.5 的 Adaptive Card

1. 在两个结果之后插入 **Send a message** > **Add** > **Adaptive card**。也可以用 **Edit with Copilot** 起草结果卡片后再替换。打开卡片的 **Formula** 编辑器并输入：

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
                   { title: "Plant", value: Coalesce(Global.PlantCode, "N/A") },
                   { title: "PlantStationCode", value: Coalesce(Global.PlantStationCode, "N/A") },
                   { title: "Leave type", value: Text(Topic.LeaveType) },
                   { title: "Shift", value: Text(Topic.ShiftType) },
                   {
                       title: "Shift-start dates",
                       value: Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
                              Text(Topic.EndDate, "yyyy-mm-dd") & " (" & Text(Topic.LeaveDays) & " days)"
                   },
                   { title: "Submission date", value: Text(Topic.SubmissionDate, "yyyy-mm-dd") }
               ]
           },
           { type: "TextBlock", wrap: true, text: Topic.RestrictionResult },
           { type: "TextBlock", wrap: true, text: Topic.NoticeResult },
           {
               type: "TextBlock",
               weight: "Bolder",
               wrap: true,
               text: "Source: Employee Leave and Benefits Guide §§2, 4–6. Pre-check only; not approval."
           }
       ]
   }
   ```

2. 选择 **Save**。在智能体指令中，用 `/` 选取器插入实际主题引用，替换纯文本主题名 `EV Plant Leave pre-check`。保存后，开启新的测试会话，并启用 **Track between topics**。确认先跳转到 `Employee Plant Context`，再返回请假预检。

## 练习 5 - 测试可重复的用例

每行都开启新的 **Test** 会话，并以 `I want to pre-check my EV plant leave.` 开始。使用 **2027 年**的固定日期；所有有效用例均仅用于培训。

| 用例 | 输入 | 预期结果 |
|---|---|---|
| Shop Floor，爬坡期内 | `TW-A3`、`TW-A3-BAT-01`、`Annual leave`、`Day`、3 月 19–20 日、3 月 12 日提交 | **2 天**；须经 Production Manager 和 HR 双方审批；提前通知充足。 |
| HQ 支持爬坡 | `HQ / Vehicle Engineering`、`Personal leave`、`Day`、3 月 19–21 日、3 月 5 日提交，回答 `Yes` | **3 天**，提前 **14 个自然日**；须经 Director 审批。 |
| HQ 不支持爬坡 | 同上，回答 `No` | 只走常规经理审批。 |
| 是否支持爬坡未知 | 同上，重试后仍无有效的 `Yes` 或 `No` | 因答案为空而停止；无卡片、无审批人、无邮件。 |
| 提前通知不足 | `Shop Floor`、`TW-A2`、`TW-A2-FINAL-01`、`Annual leave`、`Day`、3 月 19–20 日、3 月 17 日提交 | 限制不变；仅提前 **2 个工作日**，因此提示通知不足。 |
| 夜班日期边界 | `Shop Floor`、`TW-A3`、`TW-A3-BAT-01`、`Annual leave`、`Night`、仅请 3 月 21 日开始的班次，3 月 12 日提交 | 即使班次到 3 月 22 日才结束，仍属于限制期。将开始和结束日期都改为 3 月 22 日后再试，应走常规经理审批。 |
| 病假或丧假 | `Shop Floor`、有效代码、`Sick leave` 或 `Bereavement leave`、`Day`、3 月 19 日请假且当天提交 | 不受限制期和提前通知规则约束；不授予任何批准。 |
| 无效输入 | 工位代码前缀与工厂不一致、反复输入无效工厂代码，或结束日期早于开始日期 | 重试后停止或明确说明不匹配之处；不返回预检结果。 |

在一个有效会话中，用相同角色和工厂重新运行主题，确认会复用员工信息，但会重新收集本次申请的输入。单独验证婚假问答仍返回 **5 天带薪婚假**且引用第 3 节。

## 练习 6 - 可选：确认后通过 Outlook 发送结果邮件

1. 核实一个确切的培训邮件地址和连接。在 **Tools** 中添加 **Office 365 Outlook** > **Send an email (V2)**，将 **When this tool may be used** 设为 **Only when referenced by topics or agents**。不要让 AI 填写 `To`。
2. 在卡片下方，每次运行都设置 `Global.EmailSubject` 和 `Global.EmailBody`：

   ```powerfx
   "[Training] EV plant leave pre-check — " & Text(Topic.StartDate, "yyyy-mm-dd")
   ```

   ```powerfx
   "Fictional training pre-check. Not approval." & Char(10) &
   "Role: " & Text(Global.Role) & Char(10) &
   "Shift: " & Text(Topic.ShiftType) & Char(10) &
   "Dates: " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
       Text(Topic.EndDate, "yyyy-mm-dd") & Char(10) &
   Topic.RestrictionResult & Char(10) & Topic.NoticeResult
   ```

3. 显示确切的培训邮箱并提出布尔确认问题。仅在 **Yes** 分支中添加工具，使用 **Custom value** 将 `To` 设为固定的获准邮箱、`Subject` 设为 `Global.EmailSubject`、`Body` 设为 `Global.EmailBody`。如果回答 **No** 或为空，则发送 `No email was sent.`，并保留卡片。
4. 保存后，分别开启新会话测试 **No** 和 **Yes**。在获准邮箱中核实邮件送达。连接器受阻或失败时不得声称邮件已送达。

## 预期成果、备用方案与清理

- 在新的测试会话中验证带引用的回答、实体验证、主题跳转、**Topic** 与 **Global** 作用域、日期计算及正确的审批路径。对于未表明是否支持爬坡和日期顺序无效的情况，流程都应安全停止。
- 版本 1.5 的卡片显示日期和两项结果，但不批准或提交请假申请。如果无法呈现卡片，使用普通的 **Send a message** 节点显示相同值，并将卡片渲染标记为 **not run**。
- 如果无法通过 Copilot 生成主题，手动创建所列节点。如果文件知识受阻，将带引用的问答标为 **not run**，不要捏造引用。如果 Outlook 受阻，以卡片结束会话，提醒用户遵循正式 HR 流程，并将邮件标为 **not run**。
- 保留不含个人数据的验证证据，然后仅移除经核实由你创建的实验智能体、连接器引用和测试邮件。不要移除共享邮箱、解决方案或连接。
