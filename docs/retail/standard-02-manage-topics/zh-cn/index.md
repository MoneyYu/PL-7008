---
layout: default
title: Standard 02 - Topics 与 HR Leave Pre-check（简体中文）
lang: zh-Hans
---

# Standard 02 - Topics 与 HR Leave Pre-check（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本 Lab

继续使用 Standard 01 的同一个 agent：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

不要另建 HR agent。先把保留的 agent 切换为 Microsoft authentication 并发布，再添加获准的 `Employee-Leave-and-Benefits-Guide.pdf`。

随后加入：

- 只接受 50 个有效门店 S101-S150 的 `StoreCode` entity
- `LeaveType` closed-list entity
- 共享 `Global.Role` 和 `Global.StoreCode` 的 **Employee Context**
- 含日期规则的 **Leave pre-check**
- **Adaptive Card** 结果
- 使用 Topic variables 的可选 Outlook 邮件

- **路线：**Standard harness、Classic Experience，M02
- **官方 Lab：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **预计时间：**90-105 分钟
- **难度：**200

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | Standard 01 的 **Mega Sale Operations Agent**，schema 为 `megasaleops` |
| [ ] | 同一 environment 和 solution 的 Copilot Studio Classic Experience |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf) |
| [ ] | 仅执行可选邮件 Exercise 时需要 Outlook mailbox |

---

## Exercise 1 - 添加公司 knowledge 前先验证

### Task 1.1 - 切换保留的 agent

1. 打开 **Settings** > **Security** > **Authentication**。
2. 选择 **Authenticate with Microsoft**。
3. 选择 **Save**；如再次提示，也选择 **Save**。
4. 关闭 **Settings**。

### Task 1.2 - 上传 PDF 前先发布 security change

1. 选择 **Publish**，再确认 **Publish**。
2. 等待发布成功。
3. 确认匿名 Demo website 已不再是此 agent 的访问路径。

顺序不可颠倒。HR 文件是公司 knowledge；先前发布版本仍允许匿名访问时，不得添加此 PDF。

### Task 1.3 - 添加获准 HR guide

1. 打开 **Knowledge** > **+ Add knowledge**。
2. 选择 **Upload file**，上传 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 选择 **Add to agent**。
4. 等待 status 变为 **Ready**；索引期间可继续创建 topic 和 entity。

### Task 1.4 - 扩展 instructions

在 **Overview** > **Instructions** 追加：

```text
# HR Policy and Leave
- Answer leave and benefits questions only from Employee-Leave-and-Benefits-Guide.pdf.
- When citing authorized Retail files, ignore page header and footer banners and cite only the substantive body content.
- Use the /Leave pre-check topic when the user wants to check dates, eligibility, or readiness before submission.
- Do not claim to access a personal leave balance or to approve or submit a leave request.
- Direct the user to MyHR for submission and current balance.

# Source and Action Separation
- Knowledge answers questions; topics perform structured collection and deterministic checks.
- Never say an action succeeded until the relevant topic or tool has actually completed.
```

Topic 建好后，再以 `/` 插入真正的 topic reference。

### Task 1.5 - 测试带 citation 的政策回答

| Prompt | 预期结果 |
|---|---|
| `How many days of marriage leave do I get?` | 带薪婚假 **5 天**，需在登记后 3 个月内休完，并附 citation |
| `How much notice is required for 3 or more consecutive days of leave?` | 首日前至少 **2 周** |
| `Can store staff take annual leave between 28 November and 7 December?` | 通常不批准；例外需 Area Manager approval |
| `What is my current leave balance?` | 指向 MyHR，不编造余额 |

---

## Exercise 2 - 管理 system topics

1. 打开 **Topics** > **System**，把 **Escalate** 设置为 **Off**。
2. 打开 **Conversation Start**，消息改为：

   ```text
   Hi, I'm the Mega Sale Operations Agent. Ask me about approved retail policies, or say "I want to check my leave" to run a pre-check before you submit in MyHR.
   ```

3. 保存并用新 session 确认 greeting。

---

## Exercise 3 - 创建精确 entities

### Task 3.1 - StoreCode regex

1. 打开 **Settings** > **Entities** > **Add an entity** > **Regular expression (regex)**。
2. Name：`StoreCode`。
3. Description：

   ```text
   A valid Tailwind Traders store code from S101 through S150.
   ```

4. Pattern：

   ```text
   ^S(10[1-9]|1[1-4][0-9]|150)$
   ```

| 输入 | 结果 |
|---|---|
| `S101`、`S125`、`S150` | 有效 |
| `S100`、`S151`、`S099` | 无效 |
| `s101`、`Store S101` | 无效 |

### Task 3.2 - LeaveType closed list

创建 closed-list entity `LeaveType`：

| List item | Synonyms |
|---|---|
| `Annual leave` | `vacation`, `PTO` |
| `Personal leave` | `personal day` |
| `Sick leave` | `sick day`, `medical leave` |
| `Marriage leave` | `wedding leave` |
| `Bereavement leave` | `funeral leave`, `compassionate leave` |
| `Other` | — |

开启 **Smart matching** 并保存。

---

## Exercise 4 - 创建 Employee Context

### Task 4.1 - 创建 redirect-only topic

1. 添加 blank topic，Name 设置为 `Employee Context`。
2. 在 **Details** 将 trigger behavior 设置为 **It's redirected to**。
3. 问题 1：
   - Message：`What's your role?`
   - Identify：**Multiple choice options**
   - Choices：`Store staff`、`Head office`
   - Save：`Role`
4. 在 `Role = Store staff` branch 询问：

   ```text
   What's your store code? (S101-S150)
   ```

5. Identify 选择 **StoreCode**，Save 为 `StoreCode`。

### Task 4.2 - 配置重试和缺失值

1. 两个 Question 都允许 **Skip behavior**。
2. StoreCode 问题设置 **Repeat up to 2 times**，retry 消息：

   ```text
   Enter one valid store code from S101 through S150, for example S101 or S150.
   ```

3. **Action if no entity found** 设置为 **Set variable to empty (no value)**。
4. 若 Role 或有效 StoreCode 最终仍 blank，显示受控消息并 **End all topics**。

### Task 4.3 - 只共享 employee context

在 **Variables** 将 `Role` 和 `StoreCode` 移到 **Global**：

| Variables | Scope |
|---|---|
| `Global.Role`, `Global.StoreCode` | 当前 conversation |
| LeaveType、dates、results、email variables | 单次 pre-check 的 Topic |

Standard 04 的事件 topic 将独立使用 `Topic.StoreCode`。

---

## Exercise 5 - 创建 Leave pre-check

### Task 5.1 - 创建 topic

1. 添加 blank topic，Name 设置为 `Leave pre-check`。
2. Model description：

   ```text
   Use when the user wants to check leave dates, eligibility, or request readiness before submitting in MyHR.
   ```

3. Trigger 保持 **The agent chooses**。
4. 添加消息：

   ```text
   Let's run a leave pre-check before you submit in MyHR.
   ```

5. 添加 **Go to another topic** > **Employee Context**。

### Task 5.2 - 收集 request

| Message | Identify | Save as |
|---|---|---|
| `What type of leave?` | `LeaveType` | `Topic.LeaveType` |
| `What's the first day of your leave?` | **Date and time** | `Topic.StartDate` |
| `What's the last day of your leave?` | **Date and time** | `Topic.EndDate` |

### Task 5.3 - 添加 calculations

依次添加 **Set a variable value**：

```powerfx
Date(Year(Topic.StartDate), 11, 28)
```

保存为 `Topic.RestrictionStart`。

```powerfx
Date(Year(Topic.StartDate), 12, 7)
```

保存为 `Topic.RestrictionEnd`。

```powerfx
DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
```

保存为 `Topic.LeaveDays`。

```powerfx
DateDiff(Today(), Topic.StartDate, TimeUnit.Days)
```

保存为 `Topic.NoticeDays`。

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

保存为 `Topic.WorkingNoticeDays`。

```powerfx
Topic.StartDate <= Topic.RestrictionEnd &&
Topic.EndDate >= Topic.RestrictionStart
```

保存为 `Topic.InRestriction`。

### Task 5.4 - 日期与政策规则

若 `Topic.LeaveDays < 1`，显示：

```text
The last day is earlier than the first day. Please restart and check the dates.
```

然后 **End current topic**。

设置 `Topic.RestrictionResult`：

| Branch | Condition | Result |
|---|---|---|
| 1 | Sick leave 或 Bereavement leave | `OK: Sick and bereavement leave are not limited by the Mega Sale restriction.` |
| 2 | `InRestriction = true`、Store staff，且 Leave type 是 Annual leave **或** Personal leave | `Warning: Your leave dates are within 28 Nov-7 Dec. Store staff need Area Manager approval for annual or personal leave.` |
| 3 | `InRestriction = true`、Store staff，且 Leave type 既非 Annual leave 也非 Personal leave | `OK: Your leave dates are within 28 Nov-7 Dec, but this leave type does not require the store Area Manager approval.` |
| 4 | `InRestriction = true` 且 Head office | `Warning: Your leave dates are within 28 Nov-7 Dec. Head office needs department head approval.` |
| Default | 其他 | `OK: Your leave dates are outside the Mega Sale restriction period.` |

设置 `Topic.NoticeResult`：

| Branch | Condition | Result |
|---|---|---|
| 1 | Sick leave 或 Bereavement leave | `OK: Sick and bereavement leave don't need advance notice.` |
| 2 | 1-2 天且 `WorkingNoticeDays < 3` | `Warning: Leave of 1-2 days needs at least 3 Monday-Friday working days notice.` |
| 3 | 3 天及以上且 `NoticeDays < 14` | `Warning: Leave of 3 or more days needs at least 2 weeks notice.` |
| Default | 其他 | `OK: Notice period meets policy.` |

---

## Exercise 6 - 显示 Adaptive Card

在 **Leave pre-check** 末尾添加 Adaptive Card，切换到 **Formula**：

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
        { type: "TextBlock", wrap: true, text: Topic.RestrictionResult },
        { type: "TextBlock", wrap: true, text: Topic.NoticeResult },
        {
            type: "TextBlock",
            wrap: true,
            weight: "Bolder",
            text: "Next step: submit your leave request in MyHR."
        }
    ]
}
```

---

## Exercise 7 - 路由并测试

1. 在 **Instructions** 输入 `/`，选择真实的 **Leave pre-check** topic reference。
2. 开启 **Track between topics**。
3. 每个 case 使用：

   ```text
   I want to check my leave
   ```

| Case | Answers | 预期 |
|---|---|---|
| Store staff，restriction period | Store staff、`S101`、Annual leave、明年 12/2-12/4 | Area Manager approval warning |
| Head office，restriction period | Head office、相同日期 | department-head warning、`N/A (head office)` |
| Sick leave，restriction period | Store staff、`S150`、Sick leave | 两个结果均为 `OK` |
| 下界无效 | Store staff、每次输入 `S100` | retry 后受控结束 |
| 上界有效 | Store staff、`S150` | 完成 pre-check |
| 日期顺序错误 | 12/4 到 12/2 | date-order message |
| 同一 conversation 重跑 | 第一次完成后再次运行 | 跳过 Role 和 StoreCode |

开启新 session，确认 Employee Context 再次提问。

---

## Exercise 8（可选）- 直接 Outlook connector

1. 添加 **Office 365 Outlook** > **Send an email (V2)**。
2. 设置为 **Only when referenced by topics or agents**。
3. 在 Leave pre-check 添加 Boolean question：

   ```text
   Would you like me to send this pre-check summary to your mailbox?
   ```

4. 保存为 `Topic.SendLeaveEmail`；仅在 Yes branch 创建：

```powerfx
"[Leave pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " & Text(Global.Role)
```

保存为 `Topic.LeaveEmailSubject`。

```powerfx
"<p>Leave pre-check completed.</p>" &
"<p><b>Role:</b> " & Text(Global.Role) & "<br>" &
"<b>Store:</b> " & If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) & "<br>" &
"<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
"<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
"<b>Restriction:</b> " & Topic.RestrictionResult & "<br>" &
"<b>Notice:</b> " & Topic.NoticeResult & "</p>"
```

保存为 `Topic.LeaveEmailBody`。

5. To 使用 `System.User.Email`，Subject/Body 使用上述 Topic values。
6. connector 成功后才显示：

   ```text
   The pre-check summary email was sent to your mailbox.
   ```

No branch 显示 `No email was sent. Your result remains in the chat.`。

---

## 验证并保留

| 检查项 | Done |
|---|---|
| 未创建替代 agent，仍是 `megasaleops` | [ ] |
| 添加 HR PDF 前已发布 **Authenticate with Microsoft** | [ ] |
| HR 回答带 guide citation | [ ] |
| `StoreCode` 使用 `^S(10[1-9]\|1[1-4][0-9]\|150)$` | [ ] |
| `LeaveType` 是 closed list 并启用 Smart matching | [ ] |
| Employee Context 是 redirect-only，并共享两个 Global variables | [ ] |
| date rules 和 Adaptive Card 1.5 通过测试 | [ ] |
| 可选 Outlook 使用 `Topic.LeaveEmail*` 并如实报告结果 | [ ] |
| 保留 agent、topics、entities 和 HR knowledge | [ ] |

在 [Standard 03](../../standard-03-manage-knowledge/zh-cn/index.md) 继续添加 1,500 行 product catalog 和 Retail operating documents。
