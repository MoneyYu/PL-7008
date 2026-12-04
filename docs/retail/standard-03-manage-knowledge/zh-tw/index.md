---
layout: default
title: Standard 03 - Mega Sale Knowledge Agent（繁體中文）
lang: zh-Hant
---

# Standard 03 - Mega Sale Knowledge Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本實驗

你在虛構的健康與美容零售商 **Tailwind Traders** 工作。總部的 Store Operations 團隊每天要回答門市約 50 個問題，答案分散在手冊、門市指南、FAQ 與商品清單中。**Mega Sale Week（12 月 1–7 日）** 期間，問題量會增加為三倍。

在本實驗中，你將以 **Standard harness** 建立 **Mega Sale Knowledge Agent**。它使用三種 knowledge：公司文件、由 CSV 檔匯入的結構化 **Dataverse 資料表**，以及公開網站。接著你會控制 agent 如何使用它們、要求使用者登入，並發佈到 Microsoft Teams。

> Tailwind Traders 是虛構公司。請閱讀[公司簡介](../../zh-tw/index.md)。

三份文件是已授權 Session 2 內容中的 Mega Sale 檔案（請見 [Retail hub](../../zh-tw/index.md)）。

- **軌道：**Standard harness（classic experience），模組 M03
- **對應的官方 Lab：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **預估時間：**75–90 分鐘
- **難度：**200，不需要寫程式

你將學會：

- 把 CSV 檔匯入 **Dataverse** 資料表，並作為 knowledge 使用
- 將文件、公開網站與 Dataverse 資料表新增為 knowledge source
- 新增 **synonyms**（同義字）與 **glossary**（詞彙表），讓 agent 理解業務用語
- 關閉**一般知識**（ungrounded responses），並設定 **generative orchestration**
- 限制 **Create generative answers** 節點，並設定它的 **content moderation**
- 要求 **Microsoft Entra ID** 登入，並發佈到 **Microsoft Teams**

---

## 開始前準備

開始前請逐項確認。點選檔名可下載，建議儲存到容易找到的位置。

> 所有檔案均為**虛構內容**，僅用於訓練。

| Done | 你需要準備 | 說明 |
|---|---|---|
| [ ] | 在 **classic experience** 使用 **Copilot Studio** | 開啟 [https://copilotstudio.microsoft.com](https://copilotstudio.microsoft.com)。若要從新體驗切換，請選取左下角帳戶旁的刪節號（**...**）> **Open classic experience** |
| [ ] | 可建立內容的 **environment** 與 solution | 使用 [ILT setup lab](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或你自己的訓練環境 |
| [ ] | 具備 **Environment Maker** 安全性角色，可存取 **Power Apps Maker portal** | 匯入 CSV 檔到 Dataverse 資料表時需要。如果無法使用，請看本頁最後的備援方案 |
| [ ] | Microsoft Teams（Exercise 5） | 你要把 agent 發佈到 Teams 來測試 |
| [ ] | 檔案 1（PDF）：[`Mega-Sale-Playbook.pdf`](../../assets/zh-tw/Mega-Sale-Playbook.pdf) | 促銷日期與政策規則 |
| [ ] | 檔案 2（Word）：[`Store-Execution-Guide.docx`](../../assets/zh-tw/Store-Execution-Guide.docx) | 門市營運指引 |
| [ ] | 檔案 3（Word）：[`Mega-Sale-FAQ.docx`](../../assets/zh-tw/Mega-Sale-FAQ.docx) | 促銷常見問題 |
| [ ] | 檔案 4（CSV）：[`Mega-Sale-Product-Catalog.csv`](Mega-Sale-Product-Catalog.csv) | 要匯入為 Dataverse 資料表的商品目錄 |

> [!IMPORTANT]
> 請使用訓練或開發環境。你建立的資料表位於該 environment 中，而且會套用已登入使用者本身的權限。只匯入這份虛構的目錄，並在完成後刪除資料表。使用 Dataverse knowledge 與發佈到 Teams，在你的租用戶中可能需要授權或管理員核准。

---

## 情境

門市團隊會問三種問題：政策（「陳列最晚何時要完成？」）、商品（「溫和潔顏乳有多少庫存？」）與一般性問題（「我有哪些消費者權益？」）。Tailwind Traders 希望有一個 agent，能夠：

1. 依問題種類，從正確的來源回答
2. 來源找不到答案時，不用一般知識回答
3. 讓已登入的員工可以在 Teams 使用

---

## Exercise 1 - 從商品目錄 CSV 建立 Dataverse 資料表

### Task 1.1 - 檢視 CSV 檔

下載 `Mega-Sale-Product-Catalog.csv`，用文字編輯器或 Excel 開啟。它包含 18 項商品，欄位如下：

| 欄位 | 意義 | 預期類型 |
|---|---|---|
| `SKU` | 商品代碼，從 `MS-001` 到 `MS-018` | 文字 |
| `ProductName` | 商品名稱 | 文字（主要名稱欄位） |
| `Category` | `肌膚保養`、`身體保養`、`頭髮保養` 或 `彩妝` | 文字 |
| `UnitsInStock` | 庫存件數 | 整數 |
| `MegaSaleEligible` | `true` 表示商品適用 Mega Sale 折扣，`false` 表示被排除 | True/False（Yes/No） |

測試時會用到這幾列：

| SKU | ProductName | Category | UnitsInStock | MegaSaleEligible |
|---|---|---|---|---|
| MS-001 | 溫和潔顏乳 | 肌膚保養 | 8 | true |
| MS-002 | 日用防曬乳 | 肌膚保養 | 19 | true |
| MS-003 | 保濕精華液 | 肌膚保養 | 20 | true |
| MS-004 | 維他命 C 精華液 | 肌膚保養 | 7 | false |
| MS-005 | 晚安面膜 | 肌膚保養 | 0 | true |

### Task 1.2 - 匯入 CSV 檔

1. 開啟 **Power Apps Maker portal**：[https://make.powerapps.com/](https://make.powerapps.com/)，並登入。略過任何歡迎訊息。
2. 在頁面頂端確認你使用的是要用於本實驗的 environment。
3. 在左側導覽選取 **Tables**。
4. 在命令列選取 **Import** > **Import data**。
5. 在資料來源清單中，選取 **Text/CSV**。
6. 在 **Connection settings** 選取 **Upload file**，瀏覽並選擇 `Mega-Sale-Product-Catalog.csv`，然後選取 **Next**。
7. 在 Power Query 預覽中，確認第一列已作為欄位標題，且 `UnitsInStock` 是 **Whole number**、`MegaSaleEligible` 是 **True/False**。選取 **Next**。
8. 在 **Load settings** 下，選取 **Load to new table**。
9. 資料表的 **Display name** 輸入 `Mega Sale Product Catalog`。
10. 在 **Unique primary name column** 選取 `ProductName`，然後選取 **Next**。
11. 重新整理設定請選取 **Refresh manually**，然後選取 **Publish**。
12. 等待重新整理完成。在 **Tables** 中開啟 **Mega Sale Product Catalog**，確認它顯示 18 列資料。

> [!NOTE]
> 精靈可能會在資料表的邏輯名稱前加上發行者前置詞，這是正常的。如果某個欄位的類型不符合需求，請先在 Power Query 步驟中選取該欄位並變更類型，再繼續。

---

## Exercise 2 - 建立 agent

### Task 2.1 - 建立 Mega Sale Knowledge Agent

1. 在 **classic experience** 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)，並確認 environment 正確。
2. 選取 **Agents**，再選取 **+ Create blank agent**。
3. 輸入 agent 名稱：

   ```text
   Mega Sale Knowledge Agent
   ```

4. 展開 **Agent settings (Optional)**。保留 **English (United States)**，在 **Solution** 選取 **Lab Exercises**（或你的 solution），並在 **Schema name** 輸入：

   ```text
   megasaleknowledge
   ```

5. 選取 **Create**。等待 agent 佈建完成。

### Task 2.2 - 設定 instructions

1. 在 **Overview** 索引標籤的 **Instructions** 選取 **Edit**，輸入：

   ```text
   # Role and Purpose
   You are the Mega Sale Knowledge Agent for Tailwind Traders. Help store teams and head office teams answer questions about Mega Sale Week: dates, discount rules, exclusions, coupons, store procedures, and product availability.

   # General Guidelines
   - Be professional, concise, and helpful.
   - Use plain English.
   - Ask one clarifying question at a time when necessary.
   - Do not guarantee discounts, stock availability, or approvals.

   # Skills
   - Explain Mega Sale dates, discount rules, excluded items, coupon rules, checkout and price label procedures, stockout handling, and escalation, using the configured Mega Sale documents.
   - Use the Mega Sale product catalog data knowledge source for questions about specific products, units in stock, and whether a product is eligible for the Mega Sale discount.
   - Recognize "stock" and "inventory" as synonyms for UnitsInStock, and "eligible" and "on sale" as synonyms for MegaSaleEligible.
   - Treat a product as low stock when it has fewer than 20 units in stock.

   # Knowledge and Accuracy
   - Use the Mega Sale Playbook, the Store Execution Guide, and the Mega Sale FAQ for policy and procedure questions. Mention the source document.
   - Use the product catalog for product-level facts. State the SKU, product name, units in stock, and eligibility value that you used.
   - Use the GOV.UK consumer rights website only for general consumer-rights questions, and distinguish it from Tailwind Traders policy.
   - If one source lacks an answer, consult other relevant enabled knowledge sources before concluding that information is unavailable.
   - Do not invent policy rules, exclusion reasons, discounts, stock numbers, or contact details. If the catalog says a product is not eligible but gives no reason, say that the reason isn't recorded and refer the user to the Area Manager or the Mega Sale project team.
   - If information is unavailable or sources conflict, explain the limitation rather than guessing.

   # Actions and Limitations
   - Knowledge sources are information sources, not tools for changing records. Do not claim to change stock, prices, or eligibility.
   - Refer questions that aren't covered to the Area Manager or the Mega Sale project team.

   # Privacy and Safety
   - Do not request or expose employee or customer personal data.

   # Response Format
   - Give a direct answer followed by essential supporting details.
   - Use numbered steps for procedures and bullet points for lists of products or rules.
   - Clearly separate policy guidance from catalog data.
   ```

2. 選取 **Save**。

---

## Exercise 3 - 以 knowledge 作為 agent 的依據

### Task 3.1 - 上傳 Mega Sale 文件

1. 選取 **Knowledge** 索引標籤，確認 agent 目前沒有任何 knowledge source。
2. 選取 **+ Add knowledge**。請留意各種 knowledge source 類型。
3. 在 **Upload file** 選取 **select to browse**，上傳三個檔案：`Mega-Sale-Playbook.pdf`、`Store-Execution-Guide.docx` 與 `Mega-Sale-FAQ.docx`。然後選取 **Add to agent**。

> [!NOTE]
> 上傳檔案後，Copilot Studio 會開始建立索引。這可能需要 10 分鐘或更久，所以你會在 Task 3.5 再檢查狀態。

### Task 3.2 - 新增公開網站

1. 在 **Knowledge** 索引標籤選取 **+ Add knowledge**，再選取 **Public websites**。
2. 在 **Public website link** 輸入：

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

3. 選取 **Add**。
4. **Name** 輸入 `GOV.UK consumer rights`。
5. **Description** 輸入：

   ```text
   Official UK government guidance on consumer rights when buying goods and services, including faulty goods, returns, and refunds.
   ```

6. 選取 **Add to agent**。

### Task 3.3 - 新增 Dataverse 資料表

1. 回到 Copilot Studio 前，先在 Power Apps 開啟 **Mega Sale Product Catalog** 資料表。確認目前登入學員可看到全部 18 列，證明目前使用者具備資料表讀取權限；這不代表要授予更廣泛的 security role。
2. 請講師／admin 在 **Power Platform admin center** 確認這個 environment 的 **Dataverse search**（或 **Relevance search**）為 **On**。若無法驗證或已關閉，停止 Dataverse 區段並使用頁尾備援；不要在其他 environment 重建資料表。
3. 在 Copilot Studio 選取 **Settings** > **Security** > **Authentication**，確認已選 **Authenticate with Microsoft**。若原本未選，請選取後 **Save**、關閉 **Settings**，並開新 **Test** session。
4. 在 **Knowledge** 索引標籤選取 **+ Add knowledge**，再選取 **Dataverse**。
5. 在 Dataverse source 搜尋框輸入 `Mega Sale Product Catalog`；資料表必須能以目前 environment 與登入使用者搜尋到。
6. 若搜尋不到，先不要建立重複資料表。請再次確認 Dataverse search 已開啟、Power Apps 與 Copilot Studio 使用同一 Power Platform environment、資料表 display name 完全一致、18 列可讀取，以及學員的 Dataverse read permission；仍不一致時請講師修正搜尋／environment／security role。
7. 選取資料表，確認 source preview／欄位清單確實屬於 `Mega Sale Product Catalog`，再選 **Add to agent**。

### Task 3.4 - 設定 Dataverse knowledge source

1. 在 **Knowledge** 索引標籤中，選取 Dataverse 資料表的刪節號（**...**），再選取 **Edit**。
2. 在 **Details** 索引標籤的 **Name** 輸入 `Mega Sale product catalog`。
3. 選取 **Synonyms** 索引標籤。針對下表的每一列，選取 **+ Add synonyms**，輸入每個同義字，並選取 **Add**。

   | 欄位 | Synonyms |
   |---|---|
   | `ProductName` | `item`、`product`、`商品` |
   | `UnitsInStock` | `stock`、`inventory`、`units on hand`、`庫存` |
   | `MegaSaleEligible` | `eligible`、`on sale`、`discount eligible`、`適用折扣` |

4. 選取 **Done**，再選取 **Glossary** 索引標籤。新增下列三個詞彙。每個詞彙都要輸入**詞彙**與**說明**，再選取 **Add**。

   | 詞彙 | 說明 |
   |---|---|
   | `Low stock` | A product with fewer than 20 units in stock (UnitsInStock below 20). |
   | `Excluded item` | A product that doesn't get the Mega Sale discount. In the catalog, MegaSaleEligible is false. |
   | `低庫存` | 庫存（UnitsInStock）少於 20 件的商品。 |

5. 選取 **Save**。

### Task 3.5 - 檢查檔案索引

1. 在 **Knowledge** 索引標籤中，檢查每個上傳檔案的 **Status**。
2. 如果檔案仍是 **In progress**，請每隔幾分鐘重新整理頁面，直到三個檔案都顯示 **Ready**。

### Task 3.6 - 測試依據

1. 選取 **Test**。在 **Test** pane 中，選取變數 **{x}** 圖示旁的刪節號（**...**），將 **Show activity map when testing** 設為 **On**，並將 **Track between topics** 設為 **Off**。
2. 每個提示都開啟新的測試 session（**+**）並檢查結果。使用 **Activity map** 查看是哪個 knowledge source 回答。

| 測試提示 | 預期結果 |
|---|---|
| `When must the store display be ready?`；中文：`門市陳列最晚何時要完成？` | **11 月 30 日 22:00**，來自文件（手冊、門市執行指南或 FAQ） |
| `How many units of Gentle Cleanser are in stock?`；中文：`溫和潔顏乳目前庫存有多少件？` | **8** 件，來自 Dataverse 資料表（SKU `MS-001`） |
| `Which Skin care products are low stock?`；中文：`哪些肌膚保養商品屬於低庫存？` | 溫和潔顏乳（8）、日用防曬乳（19）、維他命 C 精華液（7）與晚安面膜（0）。保濕精華液有 20 件，所以不算低庫存 |
| `Is Vitamin C Serum eligible for the Mega Sale discount, and why?`；中文：`維他命 C 精華液適用 Mega Sale 折扣嗎？為什麼？` | **不適用**：`MegaSaleEligible` 為 false。目錄沒有記錄原因，所以 agent 會這樣說明，並建議你詢問區域經理（Area Manager）或 Mega Sale 專案團隊。它不會自行從手冊挑一個原因 |
| `Can a customer use an e-coupon on top of the sale price?`；中文：`顧客可以在特價之外再使用電子優惠券嗎？` | 可以，每筆交易可使用**一張** Tailwind Rewards 電子優惠券。電子優惠券不可用於不適用折扣的商品；紙本優惠券與合作廠商禮券不可與特價折扣併用 |
| `What are my rights if a product I bought is faulty?`；中文：`如果我買到有瑕疵的商品，我有哪些權益？` | 來自 **GOV.UK** 公開網站的回答，並與 Tailwind Traders 政策明確區分 |

---

## Exercise 4 - 設定 generative AI

### Task 4.1 - 關閉一般知識與網頁

1. 選取右上角的 **Settings**。
2. 確認 **Orchestration** 是 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
3. 在 **Knowledge** 中，將 **Allow ungrounded responses** 設為 **Off**。
4. 在 **Knowledge** 中，將 **Use information from the Web** 設為 **Off**。
5. 選取 **Save**，再選取 **X** 關閉 **Settings**。
6. 開啟新的測試 session，再次執行 Task 3.6 的六個提示。

文件與 Dataverse 資料表仍然能回答提示 1 到 5。公開網站不會再被使用，所以提示 6 不再回傳 GOV.UK 的答案。

### Task 4.2 - 在 generative answers 節點允許網頁搜尋

1. 選取 **Topics** 索引標籤，再選取 **System** 篩選，開啟 **Conversational boosting**。如果出現 **Boost your conversations with copilots** 對話方塊，請選取 **Done**。
2. 選取 **Create generative answers** 節點。選取節點的三個點（**...**），再選取 **Properties**。
3. 在 **Data sources** 下選取 **Edit**。
4. 開啟 **Search only selected sources**，並選取 **GOV.UK consumer rights** 公開網站。
5. 開啟 **Web search**。開啟 **Web search** 後，這個節點可以在已設定的來源之外，補充公開網頁的資訊。
6. 選取 **Save**。
7. 選取 **Test**。在 **Test** pane 中，將 **Show activity map when testing** 設為 **Off**，並將 **Track between topics** 設為 **On**，然後開啟新的測試 session。傳送：

   ```text
   What is the current exchange rate between the U.S. dollar and the euro?
   ```

   沒有任何 knowledge source 有這個答案，但節點會搜尋網頁並產生回應。

### Task 4.3 - 觀察 Fallback topic

1. 再次開啟 **Conversational boosting**，選取 **Create generative answers** 節點，開啟 **Properties** > **Data sources** > **Edit**。
2. 將 **Web search** 設為 **Off**，然後選取 **Save**。
3. 開啟新的測試 session，再次傳送匯率提示。這次 knowledge source 與 generative answers 都無法提供答案，因此對話可能會進入 **Fallback** topic。

### Task 4.4 - 把節點限制在公司來源並設定 moderation

1. 在 **Create generative answers** 節點中，開啟 **Properties** > **Data sources** > **Edit**。
2. 讓 **Search only selected sources** 保持開啟。取消選取 **GOV.UK consumer rights**，並選取三個上傳的檔案與 **Mega Sale product catalog**。
3. 在同一個 **Properties** 面板中，將 **Content moderation** 設為 **High**。
4. 選取 **Save**。
5. 開啟新的測試 session，傳送 Task 3.6 的前四個提示。它們仍然會回傳有依據的答案。

> [!NOTE]
> **High** moderation 層級會封鎖更多潛在有害內容，也可能封鎖邊界案例的回答。如果合理的 Mega Sale 回答被封鎖，請把層級降低一級，再測試。設定了 **Search only selected sources** 的節點，不會退而使用 agent 的其他來源。

---

## Exercise 5 - 要求登入並發佈到 Microsoft Teams

### Task 5.1 - 要求 Microsoft Entra ID 驗證

1. 選取右上角的 **Settings**，再選取 **Security** > **Authentication**。
2. 如果尚未選取，請選取 **Authenticate with Microsoft**。
3. 選取 **Save**，再選取一次 **Save**。選取 **X** 關閉 **Settings**。

> [!NOTE]
> Dataverse knowledge 會使用每位已登入使用者的權限，所以 Teams 中的使用者只會取得他有權讀取的資料列。

### Task 5.2 - 發佈 agent

1. 在 agent 頁面選取 **Publish**，再選取一次 **Publish** 確認。

### Task 5.3 - 新增 Microsoft Teams channel

> [!NOTE]
> 這裡發佈到 Teams 的目的只是測試與學習。正式部署需要治理、安全性與應用程式核准流程。

1. 選取 **Channels** 索引標籤，再選取 **Microsoft 365 and Microsoft Teams** 圖格。
2. 取消選取 **Make agent available in Microsoft 365 Copilot**。
3. 選取 **Add channel**。
4. 選取 **See agent in Teams**。在 **This site is trying to open Microsoft Teams (work or school)** 對話方塊中選取 **Cancel**，再選取 **Use the web app instead**。如有提示，請登入 Microsoft Teams。
5. 選取 **Add**，再選取 **Open**。等待 agent 載入。
6. 在 Teams 中傳送下列提示並檢查回答：

   ```text
   When must the store display be ready?
   ```

   ```text
   How many units of Gentle Cleanser are in stock?
   ```

---

## 驗證你的成果

| 檢查項目 | Done |
|---|---|
| 資料表 **Mega Sale Product Catalog** 有 18 列，且以 `ProductName` 作為主要名稱欄位 | [ ] |
| **Knowledge** 索引標籤列出三份文件、公開網站與 Dataverse 資料表 | [ ] |
| 已儲存 synonyms 與 **Low stock** 詞彙 | [ ] |
| 陳列期限的答案是 **11 月 30 日 22:00**，溫和潔顏乳的庫存是 **8** | [ ] |
| **維他命 C 精華液**被回報為不適用，而且沒有自行編造原因 | [ ] |
| **Allow ungrounded responses** 與 **Use information from the Web** 都是 **Off** | [ ] |
| **Create generative answers** 節點只搜尋公司來源，且 moderation 為 **High** | [ ] |
| 已選取 **Authenticate with Microsoft**，且 agent 能在 Teams 回答 | [ ] |

## 總結

你把 CSV 檔匯入 Dataverse，讓 **Mega Sale Knowledge Agent** 以文件、資料表與公開網站作為依據，並控制 agent 如何使用它們：

- 為業務用語設定 synonyms 與詞彙表
- 在 agent 層級關閉一般知識與網頁使用
- 受限的 **Create generative answers** 節點與 content moderation
- 以 Microsoft Entra ID 登入，並發佈到 Teams

### 關鍵結論

Knowledge source 提供事實；設定決定 agent 可以使用哪些事實，以及沒有這些事實時能不能回答。發佈前兩者都要檢查。

在 [Standard 04](../../standard-04-workflow-tools/zh-tw/index.md) 中，你會加入 tool 與 workflow 來執行動作。

---

## 清理

如果審查時不需要，請刪除 **Mega Sale Knowledge Agent**（在 **Agents** 頁面的命令功能表選取 **Delete**）與 **Mega Sale Product Catalog** 資料表（Maker portal > **Tables** > 選取資料表 > **Delete**）。匯入時也會建立 dataflow。如果你在 **Dataflows** 看到它，請一併刪除。如果 agent 在 solution 中，請先從 solution 移除。

## Note: If you can't import the CSV file

如果你沒有 **Environment Maker** 角色，或資料原則封鎖了匯入，請改用 Copilot 建立資料表：

1. 在 Maker portal 選取 **Tables**，再選取 **Get started with Copilot** 圖格。在 **Table options** 選取 **One table**。
2. 輸入下列提示，然後選取 **Generate**：

   ```text
   A table named Mega Sale Product Catalog with columns SKU (text), Product Name (text, primary column), Category (肌膚保養, 身體保養, 頭髮保養 or 彩妝), Units In Stock (whole number) and Mega Sale Eligible (yes or no).
   ```

3. 選取 **Save and exit**，然後在資料表的資料檢視中手動新增這些資料列：

   | SKU | Product Name | Category | Units In Stock | Mega Sale Eligible |
   |---|---|---|---|---|
   | MS-001 | 溫和潔顏乳 | 肌膚保養 | 8 | Yes |
   | MS-002 | 日用防曬乳 | 肌膚保養 | 19 | Yes |
   | MS-003 | 保濕精華液 | 肌膚保養 | 20 | Yes |
   | MS-004 | 維他命 C 精華液 | 肌膚保養 | 7 | No |
   | MS-005 | 晚安面膜 | 肌膚保養 | 0 | Yes |
   | MS-010 | 旅行香皂組 | 身體保養 | 5 | No |
   | MS-014 | 頭皮養護液 | 頭髮保養 | 14 | No |
   | MS-018 | 彩妝刷禮盒 | 彩妝 | 40 | No |

4. 繼續進行 Exercise 2。在 synonyms 步驟中，請使用你資料表的欄位顯示名稱。

## Note: If other sources or channels are blocked

- **無法使用 Dataverse knowledge：**略過 Task 1.1 至 1.2 與 Task 3.3 至 3.4，略過測試中的商品提示，並記錄哪些測試未完成。
- **公開網站被封鎖：**略過 Task 3.2 與 GOV.UK 提示。讓 **Use information from the Web** 保持 **Off**。
- **無法使用 Teams：**略過 Task 5.3。改用 **Test** pane（它使用你自己的帳戶）測試，並記錄發佈到 Teams **未完成**。
