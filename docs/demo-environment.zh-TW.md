# PL-7008 Demo 環境 — 講師指南

> 🌐 **語言** — [English](demo-environment.md) | **繁體中文**

> **僅限講師使用。** 本文件不屬於面向學員的 `README.md`。目的是協助講師在 PL-7008 開課前後準備、
> 執行並安全地重跑 demo 後端。另請參閱 [`docs/teaching-guide.zh-TW.md`](teaching-guide.zh-TW.md)
> 取得本環境對應的逐模組備課指南。

## 1. 本課程有什麼、沒有什麼

PL-7008《Create agents in Microsoft Copilot Studio》是一門 **Copilot Studio / Power Platform**
課程。本課程**沒有 Azure 訂閱，也沒有 Terraform 堆疊**——不同於這個 repository 系列裡的其他課程，
這裡沒有東西需要 `terraform apply`，也沒有雲端基礎設施需要建立或拆除。

取而代之的 demo 後端是 **Microsoft 365 seed data**：`seed-data/` 底下的一組 PowerShell script，
會在真實的 Microsoft 365 租戶（Teams、SharePoint、OneDrive、Outlook）中建立一套逼真的 IT
Helpdesk 情境，讓 labs 與 demo 可以把 Copilot Studio agent 建立在這些內容之上。

## 2. Seed-data 場景

本場次使用的確切場景路徑為：

```
seed-data/scenarios/pl7008-it-helpdesk-20260831/
```

其 `README.md` 已詳細記載完整內容、phase、冪等規則與預期輸出；本指南只摘要講師開課前必須知道的
部分。場景 script 呼叫的共用引擎位於 `seed-data/engine/`，離線 unit / AST 測試套件位於
`seed-data/tests/Test-SeedEngine.ps1`。

## 3. 環境先決條件

執行本場景前，你需要：

- **一個 Power Platform environment**，具備 Dataverse 與 Microsoft Copilot Studio 存取權（含
  Copilot Studio user license），才能依 labs 說明建立、測試並發布 agent。
- **一個 Microsoft Entra ID app registration**（client credentials flow），其 Microsoft Graph
  **Application permissions** 必須與 seeding scripts 實際呼叫的權限一致：
  `User.ReadWrite.All`、`Mail.Send`、`Mail.ReadWrite`、
  `Teamwork.Migrate.All`、`TeamMember.ReadWrite.All`、`Group.ReadWrite.All`、`Files.ReadWrite.All`、
  `Sites.Manage.All`、`Sites.ReadWrite.All`、`Sites.FullControl.All`。
  歷史 channel 訊息是透過 Teams **migration** API（`Teamwork.Migrate.All`）寫入的；這組 app-only
  權限刻意不含任何訊息傳送權限，因為該傳送 scope 只有 *delegated* 版本。`TeamMember.ReadWrite.All`
  同時涵蓋 seeder 的兩種成員操作：preflight 讀 `GET /teams/{id}/members`、證明**重用**的 team 已經
  把 admin 設為 owner，以及 Phase 4 送出帶 `roles ["owner"]` 的 `POST /teams/{id}/members`。只授予
  唯讀的成員讀取角色無法完成後者（[team: add
  member](https://learn.microsoft.com/graph/api/team-post-members)），會讓執行停在 Phase 4。
- **一份真實的 `config.json`**，放在場景資料夾內，做法是複製 `config.json.example` 並填入
  `tenantId` / `clientId` / `clientSecret`。真實的 `config.json` **僅存在本機、且已被
  `.gitignore` 忽略**（`.gitignore` 內的 `seed-data/scenarios/*/config.json`）——只有 `.example`
  範本會進版控。切勿把真實 secret commit 或貼到任何地方。

## 4. Admin 帳號是鐵則

> **每一次登入、每一次開啟檔案、每一次 agent 操作、每一次瀏覽 SharePoint / Teams / Outlook，
> 以及每一句 demo prompt，一律使用 `admin@moneyyu.com`。**

六個角色帳號（`ChristieC`、`IsaiahL`、`JoniS`、`IrvinS`、`JohannaL`、`LidiaH`，皆為
`@moneyyu.com`）**僅作為 seed 資料的作者**——它們存在的目的只是讓 email、Teams 訊息與 list
items 看起來像出自一個真實的 IT 團隊。講師從不以這些角色登入，也沒有他們的密碼。Email thread
全程 CC `admin@moneyyu.com`、Team owner 是 `admin@moneyyu.com`、SharePoint site owner 也是
`admin@moneyyu.com`。

這也改變了你**下 demo prompt 的方式**：一律以 admin 的視角、協助某個具名角色來發問，絕不要扮演
該角色本人。

- ❌ 錯誤：*「I am Christie，可以幫我看一下我的未結工單嗎？」*
- ✅ 正確：*「I (admin) am helping Christie — 可以幫我看一下她的未結工單嗎？」*

## 5. 租戶身份中立性

有兩種不同的命名規則，不可混淆：

- **永久使用者身份**（六個角色帳號的 `jobTitle` / `department`）是**租戶預設值**，絕不可客戶化
  命名，且每次執行都會逐字重新宣告：

  | UPN | jobTitle | department |
  | --- | --- | --- |
  | `ChristieC@moneyyu.com` | 數位轉型專案經理 | 金融事業處 / 數位金融部 |
  | `IsaiahL@moneyyu.com` | 資深系統架構師 | 金融事業處 / 資訊科技部 |
  | `JoniS@moneyyu.com` | 資料工程師 | 金融事業處 / 資訊科技部 |
  | `IrvinS@moneyyu.com` | 風險管理副理 | 金融事業處 / 風險管理部 |
  | `JohannaL@moneyyu.com` | 法遵稽核經理 | 金融事業處 / 法令遵循部 |
  | `LidiaH@moneyyu.com` | 金融事業處 副總 | 金融事業處 |

- **Team 與 site 名稱**一律使用**課程代碼 + 用途 + 上課日期**——絕不客戶品牌化——同時也是冪等鍵
  （改名等同建立新資源）：Team 名為 `PL-7008 IT Helpdesk — 2026-08-31`，SharePoint site alias 為
  `pl7008-it-helpdesk-20260831`。

  客戶情境式的敘事（一個「IT Helpdesk」故事）只會出現在*內容裡*——email 內文、Teams 訊息、文件
  內容與 list items——絕不會出現在上述的永久身份或 Team/Site 名稱中。

## 6. 實際 live 驗證結果（本場景、本租戶）

本場景已針對真實 `moneyyu.com` 租戶實際執行，得到以下精確、可重現的結果：

- Team **`PL-7008 IT Helpdesk — 2026-08-31`**，id `51e15c12-73cd-49e9-bcf8-6594a59314e9`。
- Channel **`工單協作`**：**6** 則 top-level 訊息 + **9** 則回覆（另有 `General`，且沒有其他
  channel——多出任何 channel 會在 preflight 直接中止）。
- SharePoint site alias **`pl7008-it-helpdesk-20260831`**，group id
  `4fe90660-9286-49c2-9a4e-80ac20a074f1`，owner 為 `admin@moneyyu.com`。
- OneDrive 資料夾 **`PL7008-IT-Helpdesk`**：**5** 個檔案。
- **2** 個 Inbox 對話串：**4** 封 + **3** 封訊息。
- **3** 個 SharePoint list：Service Catalog（**5** 筆）、IT Tickets（**11** 筆）、IT Policies
  （**5** 筆）。
- **5** 份 SharePoint 文件（與 OneDrive 相同的 5 份政策文件）。
- 補齊缺漏工單 `TKT-100011` 的那次修正執行**只新增了那一筆**（1 added / 10 skipped）；該次執行前後
  的 196-leaf 快照，差異只出現在 IT Tickets 的 leaf 與驗證器自身的失敗斷言計數。其後**連續兩次執行**
  皆 exit 0，且**沒有新增任何
  資源、沒有重複項目、沒有新增 list item、訊息或檔案**：每次 **72/72** 唯讀驗證檢查通過，跨 **196**
  個 leaf value 的快照 diff 顯示兩次**零差異**。這兩次執行屬於 idempotent，而非完全不送出呼叫——
  Phase 1 仍會對每個角色帳號送出 profile `PATCH`，Phase 4 仍會重送 `completeMigration` 與每位 team
  member 一次 `POST`。這些呼叫都只是重新宣告既有狀態，所以第一次與第二次的 196-leaf 快照才會完全
  一致。離線 unit / AST 測試套件通過 **419/419**。

**行事曆事件與會議聊天記錄刻意不建立**——本場景中引擎的 Phase 5（Calendar）與 Phase 6（Meeting
Chats）依設計被跳過。demo 時請勿預期看到行事曆項目或會議聊天記錄。

## 7. 場景與目前模組對應

用場景內容支援目前四個 labs / modules：

| Module | 場景提供的支援 |
| --- | --- |
| **M01** — Get started with Microsoft Copilot Studio | 建立/設定/測試/發布 agent；環境整體導覽（第 3 節建立的 Power Platform environment 與 Copilot Studio 存取權）。 |
| **M02** — Design agent conversations using topics | Topics、entities 與 variables——例如比對 `TKT-\d{6}` 工單編號的 entity，以及涵蓋 Service Catalog 5 種服務類型的 closed-list entity——用於確定性的對話行為。 |
| **M03** — Build intelligent agents in Microsoft Copilot Studio | 以 5 份 SharePoint 政策文件作為 knowledge source，支援 grounded 與 generative 答案。 |
| **M04** — Add structured automation to agents | 以 Service Catalog 與 IT Tickets list 作為 agent flow / tool 目標（例如「Get IT Service」、「Create IT Ticket」、「Get IT Ticket」），示範結構化自動化。 |

## 8. 安全操作手冊（Safe runbook）

1. 先跑離線測試套件：`pwsh -NoProfile -File seed-data\tests\Test-SeedEngine.ps1`。
2. 準備本機 `config.json`（見第 3 節）；絕不 commit 它。
3. 在場景資料夾內執行 `.\run.ps1`。
4. 對照第 6 節，驗證執行的 console 輸出（created / reused 的 ID）。

絕不可打破的規則：

- **絕不刪除、絕不做 wildcard 清理**任何 tenant 資源——本場景沒有任何 script 會依 displayName
  或萬用字元刪除資源。
- 檔案採**精確檔名比對**來判斷是否略過；如果講師或審閱者手動修改過某個同名檔案的內容，該修改
  會被**保留**——seeder 不會覆寫它。
- 讀取 Teams channel 訊息預設走 Graph **v1.0**；讀取路徑只在 v1.0 端點回傳**缺少讀取權限的
  精確 `403`** 時才 fallback 到 **beta**。**寫入永遠維持在 v1.0**——beta fallback 僅用於讀取。

## 9. 已知限制

- **Beta 讀取 fallback 依賴**：channel 訊息讀取的 fallback 依賴 Graph **beta** 端點，該端點不
  保證相容性，可能無預警變更。
- **Client secret 必須對應同一 tenant/app**：`config.json` 內的 client secret 必須屬於場景設定
  的**同一個** `tenantId` 與 `clientId`（app registration）；即使是有效的 secret，若對應到不同
  的 app/tenant，也無法運作。
- **檔名是存在性判斷鍵，不是內容雜湊**：OneDrive/SharePoint 檔案的冪等判斷是依精確檔名，而非
  比對檔案內容——見第 8 節。
- **`Work` repository 內的來源引擎仍未修補**：移植這個引擎時所做的冪等性與 fail-fast 修正，
  只套用到**本 repository** 的 `seed-data/`；原始來源副本在自己的修正被移植過去之前，維持不安全、
  不應直接執行的狀態。
- **Calendar 與 Meeting Chats 的 script 在本場景中未經強化、也未使用**（見第 6 節）——若要啟用
  Phase 5/6，請先對這兩個 phase 套用與目前已驗證 phase 相同的 TDD 嚴謹度。

請勿在本文件、commit message 或任何你保留的 log 中包含任何 secret 值（尤其是 client secret）。
Tenant ID 與 client ID 是識別碼而非 secret，但仍應避免不必要地貼到共用或公開的地方。
