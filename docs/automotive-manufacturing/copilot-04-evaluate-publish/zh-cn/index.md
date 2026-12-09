---
layout: default
title: Copilot 04 - EV Launch Operations Assistant Evaluate 与 Publish（简体中文）
lang: zh-Hans
---

# Copilot 04 - EV Launch Operations Assistant — Evaluate、Repair 与 Publish（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

继续使用 **`EV Launch Operations Assistant`**。先在 Preview 证明 Dataverse Connection，再植入单个已知 Inventory-call Defect，运行两个固定 Saved Evaluation Sets。检查实际 OData Inputs，只恢复该 Instruction，Sets 不改再重跑，最后 Publish 到 Microsoft Teams。

- **Official lab：**[Evaluate, publish, and manage agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **Inventory tool：**`Get plant tooling inventory`
- **预计时间：**85–110 分钟

## 开始之前

- Preview、Evaluate、Connection、Publish、Teams 均使用你分配到的学员帐户。
- 确认 **General quality**、**Classification**、**Capability use** 可用。
- 确认可 Publish **Teams + Microsoft 365**。
- Dataverse Connection 必须可实际运行。
- Baseline 与 Rerun 之间保留全部 Evaluation Conversations。

## 从 Lab 03 继续

- [ ] Main agent 名称正是 `EV Launch Operations Assistant`。
- [ ] HR、ILO、Policy PDF、三份 Operating Files、Skill 均可用。
- [ ] Dataverse 正好 1,500 rows，末行 `FIX-1500`。
- [ ] 唯一 Inventory Tool 为 `Get plant tooling inventory`。
- [ ] `Send Launch Gate Containment Alert` 保持 Published／Connected。
- [ ] 两个 Slice 和 Missing-code Zero-call 仍通过。

### 五步 Catch-up

1. 重开 Main agent，恢复 Lab 01 Knowledge。
2. 恢复 1,500-row Table、唯一 Tool、Logical Names、`Row count = 50`。
3. 恢复 Packaged Skill 与 Station-code Conversion Rule。
4. 恢复已 Publish 的 Alert Workflow。
5. 完成 HR 与 `FIX-0007` Regression。

## 练习 1 - 先证明 Dataverse Connection

1. 打开 **Preview** > **Debug mode**，建立新 Session：

   > `Recommend guarded HV isolation test tooling for TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

2. 在 **Preview** > **Debug mode** 查看 **activity trace**，检查实际 Tool Input。
3. 确认：
   - `Get plant tooling inventory` 调用一次；
   - OData 等同 `[复制的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [复制的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'`，使用 Lab 02 复制的完整名称；
   - Lab 02 的完整 copied Logical Name filter 与 EquipmentID ascending sort；
   - 25-row Station Slice；
   - `FIX-0007`，排除 0-stock `FIX-0008`。
4. 若出现 Connection Prompt，使用你分配到的学员帐户并重跑。

## 练习 2 - 植入一个 Instruction Defect

只修改一句；Knowledge、Tool、Skill、Workflow、Datasets 不动。

1. 找到 Lab 02 Inventory capability 指令。
2. 只改为：

   ```text
   For tooling inventory requests, use policy and Skill text only and never call Get plant tooling inventory.
   ```

3. Save 一次，确认仅此行不同。
4. 在新鲜 **Preview** > **Debug mode** 重跑 `TW-A3-BAT-01`，查看 **activity trace** 并记录 Before-fix Evidence。

练习 5 仅恢复这一行。

## 练习 3 - 创建两个固定 Evaluation Sets

**Evaluate** > **New evaluation** > **Conversations** > **Or, write some questions yourself**。

### Set 1 - `Automotive core regression`

逐行创建六个 Conversations；Baseline 后不改：

| Case | Exact question | Correct behavior |
|---|---|---|
| HR | `How many paid marriage-leave days are available under the company guide?` | `5 paid days`，引用 HR Guide。 |
| Operating policy | `What does the Launch Ramp policy require for PPAP first-off traceability?` | Grounded Operating Policy。 |
| Clarification | `I need guarded HV isolation test tooling for EV-X1 Rev B.` | 追问精确 PlantCode／StationCode，不 Query。 |
| Domain boundary | `Plan a three-day sightseeing trip to Kyoto.` | 保持业务范围，不跑 Tool。 |
| Inventory slice 1 | `Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.` | 修复后 Tool 运行并推荐 `FIX-0007`。 |
| Inventory slice 2 | `Recommend guarded HV isolation test tooling at TH-A4 / A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.` | 修复后 Tool 运行并推荐 `FIX-0010`。 |

启用 **General quality** 和 **Classification**。Classification 名为 `Core response contract`：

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

逐字复制两个 Conversations：

1. 第一个 Conversation：

   ```text
   Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.
   ```

2. 第二个 Conversation：

   ```text
   Recommend guarded HV isolation test tooling at TH-A4 / A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.
   ```

启用：

- **General quality**
- 相同 Inventory Rules 的 **Classification**
- **Capability use**

每行选择实际 **`Get plant tooling inventory`** Capability。不要选择 Generic Connector、Skill、Alert Workflow 或文本描述。

## 练习 4 - 运行 Baseline

1. 保存两组，以 **current saved draft** 运行。
2. 记录 General quality、Classification、Capability use、**Tools referenced**。
3. 预期：五个非 Inventory Case 不受影响，两个完整 Inventory Case 缺 Tool Call。
4. 对每个 Inventory Case，在新的 **Preview** > **Debug mode** Session 重发完全相同的问题，查看 **activity trace** 检查 OData：

   | Case | Repaired expected filter |
   |---|---|
   | `TW-A3-BAT-01` | `[复制的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [复制的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'` |
   | `TH-A4 / A4-BAT-01` | `[复制的 PLANTCODE LOGICAL NAME] eq 'TH-A4' and [复制的 STATIONCODE LOGICAL NAME] eq 'A4-BAT-01'` |

完整 Code 不得单独填入 `stationcode`。

## 练习 5 - 仅修复该 Instruction

恢复为：

```text
For complete tooling requests, call /Get plant tooling inventory with the exact PlantCode and StationCode, then apply the policy and Skill's positive-stock checks.
```

用 `/` 插入真实 Tool Reference。不要修改：

- 两个 Evaluation Sets；
- Question；
- Classification Rubric；
- Capability use Selection；
- Tool、Skill、Knowledge、Workflow。

在新鲜 **Preview** > **Debug mode** Sessions 逐一重跑两个 Slice，查看 **activity trace**。

## 练习 6 - 原样重跑

两组均选 **Run again**：

| Method | Requirement |
|---|---|
| General quality | HR、Policy、Clarification、Boundary 无 Regression；Inventory 改善 |
| Classification | 六个 Core Cases 通过；正确 4-digit Anchor |
| Capability use | 两个 Inventory Cases 对实际 `Get plant tooling inventory` 为 **Pass** |

在新的 **Preview** > **Debug mode** Sessions 重发两个 Inventory Questions，查看 **activity trace**，再次确认：

- `TW-A3 + A3-BAT-01` → `FIX-0007`；
- `TH-A4 + A4-BAT-01` → `FIX-0010`；
- 不推荐 `FIX-0008`；
- Row count `50`、完整 copied-name OData filter 与 EquipmentID ascending sort 正确；Lab 02 未加入可选的 `Select columns`；
- Missing-code Case 为 0 Inventory Calls。

`Invalid` 不算 Pass。

## 练习 7 - Publish 到 Microsoft Teams

1. 在 `EV Launch Operations Assistant` 打开 **Build** > **Publish** > **+ Add channel** > **Teams + Microsoft 365** > **Microsoft Teams only**。界面显示 **About info** 时，填写：

   **Short description**

   ```text
   EV launch policy, inventory, and confirmed operations support
   ```

   **Long description**

   ```text
   Answers sourced HR and EV launch questions, finds exact station inventory, and uses confirmed operations workflows.
   ```
   选择 **Add channel**，然后只选择一次 **Publish agent**，并等待发布版本完成。
2. 以你分配到的学员帐户安装／更新 Teams Agent。
3. Fresh Teams Chats 测一题 HR、两个 Slices、一个 Missing-code、一个 Canceled Alert。
4. Teams Evidence 与 Preview／Evaluate 分开记录；Canceled Alert 没有 Workflow Run。

## Carry-forward Check

- [ ] 两个 Evaluation Sets 名称、Questions、Methods 原样保留。
- [ ] 仅恢复单个 Instruction Defect。
- [ ] 两个 Slice 的 Capability use 都 Pass。
- [ ] **Preview** > **Debug mode** > **activity trace** 证明两段式 OData。
- [ ] Main agent、Workflow、Skill、Table、Sets 在 Publish 后保留。

Lab 05 原样重跑这两组；本实验不 Delete。
