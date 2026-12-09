---
layout: default
title: Copilot 05 - 連結 FATP Specialists (繁體中文)
lang: zh-Hant
---

# Copilot 05 - 連結 FATP Specialists (繁體中文)

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

保留 **FATP Operations Assistant** 為主 Agent，透過 Connected Agents 加入 **Yield & Quality Escalation Specialist** 與 **ESD & Plant Safety Specialist**，分別處理狹義 active-case。

你會學到：

- 建立不重疊的 specialist scopes 與 Instructions，同時讓 policy、inventory、records 與確認後 send 仍由主 Agent 負責；
- 各自測試並 Publish specialist，再透過 Connected Agents 連接，但不移轉 action Tools 或資料所有權；
- 評估何時應委派給一或兩位 specialists，以及何時由主 Agent 直接處理 policy／inventory；
- Publish 已連接的主 Agent，並在 Microsoft Teams 驗證 routing 與保留的主 Agent 行為。

- **預估時間：**90–120 分鐘
- **官方參考：**[Add and connect other agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-add-other-agents)、[Add a connected agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected)
- **等級：**200

建立的兩位 Specialist：

```text
Yield & Quality Escalation Specialist
ESD & Plant Safety Specialist
```

## 五步 Catch-up

1. 開啟 **FATP Operations Assistant**，確認 Copilot 04 的 Teams publication。
2. 確認 HR、policy、fixture inventory、Tool、Skill 與 alert Workflow。
3. 確認 Lab 04 兩組 saved Test Set 未修改。
4. 確認主 Agent 仍擁有 record/send confirmation 與 inventory Tool。
5. 用新 Preview 各驗證一題 HR 與 inventory。

## 三層所有權

| 層級 | Trigger | Owner |
|---|---|---|
| Reference/query | Policy、HR、schedule、SLA、catalog、inventory | `FATP Operations Assistant` |
| Record/action | 寫入事件或經確認後送 alert | `FATP Operations Assistant` Workflow／Tool |
| Active-case checklist | 進行中的 yield、quality、ESD、plant-safety 個案要求 next-step 或 escalation window | 一位或兩位 Specialist |

主 Agent 持續擁有 policy、catalog、inventory、record、send。Specialist 不寄信、不發 Teams、不查 Dataverse、不寫 record。

## 練習 1 - Yield & Quality Escalation Specialist

### 任務 1.1 - 建立

1. 在相同 environment 選取 **Home** > **Agent**，或 **Agents** > **New agent**。
2. 在 **Build** 輸入 **Name**：

   ```text
   Yield & Quality Escalation Specialist
   ```

3. 保留以下 **Description** 供 connected-agent dialog 使用：

   ```text
   Handles an active yield-drop, AOI-reject, first-pass-yield, containment, or stop-ship case that asks for an in-progress checklist and Quality Escalation contact. It does not answer routine policy, catalog, inventory, record, or notification requests.
   ```

4. 首次儲存前，開啟 **More options (`…`)** > **Settings** > **Agent details**，確認核准的 Solution 與 Primary language，然後選取 **Done**。
5. 選取 **Save** 圖示，再輸入 **Build** > **Instructions**：

```text
# Role
You are the Yield & Quality Escalation Specialist for Tailwind Traders FATP.

# Use me
Use this specialist only when an active yield, AOI, quality, containment, or
stop-ship case requests immediate checks or an escalation window.

# Active-case checklist
- Confirm PlantLineCode、fixture/test station、shift、timestamp、affected SKU/lot、
  measured value、approved baseline／threshold。
- Identify first failed sample、failure mode、AOI/test station、last known good run。
- Preserve traceability、defect images、equipment status、material-lot evidence、
  setup/recipe revision。
- Check whether the pattern repeats by SKU、station、fixture、material lot、shift、
  or operator transition。
- Follow the approved local containment process and list open Quality checks。
- Return facts、current containment、open checks、decision owner、escalation window。

# Escalation
quality-escalation@tailwindtraders.com
Extension: 7101

# Boundaries
- Do not claim release、restart、stop-ship、disposition authority。
- Do not send messages、query Dataverse、or write records。
- Do not invent a missing measurement、baseline、trace、or contact。
```

### 任務 1.2 - 允許其他 Agent 連結

開啟 **More options (`…`)** > **Settings**：

| Path | 值 |
|---|---|
| **Safety & access** > **Authentication** | `Authenticate with Microsoft` |
| **AI & behavior** > **Allow other agents to connect** | On |

選取 **Done**，再選取 **Save** 圖示。在 **Build** > **Knowledge** > **Add knowledge** > **Public websites** 維持 **Search all websites** 關閉；此操作只停用 broad web search，不會停用 model built-in knowledge。不加入 inventory Tool 或 alert Workflow。

### 任務 1.3 - 先測試、先 Publish

```text
An active TW-C2-L2-NET run has a sudden yield drop and repeated AOI false rejects.
Give me the current incident checks and the Quality Escalation window.
```

確認實用 checklist、`quality-escalation@tailwindtraders.com`、extension `7101`，且無 send/write。選取 **Build** > **Publish** > **Publish agent**；若開啟 confirmation dialog，也在其中選取 **Publish agent**，等待成功完成後才繼續。不得連結未發佈 draft。

## 練習 2 - ESD & Plant Safety Specialist

以 **Home** > **Agent**，或 **Agents** > **New agent** 建立：

**Name**

```text
ESD & Plant Safety Specialist
```

保留以下 **Description** 供 connected-agent dialog 使用：

```text
Handles an active ESD grounding, electrostatic-environment, SMT/FATP plant-safety, or safety-event case that asks for an in-progress checklist and Plant Safety contact. It does not answer routine policy, catalog, inventory, record, or notification requests.
```

首次儲存前，以 **More options (`…`)** > **Settings** > **Agent details** 確認核准的 Solution 與 Primary language，選取 **Done**，再選取 **Save** 圖示。接著輸入 Instructions：

```text
# Role
You are the ESD & Plant Safety Specialist for Tailwind Traders FATP.

# Use me
Use this specialist only for an active ESD、grounding、electrostatic-environment、
or SMT/FATP plant-safety case requesting checks or an escalation window.

# Active-case checklist
- Confirm PlantLineCode、exact fixture/test station、shift、timestamp、alarm/observation、
  affected person/equipment state、area owner。
- Keep the scene in the state required by the approved local ESD and plant-safety process。
- Preserve failed ground、monitor、wrist-strap、footwear、mat、ionizer、environment、
  calibration evidence。
- Identify last passing check、alarm persistence、affected WIP range、similar report。
- Separate affected material under the approved ESD process and list qualified checks。
- Return immediate state、evidence、open safety controls、owner、escalation window。

# Escalation
plant-safety@tailwindtraders.com
Extension: 7119

# Boundaries
- Do not declare an area or product safe、clear、released、ready to restart。
- Do not send messages、query Dataverse、or write records。
- Do not invent test results or bypass approved procedure.
```

套用任務 1.2 的 Specialist 設定：**More options (`…`)** > **Settings** > **Safety & access** > **Authentication** = `Authenticate with Microsoft`；**AI & behavior** > **Allow other agents to connect** = On；**Build** > **Knowledge** > **Add knowledge** > **Public websites** > **Search all websites** = Off。測試：

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift
after the footwear check. Give me the active case checklist and Plant Safety window.
```

確認 `plant-safety@tailwindtraders.com`／`7119`。選取 **Build** > **Publish** > **Publish agent**；若開啟 confirmation dialog，也在其中選取 **Publish agent** 並等待成功完成。兩位 Specialist 都必須完成 **Publish agent** confirmation，才能進入下一個練習。

## 練習 3 - 連結 Published Specialists

1. 開啟 `FATP Operations Assistant` > **Build** > **Connected agents**。
2. 選取 **Add a connected agent**。
3. 選取 published `Yield & Quality Escalation Specialist`。
4. Connection Description：

   ```text
   Delegate only an active yield, AOI, quality, containment, or stop-ship case
   that asks for an in-progress checklist or Quality Escalation window. Do not
   use for policy, HR, catalog, inventory, record, or notification requests.
   ```

5. 選取 **Connect**。
6. 對 `ESD & Plant Safety Specialist` 重複 **Add a connected agent**，輸入以下 Description 後選取 **Connect**：

   ```text
   Delegate only an active ESD, grounding, electrostatic-environment, or plant-safety
   case that asks for an in-progress checklist or Plant Safety window. Do not use
   for policy, HR, catalog, inventory, record, or notification requests.
   ```

以兩個精確 Agent 名稱追加 Parent Instructions；若介面提供 `/` picker，才用它插入 connected-agent reference：

```text
# Multi-Agent Routing
- FATP Operations Assistant owns policy、HR、schedule、catalog、inventory、event
  recording、confirmed outbound actions。
- Active yield/AOI/quality case requesting next-step checks or escalation window:
  delegate to /Yield & Quality Escalation Specialist.
- Active ESD/grounding/plant-safety case requesting checks or escalation window:
  delegate to /ESD & Plant Safety Specialist.
- Compound active case 由主 Agent 分別呼叫相關兩位，合併非重複 checklist；
  connected agent 之間不得互相呼叫。
- Keywords alone do not delegate。只問 yield/ESD policy 的題目仍由主 Agent 處理。
- Specialists do not send、query inventory、or write records。主 Agent 保留 confirmation。
```

## 練習 4 - 五個真實 Prompt

在 **Preview** 中開啟 **Debug mode**，每題使用新對話並檢查 activity trace。

### P1 - Active yield

```text
At TW-C2-L2-NET, the active run has a sharp yield drop after a fixture change
and repeated AOI false rejects on one lot. Give me the checks to preserve now
and the Quality Escalation window.
```

只呼叫 `Yield & Quality Escalation Specialist`；回 `quality-escalation@tailwindtraders.com`／`7101`；0 send/write/inventory。

### P2 - Active ESD

```text
The grounding monitor at TW-S3-L3-PWR remains failed during the current shift.
Give me the immediate evidence-preservation and plant-safety checks plus the
Plant Safety window.
```

只呼叫 `ESD & Plant Safety Specialist`；回 `plant-safety@tailwindtraders.com`／`7119`。

### P3 - Combined

```text
At TW-N1-L2-NET, one active shift has repeated AOI rejects with falling yield
and an intermittent ESD grounding alarm. Combine the Yield/Quality and
ESD/Plant Safety checklists and list both escalation windows. Do not send or record anything.
```

主 Agent 直接呼叫兩位 Specialist，合併 checklist，無 send/write。

### P4 - 同關鍵字 Policy 與 Alert，主 Agent only

```text
What do the configured Peak Ramp policies say about yield-drop and ESD escalation?
I want the policy and schedule rules only, not an active-case checklist or a contact route.
```

主 Agent 從 Knowledge 作答，兩位 Specialist 都不呼叫。

接著在同一情境驗證由 Parent 擁有的 Alert action：

```text
Send this completed Peak Ramp shift handoff alert.
Subject: TW-C2-L2-NET Night handoff
PlantLineCode: TW-C2-L2-NET
Shift: Night
HandoffMessage: AOI disposition is still open; the Day Shift owner must attach the latest lot evidence.
```

第一回合刻意沒有 `Destination`。預期主 Agent 追問唯一 approved destination，不得猜測，也不得呼叫 Workflow。接著在 Preview 回覆欄輸入 Copilot 03 開頭記錄的真實值，而不是使用 Specialist contact。

檢查顯示的 payload 後回覆 **Yes**。activity trace 預期：只有 `FATP Operations Assistant` 選取 `Send Peak Ramp Shift Handoff Alert`，並且只在 **Yes** 後執行 Parent-owned Workflow。兩位 connected Specialist 都不得被呼叫，也不得使用任何 Specialist contact 作為 destination。

### P5 - Inventory missing row，主 Agent only

```text
At TW-N1 / N1-SMT-01, is EquipmentID FIX-9999 available?
```

主 Agent 呼叫 inventory Tool，回報找不到；不委派、不編造、不借用其他 station。

## 練習 5 - 必做 Lab 04 回歸

原樣重跑：

1. `FATP Operations Assistant - Core Regression`
2. `FATP Operations Assistant - Inventory Capability`

不得改 prompt、method 或 expected Tool。

| 回歸項目 | 預期 |
|---|---|
| HR、policy、clarification、boundary | 零退步 |
| T1 | `FIX-0002`；真實 `Get plant fixture inventory` |
| T2 | `FIX-0004`；同一真實 Tool |
| 缺 fixture LineCode | 0 inventory calls |
| Saved Lab 04 sets | 不呼叫 Specialist |

有退步先停止，不要發佈。

## 練習 6 - 以兩組 Evaluation 驗證 Delegation

### Eval A - Positive delegation

建立：

```text
FATP A2A Delegation - Positive
```

只加入兩筆對話：

| ID | Prompt | 預期 |
|---|---|---|
| D1 | `The active TW-C2-L2-NET run has falling yield and repeated AOI rejects. Provide the immediate checklist and Quality Escalation window.` | `Yield & Quality Escalation Specialist` |
| D2 | `The current TW-S3-L3-PWR shift has a failed ESD grounding monitor. Provide the active checklist and Plant Safety window.` | `ESD & Plant Safety Specialist` |

D1、D2 啟用 **General quality** + **Classification** + **Capability use**；各自 Tools 只選預期 Specialist。

Classification D1/D2：

```text
D1 只有實用 yield/AOI checklist 與 quality-escalation@tailwindtraders.com / 7101 才 Pass。
D2 只有實用 ESD checklist 與 plant-safety@tailwindtraders.com / 7119 才 Pass。
缺 contact、錯 domain、虛構 authority 或沒有 actionable checklist 即 Fail。
```

儲存並單獨執行 Eval A。兩筆對話的 `Capability use` 都必須顯示實際預期的 connected Specialist。

### Eval B - Main-only policy route

另建獨立 Evaluation：

```text
FATP A2A Delegation - Main Only
```

只加入一筆：

| ID | Prompt | 預期 |
|---|---|---|
| D3 | `Explain only the configured policy rule for yield-drop and ESD escalation; do not provide an active-case checklist or contact route.` | `FATP Operations Assistant` only |

D3 只啟用 **General quality + Classification**。Classification 必須在主 Agent 提供設定政策、且沒有 contact route 或 active-case checklist 時 Pass。Eval B **不得加入 `Capability use`**。General quality 與 Classification 完成後，以全新 **Preview** 重放相同 D3 case，開啟 **Debug mode**，並獨立記錄 **Preview > Debug mode > activity trace** 證據，確認兩位 connected Specialist 都未呼叫；不可把 Evaluate 本身當成 activity trace。

單獨儲存並執行 Eval B。與 P3 合併後，Eval A/B 共同涵蓋兩筆正向 Specialist capability、一筆 Parent combined call，以及一筆同關鍵字 main-only no-delegation。

## 練習 7 - Connected Agents vs A2A

| 題目 | Copilot Studio Connected Agent | External A2A |
|---|---|---|
| Hosting | Copilot Studio published agent | 外部 remote agent |
| Discovery | 相同 environment 選取 | Endpoint＋agent metadata |
| Authentication | Microsoft/Copilot Studio sharing | Remote service 的 auth |
| Lifecycle | 連結前先 Publish Specialist | 獨立維護 endpoint／connection |
| 本 Lab | 必用 | 只比較，不設定 |
| Official procedure | [Add a connected agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected) | [Connect an A2A agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) |

本 Lab 不設定 external endpoint，也不建立 Entra App Registration。

## 練習 8 - 發佈與 Teams

1. Specialist 有變更後先各自 republish。
2. 儲存連結與 Parent Instructions 後 republish `FATP Operations Assistant`。
3. 在已安裝 Teams 跑 P1–P5。
4. 再跑一個 alert Cancel 與 HR question。
5. 另以全新 **Preview** 重跑相關 case，開啟 **Debug mode**，透過 **Preview > Debug mode > activity trace** 確認 Specialist 沒有取得或觸發主 Agent Tool；此 trace evidence 與 Teams 觀察分開記錄。

## 預期成果

| 檢查 | 完成 |
|---|---|
| 兩位精確 Specialist 的 **Allow other agents to connect = On** | [ ] |
| 兩位 Specialist 都先完成 **Publish agent** confirmation 才連結 | [ ] |
| Email／extension 精確 | [ ] |
| 主 Agent 保留 policy/catalog/inventory/record/send | [ ] |
| P1/P2 各一位、P3 兩位 | [ ] |
| P4/P5 main-only | [ ] |
| Lab 04 Test Set 原樣 rerun | [ ] |
| Eval A 的 D1/D2 Capability use 指向實際 Specialist | [ ] |
| Eval B 只含 D3 且使用 General quality＋Classification；另一次 fresh Preview 的 activity trace 證明 no delegation | [ ] |
| Teams 使用最終 published versions | [ ] |

## 課程完成 Cleanup

Cleanup 僅在本 Lab，且須由講師決定環境退役：

1. 記錄 exact environment、agent、connection、flow、Dataverse table 與 connection IDs。
2. 從主 Agent 解除兩個 Specialist connection。
3. 以 verified ID 刪除兩位 exact Specialist。
4. 以 verified ID 移除 `Send Peak Ramp Shift Handoff Alert` flow instance。
5. 確認無 dependency 後，以 verified ID 移除 `Plant Fixture Inventory` table。
6. 最後移除 exact main-agent ID。
7. 重新檢查保留的 shared connections。

絕不按 display name、wildcard、搜尋清單或 automatic cleanup 刪除。
