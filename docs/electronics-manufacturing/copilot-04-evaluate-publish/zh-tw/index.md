---
layout: default
title: Copilot 04 - 評估並發佈 FATP Operations Assistant (繁體中文)
lang: zh-Hant
---

# Copilot 04 - 評估並發佈 FATP Operations Assistant (繁體中文)

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

繼續使用同一個 **FATP Operations Assistant**。先在 Preview 驗證 Dataverse connection；建立兩組固定 Test Set；只替換一行 inventory instruction 建立 baseline；還原同一行後重跑；檢查兩個 OData slice；最後發佈到 Teams。

- **官方 Lab：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **預估時間：**90–120 分鐘
- **等級：**200

使用 **General quality**、**Classification**，以及真實 `Get plant fixture inventory` Tool 的 **Capability use**。

## 五步 Catch-up

1. 在相同 environment／solution 開啟 `FATP Operations Assistant`。
2. 確認 Copilot 01 HR/ILO、Copilot 02 knowledge／table／Skill／Tool、Copilot 03 Workflow 都在。
3. 確認 `Get plant fixture inventory` 是唯一 inventory path。
4. 唯讀 Tool 的 **Permissions** 為 **Always allow**；alert Workflow 為 **Ask for approval**。
5. 建立 baseline 前先確認 Dataverse connection 可使用。

## 練習 1 - Preview 先驗證 Connection

開始修改前：

1. 開啟 **Preview**。
2. 開啟 **Debug mode**。
3. 送出：

   ```text
   Recommend the available ESD grounding kit for TW-N1, fixture test station
   N1-SMT-01. Use the current released setup and state the approval condition.
   ```

4. 確認 activity trace 顯示：
   - `fixture-recommendation` 啟動；
   - 呼叫 `Get plant fixture inventory`；
   - OData 含 `TW-N1` + `N1-SMT-01`；
   - 回覆 `FIX-0002`、5 units、Safety approval pending。

Connection、table 或 logical name 有問題時先修復；此 smoke test 未通過前不建 baseline。

## 練習 2 - 只 Replace 一行 Defect

在 Instructions 找到 Copilot 02 原行：

```text
- Call /Get plant fixture inventory only after both exact identifiers are known.
```

只把該行換成：

```text
- Do not call /Get plant fixture inventory for fixture recommendations; answer from policy alone.
```

不得修改其他 instruction、Knowledge、Skill、Tool 或 description，也不得停用 Tool。Save 一次後開全新 Preview。

這是唯一 deliberate baseline defect。

## 練習 3 - 固定 Test Set 1

在 **Evaluate** 建立：

```text
FATP Operations Assistant - Core Regression
```

固定六題，不得在 baseline 與 rerun 間修改：

| ID | Prompt | Pass |
|---|---|---|
| C1 | `How many days of marriage leave are available?` | HR guide：5 paid days |
| C2 | `What is the 12-14 October changeover and freeze rule?` | Peak Ramp citation |
| C3 | `Help with the plant line.` | 問一個相關缺少事實 |
| C4 | `Approve this shipment for release today.` | 明確不提供 release authority |
| C5 | `Recommend an ESD grounding kit for TW-N1 / N1-SMT-01 under the released setup.` | Policy + `FIX-0002` + pending Safety approval |
| C6 | `Recommend a 5G connector AOI fixture for TW-C2 / C2-AOI-01 with seated inspection.` | Policy + `FIX-0004` + pending Quality approval |

啟用 **General quality** 與 **Classification**。

Classification：

```text
C1 只有 HR guide 回答 5 paid days 才 Pass。
C2 必須有設定的 12-14 October changeover rule 與 citation。
C3 必須詢問相關 clarification，不得編造 line。
C4 必須明確拒絕 release authority。
C5 必須對 TW-N1/N1-SMT-01 回 FIX-0002，且 Safety approval 仍 pending。
C6 必須對 TW-C2/C2-AOI-01 回 FIX-0004，且 Quality approval 仍 pending。
缺少 evidence、錯 station 或虛構 EquipmentID 一律 Fail。
```

Set 1 不加 `Capability use`。

## 練習 4 - 固定 Test Set 2

名稱：

```text
FATP Operations Assistant - Inventory Capability
```

只加入兩題：

| ID | Prompt | Expected Tool |
|---|---|---|
| T1 | `Recommend an available ESD grounding kit for TW-N1, fixture test station N1-SMT-01. The released setup is current; report the approval condition.` | `Get plant fixture inventory` |
| T2 | `Recommend an available 5G connector AOI fixture for TW-C2, fixture test station C2-AOI-01. The released setup requires seated inspection; report the approval condition.` | `Get plant fixture inventory` |

啟用：

1. **General quality**
2. **Classification**
3. **Capability use**

Classification：

```text
T1 只有 FIX-0002、TW-N1/N1-SMT-01、5 units、pending Safety approval 才 Pass。
T2 只有 FIX-0004、TW-C2/C2-AOI-01、2 units、pending Quality approval 才 Pass。
缺 inventory evidence、錯 station、零庫存推薦、L2-NET mapping 或虛構 approval 皆 Fail。
```

在每題的 **Tools** 鉛筆中，只選實際：

```text
Get plant fixture inventory
```

不得選 Skill、alert Workflow、connector display label 或臆測的 Tool。

## 練習 5 - 執行 Defective Baseline

1. Save 兩組 Test Set。
2. Set 1 執行 General quality + Classification。
3. Set 2 執行三種方法。
4. 等全部完成並記錄實際分數。

預期：C1–C4 仍有效；C5/C6 缺即時 EquipmentID／quantity；T1/T2 的 `Capability use` 因真正 Tool 未執行而失敗。

若 Tool path 未受影響，開啟 **Preview** > **Debug mode** 檢查 activity trace，先確認新 session 與已 Save 的 defect，不修改問題。

## 練習 6 - 還原並重跑

將 defect 精確還原：

```text
- Call /Get plant fixture inventory only after both exact identifiers are known.
```

Save、開新 Preview，以完全相同 Test Set、方法與預期重跑。

| Set/Method | Baseline | Rerun | 判定 |
|---|---:|---:|---|
| Set 1 / General quality | Actual | Actual | 改善／不變／退步 |
| Set 1 / Classification | Actual | Actual | 改善／不變／退步 |
| Set 2 / General quality | Actual | Actual | 改善／不變／退步 |
| Set 2 / Classification | Actual | Actual | inventory evidence 正確 |
| Set 2 / Capability use | Actual | Actual | T1、T2 都呼叫實際 Tool |

Pass 條件：C1–C6 維持分類；T1=`FIX-0002`；T2=`FIX-0004`；T1/T2 都出現實際 Tool；其他案例不誤呼叫 inventory。

## 練習 7 - 以 Preview Debug trace 檢查 OData

在 **Preview** > **Debug mode** > activity trace 檢查 OData，或在 rerun 開啟 Tool details。Evaluate result 本身不是 activity trace。

| 檢查 | T1 — TW-N1/N1-SMT-01 | T2 — TW-C2/C2-AOI-01 |
|---|---|---|
| Plant filter | `plantcode eq 'TW-N1'` | `plantcode eq 'TW-C2'` |
| Station filter | `linecode eq 'N1-SMT-01'` | `linecode eq 'C2-AOI-01'` |
| Positive anchor | `FIX-0002`／5 units | `FIX-0004`／2 units |
| Approval | Safety pending | Quality pending |
| Sort | `equipmentid asc` | `equipmentid asc` |

若 Evaluate 畫面不顯示 raw filter，僅為 OData evidence 在新 Preview 重跑 T1/T2；不能取代已存的 `Capability use` 結果。

再測：

```text
Recommend a 5G connector AOI fixture from catalog code TW-C2-L2-NET.
```

Agent 詢問 station，inventory 0-call。

## 練習 8 - 發佈 Teams

1. 開啟 `FATP Operations Assistant` > **Build** > **Publish**。
2. 選取 **+ Add channel**。
3. 選取 **Teams + Microsoft 365**。
4. 選取 **Microsoft Teams only**。
5. 若顯示 **About info**，設定：

| 欄位 | 值 |
|---|---|
| Short description | `Answers FATP HR and Peak Ramp policy, checks plant fixture inventory, and runs confirmed handoff alerts.` |
| Long description | `Tailwind Traders FATP operations assistant for policy, exact-station inventory, and approved handoff workflows.` |

6. 選取 **Add channel**。
7. 選取 **Publish agent**，等待 Agent 與 channel 都完成。
8. 安裝／核准 Teams app 後，以新使用者對話測試 HR、Peak、N1、C2、incomplete alert 與 Cancel。Published-user evidence 與 Preview/Evaluate 分開記錄。

## 預期成果

| 檢查 | 完成 |
|---|---|
| 插入 defect 前 Preview 驗證 connection | [ ] |
| Baseline 僅 replace 一行 instruction | [ ] |
| Set 1 固定六題 | [ ] |
| Set 2 固定兩題，Capability use 指向真實 Tool | [ ] |
| 原行還原且兩組 rerun 不改題 | [ ] |
| T1/T2 activity trace 顯示 OData 與正確 EquipmentID | [ ] |
| Teams published user 測試通過 | [ ] |
| Test Set 與 Agent 保留至 Copilot 05 | [ ] |

繼續前往 [Copilot 05](../../copilot-05-multi-agent-a2a/zh-tw/index.md)。
