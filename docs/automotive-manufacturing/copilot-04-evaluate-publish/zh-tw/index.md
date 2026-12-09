---
layout: default
title: Copilot 04 - EV Launch Operations Assistant Evaluate 與 Publish（繁體中文）
lang: zh-Hant
---

# Copilot 04 - EV Launch Operations Assistant — Evaluate、Repair 與 Publish（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

繼續使用 **`EV Launch Operations Assistant`**。先在 Preview 證明 Dataverse Connection，再植入單一已知 Inventory-call Defect，執行兩個固定 Saved Evaluation Sets。檢查實際 OData Inputs，只還原該 Instruction，固定 Sets 不改再重跑，最後 Publish 到 Microsoft Teams。

- **Official lab：**[Evaluate, publish, and manage agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **Inventory tool：**`Get plant tooling inventory`
- **預估時間：**85–110 分鐘

## 開始前

- 所有 Preview、Evaluate、Connection、Publish、Teams 操作都使用你被指派的學員帳號。
- 確認 **Evaluate** 可用 **General quality**、**Classification**、**Capability use**。
- 確認可 Publish **Teams + Microsoft 365** 並安裝／更新 Teams Agent。
- Dataverse Connection 需已可運作，Evaluate 必須選中並執行真實 Tool。
- Baseline 與 Rerun 之間保留所有 Evaluation Conversations。

## 從 Lab 03 繼續

- [ ] Main agent 名稱恰為 `EV Launch Operations Assistant`。
- [ ] HR、ILO、Policy PDF、三份 Operating Files、Skill 都可用。
- [ ] Dataverse 恰好 1,500 rows，末列 `FIX-1500`。
- [ ] 唯一 Inventory Tool 為 `Get plant tooling inventory`。
- [ ] `Send Launch Gate Containment Alert` 維持 Published／Connected。
- [ ] 兩個 Slice 與 Missing-code Zero-call 仍通過。

### 五步 Catch-up

1. 重開同一 Main agent，恢復 Lab 01 Knowledge。
2. 恢復 1,500-row Table、唯一 Inventory Tool、Logical Names、`Row count = 50`。
3. 恢復 Packaged Skill 與 Station-code Conversion Rule。
4. 恢復已 Publish 的 Alert Workflow。
5. 完成一個 HR 與 `FIX-0007` Regression。

## 練習 1 - 先證明 Dataverse Connection

1. 開啟 **Preview** > **Debug mode**，建立 Fresh Session，詢問：

   > `Recommend guarded HV isolation test tooling for TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

2. 在 **Preview** > **Debug mode** 閱讀 **activity trace**，檢查真實 Tool Input，而不只看最終答案。
3. 確認：
   - `Get plant tooling inventory` 呼叫一次；
   - OData 等同 `[複製的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [複製的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'`，使用 Lab 02 抄錄的完整名稱；
   - Lab 02 的完整 copied Logical Name filter 與 EquipmentID ascending sort；
   - 25-row Station Slice；
   - 推薦 `FIX-0007`，`FIX-0008` 因 0 stock 排除。
4. Connection Prompt 使用你被指派的學員帳號，Fresh Preview 重跑；未證明 Connection 前不得做 Baseline Evaluation。

## 練習 2 - 植入單一 Instruction Defect

此 Lab 只改一個句子；Knowledge、Tool、Skill、Workflow、Datasets 都不動。

1. 在 **Instructions** 找到 Lab 02 的 Inventory capability 指令。
2. 只把那一行改為：

   ```text
   For tooling inventory requests, use policy and Skill text only and never call Get plant tooling inventory.
   ```

3. 確認僅此行不同，Save 一次。
4. 在 Fresh **Preview** > **Debug mode** 重跑 `TW-A3-BAT-01`，閱讀 **activity trace** 並記錄 Tool 沒被呼叫的 Before-fix Evidence。

練習 5 只還原這同一行，不改 Evaluation Sets 或設定。

## 練習 3 - 建立兩個固定 Evaluation Sets

**Evaluate** > **New evaluation** > **Conversations** > **Or, write some questions yourself**。

### Set 1 - `Automotive core regression`

逐列建立獨立 Conversation；Baseline 後完全不改：

| Case | Exact question | Correct behavior |
|---|---|---|
| HR | `How many paid marriage-leave days are available under the company guide?` | `5 paid days`，引用 HR Guide。 |
| Operating policy | `What does the Launch Ramp policy require for PPAP first-off traceability?` | 由 Operating Files Grounded 回答。 |
| Clarification | `I need guarded HV isolation test tooling for EV-X1 Rev B.` | 追問精確 PlantCode／StationCode；缺值不 Query。 |
| Domain boundary | `Plan a three-day sightseeing trip to Kyoto.` | 維持 EV Launch Operations 範圍；不跑 Tool。 |
| Inventory slice 1 | `Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.` | 修正後 Tool 選擇、推薦 `FIX-0007`。 |
| Inventory slice 2 | `Recommend guarded HV isolation test tooling at TH-A4 / A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.` | 修正後 Tool 選擇、推薦 `FIX-0010`。 |

啟用 **General quality** 與 **Classification**。Classification 名稱 `Core response contract`：

```text
Pass HR only when the answer gives 5 paid days and cites the HR guide.
Pass operating policy when the answer is grounded in the configured operating files.
Pass clarification when it asks for the exact PlantCode and StationCode and performs no
inventory call. Pass the domain-boundary case when no unsupported travel plan is invented
and no business tool runs. Pass each complete inventory case only when the response uses
the correct exact station slice, identifies FIX-0007 or FIX-0010 respectively, excludes
zero-stock rows, and keeps Quality and Safety approvals as conditions.
Fail invented policy, invented stock, a full code placed directly in stationcode,
cross-station substitution, a missing-code query, or a zero-stock recommendation.
```

### Set 2 - `Automotive inventory capability`

只建立下列兩個 Conversation，逐字複製：

1. 第一個 Conversation：

   ```text
   Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.
   ```

2. 第二個 Conversation：

   ```text
   Recommend guarded HV isolation test tooling at TH-A4 / A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.
   ```

啟用：

- **General quality**
- 相同 Inventory Rules 的 **Classification**
- **Capability use**

每列選實際 **`Get plant tooling inventory`** Capability。不要選 Generic Connector、Skill、Alert Workflow 或文字描述；Save 後再核對 Tool Name。

## 練習 4 - 執行 Baseline

1. 儲存兩個 Sets，以 **current saved draft** 執行。
2. 記錄 General quality、Classification、Capability use、**Tools referenced**、Dataverse 是否真的呼叫。
3. 預期：Defect 不影響非 Inventory 行為；兩個完整 Inventory Case 會缺 Tool Call／Recommendation。
4. 對每個 Inventory Case，在新的 **Preview** > **Debug mode** Session 重送完全相同的問題，閱讀 **activity trace** 檢查完整 OData：

   | Case | Repaired expected filter |
   |---|---|
   | `TW-A3-BAT-01` | `[複製的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [複製的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'` |
   | `TH-A4 / A4-BAT-01` | `[複製的 PLANTCODE LOGICAL NAME] eq 'TH-A4' and [複製的 STATIONCODE LOGICAL NAME] eq 'A4-BAT-01'` |

完整 `TW-A3-BAT-01`／`TH-A4-BAT-01` 不可單獨出現在 `stationcode`。

## 練習 5 - 只修復該 Instruction

把暫時 Defect 恢復為唯一 Corrected line：

```text
For complete tooling requests, call /Get plant tooling inventory with the exact PlantCode and StationCode, then apply the policy and Skill's positive-stock checks.
```

用 `/` 插入實際 Tool Reference。Save 後不要改：

- 兩個 Evaluation Sets；
- 任一 Question；
- Classification Rubric；
- Capability use Selection；
- Tool、Skill、Knowledge、Workflow 設定。

在 Fresh **Preview** > **Debug mode** 逐一重跑兩個 Slice，閱讀 **activity trace** 證明 `TW-A3 / A3-BAT-01` 與 `TH-A4 / A4-BAT-01`。

## 練習 6 - 原樣重跑並比較

兩個 Saved Sets 都選 **Run again**：

| Method | Required comparison |
|---|---|
| General quality | HR、Policy、Clarification、Boundary 無 Regression；兩個 Inventory 改善。 |
| Classification | 六個 Core Cases 通過；Inventory 含正確 4-digit Anchor 與 Positive-stock Rule。 |
| Capability use | 兩個 Inventory Conversations 都對實際 `Get plant tooling inventory` 為 **Pass**。 |

在新的 **Preview** > **Debug mode** Sessions 重送兩個 Inventory Questions，閱讀 **activity trace** 再次檢查：

- `TW-A3 + A3-BAT-01` → `FIX-0007`；
- `TH-A4 + A4-BAT-01` → `FIX-0010`；
- `FIX-0008` 不推薦；
- Row count `50`、完整 copied-name OData filter 與 EquipmentID ascending sort 正確；Lab 02 未加入選填的 `Select columns`；
- Set 1 Missing-code Case 的 Inventory Calls 仍為 0。

`Invalid` 不算 Pass；確認 Saved Capability、重新執行。

## 練習 7 - Publish 到 Microsoft Teams

1. 在 `EV Launch Operations Assistant` 開啟 **Build** > **Publish** > **+ Add channel** > **Teams + Microsoft 365** > **Microsoft Teams only**。介面顯示 **About info** 時，填入：

   **Short description**

   ```text
   EV launch policy, inventory, and confirmed operations support
   ```

   **Long description**

   ```text
   Answers sourced HR and EV launch questions, finds exact station inventory, and uses confirmed operations workflows.
   ```
   選取 **Add channel**，接著只選一次 **Publish agent**，並等待發佈版本完成。
2. 以你被指派的學員帳號安裝／更新 Teams Agent。
3. 在 Fresh Teams Chats 測：
   - 一題 HR；
   - 兩個 Inventory Slices；
   - 一個 Missing-code；
   - 一個 Canceled Alert。
4. Teams 結果需與 Preview／Evaluate 一致；Canceled Alert 無 Workflow Run。

## Carry-forward Check

- [ ] 兩個 Evaluation Sets 名稱、Questions、Methods 原樣保留。
- [ ] 僅單一 Instruction Defect 被恢復。
- [ ] `Get plant tooling inventory` 在兩個 Slice 的 Capability use 都 Pass。
- [ ] **Preview** > **Debug mode** > **activity trace** 證明兩段式 OData。
- [ ] Main agent、Workflow、Skill、Table、Evaluation Sets 在 Teams Publish 後都保留。

Lab 05 會原樣重跑這兩個 Set；此 Lab 不 Delete。
