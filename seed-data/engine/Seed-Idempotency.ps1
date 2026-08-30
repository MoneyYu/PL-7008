<#
.SYNOPSIS
    Shared idempotency / fail-fast helpers for the PL-7008 M365 seed engine.
.DESCRIPTION
    Pure functions only — no Microsoft Graph calls, no side effects, no output.
    Dot-source this file from the seeding scripts:

        . "$PSScriptRoot\Seed-Idempotency.ps1"

    Design rules encoded here:
      * A seed run either creates a resource from scratch, or reuses a resource
        it can prove is complete. Anything in between aborts.
      * Never guess between duplicate tenant resources.
      * Never resume a partially seeded email thread or Teams channel: the
        historical timestamps used by the Teams migration API cannot be
        back-filled once migration is completed, and re-sending mail would
        duplicate the thread.
#>

# ───────────────────────────────────────────────────────
# Content normalization + hashing
# ───────────────────────────────────────────────────────

# Normalize HTML message content so that inconsequential whitespace introduced by
# Microsoft Graph (indentation, CRLF, spacing between tags) does not change the hash.
function ConvertTo-SeedNormalizedContent {
    [CmdletBinding()]
    [OutputType([string])]
    param(
        [Parameter(Mandatory)][AllowEmptyString()][AllowNull()][string]$Content
    )

    if ([string]::IsNullOrEmpty($Content)) { return '' }

    $text = $Content -replace "`r`n", "`n"
    $text = $text -replace '\s+', ' '
    $text = $text -replace '>\s+<', '><'
    $text = $text -replace '>\s+', '>'
    $text = $text -replace '\s+<', '<'
    return $text.Trim()
}

# Stable SHA-256 (lowercase hex) of the normalized content.
function Get-SeedContentHash {
    [CmdletBinding()]
    [OutputType([string])]
    param(
        [Parameter(Mandatory)][AllowEmptyString()][AllowNull()][string]$Content
    )

    $normalized = ConvertTo-SeedNormalizedContent -Content $Content
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($normalized)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $digest = $sha.ComputeHash($bytes)
    } finally {
        $sha.Dispose()
    }
    return (-join ($digest | ForEach-Object { $_.ToString('x2') }))
}

# ───────────────────────────────────────────────────────
# Resource cardinality
# ───────────────────────────────────────────────────────

# 0 matches -> 'Create'; exactly 1 -> 'Reuse'; more than 1 -> throw.
# The error lists resource ids/names only, and never picks one of the duplicates.
function Get-SeedResourceAction {
    [CmdletBinding()]
    [OutputType([string])]
    param(
        [Parameter()][AllowNull()][AllowEmptyCollection()][object[]]$Existing,
        [Parameter(Mandatory)][string]$ResourceKind,
        [Parameter(Mandatory)][string]$ResourceKey
    )

    $items = @($Existing | Where-Object { $null -ne $_ })

    if ($items.Count -eq 0) { return 'Create' }
    if ($items.Count -eq 1) { return 'Reuse' }

    $described = foreach ($item in $items) {
        $props = @($item.PSObject.Properties.Name)
        $id = if ($props -contains 'id') { $item.id } else { '<no-id>' }
        $name = if ($props -contains 'displayName') { $item.displayName }
                elseif ($props -contains 'name') { $item.name }
                else { '<no-name>' }
        "$id ($name)"
    }

    $list = $described -join '; '
    $message = "Ambiguous tenant state: found $($items.Count) '$ResourceKind' resources matching '$ResourceKey': $list. " +
               "The seeder will not pick one of them and will not delete anything. " +
               "Resolve this manually in the tenant, then re-run."
    throw $message
}

# ───────────────────────────────────────────────────────
# Email thread state
# ───────────────────────────────────────────────────────

# 0 existing -> 'Create'; exactly the expected count -> 'Skip'; anything else -> throw.
# The count is taken from the conversation in the adminUpn mailbox (admin is CC on
# every seeded message, so a complete thread has exactly one message per declared email).
function Get-SeedEmailThreadAction {
    [CmdletBinding()]
    [OutputType([string])]
    param(
        [Parameter(Mandatory)][int]$ExistingMessageCount,
        [Parameter(Mandatory)][int]$ExpectedMessageCount,
        [Parameter(Mandatory)][string]$ThreadKey
    )

    if ($ExpectedMessageCount -le 0) {
        throw "Invalid scenario data: email thread '$ThreadKey' declares $ExpectedMessageCount expected messages."
    }
    if ($ExistingMessageCount -lt 0) {
        throw "Invalid mailbox state: email thread '$ThreadKey' reported $ExistingMessageCount existing messages."
    }

    if ($ExistingMessageCount -eq 0) { return 'Create' }
    if ($ExistingMessageCount -eq $ExpectedMessageCount) { return 'Skip' }

    if ($ExistingMessageCount -lt $ExpectedMessageCount) {
        throw ("Partial email thread '$ThreadKey': the admin mailbox holds $ExistingMessageCount of " +
               "$ExpectedMessageCount expected messages. The seeder never resumes or duplicates a partial " +
               "thread. Remove the partial conversation manually, then re-run.")
    }

    throw ("Ambiguous email thread '$ThreadKey': the admin mailbox holds $ExistingMessageCount messages but " +
           "only $ExpectedMessageCount are expected (excess or duplicated thread). Resolve this manually, then re-run.")
}

# ───────────────────────────────────────────────────────
# Teams expected plan + channel state
# ───────────────────────────────────────────────────────

# Build the declared message plan (content hashes) from teams-messages.json channels.
function Get-SeedExpectedTeamsPlan {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][AllowNull()]$Channels
    )

    $channelList = @()
    $topLevelCount = 0
    $replyCount = 0

    foreach ($channel in @($Channels)) {
        $messages = @()
        foreach ($msg in (@($channel.messages) | Sort-Object { $_.order })) {
            $replyHashes = @()
            if (@($msg.PSObject.Properties.Name) -contains 'replies' -and $msg.replies) {
                foreach ($reply in @($msg.replies)) {
                    $replyHashes += (Get-SeedContentHash -Content $reply.bodyHtml)
                    $replyCount++
                }
            }
            $messages += [pscustomobject]@{
                Order       = $msg.order
                FromRole    = $msg.fromRole
                Hash        = (Get-SeedContentHash -Content $msg.bodyHtml)
                ReplyHashes = $replyHashes
                Source      = $msg
            }
            $topLevelCount++
        }
        $channelList += [pscustomobject]@{
            ChannelName = $channel.channelName
            Messages    = $messages
            Source      = $channel
        }
    }

    return [pscustomobject]@{
        Channels      = $channelList
        TopLevelCount = $topLevelCount
        ReplyCount    = $replyCount
    }
}

# Compare declared hashes against what the tenant actually holds.
# ExpectedReplyHashes / ExistingReplyHashes map a parent content hash to its reply hashes.
function Compare-SeedTeamsChannelState {
    [CmdletBinding()]
    param(
        [Parameter()][AllowNull()][AllowEmptyCollection()][string[]]$ExpectedTopLevelHashes,
        [Parameter()][AllowNull()]$ExpectedReplyHashes,
        [Parameter()][AllowNull()][AllowEmptyCollection()][string[]]$ExistingTopLevelHashes,
        [Parameter()][AllowNull()]$ExistingReplyHashes
    )

    $expectedTop = @($ExpectedTopLevelHashes)
    $existingTop = @($ExistingTopLevelHashes)
    $expectedReplies = if ($ExpectedReplyHashes) { $ExpectedReplyHashes } else { @{} }
    $existingReplies = if ($ExistingReplyHashes) { $ExistingReplyHashes } else { @{} }

    $missingTopLevel = @($expectedTop | Where-Object { $existingTop -notcontains $_ })

    $missingReplies = @()
    foreach ($parentHash in $expectedReplies.Keys) {
        $expected = @($expectedReplies[$parentHash])
        $actual = @()
        if ($existingReplies.ContainsKey($parentHash)) { $actual = @($existingReplies[$parentHash]) }
        foreach ($replyHash in $expected) {
            if ($actual -notcontains $replyHash) { $missingReplies += "$parentHash/$replyHash" }
        }
    }

    $existingCount = $existingTop.Count
    foreach ($parentHash in $existingReplies.Keys) {
        $existingCount += @($existingReplies[$parentHash]).Count
    }

    return [pscustomobject]@{
        MissingTopLevel = $missingTopLevel
        MissingReplies  = $missingReplies
        ExistingCount   = $existingCount
        IsEmpty         = ($existingCount -eq 0)
        IsComplete      = (($missingTopLevel.Count -eq 0) -and ($missingReplies.Count -eq 0))
    }
}

# Empty channel -> 'Create'; complete channel -> 'Skip'; anything in between aborts.
#
# Controller ruling (SDD ledger, Task 3): an existing dated team that is missing any
# expected top-level message or reply must abort. Automatic recovery is unsafe because
# Teams migration mode may already have been completed, in which case historical
# createdDateTime values can no longer be written and a "resume" would silently produce
# a demo dataset with wrong dates or duplicated messages.
function Get-SeedTeamsChannelAction {
    [CmdletBinding()]
    [OutputType([string])]
    param(
        [Parameter(Mandatory)]$State,
        [Parameter(Mandatory)][string]$ChannelKey
    )

    if ($State.IsEmpty) { return 'Create' }
    if ($State.IsComplete) { return 'Skip' }

    $detail = @()
    if ($State.MissingTopLevel.Count -gt 0) { $detail += "$($State.MissingTopLevel.Count) top-level message(s)" }
    if ($State.MissingReplies.Count -gt 0) { $detail += "$($State.MissingReplies.Count) reply/replies" }

    throw ("Aborting: channel '$ChannelKey' already exists but is incomplete — missing " +
           ($detail -join ' and ') + ". Teams migration may already have been completed for this team, so " +
           "historical timestamps can no longer be written and resuming would corrupt the demo dataset. " +
           "This seeder never resumes a partially migrated team and never deletes tenant resources: " +
           "resolve the team manually, then re-run.")
}

# ───────────────────────────────────────────────────────
# Known-idempotent Graph error predicates
# ───────────────────────────────────────────────────────

function Test-SeedMigrationAlreadyComplete {
    [CmdletBinding()]
    [OutputType([bool])]
    param([Parameter(Mandatory)][AllowEmptyString()][AllowNull()][string]$ErrorMessage)
    if ([string]::IsNullOrEmpty($ErrorMessage)) { return $false }
    return [bool]($ErrorMessage -match 'already been completed|not in migration')
}

function Test-SeedMemberAlreadyExists {
    [CmdletBinding()]
    [OutputType([bool])]
    param([Parameter(Mandatory)][AllowEmptyString()][AllowNull()][string]$ErrorMessage)
    if ([string]::IsNullOrEmpty($ErrorMessage)) { return $false }
    return [bool]($ErrorMessage -match 'already exist')
}

function Test-SeedAlreadyExistsError {
    [CmdletBinding()]
    [OutputType([bool])]
    param([Parameter(Mandatory)][AllowEmptyString()][AllowNull()][string]$ErrorMessage)
    if ([string]::IsNullOrEmpty($ErrorMessage)) { return $false }
    return [bool]($ErrorMessage -match 'already exist|nameAlreadyExists')
}
