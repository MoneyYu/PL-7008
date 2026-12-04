---
layout: default
title: PL-7008 汽車製造業實作 Lab
lang: zh-Hant
---

# PL-7008 汽車製造業實作 Lab

[English](../index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 PL-7008 實作 Lab 首頁](../../zh-tw/index.md)

**Tailwind Traders Automotive Manufacturing BU** 是虛構的汽車與電動車製造事業部，有四座工廠及 HQ / Vehicle Engineering。

| 廠區 | 地點與職能 |
|---|---|
| `TW-A1` | 台中，車身與沖壓 |
| `TW-A2` | 彰化，總組裝 |
| `TW-A3` | 台南，電池與動力系統 |
| `TH-A4` | 泰國羅勇，EV 電池包與次組裝 |

**3 月 12–14 日**為試產線凍結與換線期，接著是 **Model Launch Ramp Week（3 月 15–21 日）**。Lab 涵蓋人資政策、量產爬坡整備知識、品質停線事件回報、工裝與高電壓（HV）安全、圍堵告警及升級分流。

> [!NOTE]
> **來源紀錄（append-only）：**所有共用與 Lab 專用資產都是為本訓練建立的 deterministic、original PL-7008 Automotive assets。Tailwind Traders 的廠區、車型專案、政策、庫存、聯絡方式與事件均為虛構。連結的公開參考資料獨立於虛構資產，不代表 Tailwind Traders 政策。

> [!IMPORTANT]
> 只在核准的訓練環境操作。不要上傳真實顧客、員工、車輛、供應商、生產或安全資料。Lab 不得用於核准生產、產品放行、重啟、重工、出貨、帶電作業或安全處置。實務上須遵循廠區核准的品質與安全流程，包括 IATF 16949 管制、扭矩追溯及 lockout/tagout（LOTO）。

## 選擇軌道

請使用 Microsoft Entra 工作或學校帳戶，以及具 maker 權限的 Power Platform 訓練或開發環境。使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或講師核准的 solution。

| 軌道 | 編寫體驗 | 授權與環境檢查 |
|---|---|---|
| Standard · M01–M04 | **Standard harness**，Copilot Studio **classic experience**。若先開啟新體驗，請選 **Open classic experience**。 | 需要符合條件的 [Copilot Studio 授權或試用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。試用版可編寫與 **Test**，不可發佈。另請確認 Dataverse、connector 與 channel 權限。 |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**，Copilot Studio 新體驗。 | 確認可使用此 harness、Dataverse 環境及 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。建置、執行 workflow、測試及評估可能在發佈前就消耗點數。 |

[比較 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。請使用各 Lab 指定的 harness；兩者的編寫介面與功能不能互換。

## Lab 與先決條件

| 軌道 / 模組 | Automotive Manufacturing Lab | 其他必要條件 |
|---|---|---|
| Standard · M01 | [EV Plant Info Agent](../standard-01-create-agents/zh-tw/index.md) · [語言](../standard-01-create-agents/index.md) | 公開網站 knowledge 與 **Demo website** 發佈權限 |
| Standard · M02 | [Ask HR — EV Plant Leave Pre-check](../standard-02-manage-topics/zh-tw/index.md) · [語言](../standard-02-manage-topics/index.md) | 共用 HR PDF、自訂 entity 與 topic、選用的核准 Outlook 連線 |
| Standard · M03 | [EV Launch Knowledge Agent](../standard-03-manage-knowledge/zh-tw/index.md) · [語言](../standard-03-manage-knowledge/index.md) | Dataverse search、建立 table 與讀取資料列的權限、Microsoft authentication 及 Teams |
| Standard · M04 | [Andon & Quality Escalation Agent](../standard-04-workflow-tools/zh-tw/index.md) · [語言](../standard-04-workflow-tools/index.md) | Agent flow、核准的 Teams/Outlook 目的地、OneDrive for Business 與 Excel Online (Business) |
| Copilot · Lab 01 | [EV Plant Benefits & Leave Assistant](../copilot-01-policy-agent/zh-tw/index.md) · [語言](../copilot-01-policy-agent/index.md) | 共用 HR PDF 與公開勞動參考資料 |
| Copilot · Lab 02 | [Assembly Tooling & HV Safety Advisor](../copilot-02-knowledge-tools-skills/zh-tw/index.md) · [語言](../copilot-02-knowledge-tools-skills/index.md) | 訓練 SharePoint site、list 權限、**Get items**、Skill 上傳或建立 |
| Copilot · Lab 03 | [Launch Gate Containment Alert Agent](../copilot-03-workflow-automation/zh-tw/index.md) · [語言](../copilot-03-workflow-automation/index.md) | Workflow 權限及一個確切核准的 Outlook 信箱或 Teams channel |
| Copilot · Lab 04 | [Plant Quality Policy Agent + IATF Escalation Specialist](../copilot-04-evaluate-publish/zh-tw/index.md) · [語言](../copilot-04-evaluate-publish/index.md) | 發佈與連結 agent、**Evaluate** 方法、Teams + Microsoft 365 channel 權限 |

## 資料、安全與 connector 原則

- 將檔案、agent、連線、Dataverse table、SharePoint list 及 workflow 留在訓練環境。不要把 VIN、作業指導書、圖面、credentials 或真實事件詳情放入對話、評估資料或螢幕截圖。
- Agent 可摘要提供的來源、記錄訓練回報或提供虛構的升級聯絡方式；不得認證符合規範、解除圍堵、繞過 LOTO、認定扭矩紀錄已驗證，或核准生產及安全作業。
- 執行前逐一固定並核對核准的信箱、site、list、workbook、Team/channel 及安裝目標。不要繞過 connector 或發佈原則；使用 Lab 的 fallback，並將未執行的整合記錄為 **not run**。
- 編輯後依指示 **Save** 或 **Publish**，再開啟新的 **Test** 或 **Preview** 對話。發佈後的 channel 結果請分開紀錄。清理時只移除自己建立且確認無誤的 Lab 資源。
