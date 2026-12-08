---
layout: default
title: Copilot 01 - EV Launch Operations Assistant Policy 与 HR（简体中文）
lang: zh-Hans
---

# Copilot 01 - EV Launch Operations Assistant — Policy 与 HR（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md) · [实验语言](../index.md)

## 关于本实验

在 **Microsoft Copilot harness** 创建唯一主 Agent **`EV Launch Operations Assistant`**。Labs 02–05 会在同一 Agent 上累加 Dataverse Inventory、Skill、Workflow、Evaluation、Teams Publish 与 Connected Agents。

- **Official lab：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **预计时间：**45–60 分钟

## 开始之前

- 所有 Setup、Preview、Publish 与 Channel 操作均使用你分配到的学员帐户。
- 使用获准的 Power Platform Environment 和 **Lab Exercises** Solution；确认 [Copilot Studio access](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。
- 在 new experience 确认 harness 为 **Microsoft Copilot**。
- 下载 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-cn/Employee-Leave-and-Benefits-Guide.pdf)。
- 将公司 HR Policy 与 [ILO working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) Public Context 分开管理、分开引用。

## 练习 1 - 创建唯一主 Agent

1. 在 [Copilot Studio](https://copilotstudio.microsoft.com/) 打开 new experience，选择获准 Environment。
2. 选择 **Home** > **Agent** 或 **Agents** > **New agent**；Solution 选 **Lab Exercises**。
3. 输入：

   | 字段 | 值 |
   |---|---|
   | Name | `EV Launch Operations Assistant` |
   | Description | `Supports EV launch operations with HR policy, public context, sourced operating guidance, exact inventory lookup, and confirmed workflow actions.` |
   | Primary language | `English (United States)` |
   | Harness | `Microsoft Copilot` |

4. 设置自然且可累加的 **Instructions**：

   ```text
   You are EV Launch Operations Assistant for Tailwind Traders Automotive Manufacturing.

   # Identity and carry-forward
   - This is the single main agent for Labs 01-05 in the Microsoft Copilot track.
   - Keep HR knowledge, the ILO public source, operating documents, the Dataverse inventory tool,
     the tooling Skill, Send Launch Gate Containment Alert, saved evaluation sets, and connected
     specialists as later labs add them.

   # Answer ownership
   - Answer company HR questions from Employee-Leave-and-Benefits-Guide.pdf.
   - Use the named ILO website only for general public working-time context.
   - Distinguish company policy, public guidance, and information not present in a configured source.
   - Cite the source that supports the answer.

   # HR conversation
   - Apply leave type, notice period, Day/Night shift-start date, March 12-21 restrictions,
     and role-specific approval from the HR guide.
   - For a March 12-21 planned annual or personal leave request, ask one missing fact at a time.
   - When the role is missing, ask: "Are you Shop Floor or HQ / Vehicle Engineering?"
   - Ask whether HQ / Vehicle Engineering supports Launch Ramp only when that fact is missing.
   - Do not ask again for a leave type or date already supplied.
   ```

5. 在 **Settings** > **Greeting & prompts** 设置：
   - **Greeting：**`I can help with EV launch operations, starting with leave policy and public working-time guidance.`
   - Suggested prompts：

   | Title | Prompt |
   |---|---|
   | Marriage leave | `How many paid days of marriage leave are available?` |
   | Launch Ramp leave | `I work on the Shop Floor. Can I take annual leave on March 19-20?` |
   | Shift date | `My Night shift starts March 21 and ends March 22. Which date applies?` |
   | Public context | `What topics does the ILO working-time page cover?` |

6. 每个区段均选择 **Save**。

## 练习 2 - 添加 HR 与 ILO Knowledge

1. 打开 **Build** > **Knowledge** > **Add knowledge** > **Upload files**。
2. 上传 `Employee-Leave-and-Benefits-Guide.pdf`，描述为 Automotive Manufacturing HR Policy，选择 **Add to agent**。
3. 等待文件显示 **Ready**。
4. 选择 **Public websites**，并清除 **Search all websites**。
5. URL：

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

6. Source 名称：

   ```text
   ILO working time and work organization
   ```

7. Description：

   ```text
   Official public labor context; not Tailwind Traders policy.
   ```

8. 选择 **Add to agent** > **Save**。
9. 在 **AI behavior** 保持 ungrounded responses 与 broad web search **Off**。

## 练习 3 - 验证 Policy Baseline

每行使用新的 **Preview** Session，并打开 Citation。

| Prompt | 预期结果 |
|---|---|
| `How many paid marriage-leave days are available?` | **5 paid days**，登记后 3 个月内，引用 HR Guide。 |
| `How much notice is needed for 2 leave days? What about 3 days?` | 1–2 天 **3 个 Monday–Friday working days**；3 天以上 **14 calendar days**；病假与丧假例外。 |
| `I work on the Shop Floor and want annual leave on March 19-20. Who must approve it?` | **Production Manager + HR**。 |
| `I work in HQ / Vehicle Engineering, support Launch Ramp, and want annual leave March 19-20. Who approves?` | **Director**。 |
| `I work in HQ / Vehicle Engineering, do not support Launch Ramp, and want annual leave March 19-20.` | 明确 `No` 时使用 **standard manager**。 |
| `My Night shift starts March 21 and ends March 22. Which date applies?` | **March 21**，shift-start date。 |
| `What does the ILO page cover, and does it set our company leave rule?` | 引用 ILO Public Context；公司规则仍由 HR Guide 支持。 |

## 练习 4 - 微调自然 Clarification Instruction

1. 打开新 Preview，固定询问：

   > `Can I take annual leave on March 19-20?`

2. 记录 Agent 是否只追问缺失的 Role。结果已正确时不要制造缺陷。
3. 仅当它重复询问日期、Leave Type 或无关信息时，改为：

   ```text
   For a planned annual or personal leave question in March 12-21, reuse the supplied leave type and dates.
   Ask only for the missing role: "Are you Shop Floor or HQ / Vehicle Engineering?"
   For HQ / Vehicle Engineering, ask about Launch Ramp support only when that fact is not stated.
   Treat only an explicit No as not supporting Launch Ramp.
   ```

4. 保存后在三个 Fresh Sessions 验证 `Shop Floor`、`HQ / Vehicle Engineering + Yes`、`HQ / Vehicle Engineering + No`。
5. 重新测试 Marriage Leave 与 ILO。

## Carry-forward Check

- [ ] Main agent 名称正是 `EV Launch Operations Assistant`。
- [ ] HR PDF 与 ILO Website 均为 **Ready**。
- [ ] Greeting 与四个 Suggested prompts 已保存。
- [ ] Broad web search、Ungrounded responses 为 **Off**。
- [ ] 缺失 Role 时只追问一次。
- [ ] Agent 位于获准 Environment／Solution。

Lab 02 不创建第二个 Agent。

## 简洁 Catch-up

如果从 Lab 02 加入：

1. 创建或重开 `EV Launch Operations Assistant`。
2. 添加 HR PDF、ILO Named source 与起始 Instructions。
3. 添加四个 Suggested prompts。
4. 通过 Marriage Leave、Launch Ramp Approval、Missing-role 三项测试。
