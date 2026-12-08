---
layout: default
title: Standard 02 - EV Launch Operations Agent HR（繁體中文）
lang: zh-Hant
---

# Standard 02 - EV Launch Operations Agent — Leave pre-check（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

擴充 **EV Launch Operations Agent**，以 security-first Topics 驗證結構化 plant context 並一致套用 HR rules。

你會學到：

- 在加入 internal Knowledge 前切換並發佈 Microsoft authentication；
- 建立 Regex 與 closed-list Entities，驗證結構化使用者輸入；
- 以 `Global.*` 儲存可重複使用的 conversation context，並用獨立 `Topic.*` state 保存每次請求；
- 使用 Topic logic 與 Power Fx rules 驗證 input 並計算結果；
- 以 Adaptive Card 呈現結果與其支援情境。

- **軌道：**Standard harness、Copilot Studio classic experience、模組 M02
- **官方 Lab：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **代理程式名稱／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **預估時間：**85–105 分鐘

## 開始前

- 所有操作均以您獲指派的學員帳戶登入及執行。使用核准的 Power Platform 環境、**Lab Exercises** Solution，以及 classic experience 的 **Standard harness**。
- 下載 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf)。
- 確認可使用檔案 Knowledge、自訂 Entity、Topics、Adaptive Cards，以及選做的 Office 365 Outlook。
- 開啟既有的 `EV Launch Operations Agent`，不要建立第二個代理程式。

### 從 Lab 01 繼續的檢查

- [ ] 代理程式名稱為 `EV Launch Operations Agent`，Schema 為 `evlaunchops`。
- [ ] `AIAG IATF 16949 public overview` 狀態為 **Ready**。
- [ ] **Generative orchestration = On**；**Allow ungrounded responses** 與 **Use information from the Web** 都是 **Off**。
- [ ] Lab 01 的 Demo website 已測試，或已記錄受阻的發佈驗證。
- [ ] 尚未加入 HR 檔案、Dataverse Table、Workflow 或 Connected Agent。

先開啟新的 **Test** 工作階段詢問 `What does IATF 16949 cover?`，確認 AIAG Citation 後再修改 Authentication。

### 中途加入時的 5 步追補路徑

最多執行以下五個基準步驟，再從練習 1 繼續：

1. 開啟核准的既有代理程式；只有在完全沒有時，才建立 `EV Launch Operations Agent`，Schema 設為 `evlaunchops`。
2. 以 `https://www.aiag.org/quality/iatf-16949-2016` 新增 `AIAG IATF 16949 public overview`。
3. 啟用 **Generative orchestration**，並將 **Allow ungrounded responses / Use information from the Web** 設為 **Off**。
4. 貼上 Lab 01 的 Instructions，完成一次成功的 AIAG 來源測試。
5. 依下方順序繼續：切換 Authentication、Save、Publish，再加入 HR 指南。

## 要實作的 HR 規則

| Guide 規則 | 代理程式行為 |
|---|---|
| §2 Day/Night shift | 使用班次開始日期。3 月 21 日 Night shift 即使結束於 3 月 22 日，仍以 3 月 21 日為準。 |
| §3 Marriage leave | 登記後 3 個月內，可請 5 天有薪婚假。 |
| §4 Notice | 1–2 天：至少提前 3 個週一至週五工作日；連續 3 天以上：至少 14 個日曆天。Sick 與 Bereavement leave 免除。 |
| §5 Restriction window | 3 月 12–21 日含首尾。預先規劃的 Annual/Personal leave 需額外核准檢查。 |
| Shop Floor | 重疊的 Annual/Personal leave 需 Production Manager 與 HR 同時核准。 |
| HQ / Vehicle Engineering | 重疊期間且支援 Launch Ramp 時需 Director；明確選 `No` 才走 Standard manager，空白不等於 `No`。 |
| §6 Boundary | 結果只是 Pre-check，不是核准或送出。 |

## 練習 1 - 加入 HR Knowledge 前先加密並發佈

1. 在同一代理程式開啟 **Settings** > **Security** > **Authentication**。
2. 選取 **Authenticate with Microsoft**，按 **Save**，並確認已儲存。
3. 選取 **Publish**，再次確認 **Publish**，等候完成後，才可上傳 HR 檔案。此時代理程式只有公開 AIAG Knowledge，沒有私有檔案、Tools 或 Connections。
4. 開啟新的 **Test** 工作階段重測 AIAG 提示。若 Authentication 變更後內容或 Citation 失敗，先修正驗證或來源就緒狀態再繼續。

後續不再把只有公開知識的 Demo website 當作交付 Channel。接下來先使用 **Test**，Lab 03 才使用 Microsoft Teams。

## 練習 2 - 加入 HR 指南並限定回答來源

1. 開啟 **Knowledge** > **+ Add knowledge**，上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 將其命名或描述為 `Employee Leave and Benefits Guide`，選取 **Add to agent**，等待 **Ready**。
3. 在既有 **Instructions** 後附加以下區段，不要覆蓋 Lab 01 的 AIAG 區段：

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

4. 完成練習 3、4 後，用 `/` 選取器插入真正的 Topic 參照。選取 **Save**。
5. 在新工作階段測試：

   | 提示 | 預期 |
   |---|---|
   | `How many paid marriage-leave days does the guide allow?` | 5 天有薪，附 §3 Citation。 |
   | `How much notice is required for 3 consecutive leave days?` | 14 個日曆天，附 §4 Citation。 |
   | `A Night shift starts March 21 and ends March 22. Which date applies?` | 3 月 21 日，附 §2 Citation。 |
   | `What is my current leave balance?` | 說明 Guide 沒有個人餘額，不捏造數字。 |

## 練習 3 - 建立精確的 Plant 與 Station Entities

1. 開啟 **Settings** > **Entities** > **Add an entity**。
2. 建立 **Regular expression (regex)** Entity `PlantCode`：

   ```regex
   ^(TW-A[1-3]|TH-A4)$
   ```

3. 以精確的 60 個工站契約建立 `PlantStationCode`：

   ```regex
   ^(TW-A1-STAMP-(0[1-9]|1[0-5])|TW-A2-(FINAL-0[1-8]|ADAS-0[1-7])|TW-A3-(BAT-0[1-8]|DRIV-0[1-7])|TH-A4-(BAT-0[1-8]|SUB-0[1-7]))$
   ```

   | PlantCode | 精確工站範圍 |
   |---|---|
   | `TW-A1` | `TW-A1-STAMP-01` 到 `TW-A1-STAMP-15` |
   | `TW-A2` | `TW-A2-FINAL-01`–`08`、`TW-A2-ADAS-01`–`07` |
   | `TW-A3` | `TW-A3-BAT-01`–`08`、`TW-A3-DRIV-01`–`07` |
   | `TH-A4` | `TH-A4-BAT-01`–`08`、`TH-A4-SUB-01`–`07` |

4. 建立 **Closed list** Entity `LeaveType`，只包含：
   `Annual leave`、`Personal leave`、`Marriage leave`、`Sick leave`、`Bereavement leave`。
5. 儲存三個 Entity。不要把精確工站 Regex 換成寬鬆的 `[A-Z]+-[0-9]+`。

## 練習 4 - 建立 `Employee Plant Context`

1. 建立名稱為 `Employee Plant Context` 的 Topic。
2. Trigger 設為 **It's redirected to**。此 Topic 只管理可重用的對話情境，不是請假申請。
3. 建立以下節點：

   | 順序 | 節點 | 設定 |
   |---|---|---|
   | 1 | Question | `Are you Shop Floor or HQ / Vehicle Engineering?`，存成 `Global.Role`。 |
   | 2 | Condition | `Global.Role` 空白時說明必填，結束 Current topic。 |
   | 3 | Shop Floor 分支 | 詢問 `PlantCode`、`PlantStationCode`，分別存成 `Global.PlantCode`、`Global.PlantStationCode`，使用精確 Entities。 |
   | 4 | HQ 分支 | HQ / Vehicle Engineering 將 `Global.PlantCode`、`Global.PlantStationCode` 清空，避免沿用前一角色的工站。 |
   | 5 | Validation | Shop Floor 任一值空白或工站前綴不符時，重試兩次後結束 Current topic。 |
   | 6 | Exit | 有效情境正常返回呼叫端 Topic。 |

4. 詢問兩個 Shop Floor 值後，使用：

   ```powerfx
   IsBlank(Global.PlantCode) || IsBlank(Global.PlantStationCode) ||
   Not(StartsWith(Global.PlantStationCode, Global.PlantCode & "-"))
   ```

5. 在 Variable properties，將三個有效情境值設為 **Global (any topic can access)**。每個 Question 可重用當前對話中已確認的有效值，但不可直接複製成請求變數。
6. 測試 `TW-A3` + `TW-A3-BAT-01` 有效、`TW-A3` + `TW-A2-FINAL-01` 無效；再在同一對話先走 Shop Floor、後走 HQ，確認工站已清空。

## 練習 5 - 以獨立請求狀態建立 `Leave pre-check`

1. 建立 `Leave pre-check` Topic，Trigger 設 **The agent chooses**，Model description 輸入：

   ```text
   Use for EV plant leave date, notice, and approval-path pre-checks. Do not use for general HR policy questions.
   ```

2. 新增：
   - 訊息：`I will check the dates, notice, and approval path. A pre-check is not an approval or submission.`
   - **Go to another topic** > `Employee Plant Context`。
3. 從 Context 返回後新增問題。每個答案都維持 **Topic** scope，且每次執行重新收集：

   | 問題 | 類型 | 變數 |
   |---|---|---|
   | `Which type of leave?` | `LeaveType` | `Topic.LeaveType` |
   | `Which shift does the first leave date refer to?` | Day/Night choice | `Topic.ShiftType` |
   | `What is the first shift-start date?` | Date | `Topic.StartDate` |
   | `What is the last shift-start date?` | Date | `Topic.EndDate` |
   | `What date will you submit the request?` | Date | `Topic.SubmissionDate` |
   | `Do you support Model Launch Ramp Week?` | Yes/No，只用於必要的 HQ 分支 | `Topic.SupportsLaunch` |

4. 值空白時說明必填欄位並 **End current topic**，不要用空白計算。若 `Topic.EndDate < Topic.StartDate`，顯示 `The end date precedes the start date. Restart with corrected dates.` 後停止。
5. 依序新增 **Set a variable value** 節點：

   | 變數 | Formula |
   |---|---|
   | `Topic.LeaveDays` | `DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1` |
   | `Topic.CalendarNoticeDays` | `DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)` |
   | `Topic.RestrictionStart` | `Date(Year(Topic.StartDate) + If(Topic.StartDate > Date(Year(Topic.StartDate), 3, 21), 1, 0), 3, 12)` |
   | `Topic.RestrictionEnd` | `Date(Year(Topic.RestrictionStart), 3, 21)` |
   | `Topic.InRestriction` | `Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart` |

6. 建立 `Topic.WorkingNoticeDays`：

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

7. 以依序 Condition 設定 `Topic.RestrictionResult`：

   | Condition | Result |
   |---|---|
   | Sick 或 Bereavement | `Exempt: the Launch Ramp restriction does not apply; use the normal reporting process.` |
   | Marriage | `The March restriction is for Annual/Personal leave only; use the normal HR process.` |
   | Annual/Personal 且在期間外 | `Outside March 12–21: standard manager approval applies.` |
   | Annual/Personal 重疊 + Shop Floor | `Restricted: both Production Manager and HR must approve.` |
   | Annual/Personal 重疊 + HQ + 明確 Yes | `Restricted: Director approval is required.` |
   | Annual/Personal 重疊 + HQ + 明確 No | `Standard manager approval; no extra Launch Ramp approver.` |

   HQ 答案空白時不回傳結果，且不得視為 `No`。

8. 設定 `Topic.NoticeResult`：

   | Condition | Result |
   |---|---|
   | Sick 或 Bereavement | `Exempt: no advance notice is required by this rule.` |
   | 1–2 天且 `WorkingNoticeDays < 3` | `Insufficient notice: 1–2 leave days need at least 3 Monday–Friday working days.` |
   | 3 天以上且 `CalendarNoticeDays < 14` | `Insufficient notice: 3+ consecutive days need at least 14 calendar days.` |
   | 其他 | `The stated notice meets the rule.` |

## 練習 6 - 顯示並測試結果卡片

1. 在兩個結果後新增 Adaptive Card，版本 1.5，並使用實際 Variable picker 權杖：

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

2. 儲存；在代理程式 Instructions 中以真正的 `/` 參照取代純文字 Topic 名稱。
3. 以 2027 年固定日期測試：

   | 案例 | 輸入 | 預期 |
   |---|---|---|
   | Ramp 期間的 Shop Floor | `TW-A3-BAT-01`、Annual、Day、3/19–20、3/12 送出 | 2 天；Production Manager + HR；通知充足。 |
   | HQ 支援 Ramp | HQ、Personal、3/19–21、3/5 送出、Yes | 3 天；Director。 |
   | HQ 不支援 Ramp | 同上、No | Standard manager。 |
   | HQ 答案空白 | 同上，但沒有有效 Yes/No | 停止；不顯示卡片。 |
   | 通知不足 | `TW-A2-FINAL-01`、Annual、3/19–20、3/17 送出 | 套用限制；只有 2 個工作日。 |
   | Night shift 邊界 | `TW-A3-BAT-01`、Annual、3 月 21 日 Night、3/12 送出 | 3/21 的開始日在限制期間內。 |
   | 無效工站 | `TW-A3-FINAL-01` 或其他廠區前綴 | 重試／停止；不產生結果。 |
   | 日期顛倒 | End 早於 Start | 計算前停止。 |

4. 在同一對話執行兩筆不同日期的有效請求。確認 `Global.Role` / Plant Context 可重用，但每筆請求欄位與結果都取自重新建立的 `Topic.*` 值。

## 練習 7 - 選做：比較明確確認後的 Outlook 寄送

1. 新增 **Office 365 Outlook** > **Send an email (V2)**，設為 **Only when referenced by topics or agents**。`To` 固定為講師核實的信箱，不讓模型填值。
2. 在卡片下方，每次執行都以獨立 Topic 變數儲存：

   ```powerfx
   "[Leave pre-check] " & Text(Topic.StartDate, "yyyy-mm-dd")
   ```

   存入 `Topic.LeaveEmailSubject`；以下存入 `Topic.LeaveEmailBody`：

   ```powerfx
   "Leave pre-check; no approval has been granted." & Char(10) &
   "Role: " & Text(Global.Role) & Char(10) &
   "Shift: " & Text(Topic.ShiftType) & Char(10) &
   "Dates: " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " &
       Text(Topic.EndDate, "yyyy-mm-dd") & Char(10) &
   Topic.RestrictionResult & Char(10) & Topic.NoticeResult
   ```

3. 顯示固定信箱並以 Boolean 問題確認。只在 **Yes** 分支用 `Topic.LeaveEmailSubject` 與 `Topic.LeaveEmailBody` 綁定 Outlook；**No** 或空白不呼叫任何 Tool。
4. 分別在新工作階段測試 **No** 與 **Yes**。只有 Connector 結果加上已檢查的信箱才算確認送達。

## 繼續下一個 Lab

保留 `EV Launch Operations Agent`、兩個 Topics、三個 Entities 與 HR 檔案。本 Lab 結束不要刪除任何項目；Lab 03 會在同一代理程式加入 1,500 筆零件目錄與營運文件。
