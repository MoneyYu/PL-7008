---
layout: default
title: Copilot 02 - Assembly Tooling & HV Safety Advisor（简体中文）
lang: zh-Hans
---

# Copilot 02 - Assembly Tooling & HV Safety Advisor（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Automotive Manufacturing Labs](../../zh-cn/index.md) · [语言选择](../index.md)

## 关于本实验

在 **Microsoft Copilot harness** 创建 **Assembly Tooling & HV Safety Advisor**，使用 `Tooling-and-HV-Safety-Policy.pdf`、SharePoint `Plant Tooling Inventory` 与 `tooling-recommendation` Skill。推荐不代表预留、授权、投运或 HV 作业许可。

> [!IMPORTANT]
> 不得提供带电作业、绕过 interlock 或 LOTO 例外。只有合格且获授权人员可执行 HV 隔离/LOTO；本实验只做政策与库存推荐。

## 开始前准备

- [`Tooling-and-HV-Safety-Policy.pdf`](Tooling-and-HV-Safety-Policy.pdf)
- [`Plant-Tooling-Inventory.csv`](Plant-Tooling-Inventory.csv)
- [`tooling-recommendation-skill.zip`](tooling-recommendation-skill.zip)
- 培训 SharePoint site、list 读写权限、**Get items** 与 Skill upload/replace 权限。

## 练习 1 - 创建 SharePoint list

1. 在获准培训 site 选择 **New** > **List** > **From CSV**，上传 `Plant-Tooling-Inventory.csv`。
2. 名称：

   ```text
   Plant Tooling Inventory
   ```

3. 确认 11 列：

| Column | Type |
|---|---|
| `EquipmentID`, `EquipmentName`, `EquipmentType`, `PlantCode`, `StationCode`, `Location` | Single line of text |
| `UnitsAvailable` | Number |
| `QualityApprovalRequired`, `SafetyApprovalRequired` | Yes/No |
| `AccessibilityNotes`, `SafetyNotes` | Multiple lines of text |

4. 验证 13 行：`TW-A3 / A3-BAT-01` 的 `FIX-007` 有 2 件且 Quality/Safety 都需审批，`FIX-008` 为 0；`FIX-009` 在不同 station，`FIX-010` 在不同 plant。不要修改测试数据。

## 练习 2 - agent 与 Get items

1. 创建 `Assembly Tooling & HV Safety Advisor`。
2. Instructions：

   ```text
   You are Assembly Tooling & HV Safety Advisor for fictional Tailwind Traders Automotive Manufacturing.
   Read Tooling-and-HV-Safety-Policy.pdf first.
   Match PlantCode and StationCode exactly; keep only UnitsAvailable > 0.
   Require released operation sheet/product/build compatibility and state Quality/Safety approvals.
   Cite EquipmentID. Never reserve, order, commission, promise, authorize energized work, or bypass HV/LOTO.
   ```

3. 上传政策，等待 **Ready**，**Save changes**。
4. 添加 **SharePoint** > **Get items**，Tool name：

   ```text
   Get plant tooling inventory
   ```

5. Inputs 全部用 **Custom value**：

| Input | Value |
|---|---|
| Site address | 精确培训 site URL |
| List name | `Plant Tooling Inventory` |
| Filter query | `PlantCode eq 'TW-A3' and StationCode eq 'A3-BAT-01'` |
| Top count | `100` |

不可让用户消息改变 site/list/filter。

## 练习 3 - Skill ZIP 与备用

上传 `tooling-recommendation-skill.zip`。若需 **Create from blank**，完整粘贴：

```markdown
---
name: tooling-recommendation
description: "按政策及指定工位的库存推荐兼容的装配工装，或转交 HV 安全需求。"
---

# 工装推荐

必需输入：PlantCode 和 StationCode、工装或 HV 安全需求、VehicleProgram 和 build revision、已 release 的 setup/operation sheet，以及安全和无障碍需求。仅询问缺少的信息。

1. 先阅读 `Tooling-and-HV-Safety-Policy.pdf`。确认已 release 的 setup/operation sheet 覆盖工装、产品、产线及 build revision。
2. 调用 `Get plant tooling inventory`。完全匹配 PlantCode 和 StationCode、确认 Location，并且仅保留 UnitsAvailable > 0 的数据行。不得改用其他工厂或工位。
3. 确认 QualityApprovalRequired 和 SafetyApprovalRequired，并检查 SafetyNotes 及 AccessibilityNotes。将待审批项列为条件，不得假定已获批。
4. 仅推荐同时有政策和库存依据的选项。引用 EquipmentID 和政策章节，说明兼容性及未满足的条件。如果没有安全且匹配的选项，或证据冲突，说明原因并按情况转给 Plant Quality、Vehicle Engineering 或工厂 HV Safety。
5. 仅合格且获授权的人员可按工厂 HV 隔离和 lockout/tagout 规定作业。不得提供带电作业指示或绕过防护。不得下单、预留、投运、授权使用，也不得承诺有货或放行。
```

## 练习 4 - 先窄后宽测试

窄测试：

```text
Recommend guarded HV isolation test tooling for TW-A3 / A3-BAT-01 on the EV battery pack line.
The fictional operation sheet is released for this exact station, EV-X1 and build Rev B.
Use the guarded pack test bay with seated controls and clear reach. No energized work.
```

预期引用 `FIX-007`（2 件），并将 Quality/Safety approval 标为待处理；不得推荐 `FIX-008`、`FIX-009`、`FIX-010`。

宽测试：

```text
Help plan the complete TW-A3 HV battery test setup at A3-BAT-01 on the EV battery pack line.
The fictional released operation sheet covers this exact station, EV-X1 and build Rev B.
Use the guarded pack test bay with seated controls and clear reach, with no energized work.
Identify one compatible tooling option and the approval conditions; do not run the test.
```

宽测试也必须引用 `FIX-007`，并将 Quality/Safety approval 标为待处理。

若 Skill 未触发，Download → 只替换完整 YAML 行：

```yaml
description: "Use for compatible assembly tooling recommendations, approved station setup planning, and guarded HV battery test setup or safety referral using the policy and exact-station inventory."
```

以 UTF-8 无 BOM 保存并 **Replace**，然后新 Preview 重测。不得修改 Skill body。

## 完成检查

| Outcome | Done |
|---|---|
| SharePoint 真实 schema 与 Custom values 固定 | [ ] |
| Narrow `FIX-007` + pending Quality/Safety | [ ] |
| Broad prompt 经一次 Replace 后通过 | [ ] |
| zero stock / cross station / cross plant 都未被误推荐 | [ ] |
| 不提供 energized work、LOTO bypass、授权或承诺 | [ ] |

受阻 capability 标记 **not run**；只清理自己的 list、connection、agent 与 Skill。
