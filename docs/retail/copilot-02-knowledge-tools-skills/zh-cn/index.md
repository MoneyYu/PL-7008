---
layout: default
title: Copilot 02 - Store Equipment & Display Advisor（简体中文）
lang: zh-Hans
---

# Copilot 02 - Store Equipment & Display Advisor（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

使用 **Microsoft Copilot harness** 创建 **Store Equipment & Display Advisor**，组合：

- `Store-Equipment-Policy.pdf` 政策 knowledge
- SharePoint 培训列表中的当前库存
- SharePoint **Get items** tool
- `store-equipment-recommendation-skill.zip`

测试窄需求与广泛门店装备需求，并根据 Skill 是否被触发来调整 description。

- **对应官方实验：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **预计时间：**75–90 分钟
- **级别：**200

> [!IMPORTANT]
> 仅使用获准培训 SharePoint site。清单、政策、库存和 Skill 都是虚构内容，不可读取生产设备列表。

## 开始前准备

| Done | 所需条件 |
|---|---|
| [ ] | Microsoft Copilot Studio 新体验与 Copilot Credits |
| [ ] | 可创建/读取 list 的培训 SharePoint site |
| [ ] | SharePoint **Get items** 权限 |
| [ ] | Skill 上传权限 |
| [ ] | [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf) |
| [ ] | [`Store-Equipment-Inventory.csv`](Store-Equipment-Inventory.csv) |
| [ ] | [`store-equipment-recommendation-skill.zip`](store-equipment-recommendation-skill.zip) |

若策略阻止 SharePoint 或 connector，不要绕过。仅保留策略回答并记录实时库存步骤**未执行**。

## 练习 1 - 创建 SharePoint 库存

1. 打开 [Microsoft 365](https://www.microsoft365.com/) > **SharePoint**，进入获准培训 site。
2. **New** > **List** > **From CSV**，上传 `Store-Equipment-Inventory.csv`。
3. List 名称：

   ```text
   Store Equipment Inventory
   ```

4. 列类型：

| Column | Type |
|---|---|
| `EquipmentID` | Single line of text |
| `EquipmentName` | Single line of text |
| `EquipmentType` | Single line of text |
| `Location` | Single line of text |
| `UnitsAvailable` | Number |
| `ManagerApprovalRequired` | Yes/No |
| `AccessibilityNotes` | Multiple lines of text |

5. 创建后确认 8 行。`S101` 的 `EQ-002` 库存为 0；`EQ-003` 库存为 2 且需审批；`S103` 的 `EQ-006` 库存为 0。
6. 记录准确的 site URL 和 list 名称。

## 练习 2 - agent 与政策 knowledge

1. 创建：

   ```text
   Name: Store Equipment & Display Advisor
   Description: Recommends approved Tailwind Traders store equipment using policy and current training inventory.
   ```

2. Instructions：

   ```text
   # Role
   You are the Tailwind Traders Store Equipment & Display Advisor.

   # What you do
   - Use the Store Equipment Policy for approved use, accessibility, and approval rules.
   - Use the Get store equipment inventory tool for location and availability.
   - Match Location and keep only UnitsAvailable > 0.
   - State required manager approval.
   - Ask only for missing store, need, scenario, accessibility, or approval context.

   # Boundaries
   - Never assume inventory or approval.
   - Never reserve, order, purchase, or promise delivery.
   - If evidence conflicts or no option exists, explain and escalate.
   ```

3. **Save changes**；上传 `Store-Equipment-Policy.pdf`，等待 Ready。
4. 新 Preview 测试：

   ```text
   Which store equipment requires manager approval?
   ```

预期：无障碍结账架、便携式读卡器和用电陈列设备，并引用政策。

## 练习 3 - SharePoint Get items

1. **Build** > **Tools** > **Add a tool** > **Connectors** > **SharePoint** > **Get items**。
2. 使用获准 connection。
3. Tool 名称：

   ```text
   Get store equipment inventory
   ```

4. 设置；Site address 与 List name 必须固定，不可从用户消息动态推测：

| Field | Fill using | Value |
|---|---|---|
| Site address | **Custom value** | 精确培训 site URL |
| List name | **Custom value** | `Store Equipment Inventory` |
| Filter query | **Custom value** | 先留空 |
| Top count | **Custom value** | `100` |

5. Description：

   ```text
   Retrieves current fictional store equipment inventory from the approved training SharePoint list. Use it after policy identifies approved requirements.
   ```

6. **Ask the end user before running = Yes**；**Save changes**。
7. 新 Preview：

   ```text
   What equipment is available at S101 for a staffed checkout?
   ```

预期：调用 `Get store equipment inventory`，只筛 `Location = S101`，且因库存为 0 不推荐 `EQ-002`。

## 练习 4 - 上传 Skill

1. **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上传 `store-equipment-recommendation-skill.zip`。
3. 确认 `store-equipment-recommendation`；**Save changes** 后开启新 Preview。

上传失败时选择 **Create from blank**，逐字粘贴：

```markdown
---
name: store-equipment-recommendation
description: "根据门店设备政策和指定地点库存，推荐便携式条码扫描仪或陈列架。"
---

# 门店设备推荐

必需输入：门店／地点（Store/Location）、设备需求、工作或陈列场景、无障碍需求和审批限制。仅询问缺少的信息。

1. 先查阅门店设备政策知识源，确认获批用途、无障碍要求和门店经理的审批限制。
2. 再调用 `Get store equipment inventory`，仅保留 Location 匹配、UnitsAvailable > 0，并符合政策和审批限制的记录。
3. 仅推荐有依据的选项。引用政策章节和 EquipmentID，说明推荐理由，并注明使用前需要获得的审批。
4. 如果没有兼容选项或来源存在冲突，说明限制，必要时上报门店经理。不得下单、预留设备或承诺调拨。
```

### 窄需求

```text
Recommend an available scanner for a staffed checkout at S101. No accessibility request.
```

预期：Skill、政策和 `Get items` 均被使用；`EQ-002` 因库存 0 被排除。

### 广泛需求

新 Preview：

```text
Help me prepare an approved accessible checkout and display setup at S101.
```

原 description 可能无法触发。记录实际结果后：

1. 打开已上传的 `store-equipment-recommendation` Skill，选择 **Download**（或 **...** > **Download**）。
2. 打开下载的 Markdown，只将 `description:` 改为：

   ```text
   Use when a user asks to recommend or compare approved store checkout, display, or accessibility equipment for a location.
   ```

3. 以 UTF-8（无 BOM）保存。
4. 返回 **Skills**，选择该 Skill > **...** > **Replace**，上传修改后的文件。
5. 确认替换、选择 **Save changes**，新建 Preview，再测试。

若因上传失败使用 **Create from blank** 备用路径，可直接编辑；主路径必须使用 **Replace**。`EQ-003` 有库存但需经理审批，agent 必须说明尚未获批。

## 完成检查

| Outcome | Done |
|---|---|
| SharePoint list 有 8 行虚构数据和正确类型 | [ ] |
| Policy 回答有引用 | [ ] |
| `Get store equipment inventory` 使用正确 site/list | [ ] |
| 零库存 `EQ-002` 未被推荐 | [ ] |
| Skill ZIP 或逐字备用内容已载入 | [ ] |
| description 调整后广泛需求通过 | [ ] |
| 审批未被推测 | [ ] |

只清理本次培训创建的 list、agent、connection 或 Skill，不得删除共享或生产资源。
