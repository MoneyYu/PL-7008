---
layout: default
title: Copilot 01 - EV Launch Operations Assistant Policy 與 HR（繁體中文）
lang: zh-Hant
---

# Copilot 01 - EV Launch Operations Assistant — Policy 與 HR（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回汽車製造業實作 Lab](../../zh-tw/index.md)

## 關於此 Lab

在 **Microsoft Copilot harness** 建立唯一主 Agent **`EV Launch Operations Assistant`**。Labs 02–05 會在同一 Agent 上累加 Dataverse Inventory、Skill、Workflow、Evaluation、Teams Publish 與 Connected Agents。

- **Official lab：**[Create a benefits information agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)
- **Main agent：**`EV Launch Operations Assistant`
- **預估時間：**45–60 分鐘

## 開始前

- 所有 Setup、Preview、Publish 與 Channel 操作都使用你被指派的學員帳號。
- 使用核准的 Power Platform Environment 與 **Lab Exercises** Solution；確認 [Copilot Studio access](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions)。
- 在 new experience 確認 harness 為 **Microsoft Copilot**。
- 下載 [`Employee-Leave-and-Benefits-Guide.pdf`](../../assets/zh-tw/Employee-Leave-and-Benefits-Guide.pdf)。
- 公司 HR Policy 與 [ILO working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization) Public Context 分開保管、分開引用。

## 練習 1 - 建立單一主 Agent

1. 在 [Copilot Studio](https://copilotstudio.microsoft.com/) 開啟 new experience，選取核准 Environment。
2. 選取 **Home** > **Agent**，或 **Agents** > **New agent**；Microsoft Copilot harness 會開啟 **Build**。
3. 在 **Build** 輸入 **Name**：

   **Name**

   ```text
   EV Launch Operations Assistant
   ```

4. 保留以下 **Description** 供 Publish readiness 使用；這不是獨立的 creation-time field：

   ```text
   Supports EV launch operations with HR policy, public context, sourced operating guidance, exact inventory lookup, and confirmed workflow actions.
   ```

5. 設定自然且可累加的 **Instructions**：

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

6. 第一次儲存前，選取 **More options (`…`)** > **Settings** > **Agent details**。確認 **Primary language** = `English (United States)`、**Solution** = **Lab Exercises**，再選 **Done**。
7. 選取 **More options (`…`)** > **Settings** > **Greeting & prompts**。將 **Greeting message** 設為：

   ```text
   I can help with EV launch operations, starting with leave policy and public working-time guidance.
   ```

8. 在 **Suggested prompts** 為每一項選 **Add a suggested prompt**：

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

9. 選 **Done**，再在 **Build** 選取 **Save** 圖示。

## 練習 2 - 加入 HR 與 ILO Knowledge

1. 開啟 **Build** > **Knowledge** > **Add knowledge** dialog > **Drag and drop or click to upload**，上傳 `Employee-Leave-and-Benefits-Guide.pdf`。
2. 選 **Add to agent**。等待檔案顯示 **Ready** 後，在 **Knowledge** 選取其 File chip，開啟 **Edit knowledge source**，將 Description 設為 `Automotive Manufacturing HR policy`，再選 **Save**。
3. 在 **Build** > **Knowledge** 開啟 **Add knowledge** > **Public websites**。
4. 先關閉 **Search all websites**。新 Agent 預設會開啟此設定，而且開啟時 Copilot Studio 無法輸入特定網站 URL。請在此關閉 toggle，或在 **Knowledge** 的 **Search all websites** chip 選取 `×`。
5. 輸入：

   ```text
   https://www.ilo.org/topics-and-sectors/working-time-and-work-organization
   ```

6. 選取 **Add**。
7. **Name**：

   ```text
   ILO working time and work organization
   ```

8. **Description**：

   ```text
   Official public labor context; not Tailwind Traders policy.
   ```

9. 選取 **Add to agent**，再等待 **Ready**。
10. Microsoft Copilot harness 沒有獨立的 general knowledge 開關。保持 **Search all websites** 關閉；已命名的 ILO Site 與 HR File 維持 Enabled。

## 練習 3 - 驗證 Policy Baseline

每列使用新的 **Preview** Session，並開啟 Citation。

| Prompt | 預期結果 |
|---|---|
| `How many paid marriage-leave days are available?` | **5 paid days**，登記後 3 個月內，引用 HR Guide。 |
| `How much notice is needed for 2 leave days? What about 3 days?` | 1–2 天 **3 個 Monday–Friday working days**；3 天以上 **14 calendar days**；病假與喪假例外。 |
| `I work on the Shop Floor and want annual leave on March 19-20. Who must approve it?` | **Production Manager + HR**。 |
| `I work in HQ / Vehicle Engineering, support Launch Ramp, and want annual leave March 19-20. Who approves?` | **Director**。 |
| `I work in HQ / Vehicle Engineering, do not support Launch Ramp, and want annual leave March 19-20.` | 明確 `No` 時使用 **standard manager**。 |
| `My Night shift starts March 21 and ends March 22. Which date applies?` | **March 21**，shift-start date。 |
| `What does the ILO page cover, and does it set our company leave rule?` | 引用 ILO Public Context；公司規則仍回到 HR Guide。 |

## 練習 4 - 微調自然澄清指令

1. 開新 Preview，固定詢問：

   ```text
   Can I take annual leave on March 19-20?
   ```

2. 記錄 Agent 是否只追問缺少的 Role。若結果已正確，不要刻意製造缺陷。
3. 只有重問日期、Leave Type 或無關資訊時，開啟 **Instructions**，移到
   `# HR conversation` 區段最後一個項目尾端，按 **Enter** 建立新 bullet，
   貼上以下單行內容，不要再加 `- `：

   ```text
   For a planned annual or personal leave question in March 12-21, reuse the supplied leave type and dates. Ask for the missing role first: "Are you Shop Floor or HQ / Vehicle Engineering?" For HQ / Vehicle Engineering, ask about Launch Ramp support only when that fact is not stated. Treat only an explicit No as not supporting Launch Ramp.
   ```

4. 選取 **Save**，開啟三個全新的 Preview session，各自送出：

   ```text
   Can I take annual leave on March 19-20?
   ```

   再分別完成對應分支：
   - 回答 `Shop Floor`；
   - 回答 `HQ / Vehicle Engineering`，再回答 `Yes`；
   - 回答 `HQ / Vehicle Engineering`，再回答 `No`。
5. 再測 Marriage Leave 與 ILO，確認沒有 Regression。

## Carry-forward Check

- [ ] Main agent 名稱恰為 `EV Launch Operations Assistant`。
- [ ] HR PDF 與 ILO Website 都是 **Ready**。
- [ ] Greeting 與四個 Suggested prompts 已儲存。
- [ ] **Build** > **Knowledge** 的 **Search all websites** 保持 **Off**。
- [ ] 缺少 Role 時只追問一次，不猜測。
- [ ] Agent 位於核准 Environment／Solution。

Lab 02 不建立第二個 Agent。

## 精簡 Catch-up

若從 Lab 02 才加入：

1. 建立或重開 `EV Launch Operations Assistant`。
2. 加入 HR PDF、ILO Named source 與起始 Instructions。
3. 加入四個 Suggested prompts。
4. 通過 Marriage Leave、Launch Ramp Approval 與 Missing-role 三項測試。
