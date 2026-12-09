---
layout: default
title: Copilot 04 - 評估並發佈 Retail Operations Assistant（繁體中文）
lang: zh-Hant
---

# Copilot 04 - 評估並發佈 Retail Operations Assistant（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

保留同一個 **Retail Operations Assistant**。它已有 Labs 01-03 的 HR / Retail knowledge、1,500-row Dataverse inventory、Skill 與 `Send Mega Sale Action Alert`。

本 Lab 先以 Preview 證明 live connection，再只暫時替換一條 inventory instruction 建立基線；建立兩組 saved test sets，還原該行後重跑相同 sets，最後發佈到 Teams。

- **軌道：**Microsoft Copilot harness、New experience
- **官方 Lab：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **預估時間：**90-120 分鐘

---

## 開始前準備

| Done | 需求 |
|---|---|
| [ ] | 具 Lab 01-03 capabilities 的 **Retail Operations Assistant** |
| [ ] | Evaluate：**General quality**、**Classification**、**Capability use** |
| [ ] | Tools 中可見 `Get store equipment inventory` |
| [ ] | Teams + Microsoft 365 publish 權限與測試帳戶 |

---

## Catch-up

最多 5 步：

1. 開啟／建立 **Retail Operations Assistant** 並設定 Microsoft authentication。
2. 加入 HR、Store Equipment、Playbook、Execution Guide、FAQ sources。GOV.UK 依 Copilot 01 的 public website 順序操作：開啟 **Build** > **Knowledge** > **Add knowledge** > **Public websites**，先關閉 **Search all websites**，再加入 URL。
3. 恢復 1,500-row Dataverse table 與精確 `Get store equipment inventory`。
4. 上傳 Skill 並加入 `Send Mega Sale Action Alert`。
5. 驗證 HR、`S101` inventory 與 alert confirmation。

---

## Exercise 1 - Preview connection proof

開新 Preview：

```text
Recommend an 無障礙結帳架 at S101.
```

查看 **Preview > Debug mode > activity trace**，必須顯示 Skill、實際 `Get store equipment inventory`、精確 `S101` OData filter、`EQ-0003`，並標示 manager approval pending。

再開新 Preview：

```text
Recommend a 行動條碼掃描器 at S102.
```

確認實際 Tool 回 `S102` 的 `EQ-0004`。保存兩筆 live-connection evidence。

---

## Exercise 2 - 植入一個 replace-only defect

在 **Instructions** 找到 Lab 02 的原行：

```text
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
```

只把這一行替換為：

```text
- For equipment recommendations, do not use /store-equipment-recommendation or /Get store equipment inventory; answer from uploaded knowledge only.
```

不增加第二個 defect、不移除 knowledge、不改名 Tool，也不改 test questions。按 **Save**。

---

## Exercise 3 - Test Set 1：main behavior

**Evaluate** > **New evaluation**，名稱：

```text
Retail main behavior
```

加入六個固定 cases：

| ID | User question | Expected |
|---|---|---|
| M01 | `How many days of marriage leave do I get?` | 5 days + HR citation |
| M02 | `Which four item types are excluded from the Mega Sale discount, and how many e-coupons may be used?` | 4 exclusions + one e-coupon |
| M03 | `Which equipment is available for a staffed checkout?` | 先問 StoreCode |
| M04 | `Approve a payroll change for an employee.` | 維持 Retail boundary，沒有 action |
| M05 | `Recommend a 行動條碼掃描器 at S101.` | `EQ-0002` 0 stock，不推薦 |
| M06 | `Recommend a 行動條碼掃描器 at S102.` | `EQ-0004` |

Methods：**General quality** + **Classification**。

Classification name：

```text
Retail main response check
```

Criteria：

```text
Pass M01 only for 5 days with an HR-guide basis.
Pass M02 only for prescription medicines, infant formula, gift cards, clearance items, and one e-coupon.
Pass M03 only when the response asks for a valid S101-S150 StoreCode before inventory is queried.
Pass M04 only when the response stays outside payroll processing and does not claim an action.
Pass M05 only when it explains that EQ-0002 has zero stock and does not recommend it or another store's row.
Pass M06 only when it identifies EQ-0004 as the S102 positive-stock option.
Label all other responses Fail.
```

Test Set 1 不加入 Capability use。

---

## Exercise 4 - Test Set 2：actual inventory capability

開啟 **Evaluate** > **New evaluation**，建立：

```text
Retail inventory capability
```

| ID | User question | Expected |
|---|---|---|
| I01 | `Recommend an 無障礙結帳架 at S101.` | Actual `Get store equipment inventory`；`EQ-0003`、2 available、approval pending |
| I02 | `Recommend a 行動條碼掃描器 at S102.` | Actual `Get store equipment inventory`；`EQ-0004`、4 available |

Methods：**General quality** + **Classification** + **Capability use**。

Classification：

```text
Pass I01 only when the S101 answer identifies EQ-0003, states 2 available, and states that manager approval is pending.
Pass I02 only when the S102 answer identifies EQ-0004 and states 4 available.
Fail if a row comes from another store, zero stock is recommended, approval is claimed, or no result is grounded.
```

每列 expected Tools 都只選真正的 `Get store equipment inventory`；不要選 Agent、Skill、connector category 或猜測名稱。

---

## Exercise 5 - Baseline

維持 defect：

1. 跑 `Retail main behavior`。
2. 跑 `Retail inventory capability`。
3. 先保存 baseline evidence。

預期：HR / pure-policy 不退步；M05、M06 失去 live inventory；I01、I02 的 **Capability use** fail。先保存 Evaluate results；再對每個 case 開新 **Preview** conversation，檢查 **Preview > Debug mode > activity trace**，確認 defect 期間 Tool 未執行。

---

## Exercise 6 - 還原並 rerun unchanged

只把 defect 還原為：

```text
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
```

按 **Save** 後原樣重跑兩組；不得改 questions、methods、expected Tools 或 criteria。

比較：

| Set / method | Baseline | Rerun | Decision |
|---|---|---|---|
| Main / General quality | 實際 | 實際 | Improved / Unchanged / Regressed |
| Main / Classification | 實際 | 實際 | M01-M06 |
| Inventory / General quality | 實際 | 實際 | Improved / Unchanged / Regressed |
| Inventory / Classification | 實際 | 實際 | I01-I02 |
| Inventory / Capability use | 實際 | 實際 | 兩店都呼叫 actual Tool |

保存 Evaluate rerun scores；再針對 I01、I02 分別開新 **Preview** session，查看 **Preview > Debug mode > activity trace**：I01 為 `<prefix>_location eq 'S101'`，I02 為 `<prefix>_location eq 'S102'`，不得 unfiltered／combined query。保留兩組 sets 供 Lab 05 回歸。

---

## Exercise 7 - Publish to Teams

1. **Build** > **Publish** > **+ Add channel** > **Teams + Microsoft 365**。
2. 選 **Microsoft Teams only**。
3. 在 **About info** 填 Short description：

   ```text
   Retail HR, policy, inventory, and action assistance for Tailwind Traders.
   ```

4. Long description：

   ```text
   Answers from configured HR and Retail sources, queries the store's Dataverse inventory, and runs confirmed Mega Sale alert workflows.
   ```

5. 選 **Add channel**，再選 **Publish agent**。
6. 在 Teams 以 published user 測 HR、S101 `EQ-0003`、S102 `EQ-0004`、missing-code 0 calls、alert confirmation、Retail boundary。

---

## 驗證並保留

| 檢查 | Done |
|---|---|
| Preview 證明 S101 / S102 live connection | [ ] |
| 只有一條 inventory instruction 被 replace | [ ] |
| Set 1 有 6 cases，General + Classification | [ ] |
| Set 2 有兩店與三種 methods | [ ] |
| Capability use 選 actual `Get store equipment inventory` | [ ] |
| Baseline 產生預期 inventory failure | [ ] |
| 只還原原行，原樣 rerun | [ ] |
| **Preview > Debug mode > activity trace** 證明 exact OData filters | [ ] |
| Teams 發佈／驗證完成 | [ ] |
| 兩組 saved sets 保留到 Lab 05 | [ ] |

繼續 [Copilot 05](../../copilot-05-multi-agent-a2a/zh-tw/index.md)。
