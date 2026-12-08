---
layout: default
title: Standard 03 - 添加 FATP Catalog Knowledge（简体中文）
lang: zh-Hans
---

# Standard 03 - 添加 FATP Catalog Knowledge（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Electronics Manufacturing Labs](../../zh-cn/index.md) · [语言选择](../index.md)

## 关于本实验

继续使用 **FATP Operations Agent**。将 `FATP-Line-Catalog.csv` 导入 Dataverse 1,500 行表，添加 Peak Ramp operations sources，限制一个 `Create generative answers` node 的来源，最后发布到 Microsoft Teams。

- **轨道：**Standard harness、classic experience，模块 M03
- **官方实验：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **预计时间：**90–120 分钟
- **级别：**200，无需编写代码

你将学会：

- 验证准确的 1,500 行 source contract。
- 用 unique primary name 将 CSV 导入 Dataverse。
- 区分 unique `CatalogSKU` 与重复的 `PlantLineCode`。
- 使用 anchor lookups，而不是列出 whole table 或低置信度 top-k 结果。
- 限制单个 generative node 的来源。
- 让 internal node 排除公开 NIST source，同时保留 Agent-level 使用。
- 发布到 Teams 并测试。

## 开始之前

| 完成 | 要求 | 说明 |
|---|---|---|
| [ ] | Standard 02 已完成 | 打开 schema `fatpops` 的 **FATP Operations Agent**；保留 HR source、entities 和 topics。 |
| [ ] | [`FATP-Line-Catalog.csv`](FATP-Line-Catalog.csv) | 恰好 1,500 行，含控制行 `EL-1500` |
| [ ] | [`Peak-Ramp-Playbook.pdf`](../../assets/zh-cn/Peak-Ramp-Playbook.pdf) | Peak dates、governance 与 escalation rules |
| [ ] | [`Line-Execution-Guide.docx`](../../assets/zh-cn/Line-Execution-Guide.docx) | FATP line execution guidance |
| [ ] | [`Peak-Ramp-FAQ.docx`](../../assets/zh-cn/Peak-Ramp-FAQ.docx) | 批准的问题与答案 |
| [ ] | Power Apps + Dataverse 权限 | Environment Maker 与表读取权限 |
| [ ] | Microsoft Teams | 验证 published channel |

## Source contract

CSV header：

```text
CatalogSKU,ProductName,PlantLineCode,PlantCode,Site,LineCode,ProductCategory,ShiftModel,PeakReadiness,OwnerTeam
```

| Field | Contract |
|---|---|
| `CatalogSKU` | Unique Text primary name：`EL-0001` 至 `EL-1500` |
| `PlantLineCode` | Standard 02 的准确 20 个值之一 |
| Distribution | 20 plant/line codes × 每个代码 75 行 = 1,500 行 |
| `PeakReadiness` | True/False |
| Final control row | `CatalogSKU = EL-1500`，导入值不得改变 |

`CatalogSKU` 唯一；`PlantLineCode` 在每条 line 的 75 个 catalog SKUs 中重复。因此此表不能将 `PlantLineCode` 设为 primary name。

## 练习 1 - 导入前验证 Source

### 任务 1.1 - 检查 CSV

在 Excel 或 text editor 打开 `FATP-Line-Catalog.csv`，确认：

1. Header 与 contract 完全一致。
2. 有 **1,500 数据行**，不是 1,501 个 SKU，也不是 20 行。
3. `CatalogSKU` 唯一，涵盖 `EL-0001` 至 `EL-1500`。
4. 恰有 20 个不同 `PlantLineCode`。
5. 按 `PlantLineCode` grouping 后，每组 75 行。
6. 最后一行为控制行 `EL-1500`。

保持原始 CSV 不变。

### 任务 1.2 - Preflight environment

在 [Power Apps](https://make.powerapps.com/) 与 [Copilot Studio](https://copilotstudio.microsoft.com/) 确认同一获准 environment。

| Check | Pass condition |
|---|---|
| Table name | 不存在重复的 `FATP Line Catalog` |
| Search | Dataverse search / Relevance search 为 On |
| Authentication | **FATP Operations Agent** 仍为 `Authenticate with Microsoft` |
| Permissions | 可以创建表且 Agent 可读取 |

若 Dataverse search 为 Off，停止 Dataverse section，并让 environment administrator 确认；不要创建重复 table。

## 练习 2 - 导入 1,500 行 Dataverse Table

启动导入后，利用后台时间执行练习 3 的文档上传。

1. 在 Power Apps 选择 **Tables** > **+ New table** > **Create with external data** > **File (Excel, .CSV)**。
2. 选择本实验旁的 `FATP-Line-Catalog.csv`。
3. Preview columns 并设置：

| Column | Data type |
|---|---|
| `CatalogSKU` | Text |
| `ProductName` | Text |
| `PlantLineCode` | Text |
| `PlantCode` | Text |
| `Site` | Text |
| `LineCode` | Text |
| `ProductCategory` | Text |
| `ShiftModel` | Text |
| `PeakReadiness` | Yes/No |
| `OwnerTeam` | Text |

4. 在 **Primary name column / Unique primary name column** 选择 `CatalogSKU`。
5. Table name：

   ```text
   FATP Line Catalog
   ```

6. 确认 **Lab Exercises** 或获准 solution，选择 **Create** / **Publish**。
7. 等待 import status 显示成功；不能用经过时间证明完成。
8. 打开 table，确认：
   - readable row count 为 **1,500**；
   - `EL-0001` 存在；
   - 最后控制行 `EL-1500` 存在且值与 CSV 相同；
   - `EL-1500` 不是生成或重复值；
   - 每个 `PlantLineCode` 75 行；
   - `CatalogSKU` 是 unique primary name。

若 count、control row 或 distribution 有误，停止。

## 练习 3 - 添加 Peak Ramp Sources

在 Dataverse 导入后台期间或完成后：

1. 打开 **FATP Operations Agent** > **Knowledge** > **+ Add knowledge**。
2. 上传：
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
3. 确认三份均为 **Ready**。
4. 确认 `Employee-Leave-and-Benefits-Guide.pdf` 与 `NIST ISO and quality management` 仍在。
5. 将 **Allow ungrounded responses** 与 **Use information from the Web** 保持 **Off**。

## 练习 4 - 添加 Dataverse Knowledge

1. 重新确认 table 导入完成且 Dataverse search 已就绪。
2. 选择 **Knowledge** > **+ Add knowledge** > **Dataverse**。
3. 搜索：

   ```text
   FATP Line Catalog
   ```

4. 只有 preview 显示 `CatalogSKU` 与其他预期 columns 后才选择。
5. 选择 **Add to agent**，等待 Ready。若找不到，检查 environment、display name、search setting 与 read permission，不创建 duplicate。

### 任务 4.1 - Synonyms 与 Glossary

| Column | Synonyms |
|---|---|
| `CatalogSKU` | `catalog SKU`, `SKU`, `catalog item` |
| `PlantLineCode` | `plant line`, `FATP line`, `line code` |
| `ProductCategory` | `category`, `product family` |
| `PeakReadiness` | `peak ready`, `readiness` |
| `OwnerTeam` | `owner`, `responsible team` |

Glossary：

| Term | Meaning |
|---|---|
| `FATP` | Final Assembly and Test |
| `CatalogSKU` | `EL-0001` 至 `EL-1500` 的 unique item key |
| `PlantLineCode` | 准确 plant/line key，例如 `TW-C2-L2-NET` |
| `Peak-ready` | `PeakReadiness` field，不代表 release approval |
| `Freeze` | 10 月 12–14 日 controlled line-change period |

### 任务 4.2 - 更新主 Agent Instructions

添加：

```text
# Peak Ramp and Catalog
- Answer Peak Ramp policy from Peak-Ramp-Playbook.pdf, Line-Execution-Guide.docx,
  and Peak-Ramp-FAQ.docx.
- Use FATP Line Catalog for exact CatalogSKU and PlantLineCode facts.
- Prefer one exact CatalogSKU anchor. For a line question, use the exact
  PlantLineCode as the anchor and return the requested attributes, not an unbounded
  list of all rows in that slice.
- Never list or summarize the whole 1,500-row table in response to a broad request.
- Do not borrow a flag, owner, category, or readiness value from another line.
- If catalog search fails or an anchor is absent, report the source failure honestly.
```

保留 Standard 01 与 Standard 02 的 source rules。

## 练习 5 - 测试 Exact Catalog Anchors

启用 **Show activity map when testing**，每个 prompt 使用新 session。

| Prompt | 预期 |
|---|---|
| `What is CatalogSKU EL-0001 and which PlantLineCode owns it?` | Dataverse exact row |
| `For CatalogSKU EL-1500, return ProductName, PlantLineCode, and OwnerTeam.` | 最后控制行值，不编造 |
| `For exact PlantLineCode TW-C2-L2-NET, what are the ProductCategory and OwnerTeam?` | 该 line anchor slice 的稳定属性 |
| `Which catalog row has CatalogSKU EL-9999?` | 明确报告找不到 configured row |
| `List every FATP catalog row.` | 要求 anchor，不输出 whole table |

在 activity 或 citation 确认来源。Line question 不能切换到其他 plant/line。

## 练习 6 - 限制 Conversational boosting Sources

### 任务 6.1 - 选定 Exact sources

1. 打开 **Topics** > **System** > **Conversational boosting**。
2. 打开 **Create generative answers** node。
3. 在 **Data sources** 开启 **Search only selected sources**。
4. 只选择：
   - `Employee-Leave-and-Benefits-Guide.pdf`
   - `Peak-Ramp-Playbook.pdf`
   - `Line-Execution-Guide.docx`
   - `Peak-Ramp-FAQ.docx`
   - `FATP Line Catalog`
5. 不选择 `NIST ISO and quality management`。
6. Node-level **Web search** 与 Agent-level broad web use 都保持 **Off**。
7. 如有 **Content moderation**，设为 **High**；选择 **Save**。

此 node-level source boundary 不会移除 Agent 其他 generative routes 使用的 named NIST source。

### 任务 6.2 - 测试 Selected-source node

若 UI 有 **Test node**，直接测试；否则使用会路由到 **Conversational boosting** 的 prompt，并检查 activity map。

```text
Using the selected internal sources, what is the Peak Shipment changeover window
and which ProductCategory belongs to CatalogSKU EL-0001?
```

预期：

- date 来自 Peak Ramp document；
- catalog facts 来自 Dataverse row；
- 此 node 不使用 NIST 或 broad web；
- source 可从 citation/activity 看出。

再打开新 general conversation：

```text
According to the configured NIST source, what is ISO 9001 intended to support?
```

确认 restricted internal node 之外，仍能使用 named public NIST source。

## 练习 7 - 发布并在 Teams 验证

1. 确认 **Security** > **Authentication** 仍为 `Authenticate with Microsoft`。
2. 选择 **Publish**。
3. 打开 **Channels** > **Microsoft 365 and Microsoft Teams**。
4. 若只做 Teams，清除不需要的 Microsoft 365 Copilot option。
5. 选择 **Add channel** > **See agent in Teams** > **Add** > **Open**。
6. 在 fresh Teams conversation 测试：

   ```text
   For CatalogSKU EL-0001, what is the PlantLineCode and ProductCategory?
   ```

   ```text
   What are the 12-14 October changeover requirements?
   ```

7. 确认第一题来自 Dataverse，第二题来自 Peak Ramp document。Source 不可用时必须说明，不能替换成其他 line 或编造值。

## 预期结果

| 检查 | 完成 |
|---|---|
| CSV 有 1,500 个 unique `CatalogSKU` rows | [ ] |
| 20 个 `PlantLineCode` 各有 75 rows | [ ] |
| 最后控制行为 `EL-1500` | [ ] |
| `CatalogSKU` 是 Dataverse primary name | [ ] |
| 4 份 internal documents 与 Dataverse 均 Ready | [ ] |
| Restricted node 只选择 internal sources | [ ] |
| General conversation 仍可使用 named NIST source | [ ] |
| Teams 验证完成，table/agent 保留供 Standard 04 使用 | [ ] |

继续 [Standard 04](../../standard-04-workflow-tools/zh-cn/index.md)。
