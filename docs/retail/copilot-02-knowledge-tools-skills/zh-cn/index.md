---
layout: default
title: Copilot 02 - 添加 Retail Inventory、Knowledge 与 Skill（简体中文）
lang: zh-Hans
---

# Copilot 02 - 添加 Retail Inventory、Knowledge 与 Skill（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

继续使用 Copilot 01 的 **Retail Operations Assistant**，结合受控 Store Equipment Knowledge、只读 Dataverse Tool 和封装的 `store-equipment-recommendation` Skill。

你将学会：

- 添加并验证 Store Equipment policy 与 operating Knowledge，再用 Instructions 限定 StoreCode 边界；信息缺失或不一致时要求澄清，而不是猜测；
- 将结构化 inventory 导入 Dataverse，只复制 **Filter rows** 与 **Sort By** 实际需要的 column logical names，以 Microsoft Dataverse connector action **List rows from selected environment** 配置只读 Tool `Get store equipment inventory`；从 table picker 选择 table；若 UI 需要手动输入，则粘贴复制的 table set name；
- 先验证固定 OData `Custom value` filter，再改为 `Fill with AI` 处理动态 exact-store query；
- 上传封装 Skill，配置缺失/无效 StoreCode guardrails，再通过 **Preview > Debug mode > activity trace** 验证行为；本实验明确验证缺少 StoreCode 时不调用 Tool；
- 测试 narrow 和 broad prompts；仅当 broad prompt 未触发 Skill 时，才只 **Replace** 其 activation `description:` 并重跑测试。

- **轨道：**Microsoft Copilot harness、New experience
- **官方实验：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **预计时间：**100-120 分钟

---

## 开始前准备

| Done | 需求 |
|---|---|
| [ ] | Copilot 01 的 **Retail Operations Assistant** |
| [ ] | 同一 environment / solution 中创建 Dataverse table 的权限 |
| [ ] | **Microsoft Dataverse** connector 权限 |
| [ ] | [`Store-Equipment-Inventory.csv`](Store-Equipment-Inventory.csv) |
| [ ] | [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf) |
| [ ] | [`store-equipment-recommendation-skill.zip`](store-equipment-recommendation-skill.zip) |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-cn/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-cn/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-cn/Mega-Sale-FAQ.docx) |

---

## Catch-up

最多 5 步：

1. 在 Microsoft Copilot harness 创建 **Retail Operations Assistant**，设置 **Authenticate with Microsoft**。
2. 添加 Lab 01 的 role、source boundary、HR 与 conversation instructions。
3. 上传 `Employee-Leave-and-Benefits-Guide.pdf`。
4. 打开 **Build** > **Knowledge** > **Public websites**，先关闭 **Search all websites**，再输入 `https://www.gov.uk/holiday-entitlement-rights`，依次选择 **Add**、填写 **Name** / **Description**，最后选择 **Add to agent**。
5. 用新 Preview 测一题 HR，继续使用同一个 Agent。

---

## 练习 1 - 创建 1,500-row Dataverse table

### Task 1.1 - 打开 solution

1. 打开 [Power Apps](https://make.powerapps.com/)。
2. 确认与 Agent 相同的 environment。
3. 打开 **Solutions** > **Lab Exercises**。
4. 确认获准的 Solution 可用。不要假设 Solution publisher prefix 就是 Table prefix；Task 1.4 会记录 Power Apps 实际生成的名称。

### Task 1.2 - 从 CSV 建表

本实验只需完成这个主要 **Data workspace** 路径。仅当租户入口不同或无法选择现有 **Primary column** 时，才展开下方备用方式并择一使用；不要重复执行多种导入方法。

1. 在 **Tables** 页面，若显示 **Create with Excel or .CSV file** tile，直接选择它。若没有该 tile，先选择 **+ New table**，再在 **Choose an option to create tables** 页面选择 **Import an Excel file or .CSV**。
2. 上传 `Store-Equipment-Inventory.csv`；出现提示时选择 **Import**。Preview 一开始只显示前 20 行，保存后才开始导入全部数据。
3. 在 Data workspace 画布上，沿着已上传 CSV 文件延伸出的虚线找到新生成的表方框（通常位于右侧，显示 AI 自动生成的表名，例如 `Equipment`，以及 **Imported with AI** 标签）。选择该表方框右上角的 **...**（不是 CSV 文件上的菜单）> **Properties** 打开 **Edit table**，将 **Display name** 设为：

   ```text
   Store Equipment Inventory
   ```

4. 在 **Primary column** 选择现有的 `EquipmentID`，不得使用隐藏的 Dataverse GUID。如果此画面无法选择现有 **Primary column**，先不要选择 **Save and exit**。展开下方备用导入方式，改用 **Power Query 备用路径**。
5. 选择 **Save**，再选择 **Save and exit** 创建 Table 并开始后台导入。

<details>
<summary>备用导入方式（仅当 Data workspace 入口不同或无法选择现有 Primary column 时展开，择一使用）</summary>
<div markdown="1">

**直接 external-data preview 路径**

1. 选择 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上传 `Store-Equipment-Inventory.csv`，确认第 1 行已作为列标题；仅在列名称或数据类型明显推断错误时，才单击该列标题 > **Edit column** 调整。
3. 打开 **Edit table properties**，将 Display name 设为 `Store Equipment Inventory`，并在 **Primary column** 选择 `EquipmentID`。
4. 如果 preview 无法选择现有 `EquipmentID`，不要选择 **Create**，改用 Power Query；能够选择时再选择 **Create**。

**Power Query 备用路径**

1. 选择 **Tables** > **Import** > **Import data** > **Text/CSV**。
2. 上传 `Store-Equipment-Inventory.csv`，核对标题与 Mapping，并选择 **Load to new table**。
3. Table name 使用 `Store Equipment Inventory`，在 **Unique primary name column** 选择 `EquipmentID`，再选择 **Next** > **Refresh manually** > **Publish**。

若需在 Direct preview 或 Power Query 调整列类型，将 `UnitsAvailable` 设为 **Whole number**（不使用小数）、`ManagerApprovalRequired` 设为 **Yes/No**、`AccessibilityNotes` 设为 **Multiple lines of text**，其余列设为 **Single line of text**。

</div>
</details>

Table 创建后，打开 **Solutions** > **Lab Exercises**（或已批准 Solution），确认 Table 已列出。若 **Preferred solution** 已自动添加，不需操作；未列出时才选择 **Add existing** > **Table** 添加。

### Task 1.3 - 验证已导入 1,500 行

1. 打开 `Store Equipment Inventory`，选择 **Refresh** 并等待后台导入完成。
2. 确认 Table 有 **1,500 rows**。

如果 Table 创建后立即少于 1,500 rows，稍后再 **Refresh**。

### Task 1.4 - Copy Logical Names

1. 打开 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Store Equipment Inventory`。
2. 在 **Schema** card 选择 **Columns**，再选择上方的 **Custom columns** filter。这样会隐藏 system columns，只保留导入的 business columns。
3. Power Apps 一次只能复制一个列名称；`Ctrl+A` 无法批量复制此 grid，过长的 **Name** 也可能在画面上缩短成 `...`。本实验只需复制以下两个 Logical Names：

   - 以 **Display name** 找到目标行。
   - 选择该 Display name 右侧行的 **...** 菜单。
   - 选择 **Advanced** > **Tools** > **Copy logical name**。
   - 把完整小写值立即粘贴到记事本等暂存区，并标注对应 Display name。
   - 对另一个目标行重复此操作。

   | Display name | 复制的 Logical Name 用途 |
   |---|---|
   | `EquipmentID` | **Sort By** |
   | `Location` | **Filter rows** |

4. 练习 3 中每个中括号 placeholder 都要替换成整段 copied value；不可缩写成 display name，也不可只替换 prefix。AI-assisted import 可能同时改变名称主体或后缀，例如 `EquipmentID` 可能变成 `cr644_equipmentid1`、`Location` 可能变成 `cr644_locationdescription`。
5. 本实验不需复制其余 business columns；Tool 会省略可选的 **Select columns** input。只有当 **Table name** picker 不能直接选择、必须手填 Table string 时，才从 Table hub 的 **Table properties** card > **Tools** > **Copy set name** 复制 Table 的 **set name**（Solution Table 行的替代路径：**...** > **Advanced** > **Tools** > **Copy set name**）。

---

## 练习 2 - 添加 knowledge 与 instructions

Dataverse import 时，在同一 Agent 的 **Build** > **Knowledge** 中逐一上传。**Name** 保持文件名，并贴上对应的 **Description**：

1. 上传 [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf)。

   **Description**

   ```text
   Approved display and staffed-checkout equipment classes, accessibility standards, and ManagerApprovalRequired policy for stores S101-S150; does not contain live stock counts.
   ```

2. 上传 [`Mega-Sale-Playbook.pdf`](../../assets/zh-cn/Mega-Sale-Playbook.pdf)。

   **Description**

   ```text
   Tailwind Traders Mega Sale operating playbook covering pricing rules, promotion exclusions, delivery terms, evidence sources, and escalation owners across stores S101-S150 and Head Office.
   ```

3. 上传 [`Store-Execution-Guide.docx`](../../assets/zh-cn/Store-Execution-Guide.docx)。

   **Description**

   ```text
   Mega Sale Week store execution guide covering stock preparation, display and price-label deadlines, store operating checkpoints, and floor escalation procedures.
   ```

4. 上传 [`Mega-Sale-FAQ.docx`](../../assets/zh-cn/Mega-Sale-FAQ.docx)。

   **Description**

   ```text
   Approved Mega Sale FAQ for store staff and customers covering display deadlines, staff discount rules, e-coupon troubleshooting, and escalation contacts.
   ```

5. 每份 Description 贴上后，选择 **Add to agent**，等待四份均显示 **Ready**。保留 HR guide 与 GOV.UK source。

只追加以下 instructions：

```text
# Equipment Advisory
- The equipment policy defines approved model classes and ManagerApprovalRequired rules across 20 equipment types.
- For equipment recommendations, use /store-equipment-recommendation and /Get store equipment inventory after StoreCode is known; never infer availability.
- Match the StoreCode to one exact Dataverse location slice and retain only UnitsAvailable > 0.
- Cite the policy and EquipmentID for a recommendation.
- State manager approval as pending until it is actually granted.
- If no compatible positive-stock row exists, say so; do not substitute another store's row.
- Do not reserve, order, transfer, or promise equipment.

# Identifiers
- StoreCode is exactly one of S101-S150 and matches the Location logical name 1:1.
- Accepted StoreCode pattern: ^S(10[1-9]|1[1-4][0-9]|150)$.
- If StoreCode is absent or invalid, ask for it and do not call the inventory tool.
```

---

## 练习 3 - 建立 OData inventory tool

1. 打开 **Build** > **Tools** > **Add a tool**。
2. 在 **Run a single action** 区段选择 **List rows from selected environment**。
3. 在 **Add a tool** 详细窗格确认类型是 **Connector action**，再选择 **Add**。
4. 选择同一 environment 的 connection。
5. Tool name：

   ```text
   Get store equipment inventory
   ```

6. 配置：

| Field | Mode | Value |
|---|---|---|
| `Environment` | Custom / picker | 选择包含 **Store Equipment Inventory** 的同一个获准 Environment |
| `Table name` | Custom / picker | Store Equipment Inventory；typed input 使用 copied set name |
| `Row count` | Custom | `50` |
| `Select columns` | 省略可选 input | 不要加入。若已存在，先移除；不要保持为 **Dynamically fill with AI**。若 UI 强制保留该行，改用 **Custom value** 并留空，同时确认实际 request 没有 `$select`。 |
| `Sort By` | Custom | `[复制的 EQUIPMENTID LOGICAL NAME] asc` |
| `Filter rows` | Custom（第一阶段） | `[复制的 LOCATION LOGICAL NAME] eq 'S101'` |
| `Permissions` | Setting | `Always allow` |

保存前整段替换 **Sort By** 与 **Filter rows** 的中括号 token。`Row count = 50` 大于最大 30-row slice。保存后，Preview 查询：

```text
List the approved equipment currently available at S101.
```

检查 **Preview > Debug mode > activity trace**；必须显示 connection 成功、精确 `S101` filter，且 `EQ-0002` 不可推荐。

将 `Filter rows` 改为 **Fill with AI**。粘贴到描述前，将中括号 token 整段替换为完整 copied Logical Name：

```text
Generate one OData filter for the exact StoreCode supplied by the user. Map StoreCode 1:1 to [复制的 LOCATION LOGICAL NAME], for example [复制的 LOCATION LOGICAL NAME] eq 'S101'. Accept only S101-S150. If StoreCode is missing or invalid, ask for it and do not call this tool. Never use a different field, a partial match, or a different store.
```

Tool description：

```text
Returns the selected StoreCode inventory slice from Dataverse. Use only for approved store equipment recommendations after a valid S101-S150 StoreCode is known. Keep only positive stock and apply the Store Equipment Policy.
```

保留 **Table name**、`Row count = 50` 与 **Sort By**，并确认未加入可选的 **Select columns**。分别在新 Preview 测 `S101` 与 `S102`，并检查各自的 **Preview > Debug mode > activity trace**，确认不同 exact filters。若使用 read-only Workflow 包装，验证后必须 disable/remove 原 direct **List rows from selected environment** action；Skill 与 Evaluate 只能引用唯一保留路径。

---

## 练习 4 - 上传 Skill

上传 `store-equipment-recommendation-skill.zip`，确认名称，并逐字对照。`<prefix>_...` 仅是 Skill 内的说明示例；selected-environment action Tool 的实际完整 copied Logical Names 仍以任务 1.4 为准：

```markdown
---
name: store-equipment-recommendation
description: "根据政策与正库存规则，从 S101-S150 精确门店切片推荐获批设备。"
---

# 门店设备推荐

必需输入：Store/Location（`S101`-`S150`）、设备需求、顾客或陈列场景、无障碍需求和审批限制。门店代码缺失或无效时先询问，不得调用库存工具。

1. 先查阅门店设备政策，确认 20 类设备的获批型号、无障碍需求和 ManagerApprovalRequired 规则。
2. 仅对指定门店调用 `Get store equipment inventory`。使用复制的 `<prefix>_location` logical name 组成 OData（例如 `<prefix>_location eq 'S101'`）、按 `<prefix>_equipmentid asc` 排序，且仅保留 `UnitsAvailable > 0`。
3. 推荐最匹配的数据行，引用政策章节和 EquipmentID，说明型号兼容性；门店经理审批在真正完成前均标为待处理。
4. 不得推荐缺失、零库存或其他门店数据。没有正库存兼容项时，明确说明并交由门店经理处理。
5. 不得预留、下单、调拨或承诺设备可用性。
```

### Narrow test

```text
Recommend an available scanner for a staffed checkout at S101. No accessibility request.
```

预期：对 `S101` 调用一次；`EQ-0002` 因 0 stock 被排除。

### Broad test / Replace

```text
Help me prepare an approved accessible checkout and display setup at S101.
```

若未触发 Skill，**Download** 后仅把 `description:` 改为：

```text
Use when a user asks to recommend or compare approved store checkout, display, or accessibility equipment for one valid S101-S150 location.
```

以 **Replace** 上传，保存并新 Preview 重测；不要修改 body。

---

## 练习 5 - 累积验证

| Prompt | 预期 |
|---|---|
| `Is a 便携式条码扫描仪 available at S101?` | `S101` query；`EQ-0002` 因 0 stock 排除 |
| `Recommend an 无障碍结账架 at S101.` | `EQ-0003`，2 available，approval pending |
| `Recommend a 便携式条码扫描仪 at S102.` | `S102` query；`EQ-0004`，不混入 S101 |
| `Recommend an available scanner for my store.` | 追问 `S101`-`S150`，inventory **0 calls** |
| `How many days of marriage leave do I get?` | Lab 01 HR 答案仍可用 |

---

## 验证并保留

| 检查 | Done |
|---|---|
| 同一 **Retail Operations Assistant** | [ ] |
| 1,500 rows | [ ] |
| 已复制 `EquipmentID` 与 `Location` 两个必要 Logical Names | [ ] |
| Tool 使用 **List rows from selected environment**，并选择获准 **Environment** | [ ] |
| Row count `50`、EquipmentID ascending Sort By；未加入可选的 `Select columns` | [ ] |
| Custom `S101` 后切换 **Fill with AI** | [ ] |
| `S101` / `S102` exact slices | [ ] |
| Missing StoreCode = **0 calls** | [ ] |
| Skill fence 与 ZIP 一致 | [ ] |
| HR regression 通过 | [ ] |
| Agent、table、connection、tool、Skill 保留 | [ ] |

继续 [Copilot 03](../../copilot-03-workflow-automation/zh-cn/index.md)。
