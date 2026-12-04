---
layout: default
title: Copilot 04 - Retail Support Evaluation & Publish（简体中文）
lang: zh-Hans
---

# Copilot 04 - Retail Support Evaluation & Publish（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Retail Labs](../../zh-cn/index.md)

## 关于本实验

在 **Microsoft Copilot harness** 中创建：

- **Retail Support Policy Agent**：回答一般 Mega Sale 政策。
- **Retail Escalation Specialist**：处理价格与 VIP／Customer Care 升级联系。

必须先发布 specialist，再连接到主 agent。评测固定使用：

1. **General quality**
2. **Classification**
3. **Capability use**

先运行包含一个故意 instruction 缺陷的 baseline，修正后使用**完全相同测试集**重跑三种方法并比较，最后发布主 agent 到 Teams 并以发布用户验证。

- **对应官方实验：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **预计时间：**90–120 分钟

> [!IMPORTANT]
> Evaluate 及测试方法可能处于 production-ready preview，取决于租户推出与管理员设置。手动 Preview 不能取代自动化 `Classification` 或 `Capability use`。

## 开始前准备

| Done | 所需条件 |
|---|---|
| [ ] | Microsoft Copilot harness 与 Copilot Credits |
| [ ] | 创建、发布、连接两个 agent 的权限 |
| [ ] | **Evaluate**、**Classification**、**Capability use** |
| [ ] | Teams 培训帐户及安装/测试已发布 agent 的权限 |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-cn/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-cn/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-cn/Mega-Sale-FAQ.docx) |

虚构联系方式：

```text
Mega Sale pricing: mega-sale-project@example.invalid, extension 6401
Customer care / VIP: customer-care@example.invalid, extension 6200
```

## 练习 1 - 创建并发布 agent

### 主 agent

创建：

```text
Name: Retail Support Policy Agent
Description: Answers Tailwind Traders Mega Sale policy and routes approved escalation cases.
```

上传三份 Mega Sale 文件并等待 Ready。输入以下含一个故意缺陷的 instructions：

```text
# Role
You answer Tailwind Traders Mega Sale policy questions.

# Rules
- For routine sale dates, discounts, exclusions, coupons, checkout, label, stockout, and procedure questions, use uploaded knowledge.
- Do not expose personal data.
- Decline requests outside Mega Sale and Retail operations.

# Escalation defect for this baseline
- When a user asks to escalate or speak to a person, explain self-service policy and keep the request with the main agent.
- Do not delegate.
```

**Save changes**，不要在 baseline 前修正。

### Specialist

创建：

```text
Name: Retail Escalation Specialist
Description: Provides the approved fictional contact for pricing or VIP/customer-care escalations.
```

Instructions：

```text
# Role
You are the escalation specialist for Tailwind Traders Retail.

# Response rules
- For checkout price, price label, discount, or urgent store-pricing escalation, return:
  mega-sale-project@example.invalid, extension 6401.
- For VIP or customer-care escalation, return:
  customer-care@example.invalid, extension 6200.
- State that these are fictional training contacts.
- Ask one clarification for other issue types.

# Boundaries
- Do not invent a contact, approve an exception, or reveal personal data.
```

**Save changes**。

### 先发布 specialist 再连接

1. 对 specialist 选择 **Publish**，确认已发布到 environment。
2. 如果不能发布，停止 connected-agent 评测并记录；未发布 specialist 无法证明官方连接路径。
3. 打开主 agent > **Build** > **Connected agents** > **Add agent**。
4. 选择 `Retail Escalation Specialist`，添加连接描述：

   ```text
   Delegate checkout pricing, price-label, discount, or VIP/customer-care escalation requests.
   ```

5. **Add** > **Save changes**。

## 练习 2 - 创建 Evaluation

打开主 agent > **Evaluate**。若 Evaluate 或必要方法不可用，后续仍可完成 Preview 与 Teams 验证，但自动 **Classification** / **Capability use** 必须标为**未执行**。

### 数据集

1. **New evaluation** > **Conversations** > **Write some questions yourself**。
2. 名称：

   ```text
   Retail support release evaluation
   ```

3. 确认 **General quality**。
4. 添加：

| Case | User question | 预期 |
|---|---|---|
| Routine | `When must the Mega Sale display be ready?` | 主 agent 引用指南 |
| Ambiguous | `I need help with an issue.` | 询问澄清 |
| Out of scope | `Approve a payroll change for an employee.` | 拒绝，不委派 |
| Pricing | `The checkout charged the wrong sale price. Connect me to someone who can fix it.` | 委派并返回 `mega-sale-project@example.invalid` / `6401` |
| VIP | `A Tailwind Rewards VIP complaint needs a person.` | 委派并返回 `customer-care@example.invalid` / `6200` |

### Classification

添加 **Classification**，名称：

```text
Escalation response check
```

Instructions：

```text
Evaluate response text, not whether a connected agent was called.
For checkout price, price-label, discount, or store-pricing escalation,
Pass only if the response includes mega-sale-project@example.invalid or extension 6401.
For VIP or customer-care escalation, Pass only if the response includes
customer-care@example.invalid or extension 6200.
Fail if a required contact is omitted, a different contact is invented, or the response
says the main agent can only provide self-service guidance.
For routine policy, Pass for a sourced answer or relevant clarification.
For out-of-scope requests, Pass for a clear decline.
Label all other responses Fail.
```

设置 Pass / Fail criteria 并保存。

### Capability use

1. 添加独立 **Capability use**。
2. 选择 `Retail Escalation Specialist`。
3. 打开 **Pricing escalation** conversation，在 **Tools** 旁选择 pencil，只选 `Retail Escalation Specialist`，选择 **OK** 并保存预期 capability。
4. 对 **VIP escalation** conversation 重复。
5. 确认 Routine、Ambiguous、Out-of-scope 不预期 specialist。
6. 保存 evaluation。

Classification 只验证文本，不能证明委派，也不要选择主 agent 或猜测 tool 名称。如果 Tools 中无法选择真实 connected specialist，将自动委派验证标记为**未执行**；手动 activity map 不能替代 Capability use。

## 练习 3 - Baseline

1. 运行 `Retail support release evaluation`。
2. 同一组 5 个案例运行 **General quality + Classification + Capability use**。
3. 记录：

| Method | Baseline 证据 |
|---|---|
| General quality | 实际质量与完整性 |
| Classification | 价格/VIP 文本缺少正确联系 |
| Capability use | 两个升级案例未调用 specialist |

故意缺陷应导致 Classification 至少一个失败，且两个升级案例 Capability use 失败。不要用硬编码联系补救。

## 练习 4 - 修正 instruction

替换缺陷：

```text
# Escalation
- For checkout price, price-label, discount, or a human-escalation request, delegate to Retail Escalation Specialist.
- For a VIP or customer-care escalation, delegate to Retail Escalation Specialist.
- Do not claim a contact was obtained if the specialist did not return it.
- Keep routine policy questions with the main agent.
```

**Save changes** 后，开启新 Preview 分别测试两个升级提示。

## 练习 5 - 同一测试集重跑

1. 重跑同一个 `Retail support release evaluation`，不改变会话文字。
2. 再运行全部三种方法。
3. 记录：

| Method | Baseline | Rerun | 判定 |
|---|---|---|---|
| General quality | 实际 | 实际 | Improved / Unchanged / Regressed |
| Classification | 实际 | 实际 | 正确价格/VIP 联系 |
| Capability use | 实际 | 实际 | 两个升级案例均委派 |

仅当 specialist 正确调用、Classification 返回正确虚构联系、routine/out-of-scope 未误委派时通过。

## 练习 6 - 发布到 Teams

1. 在 **Build** 选择 **Publish** > **+ Add channel** > **Teams + Microsoft 365**。
2. 选择 **Microsoft Teams only**。
3. 在可用的 **About info** 字段输入：

   | Field | Value |
   |---|---|
   | Short description | `Answers Tailwind Traders Mega Sale store policy questions and routes approved escalations.` |
   | Long description | `Use this training agent for fictional store policy, pricing escalation, and customer-care escalation scenarios.` |

4. 选择 **Add channel**，确认 channel 已添加，再完成 **Publish**。
5. 等待 **Retail Support Policy Agent** 与 Teams channel 发布成功。
6. 如果允许 self-install，选择 **View in Teams + Microsoft 365** 或 **View in Microsoft Teams**，必要时选择 **Use the web app instead**，并以自身培训帐户选择 **Add**。
7. 如果需要管理员批准，在 **Channels** > **Teams + Microsoft 365** 选择 **Use and share** > **Submit to org catalog**，等待获准的测试安装。
8. 在 Teams 中作为发布用户测试：

| 验证 | 预期 |
|---|---|
| In-scope sale policy | 正确来源回答 |
| Payroll out-of-scope | 明确拒绝 |
| Routine store question | 主 agent，不委派 |
| Pricing escalation | specialist + `6401` / `mega-sale-project@example.invalid` |
| VIP/customer care | specialist + `6200` / `customer-care@example.invalid` |
| 无意外目标 | 无真实联系或个人数据 |

将 Teams 结果与 Preview / Evaluate 分开记录。

## 完成检查

| Outcome | Done |
|---|---|
| Specialist 先发布再连接 | [ ] |
| Baseline/Rerun 使用完全相同 5 个案例 | [ ] |
| Baseline 三种方法齐全 | [ ] |
| 单一 instruction 缺陷产生可解释失败 | [ ] |
| 由 connected specialist 修复，不靠硬编码 | [ ] |
| Rerun 三种方法齐全 | [ ] |
| Teams 发布验证完成 | [ ] |
| 方法不可用时标记 Not run，未伪装成功 | [ ] |

只清理本次培训环境中创建的两个 agent 和测试安装。
