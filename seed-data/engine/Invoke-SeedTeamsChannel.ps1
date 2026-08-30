<#
.SYNOPSIS
    Seed Teams channels and messages via Microsoft Graph (Application Permissions).
.DESCRIPTION
    Creates a Team (migration mode), channels, and injects messages with historical dates
    using the Teams Migration API, completes migration, then adds members.

    Idempotency (see engine/Seed-Idempotency.ps1):
      * The team is keyed by the exact dated displayName.
          0 matching team groups -> create
          1 matching team group  -> reuse
          >1                     -> throw, listing resource ids/names only
      * Channels are keyed by exact channel displayName (reuse one, throw on duplicates).
      * Message identity is a SHA-256 hash of whitespace-normalized HTML content.
        Replies are fetched separately per parent via /messages/{id}/replies because
        list-channel-messages does not return replies.
      * A reused team whose expected top-level/reply set is complete -> skip messages.
      * A reused team missing any expected message or reply -> ABORT.
        Controller ruling (SDD ledger, Task 3): no automatic recovery. Migration may
        already be complete, in which case historical timestamps can no longer be
        written and a "resume" would silently corrupt the demo dataset.
      * This script never deletes anything and never matches resources by wildcard.
.PARAMETER ConfigPath
    Path to the scenario config.json.
.PARAMETER TeamsMessagesPath
    Path to the teams-messages.json data file.
#>
param(
    [Parameter(Mandatory)][string]$ConfigPath,
    [Parameter(Mandatory)][string]$TeamsMessagesPath
)

$ErrorActionPreference = "Stop"

. "$PSScriptRoot\Seed-Idempotency.ps1"

$config = Get-Content $ConfigPath -Raw | ConvertFrom-Json
$teamsData = Get-Content $TeamsMessagesPath -Raw -Encoding UTF8 | ConvertFrom-Json

# Build role -> user info lookup
$roleMap = @{}
$userIdCache = @{}
foreach ($prop in $config.roles.PSObject.Properties) {
    $roleMap[$prop.Name] = $prop.Value
}

function Invoke-Graph {
    param(
        [string]$Method,
        [string]$Uri,
        [object]$Body,
        [string]$ApiVersion = "v1.0"
    )
    $headers = @{
        Authorization  = "Bearer $($global:AccessToken)"
        "Content-Type" = "application/json"
    }
    $bodyJson = if ($Body) { $Body | ConvertTo-Json -Depth 20 -Compress } else { $null }
    $params = @{ Method = $Method; Uri = $Uri; Headers = $headers }
    if ($bodyJson) { $params.Body = [System.Text.Encoding]::UTF8.GetBytes($bodyJson) }
    return Invoke-RestMethod @params
}

function Get-UserId([string]$upn) {
    if (-not $userIdCache.ContainsKey($upn)) {
        $user = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/users/$upn"
        $userIdCache[$upn] = $user.id
    }
    return $userIdCache[$upn]
}

function Get-UserForMessage([string]$roleName) {
    if (-not $roleMap.ContainsKey($roleName)) { throw "Unknown role in teams-messages.json: $roleName" }
    $role = $roleMap[$roleName]
    $userId = Get-UserId $role.upn
    return @{
        id          = $userId
        upn         = $role.upn
        displayName = $role.displayName
    }
}

# Exact displayName lookup, restricted to groups that are actually Teams.
function Get-SeedTeamGroup {
    param([Parameter(Mandatory)][string]$DisplayName)
    $escaped = $DisplayName -replace "'", "''"
    $filter = [System.Uri]::EscapeDataString("displayName eq '$escaped'")
    $groups = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/groups?`$filter=$filter&`$select=id,displayName,resourceProvisioningOptions"
    return @($groups.value | Where-Object { $_.resourceProvisioningOptions -contains "Team" })
}

# Bounded polling after an async team creation. Returns $null when the budget is spent;
# the caller turns that into a terminating error.
function Wait-SeedForTeamProvisioning {
    param(
        [Parameter(Mandatory)][string]$DisplayName,
        [int]$MaxRetries = 30,
        [int]$DelaySec = 5
    )
    for ($i = 0; $i -lt $MaxRetries; $i++) {
        Start-Sleep -Seconds $DelaySec
        try {
            $found = Get-SeedTeamGroup -DisplayName $DisplayName
            if ($found.Count -eq 1) { return $found[0] }
            if ($found.Count -gt 1) { return $null }
        } catch {
            # Bounded, deliberate retry while the group is still provisioning.
            # No state is changed here and the caller throws once the budget is spent.
        }
    }
    return $null
}

function Get-SeedChannelMessageState {
    param(
        [Parameter(Mandatory)][string]$TeamId,
        [Parameter(Mandatory)][string]$ChannelId
    )

    $topHashes = @()
    $replyMap = @{}

    $messages = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/teams/$TeamId/channels/$ChannelId/messages?`$top=50"
    foreach ($m in @($messages.value)) {
        if ($m.messageType -and $m.messageType -ne 'message') { continue }
        if (-not $m.body -or -not $m.body.content) { continue }

        $hash = Get-SeedContentHash -Content $m.body.content
        $topHashes += $hash

        # Replies must be fetched per parent: the list-channel-messages response never
        # includes them.
        $replies = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/teams/$TeamId/channels/$ChannelId/messages/$($m.id)/replies?`$top=50"
        $replyHashes = @()
        foreach ($r in @($replies.value)) {
            if ($r.messageType -and $r.messageType -ne 'message') { continue }
            if (-not $r.body -or -not $r.body.content) { continue }
            $replyHashes += (Get-SeedContentHash -Content $r.body.content)
        }

        if ($replyMap.ContainsKey($hash)) {
            $replyMap[$hash] = @($replyMap[$hash]) + $replyHashes
        } else {
            $replyMap[$hash] = $replyHashes
        }
    }

    return [pscustomobject]@{ TopLevelHashes = $topHashes; ReplyHashes = $replyMap }
}

function New-SeedMessageBody {
    param([Parameter(Mandatory)]$Message)

    $userInfo = Get-UserForMessage $Message.fromRole
    $body = @{
        createdDateTime = $Message.createdDateTime
        from            = @{
            user = @{
                id               = $userInfo.id
                displayName      = $userInfo.displayName
                userIdentityType = "aadUser"
            }
        }
        body            = @{
            contentType = "html"
            content     = $Message.bodyHtml
        }
    }

    if ($Message.mentions -and $Message.mentions.Count -gt 0) {
        $mentionsList = @()
        for ($mi = 0; $mi -lt $Message.mentions.Count; $mi++) {
            $mentionUser = Get-UserForMessage $Message.mentions[$mi]
            $mentionsList += @{
                id          = $mi
                mentionText = $mentionUser.displayName
                mentioned   = @{
                    user = @{
                        id               = $mentionUser.id
                        displayName      = $mentionUser.displayName
                        userIdentityType = "aadUser"
                    }
                }
            }
        }
        $body.mentions = $mentionsList
    }

    return $body
}

# ---------------------------------------------------------------
Write-Host "`n===== Seeding Teams Channels =====" -ForegroundColor Cyan

$teamDisplayName = $config.teamDisplayName
if (-not $teamDisplayName) { throw "config.json is missing 'teamDisplayName' - the team is keyed on the exact dated display name." }

$plan = Get-SeedExpectedTeamsPlan -Channels $teamsData.channels
Write-Host "  Declared: $($plan.TopLevelCount) top-level messages / $($plan.ReplyCount) replies in $($plan.Channels.Count) channel(s)" -ForegroundColor Gray

# Team + channel creation dates must precede the earliest declared message.
$allDates = @()
foreach ($ch in @($teamsData.channels)) {
    foreach ($m in @($ch.messages)) {
        $allDates += [datetime]::Parse($m.createdDateTime, [cultureinfo]::InvariantCulture, [System.Globalization.DateTimeStyles]::RoundtripKind)
        foreach ($r in @($m.replies)) {
            $allDates += [datetime]::Parse($r.createdDateTime, [cultureinfo]::InvariantCulture, [System.Globalization.DateTimeStyles]::RoundtripKind)
        }
    }
}
if ($allDates.Count -eq 0) { throw "teams-messages.json declares no messages." }
$teamCreatedDate = (($allDates | Sort-Object | Select-Object -First 1).ToUniversalTime().AddDays(-1)).ToString("yyyy-MM-ddT00:00:00Z")

# --- Step 1: resolve the team (create or reuse, never guess) ---
Write-Host "`n[Step 1] Resolving team: $teamDisplayName" -ForegroundColor Yellow

$existingTeams = Get-SeedTeamGroup -DisplayName $teamDisplayName
$teamAction = Get-SeedResourceAction -Existing $existingTeams -ResourceKind 'team group' -ResourceKey $teamDisplayName

$ownerUpn = $config.demoUserUpn
$teamId = $null
$isNewTeam = $false

if ($teamAction -eq 'Reuse') {
    $teamId = $existingTeams[0].id
    Write-Host "  REUSE: existing team group $teamId" -ForegroundColor Yellow
} else {
    Write-Host "  CREATE: new team in migration mode (createdDateTime $teamCreatedDate)" -ForegroundColor White
    $isNewTeam = $true

    $teamBody = @{
        "template@odata.bind"               = "https://graph.microsoft.com/v1.0/teamsTemplates('standard')"
        displayName                         = $teamDisplayName
        description                         = $config.teamDescription
        createdDateTime                     = $teamCreatedDate
        "@microsoft.graph.teamCreationMode" = "migration"
    }

    $teamResult = Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/teams" -Body $teamBody
    if ($teamResult -and $teamResult.id) {
        $teamId = $teamResult.id
    } else {
        Write-Host "  Waiting for team provisioning..." -ForegroundColor Gray
        $provisioned = Wait-SeedForTeamProvisioning -DisplayName $teamDisplayName
        if (-not $provisioned) {
            throw ("Team '$teamDisplayName' did not provision as exactly one team group within the polling budget. " +
                   "Check Teamwork.Migrate.All consent and the tenant state, then re-run.")
        }
        $teamId = $provisioned.id
    }
    Write-Host "  Team created: $teamId" -ForegroundColor Green
}

# --- Step 2: resolve channels + decide message action ---
Write-Host "`n[Step 2] Resolving channels..." -ForegroundColor Yellow

$existingChannels = @()
if (-not $isNewTeam) {
    $channelResponse = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/channels"
    $existingChannels = @($channelResponse.value)
}

$channelPlans = @()
foreach ($planChannel in $plan.Channels) {
    $channelName = $planChannel.ChannelName
    $matched = @($existingChannels | Where-Object { $_.displayName -eq $channelName })
    $channelAction = Get-SeedResourceAction -Existing $matched -ResourceKind 'channel' -ResourceKey $channelName

    $channelId = $null
    $messageAction = 'Create'

    if ($channelAction -eq 'Reuse') {
        $channelId = $matched[0].id
        Write-Host "  REUSE channel '$channelName': $channelId" -ForegroundColor Yellow

        $expectedTop = @()
        $expectedReplies = @{}
        foreach ($m in $planChannel.Messages) {
            $expectedTop += $m.Hash
            if ($expectedReplies.ContainsKey($m.Hash)) {
                $expectedReplies[$m.Hash] = @($expectedReplies[$m.Hash]) + @($m.ReplyHashes)
            } else {
                $expectedReplies[$m.Hash] = @($m.ReplyHashes)
            }
        }

        $existingState = Get-SeedChannelMessageState -TeamId $teamId -ChannelId $channelId
        $state = Compare-SeedTeamsChannelState -ExpectedTopLevelHashes $expectedTop `
                                               -ExpectedReplyHashes $expectedReplies `
                                               -ExistingTopLevelHashes $existingState.TopLevelHashes `
                                               -ExistingReplyHashes $existingState.ReplyHashes

        $messageAction = Get-SeedTeamsChannelAction -State $state -ChannelKey $channelName

        if ($messageAction -eq 'Create') {
            throw ("Aborting: team '$teamDisplayName' already exists but channel '$channelName' holds no seeded " +
                   "messages. Migration mode is already complete for an existing team, so historical timestamps " +
                   "can no longer be written. Resolve the team manually, then re-run.")
        }
        Write-Host "    Messages: $messageAction ($($existingState.TopLevelHashes.Count) top-level found)" -ForegroundColor Gray
    }
    elseif (-not $isNewTeam) {
        throw ("Aborting: team '$teamDisplayName' already exists but channel '$channelName' is missing. " +
               "A channel cannot be added in migration mode to a team whose migration is already complete. " +
               "Resolve the team manually, then re-run.")
    }
    else {
        Write-Host "  CREATE channel '$channelName'" -ForegroundColor White
        $channelBody = @{
            "@microsoft.graph.channelCreationMode" = "migration"
            displayName                            = $channelName
            description                            = $planChannel.Source.channelDescription
            membershipType                         = "standard"
            createdDateTime                        = $teamCreatedDate
        }
        $created = Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/channels" -Body $channelBody
        $channelId = $created.id
        Write-Host "    Channel ID: $channelId" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }

    $channelPlans += [pscustomobject]@{
        Plan          = $planChannel
        ChannelId     = $channelId
        MessageAction = $messageAction
    }
}

# --- Step 3: inject messages with historical dates ---
Write-Host "`n[Step 3] Injecting messages..." -ForegroundColor Yellow

foreach ($cp in $channelPlans) {
    $channelName = $cp.Plan.ChannelName
    Write-Host "`n  --- Channel: $channelName ---" -ForegroundColor Yellow

    if ($cp.MessageAction -eq 'Skip') {
        Write-Host "    SKIP: all $($cp.Plan.Messages.Count) top-level messages and their replies already present." -ForegroundColor Yellow
        continue
    }

    foreach ($msg in $cp.Plan.Messages) {
        $source = $msg.Source
        Write-Host "    [$($source.fromRole)] $($source.createdDateTime)" -ForegroundColor White

        $msgBody = New-SeedMessageBody -Message $source
        $msgResult = Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/channels/$($cp.ChannelId)/messages" -Body $msgBody
        $messageId = $msgResult.id
        if (-not $messageId) { throw "Teams message creation for channel '$channelName' returned no message id." }

        foreach ($reply in @($source.replies)) {
            Write-Host "      -> [$($reply.fromRole)] reply" -ForegroundColor Gray
            $replyBody = New-SeedMessageBody -Message $reply
            Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/channels/$($cp.ChannelId)/messages/$messageId/replies" -Body $replyBody | Out-Null
            Start-Sleep -Seconds 1
        }
        Start-Sleep -Seconds 2
    }
}

# --- Step 4: complete migration (channels first, then team) ---
if ($isNewTeam) {
    Write-Host "`n[Step 4] Completing migration..." -ForegroundColor Yellow

    # Every channel, including General, must be completed before the team.
    $allChannels = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/channels"
    foreach ($ch in @($allChannels.value)) {
        Write-Host "  Completing channel: $($ch.displayName)" -ForegroundColor White
        try {
            Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/channels/$($ch.id)/completeMigration" | Out-Null
        } catch {
            if (Test-SeedMigrationAlreadyComplete -ErrorMessage $_.Exception.Message) {
                Write-Host "    (already completed)" -ForegroundColor Gray
            } else {
                throw "Failed to complete migration for channel '$($ch.displayName)' ($($ch.id)): $($_.Exception.Message)"
            }
        }
        Start-Sleep -Seconds 2
    }

    Write-Host "  Completing team migration..." -ForegroundColor White
    try {
        Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/completeMigration" | Out-Null
    } catch {
        if (Test-SeedMigrationAlreadyComplete -ErrorMessage $_.Exception.Message) {
            Write-Host "    (already completed)" -ForegroundColor Gray
        } else {
            throw "Failed to complete migration for team '$teamDisplayName' ($teamId): $($_.Exception.Message)"
        }
    }
    Start-Sleep -Seconds 5
} else {
    Write-Host "`n[Step 4] Completing migration - SKIPPED (reused team is already migrated)" -ForegroundColor DarkGray
}

# --- Step 5: add team members (idempotent) ---
Write-Host "`n[Step 5] Adding team members..." -ForegroundColor Yellow

$adminUpn = $config.adminUpn
foreach ($prop in $config.roles.PSObject.Properties) {
    $role = $prop.Value
    $upn = $role.upn

    $userId = Get-UserId $upn
    $memberRoles = if ($upn -eq $ownerUpn -or $upn -eq $adminUpn) { @("owner") } else { @() }
    Write-Host "  Adding: $($role.displayName) ($upn) [$(if ($memberRoles.Count -gt 0) { 'owner' } else { 'member' })]" -ForegroundColor White

    $memberBody = @{
        "@odata.type"     = "#microsoft.graph.aadUserConversationMember"
        "roles"           = $memberRoles
        "user@odata.bind" = "https://graph.microsoft.com/v1.0/users('$userId')"
    }

    try {
        Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/teams/$teamId/members" -Body $memberBody | Out-Null
    } catch {
        if (Test-SeedMemberAlreadyExists -ErrorMessage $_.Exception.Message) {
            Write-Host "    (already a member)" -ForegroundColor Gray
        } else {
            throw "Failed to add '$upn' to team '$teamDisplayName' ($teamId): $($_.Exception.Message)"
        }
    }
    Start-Sleep -Seconds 1
}

$global:SeedTeamsResult = [pscustomobject]@{
    TeamDisplayName = $teamDisplayName
    TeamId          = $teamId
    TeamAction      = $teamAction
    Channels        = @($channelPlans | ForEach-Object {
        [pscustomobject]@{
            ChannelName   = $_.Plan.ChannelName
            ChannelId     = $_.ChannelId
            MessageAction = $_.MessageAction
        }
    })
}

Write-Host "`n===== Teams Channel Seeding Complete =====" -ForegroundColor Cyan
Write-Host "Team: $teamDisplayName [$teamAction] -> $teamId" -ForegroundColor Green
foreach ($c in $global:SeedTeamsResult.Channels) {
    Write-Host "  Channel '$($c.ChannelName)' [$($c.MessageAction)] -> $($c.ChannelId)" -ForegroundColor Green
}
