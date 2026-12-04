---
layout: default
title: Standard 02 - Ask HR — EV Plant Leave Pre-check（繁體中文）
lang: zh-Hant
---

# Standard 02 - Ask HR — EV Plant Leave Pre-check（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於此 Lab

為虛構的 **Tailwind Traders Automotive Manufacturing BU** 建立 **Ask HR — EV Plant Leave Pre-check**。提供附引用的人資政策解答，轉至收集員工情境的主題，計算提前通知天數並檢查量產爬坡期間的限制，最後在聊天中顯示可重現的 Adaptive Card。也可以選做 Outlook 練習，比較聊天訊息和經確認才寄出的電子郵件。

- **軌道：** Standard harness、Copilot Studio classic experience，模組 M02
- **官方 Lab：** [standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **預估時間：** 85–105 分鐘，另有選做的 Outlook 練習

> [!IMPORTANT]
> 使用虛構角色與日期。請勿輸入真實姓名、識別碼、個人假別餘額、請假紀錄、醫療細節或生產資料。預檢不代表核准、送出申請、法律指引或廠區作業決策。實際請假須依核准的人資流程辦理。

## 開始前

- 使用 Microsoft Entra 工作或學校帳戶、符合資格的 [Copilot Studio 授權或試用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、classic experience 的 **Standard harness**，以及 **Lab Exercises** 解決方案或核准的同等解決方案。試用版支援 **Test**，但不能發佈。
- 下載 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf)。確認允許使用檔案知識來源、自訂實體、主題及 Adaptive Card。選做的寄信步驟需要確認無誤的訓練信箱與允許使用的 Outlook 連線。
- 每次編輯設定後都要選取 **Save**；每次儲存後，先開啟新的 **Test** 工作階段再驗證。此 Lab 使用 **Test**，不使用外部發佈管道。

## 訓練政策

| 來源 | 規則 |
|---|---|
| 指南 §2 · 日班／夜班 | 以班次**開始**日期為準，跨夜班次也一樣。3 月 21 日開始、3 月 22 日結束的夜班，算 3 月 21 日的班次。 |
| 指南 §3 · 婚假 | 結婚登記後 3 個月內可請 **5 天有薪婚假**。不要收集登記資料。 |
| 指南 §4 · 提前通知 | **請假 1–2 天：**至少提前 **3 個週一至週五工作日**。**連續請假 3 天以上：**至少提前 **14 個日曆天**。病假與喪假免受上述提前通知規則限制。 |
| 指南 §5 · 量產爬坡請假限制 | **3 月 12–21 日（含首尾）**涵蓋 3 月 12–14 日試產線凍結與換線期，以及 3 月 15–21 日 Model Launch Ramp Week。只有預先規劃的**特休或事假**須額外檢查。 |
| 指南 §5 · Shop Floor | 預先規劃的特休或事假若與限制期間重疊，必須由 **Production Manager 和 HR 共同核准**。 |
| 指南 §5 · HQ / Vehicle Engineering | 預先規劃的特休或事假若與限制期間重疊，且員工支援量產爬坡，必須由 **Director** 核准。只有明確回答 `No` 才走**一般主管**核准流程。沒有回答時停止，不可推定為 `No`。 |
| 指南 §5 · 限制期間以外 | 在限制期間外的預先規劃特休或事假，走**一般主管**核准流程。 |
| 指南 §6 · 權限界線 | 預檢絕不授予核准。 |

## 練習 1 - 建立代理程式並測試附引用的回答

1. 在 classic [Copilot Studio](https://copilotstudio.microsoft.com/) 中，選取 **Agents** > **+ Create blank agent**。名稱填入 `Ask HR — EV Plant Leave Pre-check`，結構描述名稱填入 `askhrevplant`，主要語言選 **English (United States)**，並使用核准的訓練解決方案。選取 **Create**。
2. 在 **Overview** 將描述設為 `Explains fictional EV plant leave policy and pre-checks leave dates, notices, and approval paths.` 並儲存。在 **Instructions** 輸入：

   ```text
   You are Ask HR — EV Plant Leave Pre-check for Tailwind Traders Automotive Manufacturing.
   Use Employee-Leave-and-Benefits-Guide.pdf for policy answers; cite the section and document.
   For an actual training pre-check, use EV Plant Leave pre-check. Ask only for missing context.
   Do not guess role, shift start, dates, PlantCode, PlantStationCode, or Launch Ramp support.
   Do not collect personal balances or details, approve or submit leave, or promise a human transfer.
   If a policy answer is not supported, say so and refer the user to the approved HR process.
   ```

3. 選取 **Save**。開啟 **Knowledge** > **+ Add knowledge**，上傳人資指南，選取 **Add to agent**，並等待狀態顯示 **Ready**。在 **Settings** 啟用生成式協調流程，將 **Allow ungrounded responses** 和 **Use information from the Web** 設為 **Off**，再選取 **Save**。
4. 分別在新的 **Test** 工作階段詢問 `How many paid marriage-leave days does the training policy give?`、`What notice is required for 3 consecutive leave days?` 和 `A Night shift starts March 21 and ends March 22. Which date applies?`。預期分別得到 **5 天有薪假**（§3）、**14 個日曆天**（§4）和 **3 月 21 日**（§2）。開啟引用，確認指向實際上傳的 PDF。詢問剩餘假別天數時，不得回覆個人數字。
5. 在 **Topics** > **System** 將 **Escalate** 設為 **Off**，因為此 Lab 不提供轉接真人。開啟 **Conversation Start**，將 **Message** 改為 `Ask about leave policy or say “I want to pre-check my EV plant leave.”`，再選取 **Save**。開啟新工作階段確認問候語。

## 練習 2 - 建立實體與可重複使用的員工情境

1. 在 **Settings** > **Entities** > **Add an entity** 中，建立下列兩個 **Regular expression (regex)** 實體。使用完整且全大寫的識別碼；不可從無效值推定廠區。

   | 實體 | 模式 | 範例 |
   |---|---|---|
   | `PlantCode` | `^(TW-A[1-3]\|TH-A4)$` | `TW-A3` |
   | `PlantStationCode` | `^(TW-A[1-3]\|TH-A4)-[A-Z]+-[0-9]{2}$` | `TW-A3-BAT-01`、`TW-A2-FINAL-01` |

   輸入模式時，不要包含表格為 Markdown 管線符號加上的跳脫字元：

   ```regex
   ^(TW-A[1-3]|TH-A4)$
   ^(TW-A[1-3]|TH-A4)-[A-Z]+-[0-9]{2}$
   ```

   另建一個名為 `LeaveType` 的 **Closed list** 實體，僅包含 `Annual leave`、`Personal leave`、`Marriage leave`、`Sick leave` 和 `Bereavement leave` 五個選項。逐一儲存各實體。
2. 選取 **Topics** > **+ Add a topic** > **Add from description with Copilot**，命名為 `Employee Plant Context`，並輸入：

   ```text
   Ask the employee to choose Shop Floor or HQ / Vehicle Engineering. If Shop Floor,
   ask for an approved PlantCode and a combined PlantStationCode. Reuse confirmed
   role and station values in the same conversation. Do not transfer or approve.
   ```

3. 將產生的主題改成下列結構，移除多餘的節點。三個答案都在 **Variables** 的變數屬性中設為 **Global (any topic can access)**。在 **Question** 屬性中，若已經有值，允許略過提問。找不到符合值時最多重問兩次，然後選取 **Set variable to empty (no value)**。

   | 順序 | 節點 | 設定 |
   |---|---|---|
   | 1 | Question | `Are you Shop Floor or HQ / Vehicle Engineering?` · Multiple choice · `Global.Role` |
   | 2 | Condition | `IsBlank(Global.Role)` → 說明必須提供角色，再執行 **End all topics**。 |
   | 3 | Condition | 用選項選擇器設定 `Role = Shop Floor`。HQ / Vehicle Engineering 走另一條分支，不詢問工站。 |
   | 4 | Shop Floor 提問 | 先問 `What is your PlantCode?`（`TW-A1`、`TW-A2`、`TW-A3`、`TH-A4`），再問 `What is your PlantStationCode?`（例如 `TW-A3-BAT-01`）。使用對應實體，分別儲存為 `Global.PlantCode` 和 `Global.PlantStationCode`。 |
   | 5 | Shop Floor 條件 | 若任一值空白，或工站代碼不是以所選廠區代碼加 `-` 開頭，說明不符或缺少的資料，並執行 **End all topics**。 |

   Shop Floor 條件使用：

   ```powerfx
   IsBlank(Global.PlantCode) || IsBlank(Global.PlantStationCode) ||
   Not(StartsWith(Global.PlantStationCode, Global.PlantCode & "-"))
   ```

   正常結束時，返回呼叫端主題；情境有效時不要執行 **End all topics**。儲存。`Global.` 變數的值只在目前對話中有效。切換角色或廠區時請開啟新工作階段。

## 練習 3 - 建立 EV Plant Leave pre-check 主題

1. 選取 **Topics** > **+ Add a topic** > **From blank**，命名為 `EV Plant Leave pre-check`。將觸發方式設為 **The agent chooses**，描述可填入 `Use for training requests to pre-check leave dates, approval paths or notice before submitting a request.`。
2. 新增訊息 `I will check dates, notice, and the approval path. I cannot approve or submit your request.`，再新增 **Topic management** > **Go to another topic** > `Employee Plant Context`。
3. 從該主題返回後，依下表新增提問和辨識類型。答案維持在 **Topic** 範圍，每次執行都重新提問。有問題未回答時，說明哪個欄位必填，並執行 **End current topic**；不要把空白的日期或選項傳入公式。

   | 問題 | Identify | Topic 變數 |
   |---|---|---|
   | `Which type of leave?` | `LeaveType` 實體 | `Topic.LeaveType` |
   | `Which shift does the first leave date refer to?` | Multiple choice：`Day`、`Night` | `Topic.ShiftType` |
   | `What is your first leave date, using the shift-start date?` | Date | `Topic.StartDate` |
   | `What is your last leave date, using the shift-start date?` | Date | `Topic.EndDate` |
   | `What date will you submit the request?` | Date | `Topic.SubmissionDate` |

   選擇 `Night` 後，提醒使用者填班次開始日期，而不是隔天早上的日期。選取 **Save**。若 `Topic.EndDate < Topic.StartDate`，在計算前顯示 `The end date precedes the start date. Restart with corrected dates.`，並執行 **End current topic**。

### 計算請假天數、提前通知與期間重疊

依下列順序新增 **Set a variable value** 節點。以 **Formula** 輸入變數值，結果變數保留在 **Topic** 範圍。比較選項時，請使用選擇器中的選項，或英文代理程式所顯示的選項文字。

| 變數 | 公式 |
|---|---|
| `Topic.LeaveDays` | `DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1` |
| `Topic.CalendarNoticeDays` | `DateDiff(Topic.SubmissionDate, Topic.StartDate, TimeUnit.Days)` |
| `Topic.RestrictionStart` | `Date(Year(Topic.StartDate) + If(Topic.StartDate > Date(Year(Topic.StartDate), 3, 21), 1, 0), 3, 12)` |
| `Topic.RestrictionEnd` | `Date(Year(Topic.RestrictionStart), 3, 21)` |
| `Topic.InRestriction` | `Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart` |

`RestrictionStart` 選用當年或下一年的 3 月限制期間，避免跨年申請漏掉相關日期。請假天數包含首尾兩天。此練習只把週一至週五算作工作日；從送出日（含）算到第一個請假班次的開始日（不含），不自行推定國定假日或其他假日行事曆。

建立 `Topic.WorkingNoticeDays`：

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

只有請假 1–2 天的通知分支使用此值。`Min` 可避免超過 `Sequence` 的平台上限，又不影響是否達到 3 個工作日門檻的判斷；連續請假 3 天以上則使用完整的日曆天差距。選取 **Save**，並在 **Test** 測試有效的單日請假，以及起訖顛倒的日期。

### 設定限制與提前通知結果

用依序排列的 **Condition** 分支與 **Set a variable value**，將 `Topic.RestrictionResult` 設為對應的文字。以 **Or** 連接特休和事假兩個選項，且只在 `Topic.InRestriction` 為 `true` 時套用額外的核准要求。

| 條件 | 結果或動作 |
|---|---|
| `Sick leave` 或 `Bereavement leave` | `Exempt: the Launch Ramp restriction does not apply; use the normal reporting process.` |
| 其他非特休／事假的類型（此處為 `Marriage leave`） | `The March restriction is for annual and personal leave only; use the normal HR process.` |
| 特休／事假，且 `InRestriction = false` | `Outside March 12–21: standard manager approval applies.` |
| 特休／事假、日期重疊、`Shop Floor` | `Restricted: both Production Manager and HR must approve.` |
| 特休／事假、日期重疊、`HQ / Vehicle Engineering` | 詢問 `Do you support Model Launch Ramp Week?`，選項為 `Yes` 和 `No`。儲存為 `Global.SupportsLaunch`，已有值時允許略過，重問兩次仍無相符答案時設為空白。依下方三條路徑判斷。 |

在 HQ / Vehicle Engineering 的重疊分支中：

1. 新增 **Condition**，公式為 `IsBlank(Global.SupportsLaunch)`。若成立，傳送 `I need an explicit Yes or No about Launch Ramp support. The pre-check cannot determine the approver.`，再執行 **End current topic**。此路徑不顯示卡片、不呼叫 Outlook。
2. 只有回答 `Yes` 時，將 `Topic.RestrictionResult` 設為 `Restricted: Director approval is required.`。
3. 只有明確回答 `No` 時，將 `Topic.RestrictionResult` 設為 `Standard manager approval; no extra Launch Ramp approver.`。若沒有任何可辨識的選項，直接結束，不回傳結果，也不視為 `No`。

接著設定 `Topic.NoticeResult`：

| 條件 | 結果 |
|---|---|
| `Sick leave` 或 `Bereavement leave` | `Exempt: no advance notice is required by this training rule.` |
| `LeaveDays` 為 1–2 且 `WorkingNoticeDays < 3` | `Insufficient notice: 1–2 leave days need at least 3 Monday–Friday working days.` |
| `LeaveDays >= 3` 且 `CalendarNoticeDays < 14` | `Insufficient notice: 3+ consecutive days need at least 14 calendar days.` |
| 其餘情形 | `The stated notice meets the training rule.` |

選取 **Save**。符合提前通知規定或辨識出核准人，都不代表已有任何人核准申請。

## 練習 4 - 顯示 1.5 版 Adaptive Card

1. 在兩項結果之後插入 **Send a message** > **Add** > **Adaptive card**。也可以先用 **Edit with Copilot** 草擬結果卡片，再替換內容。開啟卡片的 **Formula** 編輯器並輸入：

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

2. 選取 **Save**。在代理程式指示中，使用 `/` 選擇器插入真正的主題參照，取代純文字的 `EV Plant Leave pre-check` 主題名稱。儲存後開啟新的測試工作階段，並啟用 **Track between topics**。確認對話會轉至 `Employee Plant Context`，再返回預檢主題。

## 練習 5 - 測試可重現的案例

每一列都開啟新的 **Test** 對話，以 `I want to pre-check my EV plant leave.` 開場。請使用 **2027 年**的固定日期；有效案例也僅限訓練用申請。

| 案例 | 輸入 | 預期結果 |
|---|---|---|
| 量產爬坡期間的 Shop Floor | `TW-A3`、`TW-A3-BAT-01`、`Annual leave`、`Day`、3 月 19–20 日、3 月 12 日送出 | **2 天**；由 Production Manager 和 HR 核准；提前通知充足。 |
| HQ 支援量產爬坡 | `HQ / Vehicle Engineering`、`Personal leave`、`Day`、3 月 19–21 日、3 月 5 日送出、支援選 `Yes` | **3 天**，提前 **14 個日曆天**；須由 Director 核准。 |
| HQ 不支援量產爬坡 | 同上，支援選 `No` | 只需一般主管核准。 |
| 是否支援不明 | 同上，重問後仍無有效 `Yes`／`No` | 空白即停止；不顯示卡片、不提供核准人、不寄信。 |
| 提前通知不足 | `Shop Floor`、`TW-A2`、`TW-A2-FINAL-01`、`Annual leave`、`Day`、3 月 19–20 日、3 月 17 日送出 | 適用同一限制；只提前 **2 個工作日**，須提示不足。 |
| 夜班日期界線 | `Shop Floor`、`TW-A3`、`TW-A3-BAT-01`、`Annual leave`、`Night`、3 月 21 日開始的單日假、3 月 12 日送出 | 雖然班次於 3 月 22 日結束，仍在限制期間內。將起訖日都改為 3 月 22 日再測一次，應走一般主管核准流程。 |
| 病假或喪假 | `Shop Floor`、有效代碼、`Sick leave` 或 `Bereavement leave`、`Day`、3 月 19 日請假並於當日送出 | 不受期間限制，也無須提前通知；不授權。 |
| 無效輸入 | 工站代碼的廠區前綴不符、一再輸入無效廠區代碼，或結束日早於開始日 | 重試／停止，或指出確切不符之處；不提供預檢結果。 |

在同一個有效對話中，以相同角色及廠區重新執行主題，確認會沿用員工情境，但重新收集申請欄位。另驗證婚假問答仍回覆 **5 天有薪假**並引用 §3。

## 練習 6 - 選做：確認後以 Outlook 寄送結果

1. 核對一個確切的訓練信箱地址及連線。在 **Tools** 中新增 **Office 365 Outlook** > **Send an email (V2)**，將 **When this tool may be used** 設為 **Only when referenced by topics or agents**。不要讓 AI 填入 `To`。
2. 在卡片下方設定 `Global.EmailSubject` 和 `Global.EmailBody`，每次執行都重新設定：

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

3. 顯示確切的訓練信箱，並用 Boolean 問題要求確認。只在 **Yes** 分支加入工具，使用 **Custom value** 將 `To` 設為固定且核准的信箱，`Subject` 設為 `Global.EmailSubject`，`Body` 設為 `Global.EmailBody`。在 **No** 或空白分支，傳送 `No email was sent.`，並保留卡片。
4. 儲存後，分別開啟新的工作階段測試 **No** 和 **Yes**。到核准的信箱確認送達；連接器遭封鎖或執行失敗時，不得聲稱已送達。

## 預期成果、替代做法與清理

- 在新的工作階段成功驗證附引用的回答、實體驗證、主題轉向、**Topic** 與 **Global** 範圍、日期計算及各核准路徑。是否支援留白或日期起訖顛倒，都會安全停止。
- 1.5 版卡片會顯示日期和兩項結果，但絕不核准或送出請假申請。如果無法顯示卡片，改用一般 **Send a message** 節點顯示相同值，並將卡片顯示測試記為 **not run**。
- 若無法用 Copilot 產生主題，手動建立列出的節點。若檔案知識遭封鎖，將附引用的問答記為 **not run**，不可捏造引用。若 Outlook 遭封鎖，以卡片結束並告知使用者遵循核准的人資流程，將寄信測試記為 **not run**。
- 保留不含個人資料的驗證證據，之後只移除自己建立且確認無誤的 Lab 代理程式、連接器參照及測試郵件。不要移除共用信箱、解決方案或連線。
