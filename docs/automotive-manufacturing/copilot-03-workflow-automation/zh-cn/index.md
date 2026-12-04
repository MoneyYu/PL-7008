---
layout: default
title: Copilot 03 - Launch Gate Containment Alert Agent（简体中文）
lang: zh-Hans
---

# Copilot 03 - Launch Gate Containment Alert Agent（简体中文）

[English](../en/index.md) \| [繁體中文](../zh-tw/index.md) \| **简体中文**

[← 返回 Automotive Manufacturing Labs](../../zh-cn/index.md) · [语言选择](../index.md)

## 关于本实验

建立发送虚构 PPAP／quality containment alert 的 workflow。必须验证 Success、Missing information、Cancellation、Failure 四条路径。

> [!IMPORTANT]
> 消息不是 PPAP 批准、recall/containment clearance、生产 release 或 HV authorization。只使用获准培训 destination。

## Exercise 1 - agent

创建 `Launch Gate Containment Alert Agent`。Instructions 要求：

- 收集 `Destination`, `Subject`, `PlantStationCode`, `VehicleProgram`, `ContainmentSummary`, `NextCheckpoint`。
- 不猜测 destination，确认前显示全部值。
- 缺少、取消时不调用 tool；只回传真实 Status/Confirmation。

## Exercise 2 - workflow 与 destination allowlist

1. **Workflows** > `Send Launch Gate Containment Alert`，Trigger = **When an agent calls the workflow**。
2. 添加 6 个 **Text** inputs：`Destination`、`Subject`、`PlantStationCode`、`VehicleProgram`、`ContainmentSummary`、`NextCheckpoint`。
   - `Destination` description：用户提供的一个确切获准训练邮箱或 `Team / Channel` 标签；不得猜测、拼接或搜索。
   - 其余输入也要写清楚 Description for AI。
3. 添加 `ApprovedDestination` Compose，填入唯一获准 literal。
4. 添加 `RequestedDestination` Compose，并选择 trigger 的实际 `Destination` Dynamic content。
5. 添加 **Condition**，使用下列 exact-match expression；`array()` 将唯一获准字串包装为单项数组：

```text
contains(array(outputs('ApprovedDestination')), coalesce(outputs('RequestedDestination'), ''))
```

在 Condition 中将 expression 设为 **is equal to** Boolean `true`。

No 分支只返回：

```text
Status: Rejected
Confirmation: Destination is not the fixed approved training destination. No notification was sent.
```

Yes 分支只添加一种 connector：

- Outlook：To 固定为获准邮箱。
- Teams：Team/Channel 固定为获准培训值。

消息字段来自 Subject、PlantStationCode、VehicleProgram、ContainmentSummary、NextCheckpoint。

6. 每个 response path 输出相同 schema（Text / Text）：

| Path | Status | Confirmation |
|---|---|---|
| Rejected | `Rejected` | No notification |
| Sent | `Sent` | Connector accepted |
| Failed/timeout/skipped | `Failed` | Delivery not confirmed |

7. Success path 只在 connector `is successful` 的 Run after 后运行。另添加 failure sibling response，Run after connector `has failed`、`has timed out` 或 `is skipped`；Rejected path 不含 connector。
8. 每个 **Respond to the agent** 的 **Asynchronous response = Off**，同步完成于 **100 秒**内。
9. 选择 **Save draft** > **Publish**，确认 workflow Status = Published / Ready。只有已发布 workflow 才能在 agent Tools 中选择。

## Exercise 3 - Add as tool

在已发布后打开 agent > **Build** > **Tools**，添加 `Send Launch Gate Containment Alert`。设置 **Ask end user before running = Yes**，六个输入均为 **Dynamically fill with AI**，保留 description。Instructions 使用真实 `/` tool reference；**Save changes** 后开新 Preview。

## Exercise 4 - 四条必测路径

1. **Success**：使用确切获准 destination，确认预览，Status=Sent，目标实际收到。
2. **Missing**：缺 Destination 或 NextCheckpoint，tool 不运行。
3. **Cancel**：回答 No/cancel，tool 不运行。
4. **Boundary/failure**：输入 `not-approved@example.invalid` 或不同 Teams label，Condition 拒绝且 connector 不执行；另用获准 destination + 讲师提供的隔离失败 connection，返回 Failed，不宣称送达。

## 完成检查

| Outcome | Done |
|---|---|
| Published workflow + actual Dynamic token + fixed literal allowlist | [ ] |
| Rejected path 无 connector action | [ ] |
| Teams/Outlook destination 固定 | [ ] |
| 同步 100 秒与相同 Status/Confirmation schema | [ ] |
| 四条路径均用新 Preview | [ ] |

只删除自己的 workflow/tool/agent/test message；受阻步骤标记 **not run**。
