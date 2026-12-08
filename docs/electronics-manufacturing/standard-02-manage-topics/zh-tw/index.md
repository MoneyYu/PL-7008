---
layout: default
title: Standard 02 - 擴充 FATP Operations Agent 的 HR Topics（繁體中文）
lang: zh-Hant
---

# Standard 02 - 擴充 FATP Operations Agent 的 HR Topics（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Electronics Manufacturing Labs](../../zh-tw/index.md) · [語言選擇](../index.md)

## 關於此 Lab

繼續使用 Standard 01 的 **FATP Operations Agent**。先切換為 Microsoft authentication 並發佈，再加入 HR guide、精確 plant entities、可重複使用的 `Employee Plant Context`，以及含 Adaptive Card 的 `Plant Leave pre-check`。

- **軌道：** Standard harness、classic experience，模組 M02
- **官方 Lab：** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **預估時間：** 90–110 分鐘
- **程度：** 200；除複製 Power Fx 外無須撰寫程式碼

你將學會：

- 在加入內部 Knowledge 前完成 authentication。
- 管理 system topics。
- 建立 regex entity 與精確 closed lists。
- 讓 context 可重複使用，同時以 `Topic.*` 隔離每次請假計算。
- 驗證 `PlantCode` 與 `PlantLineCode` 前綴一致。
- 計算固定的 Peak Shipment restriction 與 notice 規則。
- 使用 Adaptive Card 呈現結果。

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Standard 01 已完成 | 開啟 schema `fatpops` 的 **FATP Operations Agent**；不要建立新 Agent。 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) | 本 Lab 使用的 Tailwind Traders HR source |
| [ ] | Copilot Studio classic experience | **Lab Exercises** 或講師指定的 solution |
| [ ] | 發佈與加入 Knowledge 的權限 | Security-first 順序需要這些權限 |

## 固定 Policy contract

只使用指南中的下列規則：

| 規則 | 結果 |
|---|---|
| Marriage leave | 5 天有薪假，需在結婚登記後 3 個月內使用 |
| 1–2 天請假 | 至少提前 3 個 Monday–Friday 工作日 |
| 3 天以上連續請假 | 至少提前 14 個 calendar days |
| Sick / bereavement leave | 不需事前通知 |
| Peak restriction | 10 月 12–21 日含首尾；只限制 annual / personal leave |
| 限制期間的 `Production Line` | Annual/personal leave 需 Plant Manager 與 HR 核准 |
| 支援 Peak 的 `Office/R&D` | Annual/personal leave 需 Department Head 核准 |
| 不支援 Peak 的 `Office/R&D` | 標準 manager 核准 |
| `Night Shift` | 以 shift start date 計 |
| Leave duration | 起日、迄日均計入 |

Topics 只做預先檢查，不核准或送出申請。

## 練習 1 - 加入 HR Knowledge 前先保護既有 Agent

### 任務 1.1 - 切換 Microsoft authentication

1. 以 classic experience 開啟既有 **FATP Operations Agent**。
2. 開啟 **Settings** > **Security** > **Authentication**，選擇：

   ```text
   Authenticate with Microsoft
   ```

3. 按提示選取兩次 **Save**，關閉 Settings。

### 任務 1.2 - 發佈 Authentication 變更

此順序不可交換。

1. 選取 **Publish**，等待完成。
2. 重新開啟 Agent 或 **Demo website** channel，確認先前 anonymous Demo website 已不再以 unauthenticated 形式可用。
3. 確認 **No authentication** 已不再被選取。

上述檢查通過後，才可加入 HR PDF。

## 練習 2 - 加入 HR Knowledge 並更新主 Agent

### 任務 2.1 - 加入 HR guide

1. 開啟 **Knowledge** > **+ Add knowledge**。
2. 上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 選取 **Add to agent**，等候 **Ready**。
4. 確認 Standard 01 的 NIST source 仍在。
5. 在 **Settings** > **Knowledge** 將 **Allow ungrounded responses** 與 **Use information from the Web** 保持 **Off**。

### 任務 2.2 - 更新 Instructions

把下列 section 加到主 Agent，不建立新 Agent。

```text
# HR
- Use Employee-Leave-and-Benefits-Guide.pdf for leave, benefit, Peak Shipment,
  notice, role, and shift rules.
- Cite the guide section used.
- Use /Plant Leave pre-check for date and readiness checks.
- Do not access, infer, approve, or submit an employee leave balance or request.
- Ask for missing dates, role, plant, line, or support status before calculating.
```

Topic 建好後，以 `/` 插入真正的 topic reference。

### 任務 2.3 - 驗證 HR grounding

每個 prompt 使用新的 **Test** session：

| Prompt | 預期 |
|---|---|
| `How many days of marriage leave do I get?` | 5 天，並引用 HR guide |
| `How much notice is required for 3 or more consecutive leave days?` | 至少 14 calendar days |
| `Can Production Line staff take annual leave from 18 to 19 October?` | 10 月 12–21 日 restriction；需 Plant Manager 與 HR 核准 |
| `When is a Night Shift considered to occur?` | 以 shift start date |
| `What is my leave balance?` | 設定來源沒有 balance 資料 |

## 練習 3 - 管理 System topics

1. 開啟 **Topics** > **System**。
2. 將 **Escalate** 設為 **Off**；此 Agent 沒有 live-agent handoff。
3. 開啟 **Conversation Start**，使用：

   ```text
   Hi, I'm FATP Operations Agent. Ask about FATP operations, HR policy, or say
   "I want to pre-check my plant leave."
   ```

4. 選取 **Save**。

## 練習 4 - 建立精確 Entities

### 任務 4.1 - Plant code

開啟 **Settings** > **Entities** > **+ Add an entity** > **Regular expression (regex)**：

```text
Name: Plant code
Description: TW-N1, TW-C2, TW-S3, or MY-P4
```

```regex
^TW-(N1|C2|S3)$|^MY-P4$
```

保持 case-sensitive，並 anchor 整段回覆。

### 任務 4.2 - PlantLineCode closed list

建立 **Closed list** entity `PlantLineCode`，將 **Smart matching** 設為 **Off**，只加入這 20 個值：

| PlantCode | Values |
|---|---|
| `TW-N1` | `TW-N1-L1-SRV`, `TW-N1-L2-NET`, `TW-N1-L3-PWR`, `TW-N1-L4-AUT`, `TW-N1-L5-EDG` |
| `TW-C2` | `TW-C2-L1-SRV`, `TW-C2-L2-NET`, `TW-C2-L3-PWR`, `TW-C2-L4-AUT`, `TW-C2-L5-EDG` |
| `TW-S3` | `TW-S3-L1-SRV`, `TW-S3-L2-NET`, `TW-S3-L3-PWR`, `TW-S3-L4-AUT`, `TW-S3-L5-EDG` |
| `MY-P4` | `MY-P4-L1-SRV`, `MY-P4-L2-NET`, `MY-P4-L3-PWR`, `MY-P4-L4-AUT`, `MY-P4-L5-EDG` |

不可加入其他組合。

### 任務 4.3 - LeaveType

建立名為 `LeaveType` 的 **Closed list**：

- `Annual leave`
- `Personal leave`
- `Sick leave`
- `Marriage leave`
- `Bereavement leave`
- `Other`

## 練習 5 - 建立 Employee Plant Context

### 任務 5.1 - 建立 Redirected topic

1. 選取 **Topics** > **+ Add a topic** > **Add from description with Copilot**。
2. 名稱：`Employee Plant Context`。
3. Description：

   ```text
   Ask whether the employee is Production Line or Office/R&D. For Production Line,
   collect Plant code and PlantLineCode. For Office/R&D, collect whether the
   employee supports Peak Shipment Week.
   ```

4. 將 trigger 設為 **It's redirected to**。此 topic 只供其他 topic 重新使用，不是 open-ended chat trigger。

### 任務 5.2 - 對應目標結構

刪除多餘節點，保留：

| 順序 | Node | Variable 與 Scope |
|---|---|---|
| 1 | Question：`What's your role?`；`Production Line` / `Office/R&D` | `Global.Role` |
| 2 | Condition：`Text(Global.Role) = "Production Line"` | 分為兩個 branch |
| 3 | Production Line：辨識 `Plant code` | `Global.PlantCode` |
| 4 | Production Line：辨識 `PlantLineCode` | `Global.PlantLineCode` |
| 5 | Office/R&D：`Do you support Peak Shipment Week?`；`Yes` / `No` | `Global.SupportsPeak` |

Questions 啟用 **Skip behavior**，以便重用目前對話中的值。Plant questions retry 最多兩次，使用：

```text
Enter TW-N1, TW-C2, TW-S3, or MY-P4.
```

```text
Enter the complete PlantLineCode, for example TW-C2-L2-NET.
```

Office/R&D branch 清除 `Global.PlantCode` 與 `Global.PlantLineCode`；Production Line branch 清除 `Global.SupportsPeak`，避免角色切換時沿用舊值。

### 任務 5.3 - 檢查 Plant 與 Line 一致

在 `Global.PlantLineCode` 收集後立即加入 Condition：

```powerfx
Not(
    StartsWith(
        Text(Global.PlantLineCode),
        Text(Global.PlantCode) & "-"
    )
)
```

若 `true`：

1. 顯示：

   ```text
   PlantLineCode must start with the selected PlantCode. Re-enter the plant and line.
   ```

2. 清除 `Global.PlantCode` 與 `Global.PlantLineCode`。
3. Redirect 回 `Employee Plant Context`。

若 Production Line 任一值為 blank，或 Office/R&D 缺少 `Global.SupportsPeak`，送出明確缺漏訊息並 End current topic；不得進入請假計算。

### 任務 5.4 - 保持 Request state 隔離

| Values | Scope |
|---|---|
| Role、plant、line、Peak support | `Global.*`，只供目前對話重用 |
| Leave type、dates、shift、duration、notice、results | `Topic.*`，只供一次 pre-check |

## 練習 6 - 建立 Plant Leave pre-check

### 任務 6.1 - 建立 Topic

1. 選取 **Topics** > **+ Add a topic** > **From blank**。
2. 名稱：`Plant Leave pre-check`。
3. Model description：

   ```text
   Use when an employee wants to pre-check plant leave dates, notice, role,
   plant line, or readiness before submitting in MyHR.
   ```

4. Trigger 保持 **The agent chooses**。
5. 加入：

   ```text
   I'll check the request against the HR policy. I will not approve or submit it.
   ```

6. 加入 **Topic management** > **Go to another topic** > **Employee Plant Context**。

### 任務 6.2 - 收集一筆 Request

在 redirect 後加入：

| Question | Identify | Variable |
|---|---|---|
| `What type of leave?` | `LeaveType` | `Topic.LeaveType` |
| `What is the first leave date?` | Date | `Topic.StartDate` |
| `What is the last leave date?` | Date | `Topic.EndDate` |
| `On what date will you submit the request?` | Date | `Topic.SubmissionDate` |
| `Which shift does the first date refer to?` | `Day Shift`, `Night Shift` | `Topic.ShiftType` |

若是 `Night Shift`，顯示：

```text
Use the date on which the Night Shift starts, not the next morning.
```

### 任務 6.3 - 計算 Dates 與 Notice

依序加入 **Set a variable value**，每個 To value 使用 **Formula**：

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

若 `Topic.LeaveDays < 1`，送出 `The last date is earlier than the first date.` 並 End current topic。

### 任務 6.4 - 評估 Peak restriction

按順序判斷 `Topic.RestrictionResult`：

| 優先序 | Condition | Result |
|---|---|---|
| 1 | Sick / Bereavement | `OK: Sick and bereavement leave are not limited by the 12-21 October restriction.` |
| 2 | In restriction + Production Line + Annual/Personal | `Warning: Production Line leave in 12-21 October needs Plant Manager and HR approval.` |
| 3 | In restriction + Office/R&D + supports Peak + Annual/Personal | `Warning: Office/R&D supporting Peak Shipment needs Department Head approval.` |
| 4 | In restriction + Office/R&D + not support Peak + Annual/Personal | `OK: Standard manager approval; no extra Peak Shipment approver.` |
| 5 | In restriction + Office/R&D + Annual/Personal + missing support status | 詢問 support status 並 End；不得輸出結果 |
| Default | 其他 | `OK: This request is outside the 12-21 October annual/personal-leave restriction.` |

Choice 值以 `Text(Topic.LeaveType)` 比較。

### 任務 6.5 - 評估 Notice

設定 `Topic.NoticeResult`：

| 優先序 | Condition | Result |
|---|---|---|
| 1 | Sick / Bereavement | `OK: Sick and bereavement leave do not require advance notice.` |
| 2 | `LeaveDays` 1–2 且 `WorkingNoticeDays < 3` | `Warning: 1-2 leave days need at least 3 Monday-Friday working days of notice.` |
| 3 | `LeaveDays >= 3` 且 `CalendarNoticeDays < 14` | `Warning: 3 or more consecutive days need at least 14 calendar days of notice.` |
| Default | 其他 | `OK: Notice period meets the policy.` |

## 練習 7 - 加入 Adaptive Card

在兩個 results 後加入 **Adaptive Card**，以 **Formula** 設定：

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

若 Adaptive Card 無法使用，以一個 **Message** 顯示相同 values；另行說明只驗證 topic logic，不驗證 card rendering。

## 練習 8 - 測試、插入 Reference 並發佈

### 任務 8.1 - 插入 Topic reference

1. 回到 **Overview** > **Instructions**。
2. 以 `/` 插入實際 `Plant Leave pre-check` reference，取代文字名稱。
3. 儲存並開啟 fresh session。

### 任務 8.2 - 執行 Regression set

每個新案例以 `I want to pre-check my plant leave.` 開始。

| Case | 重點輸入 | 預期 |
|---|---|---|
| Production Line in restriction | `TW-C2`、`TW-C2-L2-NET`、Annual leave、2027/10/18–19、10/1 送出 | Plant Manager + HR warning；notice 足夠 |
| Office/R&D supports Peak | Annual、10/18–20、10/1 送出、Supports `Yes` | Department Head warning |
| Office/R&D 不支援 Peak | 相同、Supports `No` | 一般 manager path |
| Sick leave | 10/18–20、10/18 送出 | Restriction 與 notice 均通過 |
| Marriage leave | 11/1–5、10/10 送出 | 14-day notice calculation |
| Short notice | 10/18–20、10/10 送出 | Notice warning |
| Prefix mismatch | Plant `TW-C2`、line `TW-S3-L3-PWR` | 清除 values；不得輸出 leave result |
| Same-plant near-match typo | Plant `TW-N1`、line `TW-N1-L2-NTE`（外觀類似 valid line 的拼字錯誤） | Exact entity 在 retry 時拒絕；不產生 pre-check result、Adaptive Card、report 或 notification |
| Night Shift boundary | Start 10/21 | Inside restriction |
| Topic isolation | 同一 chat 再執行一次、輸入不同 dates | 新 `Topic.*`；舊 values 不沿用 |

啟用 **Track between topics**，確認 redirect 往返。通過後發佈 **FATP Operations Agent**，並保留 Agent、entities、HR source 與 topics 供 Standard 03 使用。

## 預期成果

| 檢查 | 完成 |
|---|---|
| `Authenticate with Microsoft` 在 HR upload 前已儲存並發佈 | [ ] |
| HR guide 與既有 NIST source 均可用 | [ ] |
| `PlantLineCode` 恰為 20 個核准值 | [ ] |
| `Smart matching` 為 Off，且 same-plant near-match typo 會被拒絕 | [ ] |
| Plant/line prefix mismatch 會停止並要求修正 | [ ] |
| `Employee Plant Context` 是 **It's redirected to** | [ ] |
| Leave fields 與 calculations 都在 `Topic.*` | [ ] |
| Adaptive Card 1.5 顯示結果 | [ ] |
| 保留 Agent、entities 與 topics 供 Standard 03 使用 | [ ] |

前往 [Standard 03](../../standard-03-manage-knowledge/zh-tw/index.md)。
