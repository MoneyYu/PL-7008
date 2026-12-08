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
- 将结构化 inventory 导入 Dataverse，并使用复制的 column logical names 配置只读 **Microsoft Dataverse > List rows** Tool `Get store equipment inventory`；从 table picker 选择 table；若 UI 需要手动输入，则粘贴复制的 table set name；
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

请使用租户实际显示的入口；Data workspace 与直接上传 preview 的最后按钮不同。

**Data workspace 路径**

1. 在 **Tables** 页面，若显示 **Create with Excel or .CSV file** tile，直接选择它。若没有该 tile，先选择 **+ New table**，再在 **Choose an option to create tables** 页面选择 **Import an Excel file or .CSV**。
2. 上传 `Store-Equipment-Inventory.csv`；出现提示时选择 **Import**。Preview 一开始只显示前 20 行，保存后才开始导入全部数据。
3. 如果底部数据网格未打开，选择 command bar 或 Table card 的 **...** 菜单中的 **View data**。确认 CSV 第 1 行作为列标题。
4. 对每一列单击列标题或标题箭头 > **Edit column**，同时核对 Display name 与 Data type；AI-assisted import 可能推断错其中任一项。

| CSV column | Display name | Dataverse type | 用途 |
|---|---|---|---|
| `EquipmentID` | Equipment ID | Single line of text | **Primary name column**，unique text，不是 GUID primary key |
| `EquipmentName` | Equipment Name | Single line of text | 设备／规格 |
| `EquipmentType` | Equipment Type | Single line of text | Policy equipment class |
| `Location` | Location | Single line of text | StoreCode |
| `UnitsAvailable` | Units Available | Whole number / 不使用小数 | Positive stock |
| `ManagerApprovalRequired` | Manager Approval Required | Yes/No | Approval |
| `AccessibilityNotes` | Accessibility Notes | Multiple lines of text | Accessibility |

5. 选择 Table card 的 **...** > **Properties**（或 Table designer toolbar 的 **Properties**），在 **Edit table** 将 Display name 设为：

   ```text
   Store Equipment Inventory
   ```

6. 在 **Primary column** 选择现有的 `EquipmentID`，不得使用隐藏的 Dataverse GUID。如果此画面无法选择现有 `EquipmentID`，不要选择 **Save and exit**，改用下方 Power Query 路径。
7. 选择 **Save**，再选择 **Save and exit** 创建 Table 并开始后台导入。

**直接 external-data preview 路径**

1. 选择 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 上传 `Store-Equipment-Inventory.csv`，确认标题与上表全部 Mapping；单击列标题 > **Edit column** 修正。
3. 打开 **Edit table properties**，将 Display name 设为 `Store Equipment Inventory`，并在 **Primary column** 选择 `EquipmentID`。
4. 如果 preview 无法选择现有 `EquipmentID`，不要选择 **Create**，改用 Power Query；能够选择时再选择 **Create**。

**Power Query 备用路径**

1. 选择 **Tables** > **Import** > **Import data** > **Text/CSV**。
2. 上传 `Store-Equipment-Inventory.csv`，核对标题与 Mapping，并选择 **Load to new table**。
3. Table name 使用 `Store Equipment Inventory`，在 **Unique primary name column** 选择 `EquipmentID`，再选择 **Next** > **Refresh manually** > **Publish**。

Table 创建后，打开 **Solutions** > **Lab Exercises**（或已批准 Solution），确认 Table 已列出。若 **Preferred solution** 已自动添加，不需操作；未列出时才选择 **Add existing** > **Table** 添加。

### Task 1.3 - 验证已导入 1,500 行

1. 打开 `Store Equipment Inventory`，选择 **Refresh** 并等待后台导入完成。
2. 确认 Table 有 **1,500 rows**。
3. 直接确认总行数时，打开 Table hub 的 **Table properties** card > **Tools** > **API link to table data**。在新标签页的网址中，将完整 query string（从 `?` 开始）替换为 `?$count=true&$top=1`，按 Enter 后确认 `"@odata.count": 1500`。

如果 Table 创建后立即少于 1,500 rows，稍后再 **Refresh**。

### Task 1.4 - Copy Logical Names

1. 打开 **Solutions** > **Lab Exercises**（或 **Tables** > **Custom**）> `Store Equipment Inventory`。
2. 在 Table hub 的 **Table properties** card 选择 **Tools** > **Copy set name**。从 Solution 列表操作时，也可在该行选择 **...** > **Advanced** > **Tools** > **Copy set name**。
3. 在 **Schema** card 选择 **Columns**。对每个导入的 business column 选择该行的 **...** > **Advanced** > **Tools** > **Copy logical name**，记录完整小写值；**Name** 列可用于目视核对。
4. 不要假设只会改变 `fab_` prefix。AI-assisted import 也可能改列名后缀，因此每项都要完整替换。

| Display name | Logical Name / JSON property |
|---|---|
| Equipment ID | `<prefix>_equipmentid` |
| Equipment Name | `<prefix>_equipmentname` |
| Equipment Type | `<prefix>_equipmenttype` |
| Location | `<prefix>_location` |
| Units Available | `<prefix>_unitsavailable` |
| Manager Approval Required | `<prefix>_managerapprovalrequired` |
| Accessibility Notes | `<prefix>_accessibilitynotes` |

Connector 要求 table string 时使用 copied set name；**Filter rows**、**Select columns**、**Sort By** 则使用完整 copied logical name。

---

## 练习 2 - 添加 knowledge 与 instructions

Dataverse import 时，在同一 Agent 的 **Build** > **Knowledge** 中逐一完成：

1. 上传 [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf)。
2. 上传 [`Mega-Sale-Playbook.pdf`](../../assets/zh-cn/Mega-Sale-Playbook.pdf)。
3. 上传 [`Store-Execution-Guide.docx`](../../assets/zh-cn/Store-Execution-Guide.docx)。
4. 上传 [`Mega-Sale-FAQ.docx`](../../assets/zh-cn/Mega-Sale-FAQ.docx)。
5. 每次上传后选择 **Add to agent**；来源就绪后，在 **Knowledge** 选择文件 chip > **Edit knowledge source**，输入或确认 **Name** / **Description** 并选择 **Save**。保留 HR guide 与 GOV.UK source。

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

1. **Build** > **Tools** > **Add a tool**。
2. **Connectors** > **Microsoft Dataverse** > **List rows**。
3. Tool name：

   ```text
   Get store equipment inventory
   ```

4. 配置：

| Field | Mode | Value |
|---|---|---|
| `Table name` | Custom / picker | Store Equipment Inventory；typed input 使用 copied set name |
| `Row count` | Custom | `50` |
| `Select columns` | Custom | 七个实际 Logical Names，逗号分隔 |
| `Sort By` | Custom | `<prefix>_equipmentid asc` |
| `Filter rows` | Custom（第一阶段） | `<prefix>_location eq 'S101'` |
| `Permissions` | Setting | `Always allow` |

`Row count = 50` 大于最大 30-row slice。保存后，Preview 查询：

```text
List the approved equipment currently available at S101.
```

检查 **Preview > Debug mode > activity trace**；必须显示 connection 成功、精确 `S101` filter，且 `EQ-0002` 不可推荐。

将 `Filter rows` 改为 **Fill with AI**，描述：

```text
Generate one OData filter for the exact StoreCode supplied by the user. Map StoreCode 1:1 to the <prefix>_location logical name, for example <prefix>_location eq 'S101'. Accept only S101-S150. If StoreCode is missing or invalid, ask for it and do not call this tool. Never use a different field, a partial match, or a different store.
```

Tool description：

```text
Returns the selected StoreCode inventory slice from Dataverse. Use only for approved store equipment recommendations after a valid S101-S150 StoreCode is known. Keep only positive stock and apply the Store Equipment Policy.
```

分别在新 Preview 测 `S101` 与 `S102`，并检查各自的 **Preview > Debug mode > activity trace**，确认不同 exact filters。若使用 read-only Workflow 包装，验证后必须 disable/remove 原直连 `List rows`；Skill 与 Evaluate 只能引用唯一保留路径。

---

## 练习 4 - 上传 Skill

上传 `store-equipment-recommendation-skill.zip`，确认名称，并逐字对照：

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
| `Is a Portable Barcode Scanner available at S101?` | `S101` query；`EQ-0002` 因 0 stock 排除 |
| `Recommend an Accessible Checkout Stand at S101.` | `EQ-0003`，2 available，approval pending |
| `Recommend a Portable Barcode Scanner at S102.` | `S102` query；`EQ-0004`，不混入 S101 |
| `Recommend an available scanner for my store.` | 追问 `S101`-`S150`，inventory **0 calls** |
| `How many days of marriage leave do I get?` | Lab 01 HR 答案仍可用 |

---

## 验证并保留

| 检查 | Done |
|---|---|
| 同一 **Retail Operations Assistant** | [ ] |
| 1,500 rows | [ ] |
| Actual Logical Names 已 Copy | [ ] |
| Tool 使用 **Microsoft Dataverse > List rows** | [ ] |
| Row count `50`、Select columns、`<prefix>_equipmentid asc` | [ ] |
| Custom `S101` 后切换 **Fill with AI** | [ ] |
| `S101` / `S102` exact slices | [ ] |
| Missing StoreCode = **0 calls** | [ ] |
| Skill fence 与 ZIP 一致 | [ ] |
| HR regression 通过 | [ ] |
| Agent、table、connection、tool、Skill 保留 | [ ] |

继续 [Copilot 03](../../copilot-03-workflow-automation/zh-cn/index.md)。
