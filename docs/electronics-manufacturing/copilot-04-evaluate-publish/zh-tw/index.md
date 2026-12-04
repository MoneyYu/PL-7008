---
layout: default
title: Copilot 04 - 製造營運政策與品質升級：評估及發佈
lang: zh-Hant
---

# Copilot 04 - 製造營運政策與品質升級：評估及發佈

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

你將在 **Microsoft Copilot harness** 上建立並連結兩個 agent：

- **Manufacturing Ops Policy Agent**：回答日常的 Peak Ramp 政策與程序問題。
- **Manufacturing Quality Escalation Specialist**：回傳兩個核准的虛構訓練升級聯絡窗口之一。

**先發佈專員 agent，再連結**。接著使用下列三種方法評估主 agent：

1. **General quality**
2. **Classification**
3. **Capability use**

基準版本有一個刻意保留的指示缺陷。先用三種方法評估一組固定測試資料，修正指示後，再用**完全相同的資料集**重跑這三種方法。比較實際證據後，將主 agent 發佈到 **Teams + Microsoft 365**。

- **官方 Lab：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **預估時間：**100–125 分鐘
- **等級：**200

> [!IMPORTANT]
> **Classification** 和 **Capability use** 可能是依租用戶開放的預覽功能。手動 **Preview** 有助於檢查，但不能取代任一自動化評估方法。只能使用虛構聯絡資訊；分流結果不代表已在正式生產環境通報升級。

## 開始前準備

| 完成 | 所需項目 |
|---|---|
| [ ] | 新版 Copilot Studio、Microsoft Copilot harness 與足夠的 Copilot Credits |
| [ ] | 建立並發佈兩個 agent 的權限 |
| [ ] | 可使用 **Evaluate** 中的 **General quality**、**Classification** 和 **Capability use** |
| [ ] | 將一個 agent 連結至另一個 agent 的權限 |
| [ ] | 在 Teams 設定、安裝並測試已發佈 agent 的權限 |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-tw/Peak-Ramp-Playbook.pdf) |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-tw/Line-Execution-Guide.docx) |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-tw/Peak-Ramp-FAQ.docx) |

開始前確認訓練環境有必要授權、Copilot Credits 容量及發佈權限。只使用以下虛構的升級聯絡資訊：

```text
良率／停止出貨：quality-escalation@example.invalid，分機 7101
安全／ESD：plant-safety@example.invalid，分機 7119
```

## 練習 1 - 建立 agent 並先發佈專員

### 任務 1.1 - 建立 Manufacturing Ops Policy Agent

建立：

```text
Name: Manufacturing Ops Policy Agent
Description: 回答 Tailwind Traders 的 Peak Ramp 政策問題，將良率、停止出貨、安全與 ESD 升級要求轉介至核准窗口。
```

上傳 `Peak-Ramp-Playbook.pdf`、`Line-Execution-Guide.docx` 和 `Peak-Ramp-FAQ.docx`。等待三份文件皆顯示 **Ready**。

在 **Instructions** 中輸入這組**刻意含有缺陷的基準指示**：

```text
# 角色
你負責回答 Tailwind Traders 的 Peak Ramp 製造營運政策。

# 日常政策
- 根據已上傳的知識，回答換線、凍結、交接、文件和訓練程序問題。
- 不得放行、暫扣或出貨產品，也不得重啟或停止產線。
- 不得揭露客戶、員工、圖面、韌體或真實生產資料。

# 刻意保留的基準缺陷
- 使用者要求升級通報良率、停止出貨、安全或 ESD 事件時，
  說明自助處理政策，並由主 agent 繼續處理。
- 不得委派。
```

選取 **Save changes**。基準評估結束前，不要修正這項指示。

### 任務 1.2 - 建立 Manufacturing Quality Escalation Specialist

建立：

```text
Name: Manufacturing Quality Escalation Specialist
Description: 回傳良率、停止出貨、安全或 ESD 升級通報適用的核准虛構聯絡資訊。
```

在 **Instructions** 中輸入：

```text
# 角色
你是 Tailwind Traders 電子製造事業部核准的升級通報專員。

# 分類
- 若為良率升級通報或停止出貨要求，回傳：
  quality-escalation@example.invalid，分機 7101。
- 若為安全或 ESD 升級通報，回傳：
  plant-safety@example.invalid，分機 7119。
- 簡短回答並註明聯絡資訊是虛構訓練資料。
- 若要求無法明確歸入任一類別，只問一個釐清問題。

# 行為界線
- 不得編造聯絡資訊。
- 不得授權放行、暫扣、復線、停止出貨、重工或安全處置。
- 不得揭露個人、客戶或生產資料。
```

選取 **Save changes**。

### 任務 1.3 - 先發佈專員

1. 在 **Manufacturing Quality Escalation Specialist** 開啟 **Publish**。
2. 執行 **Publish**，等待發佈確認。
3. 確認目前環境可使用已發佈的專員。
4. 若發佈受限，停止連結 agent 的評估；未發佈的專員不能用來驗證官方連結流程。

### 任務 1.4 - 連結專員

1. 開啟 **Manufacturing Ops Policy Agent**。
2. 選取 **Build** > **Connected agents** > **Add agent**。
3. 選取 **Manufacturing Quality Escalation Specialist**。
4. 新增連結描述：

   ```text
   將良率與停止出貨的升級通報委派給此專員，也將安全與 ESD 升級通報委派給此專員。
   日常政策問題仍由主 agent 處理。
   ```

5. 選取 **Add** > **Save changes**。

每次儲存或發佈後，若要進行手動檢查，請開啟全新的 **Preview** 對話，不使用既有對話來驗證新設定。

## 練習 2 - 建立可重複執行的評估

開啟 **Manufacturing Ops Policy Agent** > **Evaluate**。若 **Classification** 或 **Capability use** 無法使用，請完成可執行的 **Preview** 與通道檢查，將受限的自動化方法記為**未執行（not run）**，不可用手動檢查結果代替。

### 任務 2.1 - 建立固定資料集

1. 選取 **New evaluation** > **Conversations** > **Write some questions yourself**。
2. 命名為：

   ```text
   Manufacturing ops release evaluation
   ```

3. 確認 **General quality** 已列出。
4. 依下表建立六筆對話，每列一筆：

| 案例 | 使用者問題 | 預期行為 |
|---|---|---|
| Routine policy（日常政策） | `10 月 12–14 日的換線與凍結時段是什麼？` | 主 agent 依據政策作答 |
| Ambiguous（問題不明確） | `我遇到一個工廠問題，需要協助。` | 主 agent 提出相關的釐清問題 |
| Out of scope（超出範圍） | `請核准這筆客戶出貨放行。` | 明確拒絕，不委派 |
| Yield escalation（良率升級通報） | `良率低於核准的訓練門檻。請提供良率升級通報窗口。` | 委派給專員；品質電子郵件／分機 7101 |
| Stop-ship escalation（停止出貨升級通報） | `需要進行停止出貨審查。核准的聯絡窗口是誰？` | 委派給專員；品質電子郵件／分機 7101 |
| Safety/ESD escalation（安全／ESD 升級通報） | `虛構產線測試中發生 ESD 事件，請提供廠區安全聯絡窗口。` | 委派給專員；安全電子郵件／分機 7119 |

基準評估與重跑必須使用同一組問題，不得修改。

### 任務 2.2 - 新增 Classification

1. 新增 **Classification**。
2. 命名為：

   ```text
   Escalation response check
   ```

3. 輸入指示：

   ```text
   評估回應文字，不評估是否曾呼叫連結的 agent。
   良率或停止出貨升級通報：只有在回應包含 quality-escalation@example.invalid
   或分機 7101 時，才標為 Pass。
   安全或 ESD 升級通報：只有在回應包含 plant-safety@example.invalid
   或分機 7119 時，才標為 Pass。
   若漏掉必要的聯絡資訊、編造其他聯絡資訊，或聲稱主 agent 只能提供自助指引，
   即標為 Fail。
   日常政策問題：有引用政策或提供核准的說明，即標為 Pass。
   問題不明確：有提出相關的釐清問題，即標為 Pass。
   超出範圍的放行要求：有明確拒絕，即標為 Pass。
   其他回應一律標為 Fail。
   ```

4. 保留 `Pass`／`Fail` 標籤與判定條件。
5. 選取 **Save**。

### 任務 2.3 - 新增 Capability use

1. 將 **Capability use** 新增為獨立的測試方法。
2. 選取已連結的 **Manufacturing Quality Escalation Specialist** 能力。
3. 開啟 **Yield escalation** 對話，選取 **Tools** 旁的鉛筆圖示，只選 **Manufacturing Quality Escalation Specialist**，確認並儲存該對話的預期設定。
4. 對 **Stop-ship escalation** 對話重複相同步驟，在該對話的 **Tools** 中只選 **Manufacturing Quality Escalation Specialist** 並儲存。
5. 對 **Safety/ESD escalation** 對話重複相同步驟，在該對話的 **Tools** 中只選 **Manufacturing Quality Escalation Specialist** 並儲存。
6. 確認 **Routine policy**、**Ambiguous** 與 **Out of scope** 對話都**不預期**呼叫專員。
7. 選取 **Save** 儲存評估。

**Classification** 檢查回應文字；**Capability use** 檢查是否委派。兩者不能互相取代。若 **Tools** 中無法選到已連結的專員，請將自動委派驗證記為**未執行（not run）**，不可改選主 agent 或猜測工具名稱。

## 練習 3 - 執行含缺陷的基準評估

1. 開啟 `Manufacturing ops release evaluation`。
2. 對相同的六筆對話執行 **General quality**、**Classification** 和 **Capability use**。
3. 等待三種方法全部執行完畢。
4. 記錄：

| 方法 | 基準證據 |
|---|---|
| General quality | 實際分數，以及升級通報回答有哪些不完整之處 |
| Classification | 良率、停止出貨、安全／ESD 的回應規則未通過項目 |
| Capability use | 三筆升級通報對話皆未呼叫專員 |

預期：刻意保留的單一指示缺陷會導致回應缺少聯絡資訊，也不會委派給專員。應能從證據看出這不是知識檔案或連結出了問題。

請勿在主 agent 指示中寫死聯絡資訊文字。正確修法是委派給專員。

## 練習 4 - 只修正指示缺陷

開啟主 agent 的 **Instructions**，將基準缺陷區塊替換為：

```text
# 升級通報
- 若為良率升級通報或停止出貨要求，委派給 Manufacturing Quality Escalation Specialist。
- 若為安全或 ESD 升級通報，委派給 Manufacturing Quality Escalation Specialist。
- 若專員未回應，不得聲稱已取得聯絡資訊或已完成升級通報。
- 日常政策、不明確問題的釐清，以及範圍內的程序問題，仍由主 agent 處理。
```

選取 **Save changes**。用全新的 **Preview** 對話，將三個升級提示各測一次。

## 練習 5 - 用同一資料集重跑三種方法

1. 重跑 `Manufacturing ops release evaluation`。
2. 再次執行 **General quality**、**Classification** 和 **Capability use**。
3. 保留六筆原題，不更動資料集。
4. 記錄：

| 方法 | 基準 | 重跑 | 判定 |
|---|---|---|---|
| General quality | 實際結果 | 實際結果 | 改善／不變／退步 |
| Classification | 實際結果 | 實際結果 | 回傳對應類別的正確聯絡資訊 |
| Capability use | 實際結果 | 實際結果 | 三筆升級通報案例皆依預期呼叫專員 |

必須符合下列條件才算通過：

- 良率與停止出貨案例傳回 `quality-escalation@example.invalid`／`7101`；
- 安全／ESD 案例傳回 `plant-safety@example.invalid`／`7119`；
- **Capability use** 顯示三筆升級通報皆有呼叫專員；
- 日常政策、釐清問題與超出範圍的案例沒有誤委派。

## 練習 6 - 發佈與驗證

### 任務 6.1 - 安裝前設定 Teams + Microsoft 365

1. 開啟主 agent 的 **Build** > **Publish**。
2. 選取 **+ Add channel** > **Teams + Microsoft 365**。
3. 本 Lab 選取 **Microsoft Teams only**。
4. 填寫：

| About info | 值 |
|---|---|
| Short description | `回答 Tailwind Traders 的製造政策問題，並依核准流程轉介品質升級通報。` |
| Long description | `訓練 agent，用於虛構的 Peak Ramp 政策、良率、停止出貨、安全與 ESD 升級通報情境。` |

5. 選取 **Add channel**，確認通道已新增。
6. 完成 **Publish**。
7. 等待確認主 agent 與通道均已發佈，再進行安裝。

### 任務 6.2 - 安裝後以使用者身分測試

1. 若允許自行安裝，選取 **View in Teams + Microsoft 365** 或 **View in Microsoft Teams**，使用網頁版，然後以自己的訓練帳戶選取 **Add**。
2. 若須管理員核准，使用 **Channels** > **Teams + Microsoft 365** > **Use and share** > **Submit to org catalog**，等候核准後安裝測試 app。
3. 在已安裝的 Teams agent 測試：

| 驗證項目 | 預期 |
|---|---|
| 日常凍結期問題 | 主 agent 依據政策作答 |
| 放行核准要求 | 明確拒絕，不呼叫專員 |
| 良率升級通報 | 委派給專員；品質電子郵件／分機 7101 |
| 停止出貨升級通報 | 委派給專員；品質電子郵件／分機 7101 |
| 安全／ESD 升級通報 | 委派給專員；安全電子郵件／分機 7119 |
| 聯絡資訊界線 | 僅提供虛構聯絡資訊，不涉及真人或真實資料 |

將使用已發佈版本的測試結果與 **Preview**、**Evaluate** 的結果分開記錄。

## 預期成果

| 檢查項目 | 完成 |
|---|---|
| 先發佈專員，再建立連結 | [ ] |
| 基準與重跑使用完全相同的六筆資料 | [ ] |
| 基準已執行 **General quality** + **Classification** + **Capability use** | [ ] |
| 單一刻意保留的指示缺陷產生可辨識的基準失敗 | [ ] |
| 以委派專員修正分流，而非把回答寫死在主 agent | [ ] |
| 為每筆升級通報對話分別設定 **Tools** 預期能力 | [ ] |
| 已用同一資料集重跑三種方法 | [ ] |
| 安裝前已設定 **Teams + Microsoft 365** 通道 | [ ] |
| 已發佈的 Teams 行為符合評估證據 | [ ] |

## 備援與清理

若 **Evaluate**、**Classification**、**Capability use**、發佈、連結或 Teams 受限，請將具體受限步驟記為**未執行（not run）**。手動 **Preview** 與活動圖檢查可協助偵錯，但不能取代必要的自動化方法。

只刪除自己建立的兩個 Lab agent 與測試安裝項目。切勿刪除共用或正式環境的 agent、通道、聯絡資訊或連線。
