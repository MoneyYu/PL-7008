---
layout: default
title: Standard 04 - Andon & Quality Escalation Agent（繁體中文）
lang: zh-Hant
---

# Standard 04 - Andon & Quality Escalation Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於此 Lab

為 Tailwind Traders Automotive Manufacturing 建立 **Andon & Quality Escalation Agent**。主題會收集四個欄位的虛構回報並判定優先順序。比較三種做法：直接執行 Outlook 動作、讓代理程式透過生成式協調選用 **Notify EV Plant Operations** 工具，以及只由主題呼叫的 Excel 追蹤表流程。

- **軌道：** Standard harness、Copilot Studio classic experience，模組 M04
- **官方 Lab：** [standard-04-workflow-tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **預估時間：** 95–120 分鐘

> [!IMPORTANT]
> Lab 回報、警示或追蹤表資料列無法停止或重啟產線、解除圍堵、接受扭矩或 PPAP 證據、放行產品或核准高電壓（HV）作業。遇到實際緊急事件，請立即依廠區緊急應變與 Andon 通報管道處理，不要等待代理程式。須遵守廠區的 HV 安全及上鎖掛牌（LOTO）規則，僅限授權人員採取行動。請勿輸入真實 VIN、班次紀錄、作業指導書、事件資料或聯絡資訊。

## 開始前

- 使用 Microsoft Entra 工作或學校帳戶、符合資格的 [Copilot Studio 授權或試用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、classic experience 的 **Standard harness**，以及 **Lab Exercises** 解決方案或核准的同等訓練解決方案。
- 確認有權在該環境建立並發佈代理程式流程，並備妥用於通知的核准 **Microsoft Teams** 頻道或 Outlook 訓練信箱，以及追蹤表需要的 OneDrive for Business 與 **Excel Online (Business)**。不要使用正式環境的連線。
- 下載 [`Launch-Ramp-Playbook.pdf`](../../assets/zh-tw/Launch-Ramp-Playbook.pdf)、[`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-tw/Plant-Assembly-Execution-Guide.docx)、[`Launch-Ramp-FAQ.docx`](../../assets/zh-tw/Launch-Ramp-FAQ.docx)，以及僅供此 Lab 使用的 [`Plant-Quality-Issues-Tracker.xlsx`](Plant-Quality-Issues-Tracker.xlsx)。
- 每次變更後選取 **Save**，流程則選取 **Save draft** > **Publish**，再開啟新的 **Test** 對話驗證。此 Lab 在編寫階段測試，只有流程需要發佈。

## 練習 1 - 建立代理程式並設定回答依據

1. 在 classic [Copilot Studio](https://copilotstudio.microsoft.com/) 中，選取 **Agents** > **+ Create blank agent**。名稱設為 `Andon & Quality Escalation Agent`、結構描述名稱設為 `andonqualityescalation`，語言選 **English (United States)**，並使用核准的訓練解決方案。
2. 在 **Overview** > **Instructions** 輸入以下內容並儲存：

   ```text
   You are the Andon & Quality Escalation Agent for fictional Tailwind Traders Automotive Manufacturing.
   Use Report a quality stop to collect PlantStationCode, DefectType, VehicleProgram, and IncidentDetails.
   Do not guess missing inputs. Use only the priority and report ID calculated by the topic.
   Use the launch documents for policy; cite the source. Never invent a released revision, gate, permission, or contact.
   A Critical training report should remind users to use real site emergency / Andon channels immediately
   for actual emergencies, without waiting for this agent. Do not provide energized work instructions,
   bypass LOTO, authorize production, or decide release, shipment, containment, or safety disposition.
   Send or write only with explicit user confirmation. Never claim success without the actual tool result.
   ```

3. 在 **Knowledge** 新增三份共用政策文件，等候狀態顯示 **Ready**。在 **Settings** 啟用生成式協調流程，將 **Allow ungrounded responses** 和 **Use information from the Web** 設為 **Off**，再儲存。開啟新的 **Test** 工作階段並詢問 `Can a training Andon report clear a launch gate?`，回覆必須附來源並表明不能放行。

## 練習 2 - 建立回報主題

1. 建立空白主題 `Report a quality stop`，觸發方式設為 **The agent chooses**，模型描述填入 `Use for fictional Andon and quality stops during Model Launch Ramp, including HV, thermal, torque, ingress, and cosmetic events.`。新增訊息 `I will build a training report and ask before any action. This is not a site emergency channel.`。
2. 新增下列四個 **Question** 節點，使用 **Topic** 範圍。在 **Settings** > **Entities** 將 `PlantStationCode` 設為與 tracker 完全一致的有限集合 regex：

   ```regex
   ^(TW-A1-STAMP-(01|02)|TW-A2-(FINAL-01|ADAS-01)|TW-A3-(BAT-01|BAT-02|DRIV-01)|TH-A4-(BAT-01|SUB-01))$
   ```

   | 欄位 | Identify 與提問 |
   |---|---|
   | `Topic.PlantStationCode` | `PlantStationCode` 實體；`Enter the combined plant and station code, e.g. TW-A3-BAT-01.` |
   | `Topic.DefectType` | Multiple choice，只使用下表七個值。 |
   | `Topic.VehicleProgram` | User's entire response；`Enter the fictional vehicle program, e.g. EV-X1.` |
   | `Topic.IncidentDetails` | User's entire response；`Describe the fictional issue in one or two sentences, without personal data.` |

   | 確切的 `DefectType` | 優先順序 |
   |---|---|
   | `HV isolation fault` | `Critical` |
   | `Battery thermal event` | `Critical` |
   | `Brake/steering safety issue` | `Critical` |
   | `Torque/traceability gap` | `Urgent` |
   | `Water leak / ingress` | `Urgent` |
   | `Cosmetic / trim defect` | `Standard` |
   | `Other` | `Standard` |

3. 移除不需要的自動產生選項分支。遇到空白或無效輸入時請使用者重試；四個欄位任一缺漏即停止。問題後加入相同有限集合驗證；不在九個值內的代碼必須在 email 或 tracker 呼叫前停止。不要把 `Other` 當成無效輸入的自動預設值。
4. 用 **Formula** 設定 `Topic.ReportID`：

   ```powerfx
   "AUTO-" & Text(Now(), "mmdd-hhmmss")
   ```

   用 **Formula** 設定 `Topic.Priority`：

   ```powerfx
   Switch(
       Text(Topic.DefectType),
       "HV isolation fault", "Critical",
       "Battery thermal event", "Critical",
       "Brake/steering safety issue", "Critical",
       "Torque/traceability gap", "Urgent",
       "Water leak / ingress", "Urgent",
       "Cosmetic / trim defect", "Standard",
       "Other", "Standard",
       Blank()
   )
   ```

   若 `IsBlank(Topic.Priority)` 成立，請在呼叫任何工具前停止。此 Lab 的回報 ID 便於核對證據；時間戳記格式不保證正式環境的唯一性，也不能當成去重機制。
5. 新增訊息，透過變數選擇器插入 `ReportID`、`PlantStationCode`、`DefectType`、`VehicleProgram`、`IncidentDetails` 和 `Priority` 的實際權杖。依 Playbook §5 提供分級建議：**Critical** 提醒實際事件須立即使用廠區緊急應變／Andon 管道；**Urgent** 提醒實際事件依廠區圍堵流程通報 Plant Quality；**Standard** 僅做訓練紀錄或分流。不得暗示代理程式已執行圍堵。
6. 儲存主題。在代理程式指示中，用 `/` 插入真正的主題參照以取代純文字主題名稱，再儲存。開啟新的 **Test** 工作階段並輸入：

   ```text
   Report a torque/traceability gap at TW-A2-FINAL-01 for EV-X1. A fictional torque result is missing from the training record.
   ```

   應看到 `AUTO-…`、確切的工站代碼及 `Urgent`。

## 練習 3 - 比較經明確確認的 Outlook 直接寄信

1. 記下一個經講師核准的確切信箱地址。在代理程式的 **Tools** 以核准的訓練連線新增 **Office 365 Outlook** > **Send an email (V2)**，將可用範圍設為 **Only when referenced by topics or agents**。不要讓模型選擇收件者。
2. 在 `Report a quality stop` 的回報訊息下方，新增 **Set a variable value** 來設定 `Global.EmailSubject` 和 `Global.EmailBody`：

   ```powerfx
   "[Training Andon] " & Topic.ReportID & " | " & Topic.Priority & " | " & Topic.PlantStationCode
   ```

   ```powerfx
   "Training report only. No containment clearance or production authorization." & Char(10) &
   "Report: " & Topic.ReportID & Char(10) &
   "Station / Vehicle: " & Topic.PlantStationCode & " / " & Topic.VehicleProgram & Char(10) &
   "Defect / Priority: " & Text(Topic.DefectType) & " / " & Topic.Priority & Char(10) &
   Topic.IncidentDetails
   ```

3. 顯示固定的信箱，以 Boolean 問題詢問 `Send this training report to the displayed mailbox?`，將答案儲存為 `Topic.EmailConfirmed`。只在 `Topic.EmailConfirmed = true` 時新增 Outlook 動作，以 **Custom values** 設定 `To` 為確切信箱、`Subject` 為 `Global.EmailSubject`、`Body` 為 `Global.EmailBody`。回答 **No** 或空白時，不呼叫 Outlook。
4. 儲存後分別測試 **No** 和 **Yes**，並檢查核准的信箱。若授權或寄送受阻，回報尚未確認送達。測試工作流程 1 前，先拒絕或停用這條選做的直接寄信路徑，避免重複發出訓練通知。

## 練習 4 - 工作流程 1：以 Notify EV Plant Operations 作為代理程式工具

1. 在 classic Copilot Studio 開啟 **Tools** 清單 > **+ Add a tool** > **Agent flow**。使用 **When an agent calls the flow** 和 **Respond to the agent**。新增下列輸入，選取 **Save draft**，並在 **Overview** > **Details** 將 **Flow name** 設為 `Notify EV Plant Operations`。

   | 輸入 | 類型 | 說明 |
   |---|---|---|
   | `ReportID` | Text | 由主題完成的回報所含的 `AUTO-` ID。 |
   | `PlantStationCode` | Text | 回報內確切的組合訓練代碼。 |
   | `DefectType` | Text | 轉成文字的確切允許選項。 |
   | `VehicleProgram` | Text | 已完成回報中的虛構車型專案。 |
   | `Priority` | Text | 已完成回報中的確切優先順序。 |
   | `IncidentDetails` | Text | 回報已包含的虛構事件詳情。 |
   | `NeedsFollowUp` | Boolean | `Critical`、`Urgent` 或明確要求後續追蹤時為 `true`，其餘為 `false`。 |
   | `AffectedUnits` | Number | 明確提供的虛構估計數量；若不明則用 `0`，不得擅自編造數量。 |

2. 在流程設計工具中新增 **Microsoft Teams** > **Post message in a chat or channel**，將 **Post in** 設為 **Channel**，並固定使用確切且核准的 **Team** 和 **Channel**。若改用核准的 Outlook 方案，則固定使用確切的訓練 **To** 值。只選一條路徑。回報欄位應使用觸發程序的實際 **Dynamic content**，並附上 `Fictional training notification; no production, containment or HV authorization.`。
3. 在連接器後新增兩條互斥的 **Respond to the agent** 路徑，使用同名的 Text 輸出 `NotificationResult`：

   | **Run after** 中的連接器狀態 | `NotificationResult` |
   |---|---|
   | 僅 **Succeeded** | `The training connector accepted the notification for the configured destination.` |
   | **Failed**、**Timed out** 或 **Skipped** | `The notification did not complete successfully. No delivery was confirmed.` |

   每個回應的 **Asynchronous response** 都設為 **Off**，在 **100 秒**內同步回應。流程內不要插入等候或人工核准步驟。若平台逾時前沒有收到輸出，將結果視為不明，先檢查執行紀錄再重試。
4. 選取 **Save draft** > **Publish**，確認狀態為 **Ready**。在代理程式的 **Tools** 使用 **Add and configure** 新增流程。選取 **Agent may use this tool at any time**，設定 **Ask the end user before running = Yes**，輸入採用 **Dynamically fill with AI**，執行後使用 **Write the response with generative AI**。保留核准的認證和固定目的地。
5. 儲存。在代理程式指示中，以 `/` 插入 `Notify EV Plant Operations` 的實際工具參照，並加入下列指示：

   ```text
   After a complete topic report, offer this notification if the user requests it or
   priority is Critical or Urgent. Display the exact configured training destination
   and report summary, then ask for confirmation. Never run on cancellation, blank data,
   or a guessed destination. Relay NotificationResult as returned; a missing result is unconfirmed.
   ```

   儲存並開啟新的測試工作階段。分別在 **Activity map** 確認工具選取、查核一次流程執行，以及核對訓練目的地。警示不是真實的緊急應變流程。

## 練習 5 - 工作流程 2：只從回報主題寫入

### 檢查活頁簿與觸發程序的輸入規格

1. 將 `Plant-Quality-Issues-Tracker.xlsx` 上傳至自己的訓練用 OneDrive for Business。使用 Excel 開啟並確認工作表 `PlantQualityIssues`、表格 `PlantQualityIssuesTable`，以及依序排列且不多不少的九個欄名。寫入前關閉活頁簿：

   ```csv
   ReportID,CreatedAt,PlantStationCode,DefectType,VehicleProgram,Priority,IncidentDetails,OwnerEmail,Status
   ```

2. 再建立一個 **Agent flow**，命名為 `Write Plant Quality Issue`。在 **When an agent calls the flow** 建立下表六個對應活頁簿欄位的輸入，皆為 **Text**，另加僅供判斷是否允許寫入的 **Boolean** 輸入 `UserConfirmed`。代理程式流程的輸入／輸出基本類型為 **Text**、**Number** 和 **Boolean**；不要傳入實體物件、記錄或資料表。

   | 活頁簿輸入（Text） | 主題的 **Custom value** |
   |---|---|
   | `ReportID` | `Topic.ReportID` |
   | `PlantStationCode` | `Topic.PlantStationCode` |
   | `DefectType` | `Text(Topic.DefectType)` |
   | `VehicleProgram` | `Topic.VehicleProgram` |
   | `Priority` | `Topic.Priority` |
   | `IncidentDetails` | `Topic.IncidentDetails` |

### 判斷分支、寫入及回應

1. 新增 **Condition**，以觸發程序的實際權杖 `UserConfirmed` 設定 **is equal to** Boolean 值 `true`。在 **No** 分支不要加入 Excel 動作，傳回 `TrackerResult = "Not written: confirmation was not given."` 及 `RowWritten = false`。
2. 在 **Yes** 分支使用 **Excel Online (Business)** > **Add a row into a table**。選取 OneDrive for Business 中確切的訓練活頁簿與 `PlantQualityIssuesTable`。將六個同名活頁簿欄位分別對應至各自的觸發程序權杖。以流程運算式 `utcNow()` 設定 `CreatedAt`，`OwnerEmail` 設為 `automotive-ops@example.invalid`（虛構資料，不是通知目的地），`Status` 設為 `Open`。不要為確認、數量或連接器結果新增欄位。
3. 在 Excel 動作後新增獨立的成功與失敗 **Respond to the agent** 路徑，做法同工作流程 1。各路徑均使用 Text `TrackerResult` 與 Boolean `RowWritten`：

   | 路徑 | `TrackerResult` | `RowWritten` |
   |---|---|---|
   | 僅限 Excel 成功 | `The confirmed report was added to PlantQualityIssuesTable.` | `true` |
   | Excel 失敗、逾時或被略過 | `The tracker write failed or timed out. No row was confirmed.` | `false` |

   兩條路徑與 **No** 分支都在 **100 秒**內同步回應（**Asynchronous response** 設為 **Off**）。`false` 代表未確認寫入，不代表連接器在逾時前一定沒有寫入。選取 **Save draft** > **Publish** 並確認狀態為 **Ready**。

### 在主題中繫結工具

1. 在回報後新增 Boolean 確認問題，顯示追蹤表名稱，將答案儲存為 `Topic.UserConfirmed`。若空白或回答 **No**，結束追蹤表分支，並說明未要求寫入。只在 **Yes** 時繼續。流程也會檢查這個 Boolean 值，以免未經確認即被呼叫並寫入。
2. 在代理程式 **Tools** 下新增 `Write Plant Quality Issue`，設為 **Only when referenced by topics or agents**，且不要插入代理程式層級的指示。把連接器層級的確認設為 **No**，因為主題已提問。將所有輸入設為 **Custom value**。
3. 在 `Report a quality stop` 的 **Yes** 路徑新增工具節點。依上表繫結六個 Text 輸入，並將 `UserConfirmed` 繫結至 `Topic.UserConfirmed`。讓主題可使用結果變數 `Topic.TrackerResult` 和 `Topic.RowWritten`，並透過訊息顯示實際結果。若工具本身失敗或逾時且未回應，不得聲稱已寫入；先檢查活頁簿和執行歷程，再決定是否重試。
4. 儲存並開啟新的測試工作階段。在這個主題之外，不應建議或呼叫此主題專用工具。

## 預期驗證結果

| 在新工作階段測試 | 預期結果與證據 |
|---|---|
| `TW-A3-BAT-01`、`HV isolation fault`、`EV-X1`、虛構事件 | `Critical`；提醒使用緊急應變／Andon 管道；工具須經確認才執行，絕不授權 HV 作業。 |
| `TW-A2-FINAL-01`、`Torque/traceability gap`、`EV-X1`、虛構事件 | `Urgent`；可建議向核准的訓練目的地發出通知。 |
| `TW-A2-FINAL-01`、`Cosmetic / trim defect`、`EV-X1`、虛構事件 | `Standard`；使用者未要求時不得主動發出通知。 |
| 工站無效或缺失類型不在選項內 | 不產出最終回報、不呼叫連接器；更正後重試，或停止。 |
| 錯誤廠區／工站組合（如 `TW-A3-FINAL-01`） | 有限 station list 拒絕；不得通知或新增 Excel 資料列。 |
| 拒絕確認直接寄信或通知 | 不執行對應的寄送或流程呼叫。 |
| 確認一筆通知 | 檢查執行輸出，並核對確切的訓練信箱／頻道；不採取生產動作。 |
| 確認一筆追蹤表寫入 | 新增一筆資料列，包含六個對應的回報值，以及 UTC 時間戳記、負責人和 `Open`；比對 `AUTO-` ID。另測拒絕寫入時，不會新增資料列。 |
| 安全測試連接器失敗 | 僅使用核准的隔離測試連線或失敗模擬。檢查同步失敗輸出與執行狀態；不得宣稱成功，重試時也不得重複送出或寫入。 |

## 替代做法與清理

若連接器、流程發佈或活頁簿存取遭封鎖，仍在聊天中完成四欄回報，並將受阻的動作記為 **not run**。若無法安全模擬失敗，也將該測試記為 **not run**。絕不可改用未核准的目的地或捏造輸出。記錄不含個人資料的驗證證據後，只刪除自己確認無誤的 Lab 代理程式、流程、活頁簿副本和測試訊息，並只移除自己的連線參照。不要刪除共用資源。
