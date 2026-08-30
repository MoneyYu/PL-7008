<#
.SYNOPSIS
    Offline Microsoft Graph stub probe for the PL-7008 seed engine test harness.
.DESCRIPTION
    Runs a real engine script (Invoke-SeedPreflight.ps1 / Invoke-SeedTeamsChannel.ps1) in a
    child process against an in-process fake Graph. `Invoke-RestMethod` is shadowed by a
    function in this script's scope, so every request the engine makes is recorded and
    answered locally. NO NETWORK CALL IS EVER MADE and no tenant is contacted.

    The fake tenant content is derived from the scenario's own teams-messages.json /
    emails.json, so the probe exercises the real hashing, pagination, matching and
    idempotency code paths rather than a hand-written fixture.

    Results are written as UTF-8 JSON to -ResultPath (stdout is only for humans):
      Threw / ErrorMessage / Requests[] / Findings[] / TeamsResult

.PARAMETER Target
    Which engine script to drive: Preflight or Teams.
.PARAMETER Mode
    Fake tenant state, see Get-StubTenantState below.
.PARAMETER EngineDir
    seed-data/engine directory holding the scripts under test.
.PARAMETER ScenarioDir
    Scenario directory providing teams-messages.json / emails.json / sharepoint-sites.json.
.PARAMETER ConfigPath
    Throwaway config.json (copied from config.json.example by the harness).
.PARAMETER ResultPath
    Where to write the JSON probe result.
#>
param(
    [Parameter(Mandatory)][ValidateSet('Preflight', 'Teams')][string]$Target,
    [Parameter(Mandatory)][string]$Mode,
    [Parameter(Mandatory)][string]$EngineDir,
    [Parameter(Mandatory)][string]$ScenarioDir,
    [Parameter(Mandatory)][string]$ConfigPath,
    [Parameter(Mandatory)][string]$ResultPath
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# The engine reads $global:AccessToken for its Authorization header. Nothing authenticates
# here - the stub never inspects the header and never leaves the process.
$global:AccessToken = 'stub-token-no-authentication-happens-here'

$global:SeedProbeRequests = New-Object 'System.Collections.Generic.List[object]'

$global:SeedProbeTeamId = 'stub-team-0001'
$global:SeedProbeGeneralId = 'stub-ch-general'
$global:SeedProbeChannelId = 'stub-ch-0001'

$global:SeedProbeConfig = Get-Content $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
$teamsData = Get-Content (Join-Path $ScenarioDir 'teams-messages.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$emailData = Get-Content (Join-Path $ScenarioDir 'emails.json') -Raw -Encoding UTF8 | ConvertFrom-Json

# ───────────────────────────────────────────────────────
# Fake tenant content
# ───────────────────────────────────────────────────────

# Graph re-serializes stored HTML with its own indentation; the probe reproduces that so the
# engine's normalization + hashing is genuinely exercised.
function Add-StubHtmlNoise {
    param([string]$Html)
    return "`r`n  " + ($Html -replace '><', ">`r`n  <") + "  `r`n"
}

function New-StubGraphError {
    param([Parameter(Mandatory)][string]$Json, [string]$Plain = 'Response status code does not indicate success: 400 (Bad Request).')
    $ex = [System.Net.Http.HttpRequestException]::new($Plain)
    $record = [System.Management.Automation.ErrorRecord]::new(
        $ex, 'StubGraphHttpError', [System.Management.Automation.ErrorCategory]::InvalidOperation, $null)
    # PowerShell 7 puts the Graph JSON payload here, not in Exception.Message.
    $record.ErrorDetails = [System.Management.Automation.ErrorDetails]::new($Json)
    return $record
}

function New-StubChannelMessages {
    param([switch]$DropReply, [switch]$ExtraMessage)

    $channel = @($teamsData.channels)[0]
    $messages = @()
    $index = 0
    foreach ($m in (@($channel.messages) | Sort-Object { $_.order })) {
        $messageId = "stub-msg-$index"
        $replies = @()
        $replyIndex = 0
        foreach ($r in @($m.replies)) {
            $skip = ($DropReply -and $index -eq 1 -and $replyIndex -eq 0)
            if (-not $skip) {
                $replies += [pscustomobject]@{
                    id          = "$messageId-r$replyIndex"
                    messageType = 'message'
                    body        = [pscustomobject]@{ contentType = 'html'; content = (Add-StubHtmlNoise $r.bodyHtml) }
                }
            }
            $replyIndex++
        }
        $messages += [pscustomobject]@{
            id          = $messageId
            messageType = 'message'
            body        = [pscustomobject]@{ contentType = 'html'; content = (Add-StubHtmlNoise $m.bodyHtml) }
            Replies     = $replies
        }
        $index++
    }

    if ($ExtraMessage) {
        $messages += [pscustomobject]@{
            id          = 'stub-msg-extra'
            messageType = 'message'
            body        = [pscustomobject]@{ contentType = 'html'; content = '<p>手動補的訊息，不在 scenario 宣告內</p>' }
            Replies     = @()
        }
    }

    # A system event message must be ignored by the engine.
    $messages += [pscustomobject]@{
        id          = 'stub-msg-system'
        messageType = 'systemEventMessage'
        body        = [pscustomobject]@{ contentType = 'html'; content = '<systemEventMessage/>' }
        Replies     = @()
    }

    return $messages
}

function New-StubInboxThread {
    param([Parameter(Mandatory)][int]$ThreadIndex, [Parameter(Mandatory)][int]$Count)

    $thread = @($emailData.emailThreads)[$ThreadIndex]
    $ordered = @($thread.emails | Sort-Object { $_.order })
    $firstSubject = $ordered[0].subject
    $messages = @()
    for ($i = 0; $i -lt $Count -and $i -lt $ordered.Count; $i++) {
        $subject = if ($i -eq 0) { $firstSubject } else { "RE: $firstSubject" }
        $messages += [pscustomobject]@{
            id               = "stub-mail-$ThreadIndex-$i"
            subject          = $subject
            conversationId   = "stub-conv-$ThreadIndex"
            receivedDateTime = ('2026-08-{0:d2}T09:0{1}:00Z' -f (10 + $ThreadIndex), $i)
        }
    }
    return $messages
}

function New-StubInboxFiller {
    param([int]$Count = 3)
    $messages = @()
    for ($i = 0; $i -lt $Count; $i++) {
        $messages += [pscustomobject]@{
            id               = "stub-mail-filler-$i"
            subject          = "【公告】無關的信件 $i"
            conversationId   = "stub-conv-filler-$i"
            receivedDateTime = ('2026-08-01T0{0}:00:00Z' -f $i)
        }
    }
    return $messages
}

# Mode -> fake tenant state.
function Get-StubTenantState {
    param([Parameter(Mandatory)][string]$Mode)

    $state = [pscustomobject]@{
        TeamExists               = $true
        AllowCreation            = $false
        MigrationAlreadyComplete = $true
        MembersAlreadyExist      = $true
        MigrationFinalizedWording = $false
        ChannelReadRequiresBeta  = $false
        Channels                 = @(
            [pscustomobject]@{ id = $global:SeedProbeGeneralId; displayName = 'General' }
            [pscustomobject]@{ id = $global:SeedProbeChannelId; displayName = @($teamsData.channels)[0].channelName }
        )
        Messages                 = (New-StubChannelMessages)
        Inbox                    = @()
        InboxPageSize            = 1000
    }

    switch ($Mode) {
        'TeamCompleteMailComplete' {
            $state.Inbox = @(New-StubInboxThread -ThreadIndex 0 -Count 4) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)
        }
        'TeamMissingReply' {
            $state.Messages = (New-StubChannelMessages -DropReply)
            $state.Inbox = @(New-StubInboxThread -ThreadIndex 0 -Count 4) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)
        }
        'TeamExtraMessage' {
            $state.Messages = (New-StubChannelMessages -ExtraMessage)
            $state.Inbox = @(New-StubInboxThread -ThreadIndex 0 -Count 4) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)
        }
        'TeamMissingChannel' {
            $state.Channels = @([pscustomobject]@{ id = $global:SeedProbeGeneralId; displayName = 'General' })
            $state.Inbox = @(New-StubInboxThread -ThreadIndex 0 -Count 4) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)
        }
        'TeamDuplicateChannel' {
            $state.Channels = @(
                [pscustomobject]@{ id = $global:SeedProbeGeneralId; displayName = 'General' }
                [pscustomobject]@{ id = $global:SeedProbeChannelId; displayName = @($teamsData.channels)[0].channelName }
                [pscustomobject]@{ id = 'stub-ch-dupe'; displayName = @($teamsData.channels)[0].channelName }
            )
            $state.Inbox = @(New-StubInboxThread -ThreadIndex 0 -Count 4) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)
        }
        'MailDeletedOnly' {
            # Both threads exist ONLY in Deleted Items (served by the unscoped /messages
            # collection). A correct Inbox-scoped lookup must report 0 -> Create.
            $state.TeamExists = $false
            $state.Inbox = @()
        }
        'MailPartial' {
            $state.TeamExists = $false
            $state.Inbox = @(New-StubInboxThread -ThreadIndex 0 -Count 2) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)
        }
        'MailPaged' {
            $state.TeamExists = $false
            $state.Inbox = @(New-StubInboxFiller -Count 3) +
                           @(New-StubInboxThread -ThreadIndex 0 -Count 4) +
                           @(New-StubInboxThread -ThreadIndex 1 -Count 3)
            $state.InboxPageSize = 4
        }
        'ReusedCompleteTeam' {
            $state.Inbox = @()
        }
        'ChannelReadNeedsBeta' {
            # The moneyyu app registration holds Group.ReadWrite.All + Teamwork.Migrate.All but
            # no ChannelMessage.Read.* role, so v1.0 list-channel-messages answers 403 while the
            # identical beta read succeeds. The engine must fall back instead of aborting.
            $state.ChannelReadRequiresBeta = $true
            $state.Inbox = @(New-StubInboxThread -ThreadIndex 0 -Count 4) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)
        }
        'MigrationFinalizedWording' {
            # Live wording observed on a re-run: Graph answers a repeated completeMigration with
            # "Channel has already been finalized." instead of "already been completed".
            $state.MigrationFinalizedWording = $true
            $state.Inbox = @()
        }
        'ReusedIncompleteTeam' {
            $state.Messages = (New-StubChannelMessages -DropReply)
            $state.Inbox = @()
        }
        'NewTeam' {
            # Nothing exists yet: the create path posts the whole declared set and completes
            # migration for real.
            $state.TeamExists = $false
            $state.AllowCreation = $true
            $state.MigrationAlreadyComplete = $false
            $state.MembersAlreadyExist = $false
            $state.Messages = @()
            $state.Inbox = @()
        }
        default { throw "Unknown probe mode '$Mode'." }
    }
    return $state
}

$global:SeedProbeTenant = Get-StubTenantState -Mode $Mode
$global:SeedProbeMessageCount = 0
$global:SeedProbeReplyCount = 0

# Deleted Items content: always the COMPLETE set of both threads. Any engine that counts the
# unscoped /users/{upn}/messages collection therefore sees a complete thread and skips - which
# is exactly the defect the Inbox-scoped lookup must avoid.
$global:SeedProbeDeleted = @(New-StubInboxThread -ThreadIndex 0 -Count 4) + @(New-StubInboxThread -ThreadIndex 1 -Count 3)

# ───────────────────────────────────────────────────────
# Fake Graph
# ───────────────────────────────────────────────────────
function Get-StubPage {
    param([object[]]$Items, [string]$Uri, [int]$PageSize)

    $skip = 0
    if ($Uri -match '(?i)(?:\$|%24)skiptoken=(\d+)') { $skip = [int]$Matches[1] }
    $all = @($Items)
    $page = @($all | Select-Object -Skip $skip -First $PageSize)
    $nextSkip = $skip + $page.Count

    $response = [ordered]@{ value = $page }
    if ($nextSkip -lt $all.Count) {
        $separator = if ($Uri -match '\?') { '&' } else { '?' }
        $base = $Uri -replace '(?i)[&?](?:\$|%24)skiptoken=\d+', ''
        $response['@odata.nextLink'] = "$base$separator`$skiptoken=$nextSkip"
    }
    return [pscustomobject]$response
}

function Get-StubResponse {
    param([string]$Method, [string]$Uri)

    if ($Method -eq 'POST') {
        if ($Uri -match '/teams/[^/]+/channels/[^/]+/completeMigration$') {
            if ($global:SeedProbeTenant.MigrationFinalizedWording) {
                throw (New-StubGraphError -Json '{"error":{"code":"BadRequest","message":"Channel has already been finalized."}}')
            }
            if ($global:SeedProbeTenant.MigrationAlreadyComplete) {
                throw (New-StubGraphError -Json '{"error":{"code":"Request_BadRequest","message":"Migration has already been completed for this channel."}}')
            }
            return $null
        }
        if ($Uri -match '/teams/[^/]+/completeMigration$') {
            if ($global:SeedProbeTenant.MigrationFinalizedWording) {
                throw (New-StubGraphError -Json '{"error":{"code":"BadRequest","message":"Team has already been finalized."}}')
            }
            if ($global:SeedProbeTenant.MigrationAlreadyComplete) {
                throw (New-StubGraphError -Json '{"error":{"code":"Request_BadRequest","message":"The team is not in migration mode."}}')
            }
            return $null
        }
        if ($Uri -match '/teams/[^/]+/members$') {
            if ($global:SeedProbeTenant.MembersAlreadyExist) {
                throw (New-StubGraphError -Json '{"error":{"code":"Request_BadRequest","message":"One or more added object references already exist for the following modified properties: ''members''."}}')
            }
            return [pscustomobject]@{ id = 'stub-membership' }
        }
        if ($global:SeedProbeTenant.AllowCreation) {
            if ($Uri -match '/v1\.0/teams$') {
                return [pscustomobject]@{ id = $global:SeedProbeTeamId }
            }
            if ($Uri -match '/teams/[^/]+/channels$') {
                return [pscustomobject]@{ id = $global:SeedProbeChannelId; displayName = @($global:SeedProbeTenant.Channels)[1].displayName }
            }
            if ($Uri -match '/channels/[^/]+/messages/[^/]+/replies$') {
                $global:SeedProbeReplyCount++
                return [pscustomobject]@{ id = "stub-created-reply-$($global:SeedProbeReplyCount)" }
            }
            if ($Uri -match '/channels/[^/]+/messages$') {
                $global:SeedProbeMessageCount++
                return [pscustomobject]@{ id = "stub-created-msg-$($global:SeedProbeMessageCount)" }
            }
        }
        throw "STUB: unexpected write POST $Uri"
    }
    if ($Method -ne 'GET') { throw "STUB: unexpected $Method $Uri" }

    if ($Uri -match '/groups\?') {
        if ($Uri -match '(?i)displayName%20eq') {
            if (-not $global:SeedProbeTenant.TeamExists) { return [pscustomobject]@{ value = @() } }
            return [pscustomobject]@{
                value = @([pscustomobject]@{
                    id                          = $global:SeedProbeTeamId
                    displayName                 = $global:SeedProbeConfig.teamDisplayName
                    mailNickname                = 'stub-team-alias'
                    resourceProvisioningOptions = @('Team')
                })
            }
        }
        # site alias lookup: nothing exists yet
        return [pscustomobject]@{ value = @() }
    }

    if ($Uri -match '/teams/[^/]+/channels/([^/?]+)/messages/([^/?]+)/replies') {
        if ($global:SeedProbeTenant.ChannelReadRequiresBeta -and $Uri -match '/v1\.0/') {
            throw (New-StubGraphError -Json ('{"error":{"code":"Forbidden","message":"Missing role permissions on the request. ' +
                'API requires one of ''ChannelMessage.Read.All, ChannelMessage.Read.Group''. Roles on the request ' +
                '''Teamwork.Migrate.All, Group.ReadWrite.All''."}}') -Plain 'Response status code does not indicate success: 403 (Forbidden).')
        }
        $messageId = $Matches[2]
        $parent = @($global:SeedProbeTenant.Messages | Where-Object { $_.id -eq $messageId })
        if ($parent.Count -eq 0) { return [pscustomobject]@{ value = @() } }
        return Get-StubPage -Items @($parent[0].Replies) -Uri $Uri -PageSize 50
    }

    if ($Uri -match '/teams/[^/]+/channels/([^/?]+)/messages') {
        if ($global:SeedProbeTenant.ChannelReadRequiresBeta -and $Uri -match '/v1\.0/') {
            throw (New-StubGraphError -Json ('{"error":{"code":"Forbidden","message":"Missing role permissions on the request. ' +
                'API requires one of ''ChannelMessage.Read.All, ChannelMessage.Read.Group''. Roles on the request ' +
                '''Teamwork.Migrate.All, Group.ReadWrite.All''."}}') -Plain 'Response status code does not indicate success: 403 (Forbidden).')
        }
        # Two pages, so @odata.nextLink handling is exercised for channel messages too.
        return Get-StubPage -Items @($global:SeedProbeTenant.Messages) -Uri $Uri -PageSize 4
    }

    if ($Uri -match '/teams/[^/]+/channels(\?|$)') {
        return [pscustomobject]@{ value = @($global:SeedProbeTenant.Channels) }
    }

    if ($Uri -match '(?i)/mailFolders/[^/?]+/messages') {
        return Get-StubPage -Items @($global:SeedProbeTenant.Inbox) -Uri $Uri -PageSize $global:SeedProbeTenant.InboxPageSize
    }

    if ($Uri -match '/users/[^/]+/messages') {
        # Unscoped mailbox collection == Inbox + Deleted Items + Sent Items.
        if ($Uri -match '(?i)conversationId%20eq%20%27([^%]+)%27') {
            $conversationId = $Matches[1]
            return [pscustomobject]@{ value = @($global:SeedProbeDeleted | Where-Object { $_.conversationId -eq $conversationId }) }
        }
        if ($Uri -match '(?i)subject%20eq%20%27(.+?)%27') {
            $subject = [System.Uri]::UnescapeDataString(($Matches[1] -replace '%27%27', '%27'))
            return [pscustomobject]@{ value = @($global:SeedProbeDeleted | Where-Object { $_.subject -eq $subject }) }
        }
        return Get-StubPage -Items @($global:SeedProbeDeleted) -Uri $Uri -PageSize 50
    }

    if ($Uri -match '/users/([^/?]+)$') {
        return [pscustomobject]@{ id = "stub-user-$($Matches[1] -replace '[^a-zA-Z0-9]', '-')"; userPrincipalName = $Matches[1] }
    }

    throw "STUB: unhandled GET $Uri"
}

# Shadows the real cmdlet for every script invoked from this scope.
function Invoke-RestMethod {
    [CmdletBinding()]
    param(
        [string]$Method,
        [string]$Uri,
        $Headers,
        $Body,
        $ContentType
    )
    # The engine sends UTF-8 encoded JSON bytes; decode them so tests can assert on the exact
    # wire payload (a PowerShell array that collapsed to a scalar is only visible here).
    $bodyText = $null
    if ($null -ne $Body) {
        if ($Body -is [byte[]]) { $bodyText = [System.Text.Encoding]::UTF8.GetString($Body) }
        else { $bodyText = "$Body" }
    }
    $global:SeedProbeRequests.Add([pscustomobject]@{ Method = $Method; Uri = $Uri; Body = $bodyText })
    return (Get-StubResponse -Method $Method -Uri $Uri)
}

# Keep probes fast: the engine's throttling pauses are irrelevant to a local stub.
function Start-Sleep {
    [CmdletBinding()]
    param([int]$Seconds, [int]$Milliseconds)
    return
}

# ───────────────────────────────────────────────────────
# Drive the engine script
# ───────────────────────────────────────────────────────
$threw = $false
$errorMessage = ''
$errorStack = ''
try {
    if ($Target -eq 'Preflight') {
        & (Join-Path $EngineDir 'Invoke-SeedPreflight.ps1') `
            -ConfigPath $ConfigPath `
            -EmailsPath (Join-Path $ScenarioDir 'emails.json') `
            -TeamsMessagesPath (Join-Path $ScenarioDir 'teams-messages.json') `
            -SharePointPath (Join-Path $ScenarioDir 'sharepoint-sites.json')
    } else {
        & (Join-Path $EngineDir 'Invoke-SeedTeamsChannel.ps1') `
            -ConfigPath $ConfigPath `
            -TeamsMessagesPath (Join-Path $ScenarioDir 'teams-messages.json')
    }
} catch {
    $threw = $true
    $errorMessage = "$($_.Exception.Message)"
    $errorStack = "$($_.ScriptStackTrace)"
}

$findings = @()
if ($global:SeedPreflightResult) {
    $findings = @($global:SeedPreflightResult | ForEach-Object {
        [ordered]@{ Kind = "$($_.Kind)"; Key = "$($_.Key)"; Action = "$($_.Action)"; Id = "$($_.Id)" }
    })
}

$teamsResult = $null
if ($global:SeedTeamsResult) {
    $teamsResult = [ordered]@{
        TeamId     = "$($global:SeedTeamsResult.TeamId)"
        TeamAction = "$($global:SeedTeamsResult.TeamAction)"
        Channels   = @($global:SeedTeamsResult.Channels | ForEach-Object {
            [ordered]@{ ChannelName = "$($_.ChannelName)"; ChannelId = "$($_.ChannelId)"; MessageAction = "$($_.MessageAction)" }
        })
    }
}

$result = [ordered]@{
    Target       = $Target
    Mode         = $Mode
    Threw        = $threw
    ErrorMessage = $errorMessage
    ErrorStack   = $errorStack
    Requests     = @($global:SeedProbeRequests | ForEach-Object { [ordered]@{ Method = "$($_.Method)"; Uri = "$($_.Uri)"; Body = $(if ($null -eq $_.Body) { $null } else { "$($_.Body)" }) } })
    Findings     = $findings
    TeamsResult  = $teamsResult
}

$json = $result | ConvertTo-Json -Depth 8
[System.IO.File]::WriteAllText($ResultPath, $json, (New-Object System.Text.UTF8Encoding($false)))
exit 0
