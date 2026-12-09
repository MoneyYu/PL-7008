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
- 将结构化 inventory 导入 Dataverse，并使用复制的 column logical names 配置只读 **Microsoft Dataverse > List rows** Tool `Get plant fixture inventory`；从 table picker 选择 table；若 UI 需要手动输入，则粘贴复制的 table set name；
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

请使用租户实际显示的入口；Data workspace 与直接上传 preview 的最后按钮不同。

**Data workspace 路径**

1. 在 **Tables** 页面，若显示 **Create with Excel or .CSV file** tile，直接选择它。若没有该 tile，先选择 **+ New table**，再在 **Choose an option to create tables** 页面选择 **Import an Excel file or .CSV**。
2. 上传 `Plant-Fixture-Inventory.csv`；出现提示时选择 **Import**。Preview 一开始只显示前 20 行，剩余数据在 Table 保存后后台导入。
3. 如果底部数据网格未打开，选择 command bar 或 Table card 的 **...** 菜单中的 **View data**。确认 CSV 第 1 行已作为列标题。
4. 对每一列单击列标题或标题箭头 > **Edit column**，同时核对 Display name 与 Data type；AI-assisted import 可能推断错其中任一项。

   | 字段 | Data type |
   |---|---|
   | `EquipmentID`、`EquipmentName`、`EquipmentType`、`PlantCode`、`LineCode`、`Location` | Single line of text |
   | `UnitsAvailable` | Whole number / 不使用小数 |
   | `QualityApprovalRequired`、`SafetyApprovalRequired` | Yes/No |
   | `AccessibilityNotes`、`SafetyNotes` | Multiple lines of text |

5. 选择 Table card 的 **...** > **Properties**（或 Table designer toolbar 的 **Properties**），在 **Edit table** 将 Display name 设为：

   ```text
   Plant Fixture Inventory
   ```

6. 在 **Primary column** 选择现有的 `EquipmentID`。不得使用隐藏的 Dataverse GUID，也不得使用重复的 `LineCode`。如果此画面无法选择现有 `EquipmentID`，不要选择 **Save and exit**，改用下方 Power Query 路径。
7. 选择 **Save**，再选择 **Save and exit** 创建 Table 并开始后台导入。

**直接 external-data preview 路径**

1. 选择 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上传 `Plant-Fixture-Inventory.csv`，确认第 1 行作为列标题，并逐列对照上表；单击列标题 > **Edit column** 修正。
3. 打开 **Edit table properties**，将 Display name 设为 `Plant Fixture Inventory`，并在 **Primary column** 选择 `EquipmentID`。
4. 如果 preview 无法选择现有 `EquipmentID` 作为 **Primary column**，不要选择 **Create**，改用 Power Query；能够选择时再选择 **Create**。

**Power Query 备用路径**

1. 选择 **Tables** > **Import** > **Import data** > **Text/CSV**。
2. 上传 `Plant-Fixture-Inventory.csv`，核对标题与字段类型，并选择 **Load to new table**。
3. Table name 使用 `Plant Fixture Inventory`，在 **Unique primary name column** 选择 `EquipmentID`；核对 Mapping 后选择 **Next** > **Refresh manually** > **Publish**。

Table 创建后，打开 **Solutions** > **Lab Exercises**（或已批准的 Solution），确认 Table 已列出。若 **Preferred solution** 已自动添加，不需操作；未列出时才选择 **Add existing** > **Table** 添加。后台导入期间可先做练习 2。

### 任务 1.3 - 验证已导入 1,500 行

1. 打开 `Plant Fixture Inventory` 并选择 **Refresh**，等待后台导入完成。
2. 确认 Table 有 **1,500 rows**。
3. 直接确认总行数时，打开 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新标签页的网址中，将完整 query string（从 `?` 开始）替换为 `?$count=true&$top=1`，按 Enter 后确认 `"@odata.count": 1500`。

如果 Table 创建后立即少于 1,500 rows，稍后再 **Refresh**，等待后台导入完成。

### 任务 1.4 - 记录 Logical Name

1. 打开 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Plant Fixture Inventory`。
2. 复制 Table 的 **set name**：在 Table hub 的 **Table properties** card 选择 **Tools** > **Copy set name**。从 Solution 列表操作时，也可在 Table 行选择 **...** > **Advanced** > **Tools** > **Copy set name**。
3. 在 **Schema** card 选择 **Columns**。对每个导入的 business column 选择该行的 **...** > **Advanced** > **Tools** > **Copy logical name**，记录完整小写值；也可用 **Name** 列目视核对。
4. 不要假设只会改变 `fab_` prefix。AI-assisted import 也可能改变列名后缀，因此下表每一项都要以完整复制值替换，不可只换 prefix。

| Display name | Logical name | OData/JSON |
|---|---|---|
| `EquipmentID` | `<prefix>_equipmentid` | 小写 logical name |
| `EquipmentName` | `<prefix>_equipmentname` | 小写 logical name |
| `EquipmentType` | `<prefix>_equipmenttype` | 小写 logical name |
| `PlantCode` | `<prefix>_plantcode` | 小写 logical name |
| `LineCode` | `<prefix>_linecode` | 小写 logical name |
| `Location` | `<prefix>_location` | 小写 logical name |
| `UnitsAvailable` | `<prefix>_unitsavailable` | 小写 logical name |
| `QualityApprovalRequired` | `<prefix>_qualityapprovalrequired` | 小写 logical name |
| `SafetyApprovalRequired` | `<prefix>_safetyapprovalrequired` | 小写 logical name |
| `AccessibilityNotes` | `<prefix>_accessibilitynotes` | 小写 logical name |
| `SafetyNotes` | `<prefix>_safetynotes` | 小写 logical name |

之后在 **Filter rows**、**Select columns**、**Sort By** 使用完整 copied values，不可缩成 `linecode` 等裸名称。

## 练习 2 - 添加 Knowledge 与累积 Instructions

在原 `FATP Operations Assistant` 中：

1. 打开 **Build** > **Knowledge**，上传：
   - `Fixture-and-ESD-Policy.pdf`
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
2. 每次上传都选择 **Add to agent**。
3. 在 **Knowledge** 列表逐一选择上传的文件 chip，打开 **Edit knowledge source**，确认 Name 与 Description，然后选择 **Save**。
4. 等待每个 source 都显示 **Ready**。
5. 确认 HR PDF 与 ILO source 仍在。
6. 在 **Build** > **Knowledge** > **Public websites** 保持 **Search all websites** 关闭。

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

### 任务 3.1 - 配置 Microsoft Dataverse List rows

1. **Build** > **Tools** > **Add a tool** > **Connectors**。
2. 选择 **Microsoft Dataverse** > **List rows**。
3. 选择已批准 Dataverse connection。
4. Tool name：

   ```text
   Get plant fixture inventory
   ```

5. **Table name** 选择 `Plant Fixture Inventory`；UI 要求 set name 时粘贴已复制值。
6. 设置：

| 字段 | 值 |
|---|---|
| Row count | `50` |
| Select columns | 所有 business columns 的 copied logical names |
| Sort By | `<prefix>_equipmentid asc` |
| Permissions | **Always allow** |
| When this tool may be used | Agent may use this tool at any time |
| After running | Write the response with generative AI |

若 prefix 是 `fab_`，**Select columns**：

```text
fab_equipmentid,fab_equipmentname,fab_equipmenttype,fab_plantcode,fab_linecode,fab_location,fab_unitsavailable,fab_qualityapprovalrequired,fab_safetyapprovalrequired,fab_accessibilitynotes,fab_safetynotes
```

使用实际复制值。`50` 大于最大 25-row slice，避免截断。

### 任务 3.2 - Stage A：固定 Custom query

将 **Filter rows** 先设为 **Custom value**：

```odata
<prefix>_plantcode eq 'TW-N1' and <prefix>_linecode eq 'N1-SMT-01'
```

例如：

```odata
fab_plantcode eq 'TW-N1' and fab_linecode eq 'N1-SMT-01'
```

Tool description：

```text
Read the approved Plant Fixture Inventory Dataverse table. The current custom
filter proves the exact TW-N1 / N1-SMT-01 slice. Match PlantCode and fixture
test station LineCode using copied logical names and return selected columns
in EquipmentID order. This read does not reserve equipment.
```

保存并打开新 **Preview**，启用 **Debug mode**：

```text
Show the available ESD grounding kit for the fixed TW-N1 / N1-SMT-01 inventory slice.
```

在 **Preview** > **Debug mode** > activity trace 确认：连接成功、OData 精确、可见 25 rows，唯一正库存 match 为 `FIX-0002`、5 units、Safety approval pending。

### 任务 3.3 - Stage B：改为 Fill with AI

只将 **Filter rows** 改为 **Fill with AI**，field description：

```text
Build one Dataverse OData $filter using copied PlantCode and LineCode logical
names. Require an exact PlantCode and exact 60-station fixture test station
LineCode. Example: <prefix>_plantcode eq 'TW-C2' and
<prefix>_linecode eq 'C2-AOI-01'. Never derive fixture LineCode from catalog
PlantLineCode or L2-NET. If either identifier is missing, ask and make no call.
```

其他设置保持不变。Tool description：

```text
Read one exact PlantCode plus fixture test station LineCode slice from Plant
Fixture Inventory. Reject missing identifiers. Never translate catalog
TW-C2-L2-NET or L2-NET into C2-AOI-01. Use copied logical names, selected
columns, 50-row limit, and EquipmentID ascending sort. This tool is read-only.
```

若使用只读 wrapper Workflow，connector 前必须验证 60 个允许 pair；发布 wrapper 后，**停用或删除原直接 `List rows` Tool**，确保只有一个 Tool 路径。

## 练习 4 - 添加完全相同的 Skill

1. **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上传 `fixture-recommendation-skill.zip`。
3. 确认 `fixture-recommendation`。

ZIP 内的 `SKILL.md` 精确内容：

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
| Tool 使用 `List rows`、Row count 50、Select columns、EquipmentID asc | [ ] |
| 先跑 Custom query，再改 Fill with AI | [ ] |
| 两个 slice 通过 **Preview > Debug mode > activity trace** 检查 | [ ] |
| `L2-NET` 绝不推导为 `C2-AOI-01` | [ ] |
| 缺码时 inventory Tool 为 0-call | [ ] |
| Skill 与 ZIP 一致，只有 description 被 Replace | [ ] |

继续前往 [Copilot 03](../../copilot-03-workflow-automation/zh-cn/index.md)。
