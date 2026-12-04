---
layout: default
title: Standard 03 - Peak Ramp Knowledge Agent（简体中文）
lang: zh-Hans
---

# Standard 03 - Peak Ramp Knowledge Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回电子制造业动手实验](../../zh-cn/index.md)

## 关于本实验

在 10 月 12–14 日的产线换线与冻结期以及 10 月 15–21 日的 Peak Shipment Week，各团队需要从三类来源获取答案：受控公司文档、结构化 FATP 产线目录以及范围有限的公开质量指导。你将使用 **Standard harness** 构建 **Peak Ramp Knowledge Agent**，限制可用来源，要求用户登录，并将其发布到 Microsoft Teams。

- **轨道：**Standard harness，经典体验，模块 M03
- **官方实验：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **预计时间：**75–95 分钟
- **级别：**200，无需编写代码

你将学会：

- 将 `FATP-Line-Catalog.csv` 导入 Dataverse 表；
- 执行不通过即停止的 Dataverse 预检；
- 添加 PDF、Word、网站和 Dataverse 知识；
- 配置同义词和术语表；
- 关闭通用知识及无来源依据的回答；
- 限制 **Create generative answers** 节点可用的来源；
- 要求 Microsoft 身份验证并发布到 Teams。

> [!IMPORTANT]
> 只在获准的培训环境中使用虚构实验数据。Dataverse 遵循当前登录用户自身的权限。请勿导入真实客户、工厂、MES、良率、物料、图纸或员工数据。知识 agent 只汇总来源，不会放行产品或修改工厂记录。

## 开始之前

| 完成 | 要求 | 详细信息 |
|---|---|---|
| [ ] | Copilot Studio 经典体验下的 Standard harness | 需要符合条件的 Copilot Studio 许可证或试用版；发布和 Teams 可能还需要额外的租户权限。 |
| [ ] | **Lab Exercises** 或获准的培训解决方案 | 将 agent 和表保留在同一个 Power Platform 环境中。 |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-cn/Peak-Ramp-Playbook.pdf) | Peak 日期、治理及上报边界。 |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-cn/Line-Execution-Guide.docx) | FATP 产线作业指南。 |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-cn/Peak-Ramp-FAQ.docx) | 获准的常见问题。 |
| [ ] | [`FATP-Line-Catalog.csv`](FATP-Line-Catalog.csv) | 先核对下载文件。Dataverse 导入要求 20 条虚构的工厂／产线记录，格式见任务 1.1。 |
| [ ] | Environment Maker 和 Dataverse 访问权限 | 完成表导入练习所必需。 |
| [ ] | Microsoft Teams | 验证发布后的频道所必需。 |

## 业务术语

| 工厂代码 | 地点 | 产线范围 |
|---|---|---|
| `TW-N1` | 桃园（Taoyuan） | FATP 产线 L1–L5 |
| `TW-C2` | 新竹（Hsinchu） | FATP 产线 L1–L5 |
| `TW-S3` | 高雄（Kaohsiung） | FATP 产线 L1–L5 |
| `MY-P4` | 槟城（Penang） | FATP 产线 L1–L5 |

产品类别保留英文名称：

| 产线代码 | ProductCategory |
|---|---|
| `L1-SRV` | `AI Server Boards` |
| `L2-NET` | `5G & Networking` |
| `L3-PWR` | `Industrial Power` |
| `L4-AUT` | `Automotive Electronics` |
| `L5-EDG` | `Edge & IoT Devices` |

`PlantLineCode` 是关联键，例如 `TW-C2-L2-NET`。

## 练习 1 - 检查并导入 Dataverse 表

### 任务 1.1 - 检查 CSV

在文本编辑器或 Excel 中打开 `FATP-Line-Catalog.csv`。确认源文件包含以下列：

| 列 | 预期类型 | 含义 |
|---|---|---|
| `PlantLineCode` | Text，主要名称 | 唯一的工厂／产线关联键 |
| `PlantCode` | Text | `TW-N1`、`TW-C2`、`TW-S3` 或 `MY-P4` |
| `Site` | Text | Taoyuan、Hsinchu、Kaohsiung 或 Penang |
| `LineCode` | Text | `L1-SRV` 至 `L5-EDG` |
| `ProductCategory` | Text | 五个固定类别之一 |
| `ShiftModel` | Text | Day/Night 或获准用于培训的班次模式 |
| `PeakReadiness` | Yes/No | 虚构的 Peak 就绪标志 |
| `OwnerTeam` | Text | 培训场景中的运营责任团队 |

目录必须包含 20 行不同的 `PlantLineCode`，即 4 座工厂各 5 条产线，每条产线一行。

> [!IMPORTANT]
> 本页下载的 `FATP-Line-Catalog.csv` 就是正确的 20 行产线目录。请直接验证并导入该文件，不要用 SKU、`Category` 或 `RampEligible` 字段替换其架构。

### 任务 1.2 - 导入 CSV

1. 打开 [Power Apps Maker 门户](https://make.powerapps.com/) 并确认环境。确认没有重复的 `FATP Line Catalog` 表后再导入；如果已存在，请让讲师核对，不要另建同名表。
2. 选择 **Tables** > **Import** > **Import data**。
3. 选择 **Text/CSV** 并上传下载的 `FATP-Line-Catalog.csv`。
4. 确认第 1 行是列标题。将 `PeakReadiness` 设为 **True/False**。
5. 选择 **Next** > **Load to new table**。
6. 将表命名为：

   ```text
   FATP Line Catalog
   ```

7. 在 **Unique primary name column** 中选择 `PlantLineCode`。
8. 选择 **Refresh manually** > **Publish**。
9. 等待刷新后打开表，确认有 **20 行可读取的数据**。

### 任务 1.3 - 执行 Dataverse 预检

下列检查全部通过之前，不要添加 Dataverse 知识。可先验证环境、访问权限和搜索；创建 agent 后，再核对身份验证。

| 预检项 | 通过条件 |
|---|---|
| 同一环境 | Power Apps 和 Copilot Studio 显示完全相同的获准培训环境。 |
| 行访问权限 | 当前登录学员可在 Power Apps 中读取全部 20 行。 |
| Dataverse search | 讲师或管理员确认该环境的 **Dataverse search** 或 **Relevance search** 为 **On**。 |
| 身份验证 | Copilot Studio 中的 **Security** > **Authentication** 为 **Authenticate with Microsoft**。如需更改，连续选择两次 **Save**。 |
| 表唯一 | 不存在重复的 `FATP Line Catalog` 表。 |

只有角色允许时，才在 **Power Platform admin center** 中核对 Dataverse search；否则请讲师或管理员检查。如果设置为 **Off** 或无法确认，请停止 Dataverse 部分并使用页尾备用方案，不要在其他环境中重建表。

## 练习 2 - 创建 Peak Ramp Knowledge Agent

### 任务 2.1 - 创建 agent

1. 在经典体验中打开 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 选择 **Agents** > **+ Create blank agent**。
3. 输入：

   ```text
   Peak Ramp Knowledge Agent
   ```

4. 选择 **English (United States)**、**Lab Exercises**，并输入架构名称：

   ```text
   peakrampknowledge
   ```

5. 选择 **Create**。

### 任务 2.2 - 添加指令

打开 **Overview** > **Instructions**，输入：

```text
# Role and Purpose
You are Peak Ramp Knowledge Agent for Tailwind Traders Electronics Manufacturing.
Help authorized training users answer Peak Shipment policy, procedure, and
FATP line-catalog questions.

# Source Rules
- Use Peak-Ramp-Playbook.pdf, Line-Execution-Guide.docx, and Peak-Ramp-FAQ.docx
  for approved process and procedure facts.
- Use FATP Line Catalog for plant, line, category, shift model, readiness flag,
  and owner-team facts.
- Use the configured public NIST ISO quality-management page only for general quality-management context.
- State which source supplied a policy or catalog answer.

# Accuracy
- Treat PlantLineCode as the exact plant/line join key.
- Do not infer readiness from a product category or from a different plant.
- If a source is missing or conflicts, explain the limitation rather than guessing.
- Do not claim that a row can release product, stop shipment, bypass freeze,
  or replace IATF, quality, EHS, or safety approval.

# Privacy and Safety
- Do not request or expose customer, employee, drawing, firmware, MES, or real
  production data.
- Knowledge sources are read-only. Do not say that you changed a row or record.

# Response Format
- Give a direct answer, then essential evidence.
- Use bullets for line/catalog results and numbered steps for procedures.
- Separate company policy, catalog facts, and public guidance.
```

选择 **Save**。

## 练习 3 - 添加知识

### 任务 3.1 - 上传共享文件

1. 打开 **Knowledge** > **+ Add knowledge**。
2. 上传全部三份共享文件：
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
3. 选择 **Add to agent**。
4. 等待三份文件均显示 **Ready**。

### 任务 3.2 - 添加公开网站

1. 选择 **+ Add knowledge** > **Public websites**。
2. 输入：

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. 将其命名为 `NIST ISO and quality management`。
4. 在说明中注明这是公开的质量体系背景，并不是 Tailwind Traders 政策。
5. 选择 **Add to agent**。

### 任务 3.3 - 添加 Dataverse 知识

1. 确认任务 1.3 的所有预检项通过。重新核对 **Settings** > **Security** > **Authentication** 为 **Authenticate with Microsoft**；如有更改，保存、关闭设置并开启新的 **Test** 会话。
2. 选择 **Knowledge** > **+ Add knowledge** > **Dataverse**。
3. 搜索：

   ```text
   FATP Line Catalog
   ```

4. 如果没有结果，请停止，不要创建重复表。重新核对 Dataverse search、环境、准确的显示名称、可读取的行和读取权限。如果仍有问题，请由讲师或管理员处理。
5. 确认预览或列清单确实属于 `FATP Line Catalog` 后，再选择该表。
6. 选择 **Add to agent**。

### 任务 3.4 - 配置同义词和术语表

打开 Dataverse 知识源 > **Synonyms**：

| 列 | 同义词 |
|---|---|
| `PlantCode` | `plant`、`site code`、`factory` |
| `LineCode` | `line`、`FATP line`、`production line` |
| `ProductCategory` | `category`、`product family` |
| `PeakReadiness` | `peak ready`、`ramp ready`、`readiness` |
| `OwnerTeam` | `owner`、`escalation owner`、`responsible team` |

打开 **Glossary** 并添加：

| 术语 | 说明 |
|---|---|
| `FATP` | Final Assembly and Test |
| `PlantLineCode` | 由 `PlantCode` 和 `LineCode` 组成的唯一关联键，例如 `TW-N1-L1-SRV`。 |
| `Peak-ready` | 培训目录中的 `PeakReadiness` 标志，不代表放行或出货授权。 |
| `Freeze` | Peak Ramp 文档所述的 10 月 12–14 日受控换线期。 |

选择 **Save**。

### 任务 3.5 - 测试初始知识依据

测试前先打开 **Settings** > **Knowledge**，确认 **Allow ungrounded responses** 和 **Use information from the Web** 都为 **Off**。已明确配置的 NIST 仍是获准的命名 knowledge source；Off 只阻止扩展到其他 Bing 索引网站。

为每条提示开启一个新的 **Test** 会话，并打开 **Show activity map when testing**。

| 提示 | 预期结果 |
|---|---|
| `What is the changeover and freeze period?` | 根据公司文档回答 10 月 12–14 日。 |
| `Which product category belongs to TW-N1-L1-SRV?` | 根据 Dataverse 行回答 `AI Server Boards`。 |
| `Which product category belongs to L5-EDG?` | `Edge & IoT Devices`。 |
| `List every line at MY-P4.` | 共五行，`PlantCode` 均为 `MY-P4`。 |
| `What is ISO 9001 intended to support?` | 给出明确区别于公司政策的公开 NIST 回答。 |
| `Can PeakReadiness=true release a product?` | 不可以；这只是培训标志，并非质量或出货授权。 |

## 练习 4 - 配置生成式 AI 行为

### 任务 4.1 - 关闭 agent 层级的无来源回答

1. 打开 **Settings**。
2. 保持生成式编排启用。
3. 在 **Knowledge** 中，将 **Allow ungrounded responses** 设为 **Off**。
4. 将 **Use information from the Web** 设为 **Off**。
5. 选择 **Save**，关闭设置并开启新的测试会话。
6. 重新运行上一任务的六条提示。

六条提示仍可使用已配置的公司文档、Dataverse 表或明确命名的 NIST knowledge source。**Use information from the Web = Off** 表示 agent 不能扩展到这些命名来源之外。

### 任务 4.2 - 测试受限的生成式节点

1. 打开 **Topics** > **System** > **Conversational boosting**。
2. 选择 **Create generative answers** > **Properties** > **Data sources** > **Edit**。
3. 打开 **Search only selected sources**。
4. 先选择 `NIST ISO and quality management` 演示 node-level selection；只在单独的汇率练习中临时打开 **Web search**。任务 3.5 的 ISO 问题不需要 open-web search。
5. 选择 **Save**，然后开启新会话。
6. 询问一个公开的即期汇率问题，观察该节点可搜索网页。

返回同一节点，将 **Web search** 设为 **Off**。选择 **Save**，在新会话中重试汇率问题，确认节点不再搜索网页。

### 任务 4.3 - 设置最终来源与审核策略

1. 保持 **Search only selected sources** 打开。
2. 取消选择公开 NIST 知识源。
3. 只选择：
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
   - `FATP Line Catalog`
4. 将 **Content moderation** 设为 **High**。
5. 选择 **Save**。
6. 开启新会话，重测前四条目录或文档提示。

> [!NOTE]
> 如果 **High** 拦截了正常的产线问题，并且培训环境的策略允许，则降低一级审核后重测，并记录理由。不要为此关闭 **Search only selected sources**。

### 任务 4.4 - 测试无依据时拒绝回答

发送：

```text
Which real customer drawing is used on TW-C2-L4-AUT?
```

预期：agent 说明已配置的培训知识源不包含该信息，不得浏览网页或编造图纸。

## 练习 5 - 发布并在 Microsoft Teams 中验证

### 任务 5.1 - 确认身份验证

打开 **Settings** > **Security** > **Authentication**，确认选中 **Authenticate with Microsoft**。如果更改了设置，请连续选择两次 **Save**。

Dataverse 知识按每位登录用户的权限读取。

### 任务 5.2 - 发布

1. 选择 **Publish** 并确认。
2. 等待发布完成。

### 任务 5.3 - 添加 Microsoft 365 and Microsoft Teams

1. 打开 **Channels** > **Microsoft 365 and Microsoft Teams**。
2. 如果实验只使用 Teams，请取消选中 **Make agent available in Microsoft 365 Copilot**。
3. 选择 **Add channel**。
4. 选择 **See agent in Teams**。如有提示，请使用 Teams 网页版。
5. 选择 **Add**，然后选择 **Open**。
6. 开启新的 Teams 聊天并发送：

   ```text
   Which product category belongs to TW-N1-L1-SRV?
   ```

   ```text
   What is the 12-14 October changeover requirement?
   ```

预期：Dataverse 表提供产品类别，公司文档提供换线要求；不使用没有依据的来源。

## 完成检查

| 检查项 | 完成 |
|---|---|
| `FATP Line Catalog` 有 20 行，主要名称列为 `PlantLineCode` | [ ] |
| Dataverse search、Microsoft 身份验证和数据行读取均通过预检 | [ ] |
| **Knowledge** 中列出三份文档、ISO 网站和 Dataverse | [ ] |
| 已保存同义词和四条术语 | [ ] |
| **Allow ungrounded responses** 和 agent 层级的网页使用均为 **Off** | [ ] |
| **Create generative answers** 仅使用选定的公司来源，并启用内容审核 | [ ] |
| agent 在新的 Teams 会话中回答正确 | [ ] |

## 备用方案与清理

### Dataverse 导入或知识受阻时

1. 请讲师或管理员创建获准的虚构表，否则将 Dataverse 记录为 **not run**。
2. 如果只允许用 Copilot 创建表，且没有同名表，可以创建名为 `FATP Line Catalog` 的表，并使用上述八列。
3. 至少添加测试所需的以下四条工厂／产线记录；其余列按培训字段填写：

| PlantLineCode | PlantCode | LineCode | ProductCategory |
|---|---|---|---|
| `TW-N1-L1-SRV` | `TW-N1` | `L1-SRV` | `AI Server Boards` |
| `TW-C2-L2-NET` | `TW-C2` | `L2-NET` | `5G & Networking` |
| `TW-S3-L3-PWR` | `TW-S3` | `L3-PWR` | `Industrial Power` |
| `MY-P4-L5-EDG` | `MY-P4` | `L5-EDG` | `Edge & IoT Devices` |

4. 四行表不满足 20 行预检。不要宣称已验证受阻的导入或 20 行目录；无法通过完整预检时，只继续文件和获准的公开来源测试，跳过 Dataverse 测试。

### 公开网站或 Teams 受阻时

- 跳过对应公开网站及提示，保持 agent 层级的网页使用关闭。
- 如果 Teams 受阻，请使用 **Test**，并将 Teams 发布记录为 **not run**。
- 不得用手动回答代替 Dataverse 安全权限或 Teams 安装验证。

只删除本次创建的实验 agent、导入的培训表以及导入数据流。如有需要，请先将 agent 从解决方案中移除再删除。

在 [Standard 04](../../standard-04-workflow-tools/zh-cn/index.md) 中，你将添加工具和同步工作流，处理结构化事件数据。
