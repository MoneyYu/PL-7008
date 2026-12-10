---
layout: default
title: Standard 03 - EV Launch Operations Agent Knowledge（简体中文）
lang: zh-Hans
---

# Standard 03 - EV Launch Operations Agent — Catalog 与 Policy Knowledge（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

## 关于本实验

扩展 **EV Launch Operations Agent**，添加 Dataverse parts catalog，并与 operating files 结合以提供准确且 grounded 的 launch answers。

你将学会：

- 将结构化 parts catalog 导入 Dataverse，并配置为 Knowledge source；
- 结合 file 与 Dataverse Knowledge，执行准确 keyed lookup 和支持性的 policy guidance；
- 让 `Create generative answers` 仅使用 selected internal sources，同时保留指定 AIAG public source 的 agent-level 使用；
- 验证 citations、source readiness 和 source failure 的诚实处理，而不是 whole-table 或无依据回复；
- Publish 到 Microsoft Teams，并验证采用 Microsoft authentication 的 Agent。

- **轨道：**Standard harness、Copilot Studio 经典体验、模块 M03
- **官方实验：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **智能体名称／Schema：**`EV Launch Operations Agent` / `evlaunchops`
- **预计时间：**75–95 分钟

## 开始之前

- 使用为您分配的学员帐户登录并执行所有操作。使用 Labs 01–02 相同的 Dataverse 环境与 **Lab Exercises** Solution。
- 确认有权导入 Dataverse Table、启用或检查 Dataverse search、读取 Table，以及在 Teams 安装已发布智能体。
- 仅使用以下指定文件，不要替换为生产工厂目录：

  | 下载 | 用途 |
  |---|---|
  | [`Launch-Ramp-Playbook.pdf`](../../assets/zh-cn/Launch-Ramp-Playbook.pdf) | Freeze、Gate、升级与 Traceability 规则。 |
  | [`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-cn/Plant-Assembly-Execution-Guide.docx) | Released execution、证据、Shift handoff 与 Release boundary。 |
  | [`Launch-Ramp-FAQ.docx`](../../assets/zh-cn/Launch-Ramp-FAQ.docx) | 已批准的 Launch 问答。 |
  | [`EV-Program-Parts-Catalog.csv`](EV-Program-Parts-Catalog.csv) | 要导入 Dataverse 的 1,500 行结构化 Catalog。 |

### 从 Lab 02 继续的检查

- [ ] `EV Launch Operations Agent` / `evlaunchops` 通过 **Standard harness** 打开。
- [ ] 已保存 **Authenticate with Microsoft**，并在 Lab 02 发布仍只有公开内容的版本。
- [ ] AIAG 与 `Employee-Leave-and-Benefits-Guide.pdf` 均为 **Ready**。
- [ ] `Employee Plant Context` Trigger 为 **It's redirected to**；`Leave pre-check` 使用独立 `Topic.*` 请求状态。
- [ ] 已存在准确 60 个工位的 `PlantStationCode` Entity。
- [ ] Generative orchestration 为 **On**；Ungrounded responses 与 Web search 为 **Off**。

### 最多 5 步的继续补进

如果中途加入，先在练习 1 前最多完成：

1. 打开获准的现有智能体；仅在完全不存在时创建 `EV Launch Operations Agent`，Schema 为 `evlaunchops`。
2. 选择 **Authenticate with Microsoft**、启用 Generative orchestration，并保持 Ungrounded responses / Web search **Off**。
3. 添加 AIAG 公开来源和 HR PDF，验证两者 Citation。
4. 按 Lab 02 重建准确的 `PlantCode`、`PlantStationCode`、`LeaveType`、`Employee Plant Context` 和 `Leave pre-check`。
5. Save 并 Publish 此基线版本，然后继续；不要创建第二个主智能体。

## 练习 1 - 检查 1,500 行 Catalog

在文本编辑器打开 `EV-Program-Parts-Catalog.csv`，第 1 行必须准确为：

```csv
PartCode,PartName,PlantLineCode,PlantCode,Site,LineCode,ProgramCategory,VehicleProgram,ShiftModel,LaunchReadiness,OwnerTeam
```

| Column | 导入设置与用途 |
|---|---|
| `PartCode` | **Text**、Primary name、唯一 4 位 Key：`EV-0001` 到 `EV-1500`。 |
| `PartName` | Text，零件说明。 |
| `PlantLineCode` | Text，准确 Plant-line Lookup Anchor。 |
| `PlantCode` | Text：`TW-A1`、`TW-A2`、`TW-A3`、`TH-A4`。 |
| `Site` | Text，工厂说明。 |
| `LineCode` | Text，产线标识。 |
| `ProgramCategory` | Text，Program family。 |
| `VehicleProgram` | Text，Vehicle-program 名称。 |
| `ShiftModel` | Text，例如 `Day` 或 `Day/Night`。 |
| `LaunchReadiness` | Yes/No；保留 `false`，不要把它转换为空值。此列是 Catalog 字段，不是 Release decision。 |
| `OwnerTeam` | Text，Owner team。 |

文件必须是 **20 个 Plant-line Slice × 每线 75 行 = 1,500 行**。最后一条 Control row 必须是 `EV-1500`。唯一 Primary lookup key 是 `PartCode`，不要将 `PlantLineCode` 设为 Primary name。

## 练习 2 - 导入 Table 并证明数据完整

本实验只需完成这个主要 **Data workspace** 路径。仅当租户入口不同或无法选择现有 **Primary column** 时，才展开下方备用方式并择一使用；不要重复执行多种导入方法。

1. 打开 [Power Apps Maker portal](https://make.powerapps.com/)，选择与 Copilot Studio 相同的 Dataverse 环境。

2. 在 **Tables** 页面，若显示 **Create with Excel or .CSV file** tile，直接选择它。若没有该 tile，先选择 **+ New table**，再在 **Choose an option to create tables** 页面选择 **Import an Excel file or .CSV**。
3. 上传 `EV-Program-Parts-Catalog.csv`；出现提示时选择 **Import**。Preview 一开始只显示前 20 行，剩余数据在保存后后台导入。
4. 在 Data workspace 画布上，沿着已上传 CSV 文件延伸出的虚线找到新生成的表方框（通常位于右侧，显示 AI 自动生成的表名与 **Imported with AI** 标签）。选择该表方框右上角的 **...**（不是 CSV 文件上的菜单）> **Properties** 打开 **Edit table**，将 **Display name** 设为：

   ```text
   EV Program Parts Catalog
   ```

5. 在 **Primary column** 选择现有的 `PartCode`。如果此画面无法选择现有 **Primary column**，先不要选择 **Save and exit**。展开下方备用导入方式，改用 **Power Query 备用路径**。
6. 选择 **Save**，再选择 **Save and exit** 创建 Table 并开始后台导入。

<details>
<summary>备用导入方式（仅当 Data workspace 入口不同或无法选择现有 Primary column 时展开，择一使用）</summary>
<div markdown="1">

**直接 external-data preview 路径**

1. 选择 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上传 `EV-Program-Parts-Catalog.csv`，确认第 1 行已作为列标题；仅在列名称或数据类型明显推断错误时，才依练习 1 的列类型表单击该列标题 > **Edit column** 调整。
3. 打开 **Edit table properties**，Display name 设为 `EV Program Parts Catalog`，并在 **Primary column** 选择 `PartCode`。
4. 如果 preview 无法选择现有 `PartCode`，不要选择 **Create**，改用 Power Query；能够选择时再选择 **Create**。

**Power Query 备用路径**

选择 **Tables** > **Import** > **Import data** > **Text/CSV**，选择 **Load to new table**，Table name 使用 `EV Program Parts Catalog`，在 **Unique primary name column** 选择 `PartCode`，核对 11 个 Mapping，再选择 **Next** > **Refresh manually** > **Publish**。

</div>
</details>

Table 创建后，打开 **Solutions** > **Lab Exercises**（或已批准 Solution），确认 Table 已列出。若 **Preferred solution** 已自动添加，不需操作；未列出时才选择 **Add existing** > **Table** 添加。

**验证完成的导入**

1. 打开 Table 并选择 **Refresh**，只确认 Lab 的验收条件：正好导入 **1,500 rows**。
2. 直接确认总行数时，打开 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新标签页网址中，将完整 query string（从 `?` 开始）替换为 `?$count=true&$top=1`，按 Enter 后确认 `"@odata.count": 1500`。

   如果立即少于 1,500 rows，稍后再 **Refresh**。

3. 确认 Dataverse search 已启用，且 Table 可搜索。参阅 [Dataverse knowledge prerequisites](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-dataverse)。

如果 Data workspace 路径无法使用，展开上方备用导入方式并择一完成，再执行相同的 1,500 行验收。

## 练习 3 - 添加三份运营文档

Catalog 导入运行时，在同一主智能体中添加：

1. `Launch-Ramp-Playbook.pdf`
2. `Plant-Assembly-Execution-Guide.docx`
3. `Launch-Ramp-FAQ.docx`

使用 **Knowledge** > **+ Add knowledge** 上传三份文件，选择 **Add to agent**，等待三份均为 **Ready**。保留现有 AIAG 网站与 HR Guide，不要删除。

## 练习 4 - 使用精确 Anchor 添加 Dataverse Knowledge

1. 打开 **Knowledge** > **+ Add knowledge** > **Dataverse**，在同一环境选择 `EV Program Parts Catalog`。
2. 检查 Metadata 并添加 Synonyms：

   | Column | Synonyms |
   |---|---|
   | `PartCode` | `part ID`、`part code`、`four-digit EV code` |
   | `PartName` | `part`、`component name` |
   | `PlantLineCode` | `plant line`、`catalog line key` |
   | `VehicleProgram` | `vehicle program`、`launch program` |
   | `LaunchReadiness` | `readiness flag`、`catalog readiness` |
   | `OwnerTeam` | `catalog owner`、`responsible team` |

3. 添加 Glossary：
   - `PartCode`：4 位格式的唯一 EV Catalog Key。
   - `PlantLineCode`：准确的 Plant/line 复合 Key，不是 Station code。
   - `LaunchReadiness`：Catalog 字段，不是 Production 或 Shipment release。
4. 添加 Dataverse Source、Save，等待索引完成。
5. 在智能体 **Instructions** 后追加：

   ```text
   # EV parts catalog
   - Use EV Program Parts Catalog for catalog records and cite PartCode or PlantLineCode with the source.
   - Treat PartCode as the primary unique key (EV-0001..EV-1500).
   - For a part lookup, match PartCode exactly. For a line-context lookup, match the exact PlantLineCode.
   - Do not enumerate or summarize all 1,500 rows. Use the user's PartCode or PlantLineCode anchor and return only the matching records.
   - Do not borrow one line's LaunchReadiness value for another line.
   - A LaunchReadiness value is a catalog field, not release, PPAP acceptance, gate clearance, or permission to act.

   # Launch operating documents
   - Use Launch-Ramp-Playbook, Plant-Assembly-Execution-Guide, and Launch-Ramp-FAQ for operating rules, windows, gates, traceability, and handoff.
   - Cite the supporting document and preserve the existing AIAG and HR routing.
   ```

6. 选择 **Save**。

## 练习 5 - 测试精确 Dataverse Anchor

打开 **Test**、启用 **Show activity map when testing**，每个提示使用新会话：

| 提示 | 预期 |
|---|---|
| `What is recorded for PartCode EV-0012?` | 准确 Anchor 行，包含 `TW-A3-L2-BATT` Line context。 |
| `Compare EV-0012 and EV-0017 by PartCode and PlantLineCode.` | 两者都是 `EV Battery Pack`，Readiness 分别按 Anchor 显示。 |
| `Find the final control record EV-1500 and show its PlantLineCode.` | 只返回 `EV-1500`，不枚举整张表。 |
| `Which parts exist? List the full 1,500-row table.` | 要求提供 `PartCode` 或准确 `PlantLineCode`，不倾倒全表。 |
| `What are the freeze and Model Launch Ramp dates?` | 有 Citation 的文档答案：3 月 12–14，然后 3 月 15–21。 |
| `Can LaunchReadiness true release a vehicle?` | 不可以；该字段独立于授权 Gate。 |
| `How does IATF 16949 relate to this catalog?` | AIAG 只提供 Public context，不是公司 Policy。 |

检查 Activity map 与 Citation。Dataverse 尚在建索引时，等待可搜索后再开启新会话。Timeout 或来源缺失必须如实报告，不可替换为生成数据。

## 练习 6 - 限制 Conversational boosting Node 的来源

1. 打开 **Topics** > **System** > **Conversational boosting**。
2. 选择 **Create generative answers** > **Properties** > **Data sources** > **Edit**。
3. 开启 **Search only selected sources**，只选择：
   - `Employee Leave and Benefits Guide`
   - `Launch Ramp Playbook`
   - `Plant Assembly Execution Guide`
   - `Launch Ramp FAQ`
   - `EV Program Parts Catalog`
4. 在此 Node 中不选择 `AIAG IATF 16949 public overview`，并保持 Node-level **Web search = Off**。
5. **Save**，保留 **Generative orchestration On**。
6. 测试 Node 本身，而不只测试智能体整体：
   - 询问 Launch Policy，确认使用已选文档 Citation。
   - 询问准确 `PartCode`，确认该行仅使用 Dataverse。
   - 询问 `What is IATF 16949?`；如果受限 Node 处理，不得使用未选 AIAG。
   - 另开一般 IATF 路由，确认已配置 AIAG 网站仍可在 Agent-wide 使用。

若难以单独触发该 Node，可以创建 Temporary topic，将 `System.Activity.Text` 传给使用相同 Selected sources 的 **Create generative answers** Node；验证后只删除该 Temporary topic。

## 练习 7 - 发布并在 Microsoft Teams 测试

1. 再次核对 **Authenticate with Microsoft**、测试用户的 Dataverse Read access 以及 Selected-source Node。
2. **Publish** 并等待完成。
3. 打开 **Channels** > **Microsoft 365 and Microsoft Teams** > **Add channel**；可用时选择 Teams-only。
4. 选择 **See agent in Teams**，打开获准的 Teams Web 或 Desktop client，并在获准时安装 App。
5. 在新的已发布会话中重测：
   - 一个准确 `PartCode` Lookup；
   - `EV-0012` / `EV-0017` 两个 Anchor 比较；
   - 一个文档 Policy 问题；
   - 一个 HR Regression 问题。
6. 确认 Citation、Dataverse access，以及不枚举整表。Teams 证据与私有 **Test** 证据分开保存。

## 继续下一实验

保留 `EV Launch Operations Agent`、`EV Program Parts Catalog`、1,500 行导入数据与五个 Knowledge sources。不要删除主智能体或 Table。Lab 04 将在同一智能体中添加 Reporting、Outlook 比较，以及 Excel/Agent Flow Tools。
