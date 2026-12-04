---
layout: default
title: Standard 03 - 建立 Peak Ramp Knowledge Agent（繁體中文）
lang: zh-Hant
---

# Standard 03 - 建立 Peak Ramp Knowledge Agent（繁體中文）

[English](../en/index.md) | **繁體中文** | [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

在 10 月 12–14 日換線／凍結期及 10 月 15–21 日的 Peak Shipment Week，團隊需要依據三類來源取得答案：受控公司文件、結構化 FATP 產線目錄，以及範圍有限的公開品質指引。你將在 **Standard harness** 建立 **Peak Ramp Knowledge Agent**，限制可用來源、要求登入，並發佈到 Microsoft Teams。

- **軌道：** Standard harness、classic experience，模組 M03
- **官方 Lab：** [standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **預估時間：** 75–95 分鐘
- **程度：** 200，無須撰寫程式碼

你將學會：

- 將 `FATP-Line-Catalog.csv` 匯入為 Dataverse 資料表。
- 執行 Dataverse 事前檢查，任何一項未通過就停止相關操作。
- 新增 PDF、Word、網站和 Dataverse 知識。
- 設定同義詞及詞彙表。
- 關閉一般知識及無來源依據的回覆。
- 限制 **Create generative answers** 節點的來源。
- 要求 Microsoft 驗證，並發佈到 Teams。

> [!IMPORTANT]
> 在核准的訓練環境中，只使用可下載的虛構資料。Dataverse 依已登入使用者本身的權限運作。不要匯入真實顧客、廠區、MES、良率、物料、圖面或員工資料。知識代理程式只會摘要來源，不會放行產品或變更廠區紀錄。

## 開始前

| 完成 | 需求 | 說明 |
|---|---|---|
| [ ] | Copilot Studio Standard harness、classic experience | 須有符合資格的 Copilot Studio 授權或試用版；發佈和 Teams 可能另需租用戶權限。 |
| [ ] | **Lab Exercises** 或核准的訓練解決方案 | 代理程式與資料表須位於同一個 Power Platform 環境。 |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-tw/Peak-Ramp-Playbook.pdf) | Peak Shipment 日期、治理及事件升級界線。 |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-tw/Line-Execution-Guide.docx) | FATP 產線作業指引。 |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-tw/Peak-Ramp-FAQ.docx) | 經核准的常見問題。 |
| [ ] | [`FATP-Line-Catalog.csv`](FATP-Line-Catalog.csv) | 供 Dataverse 匯入的 20 筆虛構廠區／產線紀錄。 |
| [ ] | Environment Maker 和 Dataverse 存取權 | 完整匯入資料表的練習需要這些權限。 |
| [ ] | Microsoft Teams | 驗證發佈後的頻道時需要。 |

## 業務用語

| 廠區代碼 | 據點 | 產線範圍 |
|---|---|---|
| `TW-N1` | Taoyuan | FATP 產線 L1–L5 |
| `TW-C2` | Hsinchu | FATP 產線 L1–L5 |
| `TW-S3` | Kaohsiung | FATP 產線 L1–L5 |
| `MY-P4` | Penang | FATP 產線 L1–L5 |

產品類別保留英文產品名稱：

| 產線代碼 | ProductCategory |
|---|---|
| `L1-SRV` | `AI Server Boards` |
| `L2-NET` | `5G & Networking` |
| `L3-PWR` | `Industrial Power` |
| `L4-AUT` | `Automotive Electronics` |
| `L5-EDG` | `Edge & IoT Devices` |

`PlantLineCode` 是用來對應廠區與產線的索引鍵，例如 `TW-C2-L2-NET`。

## 練習 1 - 檢視並匯入 Dataverse 資料表

### 任務 1.1 - 檢視 CSV

使用文字編輯器或 Excel 開啟 `FATP-Line-Catalog.csv`，確認下列來源欄位：

| 欄位 | 預期類型 | 含義 |
|---|---|---|
| `PlantLineCode` | Text，主要名稱 | 唯一的廠區／產線對應鍵。 |
| `PlantCode` | Text | `TW-N1`、`TW-C2`、`TW-S3` 或 `MY-P4`。 |
| `Site` | Text | Taoyuan、Hsinchu、Kaohsiung 或 Penang。 |
| `LineCode` | Text | `L1-SRV` 至 `L5-EDG`。 |
| `ProductCategory` | Text | 五個固定類別之一。 |
| `ShiftModel` | Text | Day/Night 或核准的訓練輪班模式。 |
| `PeakReadiness` | Yes/No | 虛構的 Peak Shipment 就緒旗標。 |
| `OwnerTeam` | Text | 訓練情境中的營運負責團隊。 |

目錄必須包含 20 筆 `PlantLineCode` 不重複的資料列：4 座廠各有 5 條產線，每條產線一筆。

### 任務 1.2 - 匯入 CSV

1. 開啟 [Power Apps Maker portal](https://make.powerapps.com/) 並確認環境。
2. 選取 **Tables** > **Import** > **Import data**。
3. 選取 **Text/CSV** 並上傳 `FATP-Line-Catalog.csv`。
4. 確認使用第 1 列作為欄位標題。將 `PeakReadiness` 設為 **True/False**。
5. 選取 **Next** > **Load to new table**。
6. 將資料表命名為：

   ```text
   FATP Line Catalog
   ```

7. 在 **Unique primary name column** 選取 `PlantLineCode`。
8. 選取 **Refresh manually** > **Publish**。
9. 等候重新整理後開啟資料表，確認有 **20 筆可讀取的資料列**。

### 任務 1.3 - 執行 Dataverse 事前檢查

下列檢查全數通過前，不要新增 Dataverse 知識。先檢查環境和資料表；建立代理程式後，再確認其驗證設定。

| 事前檢查 | 通過條件 |
|---|---|
| 相同環境 | Power Apps 和 Copilot Studio 顯示完全相同的核准訓練環境。 |
| 資料列存取權 | 已登入的學員在 Power Apps 看得到全部 20 筆資料列。 |
| Dataverse search | 講師或管理員確認此環境的 **Dataverse search** 或 **Relevance search** 為 **On**。 |
| 驗證 | Copilot Studio 的 **Security** > **Authentication** 為 **Authenticate with Microsoft**。 |
| 資料表唯一 | 沒有重複的 `FATP Line Catalog` 資料表。 |

只有在角色獲准的情況下，才開啟 **Power Platform admin center** 驗證 Dataverse search；否則請講師或管理員確認。若設定為 **Off** 或無法驗證，停止 Dataverse 部分，改用本文所列的替代做法。

## 練習 2 - 建立 Peak Ramp Knowledge Agent

### 任務 2.1 - 建立代理程式

1. 在 classic experience 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 選取 **Agents** > **+ Create blank agent**。
3. 輸入：

   ```text
   Peak Ramp Knowledge Agent
   ```

4. 選取 **English (United States)**、**Lab Exercises**，並輸入結構描述名稱：

   ```text
   peakrampknowledge
   ```

5. 選取 **Create**。

### 任務 2.2 - 新增指示

開啟 **Overview** > **Instructions**，並輸入：

```text
# Role and Purpose
You are Peak Ramp Knowledge Agent for Tailwind Traders Electronics Manufacturing.
Help authorized training users answer Peak Shipment policy, procedure, and
FATP line-catalog questions.

# Source Rules
- Use Peak-Ramp-Playbook.pdf, Line-Execution-Guide.docx, and Peak-Ramp-FAQ.docx
  for approved process and procedure facts.
- Use FATP Line Catalog for plant, line, category, shift model, readiness flag,
  and owner-team facts.
- Use the configured public NIST ISO quality-management page only for general quality-management context.
- State which source supplied a policy or catalog answer.

# Accuracy
- Treat PlantLineCode as the exact plant/line join key.
- Do not infer readiness from a product category or from a different plant.
- If a source is missing or conflicts, explain the limitation rather than guessing.
- Do not claim that a row can release product, stop shipment, bypass freeze,
  or replace IATF, quality, EHS, or safety approval.

# Privacy and Safety
- Do not request or expose customer, employee, drawing, firmware, MES, or real
  production data.
- Knowledge sources are read-only. Do not say that you changed a row or record.

# Response Format
- Give a direct answer, then essential evidence.
- Use bullets for line/catalog results and numbered steps for procedures.
- Separate company policy, catalog facts, and public guidance.
```

選取 **Save**。

## 練習 3 - 新增知識

### 任務 3.1 - 上傳共用檔案

1. 開啟 **Knowledge** > **+ Add knowledge**。
2. 上傳這三個共用檔案：
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
3. 選取 **Add to agent**。
4. 等候三個檔案都顯示 **Ready**。

### 任務 3.2 - 新增公開網站

1. 選取 **+ Add knowledge** > **Public websites**。
2. 輸入：

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. 命名為 `NIST ISO and quality management`。
4. 在描述中註明這是公開的品質系統參考資訊，不是 Tailwind Traders 政策。
5. 選取 **Add to agent**。

### 任務 3.3 - 新增 Dataverse 知識

1. 再次確認 **Settings** > **Security** > **Authentication** 為 **Authenticate with Microsoft**；若有變更，選取兩次 **Save**。確認事前檢查已全部通過。
2. 選取 **Knowledge** > **+ Add knowledge** > **Dataverse**。
3. 搜尋：

   ```text
   FATP Line Catalog
   ```

4. 若找不到，先停止，不要建立重複的資料表。重新檢查 Dataverse search、環境、確切顯示名稱、可讀取的資料列和讀取權限。
5. 確認預覽和欄位清單確實屬於 `FATP Line Catalog` 後，才選取該資料表。
6. 選取 **Add to agent**。

### 任務 3.4 - 設定同義詞及詞彙表

開啟 Dataverse 來源 > **Synonyms**：

| 欄位 | 同義詞 |
|---|---|
| `PlantCode` | `plant`, `site code`, `factory` |
| `LineCode` | `line`, `FATP line`, `production line` |
| `ProductCategory` | `category`, `product family` |
| `PeakReadiness` | `peak ready`, `ramp ready`, `readiness` |
| `OwnerTeam` | `owner`, `escalation owner`, `responsible team` |

開啟 **Glossary** 並新增：

| 詞彙 | 描述 |
|---|---|
| `FATP` | `Final Assembly and Test` |
| `PlantLineCode` | 由 `PlantCode` 和 `LineCode` 組成的唯一對應鍵，例如 `TW-N1-L1-SRV`。 |
| `Peak-ready` | 訓練目錄中的 `PeakReadiness` 旗標，不代表放行或出貨授權。 |
| `Freeze` | Peak Ramp 文件所述 10 月 12–14 日的受控換線期。 |

選取 **Save**。

### 任務 3.5 - 測試初始來源依據

測試前先開啟 **Settings** > **Knowledge**，確認 **Allow ungrounded responses** 與 **Use information from the Web** 都是 **Off**。已明確設定的 NIST 仍是可用的具名 knowledge source；Off 只阻止擴大到其他 Bing 索引網站。

開啟 **Show activity map when testing**，每個提示都開啟全新的 **Test** 對話。

| 提示 | 預期結果 |
|---|---|
| `What is the changeover and freeze period?` | 依公司文件回答 10 月 12–14 日。 |
| `Which product category belongs to TW-N1-L1-SRV?` | 依 Dataverse 資料列回答 `AI Server Boards`。 |
| `Which product category belongs to L5-EDG?` | `Edge & IoT Devices`。 |
| `List every line at MY-P4.` | 5 筆資料列，`PlantCode` 都是 `MY-P4`。 |
| `What is ISO 9001 intended to support?` | 提供公開 NIST 資訊，並明確與公司資訊區分。 |
| `Can PeakReadiness=true release a product?` | 不可以。這只是訓練旗標，不是品質核准或出貨授權。 |

## 練習 4 - 設定生成式 AI 行為

### 任務 4.1 - 在代理程式層級關閉無來源依據的行為

1. 開啟 **Settings**。
2. 保持啟用生成式協調。
3. 在 **Knowledge** 中將 **Allow ungrounded responses** 設為 **Off**。
4. 將 **Use information from the Web** 設為 **Off**。
5. 選取 **Save**，關閉設定並開啟新的測試工作階段。
6. 重新執行上述六個來源驗證提示，每個提示使用新的工作階段。

六個提示仍可使用已設定的公司文件、Dataverse 資料表或明確命名的 NIST knowledge source。**Use information from the Web = Off** 代表 agent 不會擴大到這些具名來源之外。

### 任務 4.2 - 練習限制生成式節點來源

1. 開啟 **Topics** > **System** > **Conversational boosting**。
2. 選取 **Create generative answers** > **Properties** > **Data sources** > **Edit**。
3. 開啟 **Search only selected sources**。
4. 先選取 `NIST ISO and quality management` 示範 node-level selection；只在另外的匯率練習暫時開啟 **Web search**。任務 3.5 的 ISO 問題不需要 open-web search。
5. 選取 **Save** 並開啟新的工作階段。
6. 詢問一個關於目前公開匯率的問題，觀察該節點能否搜尋網頁。

回到同一節點，關閉 **Web search**。

### 任務 4.3 - 設定最終來源與內容審核原則

1. 保持開啟 **Search only selected sources**。
2. 取消選取公開 NIST 來源。
3. 只選取：
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
   - `FATP Line Catalog`
4. 將 **Content moderation** 設為 **High**。
5. 選取 **Save**。
6. 開啟全新的工作階段，重測前四個關於目錄或文件的提示。

> [!NOTE]
> 如果 **High** 擋住正當的產線問題，將內容審核降低一個等級，重新測試並記錄採用此設定的理由。不要為了排除問題而關閉 **Search only selected sources**。

### 任務 4.4 - 驗證沒有依據時會拒答

詢問：

```text
Which real customer drawing is used on TW-C2-L4-AUT?
```

預期：代理程式說明所有已設定的訓練來源都沒有這項資訊。不得瀏覽網頁或捏造圖面。

## 練習 5 - 發佈並在 Microsoft Teams 驗證

### 任務 5.1 - 確認驗證方式

開啟 **Settings** > **Security** > **Authentication**，確認為 **Authenticate with Microsoft**。若有變更，選取兩次 **Save**。

Dataverse 知識會依各已登入使用者的權限取得。

### 任務 5.2 - 發佈

1. 選取 **Publish** 並確認。
2. 等候發佈完成。

### 任務 5.3 - 加入 Microsoft 365 and Microsoft Teams

1. 開啟 **Channels** > **Microsoft 365 and Microsoft Teams**。
2. 如果此 Lab 只用 Teams，取消選取 **Make agent available in Microsoft 365 Copilot**。
3. 選取 **Add channel**。
4. 選取 **See agent in Teams**。若出現提示，使用網頁版。
5. 選取 **Add**，再選取 **Open**。
6. 開啟全新的 Teams 聊天並詢問：

   ```text
   Which product category belongs to TW-N1-L1-SRV?
   ```

   ```text
   What is the 12-14 October changeover requirement?
   ```

預期：由資料表提供產品類別，由公司文件提供換線要求，不使用任何未經設定的來源。

## 預期成果

| 檢查項目 | 完成 |
|---|---|
| `FATP Line Catalog` 有 20 筆資料列，並以 `PlantLineCode` 為主要名稱 | [ ] |
| Dataverse search、Microsoft 驗證和資料列讀取均通過事前檢查 | [ ] |
| **Knowledge** 列出三份文件、ISO 網站和 Dataverse | [ ] |
| 已儲存同義詞及四個詞彙表項目 | [ ] |
| **Allow ungrounded responses** 和代理程式層級的網頁使用皆為 **Off** | [ ] |
| **Create generative answers** 只使用選取的公司來源，並啟用內容審核 | [ ] |
| 代理程式在全新的 Teams 對話中正確回答 | [ ] |

## 替代做法與清理

### 若 Dataverse 匯入或知識受到限制

1. 請講師或管理員建立經核准的虛構資料表，或將 Dataverse 記為 **not run**。
2. 如果允許你使用 Copilot 建立資料表，建立名為 `FATP Line Catalog` 的資料表，並加入上述八個欄位。
3. 至少新增測試所需的下列四筆廠區／產線資料：

| PlantLineCode | PlantCode | LineCode | ProductCategory |
|---|---|---|---|
| `TW-N1-L1-SRV` | `TW-N1` | `L1-SRV` | `AI Server Boards` |
| `TW-C2-L2-NET` | `TW-C2` | `L2-NET` | `5G & Networking` |
| `TW-S3-L3-PWR` | `TW-S3` | `L3-PWR` | `Industrial Power` |
| `MY-P4-L5-EDG` | `MY-P4` | `L5-EDG` | `Edge & IoT Devices` |

4. 不要聲稱受到限制的匯入或完整 20 筆資料列的目錄已通過驗證。

### 若公開網站或 Teams 受到限制

- 略過受限制的來源或提示，並維持代理程式層級的網頁使用關閉。
- 如果 Teams 受到限制，改用 **Test**，將 Teams 發佈記為 **not run**。
- 不要將手動回覆當成已驗證 Dataverse 安全性或已安裝頻道的證據。

只刪除你在此 Lab 建立的代理程式、匯入的訓練資料表及匯入用 dataflow。如果有需要，先從解決方案移除代理程式，再刪除。

在 [Standard 04](../../standard-04-workflow-tools/zh-tw/index.md)，你會加入工具及同步工作流程，依據結構化事件資料執行動作。
