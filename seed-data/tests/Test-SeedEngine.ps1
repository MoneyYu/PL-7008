<#
.SYNOPSIS
    Native PowerShell test harness for the PL-7008 M365 seed engine.
.DESCRIPTION
    No external dependency (no Pester). Exits nonzero when any assertion fails.

    Coverage:
      * Pure helper functions in engine/Seed-Idempotency.ps1 are executed for real
        (cardinality, email-thread state, content normalization/hashing, Teams
        channel state comparison, idempotent-error predicates).
      * Scenario data invariants (dated names, tenant-neutral profiles, message
        counts, no real config.json, binary signatures).
      * AST / source invariants for integration points that must never call live
        Microsoft Graph from a unit test (which helper each engine script consumes,
        replies endpoint usage, both completeMigration levels, catch-blocks that
        must rethrow, no DELETE verbs).
      * One real child-process test: run.ps1 with a missing config must exit
        nonzero and must not print the success banner.
.NOTES
    Run:  pwsh -NoProfile -File seed-data\tests\Test-SeedEngine.ps1
#>
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

# ───────────────────────────────────────────────────────
# Paths
# ───────────────────────────────────────────────────────
$TestsDir    = $PSScriptRoot
$SeedRoot    = Split-Path $TestsDir -Parent
$EngineDir   = Join-Path $SeedRoot 'engine'
$ScenarioId  = 'pl7008-it-helpdesk-20260831'
$ScenarioDir = Join-Path (Join-Path $SeedRoot 'scenarios') $ScenarioId
$HelperPath  = Join-Path $EngineDir 'Seed-Idempotency.ps1'

# Engine scripts this scenario actually executes — the fail-fast rules apply to these.
$ScenarioEngineScripts = @(
    'Seed-Idempotency.ps1'
    'Connect-GraphApp.ps1'
    'Invoke-SeedPreflight.ps1'
    'Invoke-SeedUserProfiles.ps1'
    'Invoke-UploadFiles.ps1'
    'Invoke-SeedEmails.ps1'
    'Invoke-SeedTeamsChannel.ps1'
    'Invoke-SeedSharePoint.ps1'
)

# Functions whose catch blocks are allowed to swallow (bounded polling loops that
# throw / return $null to a caller which throws once the budget is exhausted).
$PollingFunctionAllowList = @(
    'Wait-ForSiteProvisioning'
    'Wait-SeedForMailboxMessage'
    'Wait-SeedForTeamProvisioning'
)

# ───────────────────────────────────────────────────────
# Assertion primitives
# ───────────────────────────────────────────────────────
$script:Passed = 0
$script:Failed = 0
$script:FailedNames = @()

function Write-Section {
    param([string]$Title)
    Write-Host ""
    Write-Host "── $Title " -ForegroundColor Cyan
}

function Pass {
    param([string]$Name)
    $script:Passed++
    Write-Host "  [PASS] $Name" -ForegroundColor Green
}

function Fail {
    param([string]$Name, [string]$Detail)
    $script:Failed++
    $script:FailedNames += $Name
    Write-Host "  [FAIL] $Name" -ForegroundColor Red
    if ($Detail) { Write-Host "         $Detail" -ForegroundColor DarkRed }
}

function Assert-Value {
    param([string]$Name, $Expected, [scriptblock]$Actual)
    try { $a = & $Actual } catch { Fail $Name "threw: $($_.Exception.Message)"; return }
    if ($a -eq $Expected) { Pass $Name } else { Fail $Name "expected [$Expected] but got [$a]" }
}

function Assert-True {
    param([string]$Name, [scriptblock]$Condition, [string]$Detail)
    try { $r = & $Condition } catch { Fail $Name "threw: $($_.Exception.Message)"; return }
    if ($r) { Pass $Name } else { Fail $Name $Detail }
}

function Assert-Throws {
    param([string]$Name, [scriptblock]$Script, [Parameter(Mandatory)][string]$Pattern)
    try {
        & $Script | Out-Null
    } catch {
        if ($_.CategoryInfo.Reason -eq 'CommandNotFoundException') {
            Fail $Name "command not found: $($_.Exception.Message)"
            return
        }
        if ($_.Exception.Message -match $Pattern) {
            Pass $Name
        } else {
            Fail $Name "message [$($_.Exception.Message)] does not match /$Pattern/"
        }
        return
    }
    Fail $Name 'no exception was thrown'
}

# ───────────────────────────────────────────────────────
# AST utilities
# ───────────────────────────────────────────────────────
function Get-ScriptAst {
    param([string]$Path)
    $tokens = $null
    $errors = $null
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($Path, [ref]$tokens, [ref]$errors)
    return [pscustomobject]@{ Ast = $ast; Tokens = $tokens; Errors = $errors }
}

function Get-CommandNameCount {
    param($Ast, [string]$CommandName)
    $found = $Ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.CommandAst] }, $true)
    $count = 0
    foreach ($c in $found) {
        $n = $c.GetCommandName()
        if ($n -and $n -eq $CommandName) { $count++ }
    }
    return $count
}

function Get-EnclosingFunctionName {
    param($Node)
    $p = $Node
    while ($p) {
        if ($p -is [System.Management.Automation.Language.FunctionDefinitionAst]) { return $p.Name }
        $p = $p.Parent
    }
    return '<script-body>'
}

function Get-SwallowingCatchBlocks {
    param($Ast, [string[]]$AllowedFunctions)
    $result = @()
    $catches = $Ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.CatchClauseAst] }, $true)
    foreach ($c in $catches) {
        $fn = Get-EnclosingFunctionName -Node $c
        if ($AllowedFunctions -contains $fn) { continue }
        $throws = $c.Body.FindAll({ param($n) $n -is [System.Management.Automation.Language.ThrowStatementAst] }, $true)
        $exits = $c.Body.FindAll({ param($n) $n -is [System.Management.Automation.Language.ExitStatementAst] }, $true)
        if ($throws.Count -eq 0 -and $exits.Count -eq 0) {
            $result += "$fn @ line $($c.Extent.StartLineNumber)"
        }
    }
    return , $result
}

# ───────────────────────────────────────────────────────
# Load the helper under test (guarded — RED runs may not have it yet)
# ───────────────────────────────────────────────────────
$script:HelperLoaded = $false
if (Test-Path $HelperPath) {
    try {
        . $HelperPath
        $script:HelperLoaded = $true
    } catch {
        Write-Host "  !! Failed to dot-source $HelperPath : $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host "PL-7008 seed engine tests" -ForegroundColor White
Write-Host "  Seed root:   $SeedRoot" -ForegroundColor Gray
Write-Host "  Scenario:    $ScenarioId" -ForegroundColor Gray
Write-Host "  Helper file: $(if ($script:HelperLoaded) { 'loaded' } else { 'MISSING' })" -ForegroundColor Gray

# ═══════════════════════════════════════════════════════
Write-Section 'Helper: Seed-Idempotency.ps1 is present and loadable'
# ═══════════════════════════════════════════════════════
Assert-True 'engine/Seed-Idempotency.ps1 exists' { Test-Path $HelperPath } "not found at $HelperPath"
Assert-True 'engine/Seed-Idempotency.ps1 dot-sources cleanly' { $script:HelperLoaded } 'dot-source failed or file missing'

# ═══════════════════════════════════════════════════════
Write-Section 'Cardinality: 0 = create, 1 = reuse, >1 = throw'
# ═══════════════════════════════════════════════════════
$oneTeam = @([pscustomobject]@{ id = 'aaa-111'; displayName = 'PL-7008 IT Helpdesk — 2026-08-31' })
$twoTeams = @(
    [pscustomobject]@{ id = 'aaa-111'; displayName = 'PL-7008 IT Helpdesk — 2026-08-31' }
    [pscustomobject]@{ id = 'bbb-222'; displayName = 'PL-7008 IT Helpdesk — 2026-08-31' }
)

Assert-Value 'Get-SeedResourceAction: 0 existing -> Create' 'Create' {
    Get-SeedResourceAction -Existing @() -ResourceKind 'team group' -ResourceKey 'PL-7008 IT Helpdesk — 2026-08-31'
}
Assert-Value 'Get-SeedResourceAction: 1 existing -> Reuse' 'Reuse' {
    Get-SeedResourceAction -Existing $oneTeam -ResourceKind 'team group' -ResourceKey 'PL-7008 IT Helpdesk — 2026-08-31'
}
Assert-Value 'Get-SeedResourceAction: $null existing -> Create' 'Create' {
    Get-SeedResourceAction -Existing $null -ResourceKind 'team group' -ResourceKey 'x'
}
Assert-Throws 'Get-SeedResourceAction: 2 team groups -> throws (ambiguous)' -Pattern 'Ambiguous' -Script {
    Get-SeedResourceAction -Existing $twoTeams -ResourceKind 'team group' -ResourceKey 'PL-7008 IT Helpdesk — 2026-08-31'
}
Assert-Throws 'Get-SeedResourceAction: duplicate error lists resource ids' -Pattern 'aaa-111.*bbb-222' -Script {
    Get-SeedResourceAction -Existing $twoTeams -ResourceKind 'team group' -ResourceKey 'PL-7008 IT Helpdesk — 2026-08-31'
}
Assert-Throws 'Get-SeedResourceAction: duplicate channels -> throws' -Pattern 'Ambiguous' -Script {
    Get-SeedResourceAction -Existing @(
        [pscustomobject]@{ id = 'ch-1'; displayName = '工單協作' }
        [pscustomobject]@{ id = 'ch-2'; displayName = '工單協作' }
    ) -ResourceKind 'channel' -ResourceKey '工單協作'
}
Assert-True 'Get-SeedResourceAction: never selects one of the duplicates' {
    $msg = ''
    try {
        Get-SeedResourceAction -Existing $twoTeams -ResourceKind 'team group' -ResourceKey 'k' | Out-Null
    } catch { $msg = $_.Exception.Message }
    $msg -notmatch 'Reuse' -and $msg -match 'manual'
} 'error message should refuse to pick and require manual resolution'

# ═══════════════════════════════════════════════════════
Write-Section 'Email thread state: 0 = create, exact = skip, partial/excess = throw'
# ═══════════════════════════════════════════════════════
Assert-Value 'Get-SeedEmailThreadAction: 0 of 4 -> Create' 'Create' {
    Get-SeedEmailThreadAction -ExistingMessageCount 0 -ExpectedMessageCount 4 -ThreadKey 'S'
}
Assert-Value 'Get-SeedEmailThreadAction: 4 of 4 -> Skip' 'Skip' {
    Get-SeedEmailThreadAction -ExistingMessageCount 4 -ExpectedMessageCount 4 -ThreadKey 'S'
}
Assert-Value 'Get-SeedEmailThreadAction: 3 of 3 -> Skip' 'Skip' {
    Get-SeedEmailThreadAction -ExistingMessageCount 3 -ExpectedMessageCount 3 -ThreadKey 'S'
}
Assert-Throws 'Get-SeedEmailThreadAction: 2 of 4 -> throws (partial)' -Pattern 'partial' -Script {
    Get-SeedEmailThreadAction -ExistingMessageCount 2 -ExpectedMessageCount 4 -ThreadKey 'S'
}
Assert-Throws 'Get-SeedEmailThreadAction: 1 of 4 -> throws (partial)' -Pattern 'partial' -Script {
    Get-SeedEmailThreadAction -ExistingMessageCount 1 -ExpectedMessageCount 4 -ThreadKey 'S'
}
Assert-Throws 'Get-SeedEmailThreadAction: 6 of 4 -> throws (ambiguous excess)' -Pattern 'ambiguous|excess' -Script {
    Get-SeedEmailThreadAction -ExistingMessageCount 6 -ExpectedMessageCount 4 -ThreadKey 'S'
}
Assert-True 'Get-SeedEmailThreadAction: partial error names the thread key' {
    $msg = ''
    try {
        Get-SeedEmailThreadAction -ExistingMessageCount 2 -ExpectedMessageCount 4 -ThreadKey '【報修】測試主旨' | Out-Null
    } catch { $msg = $_.Exception.Message }
    $msg -match '【報修】測試主旨'
} 'thread key must appear in the error so the operator can find it'

# ═══════════════════════════════════════════════════════
Write-Section 'Content normalization + stable SHA-256 hash'
# ═══════════════════════════════════════════════════════
$htmlA1 = '<p>Hello   world</p>'
$htmlA2 = "<p>\n  Hello world\n</p>".Replace('\n', "`r`n")
$htmlA3 = "<p>Hello world</p>`n"
$htmlB  = '<p>Hello worlds</p>'

Assert-True 'Get-SeedContentHash: stable across inconsequential whitespace' {
    (Get-SeedContentHash -Content $htmlA1) -eq (Get-SeedContentHash -Content $htmlA2)
} 'whitespace-only differences must hash identically'
Assert-True 'Get-SeedContentHash: stable across trailing newline' {
    (Get-SeedContentHash -Content $htmlA1) -eq (Get-SeedContentHash -Content $htmlA3)
} 'trailing newline must not change the hash'
Assert-True 'Get-SeedContentHash: differs for different content' {
    (Get-SeedContentHash -Content $htmlA1) -ne (Get-SeedContentHash -Content $htmlB)
} 'different text must hash differently'
Assert-True 'Get-SeedContentHash: 64 lowercase hex characters' {
    (Get-SeedContentHash -Content $htmlA1) -cmatch '^[0-9a-f]{64}$'
} 'expected a lowercase SHA-256 hex digest'
Assert-True 'Get-SeedContentHash: handles CJK content deterministically' {
    (Get-SeedContentHash -Content '<p>工單   協作</p>') -eq (Get-SeedContentHash -Content "<p>`n工單 協作`n</p>")
} 'UTF-8 CJK content must normalize identically'
Assert-True 'ConvertTo-SeedNormalizedContent: idempotent' {
    $once = ConvertTo-SeedNormalizedContent -Content $htmlA2
    $twice = ConvertTo-SeedNormalizedContent -Content $once
    $once -eq $twice
} 'normalizing an already normalized string must be a no-op'
Assert-Value 'ConvertTo-SeedNormalizedContent: collapses inter-tag whitespace' '<ul><li>a</li><li>b</li></ul>' {
    ConvertTo-SeedNormalizedContent -Content "<ul>`r`n  <li> a </li>`r`n  <li>b</li>`r`n</ul>"
}

# ═══════════════════════════════════════════════════════
Write-Section 'Scenario data: teams-messages.json plan (6 top-level / 9 replies)'
# ═══════════════════════════════════════════════════════
$teamsJsonPath = Join-Path $ScenarioDir 'teams-messages.json'
$emailsJsonPath = Join-Path $ScenarioDir 'emails.json'
$teamsData = $null
$emailData = $null
if (Test-Path $teamsJsonPath) { $teamsData = Get-Content $teamsJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json }
if (Test-Path $emailsJsonPath) { $emailData = Get-Content $emailsJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json }

Assert-Value 'teams-messages.json: 6 top-level messages counted by helper' 6 {
    (Get-SeedExpectedTeamsPlan -Channels $teamsData.channels).TopLevelCount
}
Assert-Value 'teams-messages.json: 9 nested replies counted by helper' 9 {
    (Get-SeedExpectedTeamsPlan -Channels $teamsData.channels).ReplyCount
}
Assert-Value 'teams-messages.json: single channel 工單協作' '工單協作' {
    (Get-SeedExpectedTeamsPlan -Channels $teamsData.channels).Channels[0].ChannelName
}
Assert-True 'Get-SeedExpectedTeamsPlan: every expected message carries a content hash' {
    $plan = Get-SeedExpectedTeamsPlan -Channels $teamsData.channels
    $all = @()
    foreach ($ch in $plan.Channels) {
        foreach ($m in $ch.Messages) {
            $all += $m.Hash
            $all += $m.ReplyHashes
        }
    }
    ($all.Count -eq 15) -and (($all | Where-Object { $_ -cmatch '^[0-9a-f]{64}$' }).Count -eq 15)
} 'expected 6 + 9 = 15 hashes, all SHA-256 hex'

# ═══════════════════════════════════════════════════════
Write-Section 'Teams channel state: empty = create, complete = skip, partial = abort'
# ═══════════════════════════════════════════════════════
$expTop = @('h1', 'h2')
$expReplies = @{ 'h1' = @('r1a', 'r1b'); 'h2' = @('r2a') }

Assert-Value 'Compare-SeedTeamsChannelState: empty channel -> Create' 'Create' {
    $s = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expTop -ExpectedReplyHashes $expReplies `
        -ExistingTopLevelHashes @() -ExistingReplyHashes @{}
    Get-SeedTeamsChannelAction -State $s -ChannelKey '工單協作'
}
Assert-Value 'Compare-SeedTeamsChannelState: complete channel -> Skip' 'Skip' {
    $s = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expTop -ExpectedReplyHashes $expReplies `
        -ExistingTopLevelHashes @('h2', 'h1') -ExistingReplyHashes @{ 'h1' = @('r1b', 'r1a'); 'h2' = @('r2a') }
    Get-SeedTeamsChannelAction -State $s -ChannelKey '工單協作'
}
Assert-Throws 'Compare-SeedTeamsChannelState: missing top-level -> abort (no resume)' -Pattern 'Aborting|abort' -Script {
    $s = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expTop -ExpectedReplyHashes $expReplies `
        -ExistingTopLevelHashes @('h1') -ExistingReplyHashes @{ 'h1' = @('r1a', 'r1b') }
    Get-SeedTeamsChannelAction -State $s -ChannelKey '工單協作'
}
Assert-Throws 'Compare-SeedTeamsChannelState: missing reply -> abort (no resume)' -Pattern 'Aborting|abort' -Script {
    $s = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expTop -ExpectedReplyHashes $expReplies `
        -ExistingTopLevelHashes @('h1', 'h2') -ExistingReplyHashes @{ 'h1' = @('r1a'); 'h2' = @('r2a') }
    Get-SeedTeamsChannelAction -State $s -ChannelKey '工單協作'
}
Assert-True 'Compare-SeedTeamsChannelState: reports which replies are missing' {
    $s = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expTop -ExpectedReplyHashes $expReplies `
        -ExistingTopLevelHashes @('h1', 'h2') -ExistingReplyHashes @{ 'h1' = @('r1a'); 'h2' = @('r2a') }
    ($s.MissingTopLevel.Count -eq 0) -and ($s.MissingReplies.Count -eq 1) -and (-not $s.IsComplete) -and (-not $s.IsEmpty)
} 'state object should expose MissingTopLevel / MissingReplies / IsComplete / IsEmpty'

# End-to-end over the real scenario data: rebuild the "tenant" content from
# teams-messages.json with whitespace noise (what Graph typically returns) and prove the
# complete set skips while a single dropped reply aborts.
function New-SeedFakeChannelState {
    param($PlanChannel, [int]$DropReplyAt = -1)
    $top = @()
    $replies = @{}
    $replyIndex = 0
    foreach ($m in $PlanChannel.Messages) {
        $noisyBody = "`r`n  " + ($m.Source.bodyHtml -replace '><', ">`r`n  <") + "  `r`n"
        $hash = Get-SeedContentHash -Content $noisyBody
        $top += $hash
        $rh = @()
        foreach ($r in @($m.Source.replies)) {
            if ($replyIndex -ne $DropReplyAt) {
                $rh += (Get-SeedContentHash -Content ("  " + $r.bodyHtml + "`r`n"))
            }
            $replyIndex++
        }
        $replies[$hash] = $rh
    }
    return [pscustomobject]@{ TopLevelHashes = $top; ReplyHashes = $replies }
}

Assert-Value 'Real scenario data: whitespace-noisy complete channel -> Skip' 'Skip' {
    $planChannel = (Get-SeedExpectedTeamsPlan -Channels $teamsData.channels).Channels[0]
    $expected = @()
    $expectedReplies = @{}
    foreach ($m in $planChannel.Messages) { $expected += $m.Hash; $expectedReplies[$m.Hash] = @($m.ReplyHashes) }
    $fake = New-SeedFakeChannelState -PlanChannel $planChannel
    $s = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expected -ExpectedReplyHashes $expectedReplies `
        -ExistingTopLevelHashes $fake.TopLevelHashes -ExistingReplyHashes $fake.ReplyHashes
    Get-SeedTeamsChannelAction -State $s -ChannelKey $planChannel.ChannelName
}
Assert-Throws 'Real scenario data: one dropped reply -> abort' -Pattern 'Aborting' -Script {
    $planChannel = (Get-SeedExpectedTeamsPlan -Channels $teamsData.channels).Channels[0]
    $expected = @()
    $expectedReplies = @{}
    foreach ($m in $planChannel.Messages) { $expected += $m.Hash; $expectedReplies[$m.Hash] = @($m.ReplyHashes) }
    $fake = New-SeedFakeChannelState -PlanChannel $planChannel -DropReplyAt 4
    $s = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expected -ExpectedReplyHashes $expectedReplies `
        -ExistingTopLevelHashes $fake.TopLevelHashes -ExistingReplyHashes $fake.ReplyHashes
    Get-SeedTeamsChannelAction -State $s -ChannelKey $planChannel.ChannelName
}

# ═══════════════════════════════════════════════════════
Write-Section 'Idempotent-error predicates'
# ═══════════════════════════════════════════════════════
Assert-True 'Test-SeedMigrationAlreadyComplete: "already been completed" -> true' {
    Test-SeedMigrationAlreadyComplete -ErrorMessage 'Migration has already been completed for this team.'
} 'expected true'
Assert-True 'Test-SeedMigrationAlreadyComplete: "not in migration" -> true' {
    Test-SeedMigrationAlreadyComplete -ErrorMessage 'The channel is not in migration mode.'
} 'expected true'
Assert-True 'Test-SeedMigrationAlreadyComplete: unrelated error -> false' {
    -not (Test-SeedMigrationAlreadyComplete -ErrorMessage 'Response status code does not indicate success: 403 (Forbidden).')
} 'expected false for a real failure'
Assert-True 'Test-SeedMemberAlreadyExists: Graph duplicate-member error -> true' {
    Test-SeedMemberAlreadyExists -ErrorMessage "One or more added object references already exist for the following modified properties: 'members'."
} 'expected true'
Assert-True 'Test-SeedMemberAlreadyExists: unrelated error -> false' {
    -not (Test-SeedMemberAlreadyExists -ErrorMessage 'Insufficient privileges to complete the operation.')
} 'expected false for a real failure'
Assert-True 'Test-SeedAlreadyExistsError: nameAlreadyExists -> true' {
    Test-SeedAlreadyExistsError -ErrorMessage 'nameAlreadyExists: An item with the same name already exists.'
} 'expected true'
Assert-True 'Test-SeedAlreadyExistsError: unrelated error -> false' {
    -not (Test-SeedAlreadyExistsError -ErrorMessage 'Response status code does not indicate success: 500 (Internal Server Error).')
} 'expected false for a real failure'

# ═══════════════════════════════════════════════════════
Write-Section 'Static invariants: engine integration points'
# ═══════════════════════════════════════════════════════
$emailScript = Join-Path $EngineDir 'Invoke-SeedEmails.ps1'
$teamsScript = Join-Path $EngineDir 'Invoke-SeedTeamsChannel.ps1'
$preflightScript = Join-Path $EngineDir 'Invoke-SeedPreflight.ps1'
$runScript = Join-Path $ScenarioDir 'run.ps1'

$emailAst = if (Test-Path $emailScript) { Get-ScriptAst $emailScript } else { $null }
$teamsAst = if (Test-Path $teamsScript) { Get-ScriptAst $teamsScript } else { $null }
$preflightAst = if (Test-Path $preflightScript) { Get-ScriptAst $preflightScript } else { $null }
$emailText = if (Test-Path $emailScript) { Get-Content $emailScript -Raw -Encoding UTF8 } else { '' }
$teamsText = if (Test-Path $teamsScript) { Get-Content $teamsScript -Raw -Encoding UTF8 } else { '' }
$runText = if (Test-Path $runScript) { Get-Content $runScript -Raw -Encoding UTF8 } else { '' }

Assert-True 'Invoke-SeedEmails.ps1 dot-sources Seed-Idempotency.ps1' {
    $emailText -match 'Seed-Idempotency\.ps1'
} 'email script must load the shared helper'
Assert-True 'Invoke-SeedEmails.ps1 consumes Get-SeedEmailThreadAction' {
    $emailAst -and (Get-CommandNameCount -Ast $emailAst.Ast -CommandName 'Get-SeedEmailThreadAction') -ge 1
} 'email script must decide create/skip/throw through the helper'
Assert-True 'Invoke-SeedEmails.ps1 keys the thread on the adminUpn mailbox' {
    $emailText -match 'adminUpn'
} 'thread lookup must run against the admin mailbox (admin is CC on every message)'
Assert-True 'Invoke-SeedEmails.ps1 no longer skips a missing reply target' {
    ($emailText -notmatch 'Skipping\.') -and ($emailText -notmatch 'Could not capture conversationId')
} 'missing conversation id / reply target must throw, not warn-and-continue'

Assert-True 'Invoke-SeedTeamsChannel.ps1 dot-sources Seed-Idempotency.ps1' {
    $teamsText -match 'Seed-Idempotency\.ps1'
} 'teams script must load the shared helper'
Assert-True 'Invoke-SeedTeamsChannel.ps1 consumes Get-SeedContentHash' {
    $teamsAst -and (Get-CommandNameCount -Ast $teamsAst.Ast -CommandName 'Get-SeedContentHash') -ge 1
} 'teams script must hash normalized message content'
Assert-True 'Invoke-SeedTeamsChannel.ps1 fetches replies via /messages/{id}/replies' {
    $teamsText -match 'messages/\$[^/]*/replies|/replies\?|/replies"'
} 'list-channel-messages alone does not return replies'
Assert-True 'Invoke-SeedTeamsChannel.ps1 consumes the cardinality helper' {
    $teamsAst -and (Get-CommandNameCount -Ast $teamsAst.Ast -CommandName 'Get-SeedResourceAction') -ge 2
} 'team group and channel lookups must both go through Get-SeedResourceAction'
Assert-True 'Invoke-SeedTeamsChannel.ps1 consumes the channel-state helper' {
    $teamsAst -and (Get-CommandNameCount -Ast $teamsAst.Ast -CommandName 'Get-SeedTeamsChannelAction') -ge 1
} 'reused teams must be verified complete or abort'

Assert-True 'Invoke-SeedTeamsChannel.ps1 completes migration at both levels' {
    ([regex]::Matches($teamsText, 'completeMigration')).Count -ge 2
} 'channel-level and team-level completeMigration are both required'
Assert-True 'Both completeMigration calls have explicit already-completed handling' {
    $teamsAst -and (Get-CommandNameCount -Ast $teamsAst.Ast -CommandName 'Test-SeedMigrationAlreadyComplete') -ge 2
} 'each completeMigration call site needs its own already-completed guard'
Assert-True 'Both completeMigration calls are wrapped in try/catch' {
    if (-not $teamsAst) { return $false }
    $tries = $teamsAst.Ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.TryStatementAst] }, $true)
    $wrapping = @($tries | Where-Object { $_.Body.Extent.Text -match 'completeMigration' })
    $wrapping.Count -ge 2
} 'expected at least two try blocks containing a completeMigration call'
Assert-True 'Invoke-SeedTeamsChannel.ps1 guards member add with Test-SeedMemberAlreadyExists' {
    $teamsAst -and (Get-CommandNameCount -Ast $teamsAst.Ast -CommandName 'Test-SeedMemberAlreadyExists') -ge 1
} 'adding an existing member must be idempotent, everything else must throw'

Assert-True 'engine/Invoke-SeedPreflight.ps1 exists' { Test-Path $preflightScript } 'preflight collision report is required'
Assert-True 'Preflight reports the dated team name, site alias and email subjects' {
    if (-not (Test-Path $preflightScript)) { return $false }
    $t = Get-Content $preflightScript -Raw -Encoding UTF8
    ($t -match 'teamDisplayName') -and ($t -match 'alias') -and ($t -match 'emailThreads')
} 'preflight must cover all three collision surfaces'
Assert-True 'Preflight consumes both cardinality and email-state helpers' {
    $preflightAst -and
    (Get-CommandNameCount -Ast $preflightAst.Ast -CommandName 'Get-SeedResourceAction') -ge 1 -and
    (Get-CommandNameCount -Ast $preflightAst.Ast -CommandName 'Get-SeedEmailThreadAction') -ge 1
} 'preflight must abort on ambiguous duplicates and partial threads'
Assert-True 'No script this scenario runs issues a DELETE request' {
    $hits = @()
    foreach ($name in $ScenarioEngineScripts) {
        $path = Join-Path $EngineDir $name
        if (-not (Test-Path $path)) { continue }
        $t = Get-Content $path -Raw -Encoding UTF8
        if ($t -match '(?i)-Method\s+["'']?DELETE') { $hits += $name }
    }
    $hits.Count -eq 0
} 'the IT helpdesk scenario must never delete a tenant resource'
Assert-True 'No engine script deletes by display name or wildcard' {
    $hits = @()
    foreach ($f in (Get-ChildItem -Path $EngineDir -Filter '*.ps1' -File)) {
        $lines = Get-Content $f.FullName -Encoding UTF8
        for ($i = 0; $i -lt $lines.Count; $i++) {
            if ($lines[$i] -match '(?i)-Method\s+["'']?DELETE') {
                if ($lines[$i] -match '(?i)displayName|\*') { $hits += "$($f.Name):$($i + 1)" }
            }
        }
    }
    $hits.Count -eq 0
} 'DELETE must always target an explicit resource id'
Assert-True 'run.ps1 never deletes a tenant resource' {
    $runText -notmatch '(?i)-Method\s+["'']?DELETE'
} 'the scenario runner must not delete anything'

# ═══════════════════════════════════════════════════════
Write-Section 'Fail-fast: catch blocks must rethrow'
# ═══════════════════════════════════════════════════════
foreach ($name in $ScenarioEngineScripts) {
    $path = Join-Path $EngineDir $name
    if (-not (Test-Path $path)) {
        Fail "$name : catch blocks rethrow" 'file not found'
        continue
    }
    $parsed = Get-ScriptAst $path
    $swallowers = Get-SwallowingCatchBlocks -Ast $parsed.Ast -AllowedFunctions $PollingFunctionAllowList
    if ($swallowers.Count -eq 0) {
        Pass "$name : catch blocks rethrow"
    } else {
        Fail "$name : catch blocks rethrow" ("log-and-continue catch at: " + ($swallowers -join '; '))
    }
}

# ═══════════════════════════════════════════════════════
Write-Section 'Fail-fast: run.ps1 phase wrapping + missing config'
# ═══════════════════════════════════════════════════════
Assert-True 'run.ps1 wraps every phase in a fail-fast helper' {
    ([regex]::Matches($runText, 'Invoke-SeedPhase')).Count -ge 6
} 'each phase must run through a wrapper that exits nonzero on failure'
Assert-True 'run.ps1 exits nonzero on failure' {
    $runText -match 'exit\s+1'
} 'run.ps1 must set a nonzero process exit code'
Assert-True 'run.ps1 runs preflight before the first write phase' {
    $pf = $runText.IndexOf('Invoke-SeedPreflight.ps1')
    $up = $runText.IndexOf('Invoke-SeedUserProfiles.ps1')
    ($pf -ge 0) -and ($up -ge 0) -and ($pf -lt $up)
} 'collision report must be printed before any write'

# Real child-process test in an isolated copy so a developer's local config.json
# can never be picked up (this test must never touch the live tenant).
$probeRoot = Join-Path $TestsDir '.tmp-runprobe'
try {
    if (Test-Path $probeRoot) { Remove-Item $probeRoot -Recurse -Force }
    $probeScenario = Join-Path $probeRoot 'scenarios\probe'
    New-Item -ItemType Directory -Force -Path $probeScenario | Out-Null
    New-Item -ItemType Directory -Force -Path (Join-Path $probeRoot 'engine') | Out-Null
    Copy-Item (Join-Path $EngineDir '*.ps1') (Join-Path $probeRoot 'engine') -Force
    if (Test-Path $runScript) { Copy-Item $runScript $probeScenario -Force }

    $probeRun = Join-Path $probeScenario 'run.ps1'
    if (Test-Path $probeRun) {
        $pwshExe = (Get-Process -Id $PID).Path
        if (-not $pwshExe) { $pwshExe = 'pwsh' }
        $probeOut = & $pwshExe -NoProfile -NonInteractive -File $probeRun 2>&1 | Out-String
        $probeCode = $LASTEXITCODE

        Assert-True 'run.ps1 with missing config.json exits nonzero' {
            $probeCode -ne 0
        } "exit code was $probeCode; output: $($probeOut.Trim())"
        Assert-True 'run.ps1 with missing config.json prints no success banner' {
            $probeOut -notmatch 'All phases completed'
        } 'success banner must never appear on a failed run'
        Assert-True 'run.ps1 with missing config.json reports the missing config' {
            $probeOut -match 'config\.json'
        } "output did not mention config.json: $($probeOut.Trim())"
    } else {
        Fail 'run.ps1 with missing config.json exits nonzero' 'run.ps1 not found'
    }
} finally {
    if (Test-Path $probeRoot) { Remove-Item $probeRoot -Recurse -Force -ErrorAction SilentlyContinue }
}

# ═══════════════════════════════════════════════════════
Write-Section 'Scenario identity: dated names, no real config, tenant-neutral profiles'
# ═══════════════════════════════════════════════════════
Assert-True 'scenario folder is pl7008-it-helpdesk-20260831' {
    Test-Path $ScenarioDir
} "expected $ScenarioDir"
Assert-True 'scenario contains no real config.json' {
    -not (Test-Path (Join-Path $ScenarioDir 'config.json'))
} 'a real config.json must never be present or committed'
Assert-True 'scenario keeps config.json.example' {
    Test-Path (Join-Path $ScenarioDir 'config.json.example')
} 'the template must ship'

$examplePath = Join-Path $ScenarioDir 'config.json.example'
$example = if (Test-Path $examplePath) { Get-Content $examplePath -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }

Assert-Value 'config.json.example teamDisplayName is the dated team name' 'PL-7008 IT Helpdesk — 2026-08-31' { $example.teamDisplayName }
Assert-Value 'config.json.example demoUserUpn is admin@moneyyu.com' 'admin@moneyyu.com' { $example.demoUserUpn }
Assert-Value 'config.json.example adminUpn is admin@moneyyu.com' 'admin@moneyyu.com' { $example.adminUpn }
Assert-Value 'config.json.example Admin role upn is admin@moneyyu.com' 'admin@moneyyu.com' { $example.roles.Admin.upn }
Assert-True 'config.json.example role UPNs all use @moneyyu.com' {
    $bad = @()
    foreach ($p in $example.roles.PSObject.Properties) {
        if ($p.Value.upn -notmatch '@moneyyu\.com$') { $bad += "$($p.Name)=$($p.Value.upn)" }
    }
    $bad.Count -eq 0
} 'every role UPN must be an @moneyyu.com address'
Assert-True 'config.json.example keeps tenantId/clientId/clientSecret as placeholders' {
    ($example.tenantId -match '^<.+>$') -and ($example.clientId -match '^<.+>$') -and ($example.clientSecret -match '^<.+>$')
} 'secrets must remain placeholders'

$spPath = Join-Path $ScenarioDir 'sharepoint-sites.json'
$spData = if (Test-Path $spPath) { Get-Content $spPath -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }
Assert-Value 'sharepoint-sites.json alias is pl7008-it-helpdesk-20260831' 'pl7008-it-helpdesk-20260831' { $spData.sites[0].alias }
Assert-Value 'sharepoint-sites.json displayName is the dated site name' 'PL-7008 — IT Helpdesk — 2026-08-31' { $spData.sites[0].displayName }

$profPath = Join-Path $ScenarioDir 'user-profiles.json'
$profData = if (Test-Path $profPath) { Get-Content $profPath -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }

$expectedProfiles = @(
    @{ Role = 'ITLead';      Upn = 'ChristieC@moneyyu.com'; JobTitle = '數位轉型專案經理'; Department = '金融事業處 / 數位金融部' }
    @{ Role = 'ITEngineer1'; Upn = 'IsaiahL@moneyyu.com';   JobTitle = '資深系統架構師';   Department = '金融事業處 / 資訊科技部' }
    @{ Role = 'ITEngineer2'; Upn = 'JoniS@moneyyu.com';     JobTitle = '資料工程師';       Department = '金融事業處 / 資訊科技部' }
    @{ Role = 'Employee1';   Upn = 'IrvinS@moneyyu.com';    JobTitle = '風險管理副理';     Department = '金融事業處 / 風險管理部' }
    @{ Role = 'Employee2';   Upn = 'JohannaL@moneyyu.com';  JobTitle = '法遵稽核經理';     Department = '金融事業處 / 法令遵循部' }
    @{ Role = 'Employee3';   Upn = 'LidiaH@moneyyu.com';    JobTitle = '金融事業處 副總';  Department = '金融事業處' }
)

foreach ($ep in $expectedProfiles) {
    Assert-True "user-profiles.json: $($ep.Role) re-asserts tenant default ($($ep.JobTitle))" {
        $all = @()
        foreach ($ind in $profData.industries.PSObject.Properties) {
            $p = $ind.Value.profiles.PSObject.Properties | Where-Object { $_.Name -eq $ep.Role }
            if (-not $p) { return $false }
            $all += $p.Value
        }
        if ($all.Count -eq 0) { return $false }
        $bad = @($all | Where-Object {
            $_.upn -ne $ep.Upn -or $_.jobTitle -ne $ep.JobTitle -or $_.department -ne $ep.Department
        })
        $bad.Count -eq 0
    } "expected $($ep.Upn) / $($ep.JobTitle) / $($ep.Department) in every industry section"
}

Assert-True 'user-profiles.json: no Admin entry (admin keeps its operator identity)' {
    $hasAdmin = $false
    foreach ($ind in $profData.industries.PSObject.Properties) {
        if ($ind.Value.profiles.PSObject.Properties.Name -contains 'Admin') { $hasAdmin = $true }
    }
    -not $hasAdmin
} 'admin@moneyyu.com must never be assigned a role profile'
Assert-True 'user-profiles.json: no customer branding in persistent identity' {
    $t = Get-Content $profPath -Raw -Encoding UTF8
    $t -notmatch '國泰|Cathay'
} 'persistent tenant identity must stay customer-neutral'

Assert-True 'run.ps1 -Industry set matches the shipped industry sections' {
    $declared = @($profData.industries.PSObject.Properties.Name)
    $ok = $true
    foreach ($d in $declared) { if ($runText -notmatch [regex]::Escape($d)) { $ok = $false } }
    $ok
} 'every industry offered by run.ps1 must exist in user-profiles.json'

# ═══════════════════════════════════════════════════════
Write-Section 'Scenario data: email threads and DEMO-FILE binaries'
# ═══════════════════════════════════════════════════════
Assert-Value 'emails.json: 2 threads' 2 { $emailData.emailThreads.Count }
Assert-Value 'emails.json: thread 1 first subject' '【報修】我的公司筆電開機後黑屏，急需處理' {
    ($emailData.emailThreads[0].emails | Sort-Object { $_.order } | Select-Object -First 1).subject
}
Assert-Value 'emails.json: thread 1 expected message count' 4 { $emailData.emailThreads[0].emails.Count }
Assert-Value 'emails.json: thread 2 first subject' '【設備借用】下週外部會議室需借便攜投影機 + HDMI 線' {
    ($emailData.emailThreads[1].emails | Sort-Object { $_.order } | Select-Object -First 1).subject
}
Assert-Value 'emails.json: thread 2 expected message count' 3 { $emailData.emailThreads[1].emails.Count }
Assert-True 'emails.json: admin is CC on every message' {
    $bad = @()
    foreach ($t in $emailData.emailThreads) {
        foreach ($m in $t.emails) {
            if (@($m.ccRoles) -notcontains 'Admin') { $bad += $m.subject }
        }
    }
    $bad.Count -eq 0
} 'thread state is keyed off the admin mailbox, so admin must be CC everywhere'

$demoDir = Join-Path $ScenarioDir 'DEMO-FILE'
Assert-Value 'DEMO-FILE: 5 binaries present' 5 {
    if (Test-Path $demoDir) { @(Get-ChildItem $demoDir -File).Count } else { 0 }
}
Assert-True 'DEMO-FILE: every .pdf starts with %PDF-' {
    $bad = @()
    foreach ($f in (Get-ChildItem $demoDir -File -Filter '*.pdf')) {
        $b = [System.IO.File]::ReadAllBytes($f.FullName)[0..4]
        if ([System.Text.Encoding]::ASCII.GetString($b) -ne '%PDF-') { $bad += $f.Name }
    }
    $bad.Count -eq 0
} 'PDF signature check failed'
Assert-True 'DEMO-FILE: every .docx starts with the ZIP magic PK' {
    $bad = @()
    foreach ($f in (Get-ChildItem $demoDir -File -Filter '*.docx')) {
        $b = [System.IO.File]::ReadAllBytes($f.FullName)[0..1]
        if ($b[0] -ne 0x50 -or $b[1] -ne 0x4B) { $bad += $f.Name }
    }
    $bad.Count -eq 0
} 'DOCX (ZIP) signature check failed'
Assert-True 'files-manifest.json references only files that exist' {
    $mf = Get-Content (Join-Path $ScenarioDir 'files-manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    $bad = @()
    foreach ($f in $mf.files) {
        if (-not (Test-Path (Join-Path $demoDir $f.localName))) { $bad += $f.localName }
    }
    $bad.Count -eq 0
} 'a manifest entry points at a missing binary'

# ═══════════════════════════════════════════════════════
Write-Section 'Every .ps1 parses'
# ═══════════════════════════════════════════════════════
$allScripts = @()
$allScripts += Get-ChildItem -Path $EngineDir -Filter '*.ps1' -File -ErrorAction SilentlyContinue
$allScripts += Get-ChildItem -Path $TestsDir -Filter '*.ps1' -File -ErrorAction SilentlyContinue
$allScripts += Get-ChildItem -Path $ScenarioDir -Filter '*.ps1' -File -ErrorAction SilentlyContinue
foreach ($f in $allScripts) {
    $parsed = Get-ScriptAst $f.FullName
    if ($parsed.Errors -and $parsed.Errors.Count -gt 0) {
        Fail "AST parse: $($f.Name)" ($parsed.Errors[0].Message)
    } else {
        Pass "AST parse: $($f.Name)"
    }
}

# ═══════════════════════════════════════════════════════
# Summary
# ═══════════════════════════════════════════════════════
Write-Host ""
Write-Host "════════════════════════════════════════════" -ForegroundColor White
Write-Host "  Passed: $script:Passed" -ForegroundColor Green
if ($script:Failed -gt 0) {
    Write-Host "  Failed: $script:Failed" -ForegroundColor Red
    foreach ($n in $script:FailedNames) { Write-Host "    - $n" -ForegroundColor Red }
} else {
    Write-Host "  Failed: 0" -ForegroundColor Green
}
Write-Host "════════════════════════════════════════════" -ForegroundColor White

if ($script:Failed -gt 0) { exit 1 }
exit 0
