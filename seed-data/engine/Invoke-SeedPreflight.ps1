<#
.SYNOPSIS
    Preflight collision report for a PL-7008 seeding run. Read-only.
.DESCRIPTION
    Runs BEFORE any write phase and prints the exact tenant state of every resource the
    scenario is about to touch:

      * the dated Teams team / M365 group displayName
      * the dated SharePoint site alias (group mailNickname)
      * the first-message subject of every declared email thread

    Abort rules (engine/Seed-Idempotency.ps1):
      * more than one matching team group or site group -> throw, listing ids/names only
      * a partially seeded or duplicated email thread    -> throw
      * a single existing exact resource is reported and allowed through; the owning
        phase then verifies its content and aborts if it is incomplete.

    This script performs GET requests only. It never creates, modifies or deletes
    anything, and it never matches tenant resources by wildcard.
.PARAMETER ConfigPath
    Path to the scenario config.json.
.PARAMETER EmailsPath
    Path to the emails.json data file.
.PARAMETER TeamsMessagesPath
    Path to the teams-messages.json data file.
.PARAMETER SharePointPath
    Path to the sharepoint-sites.json data file.
#>
param(
    [Parameter(Mandatory)][string]$ConfigPath,
    [Parameter(Mandatory)][string]$EmailsPath,
    [Parameter(Mandatory)][string]$TeamsMessagesPath,
    [Parameter(Mandatory)][string]$SharePointPath
)

$ErrorActionPreference = "Stop"

. "$PSScriptRoot\Seed-Idempotency.ps1"

$config = Get-Content $ConfigPath -Raw | ConvertFrom-Json
$emailData = Get-Content $EmailsPath -Raw -Encoding UTF8 | ConvertFrom-Json
$teamsData = Get-Content $TeamsMessagesPath -Raw -Encoding UTF8 | ConvertFrom-Json
$spData = Get-Content $SharePointPath -Raw -Encoding UTF8 | ConvertFrom-Json

$adminUpn = $config.adminUpn
if (-not $adminUpn) { throw "config.json is missing 'adminUpn'." }
if (-not $config.teamDisplayName) { throw "config.json is missing 'teamDisplayName'." }

function Invoke-Graph {
    param([string]$Method, [string]$Uri)
    $headers = @{ Authorization = "Bearer $($global:AccessToken)"; "Content-Type" = "application/json" }
    return Invoke-RestMethod -Method $Method -Uri $Uri -Headers $headers
}

function Get-SeedPreflightGroupsByDisplayName {
    param([Parameter(Mandatory)][string]$DisplayName)
    $escaped = $DisplayName -replace "'", "''"
    $filter = [System.Uri]::EscapeDataString("displayName eq '$escaped'")
    $r = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/groups?`$filter=$filter&`$select=id,displayName,mailNickname,resourceProvisioningOptions"
    return @($r.value)
}

function Get-SeedPreflightGroupsByAlias {
    param([Parameter(Mandatory)][string]$Alias)
    $escaped = $Alias -replace "'", "''"
    $filter = [System.Uri]::EscapeDataString("mailNickname eq '$escaped'")
    $r = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/groups?`$filter=$filter&`$select=id,displayName,mailNickname"
    return @($r.value)
}

function Get-SeedPreflightThreadState {
    param(
        [Parameter(Mandatory)][string]$AdminUpn,
        [Parameter(Mandatory)][string]$FirstSubject
    )
    $escaped = $FirstSubject -replace "'", "''"
    $filter = [System.Uri]::EscapeDataString("subject eq '$escaped'")
    $found = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/users/$AdminUpn/messages?`$filter=$filter&`$select=id,conversationId,subject&`$top=50"

    $firsts = @($found.value)
    if ($firsts.Count -eq 0) { return [pscustomobject]@{ ConversationIds = @(); MessageCount = 0 } }

    $conversationIds = @($firsts | ForEach-Object { $_.conversationId } | Where-Object { $_ } | Select-Object -Unique)
    $total = 0
    foreach ($conversationId in $conversationIds) {
        $convEscaped = $conversationId -replace "'", "''"
        $convFilter = [System.Uri]::EscapeDataString("conversationId eq '$convEscaped'")
        $conv = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/users/$AdminUpn/messages?`$filter=$convFilter&`$select=id&`$top=100"
        $total += @($conv.value).Count
    }
    return [pscustomobject]@{ ConversationIds = $conversationIds; MessageCount = $total }
}

Write-Host "`n===== Preflight Collision Report (read-only) =====" -ForegroundColor Cyan
Write-Host "  Admin mailbox: $adminUpn" -ForegroundColor Gray

$findings = @()

# --- 1. Dated Teams team / M365 group displayName ---
$teamDisplayName = $config.teamDisplayName
Write-Host "`n  [1] Team / group displayName: '$teamDisplayName'" -ForegroundColor Yellow

$groupsByName = Get-SeedPreflightGroupsByDisplayName -DisplayName $teamDisplayName
$teamGroups = @($groupsByName | Where-Object { $_.resourceProvisioningOptions -contains "Team" })

foreach ($g in $groupsByName) {
    $kind = if ($g.resourceProvisioningOptions -contains "Team") { "team group" } else { "group (no team)" }
    Write-Host "      FOUND $kind : $($g.id) | $($g.displayName) | alias=$($g.mailNickname)" -ForegroundColor Gray
}
if ($groupsByName.Count -eq 0) { Write-Host "      none - will be created" -ForegroundColor Gray }

$teamAction = Get-SeedResourceAction -Existing $teamGroups -ResourceKind 'team group' -ResourceKey $teamDisplayName
if ($groupsByName.Count -gt $teamGroups.Count -and $teamAction -eq 'Create') {
    throw ("Collision: a non-Team group already uses displayName '$teamDisplayName' " +
           "($(($groupsByName | ForEach-Object { $_.id }) -join '; ')). Resolve it manually, then re-run.")
}
Write-Host "      ACTION: $teamAction$(if ($teamAction -eq 'Reuse') { " ($($teamGroups[0].id)) - the Teams phase verifies its message set and aborts if incomplete" })" -ForegroundColor White
$findings += [pscustomobject]@{ Kind = 'TeamGroup'; Key = $teamDisplayName; Action = $teamAction; Id = $(if ($teamGroups.Count -eq 1) { $teamGroups[0].id } else { $null }) }

# --- 2. Dated SharePoint site alias ---
Write-Host "`n  [2] SharePoint site aliases" -ForegroundColor Yellow
foreach ($site in @($spData.sites)) {
    $alias = $site.alias
    $siteGroups = Get-SeedPreflightGroupsByAlias -Alias $alias
    foreach ($g in $siteGroups) {
        Write-Host "      FOUND group: $($g.id) | $($g.displayName) | alias=$($g.mailNickname)" -ForegroundColor Gray
    }
    if ($siteGroups.Count -eq 0) { Write-Host "      '$alias' none - will be created" -ForegroundColor Gray }

    $siteAction = Get-SeedResourceAction -Existing $siteGroups -ResourceKind 'site group (mailNickname)' -ResourceKey $alias
    Write-Host "      '$alias' ACTION: $siteAction$(if ($siteAction -eq 'Reuse') { " ($($siteGroups[0].id)) - lists/items/documents are verified item by item" })" -ForegroundColor White
    $findings += [pscustomobject]@{ Kind = 'SiteGroup'; Key = $alias; Action = $siteAction; Id = $(if ($siteGroups.Count -eq 1) { $siteGroups[0].id } else { $null }) }
}

# --- 3. Email thread first-message subjects ---
Write-Host "`n  [3] Email thread first-message subjects (in $adminUpn)" -ForegroundColor Yellow
foreach ($thread in @($emailData.emailThreads)) {
    $ordered = @($thread.emails | Sort-Object { $_.order })
    if ($ordered.Count -eq 0) { throw "Email thread '$($thread.threadName)' declares no messages." }
    $firstSubject = $ordered[0].subject
    $expected = $ordered.Count

    $state = Get-SeedPreflightThreadState -AdminUpn $adminUpn -FirstSubject $firstSubject
    Write-Host "      '$firstSubject' : $($state.MessageCount) existing / $expected expected" -ForegroundColor Gray
    foreach ($cid in $state.ConversationIds) { Write-Host "        conversationId: $cid" -ForegroundColor DarkGray }

    $threadAction = Get-SeedEmailThreadAction -ExistingMessageCount $state.MessageCount `
                                              -ExpectedMessageCount $expected `
                                              -ThreadKey $firstSubject
    Write-Host "      ACTION: $threadAction" -ForegroundColor White
    $findings += [pscustomobject]@{
        Kind   = 'EmailThread'
        Key    = $firstSubject
        Action = $threadAction
        Id     = ($state.ConversationIds -join ', ')
    }
}

# --- 4. Declared Teams message plan (data-side sanity check) ---
$plan = Get-SeedExpectedTeamsPlan -Channels $teamsData.channels
Write-Host "`n  [4] Declared Teams content: $($plan.TopLevelCount) top-level messages / $($plan.ReplyCount) replies" -ForegroundColor Yellow

$global:SeedPreflightResult = $findings

Write-Host "`n  No blocking collision detected. Nothing was created, modified or deleted." -ForegroundColor Green
Write-Host "===== Preflight Complete =====" -ForegroundColor Cyan
