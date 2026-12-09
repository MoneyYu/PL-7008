---
layout: default
title: Standard 02 - Topics 與 HR Leave Pre-check（繁體中文）
lang: zh-Hant
---

# Standard 02 - Topics 與 HR Leave Pre-check（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

繼續使用 Standard 01 的同一個 Agent：

```text
Name: Mega Sale Operations Agent
Schema name: megasaleops
```

不要另外建立 HR Agent。先把保留的 Agent 改成 Microsoft authentication 並發佈，再加入授權的 `Employee-Leave-and-Benefits-Guide.pdf`。

接著加入：

- 只接受 50 個有效門市 S101-S150 的 `StoreCode` entity
- `LeaveType` closed-list entity
- 共用 `Global.Role` 與 `Global.StoreCode` 的 **Employee Context**
- 含日期規則的 **Leave pre-check**
- **Adaptive Card** 結果
- 使用 Topic variables 的選用 Outlook 郵件

- **軌道：**Standard harness、Classic Experience，M02
- **官方 Lab：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **預估時間：**90-105 分鐘
- **難度：**200

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | Standard 01 的 **Mega Sale Operations Agent**，schema 為 `megasaleops` |
| [ ] | 同一 environment 與 solution 的 Copilot Studio Classic Experience |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) |
| [ ] | 只有執行選用郵件 Exercise 才需要 Outlook mailbox |

---

## Exercise 1 - 加入公司 knowledge 前先驗證

### Task 1.1 - 切換保留的 Agent

1. 開啟 **Settings** > **Security** > **Authentication**。
2. 選取 **Authenticate with Microsoft**。
3. 選取 **Save**；若再次提示，也選取 **Save**。
4. 關閉 **Settings**。

### Task 1.2 - 在上傳 PDF 前先發佈 security change

1. 選取 **Publish**，再確認 **Publish**。
2. 等待發佈成功。
3. 確認匿名 Demo website 已不再是此 Agent 的存取路徑。

順序不可顛倒。HR 文件是公司 knowledge；先前公開版本仍可匿名存取時，不得加入此 PDF。

### Task 1.3 - 加入授權 HR guide

1. 開啟 **Knowledge** > **+ Add knowledge**。
2. 選取 **Upload file**，上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 選取 **Add to agent**。
4. 等待 status 變為 **Ready**；索引期間可先執行後續 topic 與 entity 步驟。

### Task 1.4 - 擴充 instructions

在 **Overview** > **Instructions** 附加：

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

在 topic 建立後，再以 `/` 插入真正的 topic reference。

### Task 1.5 - 測試有 citation 的政策回答

| Prompt | 預期結果 |
|---|---|
| `How many days of marriage leave do I get?` | 有薪婚假 **5 天**，需在登記後 3 個月內請畢，並附 citation |
| `How much notice is required for 3 or more consecutive days of leave?` | 首日前至少 **2 週** |
| `Can store staff take annual leave between 28 November and 7 December?` | 通常不核准；例外需 Area Manager approval |
| `What is my current leave balance?` | 指向 MyHR，不自行編造餘額 |

---

## Exercise 2 - 管理 system topics

1. 開啟 **Topics** > **System**，把 **Escalate** 設為 **Off**。
2. 開啟 **Conversation Start**，訊息改成：

   ```text
   Hi, I'm the Mega Sale Operations Agent. Ask me about approved retail policies, or say "I want to check my leave" to run a pre-check before you submit in MyHR.
   ```

3. 儲存並以新 session 確認 greeting。

---

## Exercise 3 - 建立精確 entities

### Task 3.1 - StoreCode regex

1. 開啟 **Settings** > **Entities** > **Add an entity** > **Regular expression (regex)**。
2. Name：`StoreCode`。
3. Description：

   ```text
   A valid Tailwind Traders store code from S101 through S150.
   ```

4. Pattern：

   ```text
   ^S(10[1-9]|1[1-4][0-9]|150)$
   ```

| 輸入 | 結果 |
|---|---|
| `S101`、`S125`、`S150` | 有效 |
| `S100`、`S151`、`S099` | 無效 |
| `s101`、`Store S101` | 無效 |

### Task 3.2 - LeaveType closed list

建立 closed-list entity `LeaveType`：

| List item | Synonyms |
|---|---|
| `Annual leave` | `vacation`, `PTO` |
| `Personal leave` | `personal day` |
| `Sick leave` | `sick day`, `medical leave` |
| `Marriage leave` | `wedding leave` |
| `Bereavement leave` | `funeral leave`, `compassionate leave` |
| `Other` | — |

開啟 **Smart matching** 並儲存。

---

## Exercise 4 - 建立 Employee Context

### Task 4.1 - 建立 redirect-only topic

1. 新增 blank topic，Name 設為 `Employee Context`。
2. 在 **Details** 將 trigger behavior 設為 **It's redirected to**。
3. 問題 1：
   - Message：`What's your role?`
   - Identify：**Multiple choice options**
   - Choices：`Store staff`、`Head office`
   - Save：`Role`
4. 在 `Role = Store staff` branch 問：

   ```text
   What's your store code? (S101-S150)
   ```

5. Identify 選 **StoreCode**，Save 為 `StoreCode`。

### Task 4.2 - 設定重試與缺值處理

1. 兩個 Question 都允許 **Skip behavior**。
2. StoreCode 問題設 **Repeat up to 2 times**，retry 訊息：

   ```text
   Enter one valid store code from S101 through S150, for example S101 or S150.
   ```

3. **Action if no entity found** 設為 **Set variable to empty (no value)**。
4. 若 Role 或有效 StoreCode 最後仍 blank，顯示受控訊息並 **End all topics**。

### Task 4.3 - 只共用 employee context

在 **Variables** 將 `Role` 與 `StoreCode` 移到 **Global**：

| Variables | Scope |
|---|---|
| `Global.Role`, `Global.StoreCode` | 本 conversation |
| LeaveType、dates、results、email variables | 單次 pre-check 的 Topic |

Standard 04 的事件 topic 會獨立使用 `Topic.StoreCode`，不重用這組 Global 值。

---

## Exercise 5 - 建立 Leave pre-check

### Task 5.1 - 建立 topic

1. 新增 blank topic，Name 設為 `Leave pre-check`。
2. Model description：

   ```text
   Use when the user wants to check leave dates, eligibility, or request readiness before submitting in MyHR.
   ```

3. Trigger 保持 **The agent chooses**。
4. 加入訊息：

   ```text
   Let's run a leave pre-check before you submit in MyHR.
   ```

5. 加入 **Go to another topic** > **Employee Context**。

### Task 5.2 - 收集 request

| Message | Identify | Save as |
|---|---|---|
| `What type of leave?` | `LeaveType` | `Topic.LeaveType` |
| `What's the first day of your leave?` | **Date and time** | `Topic.StartDate` |
| `What's the last day of your leave?` | **Date and time** | `Topic.EndDate` |

### Task 5.3 - 加入 calculations

依序加入 **Set a variable value**：

```powerfx
Date(Year(Topic.StartDate), 11, 28)
```

存為 `Topic.RestrictionStart`。

```powerfx
Date(Year(Topic.StartDate), 12, 7)
```

存為 `Topic.RestrictionEnd`。

```powerfx
DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
```

存為 `Topic.LeaveDays`。

```powerfx
DateDiff(Today(), Topic.StartDate, TimeUnit.Days)
```

存為 `Topic.NoticeDays`。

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

存為 `Topic.WorkingNoticeDays`。

```powerfx
Topic.StartDate <= Topic.RestrictionEnd &&
Topic.EndDate >= Topic.RestrictionStart
```

存為 `Topic.InRestriction`。

### Task 5.4 - 日期與政策規則

若 `Topic.LeaveDays < 1`，顯示：

```text
The last day is earlier than the first day. Please restart and check the dates.
```

然後 **End current topic**。

將 `Topic.RestrictionResult` 依序設定：

| Branch | Condition | Result |
|---|---|---|
| 1 | Sick leave 或 Bereavement leave | `OK: Sick and bereavement leave are not limited by the Mega Sale restriction.` |
| 2 | `InRestriction = true`、Store staff，且 Leave type 是 Annual leave **或** Personal leave | `Warning: Your leave dates are within 28 Nov-7 Dec. Store staff need Area Manager approval for annual or personal leave.` |
| 3 | `InRestriction = true`、Store staff，且 Leave type 既非 Annual leave 也非 Personal leave | `OK: Your leave dates are within 28 Nov-7 Dec, but this leave type does not require the store Area Manager approval.` |
| 4 | `InRestriction = true` 且 Head office | `Warning: Your leave dates are within 28 Nov-7 Dec. Head office needs department head approval.` |
| Default | 其他 | `OK: Your leave dates are outside the Mega Sale restriction period.` |

將 `Topic.NoticeResult` 設定：

| Branch | Condition | Result |
|---|---|---|
| 1 | Sick leave 或 Bereavement leave | `OK: Sick and bereavement leave don't need advance notice.` |
| 2 | 1-2 天且 `WorkingNoticeDays < 3` | `Warning: Leave of 1-2 days needs at least 3 Monday-Friday working days notice.` |
| 3 | 3 天以上且 `NoticeDays < 14` | `Warning: Leave of 3 or more days needs at least 2 weeks notice.` |
| Default | 其他 | `OK: Notice period meets policy.` |

---

## Exercise 6 - 顯示 Adaptive Card

在 **Leave pre-check** 結尾加入 Adaptive Card，切換為 **Formula**：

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

## Exercise 7 - 路由並測試

1. 在 **Instructions** 輸入 `/`，選取真正的 **Leave pre-check** topic reference。
2. 開啟 **Track between topics**。
3. 每個 case 使用：

   ```text
   I want to check my leave
   ```

| Case | Answers | 預期 |
|---|---|---|
| Store staff，restriction period | Store staff、`S101`、Annual leave、明年 12/2-12/4 | Area Manager approval warning |
| Head office，restriction period | Head office、相同日期 | department-head warning、`N/A (head office)` |
| Sick leave，restriction period | Store staff、`S150`、Sick leave | 兩個結果都為 `OK` |
| 下界錯誤 | Store staff、每次都輸入 `S100` | retry 後受控結束 |
| 上界有效 | Store staff、`S150` | 完成 pre-check |
| 日期順序錯誤 | 12/4 到 12/2 | date-order message |
| 同 conversation 重跑 | 第一次完成後再執行 | Role 與 StoreCode 會被 skip |

開新 session，確認 Employee Context 重新提問。

---

## Exercise 8（選用）- 直接 Outlook connector

1. 新增 **Office 365 Outlook** > **Send an email (V2)**。
2. 設為 **Only when referenced by topics or agents**。
3. 在 Leave pre-check 加入 Boolean question：

   ```text
   Would you like me to send this pre-check summary to your mailbox?
   ```

4. Save 為 `Topic.SendLeaveEmail`；只在 Yes branch 建立：

```powerfx
"[Leave pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " & Text(Global.Role)
```

存為 `Topic.LeaveEmailSubject`。

```powerfx
"<p>Leave pre-check completed.</p>" &
"<p><b>Role:</b> " & Text(Global.Role) & "<br>" &
"<b>Store:</b> " & If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) & "<br>" &
"<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
"<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
"<b>Restriction:</b> " & Topic.RestrictionResult & "<br>" &
"<b>Notice:</b> " & Topic.NoticeResult & "</p>"
```

存為 `Topic.LeaveEmailBody`。

5. To 使用 `System.User.Email`，Subject/Body 使用上述 Topic values。
6. connector 成功後才顯示：

   ```text
   The pre-check summary email was sent to your mailbox.
   ```

No branch 顯示 `No email was sent. Your result remains in the chat.`。

---

## 驗證並保留

| 檢查項目 | Done |
|---|---|
| 未建立取代的 Agent，仍是 `megasaleops` | [ ] |
| 在加入 HR PDF 前已發佈 **Authenticate with Microsoft** | [ ] |
| HR 回答含 guide citation | [ ] |
| `StoreCode` 使用 `^S(10[1-9]\|1[1-4][0-9]\|150)$` | [ ] |
| `LeaveType` 是 closed list 並啟用 Smart matching | [ ] |
| Employee Context 是 redirect-only，且共用兩個 Global variables | [ ] |
| date rules 與 Adaptive Card 1.5 通過測試 | [ ] |
| 選用 Outlook 使用 `Topic.LeaveEmail*` 並如實回報結果 | [ ] |
| 保留 Agent、topics、entities 與 HR knowledge | [ ] |

在 [Standard 03](../../standard-03-manage-knowledge/zh-tw/index.md) 繼續加入 1,500 筆 product catalog 與 Retail operating documents。
