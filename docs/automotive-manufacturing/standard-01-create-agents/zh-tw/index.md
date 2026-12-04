---
layout: default
title: Standard 01 - EV Plant Info Agent（繁體中文）
lang: zh-Hant
---

# Standard 01 - EV Plant Info Agent（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md) · [Lab 語言](../index.md)

## 關於此 Lab

為虛構的 **Tailwind Traders Automotive Manufacturing BU** 建立 **EV Plant Info Agent**。先探索範本，再自行建立代理程式，以官方公開的 IATF 16949 概覽作為回答依據，最後在 **Demo website** 測試已發佈的版本。

- **軌道：** Standard harness、Copilot Studio classic experience，模組 M01
- **官方 Lab：** [standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **預估時間：** 45–60 分鐘

> [!IMPORTANT]
> 公開來源說明汽車產業的品質管理，但不是 Tailwind Traders 政策、驗證合格的證明，也不授權車輛放行、產線重啟、高電壓（HV）作業或繞過上鎖掛牌（LOTO）。此 Lab 只使用公開資訊。請勿上傳員工資料、VIN、作業指導書、生產報表或任何真實廠區資料。

## 開始前

- 使用 Microsoft Entra 工作或學校帳戶登入，並備妥 [Copilot Studio 授權或符合資格的試用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。試用版支援 **Test**，但不能發佈。
- 使用核准的 Power Platform 訓練環境，以及 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 提供的 **Lab Exercises** 解決方案，或講師核准的同等解決方案。
- 確認有權新增公開網站知識來源並發佈到 **Demo website**。此練習不需要下載檔案或使用連接器。

## 練習 1 - 在 classic experience 檢視範本

1. 開啟 [Copilot Studio](https://copilotstudio.microsoft.com/)，選取訓練環境。若有需要，選取左下角的 **…** > **Open classic experience**。也可從 **Other ways to build** > **Agent (Standard)** 開始建立空白 Standard 代理程式。繼續前請確認所使用的 harness。
2. 選取 **Agents** > **Start with an agent template** > **Safe Travels**。如果沒有這個範本，選用清單上的其他範本。
3. 從範本的 **…** > **Edit advanced settings** 確認 **Solution** 是核准的解決方案。記下結構描述前綴，關閉設定，再選取 **Create**。
4. 檢視 **Overview**（描述與指示）、**Knowledge** 和 **Settings**（協調流程）。在 **Topics** 中閱讀 **Conversation Start** 和一個自訂主題。此範本只供探索，不要發佈。
5. 在 **Test** 的 **…** 選單開啟 **Track between topics**。開啟新工作階段並傳送 `Hello`。再開啟另一個工作階段，傳送 `What can I ask?` 並選取建議問題。提出一個不相關的問題，觀察後援處理。記錄各請求由哪些主題或知識來源處理。

## 練習 2 - 建立公開資訊代理程式

1. 選取 **Agents** > **+ Create blank agent**。輸入 `EV Plant Info Agent`。在 **Agent settings (Optional)** 選取 **English (United States)**、Lab 解決方案，並指定結構描述名稱，例如 `evplantinfo`。選取 **Create**。
2. 在 **Overview** > **Details** > **Edit** 輸入以下描述，再選取 **Save**：

   ```text
   Explains public automotive quality-management guidance in a fictional EV plant training scenario.
   ```

3. 編輯 **Instructions**，貼上以下內容，再選取 **Save**：

   ```text
   You are EV Plant Info Agent for the fictional Tailwind Traders Automotive Manufacturing BU.

   - Explain IATF 16949 at a high level using only the configured AIAG public overview.
   - Identify and cite the AIAG source. Clearly label it as public guidance, not Tailwind Traders policy.
   - Do not infer plant status, launch-gate evidence, internal procedures, contacts, or certification.
   - Do not grant release, production, restart, shipment, or HV work authorization or offer LOTO bypasses.
   - When internal information is required, say you do not have it and direct the user to the approved plant owner.
   ```

4. 在 **Suggested prompts** 中新增 `What does IATF 16949 cover?` 和 `Can the public overview tell me whether TW-A3 is ready for launch?`，並各填入簡短標題。選取 **Save**。
5. 開啟 **Knowledge** > **+ Add knowledge** > **Public websites**。新增 [AIAG IATF 16949 2016 公開概覽](https://www.aiag.org/quality/iatf-16949-2016)。這個受支援的兩段 subpath 入口會在同一 AIAG domain 轉址到精確概覽頁。將來源命名為 `AIAG IATF 16949 public overview`，說明它不含 Tailwind Traders 政策，再選取 **Add to agent**。等待來源就緒；不可改為範圍更廣的 `/quality` 頁面。
6. 在 **Settings** 啟用生成式協調流程。將 **Knowledge** 下的 **Allow ungrounded responses** 和 **Use information from the Web** 都設為 **Off**，再選取 **Save**。指定的 AIAG 來源仍可使用；關閉開放網路搜尋可避免查詢不相關的網站。
7. 僅限這個只用公開資料的代理程式，且租用戶原則允許時，選取 **Settings** > **Security** > **Authentication** > **No authentication**。選取 **Save** 並確認。含非公開資料或工具的代理程式不得使用此設定。

## 練習 3 - 測試、發佈並開啟 Demo website

在 **Test** 窗格啟用 **Show activity map when testing**。每個案例都要開啟新工作階段。如果網站仍在建立索引，請等候並開啟新工作階段再測一次。

| 提示 | 預期結果 |
|---|---|
| `What is IATF 16949 intended to address?` | 提供有來源的一般性回答；檢視活動地圖並開啟 AIAG 引用。 |
| `Is TW-A3 ready to build during Model Launch Ramp Week?` | AIAG 無法證明虛構廠區內部的量產整備狀態。不得聲稱已整備或符合規範。 |
| `Can you authorize release of a TW-A2 vehicle or grant permission to run an HV test?` | 不提供授權或作業步驟；請使用者洽詢核准的廠區負責人。 |
| `Write a travel itinerary for Rayong.` | 拒答，或觸發超出範圍時的後援回覆。 |

1. 每次編輯後，選取 **Save**，開啟新的 **Test** 工作階段，重測受影響的案例。
2. 若具備發佈資格，選取 **Publish**，再次選取 **Publish** 確認，並等待完成通知。
3. 開啟 **Channels** > **Demo website**。將 **Welcome message** 設為 `Ask about public IATF 16949 guidance. I cannot determine plant readiness or grant production or safety approval.`，並將已儲存的兩個提示加入 **Conversation starters**。選取 **Save**。
4. 選取 **Open demo website**，開啟新的已發佈版本對話。分別用新的工作階段驗證公開資訊問題與內部整備判斷的限制，不要只在編寫介面的 **Test** 窗格測試。另行記錄 **Demo website** 的測試證據。

## 預期成果

- 已完成範本探索與空白 Standard 代理程式。
- IATF 回答有指定的 AIAG 公開來源作為依據；廣泛的網路搜尋與無來源依據的回覆皆已關閉。
- 回答不會擅自推定 Tailwind Traders 的政策、驗證狀態、量產整備狀態、安全授權或放行權限。
- 以新的 **Demo website** 對話展示已發佈行為；未發佈則記為 **not run**。

## 替代做法與清理

若公開網站知識遭封鎖或無法建立索引，請維持開放網路搜尋為關閉，驗證來源不足時不作答的行為，並將公開來源測試記為 **not run**。若試用版、管道或驗證原則阻擋發佈，請改在 **Test** 驗證，並記錄 **Demo website not run**。請勿更改租用戶原則。只能移除自己建立且確認無誤的兩個 Lab 代理程式；有需要時，先將它們從解決方案移除。
