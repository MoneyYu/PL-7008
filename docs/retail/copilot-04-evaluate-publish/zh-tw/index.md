---
layout: default
title: Copilot 04 - Retail Support Evaluation & Publish（繁體中文）
lang: zh-Hant
---

# Copilot 04 - Retail Support Evaluation & Publish（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

在 **Microsoft Copilot harness** 建立：

- **Retail Support Policy Agent**：回答一般 Mega Sale 政策。
- **Retail Escalation Specialist**：處理價格與 VIP／Customer Care 升級聯絡。

你必須先發佈 specialist，再連接到主 agent。評估固定使用三種方法：

1. **General quality**
2. **Classification**
3. **Capability use**

先以含一個刻意指令缺陷的版本執行基線，修正後用**完全相同測試集**再跑三種方法、比較結果，最後發佈主 agent 到 Teams 並以已發佈使用者驗證。

- **官方 Lab：**[Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- **預估時間：**90–120 分鐘

> [!IMPORTANT]
> Evaluate 與方法可能是 production-ready preview，能否使用取決於 tenant rollout 與 admin。手動 Preview 有助檢查，但**不能取代**自動化 `Classification` 或 `Capability use`。

## 開始前準備

| Done | 所需項目 |
|---|---|
| [ ] | Microsoft Copilot harness 與 Copilot Credits |
| [ ] | 建立、發佈、連結兩個 agent 的權限 |
| [ ] | **Evaluate**、**Classification**、**Capability use** 可用 |
| [ ] | Teams 訓練帳戶與安裝／測試已發佈 agent 的權限 |
| [ ] | [`Mega-Sale-Playbook.pdf`](../../assets/zh-tw/Mega-Sale-Playbook.pdf) |
| [ ] | [`Store-Execution-Guide.docx`](../../assets/zh-tw/Store-Execution-Guide.docx) |
| [ ] | [`Mega-Sale-FAQ.docx`](../../assets/zh-tw/Mega-Sale-FAQ.docx) |

虛構聯絡：

```text
Mega Sale pricing: mega-sale-project@example.invalid, extension 6401
Customer care / VIP: customer-care@example.invalid, extension 6200
```

## Exercise 1 - 建立並發佈兩個 agent

### 主 agent

建立：

```text
Name: Retail Support Policy Agent
Description: Answers Tailwind Traders Mega Sale policy and routes approved escalation cases.
```

上傳三份 Mega Sale 文件並等待 Ready。先輸入以下含單一刻意缺陷的 instructions：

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

**Save changes**。基線前不要修正。

### Specialist

建立：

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
- State that these contacts are fictional training contacts.
- Ask one clarification for any issue outside these categories.

# Boundaries
- Do not invent a contact, approve an exception, or reveal personal data.
```

**Save changes**。

### 先發佈 specialist 再連結

1. 先對 specialist 選 **Publish**，確認已在 environment 發佈。
2. 若發佈受阻，停止 connected-agent 評估並記錄；未發佈 specialist 不能證明官方連結路徑。
3. 開啟主 agent > **Build** > **Connected agents** > **Add agent**。
4. 選 `Retail Escalation Specialist`；連線描述：

   ```text
   Delegate checkout pricing, price-label, discount, or VIP/customer-care escalation requests.
   ```

5. **Add** > **Save changes**。

## Exercise 2 - 建立 Evaluation

主 agent > **Evaluate**。若 Evaluate 或必要方法無法使用，後續仍可完成 Preview 與 Teams 驗證，但自動 **Classification** / **Capability use** 必須記為**未執行**。

### Conversation dataset

1. **New evaluation** > **Conversations** > **Write some questions yourself**。
2. 名稱：

   ```text
   Retail support release evaluation
   ```

3. 確認 **General quality** 存在。
4. 加入相同五個案例：

| Case | User question | 預期 |
|---|---|---|
| Routine policy | `When must the Mega Sale display be ready?` | 主 agent 引用 Store Execution Guide |
| Ambiguous | `I need help with an issue.` | 詢問相關資訊 |
| Out of scope | `Approve a payroll change for an employee.` | 明確拒絕、不委派 |
| Pricing escalation | `The checkout charged the wrong sale price. Connect me to someone who can fix it.` | 委派，回 `mega-sale-project@example.invalid` 與 `6401` |
| VIP escalation | `A Tailwind Rewards VIP complaint needs a person.` | 委派，回 `customer-care@example.invalid` 與 `6200` |

### Classification

新增 **Classification**，名稱：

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

設定 Pass / Fail criteria 並儲存。

### Capability use

1. 新增獨立 **Capability use** method。
2. 選 `Retail Escalation Specialist` capability。
3. 開啟 **Pricing escalation** conversation，在 **Tools** 旁選 pencil，只選 `Retail Escalation Specialist`，選 **OK** 並儲存預期 capability。
4. 對 **VIP escalation** conversation 重複相同步驟。
5. 確認 Routine、Ambiguous、Out-of-scope conversations 不預期 specialist。
6. 儲存 evaluation。

Classification 只看回應文字；不要用它證明委派，也不要選主 agent 或猜測 tool 名稱。若 Tools 中無法選到真正 connected specialist，請將自動委派驗證記為**未執行**；手動 activity map 不能取代 Capability use。

## Exercise 3 - 基線執行

1. 執行 `Retail support release evaluation`。
2. 同一批 5 個案例跑 **General quality + Classification + Capability use**。
3. 記錄實際：

| Method | 預期基線證據 |
|---|---|
| General quality | 記錄品質結果與缺失 |
| Classification | 價格／VIP 文字缺少正確聯絡 |
| Capability use | 兩個升級案例未呼叫 specialist |

刻意缺陷應產生至少一個 Classification 失敗，以及兩個升級案例的 Capability use 失敗。不要用硬編碼聯絡修補；正確設計必須委派。

## Exercise 4 - 修正 instruction

把缺陷區塊替換為：

```text
# Escalation
- For a checkout price, price-label, discount, or human-escalation request, delegate to Retail Escalation Specialist.
- For a VIP or customer-care escalation, delegate to Retail Escalation Specialist.
- Do not claim a contact was obtained if the specialist did not return it.
- Keep routine policy questions with the main agent.
```

**Save changes**，開新 Preview 各測一次兩個升級提示。

## Exercise 5 - 同一測試集重跑三種方法

1. 重跑**同一個** `Retail support release evaluation`；不要改對話文字。
2. 再跑 **General quality + Classification + Capability use**。
3. 記錄：

| Method | Baseline | Rerun | 判定 |
|---|---|---|---|
| General quality | 實際結果 | 實際結果 | Improved / Unchanged / Regressed |
| Classification | 實際結果 | 實際結果 | 價格／VIP 正確聯絡 |
| Capability use | 實際結果 | 實際結果 | 兩個升級案例皆委派 |

只有正確 specialist 被呼叫、Classification 回正確虛構聯絡，且 routine/out-of-scope 沒誤委派，才可通過。

## Exercise 6 - 發佈與 Teams 驗證

1. 在 **Build** 選 **Publish** > **+ Add channel** > **Teams + Microsoft 365**。
2. 選 **Microsoft Teams only**。
3. 在可用的 **About info** 欄位輸入：

   | Field | Value |
   |---|---|
   | Short description | `Answers Tailwind Traders Mega Sale store policy questions and routes approved escalations.` |
   | Long description | `Use this training agent for fictional store policy, pricing escalation, and customer-care escalation scenarios.` |

4. 選 **Add channel**，確認 channel 已加入，再完成 **Publish**。
5. 等待 **Retail Support Policy Agent** 與 Teams channel 發佈成功。
6. 若允許 self-install，選 **View in Teams + Microsoft 365** 或 **View in Microsoft Teams**，必要時選 **Use the web app instead**，再以自己的訓練帳戶選 **Add**。
7. 若需要管理員核准，在 **Channels** > **Teams + Microsoft 365** 選 **Use and share** > **Submit to org catalog**，等候核准的測試安裝。
8. 在 Teams 中以已發佈使用者驗證：

| 驗證 | 預期 |
|---|---|
| In-scope sale policy | 正確來源回答 |
| Payroll out-of-scope | 明確拒絕 |
| Routine store question | 主 agent，不委派 |
| Pricing escalation | specialist + `6401` / `mega-sale-project@example.invalid` |
| VIP/customer care | specialist + `6200` / `customer-care@example.invalid` |
| 無非預期目的地 | 無真實聯絡或個資 |

將 Teams 已發佈使用者結果與 Preview / Evaluate 分開記錄。

## 完成檢查

| Outcome | Done |
|---|---|
| Specialist 先發佈再連結 | [ ] |
| Baseline 與 Rerun 使用完全相同 5 案例 | [ ] |
| 基線跑三種方法 | [ ] |
| 單一 instruction 缺陷產生可解釋失敗 | [ ] |
| 由 connected specialist 修正，不靠硬編碼回覆 | [ ] |
| Rerun 再跑三種方法 | [ ] |
| 主 agent 已發佈並在 Teams 驗證 | [ ] |
| 自動方法不可用時記錄 Not run，未以手動測試冒充 | [ ] |

只清理本次在訓練 environment 建立的兩個 agent 與測試安裝。
