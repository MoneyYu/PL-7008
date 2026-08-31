# Repository instructions for PL-7008

Concise, non-obvious rules for working in this repository. Keep additions here short and
behavioral — this is not a place for narrative history.

## Course identity

- The current course is **4 modules** (M01–M04) plus a setup lab; see `README.md` and
  `docs/teaching-guide.md`. An older 6-module README and a zh-TW 01–07 slide deck exist in this
  repo's history and are **stale** — do not resurrect or extend them.
- `README.md` is the **attendee-facing**, English-only HackMD course reference. Do not edit it as
  part of trainer/prep work; it is a separate deliverable with its own verified link ledger.
- Trainer-private material lives under `docs/` as **bilingual pairs**
  (`docs/<name>.md` English + `docs/<name>.zh-TW.md` Traditional Chinese) that **reciprocally
  link** to each other via the first non-title line (`> 🌐 **Language** — ...` /
  `> 🌐 **語言** — ...`). Keep product names, commands, paths, URLs, and other technical terms in
  English inside the zh-TW files.

## Demo environment (no Terraform)

- This course has **no Azure/Terraform stack**. `seed-data/` is the demo backend: PowerShell
  scripts that seed a Microsoft 365 tenant (Teams, SharePoint, OneDrive, Outlook) via Microsoft
  Graph. See `docs/demo-environment.md` before touching anything under `seed-data/`.
- Layout: `seed-data/engine/` (shared, reusable helpers), `seed-data/scenarios/<dated-name>/`
  (one scenario per delivery date), `seed-data/tests/Test-SeedEngine.ps1` (offline unit/AST
  suite, no live Graph calls, no Pester).
- Scenario/Team/Site naming is **course code + purpose + class date**
  (e.g. `pl7008-it-helpdesk-20260831`, `PL-7008 IT Helpdesk — 2026-08-31`) — this name is the
  idempotency key; renaming creates a new resource. Persistent user-profile identity
  (`jobTitle`/`department` for the six seeded role accounts) must stay at the exact tenant-default
  values already declared in the scenario's `user-profiles.json` — never customer-branded. These
  are the six exact tenant-neutral UPN / jobTitle / department tuples (do **not** add `admin@moneyyu.com`
  to this list — admin is always the demo operator, never assigned a role):
  - `ChristieC@moneyyu.com` / 數位轉型專案經理 / 金融事業處 / 數位金融部
  - `IsaiahL@moneyyu.com` / 資深系統架構師 / 金融事業處 / 資訊科技部
  - `JoniS@moneyyu.com` / 資料工程師 / 金融事業處 / 資訊科技部
  - `IrvinS@moneyyu.com` / 風險管理副理 / 金融事業處 / 風險管理部
  - `JohannaL@moneyyu.com` / 法遵稽核經理 / 金融事業處 / 法令遵循部
  - `LidiaH@moneyyu.com` / 金融事業處 副總 / 金融事業處
  Customer-like scenario narrative belongs only inside content (emails, messages, documents, list
  items), never in persistent identity or Team/Site names.
- **Admin-only demo rule:** every login, file open, agent operation, SharePoint/Teams/Outlook
  browse, and demo prompt uses `admin@moneyyu.com`. The seeded role accounts are content authors
  only — never sign in as them. Phrase demo prompts as the admin helping a named role (e.g. "I
  (admin) am helping Christie…"), never as that role.
- **Never** delete by display name or wildcard, and never run automatic cleanup, against the
  shared tenant. Any script that needs to remove a stale resource must be pointed at an exact,
  verified resource ID by a human.

## What is not committed

- The real per-scenario `seed-data/scenarios/*/config.json` (only `config.json.example` is
  committed) — see `.gitignore`.
- `.venv/`, run/verification logs, `.superpowers/` (SDD working files), and `PPT/` (IRM-protected
  courseware) — all git-ignored; do not add exceptions for them.

## Required verification before/after changes

- Before changing anything under `seed-data/`, and again after any fix, run:
  `pwsh -NoProfile -File seed-data\tests\Test-SeedEngine.ps1`.
- PowerShell changes in `seed-data/` follow **TDD**: write/extend the test first, capture a RED
  run, then implement, then capture GREEN. Engine and scenario scripts must **fail closed** —
  unexpected errors throw rather than log-and-continue; only known idempotent "already
  exists/completed" conditions are absorbed explicitly.
- `.venv/` and any URL ledger under `.superpowers/` are **local/untracked** — a fresh clone has
  neither. Before running the link checker: (1) create the venv once with
  `python -m venv .venv` (the checker only needs the standard library, no extra packages); (2)
  generate a **current, temporary** `label | url` ledger by extracting every link from the
  committed `README.md` and `docs/*.md` files — never assume a `.superpowers/sdd/plan/urls.txt`
  ledger already exists or is shipped, it is private SDD working state; then (3) run
  `.venv\Scripts\python.exe .github\skills\course-prep\scripts\link_check.py <your-ledger-file>`.
  Re-verify all links and videos before each delivery — a link that was live in a prior delivery
  is not assumed still live.
- Videos referenced anywhere in course materials must be confirmed **LIVE** and on an
  **OFFICIAL** Microsoft channel (see `link_check.py`'s YouTube oEmbed check) — never a
  third-party creator, even if the content looks correct.

## Seed-data lessons learned

- Any lesson, gotcha, or fix discovered while working with `seed-data/` must be folded back into
  `.github/skills/m365-demo-data-seeding/SKILL.md` so the next scenario/course doesn't repeat it.

## Unused/unhardened code paths

- Calendar and Meeting Chats phases in the seed engine are **skipped by design** for this course's
  scenario and are **unhardened and unused** — do not enable them without applying the same
  TDD rigor used for the phases that are actually exercised.
