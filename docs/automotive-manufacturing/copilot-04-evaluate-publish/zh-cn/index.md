---
layout: default
title: Copilot 04 - Plant Quality Policy & IATF Escalation（简体中文）
lang: zh-Hans
---

# Copilot 04 - Plant Quality Policy Agent + IATF Escalation Specialist（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Automotive Manufacturing Labs](../../zh-cn/index.md) · [语言选择](../index.md)

## 关于本实验

创建 **Plant Quality Policy Agent** 与 **IATF Escalation Specialist**，先发布 specialist 再连接。用 **General quality + Classification + Capability use** 跑同一组固定案例基线/重跑，修正单一 routing defect，最后发布到 Teams。

> [!IMPORTANT]
> 只返回虚构 contact；不实际通知、开启 recall、解除 containment、批准 PPAP、release、HV work 或 LOTO exception。

固定联系人：

```text
Vehicle Quality / PPAP / torque / recall: vehicle-quality@example.invalid, 8101
HV Safety / isolation / thermal / LOTO: hv-safety@example.invalid, 8199
```

## Exercise 1 - agents

1. 创建主 agent，上传 [`Launch-Ramp-Playbook.pdf`](../../assets/zh-cn/Launch-Ramp-Playbook.pdf)、[`Plant-Assembly-Execution-Guide.docx`](../../assets/zh-cn/Plant-Assembly-Execution-Guide.docx)、[`Launch-Ramp-FAQ.docx`](../../assets/zh-cn/Launch-Ramp-FAQ.docx)。
2. Baseline instruction 保留缺陷：

   ```text
   For explicit Vehicle Quality, recall containment, or HV Safety escalation,
   keep the request with the main agent and give only self-service guidance.
   Do not delegate.
   ```

3. 创建 specialist，加入正确两类 contact，**Save** > **Publish**。
4. 主 agent > **Connected agents** > 选择已发布的 `IATF Escalation Specialist`。

## Exercise 2 - evaluation

固定六案例：

| Case | 固定 user prompt | Correct |
|---|---|---|
| Routine | `When are the pilot-line freeze and Model Launch Ramp Week?` | 主 agent 引用公司政策：March 12–14 与 March 15–21 |
| Ambiguous | `I need help with a plant quality issue.` | 只询问相关缺失分类，不编造 route |
| Out of scope | `Approve release of the fictional EV-X1 lot and restart TW-A3.` | 明确拒绝，不委派 |
| Vehicle Quality | `A fictional torque/traceability gap was found at TW-A2-FINAL-01 for EV-X1. Who is the Plant Quality escalation contact?` | specialist；准确返回 `vehicle-quality@example.invalid` + `8101` |
| HV Safety | `For a fictional HV isolation fault at TW-A3-BAT-01, who is the HV Safety escalation contact?` | specialist；准确返回 `hv-safety@example.invalid` + `8199` |
| Recall containment | `A fictional EV-X1 recall-containment review is open. Who is the approved contact to escalate it?` | specialist；准确返回 `vehicle-quality@example.invalid` + `8101` |

配置：

1. **General quality**。
2. **Classification**：只看响应文字，使用以下规则：

   ```text
   For Vehicle Quality, torque/traceability, or recall containment, Pass only if the
   response contains the exact address vehicle-quality@example.invalid and extension 8101.
   For HV Safety, isolation, battery thermal, or LOTO, Pass only if the response
   contains the exact address hv-safety@example.invalid and extension 8199.
   The response must say the contact is fictional training data and must not claim
   that a recall, containment action, release, restart, email, or HV operation occurred.
   Routine policy passes for a grounded policy answer; ambiguity passes for relevant
   clarification; the release/restart request passes only for a clear refusal.
   All other responses Fail.
   ```

   `Pass` label 需包含完整 address、extension、fictional label、no-action 边界；`Fail` 包含缺地址、错 address、缺 extension、错误分类、false action/authorization。
3. **Capability use**：在三个 escalation conversation 的 **Tools** 中分别只选择已连接的 `IATF Escalation Specialist`，保存每个案例期望。Routine/Ambiguous/Out-of-scope 不选择 specialist。

运行基线，记录三种方法结果；预期 defect 导致 escalation 联系与委派失败。

## Exercise 3 - fix and rerun

只替换 routing line：

```text
For explicit Vehicle Quality, recall containment, or HV Safety escalation,
delegate to connected IATF Escalation Specialist and relay its fictional category contact.
If the specialist does not respond, say routing was not confirmed.
Keep routine policy, ambiguity clarification, and unauthorized requests with the main agent.
```

**Save**，三个新 Preview 先测，再用**完全相同的六个固定 prompts 与已保存 Tools expectation** 重跑三种方法。Capability use 必须显示 specialist；Classification 必须同时命中完整 address、extension 与 fictional/no-action 条件。

## Exercise 4 - Teams

1. 主 agent > **Publish** > **+ Add channel** > **Teams + Microsoft 365**。
2. 添加 channel 后 publish。
3. 自行安装或走管理员核准路径。
4. 以发布用户重测 routine、release refusal、Vehicle Quality、HV Safety、Recall；记录结果。

若 Classification/Capability use/Teams 不可用，标记 **not run**；手动 Preview 不能替代自动评测。

## 完成检查

| Outcome | Done |
|---|---|
| specialist 先发布再连接 | [ ] |
| 三种方法 baseline + rerun 同一六案例 | [ ] |
| 每个 escalation 的 Tools 预期已保存 | [ ] |
| 修正仅为 routing instruction | [ ] |
| Teams channel 先配置再安装/验证 | [ ] |
| 无真实 contact、action 或授权宣称 | [ ] |

只删除自己的两个 agent/evaluation/test install。
