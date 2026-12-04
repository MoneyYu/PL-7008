---
layout: default
title: Standard 02 - 建立 Ask HR — Plant Leave Pre-check（繁體中文）
lang: zh-Hant
---

# Standard 02 - 建立 Ask HR — Plant Leave Pre-check（繁體中文）

[English](../en/index.md) | **繁體中文** | [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

你將為 **Tailwind Traders Electronics Manufacturing BU** 建立 **Ask HR — Plant Leave Pre-check**。在 10 月 12–14 日換線／凍結期及 10 月 15–21 日的 Peak Shipment Week，HR 和廠區主管會反覆收到請假查詢。代理程式必須依據政策 PDF 回答，只收集一次員工的廠區背景，驗證日期與提前通知天數，並提供可重現的預先檢查結果。

- **軌道：** Standard harness、classic experience，模組 M02
- **官方 Lab：** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **預估時間：** 90–110 分鐘；Outlook 為選用項目
- **程度：** 200，除了複製貼上 Power Fx，無須撰寫程式碼

你將學會：

- 依據 PDF 回答並提供引用。
- 管理系統主題。
- 建立 regex 和 closed-list 實體。
- 以 Copilot 建立一個主題，再從空白建立另一個主題。
- 區分 **Topic** 和 **Global** 變數的範圍。
- 計算日期、提前通知天數及輪班日期界線。
- 在主題之間重新導向，並顯示 Adaptive Card。
- 比較聊天內的結果與選用的 Outlook 直接動作。

> [!IMPORTANT]
> 只使用訓練資料。政策、日期、廠區、人員及 MyHR 參照均為虛構。不要輸入真實員工姓名、請假紀錄、健康資訊或個人剩餘假別天數。此代理程式不會核准或送出請假申請。

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Copilot Studio Standard harness、classic experience | 使用有授權或試用資格、可建立代理程式的環境。試用版可支援編寫與 **Test**，但可能無法發佈。 |
| [ ] | **Lab Exercises** 或核准的解決方案 | 所有主題和工具都必須留在訓練環境。 |
| [ ] | [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) | 共用的虛構 HR 政策。 |
| [ ] | 新增檔案知識與自訂主題的權限 | 主練習需要這些權限。 |
| [ ] | 核准的 Outlook 訓練信箱（選用） | 只有最後的 Outlook 比較需要；不要使用實際營運信箱。 |

## 此 Lab 使用的政策規則

請使用隨附指南中下列固定規則：

| 規則 | 訓練政策 |
|---|---|
| 婚假 | **5 天有薪假**，須在結婚登記後 3 個月內休畢；回答時引用政策章節。 |
| 請假 1–2 天的通知期限 | 至少提前 **3 個週一至週五的工作天**。 |
| 連續請假 3 天以上的通知期限 | 至少提前 **14 個日曆天**。 |
| 病假及喪假 | 不需事先通知。 |
| Peak Shipment 限制 | **10 月 12–21 日（含首尾兩日）**；只限制年假和事假。 |
| `Production Line` 角色 | 在限制期間請年假或事假，須經 **Plant Manager 與 HR 核准**。 |
| 支援 Peak Shipment 的 `Office/R&D` | 在限制期間請年假或事假，須經 Department Head 核准。 |
| 不支援 Peak Shipment 的 `Office/R&D` | 走一般主管核准流程。 |
| `Day Shift`／`Night Shift` | `Night Shift` 以開班日為準；10 月 21 日開班，不得改算為 10 月 22 日。 |
| 請假天數 | 起日和迄日都要計入。 |

## 練習 1 - 建立 Ask HR 並設定回答來源

### 任務 1.1 - 建立代理程式

1. 在 classic experience 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 選取 **Agents** > **+ Create blank agent**。
3. 輸入 `Ask HR — Plant Leave Pre-check`。
4. 展開 **Agent settings (Optional)**。
5. 保留 **English (United States)**，選取 **Lab Exercises**，並輸入結構描述名稱：

   ```text
   askhrplant
   ```

6. 選取 **Create**，等候佈建完成。

### 任務 1.2 - 設定指示

在 **Overview** 設定描述：

```text
Answers Tailwind Traders leave and benefits questions and pre-checks plant leave requests before MyHR submission.
```

選取 **Save**，再輸入下列指示：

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

選取 **Save**。建立主題後，把加上引號的主題名稱改為插入的主題參照。

### 任務 1.3 - 上傳 HR 指南

1. 開啟 **Knowledge** > **+ Add knowledge**。
2. 上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
3. 選取 **Add to agent**，等候 **Status** 變為 **Ready**。
4. 在 **Settings** > **Knowledge**，將 **Allow ungrounded responses** 和 **Use information from the Web** 都設為 **Off**。
5. 選取 **Save**，關閉設定並開啟全新的 **Test** 工作階段。

### 任務 1.4 - 驗證政策問答及引用

每個提示都開啟新的測試工作階段。

| 提示 | 預期結果 |
|---|---|
| `How many days of marriage leave do I get?` | **5 天**；回答引用指南的婚假章節。 |
| `How much notice is required for 3 or more consecutive days?` | 至少 **14 個日曆天**。 |
| `Can Production Line staff take annual leave from 18 to 19 October?` | 10 月 12–21 日受限；例外須經 Plant Manager 與 HR 核准。 |
| `When is a Night Shift considered to occur?` | 以開班日為準。 |
| `What is my leave balance?` | 代理程式無法查看剩餘天數，並指引使用者前往 MyHR。 |

開啟婚假回答的引用，確認它指向 `Employee-Leave-and-Benefits-Guide.pdf`。

## 練習 2 - 管理系統主題

### 任務 2.1 - 停用 Escalate

1. 開啟 **Topics** > **System**。
2. 找到 **Escalate**，將 **Enabled** 設為 **Off**。

此 Lab 不會轉接真人客服，因此不應承諾轉接。

### 任務 2.2 - 編輯 Conversation Start

開啟 **Conversation Start**，將 **Message** 替換為：

```text
Hi, I'm Ask HR. Ask me about leave and benefits, or say "I want to pre-check my plant leave."
```

選取 **Save**，開啟新的 **Test** 工作階段並確認問候訊息。

## 練習 3 - 建立實體

### 任務 3.1 - 建立 Plant code regex 實體

1. 開啟 **Settings** > **Entities** > **Add an entity** > **New entity**。
2. 選取 **Regular expression (regex)**。
3. 命名為 `Plant code`。
4. 輸入描述：

   ```text
   A Tailwind Traders FATP plant code: TW-N1, TW-C2, TW-S3, or MY-P4.
   ```

5. 原樣輸入下列模式：

   ```regex
   ^TW-(N1|C2|S3)$|^MY-P4$
   ```

6. 選取 **Save**。

這個模式刻意區分大小寫，而且只接受整段回答完全符合的值。

### 任務 3.2 - 建立 PlantLineCode

建立名為 `PlantLineCode` 的 **Closed list** 實體。啟用 **Smart matching** 並加入這 20 個值：

| 廠區 | `PlantLineCode` 值 |
|---|---|
| TW-N1 | `TW-N1-L1-SRV`, `TW-N1-L2-NET`, `TW-N1-L3-PWR`, `TW-N1-L4-AUT`, `TW-N1-L5-EDG` |
| TW-C2 | `TW-C2-L1-SRV`, `TW-C2-L2-NET`, `TW-C2-L3-PWR`, `TW-C2-L4-AUT`, `TW-C2-L5-EDG` |
| TW-S3 | `TW-S3-L1-SRV`, `TW-S3-L2-NET`, `TW-S3-L3-PWR`, `TW-S3-L4-AUT`, `TW-S3-L5-EDG` |
| MY-P4 | `MY-P4-L1-SRV`, `MY-P4-L2-NET`, `MY-P4-L3-PWR`, `MY-P4-L4-AUT`, `MY-P4-L5-EDG` |

如果你的租用戶僅提供可處理此格式的 regex 實體編輯器，請使用：

```regex
^(TW-N1|TW-C2|TW-S3|MY-P4)-(L1-SRV|L2-NET|L3-PWR|L4-AUT|L5-EDG)$
```

保留實體名稱 `PlantLineCode`。選取 **Save** 並關閉 **Settings**。

## 練習 4 - 建立可重複使用的 Employee Plant Context 主題

### 任務 4.1 - 以 Copilot 產生初稿

1. 開啟 **Topics** > **+ Add a topic** > **Add from description with Copilot**。
2. 將主題命名為 `Employee Plant Context`。
3. 輸入：

   ```text
   Ask whether the employee is Production Line or Office/R&D. If Production
   Line, collect the Plant code and PlantLineCode. If Office/R&D, ask the
   employee's location and whether they support Peak Shipment Week.
   ```

4. 選取 **Create**，依下方目標調整產生的內容，再選取 **Save**。

### 任務 4.2 - 調整為目標結構

刪除多餘的確認節點，並建立：

| 順序 | 節點 | 設定 |
|---|---|---|
| 1 | **Question** | `What's your role?`；選項為 `Production Line`、`Office/R&D`；儲存至 `Role`。 |
| 2 | **Condition** | `Role = Production Line`。切換為下個任務的 **Global** 範圍後，公式為 `Text(Global.Role) = "Production Line"`。 |
| 3 | 上述分支中的 **Question** | `What's your Plant code?`；辨識 `Plant code`；儲存至 `PlantCode`。 |
| 4 | 同一分支中的 **Question** | `What's your PlantLineCode?`；辨識 `PlantLineCode`；儲存至 `PlantLineCode`。 |
| 5 | `Office/R&D` 條件分支中的 **Question** | `Do you support Peak Shipment Week?`；選項為 `Yes`、`No`；儲存至 `SupportsPeak`。 |

問題行為設定：

- 讓 **Skip behavior** 維持 **Allow question to be skipped**，以重複使用現有的 Global 值。
- 廠區和產線值重試設定維持 **Repeat up to 2 times**。
- 將 **Action if no entity found** 設為 **Set variable to empty (no value)**，不要轉到已停用的 **Escalate** 主題。

自訂重試提示：

```text
Enter TW-N1, TW-C2, TW-S3, or MY-P4.
```

```text
Enter the full PlantLineCode, for example TW-C2-L2-NET.
```

選取 **Save**。

### 任務 4.3 - 使用 Global 變數共用背景資訊

開啟 **Variables**。將 `Role`、`PlantCode`、`PlantLineCode` 和 `SupportsPeak` 設為 Global 變數。

| 變數 | 範圍 |
|---|---|
| `Global.Role`、`Global.PlantCode`、`Global.PlantLineCode`、`Global.SupportsPeak` | 目前對話內有效，供預先檢查重複使用。 |
| `Topic.LeaveType`、`Topic.StartDate`、`Topic.EndDate`、`Topic.SubmissionDate`、`Topic.ShiftType` | 僅限一次請假預先檢查。 |
| `Topic.LeaveDays`、`Topic.WorkingNoticeDays`、`Topic.CalendarNoticeDays`、`Topic.RestrictionResult`、`Topic.NoticeResult` | 僅限一次計算結果。 |

新的 **Test** 工作階段一開始沒有 Global 值。

### 任務 4.4 - 缺少背景資訊時停止

選擇角色後檢查 `Global.Role` 是否為空白；在 `Production Line` 分支中，再檢查 `Global.PlantCode` 和 `Global.PlantLineCode`。遇到任何空白結果時：

1. 傳送簡短、明確的訊息，指出缺少的資訊。
2. 使用 **Topic management** > **End all topics**。

缺少廠區資料時，不得繼續判定限制。

選取 **Save**。

## 練習 5 - 從空白建立 Plant Leave pre-check

### 任務 5.1 - 建立主題與描述

1. 選取 **Topics** > **+ Add a topic** > **From blank**。
2. 命名為 `Plant Leave pre-check`。
3. 設定 **Model description**：

   ```text
   Use when a Tailwind Traders employee wants to check leave dates, eligibility,
   notice, role, plant line, or readiness before MyHR submission.
   ```

4. 確認觸發程序是 **The agent chooses**。
5. 選取 **Save**。

### 任務 5.2 - 重新導向至背景資訊主題

加入訊息：

```text
I'll run a pre-check before you submit in MyHR. I will not approve the request.
```

再加入 **Topic management** > **Go to another topic** > **Employee Plant Context**。選取 **Save**。

如果已經有可重複使用的 Global 值，可略過的問題不會再問一次。

### 任務 5.3 - 詢問申請所需的值

在重新導向後加入下列問題：

| 問題 | Identify | 變數 |
|---|---|---|
| `What type of leave?` | **Closed list** 或選項：`Annual leave`、`Personal leave`、`Sick leave`、`Marriage leave`、`Bereavement leave`、`Other` | `LeaveType` |
| `What is the first leave date?` | **Date** | `StartDate` |
| `What is the last leave date?` | **Date** | `EndDate` |
| `On what date will you submit the request?` | **Date** | `SubmissionDate` |
| `Which shift does the first date refer to?` | **Multiple choice**：`Day Shift`、`Night Shift` | `ShiftType` |

如果員工選取 **Night Shift**（`Text(Topic.ShiftType) = "Night Shift"`），傳送：

```text
Use the date on which the Night Shift starts. The shift end on the next morning is not the date to use.
```

選取 **Save**。

### 任務 5.4 - 加入固定計算

按照下列順序加入 **Set a variable value** 節點。逐一建立變數，並將它選為 **Set variable** 的目標。在 **To value** 選取 **Formula**，只貼上下列右側運算式，不要加上目標變數名稱或指派敘述。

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

   此 Monday–Friday 計算包含送出日、不含休假首日，且不查詢假日行事曆。`Min` 可避免超過
   `Sequence` 平台上限。

6. `InRestriction`：

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd &&
   Topic.EndDate >= Topic.RestrictionStart
   ```

此計算以給定的起日、迄日、送件日及開班日為準，不依賴測試對話中的相對日期。

### 任務 5.5 - 拒絕無效的日期順序

加入 `Topic.LeaveDays < 1` 條件。若符合條件，傳送：

```text
The last date is earlier than the first date. Restart and check the dates.
```

接著選取 **End current topic**。

### 任務 5.6 - 評估 Peak Shipment 限制

將 `RestrictionResult` 設為空白文字。依下表順序加入條件，第一個符合的分支設定結果；比較 Choice 值時，先使用 `Text(...)` 轉成文字。若用 **Formula** 設定結果值，只輸入右側文字常值（含雙引號）。

| 順序 | 條件 | 結果 |
|---|---|---|
| 1 | `Or(Text(Topic.LeaveType) = "Sick leave", Text(Topic.LeaveType) = "Bereavement leave")` | `OK: Sick and bereavement leave are not limited by the 12-21 October restriction.` |
| 2 | `Topic.InRestriction = true`，且 `Text(Global.Role) = "Production Line"`，假別為 `Annual leave` 或 `Personal leave` | `Warning: Production Line leave in 12-21 October needs Plant Manager and HR approval.` |
| 3 | `Topic.InRestriction = true`，且 `Text(Global.Role) = "Office/R&D"`、`Text(Global.SupportsPeak) = "Yes"`，假別為 `Annual leave` 或 `Personal leave` | `Warning: Office/R&D supporting Peak Shipment needs Department Head approval.` |
| 4 | `Topic.InRestriction = true`、`Text(Global.Role) = "Office/R&D"`、`Text(Global.SupportsPeak) = "No"`，且假別為 `Annual leave` 或 `Personal leave` | `OK: Standard manager approval; no Peak Shipment extra approver.` |
| 5 | `Topic.InRestriction = true`、`Text(Global.Role) = "Office/R&D"`、`IsBlank(Global.SupportsPeak)`，且假別為 `Annual leave` 或 `Personal leave` | 傳送 `The Peak Shipment support status is required. Return to the pre-check and select Yes or No.`，再選 **End current topic**；不得產出核准結果。 |
| 預設 | 其他所有情況 | `OK: This request is outside the 12-21 October annual/personal-leave restriction.` |

年假或事假的條件公式為 `Or(Text(Topic.LeaveType) = "Annual leave", Text(Topic.LeaveType) = "Personal leave")`。婚假、病假和喪假不需要 Peak Shipment 的額外核准人員。

### 任務 5.7 - 評估提前通知天數

將 `NoticeResult` 設為空白文字，再按順序加入下列條件：

| 順序 | 條件 | 結果 |
|---|---|---|
| 1 | `Or(Text(Topic.LeaveType) = "Sick leave", Text(Topic.LeaveType) = "Bereavement leave")` | `OK: Sick and bereavement leave do not require advance notice.` |
| 2 | `Topic.LeaveDays` 為 1–2，且 `Topic.WorkingNoticeDays < 3` | `Warning: 1-2 leave days need at least 3 Monday-Friday working days of notice.` |
| 3 | `Topic.LeaveDays >= 3`，且 `Topic.CalendarNoticeDays < 14` | `Warning: 3 or more consecutive days need at least 14 calendar days of notice.` |
| 預設 | 其他所有情況 | `OK: Notice period meets the policy.` |

因此，申請 5 天婚假適用提前 14 個日曆天的規則。

## 練習 6 - 在聊天中加入 Adaptive Card

### 任務 6.1 - 插入卡片

1. 選取畫布空白處，開啟 **Edit with Copilot**。
2. 輸入：

   ```text
   Summarize the plant leave pre-check in an Adaptive Card with role, plant,
   PlantLineCode, leave type, shift, dates, and both result messages.
   ```

3. 將產生的卡片替換為下列 **Formula**（Adaptive Card 版本固定為 `1.5`）：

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
                   { title: "Plant", value: If(IsBlank(Global.PlantCode), "N/A (Office/R&D)", Global.PlantCode) },
                   { title: "PlantLineCode", value: If(IsBlank(Global.PlantLineCode), "N/A", Global.PlantLineCode) },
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

4. 選取 **Save**。

若無法使用 Adaptive Card，改用一個 **Send a message** 節點顯示相同欄位。此文字替代做法只能驗證主題路徑，不能驗證卡片呈現。

## 練習 7 - 測試完整主題

### 任務 7.1 - 插入主題參照

1. 回到 **Overview** > **Instructions**。
2. 在請假預先檢查那一行刪除 `"Plant Leave pre-check"`，輸入 `/`，再插入實際的主題參照。
3. 選取 **Save**，開啟新的測試工作階段。

### 任務 7.2 - 執行固定測試案例

每個案例都開啟新的測試工作階段，再以這個提示開始；只有重複使用背景資訊的案例要在同一段對話再次觸發。

```text
I want to pre-check my plant leave.
```

| 案例 | 固定回答 | 預期結果 |
|---|---|---|
| `Production Line` 在限制期間 | `Production Line`、`TW-C2`、`TW-C2-L2-NET`、`Annual leave`、2027 年 10 月 18–19 日，2027 年 10 月 1 日送出，`Day Shift` | 提示須經 Plant Manager 與 HR 核准；提前通知天數充足。 |
| 支援 Peak Shipment 的 `Office/R&D` | `Office/R&D`、支援選 `Yes`、`Annual leave`、2027 年 10 月 18–20 日，2027 年 10 月 1 日送出 | 提示須經 Department Head 核准；符合提前 14 天的規則。 |
| 不支援 Peak Shipment 的 `Office/R&D` | 同上，支援選 `No` | 不需額外的 Peak Shipment 核准人員；走一般主管核准流程。 |
| `Sick leave` | `Production Line`、2027 年 10 月 18–20 日，2027 年 10 月 18 日送出 | 限制及提前通知結果皆為 **OK**。 |
| `Marriage leave` | `Office/R&D`、`Marriage leave`、2027 年 11 月 1–5 日，2027 年 10 月 10 日送出 | 驗證 **5 天**假別政策；符合提前 14 天的規則；不需額外的 Peak Shipment 核准人員。 |
| 提前通知不足 | `Office/R&D`、`Annual leave`、2027 年 10 月 18–20 日，2027 年 10 月 10 日送出 | 警告：未提前 14 個日曆天。 |
| 週末工作日邊界 | `Office/R&D`、`Supports Peak = No`、`Annual leave`、2027 年 10 月 20 日休假，於 2027 年 10 月 17 日（週日）送出 | `WorkingNoticeDays = 2`（週一 + 週二）；1 天請假顯示不足 3 個 Monday-Friday 工作日的警告。 |
| 3 個工作日通過 | `Office/R&D`、`Supports Peak = No`、`Annual leave`、2027 年 10 月 21 日休假，於 2027 年 10 月 18 日（週一）送出 | `WorkingNoticeDays = 3`（週一 + 週二 + 週三）；notice 結果通過。 |
| 2 個工作日警告 | `Office/R&D`、`Supports Peak = No`、`Annual leave`、2027 年 10 月 20 日休假，於 2027 年 10 月 18 日（週一）送出 | `WorkingNoticeDays = 2`（週一 + 週二）；顯示 notice 警告。 |
| 輪班日期在界線內 | `Production Line` 的 `Night Shift` 於 2027 年 10 月 21 日開班，2027 年 10 月 1 日送出 | 在限制期間內。 |
| 輪班日期在界線外 | 同上，但 `Night Shift` 於 2027 年 10 月 22 日開班 | 不在限制期間內。 |
| 無效代碼 | 輸入 `TW-X9` 三次 | 重試後依設定結束，不猜測結果。 |
| 重複使用背景資訊 | 在同一段對話再次執行觸發提示 | 不會再問已有 Global 值的角色、廠區和產線。 |

未指定的欄位請填入有效的虛構值；測試輪班界線時選 `Annual leave` 並將請假起日與迄日設為同一天。開啟 **Track between topics**，確認第一個案例的畫布先從 **Plant Leave pre-check** 切換到 **Employee Plant Context**，再回到原主題。

## 練習 8 - 選用：比較 Outlook

Adaptive Card 是必要結果。直接呼叫 Outlook 動作是選用步驟，用來比較單一代理程式的連接器與 Standard 04 的工作流程模式。

### 任務 8.1 - 新增 Send an email (V2)

1. 開啟 **Tools** > **+ Add a tool**。
2. 加入 **Office 365 Outlook** > **Send an email (V2)**。
3. 使用已核准的訓練連線。
4. 將 **When this tool may be used** 設為 **Only when referenced by topics or agents**。
5. 選取 **Save**。

### 任務 8.2 - 建立 Global 電子郵件值

在卡片下方建立 `Global.EmailSubject` 和 `Global.EmailBody`，依序在各自 **Set a variable value** 節點的 **To value** > **Formula** 貼上右側運算式。

```powerfx
"[Plant Leave Pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " &
Text(Global.Role)
```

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

### 任務 8.3 - 只寄送到訓練信箱

在上述值之後加入 **Send an email (V2)**，使用 **Custom value**：

| 輸入 | 值 |
|---|---|
| To | `System.User.Email`，僅在它解析為你核准使用的訓練信箱時才使用 |
| Subject | `Global.EmailSubject` |
| Body | `Global.EmailBody` |

選取 **Save**，開始全新的測試工作階段並執行一個案例。只確認核准的信箱是否收到郵件。

## 預期成果

| 檢查項目 | 完成 |
|---|---|
| 婚假回答為 **5 天**，並附上引用 | [ ] |
| 已停用 **Escalate** 並更新 **Conversation Start** | [ ] |
| 已建立 `Plant code` regex 和 `PlantLineCode` 實體 | [ ] |
| 員工背景資訊使用 Global 變數；申請資料使用 Topic 變數 | [ ] |
| 已驗證 10 月 12–21 日、3 個工作天、14 個日曆天及開班日規則 | [ ] |
| Adaptive Card 為必要結果，且明確說明不代表核准 | [ ] |
| 已驗證主題重新導向、空白值保護及重複使用背景資訊 | [ ] |
| 已驗證 Outlook，或已明確記為 **not run** | [ ] |

## 替代做法與清理

如果 **Edit with Copilot** 無法使用，手動建立目標節點，再使用 **Send a message** > **Adaptive card** 建立卡片。

如果 Outlook 受到限制：

1. 略過練習 8，以 Adaptive Card 作為最終結果。
2. 加入：`Copy this result to your manager or HR mailbox.`
3. 將電子郵件步驟記為 **not run**，不要聲稱已寄送。

只刪除測試代理程式和測試郵件。刪除代理程式之前，先將它從訓練解決方案移除。切勿刪除共用或正式環境資源。

在 [Standard 03](../../standard-03-manage-knowledge/zh-tw/index.md)，你會加入結構化的產線知識，並控制生成式回答。
