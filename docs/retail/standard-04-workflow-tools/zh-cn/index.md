---
layout: default
title: Standard 04 - Mega Sale Issue & Operations Agent（简体中文）
lang: zh-Hans
---

# Standard 04 - Mega Sale Issue & Operations Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

**Mega Sale Week** 期间，门店通过电话与聊天上报库存、结账、标签和客户问题。Store Operations 需要一致的必填字段、确定的优先级，以及受控的通知和追踪。

本实验使用 **Standard harness（classic experience）** 扩展已获授权的 `Report a store issue` 场景，并创建两个 workflow：

1. **Notify Mega Sale Operations**：由 generative orchestration 选择为 agent tool。
2. **Write Store Issue**：在用户确认后由 topic 显式调用，写入 OneDrive Excel。

- **轨道：**Standard harness，M04
- **官方实验：**[Use workflows as tools with the standard harness](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- **预计时间：**90–120 分钟
- **级别：**200

你将练习固定问题采集、Power Fx 规则、同步 `Respond to the agent`、agent tool、topic 内 `Custom value`、Text / Number / Boolean 参数，以及 Excel Online (Business) 表操作。

> [!IMPORTANT]
> 只使用培训或开发环境。门店、商品、联系方式和报告均为虚构内容。通知只可发到获准的培训 Teams channel、自身测试邮箱或 `example.invalid`，不可连接生产运营 channel 或邮箱。

## 开始前准备

| Done | 所需条件 | 用途 |
|---|---|---|
| [ ] | **Copilot Studio classic experience** | 打开 [Copilot Studio](https://copilotstudio.microsoft.com/) |
| [ ] | **Lab Exercises** solution 或获准培训 solution | 保存 agent 与 workflow |
| [ ] | [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) | 含 `StoreIssuesTable` 的 OneDrive 工作簿 |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-cn/Mega-Sale-Playbook.pdf) | 促销政策 knowledge |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-cn/Store-Execution-Guide.docx) | 门店流程 knowledge |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-cn/Mega-Sale-FAQ.docx) | FAQ knowledge |
| [ ] | OneDrive for Business 与 Excel Online (Business) | Workflow 2 |
| [ ] | 培训 Teams channel 或 Outlook 邮箱 | 验证通知 |

如策略阻止 connector，不要绕过。保留聊天结果，并将受限步骤标记为**未执行**。

---

## 练习 1 - 创建并 grounding agent

1. 在 classic experience 中打开 Copilot Studio，确认培训 environment。
2. 选择 **Agents** > **+ Create blank agent**，使用：

   ```text
   Name: Mega Sale Issue & Operations Agent
   Schema name: megasaleops
   Solution: Lab Exercises
   Language: English (United States)
   ```

3. 在 **Overview** > **Instructions** 输入：

   ```text
   # Role
   You are Tailwind Traders' Mega Sale operations assistant.

   # What you do
   - Answer policy questions only from uploaded Mega Sale documents.
   - Use "Report a store issue" for store reports.
   - Collect store code, issue type, product, and details.
   - Use /Notify Mega Sale Operations when requested or Priority is Urgent.
   - Never claim notification or tracker success before the tool returns success.

   # Boundaries
   - Do not guess, expose personal data, or send to production destinations.
   ```

4. 选择 **Save**，开始新的 **Test** 对话。
5. 在 **Knowledge** 上传三份文件，等待全部 **Ready**，关闭 **Allow ungrounded responses**。
6. 保存并重新测试：

   ```text
   Which items are excluded from the sale discount?
   ```

预期：答案来自已上传文件并标示来源。

---

## 练习 2 - Report a store issue

1. 打开 **Topics** > **+ Add a topic** > **From blank**。
2. 设置：

   ```text
   Name: Report a store issue
   Description: Use when a store employee reports stockout, price label, checkout discount, or complaint issues.
   ```

3. 添加消息：

   ```text
   I can help report this store issue. I need four details.
   ```

4. 依次采集：

| 问题 | Identify | Variable |
|---|---|---|
| `What is your store code? (for example, S012)` | User's entire response | `StoreCode` |
| `What type of issue is it?` | Multiple choice：`Out of stock`、`Price label error`、`Discount not applied at checkout`、`Customer complaint`、`Other` | `IssueType` |
| `Which product is affected? Enter the product name, or N/A.` | User's entire response | `ProductName` |
| `Describe the issue in one or two sentences.` | User's entire response | `IssueDetails` |

删除自动生成的 Condition。添加 `ReportID`：

```powerfx
"MS-" & Text(Now(), "mmdd-hhmmss")
```

将 `Priority` 初始化为 `Standard`，添加条件：

```powerfx
Or(
  Text(Topic.IssueType) = "Price label error",
  Text(Topic.IssueType) = "Discount not applied at checkout"
)
```

条件为真时设为 `Urgent`，并输出：

```text
This issue is urgent because it can change the price a customer pays.
```

最后发送：

```text
Your report is ready.
Report ID: {Topic.ReportID}
Priority: {Topic.Priority}
Store: {Topic.StoreCode}
Issue type: {Topic.IssueType}
Product: {Topic.ProductName}
Details: {Topic.IssueDetails}
```

选择 **Save**；在新会话测试 `S012`、`Discount not applied at checkout`、`HydraGlow Hydrating Toner 200ml`。预期：ID 以 `MS-` 开头，Priority 为 **Urgent**。

---

## 练习 3 - 可选 Office 365 Outlook 直连工具

1. 打开 **Tools** > **Add a tool**。
2. 选择 **Office 365 Outlook** > **Send an email (V2)**。
3. 使用获准的培训连接，将 **When this tool may be used** 设为 **Only when referenced by topics or agents**。
4. 在 topic 添加两个 **Set a variable value** node，分别使用 `Global.EmailSubject` 与 `Global.EmailBody`。打开 **Variable properties**，将 **Usage** 设为 **Global**、**To value** 设为 **Formula**。以下 code block 只包含可直接粘贴到 Formula 字段的右侧 expression；不要把 `Global.Name =` 一并粘贴。

```powerfx
"[Store Issue] " & Topic.ReportID & " - " & Topic.Priority &
" - Store " & Topic.StoreCode
```

```powerfx
"<p>A new store issue has been reported.</p>" &
"<p><b>Report ID:</b> " & Topic.ReportID & "<br>" &
"<b>Priority:</b> " & Topic.Priority & "<br>" &
"<b>Store:</b> " & Topic.StoreCode & "<br>" &
"<b>Issue type:</b> " & Text(Topic.IssueType) & "<br>" &
"<b>Product:</b> " & Topic.ProductName & "<br>" &
"<b>Details:</b> " & Topic.IssueDetails & "</p>"
```

5. 映射 To、Subject、Body；选择 **Save**，并只在真实获准发送后宣告成功。

若 Outlook 不可用，保留聊天摘要并标记步骤为**未执行**。

---

## 练习 4 - Workflow 1：Agent Tool 通知

1. **Tools** > **+ Add a tool** > **Agent flow**。
2. 确认：

   ```text
   When an agent calls the flow
   -> (notification action)
   -> Respond to the agent
   ```

3. Trigger 输入：

| Input | Type |
|---|---|
| `ReportID` | Text |
| `StoreCode` | Text |
| `Priority` | Text |
| `Summary` | Text |
| `NeedsFollowUp` | Boolean |
| `EstimatedImpact` | Number |

4. 命名：

   ```text
   Notify Mega Sale Operations
   ```

5. 添加 **Microsoft Teams > Post message in a chat or channel**，只选择获准培训 channel。
6. Message：

   ```text
   {ReportID} | {Priority} | Store {StoreCode}
   {Summary}
   Follow-up required: {NeedsFollowUp}
   Estimated impact: {EstimatedImpact}
   ```

7. **Respond to the agent** 添加 Text output `NotificationResult`：

   ```text
   The issue notification was sent to the approved training channel.
   ```

8. **Save draft** > **Publish**，确认 **Ready**。workflow 必须同步并在 100 秒响应限制内完成。

9. Agent > **Tools** 添加该 flow：

| Setting | Value |
|---|---|
| When this tool may be used | Agent may use this tool at any time |
| Ask the end user before running | Yes |
| Inputs > Fill using | Dynamically fill with AI |
| After running | Write the response with generative AI |

10. 在 Instructions 用 `/` 插入真实工具引用：

```text
Use /Notify Mega Sale Operations after a complete report when notification
is requested or Priority is Urgent. Ask before running.
```

11. **Save**，新建 Test session，检查 activity map。只有获准 channel 收到消息才算成功。

---

## 练习 5 - Workflow 2：Topic 写入 Excel

1. 将 [`Store-Issues-Tracker.xlsx`](Store-Issues-Tracker.xlsx) 上传 OneDrive。
2. 确认 worksheet `StoreIssues`、table `StoreIssuesTable` 和九个列。
3. 创建名为 `Write Store Issue` 的 **Agent flow**。
4. Trigger 输入：

| Input | Type |
|---|---|
| `ReportID` | Text |
| `StoreCode` | Text |
| `IssueType` | Text |
| `ProductName` | Text |
| `Priority` | Text |
| `Details` | Text |
| `UserConfirmed` | Boolean |
| `EstimatedUnits` | Number |

5. 添加两个 **Initialize variable**：
   - String `TrackerResult`，初始值为空
   - String `Validation`，初始值为空
6. 添加 Condition：`UserConfirmed = true`。
7. 在 **No** branch，将 `TrackerResult` 设为 `The report was not written because the user did not confirm.`、`Validation` 设为 `No row was added.`；不要添加 Excel action。
8. 在 **Yes** branch 添加 **Excel Online (Business) > Add a row into a table**，选择 OneDrive、上传的工作簿、`StoreIssuesTable`，并映射输入；额外设置：

| Column | Value |
|---|---|
| CreatedAt | `utcNow()` |
| OwnerEmail | `retail-ops@example.invalid` |
| Status | `Open` |

9. Excel 成功后，将 `TrackerResult` 设为 `The confirmed report was added to StoreIssuesTable.`、`Validation` 设为 `One row was added.`。
10. 两个 branch 汇合后，在现有 **Respond to the agent** 添加 Text outputs：
   - `TrackerResult` = `TrackerResult` variable
   - `Validation` = `Validation` variable
11. **Save draft** > **Publish**。Yes / No branch 现在都会返回已填值，No branch 不会暗示已写入。

### 先创建 topic values 再注册 tool

1. 打开 `Report a store issue`，在摘要后添加 Boolean 问题：

   ```text
   Would you like me to add this report to the training issue tracker?
   ```

2. 保存为 `UserConfirmed`；再添加 Number 问题并保存为 `EstimatedUnits`：

```text
How many units might be affected? Enter 0 if unknown.
```

3. **Save**。此时所有 report 字段、`UserConfirmed`、`EstimatedUnits` 都已在 tool 注册/binding 前存在。

### 注册并在 topic action 绑定 tool

1. Agent > **Tools** 添加 `Write Store Issue`。
2. **When this tool may be used** = **Only when referenced by topics or agents**；**Ask the end user before running** = **No**（topic 已显式确认）。
3. **Save**。
4. 回到 topic，在两个新问题后选择 **+** > **Add a tool** > `Write Store Issue`。
5. 在 topic action 中绑定并确保值在问题完成后解析：

| Tool input | Source |
|---|---|
| `ReportID` | `Topic.ReportID` |
| `StoreCode` | `Topic.StoreCode` |
| `IssueType` | `Text(Topic.IssueType)` |
| `ProductName` | `Topic.ProductName` |
| `Priority` | `Topic.Priority` |
| `Details` | `Topic.IssueDetails` |
| `UserConfirmed` | `Topic.UserConfirmed` |
| `EstimatedUnits` | `Topic.EstimatedUnits` |

6. Workflow Tool 仅支持 String/Text、Number、Boolean。
7. 在 tool action 的 **Outputs**，把 `TrackerResult` 保存为 `Topic.TrackerResult`、`Validation` 保存为 `Topic.TrackerValidation`。
8. 最后添加 **Message**：

   ```text
   {Topic.TrackerResult}
   {Topic.TrackerValidation}
   ```

9. **Save**；分别以 Yes / No 新建 session 测试。Yes 只增加一行且 final message 使用成功 output；No 不增加，final message 使用 No-branch output。

---

## 练习 6 - 验证

| 测试 | 预期 |
|---|---|
| Discount not applied at checkout | `Urgent`，确认后可运行通知 flow |
| Price label error | `Urgent` |
| Out of stock | `Standard` |
| Tracker = No | 不新增 Excel 行，不宣告成功 |
| Tracker = Yes | 仅新增一行，字段完整 |
| 仅知识问答 | 不运行 workflow，引用文件 |
| connector 受阻 | 只保留聊天摘要并记录未验证 |

用 **Track between topics** 检查 Topic → Workflow；用 activity map 检查生成式工具调用。

## 完成检查

| Outcome | Done |
|---|---|
| 收集四个字段并生成 `MS-` ID | [ ] |
| 价格/折扣问题为 Urgent，其余为 Standard | [ ] |
| 比较 Outlook 直连与可重用 Agent Flow | [ ] |
| Agent Tool 同步响应 | [ ] |
| Topic 使用 Custom values 传递 Text/Number/Boolean | [ ] |
| Yes 写一行，No 不写 | [ ] |
| 不把被阻止的集成误报为成功 | [ ] |

## 清理

仅删除本次培训建立的两个 workflow、tool reference、OneDrive 测试工作簿和 lab agent。使用精确名称或 ID，不得删除共享或生产资源。
