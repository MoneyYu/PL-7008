# PL-7008 Lab 參考資料與內容來源

這份檔案用來記錄 `docs/` 中 PL-7008 Custom Hands-On Labs 的主要參考來源與內容 provenance。它只作為 repository 內的來源紀錄，沒有加入 attendee-facing `README.md`、Lab navigation 或 GitHub Pages link。

## 官方課程與 Lab 來源

- [Create agents in Microsoft Copilot Studio learning path](https://learn.microsoft.com/en-us/training/paths/create-extend-custom-copilots-microsoft-copilot-studio/)
- [官方 PL-7008 Lab instruction index](https://microsoftlearning.github.io/mslearn-copilotstudio/)
- [MicrosoftLearning/mslearn-copilotstudio source repository](https://github.com/MicrosoftLearning/mslearn-copilotstudio)
- [Official PL-7008 Lab files archive](https://github.com/MicrosoftLearning/mslearn-copilotstudio/archive/refs/heads/main.zip)

Custom Labs 的前四階段對應官方的 Standard harness `standard-01` 到 `standard-04`，以及
Microsoft Copilot harness `01` 到 `04`，再加入 PL-7008 自訂的 Lab 05 A2A
connected-agents capstone。官方 labs 彼此獨立；Custom Labs 另外建立的是各 5-lab 的漸進式
main-agent sequence。

## v4 官方技術參考

### Dataverse 資料匯入

- [Create and edit tables using Power Apps](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/create-edit-entities-portal#create-a-table) — `New table` > `Create with external data` > `File (Excel, .CSV)` 的官方步驟，以及先預覽 20 rows、儲存後完成背景匯入的行為。
- [Import data from Excel and export data to CSV](https://learn.microsoft.com/en-us/power-apps/maker/data-platform/data-platform-import-export) — 既有 Dataverse table 的 Excel/CSV import 與備援 Power Query 路徑。

### Dataverse connector `List rows from selected environment`

- [Microsoft Dataverse connector — List rows from selected environment](https://learn.microsoft.com/en-us/connectors/commondataserviceforapps/#list-rows-from-selected-environment) — Connector operation reference。
- [Use lists of rows in flows](https://learn.microsoft.com/en-us/power-automate/dataverse/list-rows#advanced-options) — `Filter rows`、`Select columns`、`Sort By`、`Row count` 與 pagination。
- [Filter rows by using OData](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/query/filter-rows) — Lab 02 所使用 server-side OData filter 的官方語法。
- [Add Dataverse tables as a knowledge source](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-dataverse) — Standard Lab 03 的 Dataverse knowledge、synonyms 與 glossary 設定。

### Connected agents 與 A2A

- [Add other agents overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-add-other-agents) — Standard harness connected-agent routing、descriptions 與限制。
- [Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent) — Standard harness 的同環境、已 publish agent 連結步驟。
- [Add a Copilot Studio agent as a connected agent (Microsoft Copilot)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected) — Microsoft Copilot harness 的 Connected agents。
- [Connect to an agent over Agent2Agent (A2A)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent) — 開放 A2A protocol 的 Standard-harness 連線方式。
- [Add an Agent2Agent agent as a connected agent (Microsoft Copilot)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-to-agent) — Microsoft Copilot harness 的 remote A2A Agent Card 與 authentication 流程。

### Evaluation

- [Evaluate an agent (Microsoft Copilot)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/analytics-agent-evaluation-intro) — Evaluate tab 與 `General quality`、`Classification`、`Capability use` 等 test methods。
- [Create a test set for an agent (Microsoft Copilot)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/analytics-agent-evaluation-create) — test conversations、test sets、manual/CSV input 與 methods 設定。

## Retail 內容來源

Retail 的三語系 `Employee-Leave-and-Benefits-Guide.pdf` 是本課程自行維護的完整員工手冊，由 [`scripts/generate_pl7008_assets.py`](scripts/generate_pl7008_assets.py) 搭配 `scripts/handbook_retail.py` 及共用 PDF 引擎確定性產生。

Retail 的三語系 `Mega-Sale-Playbook.pdf` 是本課程維護並由 [`scripts/generate_pl7008_assets.py`](scripts/generate_pl7008_assets.py) 搭配 `scripts/playbook_retail.py` 確定性產生的完整營運手冊。其政策與內容擴充自 Kristen Chan 的 [Agent-Retail](https://github.com/kristenchan/Agent-Retail) Microsoft Copilot Studio Session 2，固定來源為 commit [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842)。

其餘兩種 Retail 營運文件仍由同一個固定 commit 改編：

- `Store-Execution-Guide.docx`
- `Mega-Sale-FAQ.docx`
- 每個檔案各有 `en`、`zh-tw`、`zh-cn` 三種語言版本

上述 6 份 DOCX 檔案維持在 `docs/retail/assets/`。`Employee-Leave-and-Benefits-Guide.pdf` 與 `Mega-Sale-Playbook.pdf` 不使用上游逐位元授權 manifest，改由本 repository 的 generator、`--check-structure` 與 `--verify` 檢查管理。`Agent-Retail` Session 1 不在本 repository 的 Custom Labs 範圍內。

## 五階段漸進式 Custom Lab 結構

- [PL-7008 custom lab hub](docs/index.md)
- [Retail hub](docs/retail/index.md)、[Electronics Manufacturing hub](docs/electronics-manufacturing/index.md)、[Automotive Manufacturing hub](docs/automotive-manufacturing/index.md)
- 每條 track 保留一個 main agent：Standard `standard-01`–`standard-05`；Microsoft Copilot
  `copilot-01-policy-agent`、`copilot-02-knowledge-tools-skills`、
  `copilot-03-workflow-automation`、`copilot-04-evaluate-publish`、
  `copilot-05-multi-agent-a2a`。
- Lab 01–04 逐層加入 policy knowledge、Dataverse/OData、workflows 與 evaluation；Lab 05 使用
  Copilot Studio Connected Agents 連接兩個 specialist agents，並保留與 external A2A protocol
  的概念比較。

## 確定性 1,500-row 生成資產

Retail 補充的 CSV、XLSX、equipment policy PDF 與 Skill ZIP，以及 Electronics Manufacturing 與
Automotive Manufacturing 的情境、Lab 頁面與資產，皆為本課程自有內容。Downloadable assets 由
[`scripts/generate_pl7008_assets.py`](scripts/generate_pl7008_assets.py) 以固定 seed 與固定順序
產生；`--verify` 驗證跨 `PYTHONHASHSEED` 的位元一致性、精確 1,500-row 數量、控制列與查詢
anchors。Lab 頁面與此結構另由
[`scripts/validate_pl7008_labs.py`](scripts/validate_pl7008_labs.py) 驗證。

每個產業、每種語系的 Catalog CSV、Inventory CSV 與 Tracker XLSX 都包含恰好 **1,500 rows**。
生成契約、Lab slug 與下載資產清單分別記錄在 generator、`scripts/validate_pl7008_labs.py`
與 `scripts/verify_pages_site.py`；Markdown 內容不再使用逐檔 SHA-256 凍結 manifest。

## Lab 中使用的公開 Knowledge grounding

以下網站只供 Agent 練習 public website knowledge，不代表 Tailwind Traders 政策，也不能取代最新公司程序、法律意見、品質管制或安全要求。

### Retail

- [GOV.UK holiday entitlement and leave rights](https://www.gov.uk/holiday-entitlement-rights)
- [GOV.UK consumer protection rights](https://www.gov.uk/consumer-protection-rights)

### Electronics Manufacturing 與 Automotive Manufacturing HR

- [ILO Working time and work organization](https://www.ilo.org/topics-and-sectors/working-time-and-work-organization)

### Electronics Manufacturing quality

- [NIST ISO and quality management](https://www.nist.gov/mep/iso-and-quality-management)

### Automotive Manufacturing quality

- [AIAG IATF 16949:2016 overview](https://www.aiag.org/quality/iatf-16949-2016)

## 實作參考

Custom Lab 的 repo 結構、validator 與 review workflow 參考 `MoneyYu/MS-4019` 的既有實作與 review 歷程，但該來源只用於 repository engineering pattern，不作為 PL-7008 教學內容或業務資料來源。主要追蹤紀錄見 [GitHub issue #2](https://github.com/MoneyYu/PL-7008/issues/2)。

舊版 6-module README 與 zh-TW 01–07 slide deck 已標示為 retired/stale，沒有用於擴充目前
的 4-module course map 與自訂 Lab 05。
