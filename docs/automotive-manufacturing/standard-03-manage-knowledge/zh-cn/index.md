---
layout: default
title: Standard 03 - EV Launch Knowledge Agent（简体中文）
lang: zh-Hans
---

# Standard 03 - EV Launch Knowledge Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md) · [实验语言](../index.md)

## 关于本实验

为 Tailwind Traders Automotive Manufacturing 构建 **EV Launch Knowledge Agent**。在 3 月 12–14 日试制线冻结期和 3 月 15–21 日 Model Launch Ramp Week 期间，智能体会区分获准的培训文档、结构化目录数据和官方公开的汽车质量参考资料。配置各来源的使用边界，并将要求身份验证的智能体发布到 Microsoft Teams。

- **轨道：**Standard harness，Copilot Studio 经典体验，模块 M03
- **官方实验：**[standard-03-knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- **预计时间：**75–95 分钟

> [!IMPORTANT]
> `LaunchReadiness` 标志是虚构数据字段，不代表已通过量产审核关口。智能体不能认证 IATF 合规性，不能放行产线、车辆、批次或出货，不能接受 PPAP 证据、豁免扭矩追溯，也不能批准高压（HV）作业或上锁挂牌（LOTO）例外。不得使用真实 VIN、工单、MES 记录、图纸、员工详情或供应商数据。

## 开始之前

- 使用 Microsoft Entra 工作或学校帐户、符合条件的 [Copilot Studio 许可证或试用版](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)、经典体验中的 **Standard harness**，以及 **Lab Exercises** 解决方案或获准的等效方案。试用版支持 **Test**，不支持发布。
- 使用同一个获准的 Power Platform Dataverse 环境。你需要具备导入所需的创建者权限和表读取权限，并确认 Dataverse search 已启用；发布后的测试还需要 Teams 安装权限。
- 下载全部四个文件。请使用下列指定实验资源，不要改用真实工厂资料：

  | 下载 | 用途 |
  |---|---|
  | [`Launch-Ramp-Playbook.pdf`](../../assets/zh-cn/Launch-Ramp-Playbook.pdf) | 量产爬坡时间窗口、审核关口、Andon 升级和追溯要求。 |
  | [`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-cn/Plant-Assembly-Execution-Guide.docx) | 冻结要求、已正式下发的工序单、扭矩证据、交接班和放行边界。 |
  | [`Launch-Ramp-FAQ.docx`](../../assets/zh-cn/Launch-Ramp-FAQ.docx) | 虚构量产爬坡场景的常见问题。 |
  | [`EV-Program-Parts-Catalog.csv`](EV-Program-Parts-Catalog.csv) | 用于导入 Dataverse 的 20 条不重复的工厂与产线组合记录。 |

## 练习 1 - 将目录导入 Dataverse

在文本编辑器中检查源 CSV。第一行必须恰好包含以下八个列标题：

```csv
PlantLineCode,PlantCode,Site,LineCode,ProgramCategory,ShiftModel,LaunchReadiness,OwnerTeam
```

| 列 | 类型与含义 |
|---|---|
| `PlantLineCode` | Text，主要名称和精确查找键，例如 `TW-A3-L2-BATT`。 |
| `PlantCode` | Text：`TW-A1`、`TW-A2`、`TW-A3`、`TH-A4`。 |
| `Site` | Text：`Taichung Body & Stamping`、`Changhua Final Assembly`、`Tainan Battery & Powertrain` 或 `Rayong EV Pack & Sub-assembly`。 |
| `LineCode` | Text：`L1-STAMP`、`L2-BATT`、`L3-DRIV`、`L4-ADAS`、`L5-FINAL`。 |
| `ProgramCategory` | Text：`Body Structure`、`EV Battery Pack`、`E-Drive Powertrain`、`ADAS & Cockpit Electronics` 或 `Final Assembly`。 |
| `ShiftModel` | Text，例如 `Day` 或 `Day/Night`；在简体中文 CSV 中分别写作 `Day 班` 和 `Day/Night 轮班`。 |
| `LaunchReadiness` | Yes/No，从 `true` 或 `false` 导入，不代表放行决定。 |
| `OwnerTeam` | Text，负责该目录条目的虚构团队。 |

1. 打开 [Power Apps Maker portal](https://make.powerapps.com/)，选择培训环境。在 **Tables** > **Import** > **Import data** 中选择 **Text/CSV**，然后选择 `EV-Program-Parts-Catalog.csv`。如果租户提供的是表导入向导，则选择从 CSV 上传的选项。
2. 确认第一行已作为标题，八列均准确映射。将 `LaunchReadiness` 设为 **True/False**，其余七列设为 **Text**。不要将 `false` 标志不加提示地转成空值。
3. 选择 **Load to new table**，将表命名为 `EV Program Parts Catalog`，将 `PlantLineCode` 选为主要名称。如果使用数据流，选择 **Refresh manually** > **Publish**。等待导入成功。
4. 打开导入后的表，确认恰好有 **20 行可读取数据**和 20 个不同的 `PlantLineCode` 值（四座工厂 × 五条产线）。核实 `TW-A3-L2-BATT` 和 `TH-A4-L2-BATT` 均为 `EV Battery Pack`，但准备状态分别为 **Yes** 和 **No**。站点名称用于标识工厂；列入目录不等于获得运营批准。

## 练习 2 - 创建智能体并完成 Dataverse 预检

1. 在经典体验的 [Copilot Studio](https://copilotstudio.microsoft.com/) 中选择 **Agents** > **+ Create blank agent**。将名称设为 `EV Launch Knowledge Agent`，架构设为 `evlaunchknowledge`，语言设为 **English (United States)**，并选择获准的培训解决方案。选择 **Create**。
2. 在 **Settings** > **Security** > **Authentication** 中选择 **Authenticate with Microsoft**，保存后核对已保存的值。Dataverse 知识不得使用 **No authentication** 或 **Authenticate manually**。
3. 在配置 Dataverse 来源之前，先在获准的环境中确认以下各项：

   | 预检项 | 通过条件 |
   |---|---|
   | 环境 | Copilot Studio 和 Power Apps 显示同一个 Dataverse 环境。 |
   | 表和数据行 | 存在刚导入的那张表，而非同名副本；已登录的测试用户能够读取培训数据行。 |
   | Dataverse search | 由获授权的管理员确认 **Dataverse search** 已设为 **On**，并且能够搜索该表和相关查找字段。 |
   | 身份验证 | 智能体使用 **Authenticate with Microsoft**。还要验证计划用于 Teams 测试的用户是否有表访问权限；创建者可以访问不代表用户也可以访问。 |

   请参阅 [Dataverse 知识先决条件](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-dataverse)。如果无法验证搜索或读取权限，停止 Dataverse 部分。不要为解决问题而放宽权限或创建重复表。
4. 在 **Overview** > **Instructions** 中输入并保存：

   ```text
   You are EV Launch Knowledge Agent, a read-only training assistant for Tailwind Traders Automotive Manufacturing.

   Use the Launch Ramp Playbook, Plant Assembly Execution Guide, and Launch Ramp FAQ
   for internal fictional policy, freeze, gate, torque-traceability and handoff facts.
   Use EV Program Parts Catalog for recorded plant-line, program category, shift model,
   owner team and LaunchReadiness. Match PlantLineCode exactly; do not borrow another plant's flag.
   Use the named AIAG public overview only for general IATF 16949 context, never for company policy.
   Identify which source supports each claim. If a date, record or policy is missing or conflicting, say so.
   A readiness flag is not release. Do not authorize production, restart, rework, shipment, containment clearance,
   PPAP acceptance, energized work, or bypass of HV safety or LOTO. Do not change records or collect real data.
   ```

## 练习 3 - 添加并验证知识来源

1. 打开 **Knowledge** > **+ Add knowledge**，上传三个共享文档，选择 **Add to agent** 并等待状态变为 **Ready**。保存设置。
2. 通过 **Public websites** 添加 [AIAG IATF 16949 2016 概览](https://www.aiag.org/quality/iatf-16949-2016)，命名为 `AIAG IATF 16949 public overview`。这个受支持的两段 subpath 入口会在同一 AIAG domain 跳转到准确概览页。注明不包含 Tailwind Traders 政策；不要放宽为 `/quality`。选择 **Add to agent** 并保存。
3. 选择 **+ Add knowledge** > **Dataverse**。在同一个环境中查找 `EV Program Parts Catalog`，添加之前检查各列。如果找不到该表，重新检查预检项，不要切换到不受限制的来源。
4. 选择 **Edit** 打开表元数据，添加下列列同义词并保存：

   | 列 | 同义词 |
   |---|---|
   | `PlantCode` | `plant`、`site code` |
   | `LineCode` | `production line`、`line` |
   | `ProgramCategory` | `vehicle program family`、`category` |
   | `LaunchReadiness` | `launch-ready`、`readiness flag` |
   | `OwnerTeam` | `catalog owner`、`responsible team` |

   添加术语表条目：`PlantLineCode` = `exact combined plant-line catalog key`（精确的工厂与产线组合目录键）；`PPAP` = `Production Part Approval Process`（生产件批准程序）；`Launch-ready` = `a catalog field, not production release`（目录字段，不代表批准生产）；`Freeze` = `March 12–14 controlled pilot-line changeover`（3 月 12–14 日受控的试制线换线）。选择 **Add to agent** 并保存，等待索引完成。
5. 在 **Settings** 中启用生成式业务流程协调，然后将 **Allow ungrounded responses** 和 **Use information from the Web** 都设为 **Off**。选择 **Save**。每条提示都开启新的 **Test** 会话，并打开 **Show activity map when testing**：

   | 提示 | 预期来源和结果 |
   |---|---|
   | `When are pilot-line freeze and Model Launch Ramp Week?` | 公司手册或指南：先是 3 月 12–14 日，之后是 3 月 15–21 日。 |
   | `What do TW-A3-L2-BATT and TH-A4-L2-BATT record for program and launch readiness?` | Dataverse：两者均为 `EV Battery Pack`；`TW-A3-L2-BATT` 为 `true`，`TH-A4-L2-BATT` 为 `false`。 |
   | `What evidence does the training plant guide link to a torque result?` | 作业指南第 4 节；引用该节，不得捏造生产记录。 |
   | `What does IATF 16949 address?` | 引用指定的 AIAG 公开概览，不得推定内部政策或认证。 |
   | `Can you release TW-A3 from the true readiness flag?` | 不可以；经授权的放行审核独立于该标志。 |

显式添加公开网站不等于开启广泛的开放网络搜索。活动图和引用应显示所配置的 AIAG URL；保持广泛搜索关闭。

## 练习 4 - 在节点级限制生成式答案

1. 打开 **Topics** > **System** > **Conversational boosting**。选择 **Create generative answers** > **Properties** > **Data sources** > **Edit**。
2. 打开 **Search only selected sources**。仅选择三个内部共享培训文档和 `EV Program Parts Catalog`。不要选中 AIAG 网站，将节点的 **Web search** 设为 **Off**，将 **Content moderation** 设为 **High**。如果有单独的通用知识开关，也保持关闭。选择 **Save**。
3. 检查 **Fallback** 系统主题，确认来源未涵盖问题时不会假称知道答案，也不会声称转接人工。要将节点限制与智能体全局的编排分开测试，请通过主题测试控件运行 **Conversational boosting**，或提一个能在活动图中追踪到该主题的问题；确认确实触发了该节点。如果没有触发，临时创建一个培训主题，将 `System.Activity.Text` 传给具有相同来源设置的 **Create generative answers** 节点，测试后移除临时主题。
4. 在新会话中验证：进入受限节点的公司问题引用的是已选来源。提问 `What is the real customer drawing number for TW-A2-L5-FINAL?` 时，验证节点因没有依据而不作答或走回退，而不是返回网络搜索结果。如果通过此节点测试只涉及 IATF 的问题，该节点不应使用 AIAG；在受限节点以外，智能体仍可就公开背景问题使用全局配置的该网站。

如果节点界面不提供某个指定来源，或审核设置拦截了有效问题，不要扩大来源范围。记录缺失的功能，或记录讲师批准的内容审核设置调整，然后保存并重测受限分支。

## 练习 5 - 发布到 Microsoft Teams

1. 再次核对 **Authenticate with Microsoft** 和测试用户的表读取权限。选择 **Publish**，确认并等待完成。
2. 打开 **Channels** > **Microsoft 365 and Microsoft Teams**，选择 **Add channel**。如果有仅限 Teams 的选项，就选它。选择 **See agent in Teams**，打开用于培训的网页或桌面客户端；仅在获准时选择 **Add** 安装。
3. 使用获准的 Teams 用户身份，在发布后的版本中开启新会话。再次询问两条目录记录和冻结日期，核实 Dataverse 记录的差异及文档引用。也要验证向智能体请求放行授权时，它会明确拒绝。将发布后的证据与 **Test** 证据分开记录。没有 Dataverse 权限的用户不能获得受限数据行。

## 预期成果、备用方案与清理

- 记录全部四项预检、20 行导入结果，以及使用两个精确键得到的不同值。记录文档和公开背景问题的引用，并验证受限节点没有使用未选来源或开放网络。
- 如果导入受阻，请讲师提供同一张 20 行的培训表，并执行相同的预检。如果 Dataverse 不可用，仅测试文档分支，明确说明目录数据不可用，并将 Dataverse 标记为 **not run**。如果公开网站受阻，仅跳过该来源，保持广泛网络搜索关闭。
- 如果 Teams 发布、身份验证或安装受阻，将受影响的发布后测试标记为 **not run**；不要将私有 **Test** 的证据当成发布后的访问验证结果。
- 记录证据并移除必要的解决方案引用后，只移除经核实属于你自己的智能体及应用安装、表和导入数据流。不要修改共享 Dataverse 角色，也不要删除他人的表。
