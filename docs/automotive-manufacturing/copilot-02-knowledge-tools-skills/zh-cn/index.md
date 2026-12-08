---
layout: default
title: Copilot 02 - EV Launch Operations Assistant Dataverse Inventory（简体中文）
lang: zh-Hans
---

# Copilot 02 - EV Launch Operations Assistant — Dataverse Inventory 与 Skill（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

继续使用 Lab 01 的 **EV Launch Operations Assistant**，结合 operating Knowledge、只读 Dataverse Tool 和封装的 `tooling-recommendation` Skill，针对精确 plant/station inventory 提供建议。

你将学会：

- 添加并验证 tooling policy 与 operating Knowledge，再用 Instructions 限定 PlantCode/StationCode 边界；缺少信息时要求澄清，而不是猜测；
- 将结构化 inventory 导入 Dataverse，并使用复制的 column logical names 配置只读 **Microsoft Dataverse > List rows** Tool；从 table picker 选择 table；若 UI 需要手动输入，则粘贴复制的 table set name；
- 先验证固定 OData `Custom value` filter，再改为 `Fill with AI` 处理动态 exact plant/station query；
- 上传封装 Skill，通过 **Preview > Debug mode > activity trace** 验证 activation，包括必要 code 缺失时要求澄清且不调用 inventory Tool；
- 验证 combined-code query 可触发 Skill、两个 plant/station slice 会生成不同 OData filters，以及 `TW-A3-BAT-01` 与 `TW-A3 / A3-BAT-01` 返回一致结果。

- **Official lab：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **Inventory tool：**`Get plant tooling inventory`
- **预计时间：**75–105 分钟

## 开始之前

- Power Apps、Dataverse、Copilot Studio、Preview 与 Connection 操作均使用你分配到的学员帐户。
- Main agent 与 Dataverse Table 必须在相同获准 Environment／**Lab Exercises** Solution。
- 确认可创建 Table、Import CSV、建立 Connection、添加 Tool、上传／Replace Skill。
- 下载此目录文件：
  - [`Plant-Tooling-Inventory.csv`](Plant-Tooling-Inventory.csv)
  - [`Tooling-and-HV-Safety-Policy.pdf`](Tooling-and-HV-Safety-Policy.pdf)
  - [`tooling-recommendation-skill.zip`](tooling-recommendation-skill.zip)
- 下载 Shared assets：
  - [`Launch-Ramp-Playbook.pdf`](../../assets/zh-cn/Launch-Ramp-Playbook.pdf)
  - [`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-cn/Plant-Assembly-Execution-Guide.docx)
  - [`Launch-Ramp-FAQ.docx`](../../assets/zh-cn/Launch-Ramp-FAQ.docx)

## 从 Lab 01 继续

- [ ] Main agent 是 `EV Launch Operations Assistant`。
- [ ] HR PDF 与 ILO Named source 均为 **Ready**。
- [ ] Missing-role Instruction 与四个 Suggested prompts 仍通过。
- [ ] **Build** > **Knowledge** 中的 **Search all websites** 保持关闭。

### 五步 Catch-up

1. 打开获准的 `EV Launch Operations Assistant`；不要创建 Benefits-only Agent。
2. 添加 HR PDF 与 Lab 01 Instructions。在 **Build** > **Knowledge** > **Public websites** 先关闭 **Search all websites**，再输入 `https://www.ilo.org/topics-and-sectors/working-time-and-work-organization` 并添加 ILO Named source。
3. 通过一个 Marriage Leave 和一个 Launch Ramp Approval Test。
4. 确认 Environment／Solution。
5. 继续 Dataverse Import。

## Inventory Contract

- **Rows：**正好 `1,500`，另有 CSV Header
- **Primary Identifier：**`EquipmentID = FIX-0001..FIX-1500`
- **Slices：**60 个精确 Stations × 每站 25 Rows
- **Positive stock：**仅推荐 `UnitsAvailable > 0`
- **Anchor：**`TW-A3 / A3-BAT-01` 中 `FIX-0007` 是唯一有库存的 `Guarded HV isolation test tooling`；`FIX-0008` 为 0-stock Control

| PlantCode | Exact StationCode Set | Stations |
|---|---|---:|
| `TW-A1` | `A1-STAMP-01`–`A1-STAMP-15` | 15 |
| `TW-A2` | `A2-FINAL-01`–`A2-FINAL-08`；`A2-ADAS-01`–`A2-ADAS-07` | 15 |
| `TW-A3` | `A3-BAT-01`–`A3-BAT-08`；`A3-DRIV-01`–`A3-DRIV-07` | 15 |
| `TH-A4` | `A4-BAT-01`–`A4-BAT-08`；`A4-SUB-01`–`A4-SUB-07` | 15 |

## 练习 1 - 创建并验收 Dataverse Table

### Main import path

1. 在 [Power Apps](https://make.powerapps.com/) 选择获准 Environment。
2. 打开 **Solutions** > **Lab Exercises** > **Tables** > **New table**。
3. 选择 **Create with external data** > **File (Excel, .CSV)**。
4. 上传 `Plant-Tooling-Inventory.csv`；按 **Create** 前核对：

   | CSV Column | Dataverse Type | Required mapping |
   |---|---|---|
   | `EquipmentID` | Text | **Primary name column**；唯一 `FIX-0001`–`FIX-1500` |
   | `EquipmentName` | Text | 原值 |
   | `EquipmentType` | Text | 原值 |
   | `PlantCode` | Text | Plant Slice key |
   | `StationCode` | Text | 去掉 Country 前缀后的 Station key |
   | `Location` | Text | 原值 |
   | `UnitsAvailable` | Whole number | 无小数 |
   | `QualityApprovalRequired` | Yes/No | 保留 true/false |
   | `SafetyApprovalRequired` | Yes/No | 保留 true/false |
   | `AccessibilityNotes` | Text, multiple lines | 完整内容 |
   | `SafetyNotes` | Text, multiple lines | 完整内容 |

5. Display name 设为 `Plant Tooling Inventory`，Primary name 保持 `EquipmentID`。
6. 选择 **Create**。Import 执行期间做练习 2，完成后返回。
7. Refresh 后确认：
   - 表正好 **1,500 rows**；
   - `FIX-1500` 存在且属于 `TH-A4 / A4-SUB-07`。
8. 查找 `FIX-0007`、`FIX-0008`；均须在 `TW-A3 / A3-BAT-01`，Stock 为 `2`、`0`。

### Power Query 备用路径

若 **Create with external data** 不可用，使用 **Tables** > **Import** > **Import data** > **Text/CSV**，Load to new table，应用相同 11 列 Mapping，并选 **Unique primary name column = `EquipmentID`**。仍需完成全部验收。

### Copy Logical Name

1. 打开 **Tables** > `Plant Tooling Inventory` > **Columns**。
2. 对每列使用 **Tools** > **Copy logical name**。Publisher prefix `fab_` 示例：

   | Display name | Example Logical Name | 复制的 JSON / Skill Logical Name |
   |---|---|---|
   | `EquipmentID` | `fab_equipmentid` | `fab_equipmentid` |
   | `EquipmentName` | `fab_equipmentname` | `fab_equipmentname` |
   | `EquipmentType` | `fab_equipmenttype` | `fab_equipmenttype` |
   | `PlantCode` | `fab_plantcode` | `fab_plantcode` |
   | `StationCode` | `fab_stationcode` | `fab_stationcode` |
   | `Location` | `fab_location` | `fab_location` |
   | `UnitsAvailable` | `fab_unitsavailable` | `fab_unitsavailable` |
   | `QualityApprovalRequired` | `fab_qualityapprovalrequired` | `fab_qualityapprovalrequired` |
   | `SafetyApprovalRequired` | `fab_safetyapprovalrequired` | `fab_safetyapprovalrequired` |
   | `AccessibilityNotes` | `fab_accessibilitynotes` | `fab_accessibilitynotes` |
   | `SafetyNotes` | `fab_safetynotes` | `fab_safetynotes` |

3. 从 Table properties 复制 **set name**。
4. 两个 Logical Name 列中的 `fab_` 都替换为你 Environment 复制的实际 Prefix。JSON / Skill 列必须重复完整 Copied Logical Name，不可缩短为裸名称 `equipmentid`、`stationcode` 等。

OData **Filter rows**、**Select columns**、**Sort By** 使用 Logical Name。

## 练习 2 - 添加 Policy 与 Operating Knowledge

Import 期间回到 `EV Launch Operations Assistant`：

1. **Build** > **Knowledge** > **Add knowledge** dialog > **Drag and drop or click to upload**。
2. 上传：
   - `Tooling-and-HV-Safety-Policy.pdf`
   - `Launch-Ramp-Playbook.pdf`
   - `Plant-Assembly-Execution-Guide.docx`
   - `Launch-Ramp-FAQ.docx`
3. 选择 **Add to agent**，等四份均显示 **Ready**。逐一在 **Knowledge** 选择 File chip，打开 **Edit knowledge source**，确认 Name／Description 后选择 **Save**。不要删除 HR／ILO。
4. 追加：

   ```text
   # Equipment advisory
   - Read Tooling-and-HV-Safety-Policy.pdf before recommending tooling.
   - Use the exact plant and station; never substitute stock from another station.
   - Require a complete PlantCode and StationCode before calling inventory.
   - If the user gives a full code such as TW-A3-BAT-01, convert it to PlantCode TW-A3
     and StationCode A3-BAT-01.
   - If either value is missing or cannot be identified exactly, ask for it and do not call inventory.
   - Recommend only positive-stock rows with UnitsAvailable > 0, cite EquipmentID, and explain
     QualityApprovalRequired, SafetyApprovalRequired, revision fit, and policy conditions.
   - Keep HR questions, public ILO questions, and operating-policy questions on the configured sources.

   # Identifiers
   - A complete inventory code is PlantCode + StationCode, for example TW-A3 + A3-BAT-01.
   - Never put the full TW-A3-BAT-01 value in stationcode.
   - The 60 valid StationCode values are the 15-per-plant sets declared in the inventory contract.
   ```

5. Save 后做一次 Policy-only Preview，确认没有 Dataverse Call。

## 练习 3 - 配置唯一 Inventory Tool

### Direct Connector

1. **Build** > **Tools** > **Add a tool** > **Connectors** > **Microsoft Dataverse** > **List rows**。
2. 名称固定为 **`Get plant tooling inventory`**。
3. 使用你分配到的学员帐户建立／确认 Connection。
4. 设置：

   | Tool Input | Value |
   |---|---|
   | **Table name** | `Plant Tooling Inventory` 或复制的 set name |
   | **Row count** | `50` |
   | **Select columns** | `<prefix>_equipmentid,<prefix>_equipmentname,<prefix>_equipmenttype,<prefix>_plantcode,<prefix>_stationcode,<prefix>_location,<prefix>_unitsavailable,<prefix>_qualityapprovalrequired,<prefix>_safetyapprovalrequired,<prefix>_accessibilitynotes,<prefix>_safetynotes` |
   | **Sort By** | `<prefix>_equipmentid asc` |
   | **Permissions** | **Always allow** |

   `fab_` 示例：

   `fab_equipmentid,fab_equipmentname,fab_equipmenttype,fab_plantcode,fab_stationcode,fab_location,fab_unitsavailable,fab_qualityapprovalrequired,fab_safetyapprovalrequired,fab_accessibilitynotes,fab_safetynotes`

### Stage A - Fixed Custom Filter

1. **Filter rows = Custom value**：

   `fab_plantcode eq 'TW-A3' and fab_stationcode eq 'A3-BAT-01'`

2. Description：

   `Read the configured positive-stock tooling inventory only after the exact PlantCode and StationCode are known.`

3. Fresh Preview：

   > `Recommend positive-stock guarded HV isolation test tooling at TW-A3 / A3-BAT-01 for EV-X1 Rev B.`

4. 在 **Preview** > **Debug mode** 查看 **activity trace**，确认只有一次 Tool Call、25-row Slice、`FIX-0007`；`FIX-0008` 是 zero-stock Control。

### Stage B - Fill with AI

1. 将 **Filter rows** 改为 **Fill with AI** / **Dynamically fill with AI**。
2. Input Description：

   ```text
   Return one exact Dataverse OData filter using fab_plantcode and fab_stationcode.
   The user must supply PlantCode and StationCode, either separately or as one full station code.
   Convert full TW-A3-BAT-01 to fab_plantcode eq 'TW-A3' and fab_stationcode eq 'A3-BAT-01'.
   More examples: TW-A3 / A3-BAT-01; TH-A4 / A4-BAT-01.
   Never place a full PlantStationCode in stationcode. If PlantCode or StationCode is missing
   or cannot be identified as one exact 60-station value, stop, ask for it, and do not run this tool.
   ```

3. Table name、Row count `50`、Select columns、Sort By 与 Tool Name 保持不变。
4. Instructions、Skill、Lab 04 Capability use 均指向精确名称 `Get plant tooling inventory`。

### 只保留一个 Inventory Tool

Direct **List rows** 是主路径。若必须使用 Read-only Workflow wrapper，wrapper 仍命名 `Get plant tooling inventory`，并在 Server-side 验证 Code 和构造 `$filter`。

加入 wrapper 后，立即 Disable／Remove 原 Direct connector。最终仅保留一个 Inventory Tool。

## 练习 4 - 上传精确 Skill

1. **Build** > **Skills** > **Upload a skill**，上传 `tooling-recommendation-skill.zip`。
2. 确认 Skill Name 为 `tooling-recommendation`。
3. 若 Upload 受阻但 **Create from blank** 可用，使用下方精确 Packaged `SKILL.md`：

```markdown
---
name: tooling-recommendation
description: "按政策检查后，从精确 60 个工位库存切片推荐兼容且有正库存的工装。"
---

# 工装推荐

必需输入：PlantCode、StationCode、若有则提供完整 PlantStationCode、工装需求、VehicleProgram/build revision、released operation sheet，以及安全／无障碍需求。工厂和工位任一缺失时先询问，不得调用库存工具。

1. 先阅读 `Tooling-and-HV-Safety-Policy.pdf`，确认 EquipmentType、VehicleProgram/build revision、released setup 及 Quality／Safety 条件。
2. 将完整 `TW-A3-BAT-01` 规范化为 `<prefix>_plantcode eq 'TW-A3' and <prefix>_stationcode eq 'A3-BAT-01'`；不得将完整代码填入 `<prefix>_stationcode`。
3. 仅以精确工厂／工位值调用 `Get plant tooling inventory`，按 `<prefix>_equipmentid asc` 排序，只保留 `UnitsAvailable > 0`。
4. 仅推荐有政策依据的正库存数据行。引用 EquipmentID 和政策章节，说明版本兼容性及 QualityApprovalRequired、SafetyApprovalRequired、SafetyNotes、AccessibilityNotes。
5. 没有合格数据行时明确说明。进行中的 PPAP／质量或 HV／LOTO 个案交由专责窗口；不得替换其他工位、下单、预留、授权使用或提供带电作业步骤。
```

## 练习 5 - 两个 Slice、等价写法与 Zero-call

每项都使用 Fresh Preview。

### Slice 1 - Combined code

> `Recommend guarded HV isolation test tooling at TW-A3-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

预期：Skill 激活；Filter 分为 `TW-A3`／`A3-BAT-01`；推荐 `FIX-0007`；排除 0-stock `FIX-0008`。

### Slice 2 - Separate values

> `Recommend guarded HV isolation test tooling for PlantCode TH-A4 and StationCode A4-BAT-01 for EV-X1 Rev B. The released operation sheet is for this exact station.`

预期：Filter 为 `TH-A4 / A4-BAT-01`，推荐 `FIX-0010`。在 **Preview** > **Debug mode** 查看 **activity trace**，确认 Filter 与 Slice 1 不同。

### Equivalent-code Regression

用 `TW-A3 / A3-BAT-01` 重跑 Slice 1，结果必须相同。

### Missing-code Zero-call

> `Recommend guarded HV isolation test tooling for EV-X1 Rev B. I do not have the plant or station code yet.`

预期：追问 PlantCode／StationCode，**`Get plant tooling inventory` 执行 0 次**。

最后重跑 Marriage Leave 与 Tooling Policy Regression。

## Carry-forward Check

- [ ] Dataverse 正好 1,500 rows，含 `FIX-1500`。
- [ ] Primary name 是 `EquipmentID`。
- [ ] Logical Name Mapping 完整。
- [ ] 仅剩一个 `Get plant tooling inventory`。
- [ ] Row count `50`、Select columns、`equipmentid asc`、Fill with AI 已保存。
- [ ] 两个 Slice 与 Equivalent Codes 通过。
- [ ] 缺 Code 时 Call 为 0。
- [ ] HR、ILO、四份 Operating Knowledge、Skill 仍可用。

保留 Agent、Table、Connection 与 Skill。
