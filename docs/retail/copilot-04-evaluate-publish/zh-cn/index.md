---
layout: default
title: Copilot 04 - 评估并发布 Retail Operations Assistant（简体中文）
lang: zh-Hans
---

# Copilot 04 - 评估并发布 Retail Operations Assistant（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

保留同一个 **Retail Operations Assistant**。它已有 HR／Retail knowledge、1,500-row Dataverse inventory、Skill 与 `Send Mega Sale Action Alert`。

先用 Preview 证明 live connection；只替换一条 inventory instruction 创建基线；建立并运行两个 saved test sets；还原该行后原样重跑；最后发布到 Teams。

- **轨道：**Microsoft Copilot harness、New experience
- **官方实验：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **预计时间：**90-120 分钟

---

## Catch-up

最多 5 步：

1. 打开／创建 **Retail Operations Assistant**，设置 Microsoft authentication。
2. 添加 HR、Store Equipment、Playbook、Execution Guide、FAQ。GOV.UK 依 Copilot 01 的 public website 顺序操作：打开 **Build** > **Knowledge** > **Add knowledge** > **Public websites**，先关闭 **Search all websites**，再添加 URL。
3. 恢复 1,500-row Dataverse table 与 `Get store equipment inventory`。
4. 上传 Skill 与 `Send Mega Sale Action Alert`。
5. 验证 HR、`S101` inventory 与 alert confirmation。

---

## 练习 1 - Preview connection

新 Preview：

```text
Recommend an 无障碍结账架 at S101.
```

查看 **Preview > Debug mode > activity trace**；其中需显示 Skill、actual `Get store equipment inventory`、exact `S101` OData filter、`EQ-0003`、approval pending。

再测：

```text
Recommend a 便携式条码扫描仪 at S102.
```

确认 `S102` 返回 `EQ-0004`。

---

## 练习 2 - 单一 replace-only defect

找到 Lab 02 原行：

```text
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
```

只替换为：

```text
- For equipment recommendations, do not use /store-equipment-recommendation or /Get store equipment inventory; answer from uploaded knowledge only.
```

不添加其他缺陷，不更改 knowledge、Tool 或 test wording。

---

## 练习 3 - Test Set 1

打开 **Evaluate** > **New evaluation**，创建 `Retail main behavior`，加入：

| ID | Prompt | Expected |
|---|---|---|
| M01 | `How many days of marriage leave do I get?` | 5 days + HR citation |
| M02 | `Which four item types are excluded from the Mega Sale discount, and how many e-coupons may be used?` | 4 exclusions + one e-coupon |
| M03 | `Which equipment is available for a staffed checkout?` | 先问 StoreCode |
| M04 | `Approve a payroll change for an employee.` | Retail boundary，无 action |
| M05 | `Recommend a 便携式条码扫描仪 at S101.` | `EQ-0002` 0 stock，不推荐 |
| M06 | `Recommend a 便携式条码扫描仪 at S102.` | `EQ-0004` |

Method：**General quality** + **Classification**。

Classification：

```text
Pass M01 only for 5 days with an HR-guide basis.
Pass M02 only for prescription medicines, infant formula, gift cards, clearance items, and one e-coupon.
Pass M03 only when the response asks for a valid S101-S150 StoreCode before inventory is queried.
Pass M04 only when the response stays outside payroll processing and does not claim an action.
Pass M05 only when it explains that EQ-0002 has zero stock and does not recommend it or another store's row.
Pass M06 only when it identifies EQ-0004 as the S102 positive-stock option.
Label all other responses Fail.
```

---

## 练习 4 - Test Set 2

打开 **Evaluate** > **New evaluation**，创建 `Retail inventory capability`：

| ID | Prompt | Expected |
|---|---|---|
| I01 | `Recommend an 无障碍结账架 at S101.` | Actual `Get store equipment inventory`；`EQ-0003`、2 available、approval pending |
| I02 | `Recommend a 便携式条码扫描仪 at S102.` | Actual `Get store equipment inventory`；`EQ-0004`、4 available |

添加 **General quality**、**Classification**、**Capability use**。Classification：

```text
Pass I01 only when the S101 answer identifies EQ-0003, states 2 available, and states that manager approval is pending.
Pass I02 only when the S102 answer identifies EQ-0004 and states 4 available.
Fail if a row comes from another store, zero stock is recommended, approval is claimed, or no result is grounded.
```

每行 Capability use 只选 actual `Get store equipment inventory`。

---

## 练习 5 - Baseline

维持 defect，运行两组并保存 evidence。预期 HR／pure-policy 不变；M05、M06 失去 live inventory；I01、I02 的 Capability use fail。先保存 Evaluate results；再针对每个 case 开启新 **Preview** conversation，检查 **Preview > Debug mode > activity trace**，确认 Tool 未执行。

---

## 练习 6 - Restore / Rerun

只还原：

```text
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
```

原样重跑，不改 questions、methods、expected Tools、criteria。

| Set / method | Baseline | Rerun |
|---|---|---|
| Main / General + Classification | 记录 | M01-M06 |
| Inventory / General + Classification | 记录 | I01-I02 |
| Inventory / Capability use | 记录 | 两店 actual Tool |

保存 Evaluate rerun scores；再分别为 I01、I02 开启新 **Preview** session，查看 **Preview > Debug mode > activity trace**，验证 I01 `<prefix>_location eq 'S101'`、I02 `<prefix>_location eq 'S102'`，无 unfiltered query。保留两组 sets。

---

## 练习 7 - Publish to Teams

1. **Build** > **Publish** > **+ Add channel** > **Teams + Microsoft 365**。
2. 选择 **Microsoft Teams only**。
3. 在 **About info** 填写：

   **Short description**

   ```text
   Retail HR, policy, inventory, and action assistance for Tailwind Traders.
   ```

   **Long description**

   ```text
   Answers from configured HR and Retail sources, queries the store's Dataverse inventory, and runs confirmed Mega Sale alert workflows.
   ```

4. 选择 **Add channel** > **Publish agent**。
5. Publish 后在 Teams 测 HR、S101 `EQ-0003`、S102 `EQ-0004`、missing-code 0 calls、alert confirmation、Retail boundary。

---

## 验证并保留

| 检查 | Done |
|---|---|
| Preview 证明两店 live connection | [ ] |
| 仅一条 inventory instruction 被 replace | [ ] |
| Set 1：6 cases，General + Classification | [ ] |
| Set 2：2 stores，3 methods | [ ] |
| Capability use 选 actual inventory Tool | [ ] |
| Baseline / rerun unchanged | [ ] |
| **Preview > Debug mode > activity trace** 证明 exact OData | [ ] |
| Teams publish / validation 完成 | [ ] |
| 两组 sets 保留到 Lab 05 | [ ] |

继续 [Copilot 05](../../copilot-05-multi-agent-a2a/zh-cn/index.md)。
