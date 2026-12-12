# PL-7008 Teaching Guide — Trainer Preparation

> 🌐 **Language** — **English** | [繁體中文](teaching-guide.zh-TW.md)

> **Trainer-only.** This document is not part of the attendee-facing `README.md`. See also
> [`docs/demo-environment.md`](demo-environment.md) for how to prepare and safely run the M365
> seed-data backend that this guide's demos and labs rely on.

## 1. Course overview

- **Current title:** *Create agents in Microsoft Copilot Studio*.
- ⚠️ **Up-front warning:** an older 6-module README and a zh-TW 01–07 slide deck for this course
  exist in this repository's history and are **retired/stale**. Use the **English 01–04 deck**
  (`PL-7008-ENU-Powerpoint_Introduction/01/02/03/04/Conclusion.pptx`) and the current
  `README.md`. Do not reuse the old 6-module content or the zh-TW deck for this delivery.
- **Audience:** people who use Microsoft Copilot Studio to solve business problems with custom
  agents. They know Copilot Studio's capabilities and limitations at a working level, are
  self-directed and solution-focused, and are comfortable using technology to solve business
  problems — but may not have formal IT training.
- **Prerequisites:** familiarity with Microsoft Copilot Studio, Microsoft Teams, and Microsoft
  Power Platform; basic data modeling, UX design, requirements analysis, and process analysis
  skills.
- **Positioning:** this course teaches the core skills for the **Create agents in Microsoft
  Copilot Studio** Applied Skill and for day-to-day agent building in Copilot Studio.
- **Delivery length:** designed for **one full day**, including labs, with the exact pacing
  depending on student interest and questions.

## 2. Current 4-module map and custom Lab 05 capstone

| # | Module | Lab(s) |
| - | --- | --- |
| Setup | Lab environment setup | `00-ILT-setup` |
| M01 | Get started with Microsoft Copilot Studio | Standard: `standard-01-create-agents`; Microsoft Copilot: `01-create-benefits-agent` |
| M02 | Design agent conversations using topics | Standard: `standard-02-manage-topics`; Microsoft Copilot: `02-create-equipment-agent` |
| M03 | Build intelligent agents in Microsoft Copilot Studio | Standard: `standard-03-knowledge`; Microsoft Copilot: `03-create-task-notification-agent` |
| M04 | Add structured automation to agents in Microsoft Copilot Studio | Standard: `standard-04-workflow-tools`; Microsoft Copilot: `04-evaluate-publish-support-agent` |
| Custom Lab 05 | A2A connected-agents capstone | PL-7008 custom sequence only: `standard-05-multi-agent-a2a` and `copilot-05-multi-agent-a2a` |

The official Microsoft Learn labs remain **independent exercises**. The Tailwind Traders custom
labs are a different delivery option: for each BU and harness, keep one persistent environment and
extend the same main agent through five progressive labs. Lab 05 connects two specialist agents to
that main agent and compares Copilot Studio **Connected Agents** with external A2A. The Standard
main agents are `Mega Sale Operations Agent`, `FATP Operations Agent`, and
`EV Launch Operations Agent`; the Microsoft Copilot main agents are
`Retail Operations Assistant`, `FATP Operations Assistant`, and
`EV Launch Operations Assistant`.

| Module | Official Standard lab | Official Microsoft Copilot lab | Retail custom labs | Electronics custom labs | Automotive custom labs |
| --- | --- | --- | --- | --- | --- |
| M01 | [standard-01](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html) | [01 — Benefits agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html) | [Standard](retail/standard-01-create-agents/en/index.md) · [Microsoft Copilot](retail/copilot-01-policy-agent/en/index.md) | [Standard](electronics-manufacturing/standard-01-create-agents/en/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-01-policy-agent/en/index.md) | [Standard](automotive-manufacturing/standard-01-create-agents/en/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-01-policy-agent/en/index.md) |
| M02 | [standard-02](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html) | [02 — Equipment agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html) | [Standard](retail/standard-02-manage-topics/en/index.md) · [Microsoft Copilot](retail/copilot-02-knowledge-tools-skills/en/index.md) | [Standard](electronics-manufacturing/standard-02-manage-topics/en/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-02-knowledge-tools-skills/en/index.md) | [Standard](automotive-manufacturing/standard-02-manage-topics/en/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-02-knowledge-tools-skills/en/index.md) |
| M03 | [standard-03](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html) | [03 — Task notification agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html) | [Standard](retail/standard-03-manage-knowledge/en/index.md) · [Microsoft Copilot](retail/copilot-03-workflow-automation/en/index.md) | [Standard](electronics-manufacturing/standard-03-manage-knowledge/en/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-03-workflow-automation/en/index.md) | [Standard](automotive-manufacturing/standard-03-manage-knowledge/en/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-03-workflow-automation/en/index.md) |
| M04 | [standard-04](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html) | [04 — Evaluate and publish](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html) | [Standard](retail/standard-04-workflow-tools/en/index.md) · [Microsoft Copilot](retail/copilot-04-evaluate-publish/en/index.md) | [Standard](electronics-manufacturing/standard-04-workflow-tools/en/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-04-evaluate-publish/en/index.md) | [Standard](automotive-manufacturing/standard-04-workflow-tools/en/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-04-evaluate-publish/en/index.md) |
| Lab 05 | — | — | [Standard](retail/standard-05-multi-agent-a2a/en/index.md) · [Microsoft Copilot](retail/copilot-05-multi-agent-a2a/en/index.md) | [Standard](electronics-manufacturing/standard-05-multi-agent-a2a/en/index.md) · [Microsoft Copilot](electronics-manufacturing/copilot-05-multi-agent-a2a/en/index.md) | [Standard](automotive-manufacturing/standard-05-multi-agent-a2a/en/index.md) · [Microsoft Copilot](automotive-manufacturing/copilot-05-multi-agent-a2a/en/index.md) |

## 3. Recommended agenda and timing

> This is a **recommended instructor plan**, not an official Microsoft-published duration. The
> Trainer Preparation Guide only states per-activity estimates and that the course "is expected to
> take 1 full (8 hour) day, including labs (with breaks taken into consideration)." The table below
> adds a realistic set of breaks/lunch around those per-activity estimates.

| Time | Activity |
| --- | --- |
| 09:00 – 09:15 | Course introduction |
| 09:15 – 09:25 | Lab 0 — Lab setup |
| 09:25 – 10:10 | M01 — Get started with Microsoft Copilot Studio |
| 10:10 – 10:20 | Break |
| 10:20 – 11:05 | Lab 1 — Create agents with Copilot Studio |
| 11:05 – 11:25 | M02 — Design agent conversations using topics |
| 11:25 – 12:10 | Lab 2 — Manage topics in Copilot Studio agents |
| 12:10 – 13:00 | Lunch |
| 13:00 – 13:30 | M03 — Build intelligent agents in Microsoft Copilot Studio |
| 13:30 – 14:30 | Lab 3 — Manage knowledge in Copilot Studio agents |
| 14:30 – 14:40 | Break |
| 14:40 – 15:10 | M04 — Add structured automation to agents |
| 15:10 – 15:55 | Lab 4 — Use workflows as tools |
| 15:55 – 16:20 | Standard-track recap and Microsoft Copilot harness decision points |
| 16:20 – 16:30 | Wrap-up, survey, achievement code |

Adjust for your own classroom activities (ad-hoc demos, discussions, games) that aren't in the
slide deck.

For a custom PL-7008 delivery, reserve one full day for **one harness track of five labs**. The
minimum protected blocks are setup 30 minutes; Labs 01–04 in the sequence shown above with at least
90 minutes for Copilot Lab 02 and 120 minutes for Copilot Lab 04; and **75–90 minutes for Lab 05**.
Use 90 minutes for the Retail and Electronics Copilot capstones and at least 75 minutes for
Automotive, so learners can connect, test, publish, and verify the specialist routing. A mixed
Standard + Microsoft Copilot workshop therefore needs **two full days**. Do not place the A2A
capstone into an optional end-of-day recap.

Copilot Lab 02 contains an intentional split:

| Part | Delivery status | Required result |
| --- | --- | --- |
| Phase A — fixed `Custom value` OData lesson | **Required live lesson** | The imported table is accepted at 1,500 rows; learners copy only the 2-3 Logical Names required by `Filter rows` and `Sort By`, omit the optional `Select columns` input, and run one fixed, audited `List rows from selected environment` query with `Row count = 50`. |
| Phase B — `Fill with AI` across multiple slices | Optional live-build/truncate point | The retained inventory tool still must be run successfully against **two different approved slices** before Lab 04. |
| Read-only Workflow wrapper around Dataverse `List rows from selected environment` | Optional live-build/truncate point | If selected, it is the only retained inventory tool; the direct `List rows from selected environment` tool must be disabled or removed. The same two-slice and zero-call checks still apply. |

Exact catch-up rule: after the required Phase A succeeds, a class may stop the Phase B or wrapper
build to recover time, but that does **not** reduce the acceptance result. Before starting Lab 04,
each learner must (1) have exactly one retained inventory tool, (2) run prompts for two different
slices and inspect the actual OData filter and returned rows in Activity, and (3) run a prompt with a
missing or ambiguous location code and verify the tool is called **zero times**. If time ran out
before class, use the instructor's approved preconfigured tool and reserve 15–20 minutes at the next
break or immediately before Lab 04 to complete these checks. If the two-slice and zero-call results
are still not demonstrated, mark Lab 04 **not completed**; a single Phase A query never substitutes
for this catch-up.

## 4. Cross-cutting concepts

Introduce these early and reinforce them across modules:

- **Progressive custom-lab continuity and realistic scale.** In the Tailwind Traders custom
  sequence, each harness has one main agent from Lab 01 through Lab 05; learners add knowledge,
  topics, tools, workflows, evaluation, and connected agents instead of starting over. The supplied
  catalog, inventory, and tracker assets contain exactly **1,500 rows** per file. Validate the
  imported count and the documented terminal control row rather than estimating readiness from
  elapsed time.
- **Standard harness vs Microsoft Copilot harness.** The harness is the runtime that decides when to
  call the model, what to send it, and which tools to invoke. Standard harness = you author
  topics/triggers/nodes and the agent follows the paths you built (predictable, rule-based).
  Microsoft Copilot harness (formerly GitHub Copilot harness) = you author
  instructions/skills/tools/workflows and the agent reasons out its own plan (multi-step,
  reasoning-heavy). **There is no in-place switch.** A preview copy-based upgrade from Standard
  creates a separate Microsoft Copilot harness agent, and knowledge sources, Power Fx expressions,
  and child agents are not migrated. The official curriculum now supplies both harness tracks. See
  [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
  and [Upgrade an agent from Standard to Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness).
- **Topics (deterministic paths) vs generative orchestration.** Classic orchestration matches one
  topic via trigger phrases and calls tools explicitly from inside that topic. Generative
  orchestration (the default for new agents) picks topics, tools, knowledge, and other agents by
  their names/descriptions and builds a plan — adaptive, but less explicitly controlled. See
  [Create and edit topics](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-create-edit-topics?tabs=webApp)
  and [Orchestrate agent behavior with generative AI](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions).
- **Knowledge grounding and generative answers.** Knowledge sources (files, SharePoint, public
  websites, Dataverse, connectors) ground the agent's generative answers in real data. In the
  Standard harness, "Allow ungrounded responses" (general knowledge) is a separate, independently
  toggled setting; the Microsoft Copilot harness has no equivalent general-knowledge switch and
  controls broad public web search with **Search all websites** in the Knowledge configuration.
  See [Knowledge sources summary](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-copilot-studio),
  [Add knowledge to a Microsoft Copilot agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/knowledge-add-existing-copilot),
  and [Add a generative answers node](https://learn.microsoft.com/en-us/microsoft-copilot-studio/nlu-boost-node).
- **Agent flows vs connector tools.** An agent flow is a deterministic, predefined multi-step
  automation (conditions, loops, approvals) that runs the same way every time; a connector tool is
  a direct, one-shot call into an external service. Both are "tools" the orchestrator can select.
  See [Agent flows overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/flows-overview)
  and [Use connectors in Copilot Studio agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors).
- **Security/governance, environment/solution boundaries, testing/publishing.** Authentication is
  harness-specific: Standard-harness agents can use **No authentication**, **Authenticate with
  Microsoft** (default), or manual authentication, while Microsoft Copilot-harness agents support
  **No authentication** and **Authenticate with Microsoft**. Environments are containers for
  agents, data, and access controls, and must always be selected deliberately before creating an
  agent. Standard-harness agents are tested in the **Test** pane (with the activity map for
  generative orchestration, or **Track between topics** for classic orchestration); Microsoft
  Copilot-harness agents are tested in **Preview** with **Debug mode** and the activity trace before
  publishing to a channel such as Teams. See
  [Security and governance](https://learn.microsoft.com/en-us/microsoft-copilot-studio/security-and-governance),
  [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience),
  and [Publish and deploy your agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/publication-fundamentals-publish-channels?tabs=web).
- **Achievement code vs the separate Applied Skills assessment.** Completing this course lets a
  student redeem an **achievement code** (via their Microsoft Learn profile) that only records
  course completion — it is not a graded assessment. The
  [Microsoft Applied Skills: Build an agent in Microsoft Copilot Studio](https://learn.microsoft.com/en-us/credentials/applied-skills/build-an-agent-in-microsoft-copilot-studio/)
  credential is a **separate, independently booked, graded** assessment students take on their own
  time — this course prepares them for it but does not include it.

## 5. Module-by-module guide

### M01 — Get started with Microsoft Copilot Studio

**Learning objectives**
- Create agents.
- Work with topics and generative AI.
- Understand Copilot Studio experience and harness options.

**Teaching points**
- What is an agent: intelligent AI assistants using generative AI/LLMs to assist with complex
  cognitive tasks; agents range across a **retrieval → task → autonomous** spectrum (these are
  informal categories, not official technical classifications).
- Responsible AI: fairness, reliability & safety, privacy & security, inclusiveness, transparency,
  accountability.
- Three harnesses: Standard, Microsoft Copilot (formerly GitHub Copilot), and Customer Conversation
  (customer-facing voice/chat agents that can escalate to a human representative; not covered by
  these labs). The current official labs cover both the Standard and Microsoft Copilot harnesses.
- Experience and harness are separate choices. The Microsoft Copilot experience presents
  **Build / Preview / Evaluate / Monitor** rather than the classic topic/tools/settings layout.
  There is **no in-place switch** between harnesses. The preview copy-based Standard upgrade creates
  a separate Microsoft Copilot harness agent, but it does not migrate knowledge sources, Power Fx
  expressions, or child agents.
- Environments: a default environment is created on first sign-in; add more via the Power Platform
  admin center for regions/orgs/data-residency needs; always confirm the target environment before
  creating an agent.
- Ways to build agents: Microsoft 365 Copilot Agent Builder (declarative agents — no-code, small
  team/personal, Graph-knowledge-only) vs Copilot Studio (multi-step workflows, connectors,
  compliance/governance, broad publishing) vs Microsoft Foundry (code-first, full model/data
  control). A declarative agent can be **copied into Copilot Studio** to gain more capability.
- Crafting agent instructions: Role, Scope, Context, Tone, Error handling.
- Testing: the **Test** panel; the **activity map** for generative orchestration; **Track between
  topics** for classic orchestration.
- Security: **No authentication** / **Authenticate with Microsoft** (default; Teams, Power Apps,
  M365 Copilot) / **Authenticate manually** (Entra ID or OAuth 2.0, any channel).

**Demo/Lab links**
- Lab: [00 — ILT setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html)
- Standard harness: [standard-01 — Create agents](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html)
- Microsoft Copilot harness: [01 — Create a benefits agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html)

**Common questions/pitfalls**
- "Which harness should I build in?" — choose Standard when explicit deterministic topics and
  paths are the priority; choose Microsoft Copilot when instruction/skill/tool-driven planning is
  the priority. Existing production agents do not convert in place. If using the preview upgrade,
  validate every omitted component before publishing the new copy.
- Knowledge-check topics to verify students can explain: what represents a conversational path in
  an agent (a **topic**, not a channel/entity/variable); what Copilot in Copilot Studio is
  primarily for (accelerating agent creation via natural language, not automating website
  searches or deploying to multiple platforms); how to test an agent (the **Test** button, not
  deploying to Azure or publishing to a test site).

**Important verified links**
- [M01 module page](https://learn.microsoft.com/en-us/training/modules/power-virtual-agents-bots/)
- [Create and delete agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-first-bot?tabs=web)
- [Quickstart: create and deploy an agent with the standard harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/fundamentals-get-started)
- [Work with Power Platform environments](https://learn.microsoft.com/en-us/microsoft-copilot-studio/environments-first-run-experience)
- [Publish and deploy your agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/publication-fundamentals-publish-channels?tabs=web)
- [Security and governance](https://learn.microsoft.com/en-us/microsoft-copilot-studio/security-and-governance)
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)

### M02 — Design agent conversations using topics

**Learning objectives**
- Create topics in Microsoft Copilot Studio.
- Define the conversation path with nodes.
- Manage topics.
- Work with variables.
- Work with entities.

**Teaching points**
- A topic is a reusable conversation flow, created **from blank** or **from a description with
  Copilot**. Every agent ships with **system topics** (Conversation Start, Conversational
  boosting, End of Conversation, Escalate, Fallback, Multiple Topics Matched, On Error, Reset
  Conversation, Sign in) that can be disabled/edited but not deleted; makers add **custom topics**.
- **Conversational boosting** and **Fallback** both trigger on unknown intent, but boosting runs
  **first**; Fallback only fires if boosting produces no answer.
- Topic authoring best practices: bite-size topics, reusable topics, avoid trigger-phrase overlap
  (overlap causes "Multiple Topics Matched"), and use **entities** to collapse near-duplicate
  topics (e.g. one `Order` topic + a `FoodType` entity instead of three separate order topics).
- Entities: prebuilt (person, location, numbers, dates, colors), **closed list** (small enumerated
  value sets, with synonyms), and **regex** (uses .NET regular-expression syntax) — used in a
  question node's "Identify" setting to extract and save input to a variable.
- Variable scopes: **topic** (default, limited to the topic), **global** (`Global.` prefix,
  available everywhere), **system** (read-only, e.g. `System.Conversation.Id`), and **environment**
  (Power Platform configuration values).

**Demo/Lab links**
- Standard harness: [standard-02 — Manage topics](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html)
- Microsoft Copilot harness: [02 — Create an equipment agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html)

**Common questions/pitfalls**
- Knowledge-check topics to verify: choosing **Fallback** (not "On error"/"Multiple Topics
  Matched"/"Conversational boosting") to ask clarifying questions before an unmatched query
  escalates; using an **Add a tool** node (not "Ask a question") to call a workflow/connector from
  a topic; recognizing that only a **`global.`**-prefixed variable (e.g. `global.UserName`) is
  available across every topic.
- Common pitfall: students expect the Fallback topic to fire on every unmatched message, but if
  Conversational boosting successfully answers from knowledge first, Fallback never runs.

**Important verified links**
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

**Learning objectives**
- Create and configure an agent to use generative AI.
- Add knowledge sources to an agent.
- Configure knowledge sources for generative answers.

**Teaching points**
- Generative answers can use the **specific knowledge sources** configured for an agent. In the
  **Standard harness**, "Allow ungrounded responses" controls the model's own general knowledge;
  disable it when that track must answer only from supplied data. In the **Microsoft Copilot
  harness**, that general-knowledge toggle does not exist. The **Search all websites** control in
  **Knowledge** disables broad public-web retrieval; it does not disable the model's built-in
  knowledge. A new Microsoft Copilot harness agent enables **Search all websites** by default, so
  Copilot Studio blocks adding a specific website URL until the toggle is turned off or the
  **Search all websites** chip is removed with `×` in **Knowledge**. See
  [Add a public website as a knowledge source (Microsoft Copilot)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/knowledge-add-public-website).
- Supported knowledge sources: file upload, SharePoint/OneDrive, public websites, Azure AI Search,
  Dataverse, Bing custom search, Power Platform/Copilot connectors, and more.
- **Copilot connectors vs Power Platform connectors as knowledge.** Copilot connectors index
  non-Microsoft data into Microsoft Graph for broad, reusable semantic grounding; Power Platform
  connectors access source systems in real time, including preview knowledge scenarios with no
  data replication. Use the
  [comparison guide](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-graph-vs-power-platform-connectors)
  when choosing between indexed search and live API access.
- Public website constraints: the URL must not redirect to a different top-level site, can't
  require authentication, and can only go up to two subpaths deep (a trailing slash is fine).
- Document upload constraints: up to **500 files**, each up to **512 MB**; uploaded files are
  stored in Dataverse, indexed (may take several minutes — not usable until Status = Ready), and
  their contents are **visible to every agent user regardless of file-level permissions**.
- Dataverse tables as knowledge require **Authenticate with Microsoft**; you can add synonyms and
  glossary terms per column to improve grounding.
- A knowledge source can be marked as an **official/trusted source** so its answers don't need the
  "verify this" caveat shown for unverified sources.
- The **Generative answers node** (default in the Conversational boosting topic) exposes: add
  knowledge, restrict knowledge to specific sources, web search, allow general knowledge, content
  moderation level, and save-LLM-response mode (Complete response vs Text only).

**Demo/Lab links**
- Standard harness: [standard-03 — Manage knowledge](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html)
- Microsoft Copilot harness: [03 — Create a task-notification agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html)

**Common questions/pitfalls**
- Knowledge-check topics to verify: which data source the Generative answers feature can connect
  to directly among the options given (a **public-facing website** — not an internal site, a
  personal OneDrive-hosted PDF, or a GitHub file); the **512 MB** maximum document upload size; the
  **Conversational boosting topic** as the feature that answers from multiple sources without
  requiring topics to be authored for each.
- Common pitfall: students assume uploaded document permissions are respected per-user — remind
  them that document contents are visible to **all** agent users once added as knowledge,
  regardless of the source file's own access controls.

**Important verified links**
- [M03 module page](https://learn.microsoft.com/en-us/training/modules/copilot-studio-knowledge/)
- [Knowledge sources summary](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-copilot-studio)
- [Add knowledge to an existing agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-add-existing-copilot)
- [Add Power Platform connectors as knowledge (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-real-time-connectors)
- [Compare Copilot connectors and Power Platform connectors as knowledge sources](https://learn.microsoft.com/en-us/microsoft-copilot-studio/knowledge-graph-vs-power-platform-connectors)
- [Add a generative answers node](https://learn.microsoft.com/en-us/microsoft-copilot-studio/nlu-boost-node)

### M04 — Add structured automation to agents in Microsoft Copilot Studio

**Learning objectives**
- Create workflows (agent flows) in Copilot Studio for use as tools by agents.
- Add workflows as tools to agents in Copilot Studio.
- Use variables to pass information between workflows and agents.

**Teaching points**
- Terminology note: Microsoft is renaming "agent flows" to "Copilot Studio workflows" — expect to
  see both terms in slides and the UI.
- Agent flows are **deterministic**, predefined action sequences (with conditions, loops,
  multi-stage/conditional approvals) — the "reliable executor" complement to the agent's own
  reasoning; connector tools are direct one-shot calls into a service.
- Use the [connector reference overview](https://learn.microsoft.com/en-us/connectors/connector-reference/)
  to check a connector's supported products, tier, release status, publisher, and detailed
  connector-specific documentation before selecting it for a tool or workflow.
- Requirements for a workflow to be usable as an agent tool: trigger = **When an agent calls the
  flow**; response action = **Respond to the agent**, configured **synchronous** (not
  asynchronous), responding within the **100-second** limit; the workflow must live in a
  **Dataverse solution**, be **published**, have a **Copilot Studio plan** associated, and use only
  **string, number, or boolean** parameters.
- Two ways to build a workflow: the visual **designer** (canvas, actions/conditions/loops), or
  **natural language** (describe it, then refine in the designer).
- Workflows created from the Flows page automatically appear in the **Tools registry**; a workflow
  missing the two required trigger/action pieces above cannot be added as a tool.
- Name the workflow meaningfully and uniquely — the orchestrator uses that name (plus its
  description) to decide when to call it.

**Demo/Lab links**
- Standard harness: [standard-04 — Use workflows as tools](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- Microsoft Copilot harness: [04 — Evaluate and publish a support agent](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)

**Common questions/pitfalls**
- Knowledge-check topics to verify: which data types are valid workflow-tool input parameters
  (**Boolean**, Number, and String — not arbitrary types like Date or Email); using **Custom
  value** to fill a workflow input from a variable; using **agent instructions** (not "Knowledge"
  or "Fill using") to influence when generative AI decides to call a given workflow tool.
- Common pitfall: students try to make a workflow respond asynchronously and then wonder why it
  can't be added as a tool — the response action must be synchronous.

**Important verified links**
- [M04 module page](https://learn.microsoft.com/en-us/training/modules/copilot-studio-structured-automation/)
- [Agent flows overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/flows-overview)
- [Use agent flows with your agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-flow)
- [Create an agent flow as a tool](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-flow-create)
- [Use connectors in Copilot Studio agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)
- [Connector reference overview](https://learn.microsoft.com/en-us/connectors/connector-reference/)

## 6. Expected learner Q&A

- **"Do I get a certificate from this course?"** No skill-based credential is issued by the course
  itself — completing it lets you redeem an **achievement code** on your Microsoft Learn profile.
  The **Applied Skills** credential (*Build an agent in Microsoft Copilot Studio*) is a separate,
  independently booked and graded assessment that this course prepares you for.
- **"Will the agent I build in Lab 2 carry over into Lab 3?"** It depends on which sequence you are
  teaching. The official Microsoft Learn labs are independent and may create separate agents or
  environments. In the PL-7008 Tailwind Traders custom sequence, the answer is **yes**: keep the
  same main agent, environment, connections, Dataverse tables, and (when used) workbook through
  Labs 01–05. The Standard and Microsoft Copilot tracks still use separate harness-specific main
  agents.
- **"The lab screenshots don't match what I see in the UI — what do I do?"** Copilot Studio's UI
  changes frequently; work through subtle mismatches yourself first (this mirrors real-world cloud
  product work), and only ask the trainer if you're genuinely stuck. If you find a real mismatch,
  it should be reported in the course's GitHub repository so Microsoft can update the lab
  instructions.
- **"What's the difference between a Microsoft 365 Copilot declarative agent and a Copilot Studio
  agent?"** Declarative agents (built with Agent Builder) are no-code, personal/team-scale, and
  grounded only in Microsoft Graph content (email, Teams, SharePoint/OneDrive). Copilot Studio
  agents support multi-step workflows, external system integration, broader publishing, and
  enterprise governance/compliance controls — and a declarative agent can be copied into Copilot
  Studio to gain those capabilities.
- **"Should I use the Microsoft Copilot experience for my real project?"** Select the harness from
  the behavior the scenario needs, not from the UI presentation. There is no in-place switch. The
  preview copy-based upgrade can create a Microsoft Copilot harness copy from Standard, but
  knowledge sources, Power Fx expressions, and child agents are not migrated; learners must inspect
  and rebuild those parts before relying on the copy.
- **"Does custom Lab 05 build an external A2A endpoint?"** No. The required capstone uses Copilot
  Studio **Connected Agents** in the same environment and harness: two published specialists are
  attached to the preserved main agent, then tested for correct delegation and no regression. The
  lab compares this with the open external Agent2Agent protocol, but does not require an A2A host,
  public agent card, Entra app registration, or endpoint deployment.

## 7. Pre-class checklist (1–2 days before)

- Confirm your **Skillable** training key redemption and login still work (redeem once; valid 6
  months).
- Choose the delivery sequence deliberately. The official Microsoft Learn labs can use their
  isolated setup, but the Tailwind Traders custom sequence requires one **persistent** Power
  Platform environment per learner/track, with enough lifetime to keep the same main agent,
  Dataverse tables, connections, workflows, and tests from Lab 01 through Lab 05.
- Prepare the generated data at full scale. Verify that every Catalog/Inventory CSV for the chosen
  BU/language contains exactly **1,500 rows** and the documented terminal control key. Open the
  matching 1,500-row Excel tracker and confirm its named table is intact. Dataverse CSV import is
  required for the custom catalog/inventory work; OneDrive for Business + **Excel Online
  (Business)** is required for the Standard Lab 04 tracker step.
- Preflight licensing and governance. Confirm Copilot Studio access, Premium-connector
  entitlement, and the target tenant's DLP classifications for **Microsoft Dataverse**, workflows,
  Outlook, Teams, **Excel Online (Business)**, and any approved Skill/tool connections. Do not
  bypass a blocked connector. Confirm [Copilot Credits](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/billing-credit-overview)
  are available for Preview, Dataverse tool calls, workflows, connected agents, and
  **Evaluate**.
- Confirm Microsoft Teams publication and the exact approved channel. Also test sign-in and
  publishing with the account model attendees will use, not only with an administrator.
- Complete a **target-tenant delivery sign-off** with an ordinary attendee account: (1) import the
  1,500-row CSV and verify the final control key; (2) retain exactly one Dataverse inventory tool
  and prove two different approved slices return the expected rows while a missing location code
  causes zero tool calls; (3) run `Capability use` and confirm it selects and executes that same
  tool; (4) verify both Lab 05 specialists delegate correctly and an ordinary policy query stays
  with the main agent. Passing local scripts or repository validators alone is not this sign-off.
- Re-verify links before delivery: `.venv/` and any SDD ledger under `.superpowers/` are
  local/untracked and are **not** present in a fresh clone. Create the venv once
  (`python -m venv .venv`), generate a **current, temporary** `label | url` ledger by extracting
  every link from the committed `README.md` and `docs/*.md` files, then run
  `.venv\Scripts\python.exe .github\skills\course-prep\scripts\link_check.py <your-ledger-file>`
  so no Learn/lab links have moved or gone stale since the last delivery.
- Run the seed-data health check: the offline suite
  (`pwsh -NoProfile -File seed-data\tests\Test-SeedEngine.ps1`), then a live `.\run.ps1` **4–24
  hours** before class so Microsoft Graph finishes indexing the SharePoint content the agents will
  ground against.
- Confirm you can sign in as `admin@moneyyu.com` and that the seeded content (Team, channel,
  SharePoint site/lists, OneDrive files, Inbox threads) still matches
  [`docs/demo-environment.md`](demo-environment.md) section 6 — see that document for the safe
  runbook and known limitations.
- Confirm publishing/channel readiness: that the tenant/environment used for Lab 1 and demos can
  actually publish an agent to a Microsoft Teams channel.

## 8. Instructor tips

- **What to demo live vs. use the prebuilt backup:** if you don't have live Copilot Studio access,
  the deck includes screenshots you can talk through instead of a live demo. For M03/M04, prefer
  the prebuilt seed-data content (SharePoint policies, Service Catalog/IT Tickets lists) over
  building demo data live — it saves setup time and is already verified (see
  [`docs/demo-environment.md`](demo-environment.md)).
- **Timing rescue:** over 50% of class time is hands-on labs — don't over-talk and crowd out lab
  time. If you're behind schedule, sprinkle knowledge-check questions into the lecture instead of
  a dedicated review, or move them to a short review at the start of the next day. For a custom
  Microsoft Copilot track, protect the Phase A fixed OData lesson and the full Lab 05 capstone.
  Only truncate Phase B or the Workflow-wrapper construction, then complete the exact two-slice
  catch-up before Lab 04.
- **Standard vs Microsoft Copilot harness UI differences:** the official curriculum now separates
  the two tracks. The official labs remain `standard-01`–`standard-04` and `01`–`04`; the
  Tailwind Traders custom sequence adds a fifth capstone in each track. Use the Standard
  `standard-01`–`standard-05` sequence for deterministic topic/workflow plus Connected Agents work,
  and the Microsoft Copilot `copilot-01`–`copilot-05` sequence for instruction, knowledge, tool,
  workflow, evaluation, publish, and connected-agent work in the
  Build/Preview/Evaluate/Monitor experience. Keep the learner on the matching track instead of
  troubleshooting an expected UI difference as though it were a failed step.
- Results from agent-building labs (and Copilot-authored topics/content) can differ meaningfully
  between classes and even between students in the same class — set that expectation up front.

## 9. References

- Learning path: [Create agents in Microsoft Copilot Studio](https://learn.microsoft.com/en-us/training/paths/create-extend-custom-copilots-microsoft-copilot-studio/)
- Lab setup: [00 — ILT setup](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/00-ILT-setup.html)
- Standard harness labs: [standard-01](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-01-create-agents.html) · [standard-02](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-02-manage-topics.html) · [standard-03](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-03-knowledge.html) · [standard-04](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/standard-04-workflow-tools.html)
- Microsoft Copilot harness labs: [01](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/01-create-benefits-agent.html) · [02](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/02-create-equipment-agent.html) · [03](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/03-create-task-notification-agent.html) · [04](https://microsoftlearning.github.io/mslearn-copilotstudio/Instructions/Labs/04-evaluate-publish-support-agent.html)
- Custom Tailwind Traders labs: [course hub](index.md) · [Retail](retail/index.md) · [Electronics Manufacturing](electronics-manufacturing/index.md) · [Automotive Manufacturing](automotive-manufacturing/index.md) — five progressive labs per harness, with Lab 05 as the connected-agents capstone.
- Lab repo archive: [mslearn-copilotstudio (main.zip)](https://github.com/MicrosoftLearning/mslearn-copilotstudio/archive/refs/heads/main.zip)
- Harness guidance: [Upgrade an agent from Standard to Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)
- Connected-agent guidance: [Connect to an existing Copilot Studio agent](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-copilot-studio-agent) · [Microsoft Copilot connected agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/add-agent-connected)
- A2A comparison: [Connect to an agent over A2A](https://learn.microsoft.com/en-us/microsoft-copilot-studio/add-agent-agent-to-agent)
- Evaluation: [Evaluate an agent (Microsoft Copilot)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/analytics-agent-evaluation-intro)
- Applied Skills credential: [Build an agent in Microsoft Copilot Studio](https://learn.microsoft.com/en-us/credentials/applied-skills/build-an-agent-in-microsoft-copilot-studio/)
- This course's other trainer docs: [`docs/demo-environment.md`](demo-environment.md), the
  attendee-facing `README.md` (not to be edited by trainers as prep material).
