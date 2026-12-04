---
layout: default
title: Standard 04 - Mega Sale Issue & Operations Agent（繁體中文）
lang: zh-Hant
---

# Standard 04 - Mega Sale Issue & Operations Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

**Mega Sale Week** 期間，門市會用電話與聊天通報庫存、結帳、標價及顧客問題。Store Operations 需要一致的欄位、正確的優先序，並把已確認的報告送到核准的通知通道與訓練追蹤表。

本 Lab 以 **Standard harness（classic experience）** 擴充已授權的 `Report a store issue` 情境，建立兩個 workflow：

1. **Notify Mega Sale Operations**：由 agent generative orchestration 選作 agent tool。
2. **Write Store Issue**：由 topic 在確認後明確呼叫，寫入 OneDrive Excel。

- **軌道：**Standard harness，M04
- **官方 Lab：**[Use workflows as tools with the standard harness](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **預估時間：**90–120 分鐘
- **等級：**200

你將練習固定問題採集與 Power Fx 規則、同步 `Respond to the agent`、agent tool、topic 內 `Custom value`、Text / Number / Boolean 參數，以及 Excel Online (Business) 的資料表操作。

> [!IMPORTANT]
> 僅使用訓練或開發環境。所有門市、商品、聯絡方式與報告皆為虛構。通知只可送到核准的訓練 Teams 頻道、自己的測試信箱或 `example.invalid`；不可連到正式營運頻道或信箱。

## 開始前準備

| Done | 所需項目 | 用途 |
|---|---|---|
| [ ] | **Copilot Studio classic experience** | 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/) |
| [ ] | **Lab Exercises** solution 或核准的訓練 solution | 儲存 agent 與 workflow |
| [ ] | [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) | OneDrive 活頁簿，含 `StoreIssuesTable` |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-tw/Mega-Sale-Playbook.pdf) | 促銷政策 knowledge |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-tw/Store-Execution-Guide.docx) | 門市程序 knowledge |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-tw/Mega-Sale-FAQ.docx) | 常見問題 knowledge |
| [ ] | OneDrive for Business 與 Excel Online (Business) | Workflow 2 寫入追蹤表 |
| [ ] | 訓練 Teams 頻道或 Outlook 信箱 | 驗證通知 |

若租用戶政策封鎖 connector，不要繞過。保留聊天中的結果，並將受限步驟記為**未執行**。

---

## Exercise 1 - 建立並 grounding agent

1. 開啟 Copilot Studio；若在新體驗，選取 **Open classic experience**。
2. 確認訓練 environment，選取 **Agents** > **+ Create blank agent**。
3. 建立：

   ```text
   Name: Mega Sale Issue & Operations Agent
   Schema name: megasaleops
   Solution: Lab Exercises
   Language: English (United States)
   ```

4. 在 **Overview** > **Instructions** 輸入：

   ```text
   # Role
   You are Tailwind Traders' Mega Sale operations assistant.

   # What you do
   - Answer store policy questions only from uploaded Mega Sale documents.
   - When a user reports a store issue, use "Report a store issue".
   - Collect store code, issue type, product, and details before summarizing.
   - Use /Notify Mega Sale Operations when notification is requested or Priority is Urgent.
   - Never claim a notification or tracker write succeeded until the tool returns success.

   # Boundaries
   - Do not guess, expose personal data, or send to a production destination.
   ```

5. 選取 **Save**，開新 **Test** 對話。
6. 在 **Knowledge** 上傳三份文件，等待 **Status = Ready**，並關閉 **Allow ungrounded responses**。
7. 儲存後重新測試：

   ```text
   Which items are excluded from the sale discount?
   ```

預期：回答來自上傳文件並指向來源。

---

## Exercise 2 - 建立 Report a store issue topic

1. 開啟 **Topics** > **+ Add a topic** > **From blank**。
2. 名稱與觸發描述設定：

   ```text
   Name: Report a store issue
   Description: Use when a store employee reports stockout, price label, checkout discount, or complaint issues.
   ```

3. 新增開場訊息：

   ```text
   I can help report this store issue. I need four details.
   ```

4. 依序新增問題：

| 問題 | Identify | Variable |
|---|---|---|
| `What is your store code? (for example, S012)` | User's entire response | `StoreCode` |
| `What type of issue is it?` | Multiple choice：`Out of stock`、`Price label error`、`Discount not applied at checkout`、`Customer complaint`、`Other` | `IssueType` |
| `Which product is affected? Enter the product name, or N/A.` | User's entire response | `ProductName` |
| `Describe the issue in one or two sentences.` | User's entire response | `IssueDetails` |

5. 刪除多選題自動建立的 Condition；在下一步加入自訂規則。

### Power Fx 規則與結果

加入 `ReportID`：

```powerfx
"MS-" & Text(Now(), "mmdd-hhmmss")
```

將 `Priority` 初始化為 `Standard`，再加入 Condition：

```powerfx
Or(
  Text(Topic.IssueType) = "Price label error",
  Text(Topic.IssueType) = "Discount not applied at checkout"
)
```

條件成立時設為 `Urgent`；新增訊息：

```text
This issue is urgent because it can change the price a customer pays.
```

最後顯示：

```text
Your report is ready.
Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
Store: {Topic.StoreCode}
Issue type: {Topic.IssueType}
Product: {Topic.ProductName}
Details: {Topic.IssueDetails}
```

選取 **Save**；開新測試對話並輸入：

```text
I need to report a store issue
```

測試資料：`S012`、`Discount not applied at checkout`、`HydraGlow Hydrating Toner 200ml`、`The discount is not applied at checkout.`。

預期：`ReportID` 以 `MS-` 開頭，Priority 為 **Urgent**。

---

## Exercise 3 - 選用直接 Outlook connector

此步驟用來比較直接 connector 與可重複使用的 agent flow。

1. 開啟 **Tools** > **Add a tool**。
2. 選取 **Office 365 Outlook** > **Send an email (V2)**，使用核准的訓練連線。
3. 設 **When this tool may be used** = **Only when referenced by topics or agents**，儲存。
4. 在 `Report a store issue` 新增兩個 **Set a variable value** node，分別使用 `Global.EmailSubject` 與 `Global.EmailBody`。開啟 **Variable properties**，將 **Usage** 設為 **Global**、**To value** 設為 **Formula**。下列 code block 只包含可直接貼入 Formula 欄位的右側 expression，不要把 `Global.Name =` 當成 Formula 一起貼入。

```powerfx
"[Store Issue] " & Topic.ReportID & " - " & Topic.Priority &
" - Store " & Topic.StoreCode
```

```powerfx
"<p>A new store issue has been reported.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>Store:</b> " & Topic.StoreCode & "<br>" &
"<b>Issue type:</b> " & Text(Topic.IssueType) & "<br>" &
"<b>Product:</b> " & Topic.ProductName & "<br>" &
"<b>Details:</b> " & Topic.IssueDetails & "</p>"
```

5. 新增 **Send an email (V2)**，將 To 設為核准的測試信箱，Subject / Body 分別映射 `Global.EmailSubject` / `Global.EmailBody`。
6. 儲存後開新測試；只有核准連線真的送出才可宣告成功。

若 Outlook 不可用，只保留聊天摘要並記錄此整合步驟**未執行**。

---

## Exercise 4 - Workflow 1：Agent Tool 通知

### 建立與設定 workflow

1. **Tools** > **+ Add a tool** > **Agent flow**。
2. 確認節點：

   ```text
   When an agent calls the flow
   -> (notification action)
   -> Respond to the agent
   ```

3. Trigger 新增：

| Input | Type | Description for AI |
|---|---|---|
| `ReportID` | Text | Unique report ID beginning with MS- |
| `StoreCode` | Text | Store code such as S012 |
| `Priority` | Text | Urgent or Standard |
| `Summary` | Text | Short issue summary |
| `NeedsFollowUp` | Boolean | True when human follow-up is required |
| `EstimatedImpact` | Number | Fictional estimated impact |

4. **Save draft**；於 **Overview > Details** 設定：

   ```text
   Flow name: Notify Mega Sale Operations
   Description: Posts a complete Retail store issue to the approved training channel.
   ```

5. 在 Designer 加入 **Microsoft Teams > Post message in a chat or channel**，只選核准的訓練 Team / channel。
6. Message 使用 Trigger 的 Dynamic content：

   ```text
   {ReportID} | {Priority} | Store {StoreCode}
   {Summary}
   Follow-up required: {NeedsFollowUp}
   Estimated impact: {EstimatedImpact}
   ```

7. **Respond to the agent** 加入 Text output `NotificationResult`：

   ```text
   The issue notification was sent to the approved training channel.
   ```

8. **Save draft** > **Publish**，確認狀態 **Ready**。

> [!IMPORTANT]
> 回應必須同步；workflow 須在 100 秒回應限制內完成。不要改為只含非同步回應。

### 加入 agent

1. 在 agent **Tools** > **+ Add a tool** > `Notify Mega Sale Operations`。
2. 設定：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

3. 在 Instructions 插入真正的 tool reference：

   ```text
   Use /Notify Mega Sale Operations after the report is complete when
   notification is requested or Priority is Urgent. Ask for confirmation.
   Never infer the destination; the approved destination is configured in the flow.
   ```

4. **Save**，開新對話測試並檢查 activity map；只有 Teams 真有訊息才算通過。

---

## Exercise 5 - Workflow 2：Topic 寫入 Excel

### 上傳追蹤表

1. 把 [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) 上傳 OneDrive。
2. 確認 worksheet `StoreIssues`、table `StoreIssuesTable`。
3. 欄位為 `ReportID`, `CreatedAt`, `StoreCode`, `IssueType`, `ProductName`, `Priority`, `Details`, `OwnerEmail`, `Status`。

### 建立 Write Store Issue workflow

1. 建立 **Agent flow**，確認 `When an agent calls the flow` 與 `Respond to the agent`。
2. Trigger 輸入：

| Input | Type |
|---|---|
| `ReportID` | Text |
| `StoreCode` | Text |
| `IssueType` | Text |
| `ProductName` | Text |
| `Priority` | Text |
| `Details` | Text |
| `UserConfirmed` | Boolean |
| `EstimatedUnits` | Number |

3. 流程名稱：

   ```text
   Write Store Issue
   ```

4. 先新增兩個 **Initialize variable**：
   - String `TrackerResult`，初始值空白
   - String `Validation`，初始值空白
5. 新增 Condition：`UserConfirmed = true`。
6. 在 **No** branch，將 `TrackerResult` 設為 `The report was not written because the user did not confirm.`、`Validation` 設為 `No row was added.`；此 branch 不得加入 Excel action。
7. 在 **Yes** branch 加入 **Excel Online (Business)** > **Add a row into a table**，選 OneDrive、活頁簿與 `StoreIssuesTable`，再映射 Trigger 輸入；固定欄位：

| Excel column | Value |
|---|---|
| CreatedAt | `utcNow()` |
| OwnerEmail | `retail-ops@example.invalid` 或其他核准測試值 |
| Status | `Open` |

8. Excel 成功後將 `TrackerResult` 設為 `The confirmed report was added to StoreIssuesTable.`、`Validation` 設為 `One row was added.`。
9. 當兩個 branch 合流後，設定現有 **Respond to the agent** 的 Text outputs：
   - `TrackerResult` = `TrackerResult` variable
   - `Validation` = `Validation` variable
10. 這樣 Yes / No branch 都會回傳已填值，且 No branch 不會暗示有寫入。
11. **Save draft** > **Publish**。

### 先建立 topic values 再註冊 tool

1. 開啟 `Report a store issue`，在摘要之後加入 Boolean 問題：

   ```text
   Would you like me to add this report to the training issue tracker?
   ```

2. 儲存為 `UserConfirmed`；再加入 Number 問題並儲存為 `EstimatedUnits`：

   ```text
   How many units might be affected? Enter 0 if unknown.
   ```

3. **Save**。此時 ReportID、門市、issue、Priority、`UserConfirmed`、`EstimatedUnits` 都已在 tool 註冊／binding 前存在。

### 加入 tool 並在 topic action 綁定

1. Agent > **Tools** > 加入 `Write Store Issue`。
2. **When this tool may be used** = **Only when referenced by topics or agents**；**Ask the end user before running** = **No**（因 topic 已明確確認）。
3. **Save**。
4. 回到 topic，在兩個新問題後選 **+** > **Add a tool** > `Write Store Issue`。
5. 在該 topic action 綁定 inputs，確保值是在問題完成後才解析：

| Tool input | Source |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `StoreCode` | `Topic.StoreCode` |
| `IssueType` | `Text(Topic.IssueType)` |
| `ProductName` | `Topic.ProductName` |
| `Priority` | `Topic.Priority` |
| `Details` | `Topic.IssueDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |
| `EstimatedUnits` | `Topic.EstimatedUnits` |

6. Workflow Tool 只支援 String / Text、Number、Boolean。
7. 在 tool action 的 **Outputs**，把 `TrackerResult` 儲存為 `Topic.TrackerResult`，把 `Validation` 儲存為 `Topic.TrackerValidation`。
8. 最後加入 **Message**：

   ```text
   {Topic.TrackerResult}
   {Topic.TrackerValidation}
   ```

9. **Save**；分別以 Yes / No 開新 session 測試。Yes 只新增一列，final message 使用成功 output；No 不新增，final message 使用 No-branch output。

---

## Exercise 6 - 驗證

每個案例都開新 Test session。

| 測試 | 預期結果 |
|---|---|
| `Discount not applied at checkout` | `Urgent`，可在確認後執行通知 flow |
| `Price label error` | `Urgent` |
| `Out of stock` | `Standard` |
| Tracker 確認 No | 不新增 Excel row，且不宣告成功 |
| Tracker 確認 Yes | 只新增一列，包含完整 ID、Priority 與 issue 欄位 |
| 僅知識問題 | 不執行 workflow，回答引用文件 |
| connector 被封鎖 | 留在聊天摘要並記錄未驗證 |

用 **Track between topics** 檢查 Topic → Workflow 路徑；用 **activity map** 檢查 generative tool 路徑。

## 完成檢查

| Outcome | Done |
|---|---|
| 蒐集四項來源欄位並產生 `MS-` Report ID | [ ] |
| 價格／折扣為 Urgent；其他類型為 Standard | [ ] |
| 比較直接 Outlook connector 與可重複使用 agent flow | [ ] |
| Agent Tool flow 同步回應並僅送至核准目的地 | [ ] |
| Topic flow 使用 Custom values 並取得 Text / Number / Boolean | [ ] |
| Yes 只寫一列，No 不寫入 | [ ] |
| 未把受阻整合誤報為成功 | [ ] |

## 清理

只刪除你在本次訓練建立的兩個 workflow、agent tool reference、OneDrive 測試活頁簿及 lab agent；使用訓練環境顯示的精確資源名稱或 ID，不可刪除共用或正式資源。
