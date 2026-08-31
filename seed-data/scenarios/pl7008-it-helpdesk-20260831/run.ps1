<#
.SYNOPSIS
    One-click execution script for the PL-7008 Scenario A (IT Helpdesk) demo data seeding,
    dated for the 2026-08-31 delivery.
.DESCRIPTION
    Phases:
      Phase 0  : Connect — App token (no browser login needed)
      Phase 0.5: Preflight collision report (read-only) — verifies an existing dated Team's
                 channels and message/reply content, then aborts before Phase 1 on any
                 ambiguous, partial or unexpected state
      Phase 1  : Update user profiles (re-asserts the moneyyu tenant default identity)
      Phase 2  : Upload IT policy files to admin OneDrive (PL7008-IT-Helpdesk folder)
      Phase 3  : Seed Outlook email threads (historical IT support cases — RAG context)
      Phase 4  : Seed Teams team + channel messages (Teams migration API)
      Phase 5  : Skipped — calendar not needed for IT helpdesk RAG
      Phase 6  : Skipped — meeting chats not needed for IT helpdesk RAG
      Phase 7  : Seed SharePoint site (PL-7008 — IT Helpdesk — 2026-08-31) + 3 lists + items + docs

    Idempotency (truthful description):
      * User profiles              : re-applied every run (PATCH with the declared values).
      * OneDrive / SharePoint files: uploaded only when the exact filename is absent from the
                                     target folder or document library. An existing file is
                                     left untouched, so a re-run adds no new file version.
      * SharePoint site, lists, items  : reused when they already exist (alias / displayName / Title).
      * Email threads                  : created only when the admin INBOX holds 0 messages for
                                         the thread; skipped when the thread is exactly complete;
                                         a partial or duplicated thread ABORTS the run. Deleted
                                         Items and Sent Items never count.
      * Teams team + messages          : created when absent; skipped when the existing dated team
                                         already holds the complete declared message/reply set;
                                         an incomplete or unexpected existing team ABORTS the run
                                         in Phase 0.5, before anything is written.
      * Teams migration completion     : channel level then team level, on every run — an
                                         already-completed migration is treated as success.

    Fail-fast: every phase runs through Invoke-SeedPhase. Any unexpected failure stops the run,
    prints the failing phase, returns a nonzero process exit code, and never prints the success
    banner. Nothing in this scenario ever deletes a tenant resource.
.PARAMETER Industry
    Industry profile to apply. Only `technology` ships with this scenario — it re-asserts the
    permanent moneyyu tenant identity instead of overwriting it with customer branding.
.NOTES
    Run from an external PowerShell 7 session (not the VS Code terminal):
      cd seed-data\scenarios\pl7008-it-helpdesk-20260831
      .\run.ps1
#>
param(
    [ValidateSet("technology")]
    [string]$Industry = "technology"
)

$ErrorActionPreference = "Stop"

$ScriptRoot = $PSScriptRoot
$EngineDir  = Join-Path $ScriptRoot "..\..\engine" | Resolve-Path
$ConfigPath = Join-Path $ScriptRoot "config.json"

# Fail-fast wrapper: any unexpected phase failure ends the process with a nonzero exit code
# before the success banner can be printed.
function Invoke-SeedPhase {
    param(
        [Parameter(Mandatory)][string]$Name,
        [Parameter(Mandatory)][scriptblock]$Action
    )
    Write-Host "`n━━━━━ $Name ━━━━━" -ForegroundColor Magenta
    try {
        & $Action
    } catch {
        Write-Host "`n╔══════════════════════════════════════════════════════════╗" -ForegroundColor Red
        Write-Host   "║  PHASE FAILED — run aborted, nothing was cleaned up      ║" -ForegroundColor Red
        Write-Host   "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Red
        Write-Host "  Phase : $Name" -ForegroundColor Red
        Write-Host "  Error : $($_.Exception.Message)" -ForegroundColor Red
        if ($_.ScriptStackTrace) { Write-Host "  Stack : $($_.ScriptStackTrace)" -ForegroundColor DarkRed }
        exit 1
    }
}

if (-not (Test-Path $ConfigPath)) {
    Write-Host "ERROR: config.json 不存在。請先複製 config.json.example 為 config.json 並填入 tenantId / clientId / clientSecret 等欄位。" -ForegroundColor Red
    Write-Host "       Expected at: $ConfigPath" -ForegroundColor Red
    exit 1
}

$config = Get-Content $ConfigPath -Raw | ConvertFrom-Json

Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  PL-7008 — Scenario A (IT Helpdesk) Demo Seeder          ║" -ForegroundColor Cyan
Write-Host "║  Scenario: pl7008-it-helpdesk-20260831                   ║" -ForegroundColor Cyan
Write-Host "║  Course:   PL-7008 Build Copilot Studio agents           ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""
Write-Host "Engine:   $EngineDir" -ForegroundColor Gray
Write-Host "Config:   $ConfigPath" -ForegroundColor Gray
Write-Host "Team:     $($config.teamDisplayName)" -ForegroundColor Gray
Write-Host "Industry: $Industry" -ForegroundColor Gray
Write-Host "Time:     $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')" -ForegroundColor Gray

$profilesPath   = Join-Path $ScriptRoot "user-profiles.json"
$filesManifest  = Join-Path $ScriptRoot "files-manifest.json"
$emailsPath     = Join-Path $ScriptRoot "emails.json"
$teamsPath      = Join-Path $ScriptRoot "teams-messages.json"
$sharepointPath = Join-Path $ScriptRoot "sharepoint-sites.json"

# ═══════════════════════════════════════════════════════
# Phase 0: CONNECT (App token only)
# ═══════════════════════════════════════════════════════
Invoke-SeedPhase -Name "Phase 0: Connecting to Microsoft Graph" -Action {
    $connectResult = & "$EngineDir\Connect-GraphApp.ps1" -ConfigPath $ConfigPath
    $global:AccessToken = $connectResult.AccessToken
    if (-not $global:AccessToken) { throw "Connect-GraphApp.ps1 returned no access token." }
    Write-Host "[Connect] All operations use App Permissions (no browser login needed)" -ForegroundColor Green
}

# ═══════════════════════════════════════════════════════
# Phase 0.5: PREFLIGHT (read-only collision report + content verification)
# ═══════════════════════════════════════════════════════
Invoke-SeedPhase -Name "Phase 0.5: Preflight collision report" -Action {
    . "$EngineDir\Invoke-SeedPreflight.ps1" -ConfigPath $ConfigPath -EmailsPath $emailsPath `
        -TeamsMessagesPath $teamsPath -SharePointPath $sharepointPath
}

# ═══════════════════════════════════════════════════════
# Phase 1: Update User Profiles (tenant default identity)
# ═══════════════════════════════════════════════════════
Invoke-SeedPhase -Name "Phase 1: Updating User Profiles ($Industry)" -Action {
    . "$EngineDir\Invoke-SeedUserProfiles.ps1" -ConfigPath $ConfigPath -ProfilesPath $profilesPath -Industry $Industry
}

# ═══════════════════════════════════════════════════════
# Phase 2: Upload IT Policy Files to Admin OneDrive
# ═══════════════════════════════════════════════════════
Invoke-SeedPhase -Name "Phase 2: Uploading Files to OneDrive" -Action {
    . "$EngineDir\Invoke-UploadFiles.ps1" -ConfigPath $ConfigPath -FilesManifestPath $filesManifest
}

# ═══════════════════════════════════════════════════════
# Phase 3: Seed Outlook Email Threads (historical IT cases)
# ═══════════════════════════════════════════════════════
Invoke-SeedPhase -Name "Phase 3: Seeding Outlook Email Threads" -Action {
    . "$EngineDir\Invoke-SeedEmails.ps1" -ConfigPath $ConfigPath -EmailsPath $emailsPath
}

# ═══════════════════════════════════════════════════════
# Phase 4: Seed Teams Team + Channel Messages (Migration API)
# ═══════════════════════════════════════════════════════
Invoke-SeedPhase -Name "Phase 4: Seeding Teams Channels + Messages" -Action {
    . "$EngineDir\Invoke-SeedTeamsChannel.ps1" -ConfigPath $ConfigPath -TeamsMessagesPath $teamsPath
}

# ═══════════════════════════════════════════════════════
# Phase 5 / 6: SKIPPED (not needed for IT helpdesk RAG)
# ═══════════════════════════════════════════════════════
Write-Host "`n━━━━━ Phase 5: Calendar Events — SKIPPED ━━━━━" -ForegroundColor DarkGray
Write-Host "[Skip] Scenario A 不需要 calendar — Copilot agent 不會用到 meeting context" -ForegroundColor DarkGray
Write-Host "`n━━━━━ Phase 6: Meeting Chats — SKIPPED ━━━━━" -ForegroundColor DarkGray
Write-Host "[Skip] Scenario A 不需要 meeting group chats" -ForegroundColor DarkGray

# ═══════════════════════════════════════════════════════
# Phase 7: Seed SharePoint Site (THE KEY PHASE — agent backend)
# ═══════════════════════════════════════════════════════
Invoke-SeedPhase -Name "Phase 7: Seeding SharePoint Site" -Action {
    . "$EngineDir\Invoke-SeedSharePoint.ps1" -ConfigPath $ConfigPath -SharePointPath $sharepointPath
}

# ═══════════════════════════════════════════════════════
# Created / reused resource ledger
# ═══════════════════════════════════════════════════════
Write-Host "`n━━━━━ Resource ledger ━━━━━" -ForegroundColor Magenta
if ($global:SeedEmailResults) {
    foreach ($r in $global:SeedEmailResults) {
        Write-Host "  Email  [$($r.Action)] $($r.Subject) -> $($r.ConversationId)" -ForegroundColor Gray
    }
}
if ($global:SeedTeamsResult) {
    Write-Host "  Team   [$($global:SeedTeamsResult.TeamAction)] $($global:SeedTeamsResult.TeamDisplayName) -> $($global:SeedTeamsResult.TeamId)" -ForegroundColor Gray
    foreach ($c in $global:SeedTeamsResult.Channels) {
        Write-Host "  Chan   [$($c.MessageAction)] $($c.ChannelName) -> $($c.ChannelId)" -ForegroundColor Gray
    }
}
if ($global:SeedSharePointResults) {
    foreach ($s in $global:SeedSharePointResults) {
        Write-Host "  Site   $($s.Alias) -> groupId $($s.GroupId) | siteId $($s.SiteId)" -ForegroundColor Gray
    }
}

# ═══════════════════════════════════════════════════════
# Done
# ═══════════════════════════════════════════════════════
Write-Host ""
Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  All phases completed!                                   ║" -ForegroundColor Green
Write-Host "║                                                          ║" -ForegroundColor Green
Write-Host "║  在 admin@moneyyu.com 帳號驗證：                          ║" -ForegroundColor Green
Write-Host "║  1. Outlook    → 2 個 IT 支援 email thread               ║" -ForegroundColor Green
Write-Host "║  2. Teams      → PL-7008 IT Helpdesk — 2026-08-31        ║" -ForegroundColor Green
Write-Host "║                  / 工單協作 channel（6 訊息 + 9 回覆）    ║" -ForegroundColor Green
Write-Host "║  3. OneDrive   → PL7008-IT-Helpdesk 資料夾（5 檔）        ║" -ForegroundColor Green
Write-Host "║  4. SharePoint → pl7008-it-helpdesk-20260831 site         ║" -ForegroundColor Green
Write-Host "║                  + 3 lists（Service Catalog /            ║" -ForegroundColor Green
Write-Host "║                    IT Tickets / IT Policies）             ║" -ForegroundColor Green
Write-Host "║                  + ~20 items + 5 PDF/DOCX 文件            ║" -ForegroundColor Green
Write-Host "║                                                          ║" -ForegroundColor Green
Write-Host "║  No browser login required — all App Permissions.        ║" -ForegroundColor Green
Write-Host "║  建議課前 4-24 小時跑一次，讓 Copilot 完成索引。          ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Green
exit 0
