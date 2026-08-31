# PL-7008 場景 A — IT Helpdesk Seed Data（2026-08-31 場次）

> 自動建立 PL-7008 場景 A（IT 服務小幫手）所需的整套 M365 後端：1 個 SharePoint Site、3 個 List、21 筆 list items、1 個 Teams team（6 訊息 + 9 回覆）、7 封 email、5 份 IT 政策文件。

---

## 📦 內容物

| 檔案 | 用途 |
|---|---|
| `run.ps1` | 一鍵跑完所有 phase（Phase 0 / 0.5 / 1 / 2 / 3 / 4 / 7），任何 phase 失敗即中止並回傳非 0 exit code |
| `config.json.example` | 設定檔範本（複製為 `config.json` 後填值）。真實 `config.json` 永不進版控 |
| `user-profiles.json` | 6 個角色帳號的 JobTitle / Department — **重新宣告 tenant 永久身份**，不含 admin |
| `files-manifest.json` | 5 份政策文件上傳 OneDrive 的 manifest |
| `emails.json` | 2 個歷史 IT 支援 email thread（4 封 + 3 封，admin 全程 CC） |
| `teams-messages.json` | `工單協作` channel / 6 則訊息 + 9 則巢狀回覆 |
| `sharepoint-sites.json` | 1 個 site + 3 個 list（Service Catalog / IT Tickets / IT Policies） + 5 個文件引用 |
| `DEMO-FILE/` | 5 份 IT 政策 PDF/DOCX |

引擎位於 `../../engine/`；`Seed-Idempotency.ps1` 提供所有冪等 / fail-fast 判斷，
`Seed-GraphRead.ps1` 提供 preflight 與 Teams phase 共用的唯讀 Graph 讀取（含 `@odata.nextLink` 分頁）。
單元測試位於 `../../tests/Test-SeedEngine.ps1`（純 PowerShell，不需要 Pester）。

---

## 🏷️ 本場次的命名（idempotent key，改名等同建立新資源）

| 物件 | 值 |
|---|---|
| Scenario 資料夾 | `pl7008-it-helpdesk-20260831` |
| Teams team displayName | `PL-7008 IT Helpdesk — 2026-08-31` |
| SharePoint site alias | `pl7008-it-helpdesk-20260831` |
| SharePoint site displayName | `PL-7008 — IT Helpdesk — 2026-08-31` |

> 🚫 **Tenant Identity Neutrality**：team / site 名稱一律「課程代碼 + 用途 + 上課日期」，帳號的
> `jobTitle` / `department` 一律維持 tenant 永久身份。客戶情境只出現在 email 內文、Teams 訊息、
> 文件內容與 list item。

---

## 🚀 使用步驟

### 1. 設定 config.json

```powershell
cd seed-data\scenarios\pl7008-it-helpdesk-20260831
Copy-Item config.json.example config.json
# 填入 tenantId / clientId / clientSecret（Azure App Registration）
notepad config.json
```

> ⚠️ **App Registration 必須擁有的 Microsoft Graph Application Permissions：**
> User.ReadWrite.All / Mail.Send / Mail.ReadWrite / Teamwork.Migrate.All / TeamMember.ReadWrite.All / Group.ReadWrite.All / Files.ReadWrite.All / Sites.Manage.All / Sites.ReadWrite.All / Sites.FullControl.All
>
> 歷史 channel 訊息一律透過 `Teamwork.Migrate.All`（Teams migration API）寫入，這組 app-only
> 權限不包含任何只有 delegated 版本的訊息傳送權限。`TeamMember.ReadWrite.All` 有兩個用途：
> preflight 讀 `GET /teams/{id}/members` 驗證重用的 team 是否已把 admin 設為 owner，以及 Phase 4
> 送出帶 `roles ["owner"]` 的 `POST /teams/{id}/members`；只授予唯讀的成員讀取角色無法完成後者
>（見 <https://learn.microsoft.com/graph/api/team-post-members>）。

### 2. 一鍵執行

```powershell
.\run.ps1
# -Industry 只接受 technology（= tenant 預設身份）
```

沒有 `config.json` 時 `run.ps1` 會印出錯誤並以 **非 0 exit code** 結束，不會印出成功橫幅。

### 3. 跑單元測試（不連線 tenant）

```powershell
pwsh -NoProfile -File ..\..\tests\Test-SeedEngine.ps1
```

---

## 🧭 Phase 0.5 Preflight（唯讀碰撞報告）

寫入前一律先印出下列三個介面的 tenant 現況與精確 ID：

1. dated Team / Group displayName；若已存在唯一同名 team，**當場驗證其內容**：
   - 宣告的每個 channel 是否剛好各存在 1 個
   - 該 channel 的 **top-level 訊息與回覆 hash 是否與宣告完全相同**（回覆逐則透過
     `/messages/{id}/replies` 取得，訊息集合會依 `@odata.nextLink` 分頁取完）
2. dated SharePoint site alias（group `mailNickname`）
3. 兩個 email thread 的首封主旨（在 `adminUpn` 的 **Inbox** 中，逐頁取回後在本機精確比對主旨；
   不使用 `$filter=subject eq`，也不計入「刪除的郵件」與「寄件備份」）

出現下列狀況會**直接中止**，不做任何寫入、也不清除任何 tenant 資源：

- 同名 team / group 或同 alias 的 group **超過 1 個**（只列出 id / 名稱，絕不自行挑一個）
- 既有 team 缺少宣告的 channel、同名 channel 重複，或訊息 / 回覆**不足、缺漏或多出**
- email thread 已存在但**訊息數不等於預期**（partial 或重複）

> 因為驗證在 Phase 1 之前完成，「既有 team 不完整」不會再發生「profile / OneDrive / Email 已寫入，
> 到 Phase 4 才中止」的半套狀態。

---

## 🔁 重跑與冪等性（實際行為）

| 物件 | 重跑行為 |
|---|---|
| User profiles | 直接 PATCH 覆寫 jobTitle / department（值即 tenant 預設身份） |
| OneDrive files | 同名檔案直接取代 |
| Email threads | admin **Inbox** 中該 thread **0 封 → 建立**；**剛好等於預期封數 → 整串跳過**；**其他數量 → 拋錯中止**（絕不續傳或重寄） |
| Teams team | 同名 team **0 個 → 建立**；**1 個 → 重用**；**>1 → 拋錯中止** |
| Teams 訊息 | 重用的 team 若已含**完整且不多不少**的 6 訊息 + 9 回覆 → 跳過；**缺任何一則或多出非宣告內容 → 中止**（見下） |
| Teams migration | **每次都執行**（channel 層 → team 層）；`already been completed` / `not in migration` 視為成功 |
| SharePoint | site 用 alias、list 用 displayName、item 用 `Title` 判斷；已存在則重用 / 跳過 |

> ⛔ **不自動續傳 Teams（controller ruling）**：既有的 dated team 只要缺任何一則訊息或回覆就中止。
> Teams migration 一旦 `completeMigration`，就再也寫不進歷史 `createdDateTime`；「自動補寫」會產出日期
> 錯誤或重複的 demo 資料。請手動處理該 team（改名或刪除）後再重跑。
>
> 訊息比對方式：`bodyHtml` 經空白正規化後取 SHA-256；回覆一律另外呼叫
> `/messages/{id}/replies` 取得（list-channel-messages 不會回傳回覆）。
>
> ✅ **migration 完成是冪等的**：即使 team 是重用的，兩個層級的 `completeMigration` 仍會再跑一次。
> 這樣「上一輪訊息全寫完但在完成 migration 前失敗」的 team 才能在重跑時被收尾——否則 team 會永遠
> 卡在 migration 模式，成員也加不進去。

> 💡 **建議**：課前 4 ~ 24 小時跑一次，讓 Microsoft Graph 完成索引，agent 才搜得到 SharePoint 內容。

> ⚠️ **Inbox 前提**：thread 狀態只看 admin 的 **Inbox**（admin 是每封信的 CC，且從不是寄件者，
> 完整 thread 一定全部落在 Inbox）。若信箱規則把這些信搬到子資料夾，seeder 會判定 thread 不存在
> 而重新寄一次；請先停用相關規則。

---

## 🛑 Fail-fast

- `run.ps1` 以 `Invoke-SeedPhase` 包住每個 phase；任一 phase 失敗即印出失敗 phase 與錯誤、`exit 1`，**不會**印出成功橫幅。
- engine 對「非預期錯誤」一律拋出：user profile PATCH、OneDrive 上傳、寄信 / 回信、Teams 建立 / channel / 訊息 / 回覆 / 成員 / migration、SharePoint group / site / list / item / 文件。
- 只有**已知的冪等狀況**被明確吸收：`already been completed` / `not in migration`（migration 完成）、`already exist` / `nameAlreadyExists`（成員或資料夾已存在）。
- 錯誤判讀一律傳入完整的 `ErrorRecord`：PowerShell 7 會把 Graph 的 JSON 錯誤放在
  `ErrorDetails.Message`，只看 `Exception.Message` 會把「已完成 / 已存在」誤判成硬錯誤。
- 任何 script 都不會依 displayName 或萬用字元刪除資源。

---

## 📊 預期產出

| 物件 | 內容 |
|---|---|
| **OneDrive (admin)** | `PL7008-IT-Helpdesk/` 資料夾，含 5 份政策文件 |
| **Outlook (admin)** | 2 個 email thread（4 + 3 封，admin 全部 CC 觀察） |
| **Teams** | `PL-7008 IT Helpdesk — 2026-08-31` team、`工單協作` channel、6 訊息 + 9 回覆 |
| **SharePoint** | `pl7008-it-helpdesk-20260831` site，owner = admin |
| ⤷ **List：Service Catalog** | 5 筆服務（密碼重設 / 設備借用 / 軟體安裝 / 帳號授權 / 網路問題） |
| ⤷ **List：IT Tickets** | 11 筆工單（TKT-100001 ~ TKT-100011；TKT-100011 = email thread 1 的筆電黑屏報修） |
| ⤷ **List：IT Policies** | 5 筆政策 metadata，對應 5 份文件 |
| ⤷ **Document Library** | 5 份政策文件副本（從 DEMO-FILE 複製） |

執行結束會列出本次 **created / reused 的精確 ID**（conversationId、teamId、channelId、groupId、siteId）。

---

## ⏱️ 典型執行時間

整體約 **5 分鐘**（全新建立）；完全重跑（全部命中 skip）約 1 分鐘。

| Phase | 約耗時 |
|---|---|
| Phase 0 Connect | 2 秒 |
| Phase 0.5 Preflight | 5 ~ 15 秒 |
| Phase 1 User Profiles | 5 秒 |
| Phase 2 OneDrive Upload | 30 秒（5 個檔案） |
| Phase 3 Email Threads | 60 秒（2 個 thread × wait-for-message） |
| Phase 4 Teams Migration | 90 秒（team provisioning + channel + 6 訊息 + 9 回覆） |
| Phase 7 SharePoint | 120 秒（site provisioning 約 30 ~ 60 秒，其餘為 list/items） |

---

## 🧪 連到 Copilot Studio 之後

1. **加入 Knowledge** — 把 `https://moneyyu.sharepoint.com/sites/pl7008-it-helpdesk-20260831` 加為 Knowledge source，agent 即可從 IT Policies 文件答題
2. **建 Entity** — 對應 IT Tickets list 的 `Title`（regex `TKT-\d{6}`）與 Service Catalog 的 `ServiceType`（closed list 5 個值）
3. **建 Tool** — `Get IT Service`（filter Service Catalog by ServiceType）/ `Create IT Ticket`（POST IT Tickets）/ `Get IT Ticket`（filter IT Tickets by Title）

---

## 🔐 Demo 帳號鐵則

> **All demo operations — login, file open, Copilot Chat, SharePoint, agent invocation — MUST use `admin@moneyyu.com`**

- 角色帳號（ChristieC / IsaiahL / JoniS / IrvinS / JohannaL / LidiaH）僅作為 seed 資料源，講師沒有他們的密碼
- Email 全部 CC admin、Teams team 的 owner = admin、SharePoint site owner = admin
- 講授 demo 時請從 admin 帳號示範，避免切帳號中斷流程
