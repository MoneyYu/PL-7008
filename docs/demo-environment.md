# PL-7008 Demo Environment — Trainer Guide

> 🌐 **Language** — **English** | [繁體中文](demo-environment.zh-TW.md)

> **Trainer-only.** This document is not part of the attendee-facing `README.md`. It exists to
> help an instructor prepare, run, and safely re-run the demo backend before and during a PL-7008
> delivery. See also [`docs/teaching-guide.md`](teaching-guide.md) for the module-by-module
> teaching notes that this environment supports.

## 1. What this course does — and does not — have

PL-7008 *Create agents in Microsoft Copilot Studio* is a **Copilot Studio / Power Platform**
course. There is **no Azure subscription and no Terraform stack** for this course — unlike other
courses in this repository family, there is nothing to `terraform apply`, and no cloud
infrastructure to provision or tear down.

Instead, the demo backend is **Microsoft 365 seed data**: a set of PowerShell scripts under
`seed-data/` that populate a real Microsoft 365 tenant (Teams, SharePoint, OneDrive, Outlook) with
a realistic IT Helpdesk scenario that the labs and demos can ground a Copilot Studio agent against.

## 2. The seed-data scenario

The exact scenario used for this delivery lives at:

```
seed-data/scenarios/pl7008-it-helpdesk-20260831/
```

Its `README.md` documents the full content set, phases, idempotency rules, and expected output in
detail; this guide summarizes the parts a trainer needs to know before class. The shared engine
that the scenario scripts call into is at `seed-data/engine/`, and the offline unit/AST test suite
is at `seed-data/tests/Test-SeedEngine.ps1`.

## 3. Environment prerequisites

Before you can run the scenario, you need:

- **A Power Platform environment** with Dataverse and Microsoft Copilot Studio access (a Copilot
  Studio user license), so you can create, test, and publish the agents the labs describe.
- **A Microsoft Entra ID app registration** (client credentials flow) whose Microsoft Graph
  **Application permissions** actually match what the seeding scripts call:
  `User.ReadWrite.All`, `Mail.Send`, `Mail.ReadWrite`,
  `Teamwork.Migrate.All`, `TeamMember.ReadWrite.All`, `Group.ReadWrite.All`, `Files.ReadWrite.All`,
  `Sites.Manage.All`, `Sites.ReadWrite.All`, `Sites.FullControl.All`.
  Historical channel messages are written through the Teams **migration** API
  (`Teamwork.Migrate.All`); this app-only set deliberately contains no message-send permission,
  because the message-send scope exists only in its *delegated* form. `TeamMember.ReadWrite.All`
  covers both membership operations the seeder performs: the preflight read of
  `GET /teams/{id}/members` that proves a **reused** team already has the admin as owner, and the
  `POST /teams/{id}/members` carrying `roles ["owner"]` in Phase 4. A read-only membership role
  cannot satisfy that POST
  ([team: add member](https://learn.microsoft.com/graph/api/team-post-members)), so consenting one
  alone leaves the run failing at Phase 4.
- **A real `config.json`** in the scenario folder, created by copying `config.json.example` and
  filling in `tenantId` / `clientId` / `clientSecret`. The real `config.json` is **local-only and
  git-ignored** (`seed-data/scenarios/*/config.json` in `.gitignore`) — only the `.example`
  template is committed. Never commit or paste a real secret anywhere.

## 4. The admin account is the ironclad rule

> **Every login, every file you open, every agent operation, every browse of SharePoint / Teams /
> Outlook, and every demo prompt you type MUST use `admin@moneyyu.com`.**

The six role accounts (`ChristieC`, `IsaiahL`, `JoniS`, `IrvinS`, `JohannaL`, `LidiaH`, all
`@moneyyu.com`) are **seed-data authors only** — they exist so the emails, Teams messages, and
list items look like they came from a real IT team. The instructor never signs in as them and does
not have their passwords. Email threads are CC'd to `admin@moneyyu.com`, the Team owner is
`admin@moneyyu.com`, and the SharePoint site owner is `admin@moneyyu.com`.

This also changes how you **phrase every demo prompt**: speak from the admin's perspective helping
a named role, never as that role.

- ❌ Wrong: *"I am Christie, can you show me my open tickets?"*
- ✅ Right: *"I (admin) am helping Christie — can you show me her open tickets?"*

## 5. Tenant identity neutrality

Two different kinds of naming apply, and they must not be mixed up:

- **Persistent user profiles** (the six role accounts' `jobTitle` / `department`) are **tenant
  defaults** and must never be customer-branded. They are re-asserted, byte-for-byte, on every
  run:

  | UPN | jobTitle | department |
  | --- | --- | --- |
  | `ChristieC@moneyyu.com` | 數位轉型專案經理 | 金融事業處 / 數位金融部 |
  | `IsaiahL@moneyyu.com` | 資深系統架構師 | 金融事業處 / 資訊科技部 |
  | `JoniS@moneyyu.com` | 資料工程師 | 金融事業處 / 資訊科技部 |
  | `IrvinS@moneyyu.com` | 風險管理副理 | 金融事業處 / 風險管理部 |
  | `JohannaL@moneyyu.com` | 法遵稽核經理 | 金融事業處 / 法令遵循部 |
  | `LidiaH@moneyyu.com` | 金融事業處 副總 | 金融事業處 |

- **Team and site names** use **course code + purpose + class date** — never customer branding —
  and doubling as the idempotency key (renaming means creating a new resource): the Team is
  `PL-7008 IT Helpdesk — 2026-08-31`, the SharePoint site alias is
  `pl7008-it-helpdesk-20260831`.

  The customer-like scenario narrative (an "IT Helpdesk" story) only appears *inside* content —
  email bodies, Teams messages, document text, and list items — never in the persistent identity
  or the Team/Site names above.

## 6. Exact live-verified results (this scenario, this tenant)

The scenario was run live against the real `moneyyu.com` tenant, with the following exact,
reproducible results:

- Team **`PL-7008 IT Helpdesk — 2026-08-31`**, id `51e15c12-73cd-49e9-bcf8-6594a59314e9`.
- Channel **`工單協作`**: **6** top-level messages + **9** replies (plus `General`, and no other
  channel — the preflight aborts on any extra channel).
- SharePoint site alias **`pl7008-it-helpdesk-20260831`**, group id
  `4fe90660-9286-49c2-9a4e-80ac20a074f1`, owned by `admin@moneyyu.com`.
- OneDrive folder **`PL7008-IT-Helpdesk`**: **5** files.
- **2** Inbox conversations: **4** messages + **3** messages.
- **3** SharePoint lists: Service Catalog (**5** items), IT Tickets (**11** items), IT Policies
  (**5** items).
- **5** SharePoint documents (the same 5 policy files, also present in OneDrive).
- The corrective run that added the missing ticket `TKT-100011` added **exactly that one item**
  (1 added / 10 skipped); the 196-leaf snapshot taken before it differs from the one taken after it
  only in the IT Tickets leaves and in the verifier's own assertion-failure count. The **two runs
  after it** both exited 0 and produced **no new
  resources, no duplicates, no list items, no messages and no files**: **72/72** read-only
  verification checks passed after each, and a snapshot diff across **196** leaf values showed
  **zero** differences between them. Those reruns are idempotent, not silent — Phase 1 still sends
  a user-profile `PATCH` per role account, and Phase 4 still re-issues its `completeMigration`
  calls and one `POST` per team member. Every one of those calls re-asserts state that already
  exists, which is why the first and second 196-leaf snapshots are identical. The offline unit/AST
  test suite passes **419/419**.

**Calendar events and Meeting Chats are intentionally not created** — Phases 5 (Calendar) and 6
(Meeting Chats) of the engine are skipped by design for this scenario. Do not expect calendar
entries or meeting-chat history when demoing.

## 7. Scenario-to-module mapping

Use the scenario content to support each of the current four labs/modules:

| Module | What the scenario supports |
| --- | --- |
| **M01** — Get started with Microsoft Copilot Studio | Create/configure/test/publish an agent; general environment orientation (the Power Platform environment and Copilot Studio access set up above). |
| **M02** — Design agent conversations using topics | Topics, entities, and variables — e.g. an entity matching `TKT-\d{6}` ticket numbers, and a closed-list entity over the 5 Service Catalog service types — for deterministic conversation behavior. |
| **M03** — Build intelligent agents in Microsoft Copilot Studio | The 5 SharePoint policy documents as a knowledge source, for grounded and generative answers. |
| **M04** — Add structured automation to agents | The Service Catalog and IT Tickets lists as agent-flow/tool targets (e.g. "Get IT Service", "Create IT Ticket", "Get IT Ticket") for structured automation. |

## 8. Safe runbook

1. Run the offline test suite first: `pwsh -NoProfile -File seed-data\tests\Test-SeedEngine.ps1`.
2. Prepare a local `config.json` (see section 3); never commit it.
3. From the scenario folder, run `.\run.ps1`.
4. Verify the run's console output (created/reused IDs) against section 6 above.

Rules that must never be broken:

- **No deletion and no wildcard cleanup** of tenant resources, ever — no script in this scenario
  deletes by display name or wildcard.
- Files are **skipped by exact name match**; if a live-tenant reviewer or an instructor has
  hand-edited a same-named file's content, that edit is **retained** — the seeder will not
  overwrite it.
- Reading Teams channel messages normally uses Graph **v1.0**; the read path falls back to
  **beta** only for the exact case of a missing read permission (`403`) on the v1.0 endpoint.
  **Writes always stay on v1.0** — the beta fallback is read-only.

## 9. Known limitations

- **Beta read fallback dependency**: the channel-message read fallback depends on the Graph
  **beta** endpoint, which carries no compatibility guarantee and could change without notice.
- **Client secret must match tenant/app**: the client secret in `config.json` must belong to the
  **same** `tenantId` and `clientId` (app registration) that the scenario was configured against;
  a valid secret for a different app/tenant pair will not work.
- **Filename is a presence key, not a content hash**: OneDrive/SharePoint file idempotency is
  decided by exact file name, not by comparing file contents — see section 8 above.
- **The source engine in the `Work` repository remains unpatched**: the idempotency and fail-fast
  fixes made while porting this engine were applied only to `seed-data/` in **this** repository;
  the original source copy is unsafe to run as-is until its own fixes are ported separately.
- **Calendar and Meeting Chats scripts are unhardened and unused** in this scenario (see section
  6) — do not enable Phases 5/6 without first applying the same TDD rigor used for the phases
  that are actually exercised here.

Do not include any secret value (in particular, the client secret) in this document, in commit
messages, or in any log you keep. Tenant ID and client ID are identifiers, not secrets, but still
avoid pasting them into shared or public locations unnecessarily.
