---
layout: default
title: Copilot 02 - 測試治具與 ESD 顧問
lang: zh-Hant
---

# Copilot 02 - 測試治具與 ESD 顧問

[English](../en/index.md) \| **繁體中文** \| [简体中文](../zh-cn/index.md)

[← 返回電子製造業實作 Lab](../../zh-tw/index.md)

## 關於本 Lab

你將在 **Microsoft Copilot harness** 上建立 **Test Fixture & ESD Advisor**，結合下列來源與功能：

- `Fixture-and-ESD-Policy.pdf` 中的政策；
- SharePoint 清單中目前的虛構庫存；
- SharePoint 的 **Get items** 連接器動作；
- 上傳的 `fixture-recommendation-skill.zip`。

你會先驗證範圍明確的需求，再測試範圍較廣的設備配置需求。觀察 Skill 是否觸發後，使用 **Replace** 只更新 Skill 的描述。

- **官方 Lab：**[Create an equipment recommendation agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)
- **預估時間：**75–95 分鐘
- **等級：**200

> [!IMPORTANT]
> 這個顧問只能推薦訓練設備，不能預留、訂購、調撥、認證、啟用或放行設備，也不能作出供應承諾。真實的治具、ESD、品質、EHS 與無障礙決策由廠區核准的人員負責。請勿讀取正式環境的 SharePoint 清單。

## 開始前準備

| 完成 | 所需項目 |
|---|---|
| [ ] | 新版 Copilot Studio、Microsoft Copilot harness 與足夠的 Copilot Credits |
| [ ] | 可建立與讀取清單的訓練用 SharePoint 網站 |
| [ ] | 新增 SharePoint **Get items** 的權限 |
| [ ] | 上傳與取代 Skill 的權限 |
| [ ] | [`Fixture-and-ESD-Policy.pdf`](Fixture-and-ESD-Policy.pdf) |
| [ ] | [`Plant-Fixture-Inventory.csv`](Plant-Fixture-Inventory.csv) |
| [ ] | [`fixture-recommendation-skill.zip`](fixture-recommendation-skill.zip) |

開始前請確認租用戶已啟用所需授權、harness 與點數容量。若 SharePoint 或 Skill 受限，請保留以政策為依據的對話路徑，使用明示的備援，並將受限部分記為**未執行（not run）**。

## 練習 1 - 建立 SharePoint 庫存清單

### 任務 1.1 - 從 CSV 建立清單

1. 開啟 [Microsoft 365](https://www.microsoft365.com/) > **SharePoint**。
2. 開啟指定且已核准的訓練網站。
3. 選取 **New** > **List** > **From CSV**。
4. 上傳 `Plant-Fixture-Inventory.csv`。
5. 將清單命名為：

   ```text
   Plant Fixture Inventory
   ```

6. 確認或設定下列欄位：

| 欄位 | 型別 |
|---|---|
| `EquipmentID` | Single line of text |
| `EquipmentName` | Single line of text |
| `EquipmentType` | Single line of text |
| `PlantCode` | Single line of text |
| `LineCode` | Single line of text |
| `Location` | Single line of text |
| `UnitsAvailable` | Number |
| `QualityApprovalRequired` | Yes/No |
| `SafetyApprovalRequired` | Yes/No |
| `AccessibilityNotes` | Multiple lines of text |
| `SafetyNotes` | Multiple lines of text |

7. 選取 **Create**。
8. 開啟建立完成的清單，在 Lab 筆記記下確切的資料筆數。
9. 複製訓練網站的完整 URL 與清單名稱。兩個值都不得由 agent 推定。

### 任務 1.2 - 驗證庫存規則

確認清單包含：

- 至少一筆 `UnitsAvailable = 0` 的資料；
- 至少一筆標示須經品質或安全核准的資料；
- `PlantCode` 只有核准的廠區代碼：`TW-N1`、`TW-C2`、`TW-S3`、`MY-P4`；
- `Location` 是實際治具／ESD 區域名稱，不是廠區代碼。

請勿「修正」零庫存或標有核准要求的資料列。這些是用來測試推薦行為是否安全的測試資料。

## 練習 2 - 建立 agent 並加入政策知識

1. 建立：

   ```text
   Name: Test Fixture & ESD Advisor
   Description: 根據政策與目前廠區庫存，推薦已核准的訓練治具和 ESD 控制措施。
   ```

2. 開啟 **Build** > **Instructions**，輸入：

   ```text
   # 角色
   你是 Tailwind Traders 的 Test Fixture & ESD Advisor。

   # 來源順序
   - 先查閱 Fixture-and-ESD-Policy.pdf，確認允許用途、相容性，以及安全、ESD、
     品質與無障礙限制。
   - 再使用「Get plant fixture inventory」查詢目前的虛構庫存。
   - PlantCode 必須與指定廠區完全相符；提供 LineCode 時也必須完全比對，只保留 UnitsAvailable > 0。

   # 推薦方式
   - 只詢問尚未提供的廠區、治具／ESD 需求、產線／產品／情境、安全與無障礙資訊。
   - 引用政策及 EquipmentID。
   - 除非已設定的來源明確證實核准，否則請將每一項必要的品質或安全核准列為尚未取得。

   # 行為界線
   - 不得訂購、預留、調撥、啟用或承諾提供設備。
   - 不得繞過 ESD、EHS、品質、IATF 或客戶管制要求。
   - 若證據互相矛盾、相符項目無庫存或缺少必要核准，請說明限制，並引導使用者洽詢廠區指定的負責人。
   - 不得揭露客戶、員工、圖面或生產資料。
   ```

3. 選取 **Save changes**。
4. 將 `Fixture-and-ESD-Policy.pdf` 新增為知識來源。
5. 等待狀態變成 **Ready**，選取 **Save changes**，再開啟全新的 **Preview**。

詢問：

```text
哪些治具與 ESD 條件需要品質或安全核准？
```

預期：回答引用政策，不宣稱有任何庫存。

## 練習 3 - 使用固定的 Custom value 新增 Get items

1. 開啟 **Build** > **Tools** > **Add a tool**。
2. 選取 **Connectors** > **SharePoint** > **Get items**。
3. 先閱讀同意畫面的內容，再選取或建立核准的連線。
4. 將工具命名為：

   ```text
   Get plant fixture inventory
   ```

5. 設定下列固定欄位：

| 欄位 | Fill using | 值 |
|---|---|---|
| Site address | **Custom value** | 已核准訓練網站的完整 URL |
| List name | **Custom value** | `Plant Fixture Inventory` |
| Filter query | **Custom value** | 初次練習時留空 |
| Top count | **Custom value** | `100` |

**Site address** 與 **List name** 必須以 **Custom value** 固定，不能由 AI 動態填入。使用者即使說出另一個網站或清單，也不能變更連接器的目的地。

6. 輸入工具描述：

   ```text
   從指定且已核准的 Plant Fixture Inventory 清單取得目前的虛構治具與 ESD 庫存。
   確認政策要求後才可使用此工具。
   ```

7. 將 **Ask the end user before running** 設為 **Yes**。
8. 選取 **Save changes**，再開啟全新的 **Preview**。

測試：

```text
TW-N1 有哪些治具與 ESD 設備可用於 AI 伺服器板測試站？
```

使用者確認後，預期：

- agent 先查閱政策；
- 執行 `Get plant fixture inventory`；
- 結果限於 `PlantCode = TW-N1`，提供 LineCode 時再比對該欄；
- 排除 `UnitsAvailable = 0` 的資料列；
- 說明必要的品質或安全核准；
- 不預留設備，也不作出供應承諾。

## 練習 4 - 新增並測試 Skill

### 任務 4.1 - 上傳 ZIP

1. 開啟 **Build** > **Skills** > **Add skill** > **Upload a skill**。
2. 上傳 `fixture-recommendation-skill.zip`。
3. 確認出現 `fixture-recommendation`。
4. 選取 **Save changes**，再開啟全新的 **Preview**。

若上傳受限，但可以使用 **Create from blank**，請用下列名稱、描述與內文逐字建立 Skill：

```markdown
---
name: fixture-recommendation
description: "依照治具政策與廠區庫存，推薦已核准的治具或 ESD 選項。"
---

# 治具推薦

必要輸入：Plant/Line、治具或 ESD 需求、產品／產線情境、安全需求及無障礙需求。只詢問缺少的資訊。

1. 先閱讀 `Fixture-and-ESD-Policy.pdf`。在查看庫存前，確認核准的 EquipmentType、相容性、ESD、安全及無障礙規則。
2. 呼叫 `Get plant fixture inventory`。比對指定的 PlantCode 與提供的 LineCode，只保留 UnitsAvailable > 0 的資料列。
3. 套用 QualityApprovalRequired 與 SafetyApprovalRequired。若核准尚待完成，列為條件，不得視為已核准。
4. 只推薦有政策與庫存依據的選項。引用 EquipmentID 及政策章節，並說明產品／產線相符原因。
5. 若沒有相容選項或證據衝突，說明限制並只詢問缺少的事實。不得下單、預留、改用其他廠區或承諾有貨。
```

備援也必須遵守 agent 的 **Instructions**：不得推定 quality/safety 核准、調撥或啟用設備、承諾到貨，或繞過 IATF、EMS、ESD、EHS、品質、主管或客戶管制要求。若沒有相容項目或證據衝突，請引導使用者洽詢廠區指定的負責人。建立後選取 **Save changes**，再開啟全新的 **Preview**。

### 任務 4.2 - 測試範圍明確的需求

開啟全新的 **Preview** 並傳送：

```text
請推薦 TW-N1、LineCode `N1-SMT-01` 目前有庫存的 ESD grounding test station。不需要無障礙設施。
```

預期：

- Skill 觸發；
- 先查閱政策，再查詢庫存；
- `PlantCode` 與提供的 `LineCode` 完全相符；
- 不推薦零庫存項目；
- 引用 `FIX-002`，因其 `UnitsAvailable = 5` 且符合所述 ESD grounding 相容性；
- 列出必要的 Safety approval；
- 不預留設備，也不作出供應承諾。

### 任務 4.3 - 測試範圍較廣的需求，再使用 Replace

另開全新的 **Preview**：

```text
請協助我為 TW-C2、LineCode `C2-AOI-01` 的 5G connector AOI 批次準備治具與 ESD 配置。已 release setup sheet 與目前 board revision 指定 5G connector AOI fixture；需坐姿取用並申請尚未完成的 quality approval。
```

原始描述只提及治具或 ESD 選項（例如 ESD 接地檢測器或測試治具），沒有明示整套配置需求，因此 Skill 可能不會觸發。請記錄實際行為。

1. 開啟 `fixture-recommendation`。
2. 選取 **Download**。
3. 開啟下載的 Markdown 檔，只將 `description:` 這一行改為：

   ```text
   description: "當使用者要求為 FATP 廠區推薦或比較核准的測試治具、ESD、產線配置、產品情境、安全或無障礙設備時，使用此 Skill。"
   ```

4. 以 UTF-8（無 BOM）儲存。
5. 回到 **Skills** > `fixture-recommendation` > **...** > **Replace**。
6. 上傳修改後的 Markdown，確認取代，再選取 **Save changes**。
7. 開啟全新的 **Preview**，再次輸入範圍較廣的需求。

預期：Skill 觸發，先查閱政策，再以完全相符的 `PlantCode`／`LineCode` 與 `UnitsAvailable > 0` 篩選即時庫存；引用 `FIX-004` 並註明所需 quality approval。

若使用 **Create from blank** 備援，可直接在該 Skill 修改同一項描述。其他情況請用 **Replace**，讓上傳檔案繼續作為納入版本控制的 Skill 來源。

## 練習 5 - 驗證

| 檢查項目 | 完成 |
|---|---|
| SharePoint 清單位於核准的訓練網站，且欄位正確 | [ ] |
| 回答引用 `Fixture-and-ESD-Policy.pdf` | [ ] |
| `Get plant fixture inventory` 的 Site address 與 List name 都以 **Custom value** 固定 | [ ] |
| 強制套用完全相符的 `PlantCode`／`LineCode` 與 `UnitsAvailable > 0` | [ ] |
| 不推定或授予品質與安全核准 | [ ] |
| 已上傳 Skill ZIP，或逐字建立 **Create from blank** 備援 | [ ] |
| 修改描述前，範圍明確的需求已測試成功 | [ ] |
| 記錄首次結果並以 **Replace** 更新一次後，範圍較廣的需求已測試成功 | [ ] |
| 每次變更都已儲存，並重新開啟全新的 **Preview** | [ ] |

## 備援與清理

若 SharePoint **Get items** 受限，請測試只需政策的問題，將即時庫存標為**未執行（not run）**。若 Skill 上傳受限，但可使用 **Create from blank**，請貼上逐字備援內容，並將 ZIP 上傳標為**未執行（not run）**。若兩種 Skill 建立方式都不可用，請將兩項功能檢查記為**未執行（not run）**；不得自行編造 `EquipmentID` 作答。

只刪除自己建立的 Lab 清單、agent、工具參照、Skill 和訓練連線。切勿刪除共用或正式環境的 SharePoint 清單。
