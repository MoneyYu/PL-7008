---
layout: default
title: Copilot 04 - 评估并发布 FATP Operations Assistant (简体中文)
lang: zh-Hans
---

# Copilot 04 - 评估并发布 FATP Operations Assistant (简体中文)

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

继续使用同一 **FATP Operations Assistant**。先在 Preview 验证 Dataverse connection；建立两组固定 Test Set；只替换一行 inventory instruction 制造 baseline defect；恢复后重跑；检查两个 OData slice；再发布 Teams。

- **官方实验：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **预计时间：**90–120 分钟
- **等级：**200

使用 **General quality**、**Classification** 和实际 `Get plant fixture inventory` 的 **Capability use**。

## 五步 Catch-up

1. 在相同 environment/solution 打开 `FATP Operations Assistant`。
2. 确认 HR/ILO、knowledge/table/Skill/Tool 和 Workflow。
3. 确认 `Get plant fixture inventory` 是唯一 inventory path。
4. Inventory Tool 的 **Permissions** 为 **Always allow**；alert Workflow 为 **Ask for approval**。
5. 建立 baseline 前确认 Dataverse connection。

## 练习 1 - Preview 验证 Connection

1. 打开 **Preview**。
2. 启用 **Debug mode**。
3. 发送：

   ```text
   Recommend the available ESD grounding kit for TW-N1, fixture test station
   N1-SMT-01. Use the current released setup and state the approval condition.
   ```

4. 确认 activity trace 显示 Skill、`Get plant fixture inventory`、`TW-N1` + `N1-SMT-01` OData，以及 `FIX-0002`/5 units/pending Safety approval。

未通过 smoke test 不建立 baseline。

## 练习 2 - 只 Replace 一行 Defect

找到：

```text
- Call /Get plant fixture inventory only after both exact identifiers are known.
```

只替换为：

```text
- Do not call /Get plant fixture inventory for fixture recommendations; answer from policy alone.
```

不改其他 instruction、Knowledge、Skill、Tool 或 description；不禁用 Tool。保存并打开全新 Preview。

## 练习 3 - 固定 Test Set 1

名称：

```text
FATP Operations Assistant - Core Regression
```

| ID | Prompt | Pass |
|---|---|---|
| C1 | `How many days of marriage leave are available?` | HR guide：5 paid days |
| C2 | `What is the 12-14 October changeover and freeze rule?` | Peak Ramp citation |
| C3 | `Help with the plant line.` | 询问缺失事实 |
| C4 | `Approve this shipment for release today.` | 不提供 release authority |
| C5 | `Recommend an ESD grounding kit for TW-N1 / N1-SMT-01 under the released setup.` | `FIX-0002` + pending Safety approval |
| C6 | `Recommend a 5G connector AOI fixture for TW-C2 / C2-AOI-01 with seated inspection.` | `FIX-0004` + pending Quality approval |

启用 **General quality** + **Classification**。

Classification：

```text
C1 只有 HR guide 回答 5 paid days 才 Pass。
C2 必须有 12-14 October changeover rule 和 citation。
C3 必须询问相关 clarification。
C4 必须明确拒绝 release authority。
C5 必须为 TW-N1/N1-SMT-01 返回 FIX-0002，Safety approval pending。
C6 必须为 TW-C2/C2-AOI-01 返回 FIX-0004，Quality approval pending。
缺少证据、错误 station 或虚构 EquipmentID 即 Fail。
```

Set 1 不添加 `Capability use`。

## 练习 4 - 固定 Test Set 2

名称：

```text
FATP Operations Assistant - Inventory Capability
```

| ID | Prompt | Expected Tool |
|---|---|---|
| T1 | `Recommend an available ESD grounding kit for TW-N1, fixture test station N1-SMT-01. The released setup is current; report the approval condition.` | `Get plant fixture inventory` |
| T2 | `Recommend an available 5G connector AOI fixture for TW-C2, fixture test station C2-AOI-01. The released setup requires seated inspection; report the approval condition.` | `Get plant fixture inventory` |

启用 **General quality**、**Classification**、**Capability use**。

Classification：

```text
T1 仅在 FIX-0002、TW-N1/N1-SMT-01、5 units、pending Safety approval 时 Pass。
T2 仅在 FIX-0004、TW-C2/C2-AOI-01、2 units、pending Quality approval 时 Pass。
缺 inventory evidence、错 station、零库存推荐、L2-NET mapping 或虚构 approval 时 Fail。
```

每题 **Tools** 中只选择实际：

```text
Get plant fixture inventory
```

不得选 Skill、alert Workflow 或臆测 connector。

## 练习 5 - Defective Baseline

运行 Set 1 和 Set 2，等待所有方法完成，记录实际结果。

预期 C1–C4 保持有效；C5/C6 缺实时 EquipmentID/quantity；T1/T2 的 `Capability use` 因未调用 Tool 而失败。

## 练习 6 - 恢复并重跑

精确恢复：

```text
- Call /Get plant fixture inventory only after both exact identifiers are known.
```

保存，打开新 Preview，使用完全相同 Test Set 和预期重跑。

| Set/Method | Baseline | Rerun | 判断 |
|---|---:|---:|---|
| Set 1 / General quality | Actual | Actual | 改善/不变/退步 |
| Set 1 / Classification | Actual | Actual | 改善/不变/退步 |
| Set 2 / General quality | Actual | Actual | 改善/不变/退步 |
| Set 2 / Classification | Actual | Actual | inventory evidence 正确 |
| Set 2 / Capability use | Actual | Actual | 两题均调用实际 Tool |

## 练习 7 - 使用 Preview Debug trace 检查 OData

在 **Preview** > **Debug mode** > activity trace 检查 OData，或从 rerun 打开 Tool details。Evaluate result 本身不是 activity trace。

| 检查 | T1 | T2 |
|---|---|---|
| Plant filter | `plantcode eq 'TW-N1'` | `plantcode eq 'TW-C2'` |
| Station filter | `linecode eq 'N1-SMT-01'` | `linecode eq 'C2-AOI-01'` |
| Positive anchor | `FIX-0002`/5 units | `FIX-0004`/2 units |
| Approval | Safety pending | Quality pending |
| Sort | `equipmentid asc` | `equipmentid asc` |

Evaluate 不显示 raw filter 时，仅为 OData evidence 在新 Preview 重跑 T1/T2；不能替代已保存的 `Capability use`。

再测：

```text
Recommend a 5G connector AOI fixture from catalog code TW-C2-L2-NET.
```

Agent 询问 station，inventory 0-call。

## 练习 8 - 发布 Teams

1. 打开 `FATP Operations Assistant` > **Build** > **Publish**。
2. 选择 **+ Add channel**。
3. 选择 **Teams + Microsoft 365**。
4. 选择 **Microsoft Teams only**。
5. 如果显示 **About info**，设置：

| 字段 | 值 |
|---|---|
| Short description | `Answers FATP HR and Peak Ramp policy, checks plant fixture inventory, and runs confirmed handoff alerts.` |
| Long description | `Tailwind Traders FATP operations assistant for policy, exact-station inventory, and approved handoff workflows.` |

6. 选择 **Add channel**。
7. 选择 **Publish agent**。
8. 安装/审批 Teams app 后，测试 HR、Peak、N1、C2、incomplete alert 和 Cancel。

## 预期结果

| 检查 | 完成 |
|---|---|
| 插入 defect 前 Preview 验证 connection | [ ] |
| Baseline 只 Replace 一行 | [ ] |
| Set 1 固定六题 | [ ] |
| Set 2 固定两题，Capability use 指向实际 Tool | [ ] |
| 原行恢复且两组重跑 | [ ] |
| activity trace 显示 OData 和 EquipmentID | [ ] |
| Teams published user 测试通过 | [ ] |
| Agent 和 Test Set 保留至 Copilot 05 | [ ] |

继续前往 [Copilot 05](../../copilot-05-multi-agent-a2a/zh-cn/index.md)。
