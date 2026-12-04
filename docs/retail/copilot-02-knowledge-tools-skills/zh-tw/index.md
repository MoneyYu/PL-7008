---
layout: default
title: Copilot 02 - Store Equipment & Display Advisor（繁體中文）
lang: zh-Hant
---

# Copilot 02 - Store Equipment & Display Advisor（繁體中文）

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回 Retail Labs](../../zh-tw/index.md)

## 關於本 Lab

你將使用 **Microsoft Copilot harness** 建立 **Store Equipment & Display Advisor**，整合：

- `Store-Equipment-Policy.pdf` 政策 knowledge
- SharePoint 訓練清單中的現行設備庫存
- SharePoint **Get items** tool
- `store-equipment-recommendation-skill.zip`

你會比較窄需求與廣義門市設備需求，並以觀察到的 Skill 未觸發現象為依據，調整 Skill description 後重新測試。

- **官方 Lab：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **預估時間：**75–90 分鐘
- **等級：**200

> [!IMPORTANT]
> SharePoint site、清單、政策、庫存與 Skill 都是虛構訓練資源。請只使用核准的訓練 site，不可讀取正式設備清單。

## 開始前準備

| Done | 所需項目 |
|---|---|
| [ ] | Microsoft Copilot Studio 新體驗與 Copilot Credits |
| [ ] | 可建立／讀取 list 的訓練 SharePoint site |
| [ ] | SharePoint **Get items** connector 權限 |
| [ ] | Skill 上傳權限 |
| [ ] | [`Store-Equipment-Policy.pdf`](Store-Equipment-Policy.pdf) |
| [ ] | [`Store-Equipment-Inventory.csv`](Store-Equipment-Inventory.csv) |
| [ ] | [`store-equipment-recommendation-skill.zip`](store-equipment-recommendation-skill.zip) |

SharePoint 或 connector 若被封鎖，不要繞過；保留只依政策的 Preview 結果，並將即時庫存步驟記為**未執行**。

## Exercise 1 - 建立 SharePoint 庫存

1. 開啟 [Microsoft 365](https://www.microsoft365.com/) > **SharePoint**，進入核准的訓練 site。
2. **New** > **List** > **From CSV**，上傳 `Store-Equipment-Inventory.csv`。
3. List 名稱：

   ```text
   Store Equipment Inventory
   ```

4. 欄位型別：

| Column | Type |
|---|---|
| `EquipmentID` | Single line of text |
| `EquipmentName` | Single line of text |
| `EquipmentType` | Single line of text |
| `Location` | Single line of text |
| `UnitsAvailable` | Number |
| `ManagerApprovalRequired` | Yes/No |
| `AccessibilityNotes` | Multiple lines of text |

5. 建立後確認 8 筆，並記下精確 site URL 與 list 名稱。
6. 檢查：`S101` 的 `EQ-002` 庫存為 0；`EQ-003` 庫存為 2 且需核准；`S103` 的 `EQ-006` 庫存為 0。

## Exercise 2 - 建立 agent 與 policy knowledge

1. 建立：

   ```text
   Name: Store Equipment & Display Advisor
   Description: Recommends approved Tailwind Traders store equipment using policy and current training inventory.
   ```

2. 在 **Instructions** 輸入：

   ```text
   # Role
   You are the Tailwind Traders Store Equipment & Display Advisor.

   # What you do
   - Use the Store Equipment Policy for approved use, accessibility, and approval rules.
   - Use the Get store equipment inventory tool for current location and availability.
   - Match Location and keep only UnitsAvailable > 0.
   - State required manager approval.
   - Ask only for missing store, need, scenario, accessibility, or approval context.

   # Boundaries
   - Never assume inventory or approval.
   - Never reserve, order, purchase, or promise delivery.
   - If evidence conflicts or no option exists, explain and escalate to the store manager.
   ```

3. **Save changes**。
4. **Knowledge** 上傳 `Store-Equipment-Policy.pdf`，等待 Ready，儲存後開新 Preview。
5. 測試：

   ```text
   Which store equipment requires manager approval?
   ```

預期：無障礙結帳架、行動刷卡機及用電陳列設備，且回答引用政策。

## Exercise 3 - 新增 SharePoint Get items

1. **Build** > **Tools** > **Add a tool** > **Connectors** > **SharePoint** > **Get items**。
2. 選核准的 connection；僅在看過 consent 後建立新連線。
3. Tool 名稱：

   ```text
   Get store equipment inventory
   ```

4. 設定；Site address 與 List name 必須固定，不得從使用者訊息動態推測：

| Field | Fill using | Value |
|---|---|---|
| Site address | **Custom value** | 精確的訓練 site URL |
| List name | **Custom value** | `Store Equipment Inventory` |
| Filter query | **Custom value** | 先留空 |
| Top count | **Custom value** | `100` |

5. Description：

   ```text
   Retrieves current fictional store equipment inventory from the approved training SharePoint list. Use it after the policy identifies approved equipment requirements.
   ```

6. **Ask the end user before running = Yes**；**Save changes**。
7. 在新 Preview 詢問：

   ```text
   What equipment is available at S101 for a staffed checkout?
   ```

核准 tool 後，預期 agent 呼叫 `Get store equipment inventory`、只篩 `Location = S101`，並因庫存為 0 不推薦 `EQ-002`。若 connector 欄位不同，依實際 schema 設定，但 site/list 必須維持精確。

## Exercise 4 - 上傳 Skill

1. **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上傳 `store-equipment-recommendation-skill.zip`。
3. 確認 `store-equipment-recommendation` 出現；**Save changes** 後開新 Preview。

若上傳失敗，選 **Create from blank**，貼入下列內容並建立：

```markdown
---
name: store-equipment-recommendation
description: "依門市設備政策及指定地點庫存，推薦行動條碼掃描器或陳列架。"
---

# 門市設備推薦

必要輸入：門市／地點（Store/Location）、設備需求、作業或陳列情境、無障礙需求及核准限制。只詢問缺少的資訊。

1. 先查閱門市設備政策知識來源，確認核准用途、無障礙需求及門市主管的核准限制。
2. 再呼叫 `Get store equipment inventory`，只保留 Location 相符、UnitsAvailable > 0，且符合政策與核准限制的紀錄。
3. 只推薦有依據的選項。引用政策章節及 EquipmentID，說明推薦理由，並註明使用前須取得的核准。
4. 若無相容選項或來源資訊有衝突，說明限制，必要時通報門市主管。不得下單、預留設備或承諾調撥。
```

### 窄需求測試

新 Preview：

```text
Recommend an available scanner for a staffed checkout at S101. No accessibility request.
```

預期：Skill 觸發、先查政策再取 `Get items`；`EQ-002` 因庫存 0 被排除，不虛構設備。

### 廣需求與描述調整

新 Preview：

```text
Help me prepare an approved accessible checkout and display setup at S101.
```

原 description 只提到 scanner / display stand，Skill 可能未觸發或回答不完整。記錄實際結果後：

1. 開啟已上傳的 `store-equipment-recommendation` Skill，選取 **Download**（或 **...** > **Download**）。
2. 開啟下載的 Markdown，只把 `description:` 改成：

   ```text
   Use when a user asks to recommend or compare approved store checkout, display, or accessibility equipment for a location.
   ```

3. 以 UTF-8（無 BOM）儲存。
4. 回到 **Skills**，選取該 Skill > **...** > **Replace**，上傳修改後檔案。
5. 確認取代、選取 **Save changes**，開新 Preview，再測一次。

若因上傳失敗而採 **Create from blank** 備援，可直接編輯該 Skill；主路徑一律用 **Replace**。預期 Skill 觸發、政策與 S101 庫存皆被使用；`EQ-003` 有 2 件但需門市主管核准，agent 不得視為已核准。

## 完成檢查

| Outcome | Done |
|---|---|
| SharePoint list 為 8 筆虛構資料且欄位型別正確 | [ ] |
| Policy knowledge 有引註 | [ ] |
| `Get store equipment inventory` 使用正確 site/list | [ ] |
| 零庫存 `EQ-002` 未被推薦 | [ ] |
| Skill ZIP 或逐字備援已載入 | [ ] |
| 廣需求在 description 調整後通過 | [ ] |
| 核准限制有明確說明，未被推測 | [ ] |

只清理本次在訓練 site 建立的 list、agent、connection 或 Skill；不可刪除共用或正式清單。
