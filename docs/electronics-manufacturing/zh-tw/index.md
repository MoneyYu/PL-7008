---
layout: default
title: PL-7008 電子製造業實作 Lab
lang: zh-Hant
---

# PL-7008 電子製造業實作 Lab

[English](../index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 PL-7008 實作 Lab 首頁](../../zh-tw/index.md)

**Tailwind Traders Electronics Manufacturing BU** 是虛構的 EMS-ODM，涵蓋 AI server、5G/networking、industrial power、automotive electronics 與 edge/IoT 產品。事業部有 4 座 Final Assembly and Test（FATP）廠：桃園 `TW-N1`、新竹 `TW-C2`、高雄 `TW-S3`、檳城 `MY-P4`，以及 HQ/R&D。

每年 10 月 **12–14 日**為產線換線與生產凍結期，接著是 **Peak Shipment Week（10 月 15–21 日）**。這些 Lab 會使用這段受控期間，練習依據來源的人資回答、產線知識、事件回報、test fixture/ESD 建議、輪班交接告警，以及品質升級。

> [!NOTE]
> **來源紀錄（append-only）：**本 BU 使用的共用與 Lab 專用資產，都是只為這些訓練 Lab 建立的 deterministic、original PL-7008 Electronics assets。所有公司、廠區、產品、人員、政策、聯絡方式、庫存與事件資料均為虛構。

> [!IMPORTANT]
> 內容僅供訓練。請把所有 agent、檔案、連線、Dataverse table、SharePoint list、workflow 與 tracker 留在核准的訓練環境。不要上傳真實顧客、員工、生產、安全、品質或供應商資料。不要用這些 Lab 核准放行、停止出貨、繞過 IATF/EMS 控制或做出安全決策。

## 選擇軌道

請使用 Microsoft Entra 工作或學校帳戶，以及可建立 agent 與 Lab 資產的 Power Platform 訓練或開發環境。Standard 軌道可使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或其他核准的訓練 solution。

| 軌道 | Harness 與編寫體驗 | 授權與環境檢查 |
|---|---|---|
| Standard · M01–M04 | **Standard harness**，Copilot Studio **classic experience**。若先開啟新體驗，請選 **Open classic experience**。 | 需要 [Copilot Studio 授權或合格試用](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。試用版可使用 **Test**，但不能發佈；另需確認容量、Dataverse、connector 與 channel 權限。 |
| Copilot · Labs 01–04 | **Microsoft Copilot harness**，Copilot Studio 新體驗。 | 確認可使用此 harness 與 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。Build、Preview、workflow 與 evaluation 都可能在發佈前消耗點數。 |

兩條軌道使用不同的編寫體驗；請使用各 Lab 指定的 harness。[比較 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。

## Lab 與先決條件

| 軌道 / 模組 | Electronics Manufacturing Lab | 完成完整練習所需條件 |
|---|---|---|
| Standard · M01 | [FATP Ops Info Agent](../standard-01-create-agents/zh-tw/index.md) · [語言](../standard-01-create-agents/index.md) | 可使用 template 與公開網站；可發佈並在 **Demo website** 測試 |
| Standard · M02 | [Ask HR — Plant Leave Pre-check](../standard-02-manage-topics/zh-tw/index.md) · [語言](../standard-02-manage-topics/index.md) | 共用 HR PDF、檔案 knowledge，以及選用的核准 Outlook mailbox/connection |
| Standard · M03 | [Peak Ramp Knowledge Agent](../standard-03-manage-knowledge/zh-tw/index.md) · [語言](../standard-03-manage-knowledge/index.md) | Environment Maker、Dataverse search、可讀取的 Dataverse rows、Microsoft authentication 與 Teams publication |
| Standard · M04 | [Factory Incident & Escalation Agent](../standard-04-workflow-tools/zh-tw/index.md) · [語言](../standard-04-workflow-tools/index.md) | agent flow、核准的 Teams/Outlook destination、OneDrive for Business 與 Excel Online (Business) |
| Copilot · Lab 01 | [FATP Benefits & Leave Assistant](../copilot-01-policy-agent/zh-tw/index.md) · [語言](../copilot-01-policy-agent/index.md) | 共用 HR PDF 與核准的公開 labor reference |
| Copilot · Lab 02 | [Test Fixture & ESD Advisor](../copilot-02-knowledge-tools-skills/zh-tw/index.md) · [語言](../copilot-02-knowledge-tools-skills/index.md) | 訓練 SharePoint site、list 權限、**Get items** 與 Skill upload |
| Copilot · Lab 03 | [Peak Ramp Shift Handoff Alert Agent](../copilot-03-workflow-automation/zh-tw/index.md) · [語言](../copilot-03-workflow-automation/index.md) | workflow 權限與明確核准的訓練收件者或 channel |
| Copilot · Lab 04 | [Manufacturing Ops Policy Agent + Quality Escalation Specialist](../copilot-04-evaluate-publish/zh-tw/index.md) · [語言](../copilot-04-evaluate-publish/index.md) | 發佈／連結 agent、**Evaluate** 方法與 Teams + Microsoft 365 channel 權限 |

## 資料、安全與 connector 原則

- FATP 產線決策仍須遵循廠區核准的 process-control、quality、EHS 與 ESD 流程。Lab agent 只可摘要訓練資料，不得放行產品、停止或重啟產線、預留設備、承諾出貨，或取代主管／品質／安全核准。
- 不要把顧客名稱、圖面、韌體、credentials、裝置識別碼或正式生產紀錄放進 chat、測試資料或螢幕截圖。只使用提供的虛構 SKU 與 plant code。
- connector 或功能受限時，請勿繞過原則。採用 Lab 明示的 fallback，並記錄 **not run**；fallback 只驗證對話路徑，不能代替受限整合。
- 絕不可推測收件者或目的地。執行前，逐一確認 mailbox、SharePoint site、OneDrive workbook、Teams channel、connected agent 與 app-install target。
- 每次 Save 或 Publish 後都要開啟全新的 **Test** 或 **Preview** 對話。published-channel 結果要與編寫時測試分開紀錄。
