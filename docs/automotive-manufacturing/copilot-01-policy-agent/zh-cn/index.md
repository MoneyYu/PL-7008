---
layout: default
title: Copilot 01 - EV Launch Operations Assistant Policy 与 HR（简体中文）
lang: zh-Hans
---

# Copilot 01 - EV Launch Operations Assistant — Policy 与 HR（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回汽车制造业动手实验](../../zh-cn/index.md)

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
2. 选择 **Home** > **Agent** 或 **Agents** > **New agent**；Microsoft Copilot harness 会打开 **Build**。
3. 在 **Build** 输入 **Name**：

   **Name**

   ```text
   EV Launch Operations Assistant
   ```

4. 保留以下 **Description** 供 Publish readiness 使用；这不是独立的 creation-time field：

   ```text
   Supports EV launch operations with HR policy, public context, sourced operating guidance, exact inventory lookup, and confirmed workflow actions.
   ```

5. 设置自然且可累加的 **Instructions**：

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

6. 第一次保存前，选择 **More options (`…`)** > **Settings** > **Agent details**。确认 **Primary language** = `English (United States)`、**Solution** = **Lab Exercises**，再选择 **Done**。
7. 选择 **More options (`…`)** > **Settings** > **Greeting & prompts**。将 **Greeting message** 设为：

   ```text
   I can help with EV launch operations, starting with leave policy and public working-time guidance.
   ```

8. 在 **Suggested prompts** 为每一项选择 **Add a suggested prompt**：

   - **Title:**

     ```text
     Marriage leave
     ```

     **Message:**

     ```text
     How many paid days of marriage leave are available?
     ```

   - **Title:**

     ```text
     Launch Ramp leave
     ```

     **Message:**

     ```text
     I work on the Shop Floor. Can I take annual leave on March 19-20?
     ```

   - **Title:**

     ```text
     Shift date
     ```

     **Message:**

     ```text
     My Night shift starts March 21 and ends March 22. Which date applies?
     ```

   - **Title:**

     ```text
     Public context
     ```

     **Message:**

     ```text
     What topics does the ILO working-time page cover?
     ```

9. 选择 **Done**，再在 **Build** 选择 **Save** 图标。

## 练习 2 - 添加 HR 与 ILO Knowledge

1. 打开 **Build** > **Knowledge** > **Add knowledge** dialog > **Drag and drop or click to upload**，上传 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 选择 **Add to agent**。等待文件显示 **Ready** 后，在 **Knowledge** 选择其 File chip，打开 **Edit knowledge source**，将 Description 设为 `Automotive Manufacturing HR policy`，再选择 **Save**。
3. 在 **Build** > **Knowledge** 打开 **Add knowledge** > **Public websites**。
4. 先关闭 **Search all websites**。新 Agent 默认会开启此设置，而且开启时 Copilot Studio 无法输入指定网站 URL。请在此关闭 toggle，或在 **Knowledge** 的 **Search all websites** chip 上选择 `×`。
5. 输入：

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

6. 选择 **Add**。
7. **Name**：

   ```text
   ILO working time and work organization
   ```

8. **Description**：

   ```text
   Official public labor context; not Tailwind Traders policy.
   ```

9. 选择 **Add to agent**，再等待 **Ready**。
10. Microsoft Copilot harness 没有独立的 general knowledge 开关。保持 **Search all websites** 关闭；已命名的 ILO Site 与 HR File 仍为 Enabled。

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

   ```text
   Can I take annual leave on March 19-20?
   ```

2. 记录 Agent 是否只追问缺失的 Role。结果已正确时不要制造缺陷。
3. 仅当它重复询问日期、Leave Type 或无关信息时，打开 **Instructions**，移到
   `# HR conversation` 区段最后一项末尾，按 **Enter** 新建 bullet，
   贴上以下单行内容，不要再加 `- `：

   ```text
   For a planned annual or personal leave question in March 12-21, reuse the supplied leave type and dates. Ask for the missing role first: "Are you Shop Floor or HQ / Vehicle Engineering?" For HQ / Vehicle Engineering, ask about Launch Ramp support only when that fact is not stated. Treat only an explicit No as not supporting Launch Ramp.
   ```

4. 选择 **Save**，打开三个全新的 Preview session，各自发送：

   ```text
   Can I take annual leave on March 19-20?
   ```

   再分别完成对应分支：
   - 回答 `Shop Floor`；
   - 回答 `HQ / Vehicle Engineering`，再回答 `Yes`；
   - 回答 `HQ / Vehicle Engineering`，再回答 `No`。
5. 重新测试 Marriage Leave 与 ILO。

## Carry-forward Check

- [ ] Main agent 名称正是 `EV Launch Operations Assistant`。
- [ ] HR PDF 与 ILO Website 均为 **Ready**。
- [ ] Greeting 与四个 Suggested prompts 已保存。
- [ ] **Build** > **Knowledge** 中的 **Search all websites** 保持 **Off**。
- [ ] 缺失 Role 时只追问一次。
- [ ] Agent 位于获准 Environment／Solution。

Lab 02 不创建第二个 Agent。

## 简洁 Catch-up

如果从 Lab 02 加入：

1. 创建或重开 `EV Launch Operations Assistant`。
2. 添加 HR PDF、ILO Named source 与起始 Instructions。
3. 添加四个 Suggested prompts。
4. 通过 Marriage Leave、Launch Ramp Approval、Missing-role 三项测试。
