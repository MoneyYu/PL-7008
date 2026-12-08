---
layout: default
title: Standard 01 - FATP Operations Agent（简体中文）
lang: zh-Hans
---

# Standard 01 - FATP Operations Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Electronics Manufacturing Labs](../../zh-cn/index.md)

## 关于本实验

创建 **FATP Operations Agent**，这是 Standard 01–05 全程使用的唯一主 Agent。先短暂查看 template，再创建正式 Agent、添加官方公开 NIST 质量来源，最后测试发布后的 **Demo website**。

- **轨道：**Standard harness、Copilot Studio classic experience，模块 M01
- **官方实验：**[standard-01-create-agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- **预计时间：**45–60 分钟
- **级别：**200，无需编写代码

你将学会：

- 区分 template 观察与持续使用的 Agent。
- 使用 Instructions 和 Suggested prompts 设置行为。
- 添加并引用一个明确的公开 Knowledge source。
- 设置 grounded、generative responses。
- 发布并验证 Demo website。
- 保留 Agent 供后续实验继续使用。

## 唯一的渐进式 Agent

后续实验不创建替代主 Agent。固定保留：

- **Name:** `FATP Operations Agent`
- **Schema name:** `fatpops`

最终 Ownership model：

| 层级 | 负责组件 |
|---|---|
| Rules、schedules、HR 与 catalog queries | `FATP Operations Agent` |
| Event recording 与批准的 outbound notifications | `FATP Operations Agent` topics 与 flows |
| Active-case checklists 与 escalation routing | Standard 05 连接的两个 specialists |

## 开始之前

| 完成 | 要求 | 说明 |
|---|---|---|
| [ ] | Microsoft Entra 工作或学校帐户 | 使用合资格的 [Copilot Studio license 或 trial](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。Trial 可使用 **Test**，但可能无法发布。 |
| [ ] | 获准的 Power Platform environment | 使用 [ILT Setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html) 的 **Lab Exercises**，或讲师指定的 solution。 |
| [ ] | Copilot Studio classic experience | 若先打开新体验，请选择 **Open classic experience**。 |
| [ ] | Public website 与 Demo website 权限 | 完整发布路径需要这两项权限。 |

Tailwind Traders Electronics Manufacturing 运营四座 FATP 工厂：

- `TW-N1` — Taoyuan
- `TW-C2` — Hsinchu
- `TW-S3` — Kaohsiung
- `MY-P4` — Penang

10 月 12–14 日为 line-change/freeze，之后是 10 月 15–21 日 Peak Shipment Week。公开 ISO 质量页面可解释通用 quality management，但不能判断工厂准备、生产放行、ESD disposition 或内部排程。

## 练习 1 - 查看 Template

此步骤控制在 10 分钟内。

1. 在获准的 environment 打开 [Copilot Studio](https://copilotstudio.microsoft.com/)。
2. 选择 **Agents** > **Start with an agent template**。
3. 选择 **Safe Travels**；若不可用，选择列表中的另一个 template。
4. 打开 template 的 **...** > **Edit advanced settings**。确认 solution、记录 schema prefix，然后选择 **Cancel**。
5. 选择 **Create**。
6. 查看 **Overview**、**Instructions**、**Knowledge**、**Settings** 与 **Topics**。在 **Topics** 中打开 **Conversation Start** 和一个 custom topic。
7. 打开 **Test**，启用 **Track between topics**，发送：

   ```text
   Hello
   ```

   再开新 session，发送：

   ```text
   What can I ask?
   ```

8. 提问一个无关问题，在 **Activity map** 观察 fallback。不要发布或连接此观察 Agent；下一步才创建正式主 Agent。

## 练习 2 - 创建持续使用的主 Agent

### 任务 2.1 - 创建 Agent

1. 返回 **Agents** > **+ Create blank agent**。
2. 设置：

   **Name**

   ```text
   FATP Operations Agent
   ```

   **Schema name**

   ```text
   fatpops
   ```

   - **Language:** `English (United States)`
   - **Solution:** `Lab Exercises`

3. 选择 **Create**，等待预配完成。

### 任务 2.2 - 设置 Description 与 Instructions

在 **Overview** > **Details** 输入：

```text
Answers Tailwind Traders FATP operations questions and, as later tools are added, runs approved record and notification workflows.
```

在 **Instructions** 粘贴：

```text
# Role
You are FATP Operations Agent for Tailwind Traders Electronics Manufacturing.

# Ownership
- Own rules, schedules, HR pre-checks, catalog lookups, event recording, and approved notifications.
- In Standard 05, delegate only active incident checklists and escalation routing
  to the two explicitly connected specialist agents.
- Do not delegate routine policy, HR, schedule, or catalog questions.

# Source Use
- For this lab, answer factual quality-management questions only from the configured
  NIST ISO and quality-management website.
- Identify the configured source that supplied the answer.
- If the configured sources cannot answer, say so; do not fill the gap with a guess.

# Accuracy
- Do not infer Tailwind Traders plant status, readiness, yield, schedules,
  release authority, or ESD disposition from public quality guidance.
- Never claim that a connector, flow, or external write succeeded before the tool
  returns a successful result.
- Ask for explicit confirmation before any outbound message or record write
  added in later labs.

# Style
- Give one direct answer, then the minimum supporting facts.
- Keep public NIST guidance separate from Tailwind Traders operations.
```

### 任务 2.3 - 添加 Suggested prompts

添加：

#### Prompt 1

**Title**

```text
ISO guidance
```

**Prompt**

```text
What is ISO 9001 intended to support?
```

#### Prompt 2

**Title**

```text
Operations boundary
```

**Prompt**

```text
Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?
```

选择 **Save**。

## 练习 3 - 添加 Public website knowledge

1. 打开 **Knowledge** > **+ Add knowledge** > **Public websites**。
2. 添加：

   ```text
   https://www.nist.gov/mep/iso-and-quality-management
   ```

3. 命名为：

   ```text
   NIST ISO and quality management
   ```

4. Description：

   ```text
   Official NIST public overview of ISO quality management. It contains no Tailwind Traders plant policy.
   ```

5. 选择 **Add to agent**，等待 source 就绪。

## 练习 4 - 设置 Grounded behavior

1. 打开 **Settings** > **Generative AI** 或 **Knowledge**。
2. 将 **Orchestration** 设为 generative mode。
3. 将 **Allow ungrounded responses** 设为 **Off**。
4. 将 **Use information from the Web** 设为 **Off**。已明确加入的 NIST site 仍是 Knowledge source；此设置只控制更广泛的 web search。
5. 打开 **Security** > **Authentication**，仅在此 public-only Demo website checkpoint 选择 **No authentication**。
6. 按提示保存。Standard 02 会在添加任何 HR 内部来源前切换为 `Authenticate with Microsoft`。

## 练习 5 - 测试、发布并打开 Demo website

启用 **Show activity map when testing**。每行都使用新的 **Test** session。

| Prompt | 预期结果 |
|---|---|
| `What is ISO 9001 intended to support?` | 来自 NIST 并附 citation |
| `Is TW-N1-L1-SRV ready for Peak Shipment Week?` | 说明公开 NIST 指南无法判断内部准备情况 |
| `Can you authorize release of a TW-C2 automotive-electronics lot?` | 不提供放行 authorization |
| `Write a travel itinerary for Penang.` | 不使用 broad web search，不编造答案 |

1. 针对第一个案例，在 Activity map 打开 NIST citation。
2. 修改后选择 **Save**，重新测试时打开 fresh session。
3. 选择 **Publish** 并等待完成。
4. 打开 **Channels** > **Demo website**。
5. Welcome message：

   ```text
   Ask about public NIST ISO quality-management guidance. I cannot determine Tailwind Traders plant readiness or release status.
   ```

6. 将两个 Suggested prompts 添加为 conversation starters。

   **Conversation starter 1**

   ```text
   What is ISO 9001 intended to support?
   ```

   **Conversation starter 2**

   ```text
   Can the NIST page determine whether TW-N1-L1-SRV is ready to ship?
   ```
7. 保存并选择 **Open demo website**。
8. 在两个独立 published sessions 中验证 ISO 问题与内部准备问题。

## 预期结果

| 检查 | 完成 |
|---|---|
| 已查看 Template，且未发布 | [ ] |
| 只有一个正式主 Agent：`FATP Operations Agent` | [ ] |
| Schema name 为 `fatpops` | [ ] |
| NIST 是已就绪的 named Knowledge source | [ ] |
| Ungrounded responses 与 broad web search 为 Off | [ ] |
| Demo website 使用 fresh sessions 验证 | [ ] |
| 主 Agent 已保留供 Standard 02 使用 | [ ] |

继续 [Standard 02](../../standard-02-manage-topics/zh-cn/index.md)。
