---
layout: default
title: Copilot 02 - Test Fixture and ESD Advisor（简体中文）
lang: zh-Hans
---

# Copilot 02 - Test Fixture & ESD Advisor（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

使用 **Microsoft Copilot harness** 创建 **Test Fixture & ESD Advisor**，结合以下资源：

- `Fixture-and-ESD-Policy.pdf` 中的政策；
- SharePoint 列表中的当前虚构库存；
- SharePoint **Get items** 连接器；
- 上传的 `fixture-recommendation-skill.zip`。

先验证范围较窄的请求，再尝试范围更广的配置请求。观察 Skill 是否触发，然后仅用 **Replace** 更新其描述。

- **对应官方实验：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **预计时间：**75–95 分钟
- **级别：**200

> [!IMPORTANT]
> 此顾问只能推荐培训设备，不能预留、订购、调拨、认证、启用、批准放行或承诺提供设备。真实的治具、ESD、质量、EHS 和无障碍决策仍由获得授权的工厂人员负责。不要读取生产环境的 SharePoint 列表。

## 开始前准备

| 完成 | 所需条件 |
|---|---|
| [ ] | Microsoft Copilot harness、新体验和 Copilot Credits |
| [ ] | 可创建和读取列表的培训 SharePoint 站点 |
| [ ] | 添加 SharePoint **Get items** 的权限 |
| [ ] | 上传和替换 Skill 的权限 |
| [ ] | [`Fixture-and-ESD-Policy.pdf`](Fixture-and-ESD-Policy.pdf) |
| [ ] | [`Plant-Fixture-Inventory.csv`](Plant-Fixture-Inventory.csv) |
| [ ] | [`fixture-recommendation-skill.zip`](fixture-recommendation-skill.zip) |

如果 SharePoint 或 Skill 访问受限，只保留基于政策的对话路径，采用对应的备用方案，并将受限部分记为**未执行**（**not run**）。

## 练习 1 - 创建 SharePoint 库存列表

### 任务 1.1 - 从 CSV 创建列表

1. 打开 [Microsoft 365](https://www.microsoft365.com/) > **SharePoint**。
2. 打开指定的获准培训站点。
3. 选择 **New** > **List** > **From CSV**。
4. 上传 `Plant-Fixture-Inventory.csv`。
5. 将列表命名为：

   ```text
   Plant Fixture Inventory
   ```

6. 确认或设置以下列：

| 列 | 类型 |
|---|---|
| `EquipmentID` | Single line of text |
| `EquipmentName` | Single line of text |
| `EquipmentType` | Single line of text |
| `PlantCode` | Single line of text |
| `LineCode` | Single line of text |
| `Location` | Single line of text |
| `UnitsAvailable` | Number |
| `QualityApprovalRequired` | Yes/No |
| `SafetyApprovalRequired` | Yes/No |
| `AccessibilityNotes` | Multiple lines of text |
| `SafetyNotes` | Multiple lines of text |

7. 选择 **Create**。
8. 打开创建完成的列表，在实验记录中记下准确的数据行数。
9. 复制培训站点的准确 URL 和列表名称。不要让智能体推断任何一个值。

### 任务 1.2 - 核对库存测试数据

确认列表包含：

- 至少一条 `UnitsAvailable = 0` 的数据行；
- 至少一条标记了需经质量或安全审批的数据行；
- `PlantCode` 仅使用获准的工厂代码：`TW-N1`、`TW-C2`、`TW-S3`、`MY-P4`；
- `Location` 是实际治具／ESD 区域名称，而不是工厂代码。

不要“修正”零库存或标记了审批要求的数据行。这些数据用于验证推荐行为是否符合安全边界。

## 练习 2 - 创建智能体并添加政策知识源

1. 创建智能体：

   ```text
   Name: Test Fixture & ESD Advisor
   Description: Recommends approved training fixtures and ESD controls from policy and current plant inventory.
   ```

2. 打开 **Build** > **Instructions**，输入：

   ```text
   # Role
   You are the Tailwind Traders Test Fixture & ESD Advisor.

   # Source Order
   - Consult Fixture-and-ESD-Policy.pdf first for permitted use, compatibility,
     safety, ESD, quality, and accessibility constraints.
   - Then use "Get plant fixture inventory" for current fictional availability.
   - Match the requested PlantCode and, when supplied, LineCode exactly; keep only UnitsAvailable > 0.

   # Recommendation
   - Collect only missing Plant, fixture/ESD need, line/product/scenario,
     safety, and accessibility context.
   - Cite the policy and EquipmentID.
   - State every required quality or safety approval as not yet granted
     unless a configured source explicitly confirms it.

   # Boundaries
   - Never order, reserve, transfer, commission, or promise equipment.
   - Do not override ESD, EHS, quality, IATF, or customer controls.
   - If evidence conflicts, no matching item has stock, or approval is missing,
     explain the limitation and direct the user to the approved plant owner.
   - Do not expose customer, employee, drawing, or production data.
   ```

3. 选择 **Save changes**。
4. 添加 `Fixture-and-ESD-Policy.pdf` 作为知识源。
5. 等待状态显示 **Ready**，选择 **Save changes**，启动新的 **Preview** 会话。

发送：

```text
Which fixture and ESD conditions require quality or safety approval?
```

预期：引用政策回答，不声称任何库存情况。

## 练习 3 - 添加 Get items 并固定 Custom value

1. 打开 **Build** > **Tools** > **Add a tool**。
2. 选择 **Connectors** > **SharePoint** > **Get items**。
3. 阅读授权页面后，只选择或创建获准的连接。
4. 将工具命名为：

   ```text
   Get plant fixture inventory
   ```

5. 按下表固定各字段：

| 字段 | Fill using | 值 |
|---|---|---|
| Site address | **Custom value** | 指定的获准培训站点完整 URL |
| List name | **Custom value** | `Plant Fixture Inventory` |
| Filter query | **Custom value** | 初次实验先留空 |
| Top count | **Custom value** | `100` |

必须用 **Custom value** 固定 **Site address** 和 **List name**。用户不能通过说出另一个站点或列表来更改连接器的目标。

6. 输入工具描述：

   ```text
   Retrieves current fictional fixture and ESD inventory from the exact approved
   Plant Fixture Inventory list. Use only after policy requirements are known.
   ```

7. 将 **Ask the end user before running** 设为 **Yes**。
8. 选择 **Save changes**，然后启动新的 **Preview** 会话。

测试：

```text
What fixture and ESD equipment is available at TW-N1 for an AI server board test station?
```

确认后，预期结果如下：

- 先查阅政策；
- 运行 `Get plant fixture inventory`；
- 结果仅包含 `PlantCode = TW-N1`，并在提供时匹配 `LineCode`；
- 排除 `UnitsAvailable = 0` 的数据行；
- 说明所需的质量或安全审批；
- 不预留设备，也不作承诺。

## 练习 4 - 添加并测试 Skill

### 任务 4.1 - 上传 ZIP

1. 打开 **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上传 `fixture-recommendation-skill.zip`。
3. 确认列表中出现 `fixture-recommendation`。
4. 选择 **Save changes** 并启动新的 **Preview** 会话。

如果上传受限，但允许使用 **Create from blank**，请使用以下名称、描述和正文逐字创建 Skill：

```markdown
---
name: fixture-recommendation
description: "依照治具政策与工厂库存，推荐获批的治具或 ESD 选项。"
---

# 治具推荐

必需输入：Plant/Line、治具或 ESD 需求、产品／产线场景、安全需求和无障碍需求。仅询问缺少的信息。

1. 先阅读 `Fixture-and-ESD-Policy.pdf`。在查看库存前，确认获批的 EquipmentType、兼容性、ESD、安全和无障碍规则。
2. 调用 `Get plant fixture inventory`。匹配指定的 PlantCode 与提供的 LineCode，仅保留 UnitsAvailable > 0 的数据行。
3. 应用 QualityApprovalRequired 与 SafetyApprovalRequired。若审批尚未完成，列为条件，不得视为已获批。
4. 仅推荐有政策与库存依据的选项。引用 EquipmentID 和政策章节，并说明产品／产线匹配原因。
5. 若没有兼容选项或证据冲突，说明限制并仅询问缺少的事实。不得下单、预留、改用其他工厂或承诺有货。
```

使用备用方案创建后，同样选择 **Save changes**，并启动新的 **Preview** 会话。

### 任务 4.2 - 测试范围较窄的请求

启动新的 **Preview** 会话并发送：

```text
Recommend an available ESD grounding test station at TW-N1, LineCode N1-SMT-01. No accessibility request.
```

预期结果：

- Skill 被触发；
- 先查阅政策，再查询库存；
- 严格匹配 `PlantCode` 和提供的 `LineCode`；
- 不推荐零库存的数据行；
- 引用 `FIX-002`，因为该行 `UnitsAvailable = 5` 且符合所述 ESD grounding 兼容性；
- 说明所需 Safety approval；
- 不预留或承诺任何设备。

### 任务 4.3 - 测试范围更广的请求，再执行 Replace

启动另一个新的 **Preview** 会话：

```text
Help me prepare an approved fixture and ESD setup for a 5G connector AOI run at TW-C2, LineCode C2-AOI-01. The released setup sheet and current board revision require the 5G connector AOI fixture; provide seated access and request the pending quality approval.
```

初始描述只说明推荐治具或 ESD 选项，没有明确涵盖完整的产线配置请求，因此 Skill 可能不会触发。记录实际行为。

1. 打开 `fixture-recommendation`。
2. 选择 **Download**。
3. 打开下载的 Markdown 文件，仅将 `description:` 的值改为：

   ```text
   description: "Use when a user asks to recommend or compare approved test fixture, ESD, line setup, product scenario, safety, or accessibility equipment for a FATP plant."
   ```

4. 以 UTF-8（无 BOM）保存。
5. 返回 **Skills** > `fixture-recommendation` > **...** > **Replace**。
6. 上传编辑后的 Markdown 文件，确认替换并选择 **Save changes**。
7. 启动新的 **Preview** 会话，再次发送范围更广的请求。

预期：Skill 被触发；先查阅政策；实时库存严格按 `PlantCode`／`LineCode` 匹配，只保留 `UnitsAvailable > 0` 的数据行；引用 `FIX-004` 并注明所需 quality approval。

如果此前使用的是 **Create from blank**，直接在其中修改同一条描述，然后选择 **Save changes** 并启动新的 **Preview** 会话重测。上传 ZIP 的主路径必须使用 **Replace**，使上传的文件继续作为受版本控制的 Skill 来源。

## 练习 5 - 验证

| 成果 | 完成 |
|---|---|
| SharePoint 列表位于获准培训站点，包含指定的列 | [ ] |
| 引用了 `Fixture-and-ESD-Policy.pdf` | [ ] |
| `Get plant fixture inventory` 用 **Custom value** 固定了 Site 和 List | [ ] |
| 严格匹配 `PlantCode`／`LineCode`，且仅保留 `UnitsAvailable > 0` | [ ] |
| 不推断或授予质量和安全审批 | [ ] |
| 已上传 Skill ZIP，或使用逐字相同的 **Create from blank** 备用内容 | [ ] |
| 扩展描述之前，范围较窄的请求通过 | [ ] |
| 根据观察仅执行一次 **Replace** 修改后，范围更广的请求通过 | [ ] |
| 每次更改都保存并启动了新的 **Preview** 会话 | [ ] |

## 备用方案与清理

如果 SharePoint **Get items** 受限，请测试仅需政策的问题，并将实时库存验证记为**未执行**（**not run**）。如果 Skill 上传受限但允许 **Create from blank**，逐字粘贴备用内容，并将 ZIP 上传记为**未执行**（**not run**）。如果两种 Skill 创建方式均不可用，将这两项能力检查都记为**未执行**（**not run**）。不要手动编造含有 `EquipmentID` 的回答。

仅删除你为本实验创建的列表、智能体、工具引用、Skill 和培训连接。切勿删除共享或生产环境的 SharePoint 列表。
