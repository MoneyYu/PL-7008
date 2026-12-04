---
layout: default
title: PL-7008 零售業實作 Lab
lang: zh-Hant
---

# PL-7008 零售業實作 Lab

[English](../index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 PL-7008 實作 Lab 首頁](../../zh-tw/index.md)

**Tailwind Traders** 是一家虛構的健康與美容零售商，經營實體門市與線上商店。**Mega Sale Week（12 月 1–7 日）**期間，Store Operations 需要一致的折扣、陳列、庫存與事件處理資訊。HR 則依人資指南中的適用規則，檢查申請是否落在 **11 月 28 日至 12 月 7 日**的請假限制期間。這些 Lab 運用上述情境，在 Copilot Studio 練習兩種 agent 建置方式。

> [!NOTE]
> Retail Lab 經原作者授權，改編自 [Kristen Chan（`kristenchan/Agent-Retail`）](https://github.com/kristenchan/Agent-Retail) 的 **Microsoft Copilot Studio（Session 2）**，來源 commit 為 [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842)。共 **12 個 Session 2 PDF/DOCX 檔案**（每種語言四個）逐位元原樣複製至 Retail 共用資產：`Employee-Leave-and-Benefits-Guide.pdf`、`Mega-Sale-Playbook.pdf`、`Store-Execution-Guide.docx` 與 `Mega-Sale-FAQ.docx`。本課程另行提供的 CSV、XLSX、設備政策 PDF 與 Skill ZIP 是補充資產。Session 1（Microsoft 365 Copilot Agent Builder）不在 Lab 範圍內。

## 選擇軌道

請先準備 Microsoft Entra 工作或學校帳戶，以及可建立 agent 和所需資產的 Power Platform 訓練或開發環境。Standard 軌道請使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 建立的 **Lab Exercises** solution，或另一個核准的訓練 solution，並下載各 Lab 頁面列出的檔案。

| 軌道 | Harness 與編寫體驗 | 授權與環境檢查 |
|---|---|---|
| Standard · M01–M04 | **Standard harness**，Copilot Studio **classic experience**。若目前在新體驗，請選擇 **Open classic experience**。 | 使用 [Copilot Studio 授權或合格試用](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。試用版可建立 agent 並使用 **Test**，但不能發佈 agent。完整練習需要確認容量、連線與發佈權限；功能受限的 Teams 方案不提供 generative orchestration。 |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**，Copilot Studio 新體驗。 | 確認租用戶可使用此 harness，且訓練環境具備 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。建置、測試、執行 workflow 與評估可能在發佈前就消耗點數。請管理員確認容量及功能可用性。 |

選擇前可[比較 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。兩軌的編寫體驗不同，請使用各 Lab 指定的 harness。

## Lab 與先決條件

| 軌道 / 模組 | Retail Lab | 完成整個練習所需的其他條件 |
|---|---|---|
| Standard · M01 | [Mega Sale Info Agent](../standard-01-create-agents/zh-tw/index.md) · [語言](../standard-01-create-agents/index.md) | 可使用範本與公開網站 knowledge，並有權發佈至 **Demo website**。 |
| Standard · M02 | [Ask HR Leave Pre-check](../standard-02-manage-topics/zh-tw/index.md) · [語言](../standard-02-manage-topics/index.md) | 人資政策 PDF 與新增檔案 knowledge 的權限；選用郵件步驟需要訓練信箱與核准的 Outlook connector。 |
| Standard · M03 | [Mega Sale Knowledge Agent](../standard-03-manage-knowledge/zh-tw/index.md) · [語言](../standard-03-manage-knowledge/index.md) | **Environment Maker** 及匯入目錄所需的 Dataverse 權限；公開網站存取；Microsoft Entra ID 與發佈至 Microsoft Teams 的權限。 |
| Standard · M04 | [Mega Sale Issue & Operations Agent](../standard-04-workflow-tools/zh-tw/index.md) · [語言](../standard-04-workflow-tools/index.md) | 可建立與發佈 agent flow；訓練用 Teams 頻道或 Outlook 信箱；存取追蹤表所需的 OneDrive for Business 與 **Excel Online (Business)**。 |
| Copilot · Lab 01 | [Retail Benefits & Leave Assistant](../copilot-01-policy-agent/zh-tw/index.md) · [語言](../copilot-01-policy-agent/index.md) | 人資政策 PDF 與新增檔案及公開網站 knowledge 的權限。 |
| Copilot · Lab 02 | [Store Equipment & Display Advisor](../copilot-02-knowledge-tools-skills/zh-tw/index.md) · [語言](../copilot-02-knowledge-tools-skills/index.md) | 訓練用 SharePoint 網站、建立與讀取清單的權限、使用 **Get items** 的權限，以及 Skills 存取權。 |
| Copilot · Lab 03 | [Mega Sale Action Alert Agent](../copilot-03-workflow-automation/zh-tw/index.md) · [語言](../copilot-03-workflow-automation/index.md) | 建立與執行 workflow 的權限，以及通知用的核准 Teams 頻道或 Outlook 信箱。 |
| Copilot · Lab 04 | [Retail Support Policy Agent + Escalation Specialist](../copilot-04-evaluate-publish/zh-tw/index.md) · [語言](../copilot-04-evaluate-publish/index.md) | 可發佈並連結 agent、可使用 **Evaluate**（含可用的 **Classification** 與 **Capability use**），以及發佈驗證用的訓練 Teams 頻道。 |

## 訓練資料與 connector 原則

> [!IMPORTANT]
> 公司、人物、政策範例及紀錄均為虛構，僅供訓練。請將 Lab 的 agent、連線、Dataverse 資料表、SharePoint 清單與 OneDrive 活頁簿留在核准的訓練環境或租用戶，與正式資料隔離。請使用自己的 Lab 活頁簿與核准的訓練收件者或頻道。不要上傳員工或顧客紀錄、共用正式環境認證，或寄到實際營運信箱。

- 權限、授權或租用戶資料原則限制 connector 或功能時，不要繞過原則。傳送前請確認目的地，並只使用管理員核准的 connector 與連線。Outlook 或 Teams 受限時，使用 Lab 允許的替代方案，或只在聊天中顯示摘要，不可聲稱已傳送。OneDrive/Excel 受限時，在聊天中保留報告，並將追蹤表步驟記為未執行。
- 若 connector、Dataverse、SharePoint 清單建立或 Skill 上傳無法使用，請依 Lab 指示採用核准的備援，或略過並記錄受影響的練習。僅在允許 **Create from blank** 時手動建立 Skill。備援不代表已驗證受限的整合。
- 若無法發佈，請改用 **Test** pane，並記錄通道檢查未完成。**Classification** 或 **Capability use** 若不可用，請記錄未執行；手動預覽可協助檢查，但不能取代這兩種自動評估。
