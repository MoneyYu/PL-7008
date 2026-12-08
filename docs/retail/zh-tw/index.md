---
layout: default
title: PL-7008 零售業實作 Lab
lang: zh-Hant
---

# PL-7008 零售業實作 Lab

[English](../index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 PL-7008 實作 Lab 首頁](../../zh-tw/index.md)

**Tailwind Traders** 是一家健康與美容零售商，經營實體門市與線上商店。**Mega Sale Week（12 月 1–7 日）**期間，Store Operations 需要一致的折扣、陳列、庫存與事件處理資訊；HR 則依人資指南檢查申請是否落在 **11 月 28 日至 12 月 7 日**的請假限制期間。

> [!NOTE]
> Retail Lab 經原作者授權，改編自 [Kristen Chan（`kristenchan/Agent-Retail`）](https://github.com/kristenchan/Agent-Retail) 的 **Microsoft Copilot Studio（Session 2）**，來源 commit 為 [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842)。共 **12 個 Session 2 PDF/DOCX 檔案**（每種語言四個）逐位元原樣複製至 Retail 共用資產：`Employee-Leave-and-Benefits-Guide.pdf`、`Mega-Sale-Playbook.pdf`、`Store-Execution-Guide.docx` 與 `Mega-Sale-FAQ.docx`。本課程另行提供的 CSV、XLSX、設備政策 PDF 與 Skill ZIP 是補充資產。Session 1（Microsoft 365 Copilot Agent Builder）不在 Lab 範圍內。

## 選擇軌道

請使用 Microsoft Entra 工作或學校帳戶，並為所選 track 使用同一個 persistent Power Platform training 或 developer environment。Standard track 會建立並全程重用 **`Mega Sale Operations Agent`**；Microsoft Copilot track 會建立並全程重用 **`Retail Operations Assistant`**。不要在後續 Lab 建立替代的 main agent。請使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或其他核准的 training solution。

| 軌道 | Harness 與編寫體驗 | 授權與環境檢查 |
|---|---|---|
| Standard · M01–M04 + Lab 05 | **Standard harness**，Copilot Studio **classic experience**。若先開啟新體驗，請選 **Open classic experience**。 | 使用合格的 [Copilot Studio 授權或試用](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)，並確認 persistent environment、Dataverse、所需 connectors 與 publish 權限。 |
| Copilot · Labs 01–05 | **Microsoft Copilot harness**，Copilot Studio 新體驗。 | 確認可使用此 harness 與 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。Build、Dataverse tool calls、workflow、connected-agent delegation 與 evaluation 可能在 publish 前消耗點數。 |

選擇前可[比較 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。兩軌的編寫體驗不同，請使用各 Lab 指定的 harness。

## Lab 與先決條件

| 軌道 / 模組 | Retail Lab | 完成整個練習所需的其他條件 |
|---|---|---|
| Standard · M01 | [Mega Sale Operations Agent](../standard-01-create-agents/zh-tw/index.md) · [語言](../standard-01-create-agents/index.md) | Template/public website 權限，以及 **Demo website** publish 權限。 |
| Standard · M02 | [Ask HR Leave Pre-check](../standard-02-manage-topics/zh-tw/index.md) · [語言](../standard-02-manage-topics/index.md) | HR policy PDF、file knowledge、custom entities/topics，以及 optional email 使用的核准 Outlook connection。 |
| Standard · M03 | [Dataverse Catalog Knowledge](../standard-03-manage-knowledge/zh-tw/index.md) · [語言](../standard-03-manage-knowledge/index.md) | **Environment Maker**、Dataverse 權限、可 import/search 1,500-row catalog、Microsoft authentication 與 Teams publication。 |
| Standard · M04 | [Issue Reporting and Agent Flows](../standard-04-workflow-tools/zh-tw/index.md) · [語言](../standard-04-workflow-tools/index.md) | Agent-flow 權限、核准的 Teams/Outlook destination，以及 1,500-row tracker 所需的 OneDrive for Business 與 **Excel Online (Business)**。 |
| Standard · Lab 05 | [Connected Agents A2A Capstone](../standard-05-multi-agent-a2a/zh-tw/index.md) · [語言](../standard-05-multi-agent-a2a/index.md) | 保留同一個 `Mega Sale Operations Agent`，建立兩個 same-environment specialists，並在 Teams publish/test。 |
| Copilot · Lab 01 | [Retail Operations Assistant Foundations](../copilot-01-policy-agent/zh-tw/index.md) · [語言](../copilot-01-policy-agent/index.md) | HR policy PDF、file/public website knowledge，以及 persistent environment 權限。 |
| Copilot · Lab 02 | [Dataverse Inventory, OData, and Skill](../copilot-02-knowledge-tools-skills/zh-tw/index.md) · [語言](../copilot-02-knowledge-tools-skills/index.md) | 1,500-row inventory 的 Dataverse table/import 權限、**Microsoft Dataverse** `List rows`、Skill upload、已驗證的 connector/DLP policy。 |
| Copilot · Lab 03 | [Retail Alert Workflow](../copilot-03-workflow-automation/zh-tw/index.md) · [語言](../copilot-03-workflow-automation/index.md) | Workflow 權限與一個明確核准的 Teams channel 或 Outlook mailbox。 |
| Copilot · Lab 04 | [Evaluate and Publish](../copilot-04-evaluate-publish/zh-tw/index.md) · [語言](../copilot-04-evaluate-publish/index.md) | **Evaluate**、**Classification**、**Capability use**、可運作的 Dataverse inventory tool 與 Teams publication 權限。 |
| Copilot · Lab 05 | [Connected Agents A2A Capstone](../copilot-05-multi-agent-a2a/zh-tw/index.md) · [語言](../copilot-05-multi-agent-a2a/index.md) | 保留同一個 `Retail Operations Assistant`，連接兩個 published specialists、重跑 Lab 04 tests，並在 Preview/Teams 驗證 delegation。 |

> [!NOTE]
> 請把 supplied 1,500-row datasets、agents、connections 與 action destinations 保留在核准的 persistent environment。執行 action 前務必確認 Teams、Outlook、Dataverse 或 OneDrive target。
