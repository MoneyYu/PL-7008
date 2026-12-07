# PL-7008 Lab 參考資料與內容來源

這份檔案用來記錄 `docs/` 中 PL-7008 Custom Hands-On Labs 的主要參考來源與內容 provenance。它只作為 repository 內的來源紀錄，沒有加入 attendee-facing `README.md`、Lab navigation 或 GitHub Pages link。

## 官方課程與 Lab 來源

- [Create agents in Microsoft Copilot Studio learning path](https://learn.microsoft.com/en-us/training/paths/create-extend-custom-copilots-microsoft-copilot-studio/)
- [官方 PL-7008 Lab instruction index](https://microsoftlearning.github.io/mslearn-copilotstudio/)
- [MicrosoftLearning/mslearn-copilotstudio source repository](https://github.com/MicrosoftLearning/mslearn-copilotstudio)
- [Official PL-7008 Lab files archive](https://github.com/MicrosoftLearning/mslearn-copilotstudio/archive/refs/heads/main.zip)

Custom Labs 的雙軌結構對應官方的 Standard harness `standard-01` 到 `standard-04`，以及 Microsoft Copilot harness `01` 到 `04`。

## 已授權 Retail 素材

Retail Labs 經原作者授權，改編自 Kristen Chan 的 [Agent-Retail](https://github.com/kristenchan/Agent-Retail) Microsoft Copilot Studio Session 2，固定來源為 commit [`8ff3780634b7e776f39360eb6f8904806a47b842`](https://github.com/kristenchan/Agent-Retail/commit/8ff3780634b7e776f39360eb6f8904806a47b842)。

取用範圍僅包括 12 個 upstream Session 2 PDF/DOCX 檔案：

- `Employee-Leave-and-Benefits-Guide.pdf`
- `Mega-Sale-Playbook.pdf`
- `Store-Execution-Guide.docx`
- `Mega-Sale-FAQ.docx`
- 每個檔案各有 `en`、`zh-tw`、`zh-cn` 三種語言版本

這 12 個檔案以 byte-for-byte 方式複製，Git blob SHA-1 與 SHA-256 provenance 記錄在 `scripts/retail-authorized-assets.json`。`Agent-Retail` Session 1 不在本 repository 的 Custom Labs 範圍內。

## 原創與生成資產

Retail 補充的 CSV、XLSX、equipment policy PDF 與 Skill ZIP，以及 Electronics Manufacturing 和 Automotive Manufacturing 的情境、Lab 頁面與資產，皆為本課程的原創訓練資料。其中 downloadable assets 由 `scripts/generate_pl7008_assets.py` 產生並驗證；Lab 情境與頁面則是另外編寫、再由 `scripts/validate_pl7008_labs.py` 驗證。

所有公司、人物、廠區、政策、庫存、事件、聯絡人與工作流程資料皆為虛構；其用途僅限訓練環境。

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

Custom Lab 的 repo 結構、phase freeze、validator 與 review workflow 參考 `MoneyYu/MS-4019` 的既有實作與 review 歷程，但該來源只用於 repository engineering pattern，不作為 PL-7008 教學內容或業務資料來源。主要追蹤紀錄見 [GitHub issue #2](https://github.com/MoneyYu/PL-7008/issues/2)。

舊版 6-module README 與 zh-TW 01–07 slide deck 已標示為 retired/stale，沒有用於擴充目前的 4-module Custom Labs。
