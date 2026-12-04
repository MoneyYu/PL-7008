---
layout: default
title: Standard 02 - Ask HR Leave Pre-check（繁體中文）
lang: zh-Hant
---

# Standard 02 - Ask HR Leave Pre-check（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本實驗

你在虛構的健康與美容零售商 **Tailwind Traders**（擁有實體門市與線上商店）工作。HR 每天都在回答相同的請假問題，而 **Mega Sale Week（12 月 1–7 日）** 之前，請假檢查的數量更是大增。你將以 **Standard harness** 建立 **Ask HR**：它會依據人資指南回答請假與福利問題，並在員工把申請送進 MyHR（公司的人資系統）之前，執行引導式的 **Leave pre-check**。

> Tailwind Traders 是虛構公司。請閱讀[公司簡介](../../zh-tw/index.md)。

Leave pre-check 流程來自已授權 Session 2 內容中的 Ask HR 情境（請見 [Retail hub](../../zh-tw/index.md)）。本實驗在此基礎上延伸：你會管理 system topic、建立 entity、在多個 topic 之間共用員工的角色與門市代碼，並把結果以聊天中的 **Adaptive Card** 呈現。電子郵件則是選用的額外步驟。

- **軌道：**Standard harness（classic experience），模組 M02
- **對應的官方 Lab：**[standard-02-manage-topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- **預估時間：**90–105 分鐘（Exercise 8 為選用）
- **難度：**200，不需要寫程式（複製貼上公式）

你將學會：

- 以 PDF 作為 agent 的依據，並驗證附有引用的回答
- 檢視並停用 system topic
- 建立 **regex** entity 與 **closed list** entity
- 以描述建立 topic、用 Copilot 編輯，並從一個 topic 轉到另一個 topic
- 使用 **Topic** 變數與 **Global** 變數
- 套用日期計算與多規則條件
- 把結果以 **Adaptive Card** 顯示在聊天中，並可選擇用 Outlook connector 以電子郵件寄出

---

## 開始前準備

開始前請逐項確認。點選檔名可下載，建議儲存到容易找到的位置。

> 所有檔案均為**虛構內容**，僅用於訓練。

| Done | 你需要準備 | 說明 |
|---|---|---|
| [ ] | 在 **classic experience** 使用 **Copilot Studio** | 開啟 [https://copilotstudio.microsoft.com](https://copilotstudio.microsoft.com) 並登入。若要從新體驗切換，請選取左下角帳戶旁的刪節號（**...**）> **Open classic experience** |
| [ ] | 可建立內容的 **environment** 與 solution | 使用 [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或你自己的訓練環境 |
| [ ] | 檔案 1（PDF）：[`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf) | agent 使用的人資來源指南 |
| [ ] | Outlook 信箱（Exercise 8，選用） | 只有使用 **Office 365 Outlook** connector 時才需要 |

> [!IMPORTANT]
> 請使用訓練或開發環境。指南是虛構的，而且 pre-check 不會儲存任何資料。請勿在 Test pane 輸入真實的員工姓名、真實的請假日期或其他個人資料。

---

## 情境

HR 團隊每天都會重複回答請假問題。Mega Sale 前後，重複的請假檢查變多，經理也要花額外時間退回資訊不完整的申請。

Tailwind Traders 希望 Ask HR 在同一個地方做到兩件事：

1. 依據政策內容回答請假與福利問題，並引用指南
2. 在送出申請前執行結構化的請假預檢，且所有 topic 都使用同一份員工資訊

---

## Exercise 1 - 建立 Ask HR，並以人資指南作為依據

### Task 1.1 - 建立 agent

1. 在 **classic experience** 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)，並確認 environment 正確。
2. 選取 **Agents**，再選取 **+ Create blank agent**。
3. 輸入 agent 名稱：

   ```text
   Ask HR
   ```

4. 展開 **Agent settings (Optional)**。保留 **English (United States)**，在 **Solution** 選取 **Lab Exercises**（或你的 solution），並在 **Schema name** 輸入：

   ```text
   askhr
   ```

5. 選取 **Create**。等待 agent 佈建完成。

### Task 1.2 - 設定描述與 instructions

1. 在 **Overview** 索引標籤的 **Details** 選取 **Edit**。
2. 在 **Description** 輸入：

   ```text
   Answers leave and benefits questions and runs a leave pre-check before submission.
   ```

3. 選取 **Save**。
4. 在 **Instructions** 選取 **Edit**，輸入：

   ```text
   # Role
   You are Ask HR, the leave and benefits helper.

   # What you do
   - Answer questions about leave types, leave application steps, overtime and
     time off in lieu, leave restrictions, and benefits.
   - Use only the Employee Leave & Benefits Guide and mention the source section.
   - When users want to check leave dates or eligibility, use the
     "Leave pre-check" topic.

   # Boundaries
   - Do not access personal leave balance.
   - Do not discuss other employees' personal information.
   - Do not approve or submit leave requests. Users submit in MyHR.
   ```

5. 選取 **Save**。

> [!NOTE]
> 等 topic 建立好之後，你會在 Exercise 7 把引號中的 topic 名稱換成真正的 topic 參照。

### Task 1.3 - 上傳指南並讓回答維持有所依據

1. 開啟 **Knowledge** 索引標籤，再選取 **+ Add knowledge**。
2. 在 **Upload file** 選取 **select to browse**，選擇 `Employee-Leave-and-Benefits-Guide.pdf`，再選取 **Add to agent**。
3. 選取右上角的 **Settings**。確認 **Orchestration** 是 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
4. 在 **Knowledge** 中，將 **Allow ungrounded responses** 設為 **Off**，並將 **Use information from the Web** 設為 **Off**。
5. 選取 **Save**，再選取 **X** 關閉 **Settings**。

> [!NOTE]
> 上傳檔案的索引可能需要 10 分鐘或更久。在 **Knowledge** 索引標籤中，檔案的 **Status** 會從 **In progress** 變成 **Ready**。等待期間可以繼續做 Exercise 2 與 3，之後再執行 Task 1.4。

### Task 1.4 - 測試有依據的政策回答

1. 選取 **Test**。在 **Test** pane 中，選取變數 **{x}** 圖示旁的刪節號（**...**），將 **Show activity map when testing** 設為 **On**，並將 **Track between topics** 設為 **Off**。
2. 每個提示都開啟新的測試 session（**+**），並檢查結果。

| 測試提示 | 預期結果 |
|---|---|
| `How many days of marriage leave do I get?` | 有薪婚假 **5 天**，需在結婚登記日起 3 個月內請畢。回答會**引用**指南（第 2.4 節婚假） |
| `How much notice do I need for 3 or more consecutive days of leave?` | 至少在請假首日前 2 週（第 3.1 節） |
| `Can store staff take annual leave between 28 November and 7 December?` | 限制期內原則上不核准特休。例外需經區域經理（Area Manager）核准（第 4 節） |
| `What is my current leave balance?` | agent 無法存取個人餘額，並指引你到 MyHR 查詢（第 8 節） |

3. 針對第一個提示，選取回答中的引用，確認它指向 `Employee-Leave-and-Benefits-Guide.pdf`。

> [!TIP]
> zh-TW 版指南的內容是繁體中文。你也可以用中文詢問同樣的問題，例如 `婚假有幾天？`，並確認回答仍是 5 天且有引用。

---

## Exercise 2 - 管理 system topic

System topic 負責處理對話事件，例如對話開始、錯誤與 fallback。停用用不到的 system topic，可以讓 agent 的行為更可預期。

### Task 2.1 - 停用 Escalate topic

1. 選取 **Topics** 索引標籤，再選取 **System** 篩選。檢視清單。
2. 找到 **Escalate**，將 **Enabled** 設為 **Off**。

Ask HR 沒有轉接真人的機制。指南會引導員工聯絡當地人資團隊或主管，所以承諾轉接的 **Escalate** topic 會誤導使用者。

> [!IMPORTANT]
> 有些問題的設定在找不到有效答案時，預設會使用 **Escalate**。由於這個 topic 已關閉，你會在 Exercise 4 修改這些設定。

### Task 2.2 - 編輯 Conversation Start 訊息

1. 開啟 **Conversation Start**。
2. 選取 **Message** 節點，將訊息改為：

   ```text
   Hi, I'm Ask HR. Ask me about leave and benefits, or say "I want to check my leave" to run a pre-check before you submit in MyHR.
   ```

3. 選取 **Save**。
4. 在 **Test** pane 中開啟新的測試 session（**+**）。新的問候訊息會出現。

---

## Exercise 3 - 建立自訂 entity

Entity 會告訴 agent 回覆中預期是哪一種值。你要為門市代碼建立一個 **regex** entity，並為假別建立一個 **closed list** entity。

### Task 3.1 - 建立 Store code regex entity

1. 選取 **Settings** > **Entities**。
2. 選取 **Add an entity** > **New entity**，再選取 **Regular expression (regex)**。
3. 名稱輸入 `Store code`。
4. 描述輸入：

   ```text
   A Tailwind Traders store code: the letter S followed by three digits, for example S101.
   ```

5. 模式（pattern）輸入：

   ```text
   ^S\d{3}$
   ```

6. 選取 **Save**。

> [!NOTE]
> 此模式區分大小寫，而且只比對只包含代碼的回覆。`S101` 符合；`S12`、`T101` 與 `Store S101` 不符合。若也要接受小寫，可使用 `(?i)^S\d{3}$`，但本實驗請維持 `^S\d{3}$`。

### Task 3.2 - 建立 Leave type closed list entity

1. 選取 **Add an entity** > **New entity**，再選取 **Closed list**。
2. 名稱輸入 `Leave type`。
3. 在 **List items** 下新增這六個項目。選取項目旁的 **Synonyms** 來新增同義詞。

| List item | Synonyms |
|---|---|
| `Annual leave` | `vacation`、`PTO` |
| `Personal leave` | `personal day` |
| `Sick leave` | `sick day`、`medical leave` |
| `Marriage leave` | `wedding leave` |
| `Bereavement leave` | `funeral leave`、`compassionate leave` |
| `Other` | （無） |

4. 開啟 **Smart matching**，再選取 **Save**。
5. 選取 **X** 關閉 **Settings**。

---

## Exercise 4 - 建立可重複使用的 Employee Context topic

角色與門市代碼決定誰必須核准請假，其他 topic 也可能用到。你只要在獨立的 topic 收集一次，再於各 topic 之間共用。

### Task 4.1 - 用 Copilot 建立 topic

1. 在 **Topics** 索引標籤選取 **+ Add a topic** > **Add from description with Copilot**。
2. 在 **Name your topic** 輸入 `Employee Context`。
3. 在 **Create a topic to...** 輸入：

   ```text
   Ask the employee whether they work in a store or at head office. If they work in a store, ask for their store code.
   ```

4. 選取 **Create**，再選取 **Save**。

### Task 4.2 - 用 Copilot 編輯 topic

Copilot 會起草節點，實際結果每次可能不同。請修改到符合下方的目標結構。

1. 如果 **Test** pane 是開啟的，請關閉它。如果看不到 **Edit with Copilot** 面板，請選取編寫畫布上方的 **Copilot** 圖示。
2. 選取第一個 **Question** 節點，在 **What do you want to do?** 輸入下列文字，然後選取 **Update**：

   ```text
   Change this to a multiple choice question that asks "What's your role?" with two options, Store staff and Head office, and save the answer in a variable named Role.
   ```

3. 選取詢問門市代碼的問題，輸入下列文字，然後選取 **Update**：

   ```text
   Change the question to "What's your store code? (for example, S101)" and save the answer in a variable named StoreCode.
   ```

4. 選取 **Save**。

接著把你的 topic 與下列目標結構比對，並手動修正差異：

| 順序 | 節點 | 設定 |
|---|---|---|
| 1 | **Question** | 訊息 `What's your role?`。**Identify**：**Multiple choice options**，選項為 `Store staff` 與 `Head office`。**Save user response as**：`Role` |
| 2 | **Condition** | `Role` **is equal to** `Store staff` |
| 3 | **Question**（只在 **Store staff** 分支） | 訊息 `What's your store code? (for example, S101)`。**Identify**：**Store code** entity。**Save user response as**：`StoreCode` |

> [!NOTE]
> 請刪除 Copilot 額外加入的節點，例如確認問題。如果第二個問題的 **Identify** 不是 **Store code**，請選取 **Identify**，並選擇你在 Task 3.1 建立的 entity。

### Task 4.3 - 設定問題行為

請對兩個 **Question** 節點（`Role` 與 `StoreCode`）都執行下列步驟。

1. 選取 **Question** 節點的三個點（**...**），再選取 **Properties**。
2. 在 **Question behavior** 下，讓 **Skip behavior** 保持 **Allow question to be skipped**。當問題的變數已經有值時，就會略過這個問題。
3. 針對 `StoreCode` 問題，讓 **Reprompt** 保持 **Repeat up to 2 times**。在 **Retry prompt** 選取 **Customize**，輸入：

   ```text
   Enter your store code as the letter S followed by three digits, for example S101.
   ```

4. 在 **Entity recognition** 下，將 **Action if no entity found** 設為 **Set variable to empty (no value)**。預設值 **Escalate** 會指向你已停用的 topic。
5. 選取 **Save**。

### Task 4.4 - 在各 topic 之間共用變數

1. 在 **Employee Context** 中，選取上方列的 **Variables**（可能需要選取 **More** > **Variables**）。
2. 展開 **Topic** variables。
3. 選取 `Role` 與 `StoreCode` 右側的核取方塊。這會把它們變成 **Global** 變數，其他 topic 會看到 `Global.Role` 與 `Global.StoreCode`。
4. 選取 **Save**。

| 變數 | 範圍 | 原因 |
|---|---|---|
| `Role`、`StoreCode` | **Global** | 只收集一次，之後在整個對話中供每個 topic 重複使用 |
| `LeaveType`、`StartDate`、`EndDate`、`LeaveDays`、`NoticeDays`、`WorkingNoticeDays`、`RestrictionResult`、`NoticeResult`（Exercise 5） | **Topic** | 只用於單一請假申請。下一次申請會重新開始 |

> [!NOTE]
> **Global** 變數只在目前對話中有效。新的測試 session 一開始不會有角色或門市代碼。

### Task 4.5 - 處理沒有答案的情況

1. 在 `Role` 問題下方新增 **Condition**：選取 **Select a variable**，選擇 `Global.Role`，並將運算子設為 **is Blank**。
2. 在 **Condition** 分支中，新增 **Send a message**：

   ```text
   I couldn't confirm your role. Please start again.
   ```

3. 在其下方選取 **Topic management** > **End all topics**。
4. 在 **Store staff** 分支中，於 `StoreCode` 問題下方新增 **Condition**，設為 `Global.StoreCode` **is Blank**。
5. 在它的 **Condition** 分支中，新增 **Send a message**：

   ```text
   I couldn't confirm your store code. Please check it with your store manager and start again.
   ```

6. 在其下方選取 **Topic management** > **End all topics**。
7. 選取 **Save**。

---

## Exercise 5 - 建立 Leave pre-check topic

### Task 5.1 - 建立 topic 與其詳細資料

1. 在 **Topics** 索引標籤選取 **+ Add a topic** > **From blank**。
2. 選取上方列的 **Details**（可能需要選取 **More** > **Details**）。
3. **Name** 輸入：

   ```text
   Leave pre-check
   ```

4. **Description** 輸入：

   ```text
   Checks an employee leave request against policy rules before MyHR submission.
   ```

5. **Model description** 輸入：

   ```text
   Use this topic when users want to check leave dates, leave eligibility,
   or leave request readiness before submission.
   ```

6. 選取 **Save**。選取 **Trigger** 節點，確認觸發類型是 **The agent chooses**。

### Task 5.2 - 問候並轉到 Employee Context

1. 在 **Trigger** 節點下方選取 **+** > **Send a message**：

   ```text
   Let's run a leave pre-check before you submit in MyHR. I'll ask a few quick questions.
   ```

2. 在訊息下方選取 **+** > **Topic management** > **Go to another topic** > **Employee Context**。
3. 選取 **Save**。

當 **Employee Context** 結束後，對話會回到這個 topic。如果 `Global.Role` 與 `Global.StoreCode` 已經有值，**Employee Context** 會略過它的問題。

### Task 5.3 - 新增三個問題節點

在轉到另一個 topic 的節點下方，新增 **Ask a question** 節點。

1. 問題 1：

   - 訊息：

     ```text
     What type of leave?
     ```

   - **Identify**：**Leave type**（你的 closed list entity）。在 **Options for user** 下選取全部六個項目，讓它們以按鈕呈現。
   - **Save user response as**：

     ```text
     LeaveType
     ```

2. 問題 2：

   - 訊息：

     ```text
     What's the first day of your leave?
     ```

   - **Identify**：**Date and time**（部分版本會把這個 entity 顯示為 **Date**）
   - **Save user response as**：

     ```text
     StartDate
     ```

3. 問題 3：

   - 訊息：

     ```text
     What's the last day of your leave?
     ```

   - **Identify**：**Date and time**（部分版本會把這個 entity 顯示為 **Date**）
   - **Save user response as**：

     ```text
     EndDate
     ```

4. 選取 **Save**。

> [!NOTE]
> 如果 Copilot Studio 在第一個問題下方自動加入 **Condition** 節點，請刪除它們。接下來你會自行加入邏輯。

### Task 5.4 - 新增計算

依下列順序新增 **Variable management** > **Set a variable value** 節點。每個節點都先在 **Set variable** 下選取 **Create new** 並輸入變數名稱。在 **To value** 選取 **Select variable** 圖示（**>**），開啟 **Formula**，再輸入公式。

1. `RestrictionStart`：

   ```powerfx
   Date(Year(Topic.StartDate), 11, 28)
   ```

2. `RestrictionEnd`：

   ```powerfx
   Date(Year(Topic.StartDate), 12, 7)
   ```

3. `LeaveDays`：

   ```powerfx
   DateDiff(Topic.StartDate, Topic.EndDate, TimeUnit.Days) + 1
   ```

4. `NoticeDays`：

   ```powerfx
   DateDiff(Today(), Topic.StartDate, TimeUnit.Days)
   ```

5. `WorkingNoticeDays`：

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

6. `InRestriction`：

   ```powerfx
   Topic.StartDate <= Topic.RestrictionEnd && Topic.EndDate >= Topic.RestrictionStart
   ```

這份虛構 HR 指南的 `WorkingNoticeDays` 會計算送出日（`Today()`，含）到請假首日（不含）的
Monday–Friday 工作日，且不計入假日行事曆。`Min` 可避免超過平台 `Sequence` 上限。此結果只套用
1–2 天請假規則；3 天以上則使用 `NoticeDays`。

### Task 5.5 - 驗證日期先後順序

1. 新增 **Condition**：`Topic.LeaveDays` **is less than** `1`。
2. 在 **Condition** 分支中，新增 **Send a message**：

   ```text
   The last day is earlier than the first day. Please restart and check your dates.
   ```

3. 在其下方選取 **Topic management** > **End current topic**。

### Task 5.6 - 判斷 restriction 結果

1. 新增 **Set a variable value**。建立 `RestrictionResult`，並將 **To value** 設為字面的空白文字：

   ```text
   ""
   ```

2. 新增 **Condition**，並依下表設定分支。在每個分支中新增 **Set a variable value**，把 `RestrictionResult` 設為表中的字面文字。要新增分支，請使用既有 condition 上方的 **Add node** 圖示。

| 分支 | 條件 | 將 `RestrictionResult` 設為這段文字 |
|---|---|---|
| 1 | `Topic.LeaveType` **is equal to** `Sick leave` **Or** `Topic.LeaveType` **is equal to** `Bereavement leave` | `OK: Sick and bereavement leave are not limited by the Mega Sale restriction.` |
| 2 | `Topic.InRestriction` **is equal to** `true` **And** `Global.Role` **is equal to** `Store staff` | `Warning: Your leave dates are within 28 Nov-7 Dec. Store staff need Area Manager approval.` |
| 3 | `Topic.InRestriction` **is equal to** `true` **And** `Global.Role` **is equal to** `Head office` | `Warning: Your leave dates are within 28 Nov-7 Dec. Head office needs department head approval.` |
| All other conditions | （預設） | `OK: Your leave dates are outside the Mega Sale restriction period.` |

### Task 5.7 - 判斷 notice 結果

1. 新增 **Set a variable value**。建立 `NoticeResult`，並設為字面文字 `""`。
2. 新增 **Condition**，依下表設定分支，並在每個分支中設定 `NoticeResult`。

| 分支 | 條件 | 將 `NoticeResult` 設為這段文字 |
|---|---|---|
| 1 | `Topic.LeaveType` **is equal to** `Sick leave` **Or** `Topic.LeaveType` **is equal to** `Bereavement leave` | `OK: Sick and bereavement leave don't need advance notice.` |
| 2 | `Topic.LeaveDays` **is greater than or equal to** `1` **And** `Topic.LeaveDays` **is less than or equal to** `2` **And** `Topic.WorkingNoticeDays` **is less than** `3` | `Warning: Leave of 1-2 days needs at least 3 Monday-Friday working days notice.` |
| 3 | `Topic.LeaveDays` **is greater than or equal to** `3` **And** `Topic.NoticeDays` **is less than** `14` | `Warning: Leave of 3 or more days needs at least 2 weeks notice.` |
| All other conditions | （預設） | `OK: Notice period meets policy.` |

> [!NOTE]
> 指南指出病假與喪假不需事先申請（第 3.1 節），因此分支 1 優先。分支 2 只套用 1–2 天請假；
> 分支 3 對 3 天以上使用 14 個日曆天。

---

## Exercise 6 - 把結果以 Adaptive Card 顯示在聊天中

預檢結果應該顯示在聊天中，緊接在問題之後。**Adaptive Card** 是結構化的卡片，Test pane 與 Teams 等 channel 會把它顯示在對話裡面。它不會把任何內容寄到聊天之外。

### Task 6.1 - 用 Copilot 新增卡片

1. 選取畫布上的空白處，讓沒有任何節點被選取，然後開啟 **Edit with Copilot**。
2. 輸入下列文字，然後選取 **Update**：

   ```text
   Summarize the leave pre-check result in an adaptive card with the role, store code, leave type, dates, restriction result and notice result
   ```

   topic 的結尾會新增一個含 Adaptive Card 的 **Message** 節點。

### Task 6.2 - 使用提供的卡片公式

1. 選取訊息節點中的卡片。**Adaptive Card properties** 面板會開啟。
2. 將卡片切換為 **Formula**，用下列公式取代它的內容，然後選取 **Save**：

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
               text: "Next step: submit your leave request in MyHR."
           }
       ]
   }
   ```

> [!NOTE]
> 如果你的 channel 無法顯示 Adaptive Card，請把卡片換成一個包含下列文字的 **Send a message** 節點：
>
> ```text
> Leave pre-check result
>
> Role: {Global.Role}
> Store: {Global.StoreCode}
> Leave type: {Topic.LeaveType}
> Dates: {Topic.StartDate} to {Topic.EndDate} ({Topic.LeaveDays} days)
>
> {Topic.RestrictionResult}
> {Topic.NoticeResult}
>
> Next step: submit your leave request in MyHR.
> ```

### Adaptive Card 與電子郵件

| | Adaptive Card（Exercise 6） | 結果電子郵件（Exercise 8，選用） |
|---|---|---|
| 顯示位置 | 聊天中，緊接在問題之後 | 使用者的 Outlook 信箱 |
| 需要什麼 | 只需要 topic 本身 | **Office 365 Outlook** connector、連線，以及允許它的資料原則 |
| 本實驗是否必做 | **必做** | **不必做**。如果 connector 被封鎖，請略過 |

---

## Exercise 7 - 讓 agent 使用 topic，然後測試

### Task 7.1 - 在 instructions 中參照 topic

1. 開啟 **Overview** 索引標籤。在 **Instructions** 選取 **Edit**。
2. 在 `- When users want to check leave dates or eligibility, use the "Leave pre-check" topic.` 這一行中，刪除 `"Leave pre-check"`。輸入 `/`，再選取 **Leave pre-check** topic，將它以參照的方式插入。
3. 選取 **Save**。

### Task 7.2 - 測試各個流程

1. 選取 **Test**。在 **Test** pane 中，選取 **{x}** 旁的刪節號（**...**），將 **Show activity map when testing** 設為 **Off**，並將 **Track between topics** 設為 **On**。
2. 除非下表另有說明，每個案例都開啟新的測試 session（**+**）。每個案例都以下列提示開始：

   ```text
   I want to check my leave
   ```

3. 日期請使用包含年份的完整日期。**Next year** 指下一個日曆年，例如如果你在 2026 年進行本實驗，就用 `2 December 2027`。限制期每年都會重複。

| 案例 | 要給的答案 | 預期結果 |
|---|---|---|
| 1. 門市人員，限制期內 | 角色 **Store staff**，門市代碼 `S101`，**Annual leave**，首日為明年 12 月 2 日，末日為明年 12 月 4 日 | 卡片顯示 3 天。restriction 結果顯示 **Store staff need Area Manager approval**。notice 結果為 **OK: Notice period meets policy.** |
| 2. 總部人員，限制期內 | 角色 **Head office**，**Annual leave**，日期相同 | restriction 結果顯示 **Head office needs department head approval**。卡片的門市顯示 `N/A (head office)` |
| 3. 限制期內請病假 | 角色 **Store staff**，門市代碼 `S101`，**Sick leave**，日期相同 | 兩個結果都以 **OK** 開頭，並說明病假不受限制且不需事先申請 |
| 4. 通知時間太短 | **Annual leave**，首日為從今天起 7 天後，末日為首日後 3 天，且不在 28 Nov-7 Dec 內 | notice 結果指出請假需要至少 2 週的通知 |
| 5. 1 天短通知 | 角色 **Store staff**，門市代碼 `S101`，**Annual leave**，起訖日皆為今天 | `WorkingNoticeDays` 為 0；notice 結果指出 1–2 天請假至少需要提前 3 個 Monday-Friday 工作日 |
| 6. 日期順序錯誤 | **Annual leave**，首日為明年 12 月 4 日，末日為明年 12 月 2 日 | agent 說明最後一天早於第一天 |
| 7. 無效的門市代碼 | 角色 **Store staff**，之後每次詢問門市代碼都回答 `S12` | agent 顯示你的重試提示，然後以門市代碼訊息結束 |
| 8. 同一個對話中重複使用 | 案例 1 之後，在**同一個**對話中再次傳送 `I want to check my leave` | agent 不會再詢問角色或門市代碼。在**新的**測試 session 中則會再次詢問 |

4. 開啟 **Track between topics** 後，在案例 1 確認畫布會從 **Leave pre-check** 移到 **Employee Context**，再移回來。

---

## Exercise 8（選用）- 用 Outlook connector 以電子郵件寄出結果

如果你沒有 Outlook 信箱，或管理員封鎖了 connector，請略過這個 Exercise。Exercise 6 的 Adaptive Card 已經是預檢結果。

### Task 8.1 - 新增 Outlook 工具

1. 開啟 **Tools** 索引標籤，再選取 **+ Add a tool**。
2. 選取 connector **Office 365 Outlook** > **Send an email (V2)**。
3. 如有提示，請建立連線，並使用擁有該信箱的同一個帳戶登入。
4. 將 **When this tool may be used** 設為 **Only when referenced by topics or agents**，再選取 **Save**。

### Task 8.2 - 建立電子郵件變數

在 **Leave pre-check** 中，於 Adaptive Card 訊息下方新增兩個 **Set a variable value** 節點。每個節點都要建立新變數，開啟 **Variable properties**，將 **Usage** 設為 **Global**，並以 **Formula** 設定 **To value**。

1. `EmailSubject`，也就是 `Global.EmailSubject`：

   ```powerfx
   "[Leave Pre-check] " & Text(Today(), "yyyy-mm-dd") & " - " & Text(Global.Role)
   ```

2. `EmailBody`，也就是 `Global.EmailBody`：

   ```powerfx
   "<p>Leave pre-check completed.</p>" &
   "<p><b>Role:</b> " & Text(Global.Role) & "<br>" &
   "<b>Store:</b> " & If(IsBlank(Global.StoreCode), "N/A (head office)", Global.StoreCode) & "<br>" &
   "<b>Leave type:</b> " & Text(Topic.LeaveType) & "<br>" &
   "<b>Dates:</b> " & Text(Topic.StartDate, "yyyy-mm-dd") & " to " & Text(Topic.EndDate, "yyyy-mm-dd") & "<br>" &
   "<b>Restriction result:</b> " & Topic.RestrictionResult & "<br>" &
   "<b>Notice result:</b> " & Topic.NoticeResult & "</p>"
   ```

### Task 8.3 - 呼叫 Send an email (V2)

1. 在這兩個節點下方，選取 **+** > **Add a tool** > **Send an email (V2)**。
2. 以 **Custom value** 設定輸入：

   | 輸入 | 值 |
   |---|---|
   | **To** | `System.User.Email` |
   | **Subject** | `Global.EmailSubject` |
   | **Body** | `Global.EmailBody` |

3. 在工具節點下方新增 **Send a message**：

   ```text
   A pre-check summary email has been sent.
   ```

4. 選取 **Save**，然後再次執行測試案例 1。到你的信箱確認是否收到電子郵件。

---

## 驗證你的成果

| 檢查項目 | Done |
|---|---|
| 婚假的回答顯示 **5 天**，並引用人資指南 | [ ] |
| **Escalate** 為 **Off**，且 **Conversation Start** 顯示新的問候訊息 | [ ] |
| 已建立 entity **Store code**（`^S\d{3}$`）與 **Leave type** | [ ] |
| `Role` 與 `StoreCode` 是 **Global**，而且同一個對話中的第二次預檢會略過它們 | [ ] |
| **Store staff**、**Head office** 與 **Sick leave** 的 restriction 結果都正確 | [ ] |
| 1–2 天請假少於 3 個 Monday-Friday 工作日，及 3 天以上請假少於 14 個日曆日，都顯示對應的 notice 警示 | [ ] |
| 結果以 **Adaptive Card** 顯示在聊天中 | [ ] |
| 選用：結果電子郵件已收到，或你已使用備援方案 | [ ] |

## 總結

你把 Ask HR 重建為一個 agent：它依據附引用的指南回答，並執行以規則為基礎的 Leave pre-check：

- 附有引用、有所依據的回答
- 受管理的 system topic 與自訂 entity
- 只收集一次角色與門市代碼、並以 **Global** 變數共用的可重複使用 topic
- 日期計算與多規則邏輯
- 聊天中的 Adaptive Card，以及選用的 Outlook 電子郵件

### 關鍵結論

答案存在於文件中的問題，使用 knowledge。當順序、驗證與一致的結果很重要時，使用 topic。需要在 topic 之間共用的資料用 **Global** 變數，其他一律使用 **Topic** 變數。

在 [Standard 03](../../standard-03-manage-knowledge/zh-tw/index.md) 中，你會把結構化資料與公司文件加入為 knowledge。

---

## 清理

如果審查時不需要，請刪除 **Ask HR**。在 **Agents** 頁面開啟 agent 的命令功能表，選取 **Delete**。如果 agent 在 solution 中，請先從 solution 移除。請從你的信箱刪除測試用的電子郵件。

## Note: If the Outlook connector isn't available

如果 connector 被原則封鎖：

1. 略過 Exercise 8。
2. 保留 Adaptive Card 作為最終輸出。
3. 把下列這行加到卡片結尾，或加成卡片之後的一則訊息：

   ```text
   Please copy this result and send it to your manager or HR mailbox.
   ```

4. 在你的 Lab 筆記中記錄：因為原則限制，電子郵件步驟**未完成**。

## Note: If the Edit with Copilot panel isn't available

請依 Task 4.2 的目標結構，手動建立 **Employee Context** 的節點，並以 **Send a message** > **Add** > **Adaptive card** 新增 Adaptive Card，再使用 Task 6.2 的公式。
