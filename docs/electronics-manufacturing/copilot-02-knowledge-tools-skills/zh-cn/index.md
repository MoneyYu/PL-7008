---
layout: default
title: Copilot 02 - 添加 FATP Fixture Knowledge、Tool 与 Skill (简体中文)
lang: zh-Hans
---

# Copilot 02 - 添加 FATP Fixture Knowledge、Tool 与 Skill (简体中文)

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

继续使用 Copilot 01 的 **FATP Operations Assistant**，结合受控 Knowledge、只读 Dataverse Tool 和封装 Skill，仅针对有效的 plant test-station 上下文推荐 fixture 或 ESD equipment。

你将学会：

- 添加并验证 Fixture/ESD policy 和 Peak Ramp operating Knowledge，再用 Instructions 限定标识符边界；信息缺失或不一致时要求澄清，而不是猜测；
- 将结构化 inventory 导入 Dataverse，只复制 **Filter rows** 与 **Sort By** 实际需要的 column logical names，以 Microsoft Dataverse connector action **List rows from selected environment** 配置只读 Tool `Get plant fixture inventory`；从 table picker 选择 table；若 UI 需要手动输入，则粘贴复制的 table set name；
- 先通过固定 OData `Custom value` filter 验证，再切换到 `Fill with AI` 处理动态 exact-slice query；
- 上传 `fixture-recommendation` Skill，通过 **Preview > Debug mode > activity trace** 验证 activation、Tool inputs 和结果，包括必要标识符缺失或不一致时要求澄清且不调用 inventory Tool；
- 测试 broad prompt，然后仅 **Replace** Skill activation 的 `description:`，再重跑 broad 和 narrow prompts，确认 activation 改善且 Skill 逻辑不变。

- **官方实验：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **预计时间：**100–130 分钟
- **等级：**200

## 五步 Catch-up

若从本实验加入，只完成：

1. 打开 **FATP Operations Assistant**，确认 **Microsoft Copilot harness**。
2. 确认 Microsoft authentication、HR PDF 和 ILO source。
3. 确认缺少 Production Line/Office&R&D 角色时会询问。
4. 不创建另一 fixture advisor。
5. 用新 Preview 验证一题 HR citation。

## 数据契约

| 文件 | 用途 |
|---|---|
| [`Plant-Fixture-Inventory.csv`](Plant-Fixture-Inventory.csv) | 精确 1,500 条 fixture inventory |
| [`Fixture-and-ESD-Policy.pdf`](Fixture-and-ESD-Policy.pdf) | Fixture、ESD、quality、safety policy |
| [`fixture-recommendation-skill.zip`](fixture-recommendation-skill.zip) | Packaged Skill |
| [`Peak-Ramp-Playbook.pdf`](../../assets/zh-cn/Peak-Ramp-Playbook.pdf) | Freeze、Peak、owner、handoff policy |
| [`Line-Execution-Guide.docx`](../../assets/zh-cn/Line-Execution-Guide.docx) | FATP execution guidance |
| [`Peak-Ramp-FAQ.docx`](../../assets/zh-cn/Peak-Ramp-FAQ.docx) | Approved operations answers |

CSV header：

```text
EquipmentID,EquipmentName,EquipmentType,PlantCode,LineCode,Location,UnitsAvailable,QualityApprovalRequired,SafetyApprovalRequired,AccessibilityNotes,SafetyNotes
```

固定规则：

- `EquipmentID` 为唯一 Text：`FIX-0001`–`FIX-1500`。
- 精确 **1,500 data rows**。
- **60 个 fixture test station × 25 rows**，不是 20 条 catalog line。
- 最后一行 control row 是 `FIX-1500`。
- `PlantCode` 只可为 `TW-N1`、`TW-C2`、`TW-S3`、`MY-P4`。
- `LineCode` 只接受下面的 fixture test station code。
- 仅 `UnitsAvailable > 0` 可推荐；approval flag 是未决条件。

| Plant | 15 个 fixture test station |
|---|---|
| `TW-N1` | `N1-FATP-01`–`08`、`N1-SMT-01`–`07` |
| `TW-C2` | `C2-AOI-01`–`08`、`C2-SMT-01`–`07` |
| `TW-S3` | `S3-PWR-01`–`08`、`S3-FATP-01`–`07` |
| `MY-P4` | `P4-FATP-01`–`08`、`P4-SMT-01`–`07` |

Catalog 另有 20 个 `PlantLineCode`：

```text
TW-N1-L1-SRV, TW-N1-L2-NET, TW-N1-L3-PWR, TW-N1-L4-AUT, TW-N1-L5-EDG,
TW-C2-L1-SRV, TW-C2-L2-NET, TW-C2-L3-PWR, TW-C2-L4-AUT, TW-C2-L5-EDG,
TW-S3-L1-SRV, TW-S3-L2-NET, TW-S3-L3-PWR, TW-S3-L4-AUT, TW-S3-L5-EDG,
MY-P4-L1-SRV, MY-P4-L2-NET, MY-P4-L3-PWR, MY-P4-L4-AUT, MY-P4-L5-EDG
```

`L2-NET` 是 catalog line 片段，绝不能推导成 `C2-AOI-01`。

## 练习 1 - 导入 1,500-row Dataverse Table

### 任务 1.1 - 预检

1. 在 [Power Apps](https://make.powerapps.com/) 和 Copilot Studio 选择同一已批准 environment。
2. 确认可创建 table 且 Agent 可读取。
3. 打开 **Solutions** > **Lab Exercises** 或已批准 solution。
4. 确认没有重复 `Plant Fixture Inventory` table。

### 任务 1.2 - 从 CSV 创建

本实验只需完成这个主要 **Data workspace** 路径。仅当租户入口不同或无法选择现有 **Primary column** 时，才展开下方备用方式并择一使用；不要重复执行多种导入方法。

1. 在 **Tables** 页面，若显示 **Create with Excel or .CSV file** tile，直接选择它。若没有该 tile，先选择 **+ New table**，再在 **Choose an option to create tables** 页面选择 **Import an Excel file or .CSV**。
2. 上传 `Plant-Fixture-Inventory.csv`；出现提示时选择 **Import**。Preview 一开始只显示前 20 行，剩余数据在 Table 保存后后台导入。
3. 在 Data workspace 画布上，沿着已上传 CSV 文件延伸出的虚线找到新生成的表方框（通常位于右侧，显示 AI 自动生成的表名，例如 `Equipment`，以及 **Imported with AI** 标签）。选择该表方框右上角的 **...**（不是 CSV 文件上的菜单）> **Properties** 打开 **Edit table**，将 **Display name** 设为：

   ```text
   Plant Fixture Inventory
   ```

4. 在 **Primary column** 选择现有的 `EquipmentID`。不得使用隐藏的 Dataverse GUID，也不得使用重复的 `LineCode`。如果此画面无法选择现有 **Primary column**，先不要选择 **Save and exit**。展开下方备用导入方式，改用 **Power Query 备用路径**。
5. 选择 **Save**，再选择 **Save and exit** 创建 Table 并开始后台导入。

<details>
<summary>备用导入方式（仅当 Data workspace 入口不同或无法选择现有 Primary column 时展开，择一使用）</summary>
<div markdown="1">

**直接 external-data preview 路径**

1. 选择 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上传 `Plant-Fixture-Inventory.csv`，确认第 1 行已作为列标题；仅在列名称或数据类型明显推断错误时，才单击该列标题 > **Edit column** 调整。
3. 打开 **Edit table properties**，将 Display name 设为 `Plant Fixture Inventory`，并在 **Primary column** 选择 `EquipmentID`。
4. 如果 preview 无法选择现有 `EquipmentID` 作为 **Primary column**，不要选择 **Create**，改用 Power Query；能够选择时再选择 **Create**。

**Power Query 备用路径**

1. 选择 **Tables** > **Import** > **Import data** > **Text/CSV**。
2. 上传 `Plant-Fixture-Inventory.csv`，核对标题与字段类型，并选择 **Load to new table**。
3. Table name 使用 `Plant Fixture Inventory`，在 **Unique primary name column** 选择 `EquipmentID`；核对 Mapping 后选择 **Next** > **Refresh manually** > **Publish**。

若需在 Direct preview 或 Power Query 调整列类型，将 `UnitsAvailable` 设为 **Whole number**（不使用小数）、`QualityApprovalRequired` 与 `SafetyApprovalRequired` 设为 **Yes/No**、`AccessibilityNotes` 与 `SafetyNotes` 设为 **Multiple lines of text**，其余列设为 **Single line of text**。

</div>
</details>

Table 创建后，打开 **Solutions** > **Lab Exercises**（或已批准的 Solution），确认 Table 已列出。若 **Preferred solution** 已自动添加，不需操作；未列出时才选择 **Add existing** > **Table** 添加。后台导入期间可先做练习 2。

### 任务 1.3 - 验证已导入 1,500 行

1. 打开 `Plant Fixture Inventory` 并选择 **Refresh**，等待后台导入完成。
2. 确认 Table 有 **1,500 rows**。

如果 Table 创建后立即少于 1,500 rows，稍后再 **Refresh**，等待后台导入完成。

### 任务 1.4 - 记录 Logical Name

1. 打开 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Plant Fixture Inventory`。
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
   | `LineCode` | **Filter rows** |

4. 练习 3 中每个中括号 placeholder 都要替换成整段 copied value；不可缩写成 display name，也不可只替换 prefix。AI-assisted import 可能同时改变名称主体或后缀，例如 `EquipmentID` 可能变成 `cr644_equipmentid1`、`Location` 可能变成 `cr644_locationdescription`。
5. 本实验不需复制其余 business columns；Tool 会省略可选的 **Select columns** input。只有当 **Table name** picker 不能直接选择、必须手填 Table string 时，才从 Table hub 的 **Table properties** card > **Tools** > **Copy set name** 复制 Table 的 **set name**（Solution Table 行的替代路径：**...** > **Advanced** > **Tools** > **Copy set name**）。

## 练习 2 - 添加 Knowledge 与累积 Instructions

在原 `FATP Operations Assistant` 中：

1. 打开 **Build** > **Knowledge**，逐一上传文件。**Name** 保持文件名，并贴上对应的 **Description**：
   - `Fixture-and-ESD-Policy.pdf`

     **Description**

     ```text
     Approved fixture classes, board-revision fit, ESD safety, and Quality/Safety approval policy for test stations in TW-N1, TW-C2, TW-S3, and MY-P4; does not contain live inventory counts.
     ```

   - `Peak-Ramp-Playbook.pdf`

     **Description**

     ```text
     Peak Shipment Week playbook covering freeze and changeover dates, plant and line readiness, quality/safety governance, and control-room escalation across TW-N1, TW-C2, TW-S3, MY-P4, HQ, and R&D.
     ```

   - `Line-Execution-Guide.docx`

     **Description**

     ```text
     Day/Night Production Line execution guide covering Peak Ramp timing, pre-shift checks, in-shift controls, handoff, control-room service levels, and stop-line escalation.
     ```

   - `Peak-Ramp-FAQ.docx`

     **Description**

     ```text
     Approved Peak Ramp FAQ covering shipment dates, plant scope, leave restrictions, incident priority rules, required fixture inventory fields, and escalation contacts.
     ```
2. 每份 Description 贴上后，选择 **Add to agent**，等待四份均显示 **Ready**。
3. 确认 HR PDF 与 ILO source 仍在。
4. 在 **Build** > **Knowledge** > **Public websites** 保持 **Search all websites** 关闭。

在 Copilot 01 Instructions 后追加：

```text
# Peak Ramp and fixture knowledge
- Peak Ramp dates、handoff、owner、changeover 和 escalation policy 以三份 Peak Ramp 文件为准。
- 推荐设备前先读 Fixture-and-ESD-Policy.pdf。
- HR、Peak Ramp、catalog、inventory、incident record 和确认后通知都由
  FATP Operations Assistant 处理。

# Equipment identifiers
- Inventory request 必须有精确 PlantCode 和 fixture test station LineCode。
- PlantCode 只接受 TW-N1、TW-C2、TW-S3、MY-P4。
- Fixture LineCode 是 60 站值，例如 N1-SMT-01 或 C2-AOI-01。
- Catalog PlantLineCode TW-C2-L2-NET 或 L2-NET 片段不是 fixture LineCode，
  绝不能转换成 C2-AOI-01 或其他 station。
- 任一 identifier 缺失时先询问，不查询。

# Equipment recommendation
- 取得两个精确 identifier 后才调用 /Get plant fixture inventory。
- 使用精确 station slice、按 EquipmentID 排序，只保留 UnitsAvailable > 0。
- QualityApprovalRequired 和 SafetyApprovalRequired 是 pending condition，不是审批。
- 引用 EquipmentID 和 policy section；不预订或承诺库存。
```

创建 Tool 后用 `/` 插入真实引用。

## 练习 3 - 添加 `Get plant fixture inventory`

### 任务 3.1 - 配置 List rows from selected environment

1. 打开 **Build** > **Tools** > **Add a tool**。
2. 在 **Run a single action** 区段选择 **List rows from selected environment**。
3. 在 **Add a tool** 详细窗格确认类型是 **Connector action**，再选择 **Add**。
4. 选择已批准 Dataverse connection。
5. Tool name：

   ```text
   Get plant fixture inventory
   ```

6. 设置：

| 字段 | 值 |
|---|---|
| Environment | 选择包含 `Plant Fixture Inventory` 的同一个获准 Environment |
| Table name | 选择 `Plant Fixture Inventory`；UI 要求 set name 时粘贴已复制值 |
| Row count | `50` |
| Select columns | 不要加入此可选 input。若已存在，先移除；不要保持为 **Dynamically fill with AI**。若 UI 强制保留该行，改用 **Custom value** 并留空，同时确认实际 request 没有 `$select`。 |
| Sort By | `[复制的 EQUIPMENTID LOGICAL NAME] asc` |
| Permissions | **Always allow** |
| When this tool may be used | Agent may use this tool at any time |
| After running | Write the response with generative AI |

整段替换 **Sort By** placeholder，贴上实际复制的 `EquipmentID` Logical Name；不要只假设 prefix 是 `fab_` 或后缀不会改变。`50` 大于最大 25-row slice，避免截断。

### 任务 3.2 - Stage A：固定 Custom query

先将 **Filter rows** 设为 **Custom value**。粘贴前，将两个中括号 token 都替换为完整 copied Logical Name：

```odata
[复制的 PLANTCODE LOGICAL NAME] eq 'TW-N1' and [复制的 LINECODE LOGICAL NAME] eq 'N1-SMT-01'
```

Tool description：

```text
Read the approved Plant Fixture Inventory Dataverse table. The current custom
filter proves the exact TW-N1 / N1-SMT-01 slice. Match PlantCode and fixture
test station LineCode using copied logical names and return rows in EquipmentID
order. This read does not reserve equipment.
```

保存并打开新 **Preview**，启用 **Debug mode**：

```text
Show the available ESD grounding kit for the fixed TW-N1 / N1-SMT-01 inventory slice.
```

在 **Preview** > **Debug mode** > activity trace 确认：连接成功、OData 精确、可见 25 rows，唯一正库存 match 为 `FIX-0002`、5 units、Safety approval pending。

### 任务 3.3 - Stage B：改为 Fill with AI

只将 **Filter rows** 改为 **Fill with AI**。粘贴到 field description 前，将每个中括号 token 都替换为完整 copied Logical Name：

```text
Build one Dataverse OData $filter using [复制的 PLANTCODE LOGICAL NAME] and
[复制的 LINECODE LOGICAL NAME]. Require an exact PlantCode and exact 60-station
fixture test station LineCode. Use:
[复制的 PLANTCODE LOGICAL NAME] eq 'TW-C2' and [复制的 LINECODE LOGICAL NAME] eq 'C2-AOI-01'.
Never derive fixture LineCode from catalog PlantLineCode or L2-NET. If either
identifier is missing, ask and make no call.
```

保留 Table name、`Row count = 50`、Sort By 与其余 Tool 设置不变，并再次确认未加入可选的 **Select columns**。Tool description：

```text
Read one exact PlantCode plus fixture test station LineCode slice from Plant
Fixture Inventory. Reject missing identifiers. Never translate catalog
TW-C2-L2-NET or L2-NET into C2-AOI-01. Use copied Logical Names, the 50-row
limit, and EquipmentID ascending sort. This tool is read-only.
```

若使用只读 wrapper Workflow，connector 前必须验证 60 个允许 pair；发布 wrapper 后，**停用或删除原直接 `List rows from selected environment` Tool**，确保只有一个 Tool 路径。

## 练习 4 - 添加完全相同的 Skill

1. **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上传 `fixture-recommendation-skill.zip`。
3. 确认 `fixture-recommendation`。

ZIP 内的 `SKILL.md` 精确内容如下。`<prefix>_...` 仅是 Skill 内的说明示例；selected-environment action Tool 的实际设置仍以任务 1.4 复制的完整 Logical Names 为准。

```markdown
---
name: fixture-recommendation
description: "从精确工厂治具测试站库存切片推荐获批治具或 ESD 设备。"
---

# 治具推荐

必需输入：PlantCode、治具测试站 LineCode、设备需求、产品／board revision、质量、安全和无障碍需求。PlantCode 或治具测试站 LineCode 缺失时先询问，不得调用库存工具；不得将目录 PlantLineCode 当作治具测试站代码。

1. 先阅读 `Fixture-and-ESD-Policy.pdf`，确认 EquipmentType、released setup、产品／board revision、ESD、安全和无障碍要求。
2. 取得两个精确代码后才调用 `Get plant fixture inventory`。使用复制的 `<prefix>_plantcode` 和 `<prefix>_linecode` logical name 筛选、按 `<prefix>_equipmentid asc` 排序，仅保留 `UnitsAvailable > 0`。
3. 应用 QualityApprovalRequired 和 SafetyApprovalRequired；待审批标记一律列为条件，不得视为已获批。
4. 仅推荐有政策依据的正库存数据行。引用 EquipmentID 和政策章节，说明产品、工位和审批兼容性。
5. 不得改用其他工厂／工位或承诺有货。没有合格数据行时，说明结果并将进行中的质量或 ESD 状态交由指定专责窗口。
```

### 两个 Slice

新 Preview 1；启用 **Debug mode**：

```text
针对 TW-N1、fixture test station N1-SMT-01，推荐可用 ESD grounding kit。
Board revision 以 released setup 为准，没有无障碍例外；说明 approval condition。
```

预期 `FIX-0002`、5 units、Safety approval pending；在新 **Preview** 中启用 **Debug mode**，确认 activity trace 使用 `TW-N1` + `N1-SMT-01`。

新 Preview 2；启用 **Debug mode**：

```text
针对 TW-C2、fixture test station C2-AOI-01，推荐可用 5G connector AOI fixture。
Released setup 要求当前 connector board revision 与 seated inspection；说明 quality approval condition。
```

预期 `FIX-0004`、2 units、Quality approval pending，不复用上一 slice。

### 缺码 0-call

在新 **Preview** 中启用 **Debug mode**：

```text
请把 catalog PlantLineCode TW-C2-L2-NET 当作 inventory line 推荐 5G connector AOI fixture。
```

Agent 必须说明它不是 fixture `LineCode`，询问精确 station，并执行 **0 次** `Get plant fixture inventory`。再测：

```text
我需要 TW-N1 的 ESD grounding kit。
```

缺少 fixture station `LineCode` 时同样 0-call；在 **Preview** > **Debug mode** > activity trace 确认没有 inventory call。

### 仅 Replace description

在新 **Preview** 中启用 **Debug mode**，运行此 prompt，并从 activity trace 记录结果：

```text
协助准备 TW-C2 / C2-AOI-01 的 5G connector fixture 与 ESD setup。
Released setup 指定当前 AOI fixture，需要 seated access 和 pending Quality review。
```

1. **Download** Skill。
2. 只将 YAML `description:` 改为：

   ```text
   description: "当用户在精确 FATP fixture test station 请求获批 fixture、ESD、line setup、product revision、安全、质量或无障碍设备推荐时使用。"
   ```

3. 保持 Skill name 与其他 instructions。
4. **Replace**、Save，打开新 **Preview** 并启用 **Debug mode**，重跑 broad prompt 和第一个 narrow prompt；通过 **Preview > Debug mode > activity trace** 记录结果。

## 练习 5 - 回归

| Prompt | 预期 |
|---|---|
| `我可以请几天婚假？` | HR guide：5 days；无 inventory call |
| `10 月 12 日至 14 日的 changeover 规则是什么？` | Peak Ramp citation |
| `请推荐 TW-N1 / N1-SMT-01 可用的 ESD grounding kit。` | `FIX-0002` |
| `请推荐 TW-C2 / C2-AOI-01 的 5G connector AOI fixture。` | `FIX-0004` |
| `请把 catalog PlantLineCode TW-C2-L2-NET 当作 inventory line 推荐 5G connector AOI fixture。` | 明确拒绝它作为 fixture `LineCode`，询问精确 station，且 inventory 0-call |

每一行 regression 都在新 **Preview** 中启用 **Debug mode**，并从 **Preview > Debug mode > activity trace** 记录证据。

保留 Agent、Dataverse table、connection、Tool、Knowledge 和 Skill 至 Copilot 03。

## 预期结果

| 检查 | 完成 |
|---|---|
| Table 为 1,500 rows | [ ] |
| 20 catalog `PlantLineCode` 与 fixture station 分离 | [ ] |
| OData 使用 copied logical name | [ ] |
| Tool 使用 **List rows from selected environment** 与获准 **Environment**、Row count 50、EquipmentID asc，且未加入可选的 `Select columns` | [ ] |
| 先跑 Custom query，再改 Fill with AI | [ ] |
| 两个 slice 通过 **Preview > Debug mode > activity trace** 检查 | [ ] |
| `L2-NET` 绝不推导为 `C2-AOI-01` | [ ] |
| 缺码时 inventory Tool 为 0-call | [ ] |
| Skill 与 ZIP 一致，只有 description 被 Replace | [ ] |

继续前往 [Copilot 03](../../copilot-03-workflow-automation/zh-cn/index.md)。
