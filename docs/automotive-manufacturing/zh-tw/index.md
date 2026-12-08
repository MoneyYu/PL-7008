---
layout: default
title: PL-7008 汽車製造業實作 Lab
lang: zh-Hant
---

# PL-7008 汽車製造業實作 Lab

[English](../index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 PL-7008 實作 Lab 首頁](../../zh-tw/index.md)

**Tailwind Traders Automotive Manufacturing BU** 是一個擁有四座工廠及 HQ / Vehicle Engineering 的汽車與電動車製造事業部。

| 廠區 | 地點與職能 |
|---|---|
| `TW-A1` | 台中，車身與沖壓 |
| `TW-A2` | 彰化，總組裝 |
| `TW-A3` | 台南，電池與動力系統 |
| `TH-A4` | 泰國羅勇，EV 電池包與次組裝 |

**3 月 12–14 日**為試產線凍結與換線期，接著是 **Model Launch Ramp Week（3 月 15–21 日）**。Lab 涵蓋人資政策、量產爬坡整備知識、品質停線事件回報、工裝與高電壓（HV）安全、圍堵告警及升級分流。

## 選擇軌道

請使用 Microsoft Entra 工作或學校帳戶，並為所選 track 使用同一個 persistent Power Platform training 或 developer environment。Standard track 會建立並全程重用 **`EV Launch Operations Agent`**；Microsoft Copilot track 會建立並全程重用 **`EV Launch Operations Assistant`**。請使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises** solution，或講師核准的 solution。

| 軌道 | 編寫體驗 | 授權與環境檢查 |
|---|---|---|
| Standard · M01–M04 + Lab 05 | **Standard harness**，Copilot Studio **classic experience**。若先開啟新體驗，請選 **Open classic experience**。 | 使用合格的 [Copilot Studio 授權或試用](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)，並確認 persistent environment、Dataverse、connectors 與 publish 權限。 |
| Copilot · Labs 01–05 | **Microsoft Copilot harness**，Copilot Studio 新體驗。 | 確認可使用此 harness 與 [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)。Build、Dataverse tool calls、workflow、connected-agent delegation 與 evaluation 可能在 publish 前消耗點數。 |

[比較 Copilot Studio harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)。請使用各 Lab 指定的 harness；兩者的編寫介面與功能不能互換。

## Lab 與先決條件

| 軌道 / 模組 | Automotive Manufacturing Lab | 其他必要條件 |
|---|---|---|
| Standard · M01 | [EV Launch Operations Agent](../standard-01-create-agents/zh-tw/index.md) · [語言](../standard-01-create-agents/index.md) | Public website knowledge 與 **Demo website** publish 權限。 |
| Standard · M02 | [Ask HR — EV Plant Leave Pre-check](../standard-02-manage-topics/zh-tw/index.md) · [語言](../standard-02-manage-topics/index.md) | HR PDF、custom entities/topics，以及 optional email 使用的核准 Outlook connection。 |
| Standard · M03 | [Dataverse Catalog Knowledge](../standard-03-manage-knowledge/zh-tw/index.md) · [語言](../standard-03-manage-knowledge/index.md) | **Environment Maker**、import/search 1,500-row parts catalog 的 Dataverse 權限、Microsoft authentication 與 Teams publication。 |
| Standard · M04 | [Quality Reporting and Agent Flows](../standard-04-workflow-tools/zh-tw/index.md) · [語言](../standard-04-workflow-tools/index.md) | Agent-flow 權限、核准的 Teams/Outlook destination，以及 1,500-row tracker 所需的 OneDrive for Business 與 **Excel Online (Business)**。 |
| Standard · Lab 05 | [Connected Agents A2A Capstone](../standard-05-multi-agent-a2a/zh-tw/index.md) · [語言](../standard-05-multi-agent-a2a/index.md) | 保留同一個 `EV Launch Operations Agent`，加入兩個 published same-environment specialists，並在 Teams 驗證 routing。 |
| Copilot · Lab 01 | [EV Launch Operations Assistant Foundations](../copilot-01-policy-agent/zh-tw/index.md) · [語言](../copilot-01-policy-agent/index.md) | HR PDF、file/public website knowledge，以及 persistent environment 權限。 |
| Copilot · Lab 02 | [Dataverse Inventory, OData, and Skill](../copilot-02-knowledge-tools-skills/zh-tw/index.md) · [語言](../copilot-02-knowledge-tools-skills/index.md) | 1,500-row tooling inventory 的 Dataverse table/import 權限、**Microsoft Dataverse** `List rows`、Skill upload、已驗證的 connector/DLP policy。 |
| Copilot · Lab 03 | [Launch Alert Workflow](../copilot-03-workflow-automation/zh-tw/index.md) · [語言](../copilot-03-workflow-automation/index.md) | Workflow 權限與一個明確核准的 Teams channel 或 Outlook mailbox。 |
| Copilot · Lab 04 | [Evaluate and Publish](../copilot-04-evaluate-publish/zh-tw/index.md) · [語言](../copilot-04-evaluate-publish/index.md) | **Evaluate**、**Classification**、**Capability use**、可運作的 Dataverse inventory tool 與 Teams publication 權限。 |
| Copilot · Lab 05 | [Connected Agents A2A Capstone](../copilot-05-multi-agent-a2a/zh-tw/index.md) · [語言](../copilot-05-multi-agent-a2a/index.md) | 保留同一個 `EV Launch Operations Assistant`，連接兩個 published specialists、重跑 Lab 04 tests，並在 Preview/Teams 驗證 delegation。 |

> [!NOTE]
> 請把 supplied 1,500-row datasets、agents、connections 與 action destinations 保留在核准的 persistent environment。執行 action 前務必確認 Teams、Outlook、Dataverse 或 OneDrive target。
