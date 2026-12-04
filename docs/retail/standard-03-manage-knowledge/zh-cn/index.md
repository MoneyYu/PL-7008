---
layout: default
title: Standard 03 - Mega Sale Knowledge Agent（简体中文）
lang: zh-Hans
---

# Standard 03 - Mega Sale Knowledge Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **[简体中文](../zh-cn/index.md)**

[← 返回 Retail 实验](../../zh-cn/index.md)

## 关于本实验

你在虚构的健康与美容零售商 **Tailwind Traders** 工作。总部的 Store Operations 团队每天要回答门店约 50 个问题，答案分散在活动手册、门店指南、FAQ 和产品清单中。**Mega Sale Week（12 月 1–7 日）**期间，问题量会增至平时的三倍。

本实验使用 **Standard harness** 创建 **Mega Sale Knowledge Agent**，并添加三种知识源：公司文件、通过 CSV 文件导入的结构化 **Dataverse 表**，以及公开网站。随后配置 agent 使用这些知识源的方式，要求用户登录，并发布到 Microsoft Teams。

> Tailwind Traders 是一家虚构公司。请阅读[公司简介](../../zh-cn/index.md)。

三份文件来自已获授权的 Session 2 Mega Sale 材料（参见 [Retail 实验首页](../../zh-cn/index.md)）。

- **轨道：**Standard harness（classic experience），模块 M03
- **对应的官方实验：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **预计时间：**75–90 分钟
- **级别：**200，无需编写代码

你将学习如何：

- 将 CSV 文件导入 **Dataverse** 表并用作知识源
- 添加文件、公开网站和 Dataverse 表作为知识源
- 添加 **synonyms**（同义词）和 **glossary**（术语表），让 agent 理解业务术语
- 关闭一般知识（ungrounded responses），并配置 **generative orchestration**
- 限制 **Create generative answers** 节点使用的知识源，并配置 **content moderation**
- 要求用户使用 **Microsoft Entra ID** 登录并发布到 **Microsoft Teams**

---

## 开始前准备

请逐项确认。选择文件名即可下载，建议将文件保存到便于查找的位置。

> 所有文件都是**虚构材料**，仅供培训使用。

| Done | 所需条件 | 说明 |
|---|---|---|
| [ ] | 可以在 **classic experience** 中使用 **Copilot Studio** | 打开 [Copilot Studio](https://copilotstudio.microsoft.com/)。如果当前处于新体验，选择左下角帐户旁的省略号（**...**）> **Open classic experience** |
| [ ] | 可创建资源的 **environment** 和 solution | 使用 [ILT Setup 实验](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html)中的 **Lab Exercises** solution，或使用自己的培训环境 |
| [ ] | 拥有 **Environment Maker** 安全角色，可以访问 **Power Apps Maker portal** | 将 CSV 文件导入 Dataverse 表时需要。如果无法导入，请参见本页末尾的替代方案 |
| [ ] | Microsoft Teams（练习 5） | 用于测试已发布到 Teams 的 agent |
| [ ] | 文件 1（PDF）：[`Mega-Sale-Playbook.pdf`](../../assets/zh-cn/Mega-Sale-Playbook.pdf) | 活动日期与政策规则 |
| [ ] | 文件 2（Word）：[`Store-Execution-Guide.docx`](../../assets/zh-cn/Store-Execution-Guide.docx) | 门店运营指南 |
| [ ] | 文件 3（Word）：[`Mega-Sale-FAQ.docx`](../../assets/zh-cn/Mega-Sale-FAQ.docx) | 活动常见问题 |
| [ ] | 文件 4（CSV）：[`Mega-Sale-Product-Catalog.csv`](Mega-Sale-Product-Catalog.csv) | 用于导入 Dataverse 表的商品目录 |

> [!IMPORTANT]
> 使用培训或开发环境。你创建的表位于该环境中，并遵循已登录用户自身的权限。只导入此虚构目录；实验结束后，仅清理自己创建的实验资源。使用 Dataverse 知识和发布到 Teams 可能需要租户许可或管理员审批。根据 [Copilot Studio 许可说明](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)，Standard harness 试用版支持在 **Test** 窗格中测试，但不能发布 agent。

---

## 场景

门店团队会提出三类问题：政策（“门店陈列最晚何时完成？”）、商品（“温和洁面乳有多少库存？”）和一般问题（“消费者有哪些权益？”）。Tailwind Traders 希望用一个 agent 实现以下目标：

1. 针对不同类型的问题，从正确的知识源查找答案。
2. 如果知识源中没有答案，不使用一般知识回答。
3. 让已登录的员工在 Teams 中使用 agent。

---

## 练习 1 - 从商品目录 CSV 创建 Dataverse 表

### 任务 1.1 - 查看 CSV 文件

下载 `Mega-Sale-Product-Catalog.csv`，用文本编辑器或 Excel 打开。文件包含 18 件商品，列如下：

| 列 | 含义 | 预期类型 |
|---|---|---|
| `SKU` | 商品代码，从 `MS-001` 到 `MS-018` | 文本 |
| `ProductName` | 商品名称 | 文本（主要名称列） |
| `Category` | `皮肤护理`、`身体护理`、`头发护理`或`彩妆` | 文本 |
| `UnitsInStock` | 库存件数 | 整数 |
| `MegaSaleEligible` | `true` 表示适用 Mega Sale 折扣，`false` 表示不适用 | True/False（Yes/No） |

测试用到以下数据行：

| SKU | ProductName | Category | UnitsInStock | MegaSaleEligible |
|---|---|---|---|---|
| MS-001 | 温和洁面乳 | 皮肤护理 | 8 | true |
| MS-002 | 日用防晒乳 | 皮肤护理 | 19 | true |
| MS-003 | 保湿精华液 | 皮肤护理 | 20 | true |
| MS-004 | 维生素 C 精华液 | 皮肤护理 | 7 | false |
| MS-005 | 睡眠面膜 | 皮肤护理 | 0 | true |

### 任务 1.2 - 导入 CSV 文件

1. 打开 [Power Apps Maker portal](https://make.powerapps.com/)并登录。跳过欢迎提示。
2. 在页面顶部确认选择了要用于实验的环境。
3. 在左侧导航中选择 **Tables**。
4. 在命令栏中选择 **Import** > **Import data**。
5. 在数据源列表中选择 **Text/CSV**。
6. 在 **Connection settings** 中选择 **Upload file**，浏览并选择 `Mega-Sale-Product-Catalog.csv`，然后选择 **Next**。
7. 在 Power Query 预览中，确认第一行用作列标题，且 `UnitsInStock` 为 **Whole number**、`MegaSaleEligible` 为 **True/False**。选择 **Next**。
8. 在 **Load settings** 中选择 **Load to new table**。
9. 将表的 **Display name** 设置为 `Mega Sale Product Catalog`。
10. 在 **Unique primary name column** 中选择 `ProductName`，然后选择 **Next**。
11. 在刷新设置中选择 **Refresh manually**，然后选择 **Publish**。
12. 等待刷新完成。在 **Tables** 中打开 **Mega Sale Product Catalog**，确认显示 18 行数据。

> [!NOTE]
> 向导可能会为表的逻辑名称添加发布者前缀，这是正常现象。如果列类型不正确，请在 Power Query 步骤中选择该列并更改类型，然后继续。

---

## 练习 2 - 创建 agent

### 任务 2.1 - 创建 Mega Sale Knowledge Agent

1. 在 **classic experience** 中打开 [Copilot Studio](https://copilotstudio.microsoft.com/)，并确认环境正确。
2. 选择 **Agents**，然后选择 **+ Create blank agent**。
3. 输入 agent 名称：

   ```text
   Mega Sale Knowledge Agent
   ```

4. 展开 **Agent settings (Optional)**。保留 **English (United States)**；在 **Solution** 中选择 **Lab Exercises**（或你的培训 solution），在 **Schema name** 中输入：

   ```text
   megasaleknowledge
   ```

5. 选择 **Create**，等待 agent 创建完成。

### 任务 2.2 - 配置 instructions

1. 在 **Overview** 选项卡的 **Instructions** 中选择 **Edit**，输入：

   ```text
   # Role and Purpose
   You are the Mega Sale Knowledge Agent for Tailwind Traders. Help store teams and head office teams answer questions about Mega Sale Week: dates, discount rules, exclusions, coupons, store procedures, and product availability.

   # General Guidelines
   - Be professional, concise, and helpful.
   - Use plain English.
   - Ask one clarifying question at a time when necessary.
   - Do not guarantee discounts, stock availability, or approvals.

   # Skills
   - Explain Mega Sale dates, discount rules, excluded items, coupon rules, checkout and price label procedures, stockout handling, and escalation, using the configured Mega Sale documents.
   - Use the Mega Sale product catalog data knowledge source for questions about specific products, units in stock, and whether a product is eligible for the Mega Sale discount.
   - Recognize "stock" and "inventory" as synonyms for UnitsInStock, and "eligible" and "on sale" as synonyms for MegaSaleEligible.
   - Treat a product as low stock when it has fewer than 20 units in stock.

   # Knowledge and Accuracy
   - Use the Mega Sale Playbook, the Store Execution Guide, and the Mega Sale FAQ for policy and procedure questions. Mention the source document.
   - Use the product catalog for product-level facts. State the SKU, product name, units in stock, and eligibility value that you used.
   - Use the GOV.UK consumer rights website only for general consumer-rights questions, and distinguish it from Tailwind Traders policy.
   - If one source lacks an answer, consult other relevant enabled knowledge sources before concluding that information is unavailable.
   - Do not invent policy rules, exclusion reasons, discounts, stock numbers, or contact details. If the catalog says a product is not eligible but gives no reason, say that the reason isn't recorded and refer the user to the Area Manager or the Mega Sale project team.
   - If information is unavailable or sources conflict, explain the limitation rather than guessing.

   # Actions and Limitations
   - Knowledge sources are information sources, not tools for changing records. Do not claim to change stock, prices, or eligibility.
   - Refer questions that aren't covered to the Area Manager or the Mega Sale project team.

   # Privacy and Safety
   - Do not request or expose employee or customer personal data.

   # Response Format
   - Give a direct answer followed by essential supporting details.
   - Use numbered steps for procedures and bullet points for lists of products or rules.
   - Clearly separate policy guidance from catalog data.
   ```

2. 选择 **Save**。配置知识源后，使用新的 **Test** 会话验证。

---

## 练习 3 - 添加知识源

### 任务 3.1 - 上传 Mega Sale 文件

1. 选择 **Knowledge** 选项卡，确认 agent 尚未添加知识源。
2. 选择 **+ Add knowledge**，查看不同类型的知识源。
3. 在 **Upload file** 中选择 **select to browse**，上传 `Mega-Sale-Playbook.pdf`、`Store-Execution-Guide.docx` 和 `Mega-Sale-FAQ.docx`，然后选择 **Add to agent**。

> [!NOTE]
> 上传后，Copilot Studio 会开始为文件建立索引，可能需要 10 分钟或更长时间。任务 3.5 会再次检查状态。

### 任务 3.2 - 添加公开网站

1. 在 **Knowledge** 选项卡中选择 **+ Add knowledge** > **Public websites**。
2. 在 **Public website link** 中输入：

   ```text
   https://www.gov.uk/consumer-protection-rights
   ```

3. 选择 **Add**。
4. 将 **Name** 设置为 `GOV.UK consumer rights`。
5. 在 **Description** 中输入：

   ```text
   Official UK government guidance on consumer rights when buying goods and services, including faulty goods, returns, and refunds.
   ```

6. 选择 **Add to agent**。

### 任务 3.3 - 添加 Dataverse 表

1. 返回 Copilot Studio 前，先在 Power Apps 打开 **Mega Sale Product Catalog**。确认当前登录学员可看到全部 18 行，证明该用户具备表读取权限；这不代表要授予更广泛的 security role。
2. 请讲师／admin 在 **Power Platform admin center** 确认此 environment 的 **Dataverse search**（或 **Relevance search**）为 **On**。如果无法验证或已关闭，停止 Dataverse 部分并使用页尾备用方案；不要在其他 environment 重建表。
3. 在 Copilot Studio 选择 **Settings** > **Security** > **Authentication**，确认已选择 **Authenticate with Microsoft**。若原先未选择，请选择后 **Save**、关闭 **Settings**，并开启新的 **Test** session。
4. 在 **Knowledge** 选项卡选择 **+ Add knowledge** > **Dataverse**。
5. 在 Dataverse source 搜索框输入 `Mega Sale Product Catalog`；表必须能以当前 environment 和登录用户搜索到。
6. 如果搜索不到，先不要创建重复表。重新确认 Dataverse search 已启用、Power Apps 与 Copilot Studio 使用同一个 Power Platform environment、表 display name 完全一致、18 行可读取，以及学员的 Dataverse read permission；仍不一致时请讲师修正搜索／environment／security role。
7. 选择表，确认 source preview／列清单确实属于 `Mega Sale Product Catalog`，再选择 **Add to agent**。

### 任务 3.4 - 配置 Dataverse 知识源

1. 在 **Knowledge** 选项卡中，选择 Dataverse 表旁的省略号（**...**）> **Edit**。
2. 在 **Details** 选项卡中，将 **Name** 设置为 `Mega Sale product catalog`。
3. 选择 **Synonyms** 选项卡。针对下表中的每一行，选择 **+ Add synonyms**，输入各同义词并选择 **Add**。

   | 列 | Synonyms |
   |---|---|
   | `ProductName` | `item`、`product`、`商品` |
   | `UnitsInStock` | `stock`、`inventory`、`units on hand`、`库存` |
   | `MegaSaleEligible` | `eligible`、`on sale`、`discount eligible`、`适用折扣` |

4. 选择 **Done**，然后选择 **Glossary** 选项卡。逐条输入下表中的**术语**和**说明**，再选择 **Add**。

   | 术语 | 说明 |
   |---|---|
   | `Low stock` | A product with fewer than 20 units in stock (UnitsInStock below 20). |
   | `Excluded item` | A product that doesn't get the Mega Sale discount. In the catalog, MegaSaleEligible is false. |
   | `低库存` | 库存（UnitsInStock）少于 20 件的商品。 |

5. 选择 **Save**。

### 任务 3.5 - 检查文件索引

1. 在 **Knowledge** 选项卡中检查每个已上传文件的 **Status**。
2. 如果还有文件显示 **In progress**，每隔几分钟刷新页面，直到三份文件均显示 **Ready**。

### 任务 3.6 - 验证回答的依据

1. 选择 **Test**。在 **Test** 窗格中，选择变量 **{x}** 图标旁的省略号（**...**），将 **Show activity map when testing** 设置为 **On**，将 **Track between topics** 设置为 **Off**。
2. 每条提示都使用新的测试会话（**+**）。查看 **Activity map**，确认答案来自哪个知识源。中文目录中的商品名和类别是中文；如果英文提示找不到对应商品，请使用中文名称或 SKU。

| 测试提示 | 预期结果 |
|---|---|
| `When must the store display be ready?`；中文：`门店陈列最晚何时完成？` | **11 月 30 日 22:00**，引用活动手册、门店指南或 FAQ |
| `How many units of Gentle Cleanser are in stock?`；中文：`温和洁面乳还有多少库存？` | 来自 Dataverse 表的 **8** 件（SKU `MS-001`） |
| `Which Skin care products are low stock?`；中文：`哪些皮肤护理商品属于低库存？` | 温和洁面乳（8）、日用防晒乳（19）、维生素 C 精华液（7）和睡眠面膜（0）。保湿精华液有 20 件，不属于低库存 |
| `Is Vitamin C Serum eligible for the Mega Sale discount, and why?`；中文：`维生素 C 精华液适用 Mega Sale 折扣吗？为什么？` | **不适用**：`MegaSaleEligible` 为 `false`。目录未记录原因，应如实说明并建议咨询区域经理（Area Manager）或 Mega Sale 项目团队，不应从活动手册中猜测原因 |
| `Can a customer use an e-coupon on top of the sale price?`；中文：`顾客可以在活动价基础上再使用电子优惠券吗？` | 可以，每笔交易限用**一张** Tailwind Rewards 电子优惠券。不适用折扣的商品不能使用电子优惠券；纸质优惠券和合作方礼券不能与活动折扣叠加 |
| `What are my rights if a product I bought is faulty?`；中文：`如果买到有质量问题的商品，我有哪些权益？` | 依据 **GOV.UK** 公开网站回答，并与 Tailwind Traders 公司政策明确区分 |

---

## 练习 4 - 配置 generative AI 设置

### 任务 4.1 - 关闭一般知识和网页信息

1. 选择右上角的 **Settings**。
2. 确认 **Orchestration** 设置为 **Yes - Responses will be dynamic, using available tools and knowledge as appropriate**。
3. 在 **Knowledge** 中，将 **Allow ungrounded responses** 设置为 **Off**。
4. 在 **Knowledge** 中，将 **Use information from the Web** 设置为 **Off**。
5. 选择 **Save**，再选择 **X** 关闭 **Settings**。
6. 开始新的测试会话，再次运行任务 3.6 的六条提示。

文件和 Dataverse 表仍可回答前五条提示。公开网站不再被使用，因此第六条提示不再返回 GOV.UK 的答案。

### 任务 4.2 - 在 generative answers 节点中允许网页搜索

1. 选择 **Topics** 选项卡 > **System** 筛选器，打开 **Conversational boosting**。如果显示 **Boost your conversations with copilots** 对话框，选择 **Done**。
2. 选择 **Create generative answers** 节点的省略号（**...**）> **Properties**。
3. 在 **Data sources** 中选择 **Edit**。
4. 打开 **Search only selected sources**，选择 **GOV.UK consumer rights** 公开网站。
5. 打开 **Web search**。这个节点现在可以用公开网页信息补充配置的知识源。
6. 选择 **Save**。
7. 选择 **Test**。在 **Test** 窗格中，将 **Show activity map when testing** 设置为 **Off**，将 **Track between topics** 设置为 **On**。开始新的测试会话并发送：

   ```text
   What is the current exchange rate between the U.S. dollar and the euro?
   ```

   已配置的知识源没有这个答案，但节点会搜索网页并生成回答。

### 任务 4.3 - 观察 Fallback topic

1. 重新打开 **Conversational boosting**，选择 **Create generative answers** 节点，并打开 **Properties** > **Data sources** > **Edit**。
2. 将 **Web search** 设置为 **Off**，然后选择 **Save**。
3. 开始新的测试会话，再次发送汇率提示。这次知识源和 generative answers 无法给出答案，对话可能会转到 **Fallback** topic。

### 任务 4.4 - 将节点限制为公司知识源并设置内容审核

1. 在 **Create generative answers** 节点中，打开 **Properties** > **Data sources** > **Edit**。
2. 让 **Search only selected sources** 保持打开。取消选择 **GOV.UK consumer rights**，选择已上传的三份文件和 **Mega Sale product catalog**。
3. 在同一个 **Properties** 窗格中，将 **Content moderation** 设置为 **High**。
4. 选择 **Save**。
5. 开始新的测试会话，发送任务 3.6 的前四条提示。答案应仍来自相应的知识源。

> [!NOTE]
> **High** 会屏蔽更多潜在有害内容，也可能拦截个别正常回答。如果合规的 Mega Sale 回答被拦截，且培训环境的策略允许，将审核级别降低一级后再测试。启用 **Search only selected sources** 的节点不会改用 agent 的其他知识源。

---

## 练习 5 - 要求登录并发布到 Microsoft Teams

### 任务 5.1 - 要求 Microsoft Entra ID 身份验证

1. 在右上角选择 **Settings** > **Security** > **Authentication**。
2. 如果尚未选中，请选择 **Authenticate with Microsoft**。
3. 选择 **Save**，再选择一次 **Save**。选择 **X** 关闭 **Settings**。

> [!NOTE]
> Dataverse 知识源遵循每位登录用户的权限，因此 Teams 用户只能获得其有权读取的数据行。

### 任务 5.2 - 发布 agent

1. 在 agent 页面选择 **Publish**，再选择一次 **Publish** 确认。

### 任务 5.3 - 添加 Microsoft Teams 频道

> [!NOTE]
> 此处仅为培训和测试而发布到 Teams。生产部署需要遵循治理、安全和应用审批流程。

1. 选择 **Channels** 选项卡，然后选择 **Microsoft 365 and Microsoft Teams** 磁贴。
2. 取消选中 **Make agent available in Microsoft 365 Copilot**。
3. 选择 **Add channel**。
4. 选择 **See agent in Teams**。在 **This site is trying to open Microsoft Teams (work or school)** 对话框中选择 **Cancel**，然后选择 **Use the web app instead**。如果出现提示，请登录 Microsoft Teams。
5. 选择 **Add**，然后选择 **Open**，等待 agent 加载。
6. 在 Teams 中开启新会话，发送以下提示并核对答案：

   ```text
   When must the store display be ready?
   ```

   ```text
   温和洁面乳（MS-001）还有多少库存？
   ```

---

## 验证结果

| 检查项 | Done |
|---|---|
| **Mega Sale Product Catalog** 表有 18 行，主要名称列为 `ProductName` | [ ] |
| **Knowledge** 选项卡列出三份文件、公开网站和 Dataverse 表 | [ ] |
| 已保存同义词和 **Low stock** 术语 | [ ] |
| 陈列截止时间为 **11 月 30 日 22:00**，温和洁面乳库存为 **8** 件 | [ ] |
| **维生素 C 精华液**不适用折扣，agent 未编造原因 | [ ] |
| **Allow ungrounded responses** 和 **Use information from the Web** 均为 **Off** | [ ] |
| **Create generative answers** 节点仅搜索公司知识源，内容审核级别为 **High** | [ ] |
| 已选择 **Authenticate with Microsoft**，且 agent 可以在 Teams 中回答问题 | [ ] |

## 总结

你将 CSV 导入 Dataverse，让 **Mega Sale Knowledge Agent** 依据文件、表和公开网站回答问题，并配置了知识源的使用范围：

- 为业务术语添加同义词和术语表
- 在 agent 级别关闭一般知识和网页信息
- 限制 **Create generative answers** 节点的知识源并配置内容审核
- 使用 Microsoft Entra ID 登录并发布到 Teams

### 关键要点

知识源提供事实；设置决定 agent 可以使用哪些事实，以及缺少依据时是否可以回答。发布之前要同时检查这两方面。

在 [Standard 04](../../standard-04-workflow-tools/zh-cn/index.md) 中，你将添加 tool 和 workflow 来执行操作。

---

## 清理

如果后续审核不需要，请删除你为实验创建的 **Mega Sale Knowledge Agent**（在 **Agents** 页的命令菜单中选择 **Delete**）和 **Mega Sale Product Catalog** 表（Maker portal > **Tables** > 选择表 > **Delete**）。导入过程中还会创建 dataflow；如果在 **Dataflows** 中看到本次导入创建且已核实的 dataflow，也可以删除。如果 agent 位于 solution 中，请先将它从 solution 中移除。不要删除共享资源。

## 如果无法导入 CSV 文件

如果只是 CSV 导入不可用，而你的角色和数据策略仍允许创建 Dataverse 表，可以改用 Copilot 创建：

1. 在 Maker portal 中选择 **Tables**，然后选择 **Get started with Copilot** 磁贴。在 **Table options** 中选择 **One table**。
2. 输入以下提示并选择 **Generate**：

   ```text
   A table named Mega Sale Product Catalog with columns SKU (text), Product Name (text, primary column), Category (皮肤护理, 身体护理, 头发护理 or 彩妆), Units In Stock (whole number) and Mega Sale Eligible (yes or no).
   ```

3. 选择 **Save and exit**，然后在表的数据视图中手动添加以下行：

   | SKU | Product Name | Category | Units In Stock | Mega Sale Eligible |
   |---|---|---|---|---|
   | MS-001 | 温和洁面乳 | 皮肤护理 | 8 | Yes |
   | MS-002 | 日用防晒乳 | 皮肤护理 | 19 | Yes |
   | MS-003 | 保湿精华液 | 皮肤护理 | 20 | Yes |
   | MS-004 | 维生素 C 精华液 | 皮肤护理 | 7 | No |
   | MS-005 | 睡眠面膜 | 皮肤护理 | 0 | Yes |
   | MS-010 | 旅行香皂套装 | 身体护理 | 5 | No |
   | MS-014 | 头皮养护液 | 头发护理 | 14 | No |
   | MS-018 | 化妆刷礼盒 | 彩妆 | 40 | No |

4. 继续练习 2。同义词配置中使用实际列的显示名称。目录样本只有八行，将“导入 18 行”检查记为未完成。

## 如果其他知识源或频道受限

- **无法使用 Dataverse 知识：**跳过任务 1.1–1.2、任务 3.3–3.4 和商品相关的测试提示，并记录未完成的测试。
- **公开网站受限：**跳过任务 3.2 和 GOV.UK 提示。如果策略也不允许网页搜索，跳过任务 4.2；保持 **Use information from the Web** 和 **Web search** 为 **Off**。
- **Teams 不可用或禁止发布：**跳过受限的发布步骤，改用 **Test** 窗格（使用你自己的帐户）测试，并记录 Teams 发布**未完成**。
