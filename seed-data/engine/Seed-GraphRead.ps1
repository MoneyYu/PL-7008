<#
.SYNOPSIS
    Shared read-only Microsoft Graph collection readers for the PL-7008 M365 seed engine.
.DESCRIPTION
    GET requests only. Nothing here creates, modifies or deletes a tenant resource, and no
    resource is ever matched by wildcard.

    Dot-source this file from a script that already defines its own

        Invoke-Graph -Method GET -Uri <uri>

    wrapper (that is where the bearer token lives). Every collection read pages through
    `@odata.nextLink`: a partial first page would otherwise make a complete team or a
    complete mail thread look incomplete and abort a healthy re-run.

    Preflight (engine/Invoke-SeedPreflight.ps1) and the Teams phase
    (engine/Invoke-SeedTeamsChannel.ps1) both consume these readers so that the state they
    verify is produced by exactly one implementation.
#>

. "$PSScriptRoot\Seed-Idempotency.ps1"

# Follow @odata.nextLink until the collection is exhausted.
function Get-SeedGraphCollection {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Uri,
        [int]$MaxPages = 100
    )

    $items = @()
    $next = $Uri
    $page = 0

    while ($next) {
        $page++
        if ($page -gt $MaxPages) {
            throw "Graph collection '$Uri' returned more than $MaxPages pages; refusing to keep paging."
        }

        $response = Invoke-Graph -Method GET -Uri $next
        if ($null -eq $response) { break }

        $props = @($response.PSObject.Properties.Name)
        if ($props -contains 'value') { $items += @($response.value) }

        $following = $null
        if ($props -contains '@odata.nextLink') { $following = $response.'@odata.nextLink' }
        if ($following -and $following -eq $next) {
            throw "Graph collection '$Uri' returned a self-referencing @odata.nextLink; refusing to loop."
        }
        $next = $following
    }

    return , @($items)
}

# ───────────────────────────────────────────────────────
# Mailbox (Inbox only)
# ───────────────────────────────────────────────────────

# Every seeded message reaches the admin mailbox as an Inbox item (admin is CC on all of
# them). The unscoped /users/{upn}/messages collection also returns Deleted Items and Sent
# Items, so a thread deleted by the operator would still be counted: a partial thread would
# not clear, and a "complete" thread could be skipped although no usable Inbox mail exists.
function Get-SeedInboxMessages {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Upn,
        [int]$PageSize = 100
    )

    $uri = "https://graph.microsoft.com/v1.0/users/$Upn/mailFolders/inbox/messages?" +
           "`$select=id,subject,conversationId,receivedDateTime&`$top=$PageSize"
    $messages = Get-SeedGraphCollection -Uri $uri
    return , @($messages)
}

# Most recent Inbox page only - used while polling for a message that was just sent.
function Get-SeedRecentInboxMessages {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Upn,
        [int]$Top = 50
    )

    $uri = "https://graph.microsoft.com/v1.0/users/$Upn/mailFolders/inbox/messages?" +
           "`$select=id,subject,conversationId,receivedDateTime&`$top=$Top&`$orderby=receivedDateTime%20desc"
    $response = Invoke-Graph -Method GET -Uri $uri
    if ($null -eq $response) { return , @() }
    return , @($response.value)
}

# Thread state for one declared thread, matched manually against the Inbox collection.
# Pass -Messages to reuse a mailbox snapshot across several threads.
function Get-SeedInboxThreadState {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Upn,
        [Parameter(Mandatory)][string]$FirstSubject,
        [Parameter()][AllowNull()]$Messages
    )

    $pool = $Messages
    if ($null -eq $pool) { $pool = Get-SeedInboxMessages -Upn $Upn }
    return Select-SeedThreadMessages -Messages $pool -FirstSubject $FirstSubject
}

# ───────────────────────────────────────────────────────
# Teams
# ───────────────────────────────────────────────────────

function Get-SeedTeamChannels {
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$TeamId)

    $channels = Get-SeedGraphCollection -Uri "https://graph.microsoft.com/v1.0/teams/$TeamId/channels"
    return , @($channels)
}

# Content fingerprint of one channel: the hashes of every top-level message plus, per parent,
# the hashes of its replies. Replies must be fetched separately for every parent because
# list-channel-messages never returns them.
function Get-SeedChannelMessageState {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$TeamId,
        [Parameter(Mandatory)][string]$ChannelId
    )

    $topHashes = @()
    $replyMap = @{}

    $messages = Get-SeedGraphCollection -Uri "https://graph.microsoft.com/v1.0/teams/$TeamId/channels/$ChannelId/messages?`$top=50"
    foreach ($m in @($messages)) {
        if ($m.messageType -and $m.messageType -ne 'message') { continue }
        if (-not $m.body -or -not $m.body.content) { continue }

        $hash = Get-SeedContentHash -Content $m.body.content
        $topHashes += $hash

        $replies = Get-SeedGraphCollection -Uri "https://graph.microsoft.com/v1.0/teams/$TeamId/channels/$ChannelId/messages/$($m.id)/replies?`$top=50"
        $replyHashes = @()
        foreach ($r in @($replies)) {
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
