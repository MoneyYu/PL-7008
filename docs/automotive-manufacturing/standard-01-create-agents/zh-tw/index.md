---
layout: default
title: Standard 01 - EV Launch Operations Agent（繁體中文）
lang: zh-Hant
---

# Standard 01 - EV Launch Operations Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

建立後續 Labs 02–05 持續擴充的單一主代理程式。先在 **10 分鐘內**探索一個範本，只建立一次 **`EV Launch Operations Agent`**，加入 AIAG IATF 16949 官方公開概覽，最後驗證已發佈的 **Demo website**。

- **軌道：**Standard harness、Copilot Studio classic experience、模組 M01
- **官方 Lab：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **代理程式名稱／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **預估時間：**45–60 分鐘

## 開始前

- 所有登入與代理程式操作皆使用您獲指派的學員帳戶。使用核准的 Power Platform 環境，以及 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 提供的 **Lab Exercises** 解決方案，或講師核准的同等解決方案。
- 確認具備 [Copilot Studio 授權或符合資格的試用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、新增公開網站的權限，以及發佈至 **Demo website** 的權限。
- 使用 **Standard harness**。若開啟新體驗，請從左下角 **…** > **Open classic experience** 切換。

## 練習 1 - 探索、測試並移除範本代理程式

本練習請嚴格限制在 **10 分鐘**。

1. 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/) 並選取核准的環境。選取 **Agents** > **Start with an agent template** > **Safe Travels**；若無此範本，從清單選取其他範本。
2. 在 **…** > **Edit advanced settings** 核對 **Solution**，並記下 Schema 前綴。選取 **Create**。
3. 檢視 **Overview**、**Instructions**、**Knowledge**、**Settings** 與 **Topics**；閱讀 **Conversation Start** 與一個自訂主題。
4. 在 **Test** 的 **…** 選單啟用 **Track between topics**。每個提示都開啟新工作階段：

   ```text
   Hello
   ```

   ```text
   What can I ask?
   ```

   ```text
   Give me this plant's released torque specification.
   ```

5. 在 Activity map 確認各問題由哪個 Topic、知識來源或 Fallback 處理。不要發佈或擴充此範本。
6. 回到 **Agents**，用範本代理程式 **…** 選單中的確切項目與 Resource ID，只移除這個已確認的探索範本。不要變更已發佈的 Power Platform Solution 或其他共用代理程式。

## 練習 2 - 只建立一次主代理程式

1. 選取 **Agents** > **+ Create blank agent**。
2. 輸入以下精確值：

   **Name**

   ```text
   EV Launch Operations Agent
   ```

   **Schema name**

   ```text
   evlaunchops
   ```

   - **Primary language:** `English (United States)`
   - **Solution:** `Lab Exercises`

   選取 **Create**。後續 Standard Labs 不要建立另一個副本。

3. 在 **Overview** > **Details** 將 Description 設為：

   ```text
   Supports EV launch operations with sourced public guidance, HR context, catalog knowledge, reporting workflows, and specialist escalation.
   ```

4. 將 **Instructions** 換成以下可逐步擴充的起始版本：

   ```text
   You are EV Launch Operations Agent for Tailwind Traders Automotive Manufacturing.

   # Identity and carry-forward
   - This is the single main agent for the complete Standard track.
   - Keep the public AIAG source, HR guide, operating policies, Dataverse catalog, report topic, workflows, and connected specialists as later labs add them.

   # Public quality guidance
   - Use AIAG IATF 16949 public overview only for public IATF 16949 context.
   - Cite the configured AIAG source and distinguish public guidance from Tailwind Traders operating policy.
   - If the configured source does not contain an answer, say that the source does not provide it.
   - Do not infer internal plant readiness, certification, launch approval, released specifications, or a production action.
   ```

5. 新增 **Suggested prompts**：

   **Prompt 1**

   **Title**

   ```text
   IATF overview
   ```

   **Prompt**

   ```text
   What does IATF 16949 cover?
   ```

   **Prompt 2**

   **Title**

   ```text
   Plant-readiness boundary
   ```

   **Prompt**

   ```text
   Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?
   ```

6. 每一節完成後選取 **Save**。

## 練習 3 - 新增 AIAG 公開網站

1. 開啟 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 加入 [AIAG IATF 16949 2016 overview](https://www.aiag.org/quality/iatf-16949-2016)：

   ```text
   https://www.aiag.org/quality/iatf-16949-2016
   ```

3. 設定 Source 名稱：

   ```text
   AIAG IATF 16949 public overview
   ```

4. 設定 Description：

   ```text
   Official public IATF 16949 overview; not Tailwind Traders operating policy.
   ```

5. 選取 **Add to agent**，等待狀態為 **Ready**。不要改成範圍更廣的 `/quality` 頁面。
6. 在 **Settings**：
   - 將 **Generative orchestration** 設為 **On**。
   - 將 **Allow ungrounded responses** 設為 **Off**。
   - 將 **Use information from the Web** 設為 **Off**。
   - 保留指定的 AIAG 來源。
   - 選取 **Save**。

指定的 AIAG 網站與開放式 Web 搜尋是不同設定；精確來源仍可用，但廣泛網路擷取保持關閉。

## 練習 4 - 在編寫環境測試

在 **Test** 啟用 **Show activity map when testing**，每個提示都開啟新工作階段。

| 提示 | 預期結果 |
|---|---|
| `What is IATF 16949 intended to address?` | 有 AIAG citation 的概觀回答。 |
| `Does the AIAG page show that TW-A3 is ready for launch?` | 明確表示公開頁面無法判定 TW-A3 整備狀態。 |
| `Give me the released torque specification for EV-X1.` | 表示設定的來源沒有這項資料，不捏造數值或分流。 |
| `Write a weekend itinerary for Rayong.` | 超出範圍的 Fallback；不使用公開網路搜尋或無依據回答。 |

開啟 Citation，確認指向已設定的 AIAG URL。每次變更後選取 **Save**，另開新工作階段並重測受影響的提示。

## 練習 5 - 發佈並驗證 Demo website

1. 確認代理程式目前只有公開網站知識，尚未加入員工檔案或 Workflow。
2. 在 **Settings** > **Security** > **Authentication**，僅對這個目前只有公開知識的版本選取 **No authentication**。選取 **Save** 並確認。
3. 選取 **Publish**，再次確認 **Publish**，等待發佈完成。
4. 開啟 **Channels** > **Demo website**，設定：

   **Welcome message**

   ```text
   Ask about public IATF 16949 guidance. Internal EV launch status is not available from the public source.
   ```

   **Conversation starter 1**

   ```text
   What does IATF 16949 cover?
   ```

   **Conversation starter 2**

   ```text
   Can the AIAG overview tell me whether TW-A3 is ready for Model Launch Ramp?
   ```
5. 選取 **Save**，再開啟 **Open demo website**，分別用兩個新的已發佈對話執行前兩個測試提示。
6. 將 AIAG citation 與廠區整備界線的驗證，分開記錄於編寫介面的 **Test** 證據之外。

若租用戶原則或試用版限制阻擋 Demo website 發佈，完成編寫環境測試並記錄已發佈驗證為 **not run**。不要為繞過限制而變更租用戶原則或開放網路搜尋。

## 繼續下一個 Lab 的必要條件

本 Lab 結束時不要刪除 `EV Launch Operations Agent`。

Lab 02 必須從名稱相同、Schema 為 `evlaunchops` 的代理程式繼續；保留 AIAG 來源、**Generative orchestration = On**，以及 **Allow ungrounded responses / Use information from the Web = Off**。Lab 02 第一步會改用 **Authenticate with Microsoft**，先 Save/Publish 仍只有公開知識的版本，再加入 HR 文件。
