# PL-7008 備課指南（Teaching Guide）

> 🌐 **語言** — [English](teaching-guide.md) | **繁體中文**

> **僅限講師使用。** 本文件不屬於面向學員的 `README.md`。另請參閱
> [`docs/demo-environment.zh-TW.md`](demo-environment.zh-TW.md)，了解本指南 demo 與 labs 所依賴的
> M365 seed-data 後端如何準備與安全執行。

## 1. 課程概覽

- **目前課程名稱：** *Create agents in Microsoft Copilot Studio*。
- ⚠️ **開場警告：** 本 repository 歷史中存在一份較舊的 6-module README，以及一份 zh-TW 01–07
  投影片，兩者皆已**退役／過時**。請使用**英文 01–04 deck**
  （`PL-7008-ENU-Powerpoint_Introduction/01/02/03/04/Conclusion.pptx`）與目前的 `README.md`。
  本次開課請勿沿用舊的 6-module 內容或 zh-TW deck。
- **學員對象：** 使用 Microsoft Copilot Studio 以自訂 agent 解決業務問題的人員。他們對 Copilot
  Studio 的能力與限制有一定程度的了解，具備自我導向、以解決方案為導向的特質，習慣用技術解決業務
  問題——但不一定有正式的 IT 訓練背景。
- **先備知識：** 熟悉 Microsoft Copilot Studio、Microsoft Teams、Microsoft Power Platform；具備
  基本的資料建模、UX 設計、需求分析與流程分析能力。
- **課程定位：** 本課程教授 **Create agents in Microsoft Copilot Studio** Applied Skill 所需的
  核心技能，也適用於在 Copilot Studio 中日常建立 agent 的工作。
- **課程長度：** 設計為**一整天**（含 labs），實際節奏依學員興趣與提問狀況而定。

## 2. 目前的 4 個模組地圖

| # | Module | Lab(s) |
| - | --- | --- |
| Setup | Lab environment setup | `00-ILT-setup` |
| M01 | Get started with Microsoft Copilot Studio | Standard：`standard-01-create-agents`；Microsoft Copilot：`01-create-benefits-agent` |
| M02 | Design agent conversations using topics | Standard：`standard-02-manage-topics`；Microsoft Copilot：`02-create-equipment-agent` |
| M03 | Build intelligent agents in Microsoft Copilot Studio | Standard：`standard-03-knowledge`；Microsoft Copilot：`03-create-task-notification-agent` |
| M04 | Add structured automation to agents in Microsoft Copilot Studio | Standard：`standard-04-workflow-tools`；Microsoft Copilot：`04-evaluate-publish-support-agent` |

Repository 也提供對應同一組 M01–M04 順序的 Tailwind Traders 自訂 labs，涵蓋 Retail、Electronics
Manufacturing 與 Automotive Manufacturing。每個 BU 的每個模組都有一個 Standard harness lab 與一個
Microsoft Copilot harness lab，並提供 English、Traditional Chinese 與 Simplified Chinese。

| Module | Official Standard lab | Official Microsoft Copilot lab | Retail custom labs | Electronics custom labs | Automotive custom labs |
| --- | --- | --- | --- | --- | --- |
| M01 | [standard-01](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html) | [01 — Benefits agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html) | [Standard](retail/standard-01-create-agents/zh-tw/index.md) · [Microsoft Copilot](retail/copilot-01-policy-agent/zh-tw/index.md) | [Standard](electronics-manufacturing/standard-01-create-agents/zh-tw/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-01-policy-agent/zh-tw/index.md) | [Standard](automotive-manufacturing/standard-01-create-agents/zh-tw/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-01-policy-agent/zh-tw/index.md) |
| M02 | [standard-02](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html) | [02 — Equipment agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html) | [Standard](retail/standard-02-manage-topics/zh-tw/index.md) · [Microsoft Copilot](retail/copilot-02-knowledge-tools-skills/zh-tw/index.md) | [Standard](electronics-manufacturing/standard-02-manage-topics/zh-tw/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-02-knowledge-tools-skills/zh-tw/index.md) | [Standard](automotive-manufacturing/standard-02-manage-topics/zh-tw/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-02-knowledge-tools-skills/zh-tw/index.md) |
| M03 | [standard-03](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html) | [03 — Task notification agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html) | [Standard](retail/standard-03-manage-knowledge/zh-tw/index.md) · [Microsoft Copilot](retail/copilot-03-workflow-automation/zh-tw/index.md) | [Standard](electronics-manufacturing/standard-03-manage-knowledge/zh-tw/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-03-workflow-automation/zh-tw/index.md) | [Standard](automotive-manufacturing/standard-03-manage-knowledge/zh-tw/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-03-workflow-automation/zh-tw/index.md) |
| M04 | [standard-04](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html) | [04 — Evaluate and publish](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html) | [Standard](retail/standard-04-workflow-tools/zh-tw/index.md) · [Microsoft Copilot](retail/copilot-04-evaluate-publish/zh-tw/index.md) | [Standard](electronics-manufacturing/standard-04-workflow-tools/zh-tw/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-04-evaluate-publish/zh-tw/index.md) | [Standard](automotive-manufacturing/standard-04-workflow-tools/zh-tw/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-04-evaluate-publish/zh-tw/index.md) |

## 3. 建議議程與時間分配

> 這是**講師建議的排課計畫**，並非 Microsoft 官方公告的時長。Trainer Preparation Guide 只列出
> 各活動的估計時間，並說明課程「預期需要完整一天（8 小時），含 labs（已將休息時間納入考量）」。
> 下表在這些活動估計時間之上，加入了合理的休息／午餐安排。

| 時間 | 活動 |
| --- | --- |
| 09:00 – 09:15 | Course introduction |
| 09:15 – 09:25 | Lab 0 — Lab setup |
| 09:25 – 10:10 | M01 — Get started with Microsoft Copilot Studio |
| 10:10 – 10:20 | 休息 |
| 10:20 – 11:05 | Lab 1 — Create agents with Copilot Studio |
| 11:05 – 11:25 | M02 — Design agent conversations using topics |
| 11:25 – 12:10 | Lab 2 — Manage topics in Copilot Studio agents |
| 12:10 – 13:00 | 午餐 |
| 13:00 – 13:30 | M03 — Build intelligent agents in Microsoft Copilot Studio |
| 13:30 – 14:30 | Lab 3 — Manage knowledge in Copilot Studio agents |
| 14:30 – 14:40 | 休息 |
| 14:40 – 15:10 | M04 — Add structured automation to agents |
| 15:10 – 15:55 | Lab 4 — Use workflows as tools |
| 15:55 – 16:20 | Standard track recap 與 Microsoft Copilot harness 決策點 |
| 16:20 – 16:30 | 課程總結、問卷、achievement code |

請依照你自己的課堂活動（臨時 demo、討論、遊戲——這些不在投影片內）自行調整。

若以 Microsoft Copilot harness 為主，應保留完整一天完成 Labs 01–04，不能把它們壓進
Standard track 的 recap。建議配置：setup／briefing 30 分鐘、Lab 01 45 分鐘、Lab 02 90 分鐘、
Lab 03 75 分鐘、Lab 04 120 分鐘，再加上休息、午餐與 debrief。Mixed workshop 必須安排**兩個完整
工作日**：Day 1 完成 Standard M01–M04 基礎與一組自訂 industry lab；Day 2 完成 Microsoft
Copilot 01–04 sequence。除非課前已明確把部分 lab 標記為 prework 或 demo，否則不要把兩條
track 壓進一天，並承諾完整 hands-on 體驗。

## 4. 貫穿全課的核心觀念

請儘早介紹以下觀念，並在各模組中反覆強化：

- **Standard harness vs Microsoft Copilot harness。** Harness 是決定何時呼叫模型、傳送哪些內容、
  呼叫哪些工具的執行期。Standard harness = 你撰寫 topics/triggers/nodes，agent 依照你建立的路徑
  執行（可預期、規則導向）。Microsoft Copilot harness（原稱 GitHub Copilot harness）= 你撰寫
  instructions/skills/tools/workflows，agent 自行推理出計畫（多步驟、以推理為主）。
  **兩者之間沒有 in-place switch。** preview copy-based upgrade 會從 Standard 建立另一個
  Microsoft Copilot harness agent，但 knowledge sources、Power Fx expressions 與 child agents
  不會被遷移。官方課程目前提供兩條 harness track。參見
  [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
  與 [Upgrade an agent from Standard to Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)。
- **Topics（確定性路徑）vs generative orchestration。** Classic orchestration 透過 trigger
  phrases 比對出一個 topic，並在該 topic 內明確呼叫 tools。Generative orchestration（新 agent
  的預設值）則依名稱／描述選擇 topics、tools、knowledge 與其他 agent，並自行建立計畫——較具彈性，
  但明確控制程度較低。參見
  [Create and edit topics](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-create-edit-topics?tabs=webApp)
  與 [Orchestrate agent behavior with generative AI](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions)。
- **Knowledge grounding 與 generative answers。** Knowledge sources（檔案、SharePoint、公開
  網站、Dataverse、connector）為 agent 的 generative answers 提供真實資料作為 grounding；
  「Allow ungrounded responses」（general knowledge）是另一個獨立開關的設定。參見
  [Knowledge sources summary](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-copilot-studio)
  與 [Add a generative answers node](https://learn.microsoft.com/en-us/microsoft-copilot-studio/nlu-boost-node)。
- **Agent flows vs connector tools。** Agent flow 是確定性、預先定義的多步驟自動化（condition、
  loop、approval），每次執行結果一致；connector tool 則是直接對外部服務的單次呼叫。兩者都是
  orchestrator 可選用的「tool」。參見
  [Agent flows overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/flows-overview)
  與 [Use connectors in Copilot Studio agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)。
- **Security/governance、environment/solution 邊界、testing/publishing。** 每個 agent 都有一個
  authentication 設定（No authentication / Authenticate with Microsoft——預設值——/ Authenticate
  manually）；environment 是 agent、data 與存取控制的容器，建立 agent 前務必先確認選對
  environment；agent 會先在 Test panel 測試（generative orchestration 用 activity map，classic
  orchestration 用「Track between topics」），再發布到像 Teams 這樣的 channel。參見
  [Security and governance](https://learn.microsoft.com/en-us/microsoft-copilot-studio/security-and-governance)、
  [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience)、
  以及 [Publish and deploy your agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/publication-fundamentals-publish-channels?tabs=web)。
- **Achievement code vs 另外的 Applied Skills 評測。** 完成本課程可讓學員在 Microsoft Learn
  profile 上兌換 **achievement code**——這只記錄課程完成，並非計分評測。
  [Microsoft Applied Skills: Build an agent in Microsoft Copilot Studio](https://learn.microsoft.com/en-us/credentials/applied-skills/build-an-agent-in-microsoft-copilot-studio/)
  是另一個**獨立報名、獨立計分**的評測，學員需自行安排時間參加——本課程為此做準備，但不包含在
  課程內。

## 5. 逐模組備課指南

### M01 — Get started with Microsoft Copilot Studio

**學習目標**
- Create agents。
- Work with topics and generative AI。
- Understand Copilot Studio experience and harness options。

**講解重點**
- 什麼是 agent：使用 generative AI／LLM 協助處理複雜認知任務的智慧助理；agent 分布在
  **retrieval → task → autonomous** 的光譜上（這是非正式分類，並非官方技術分類）。
- Responsible AI：fairness、reliability & safety、privacy & security、inclusiveness、
  transparency、accountability。
- 三種 harness：Standard、Microsoft Copilot（原稱 GitHub Copilot），以及 Customer Conversation
  （面向客戶的語音／聊天 agent，可升級給真人客服；本課程 labs 未涵蓋）。目前官方 labs
  同時涵蓋 Standard 與 Microsoft Copilot harness。
- Experience 與 harness 是分開的選擇。Microsoft Copilot experience 使用 **Build / Preview /
  Evaluate / Monitor**，而不是 classic topic/tools/settings 分區。兩種 harness 之間**沒有
  in-place switch**；preview copy-based upgrade 會從 Standard 建立另一個 Microsoft Copilot
  harness agent，但不會遷移 knowledge sources、Power Fx expressions 或 child agents。
- Environments：首次登入會自動建立一個 default environment；如需依區域／組織／資料落地需求增加
  environment，可透過 Power Platform admin center 新增；建立 agent 前務必先確認目標
  environment。
- 建立 agent 的方式：Microsoft 365 Copilot Agent Builder（declarative agent——no-code、適合小型
  團隊／個人、僅能使用 Graph 知識）vs Copilot Studio（多步驟 workflow、connector、
  compliance/governance、可廣泛發布）vs Microsoft Foundry（code-first、完整掌控 model/data）。
  declarative agent 可以 **copy 到 Copilot Studio** 以取得更多能力。
- 撰寫 agent instructions 的架構：Role、Scope、Context、Tone、Error handling。
- 測試：**Test** panel；generative orchestration 用 **activity map**；classic orchestration 用
  **Track between topics**。
- Security：**No authentication** / **Authenticate with Microsoft**（預設值；Teams、Power
  Apps、M365 Copilot）/ **Authenticate manually**（Entra ID 或 OAuth 2.0，可用於任何 channel）。

**Demo / Lab 連結**
- Lab：[00 — ILT setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html)
- Standard harness：[standard-01 — Create agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- Microsoft Copilot harness：[01 — Create a benefits agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)

**常見問題 / 坑**
- 「我該用哪個 harness 建立 agent？」——需要明確、deterministic topic path 時優先選 Standard；
  需要由 instructions、skills、tools 驅動 planning 時選 Microsoft Copilot。現有 production
  agent 不會 in-place 轉換；若使用 preview upgrade，發布新 copy 前必須逐一驗證未遷移的元件。
- 需確認學員能回答的知識檢查重點：什麼代表 agent 中的一段對話路徑（是 **topic**，不是
  channel/entity/variable）；Copilot in Copilot Studio 主要用途為何（透過自然語言**加速 agent
  建立**，不是自動化網站搜尋或部署到多平台）；如何測試 agent（點選 **Test** 按鈕，不是部署到
  Azure 或發布到測試網站）。

**重要連結**
- [M01 module page](https://learn.microsoft.com/en-us/training/modules/power-virtual-agents-bots/)
- [Create and delete agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-first-bot?tabs=web)
- [Quickstart: create and deploy an agent with the standard harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/fundamentals-get-started)
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience)
- [Publish and deploy your agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/publication-fundamentals-publish-channels?tabs=web)
- [Security and governance](https://learn.microsoft.com/en-us/microsoft-copilot-studio/security-and-governance)
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)

### M02 — Design agent conversations using topics

**學習目標**
- Create topics in Microsoft Copilot Studio。
- Define the conversation path with nodes。
- Manage topics。
- Work with variables。
- Work with entities。

**講解重點**
- Topic 是可重複使用的對話流程，可**從空白建立**或**從描述配合 Copilot 建立**。每個 agent 都內建
  **system topics**（Conversation Start、Conversational boosting、End of Conversation、
  Escalate、Fallback、Multiple Topics Matched、On Error、Reset Conversation、Sign in），可停用／
  編輯但不可刪除；maker 另外新增 **custom topics**。
- **Conversational boosting** 與 **Fallback** 都在 unknown intent 時觸發，但 boosting **先**
  執行；只有 boosting 給不出答案時，Fallback 才會觸發。
- Topic 撰寫最佳實務：切成小 topic、建立可重複使用的 topic、避免 trigger phrase 重疊（重疊會導致
  「Multiple Topics Matched」）、用 **entity** 收斂近似重複的 topic（例如用一個 `Order` topic +
  一個 `FoodType` entity，取代三個各自獨立的訂購 topic）。
- Entities：prebuilt（person、location、numbers、dates、colors）、**closed list**（少量列舉值，
  可加 synonym）、以及 **regex**（採用 .NET regular-expression 語法）——用在 question node 的
  「Identify」設定中，抽取並存入 variable。
- Variable 作用範圍：**topic**（預設，僅限該 topic）、**global**（`Global.` 前綴，全域可用）、
  **system**（唯讀，例如 `System.Conversation.Id`）、**environment**（Power Platform 設定值）。

**Demo / Lab 連結**
- Standard harness：[standard-02 — Manage topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- Microsoft Copilot harness：[02 — Create an equipment agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)

**常見問題 / 坑**
- 需確認學員能回答的知識檢查重點：選擇 **Fallback**（不是「On error」/「Multiple Topics
  Matched」/「Conversational boosting」）在未匹配查詢升級前先詢問澄清問題；用 **Add a tool**
  node（不是「Ask a question」）從 topic 中呼叫 workflow/connector；認出只有帶
  **`global.`** 前綴的 variable（例如 `global.UserName`）才能在所有 topic 中使用。
- 常見的坑：學員以為 Fallback topic 會在每次未匹配訊息時都觸發，但如果 Conversational boosting
  先從 knowledge 成功答出，Fallback 就不會執行。

**重要連結**
- [M02 module page](https://learn.microsoft.com/en-us/training/modules/copilot-studio-topics/)
- [Create and edit topics](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-create-edit-topics?tabs=webApp)
- [Use system topics](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-system-topics?tabs=webApp)
- [Manage topics](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-topic-management?tabs=webApp)
- [Follow topic authoring best practices](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/topic-authoring-best-practices)
- [Use entities and slot filling in agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-entities-slot-filling)
- [.NET regular expressions](https://learn.microsoft.com/en-us/dotnet/standard/base-types/regular-expressions)
- [Variables overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-variables-about)
- [Work with global variables](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-variables-bot?tabs=webApp)

### M03 — Build intelligent agents in Microsoft Copilot Studio

**學習目標**
- Create and configure an agent to use generative AI。
- Add knowledge sources to an agent。
- Configure knowledge sources for generative answers。

**講解重點**
- Generative answers 有兩種用途：**specific knowledge sources**（依你加入的資料 grounded）與
  **general knowledge**（「Allow ungrounded responses」——模型自身的訓練知識）。若 agent 必須只能
  依所提供的資料回答，應關閉 general knowledge。
- 支援的 knowledge source：file upload、SharePoint/OneDrive、public website、Azure AI Search、
  Dataverse、Bing custom search、Power Platform/Copilot connector 等等。
- **Copilot connectors vs Power Platform connectors 作為 knowledge。** Copilot connectors 會把
  非 Microsoft 資料索引到 Microsoft Graph，提供可廣泛重複使用的 semantic grounding；
  Power Platform connectors 則即時存取來源系統，也能用於不複製資料的 preview knowledge
  情境。選擇 indexed search 或 live API access 時，請參考
  [comparison guide](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-graph-vs-power-platform-connectors)。
- Public website 限制：URL 不可重新導向到不同的頂層網站、不可要求身分驗證、最多只能深入兩層
  subpath（結尾的斜線沒問題）。
- Document upload 限制：最多 **500 個檔案**，每個最大 **512 MB**；上傳的檔案存放在 Dataverse
  並建立索引（可能需要數分鐘——Status 變成 Ready 前無法使用），且其內容**對所有 agent 使用者可見，
  不受檔案層級權限限制**。
- Dataverse table 作為 knowledge 需要 **Authenticate with Microsoft**；你可以為每個欄位加入
  synonym 與 glossary term 以強化 grounding。
- Knowledge source 可標記為 **official/trusted source**，如此其答案就不需顯示「請自行驗證」的
  提示（適用於未驗證的來源）。
- **Generative answers node**（預設存在於 Conversational boosting topic 中）可設定：add
  knowledge、restrict knowledge 到特定來源、web search、allow general knowledge、content
  moderation level，以及 save-LLM-response 模式（Complete response vs Text only）。

**Demo / Lab 連結**
- Standard harness：[standard-03 — Manage knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- Microsoft Copilot harness：[03 — Create a task-notification agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)

**常見問題 / 坑**
- 需確認學員能回答的知識檢查重點：Generative answers feature 在選項中可以直接連接哪種資料來源
  （**public-facing website**——不是 internal site、個人 OneDrive 上的 PDF，或 GitHub 檔案）；
  document upload 的最大 **512 MB** 限制；**Conversational boosting topic** 是能在不建立
  topic 的情況下，從多個來源呈現資訊的功能。
- 常見的坑：學員以為上傳文件的權限會依使用者區分——請提醒他們，一旦文件被加為 knowledge，其內容
  對所有 agent 使用者可見，無關原始檔案的存取控制。

**重要連結**
- [M03 module page](https://learn.microsoft.com/en-us/training/modules/copilot-studio-knowledge/)
- [Knowledge sources summary](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-copilot-studio)
- [Add knowledge to an existing agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-existing-copilot)
- [Add Power Platform connectors as knowledge (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-real-time-connectors)
- [Compare Copilot connectors and Power Platform connectors as knowledge sources](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-graph-vs-power-platform-connectors)
- [Add a generative answers node](https://learn.microsoft.com/en-us/microsoft-copilot-studio/nlu-boost-node)

### M04 — Add structured automation to agents in Microsoft Copilot Studio

**學習目標**
- Create workflows (agent flows) in Copilot Studio for use as tools by agents。
- Add workflows as tools to agents in Copilot Studio。
- Use variables to pass information between workflows and agents。

**講解重點**
- 術語提醒：Microsoft 正把「agent flows」重新命名為「Copilot Studio workflows」——投影片與 UI
  中兩種說法都可能出現。
- Agent flow 是**確定性的**、預先定義的動作序列（含 condition、loop、
  multi-stage/conditional approval）——是 agent 自身推理能力之外「可靠執行者」的角色；connector
  tool 則是對某個服務的直接單次呼叫。
- 使用 [connector reference overview](https://learn.microsoft.com/en-us/connectors/connector-reference/)
  檢查 connector 支援的產品、tier、release status、publisher，以及 connector-specific
  documentation，再決定要用於 tool 或 workflow。
- Workflow 若要能作為 agent tool 使用，必須符合：trigger 為 **When an agent calls the flow**；
  response action 為 **Respond to the agent**，且設定為**同步**（非非同步），須在 **100 秒**
  限制內回應；workflow 必須位於 **Dataverse solution** 中、已**發布**、關聯了 **Copilot Studio
  plan**，且參數只能使用 **string、number 或 boolean**。
- 建立 workflow 有兩種方式：視覺化 **designer**（canvas，含 action/condition/loop），或
  **natural language**（描述後在 designer 中精修）。
- 從 Flows 頁面建立的 workflow 會自動出現在 **Tools registry**；若缺少上述兩個必要的
  trigger/action，就無法加入為 tool。
- 為 workflow 命名時要有意義且唯一——orchestrator 會依此名稱（連同其描述）決定何時呼叫它。

**Demo / Lab 連結**
- Standard harness：[standard-04 — Use workflows as tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- Microsoft Copilot harness：[04 — Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)

**常見問題 / 坑**
- 需確認學員能回答的知識檢查重點：哪些資料型別是合法的 workflow-tool input parameter
  （**Boolean**、Number 與 String——不是任意型別如 Date 或 Email）；用 **Custom value** 從
  variable 填入 workflow input；用**agent instructions**（不是「Knowledge」或「Fill using」）來
  影響 generative AI 何時決定呼叫某個 workflow tool。
- 常見的坑：學員嘗試把 workflow 設成非同步回應，然後納悶為何無法加為 tool——response action
  必須是同步的。

**重要連結**
- [M04 module page](https://learn.microsoft.com/en-us/training/modules/copilot-studio-structured-automation/)
- [Agent flows overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/flows-overview)
- [Use agent flows with your agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-flow)
- [Create an agent flow as a tool](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-flow-create)
- [Use connectors in Copilot Studio agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)
- [Connector reference overview](https://learn.microsoft.com/en-us/connectors/connector-reference/)

## 6. 預期學員問題 Q&A

- **「這門課有證書嗎？」** 課程本身不發放 skill-based 證書——完成課程可讓你在 Microsoft Learn
  profile 上兌換 **achievement code**。**Applied Skills** 證照（*Build an agent in Microsoft
  Copilot Studio*）是另一個獨立報名、獨立計分的評測，本課程為此做準備，但不包含在課程內。
- **「我在 Lab 2 建的 agent 會延續到 Lab 3 嗎？」** 不會——每個 lab 都是獨立的；每個 lab 都要建立
  全新的 environment 與 solution。
- **「Lab 截圖跟我看到的 UI 不一樣，怎麼辦？」** Copilot Studio 的 UI 變動頻繁；請先自行嘗試釐清
  細微差異（這也是真實雲端產品工作的一部分），真的卡住才問講師。如果發現真正的落差，應回報到
  課程的 GitHub repository，讓 Microsoft 更新 lab 說明。
- **「Microsoft 365 Copilot 的 declarative agent 跟 Copilot Studio agent 有什麼差別？」**
  Declarative agent（用 Agent Builder 建立）是 no-code、適用個人／團隊規模，且只能以 Microsoft
  Graph 內容（email、Teams、SharePoint/OneDrive）作為 grounding。Copilot Studio agent 支援
  多步驟 workflow、外部系統整合、更廣的發布範圍，以及企業級 governance/compliance 控制——
  declarative agent 也可以 copy 到 Copilot Studio 以取得這些能力。
- **「我的實際專案應該用 Microsoft Copilot experience 嗎？」** 應依情境需要的 agent 行為選
  harness，而不是依 UI 外觀選。兩者沒有 in-place switch；preview copy-based upgrade 可由
  Standard 建立 Microsoft Copilot harness copy，但 knowledge sources、Power Fx expressions 與
  child agents 不會被遷移。學員必須在依賴該 copy 前逐一檢查並重建這些元件。

## 7. 課前準備清單（開課前 1–2 天）

- 確認 **Skillable** training key 兌換與登入仍正常（只需兌換一次；效期 6 個月）。
- 確認環境已備妥：具備 Copilot Studio 存取權／授權的 Power Platform environment（若使用沒有
  授權的 ALH lab environment，請先啟動 Copilot Studio trial）。
- 開課前重新驗證連結：`.venv/` 與 `.superpowers/` 底下的任何 SDD ledger 都是本機／未受版控的
  檔案，**在全新 clone 中並不存在**。請先建立一次性的 venv（`python -m venv .venv`），再從已
  提交的 `README.md` 與 `docs/*.md` 擷取所有連結、產生一份**當下、暫時性**的 `label | url`
  ledger，然後執行
  `.venv\Scripts\python.exe .github\skills\course-prep\scripts\link_check.py <你產生的 ledger 檔>`，
  確認自上次開課後沒有 Learn/lab 連結失效或變動。
- 執行 seed-data 健康檢查：先跑離線測試套件
  （`pwsh -NoProfile -File seed-data\tests\Test-SeedEngine.ps1`），再於開課前 **4–24 小時**
  跑一次真實的 `.\run.ps1`，讓 Microsoft Graph 完成對 SharePoint 內容的索引，agent 才搜得到。
- 確認可用 `admin@moneyyu.com` 登入，且已 seed 的內容（Team、channel、SharePoint site/list、
  OneDrive 檔案、Inbox thread）仍與 [`docs/demo-environment.zh-TW.md`](demo-environment.zh-TW.md)
  第 6 節一致——該文件也記載了 safe runbook 與已知限制。
- 確認發布／channel 就緒：Lab 1 與 demo 所使用的 tenant/environment 確實可以把 agent 發布到
  Microsoft Teams channel。

## 8. 講師小技巧

- **哪些該現場 demo、哪些該用 prebuilt backup：** 如果沒有 live 的 Copilot Studio 存取權，deck
  中已附上截圖可供講解，取代現場 demo。M03/M04 建議優先使用 prebuilt 的 seed-data 內容
  （SharePoint 政策文件、Service Catalog/IT Tickets list），而非現場建立 demo 資料——這能節省
  準備時間，且內容已經過驗證（見 [`docs/demo-environment.zh-TW.md`](demo-environment.zh-TW.md)）。
- **時間搶救：** 超過 50% 的課堂時間是動手做 labs——不要講太多而壓縮 lab 時間。如果進度落後，
  可以把知識檢查問題穿插進講解內容，而不是另外安排時間逐題複習，或挪到隔天一開始做簡短複習。
- **Standard vs Microsoft Copilot harness 的 UI 差異：** 官方課程現在將兩條 track 分開。
  Standard `standard-01`–`standard-04` 用於 deterministic topic 與 workflow labs；Microsoft
  Copilot `01`–`04` 使用單一 Build/Preview/Evaluate/Monitor experience，處理
  instruction、knowledge、tool、workflow、evaluation 與 publish。請讓學員留在相符的 track，
  不要把預期的 UI 差異誤當成操作失敗來排除。
- Agent-building labs（以及 Copilot 撰寫的 topics/內容）的結果，在不同班級之間、甚至同一班級的
  不同學員之間，都可能有明顯差異——請事先設好這個期待。

## 9. 參考

- Learning path：[Create agents in Microsoft Copilot Studio](https://learn.microsoft.com/en-us/training/paths/create-extend-custom-copilots-microsoft-copilot-studio/)
- Lab setup：[00 — ILT setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html)
- Standard harness labs：[standard-01](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html) · [standard-02](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html) · [standard-03](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html) · [standard-04](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- Microsoft Copilot harness labs：[01](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html) · [02](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html) · [03](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html) · [04](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- 自訂 Tailwind Traders labs：[course hub](index.md) · [Retail](retail/index.md) · [Electronics Manufacturing](electronics-manufacturing/index.md) · [Automotive Manufacturing](automotive-manufacturing/index.md)
- Lab repo 壓縮檔：[mslearn-copilotstudio (main.zip)](https://github.com/MicrosoftLearning/mslearn-copilotstudio/archive/refs/heads/main.zip)
- Harness 指引：[Upgrade an agent from Standard to Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)
- Applied Skills 證照：[Build an agent in Microsoft Copilot Studio](https://learn.microsoft.com/en-us/credentials/applied-skills/build-an-agent-in-microsoft-copilot-studio/)
- 本課程其他講師文件：[`docs/demo-environment.zh-TW.md`](demo-environment.zh-TW.md)；面向學員的
  `README.md`（講師備課請勿修改此檔）。
