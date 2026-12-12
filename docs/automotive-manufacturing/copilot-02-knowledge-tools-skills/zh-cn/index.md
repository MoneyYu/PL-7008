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
- 将结构化 inventory 导入 Dataverse，只复制 **Filter rows** 与 **Sort By** 实际需要的 column logical names，以 Microsoft Dataverse connector action **List rows from selected environment** 配置只读 Tool；从 table picker 选择 table；若 UI 需要手动输入，则粘贴复制的 table set name；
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

### 主要导入路径

本实验只需完成这个主要 **Data workspace** 路径。仅当租户入口不同或无法选择现有 **Primary column** 时，才展开下方备用方式并择一使用；不要重复执行多种导入方法。

1. 在 [Power Apps](https://make.powerapps.com/) 选择获准 Environment，然后打开 **Tables**。

2. 在 **Tables** 页面，若显示 **Create with Excel or .CSV file** tile，直接选择它。若没有该 tile，先选择 **+ New table**，再在 **Choose an option to create tables** 页面选择 **Import an Excel file or .CSV**。
3. 上传 `Plant-Tooling-Inventory.csv`；出现提示时选择 **Import**。Preview 一开始只显示前 20 行，剩余数据在保存后导入。
4. 在 Data workspace 画布上，沿着已上传 CSV 文件延伸出的虚线找到新生成的表方框（通常位于右侧，显示 AI 自动生成的表名，例如 `Equipment`，以及 **Imported with AI** 标签）。选择该表方框右上角的 **...**（不是 CSV 文件上的菜单）> **Properties** 打开 **Edit table**，将 **Display name** 设为：

   ```text
   Plant Tooling Inventory
   ```

5. 在 **Primary column** 选择现有的 `EquipmentID`。不得使用隐藏 Row GUID 或重复 code column。如果此画面无法选择现有 **Primary column**，先不要选择 **Save and exit**。展开下方备用导入方式，改用 **Power Query 备用路径**。
6. 选择 **Save**，再选择 **Save and exit** 创建 Table 并开始后台导入。

<details>
<summary>备用导入方式（仅当 Data workspace 入口不同或无法选择现有 Primary column 时展开，择一使用）</summary>
<div markdown="1">

**直接 external-data preview 路径**

1. 选择 **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上传 `Plant-Tooling-Inventory.csv`，确认第 1 行已作为列标题；仅在列名称或数据类型明显推断错误时，才单击该列标题 > **Edit column** 调整。
3. 打开 **Edit table properties**，将 Display name 设为 `Plant Tooling Inventory`，并在 **Primary column** 选择 `EquipmentID`。
4. 如果 preview 无法选择现有 `EquipmentID`，不要选择 **Create**，改用 Power Query；能够选择时再选择 **Create**。

**Power Query 备用路径**

选择 **Tables** > **Import** > **Import data** > **Text/CSV**，上传 CSV 后选择 **Load to new table**，Table name 使用 `Plant Tooling Inventory`，在 **Unique primary name column** 选择 `EquipmentID`，核对 11 列 Mapping，再选择 **Next** > **Refresh manually** > **Publish**。

若需在 Direct preview 或 Power Query 调整列类型，将 `UnitsAvailable` 设为 **Whole number**（不使用小数）、`QualityApprovalRequired` 与 `SafetyApprovalRequired` 设为 **Yes/No**、`AccessibilityNotes` 与 `SafetyNotes` 设为 **Multiple lines of text**，其余列设为 **Single line of text**。

</div>
</details>

Table 创建后，打开 **Solutions** > **Lab Exercises**（或已批准 Solution），确认 Table 已列出。若 **Preferred solution** 已自动添加，不需操作；未列出时才选择 **Add existing** > **Table** 添加。

### 验证已导入 1,500 行

1. 打开 `Plant Tooling Inventory`，选择 **Refresh** 并等待后台导入完成。
2. 确认 Table 有 **1,500 rows**。

如果立即少于 1,500 rows，稍后再 **Refresh**。

### Copy Logical Name

1. 打开 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Plant Tooling Inventory`。
2. 在 **Schema** card 选择 **Columns**，再选择上方的 **Custom columns** filter。这样会隐藏 system columns，只保留导入的 business columns。
3. Power Apps 一次只能复制一个列名称；`Ctrl+A` 无法批量复制此 grid，过长的 **Name** 也可能在画面上缩短成 `...`。本实验只需复制以下三个 Logical Names：

   - 以 **Display name** 找到目标行。
   - 选择该 Display name 右侧行的 **...** 菜单。
   - 选择 **Advanced** > **Tools** > **Copy logical name**。
   - 把完整小写值立即粘贴到记事本等暂存区，并标注对应 Display name。
   - 对表中的其余目标行重复此操作。

   | Display name | 复制的 Logical Name 用途 |
   |---|---|
   | `EquipmentID` | **Sort By** |
   | `PlantCode` | **Filter rows** |
   | `StationCode` | **Filter rows** |

4. 练习 3 中每个中括号 placeholder 都要替换成整段 copied value；不可缩写成 display name，也不可只替换 prefix。AI-assisted import 可能同时改变名称主体或后缀，例如 `EquipmentID` 可能变成 `cr644_equipmentid1`、`Location` 可能变成 `cr644_locationdescription`。
5. 本实验不需复制其余 business columns；Tool 会省略可选的 **Select columns** input。只有当 **Table name** picker 不能直接选择、必须手填 Table string 时，才从 Table hub 的 **Table properties** card > **Tools** > **Copy set name** 复制 Table 的 **set name**（Solution Table 行的替代路径：**...** > **Advanced** > **Tools** > **Copy set name**）。

## 练习 2 - 添加 Policy 与 Operating Knowledge

Import 期间回到 `EV Launch Operations Assistant`：

1. **Build** > **Knowledge** > **Add knowledge** dialog > **Drag and drop or click to upload**。
2. 逐一上传文件。**Name** 保持文件名，并贴上对应的 **Description**：
   - `Tooling-and-HV-Safety-Policy.pdf`

     **Description**

     ```text
     Approved tooling classes, build-revision fit, HV safety, and Quality/Safety approval policy for the 60 controlled plant stations; does not contain live inventory counts.
     ```

   - `Launch-Ramp-Playbook.pdf`

     **Description**

     ```text
     Model Launch Ramp Week calendar, PPAP and first-piece evidence, release gates, containment, and escalation rules across TW-A1, TW-A2, TW-A3, TH-A4, HQ, and Vehicle Engineering.
     ```

   - `Plant-Assembly-Execution-Guide.docx`

     **Description**

     ```text
     Day/Night Shop Floor execution guide covering pilot-line freeze and changeover, pre-shift launch gates, torque traceability, handoff, and stop-line escalation.
     ```

   - `Launch-Ramp-FAQ.docx`

     **Description**

     ```text
     Approved Model Launch Ramp Week FAQ covering launch dates, plant scope, leave approvals, defect priorities, release-gate boundaries, and tooling rules.
     ```
3. 每份 Description 输入完成后，选择 **Add to agent**，等待四份均显示 **Ready**。不要删除 HR／ILO。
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

### Direct connector action

1. 打开 **Build** > **Tools** > **Add a tool**。
2. 在 **Run a single action** 区段选择 **List rows from selected environment**。
3. 在 **Add a tool** 详细窗格确认类型是 **Connector action**，再选择 **Add**。
4. 使用你分配到的学员帐户建立／确认 Connection。
5. 名称固定为 **`Get plant tooling inventory`**。
6. 设置：

   | Tool Input | Value |
   |---|---|
   | **Environment** | 选择包含 `Plant Tooling Inventory` 的同一个获准 Environment |
   | **Table name** | `Plant Tooling Inventory` 或复制的 set name |
   | **Row count** | `50` |
   | **Select columns** | 不要加入此可选 input。若已存在，先移除；不要保持为 **Dynamically fill with AI**。若 UI 强制保留该行，改用 **Custom value** 并留空，同时确认实际 request 没有 `$select`。 |
   | **Sort By** | `[复制的 EQUIPMENTID LOGICAL NAME] asc` |
   | **Permissions** | **Always allow** |

   整段替换 **Sort By** placeholder，贴上实际复制的 `EquipmentID` Logical Name；不要只假设 prefix 是 `fab_` 或后缀不会改变。

### Stage A - Fixed Custom Filter

1. 将 **Filter rows** 设为 **Custom value**。把两个中括号 token 都换成 **Copy Logical Name** 复制的完整 PlantCode 与 StationCode Logical Name：

   `[复制的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [复制的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'`

   两个中括号 token 都要整段替换；不得把完整 `TW-A3-BAT-01` 放进 StationCode 字段。

2. Description：

   `Read the configured positive-stock tooling inventory only after the exact PlantCode and StationCode are known.`

3. Fresh Preview：

   > `Recommend positive-stock guarded HV isolation test tooling at TW-A3 / A3-BAT-01 for EV-X1 Rev B.`

4. 在 **Preview** > **Debug mode** 查看 **activity trace**，确认只有一次 Tool Call、25-row Slice、`FIX-0007`；`FIX-0008` 是 zero-stock Control。

### Stage B - Fill with AI

1. 将 **Filter rows** 改为 **Fill with AI** / **Dynamically fill with AI**。
2. 粘贴 Input Description 前，把两个中括号 token 都换成 **Copy Logical Name** 复制的完整 Logical Name；不要保留 placeholder，也不要只假设是 `fab_` prefix：

   ```text
   Return one exact Dataverse OData filter using [复制的 PLANTCODE LOGICAL NAME] and [复制的 STATIONCODE LOGICAL NAME].
   The user must supply PlantCode and StationCode, either separately or as one full station code.
   Convert full TW-A3-BAT-01 to [复制的 PLANTCODE LOGICAL NAME] eq 'TW-A3' and [复制的 STATIONCODE LOGICAL NAME] eq 'A3-BAT-01'.
   More examples: TW-A3 / A3-BAT-01; TH-A4 / A4-BAT-01.
   Never place a full PlantStationCode in [复制的 STATIONCODE LOGICAL NAME]. If PlantCode or StationCode is missing
   or cannot be identified as one exact 60-station value, stop, ask for it, and do not run this tool.
   ```

3. Table name、Row count `50`、Sort By 与 Tool Name 保持不变，并再次确认未加入可选的 **Select columns**。
4. Instructions、Skill、Lab 04 Capability use 均指向精确名称 `Get plant tooling inventory`。

### 只保留一个 Inventory Tool

Direct **List rows from selected environment** connector action 是主路径。若必须使用 Read-only Workflow wrapper，wrapper 仍命名 `Get plant tooling inventory`，并在 Server-side 验证 Code 和构造 `$filter`。

加入 wrapper 后，立即 Disable／Remove 原 direct **List rows from selected environment** connector action。最终仅保留一个 Inventory Tool。

## 练习 4 - 上传精确 Skill

1. **Build** > **Skills** > **Upload a skill**，上传 `tooling-recommendation-skill.zip`。
2. 确认 Skill Name 为 `tooling-recommendation`。
3. 若 Upload 受阻但 **Create from blank** 可用，使用下方精确 Packaged `SKILL.md`；`<prefix>_...` 仅是 Skill 内的说明示例，Tool 的实际完整 copied Logical Names 仍以 selected-environment action input 设置为准：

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

- [ ] Dataverse 正好 1,500 rows。
- [ ] Primary name 是 `EquipmentID`。
- [ ] 三个必要 Logical Names 已对应 `EquipmentID`、`PlantCode`、`StationCode`。
- [ ] 仅剩一个 `Get plant tooling inventory`。
- [ ] Row count `50`、EquipmentID ascending Sort By 与 Fill with AI 已保存；未加入可选的 `Select columns`。
- [ ] 两个 Slice 与 Equivalent Codes 通过。
- [ ] 缺 Code 时 Call 为 0。
- [ ] HR、ILO、四份 Operating Knowledge、Skill 仍可用。

保留 Agent、Table、Connection 与 Skill。
