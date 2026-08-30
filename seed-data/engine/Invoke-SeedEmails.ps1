<#
.SYNOPSIS
    Seed Outlook email threads via Microsoft Graph (Application Permissions).
.DESCRIPTION
    Reads emails.json and sends emails as different users using application permissions.
    Creates real email threads using Send + Reply chain with robust message tracking.

    Idempotency (see engine/Seed-Idempotency.ps1):
      * A thread is keyed by the exact subject of its first message, looked up in the
        adminUpn mailbox (admin is CC on every seeded message).
      * 0 messages            -> create the whole thread
      * exactly the expected  -> skip the whole thread
      * anything else         -> throw (partial or ambiguous state, never resume/duplicate)

    Fail-fast: if the first sent message cannot be found for conversation tracking, or a
    reply target cannot be found, the script throws instead of warning and continuing.
.PARAMETER ConfigPath
    Path to the scenario config.json.
.PARAMETER EmailsPath
    Path to the emails.json data file.
#>
param(
    [Parameter(Mandatory)][string]$ConfigPath,
    [Parameter(Mandatory)][string]$EmailsPath
)

$ErrorActionPreference = "Stop"

. "$PSScriptRoot\Seed-Idempotency.ps1"

$config = Get-Content $ConfigPath -Raw | ConvertFrom-Json
$emailData = Get-Content $EmailsPath -Raw -Encoding UTF8 | ConvertFrom-Json

$adminUpn = $config.adminUpn
if (-not $adminUpn) { throw "config.json is missing 'adminUpn' - email thread idempotency is keyed on the admin mailbox." }

# Build role -> UPN lookup
$roleMap = @{}
foreach ($prop in $config.roles.PSObject.Properties) {
    $roleMap[$prop.Name] = $prop.Value.upn
}

function Get-Upn([string]$role) {
    if (-not $roleMap.ContainsKey($role)) { throw "Unknown role: $role" }
    return $roleMap[$role]
}

function Invoke-Graph {
    param([string]$Method, [string]$Uri, [object]$Body)
    $headers = @{ Authorization = "Bearer $($global:AccessToken)"; "Content-Type" = "application/json" }
    $bodyJson = if ($Body) { $Body | ConvertTo-Json -Depth 20 -Compress } else { $null }
    $params = @{ Method = $Method; Uri = $Uri; Headers = $headers }
    if ($bodyJson) { $params.Body = [System.Text.Encoding]::UTF8.GetBytes($bodyJson) }
    return Invoke-RestMethod @params
}

# Bounded polling for mailbox propagation. Returns $null when the budget is exhausted -
# every caller turns that into a terminating error.
function Wait-SeedForMailboxMessage {
    param(
        [Parameter(Mandatory)][string]$Upn,
        [string]$ConversationId,
        [string]$Subject,
        [int]$MaxRetries = 12,
        [int]$DelaySec = 5
    )
    for ($i = 0; $i -lt $MaxRetries; $i++) {
        Start-Sleep -Seconds $DelaySec
        try {
            $msgs = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/users/$Upn/messages?`$top=25&`$orderby=receivedDateTime desc&`$select=id,conversationId,subject"
            foreach ($m in @($msgs.value)) {
                if ($ConversationId) {
                    if ($m.conversationId -eq $ConversationId) { return $m }
                } elseif ($Subject -and $m.subject -eq $Subject) {
                    return $m
                }
            }
        } catch {
            # Bounded, deliberate retry: mailbox propagation returns transient errors.
            # No state is changed here and the caller throws once the budget is spent.
        }
        if ($i -ge 2) { Write-Host "      (polling $($i+1)/$MaxRetries...)" -ForegroundColor DarkGray }
    }
    return $null
}

# Count the messages the admin mailbox already holds for a thread, keyed by the exact
# subject of the thread's first message. Duplicated threads are surfaced as an excess
# count so Get-SeedEmailThreadAction can refuse to continue.
function Get-SeedEmailThreadState {
    param(
        [Parameter(Mandatory)][string]$AdminUpn,
        [Parameter(Mandatory)][string]$FirstSubject
    )

    $escaped = $FirstSubject -replace "'", "''"
    $filter = [System.Uri]::EscapeDataString("subject eq '$escaped'")
    $found = Invoke-Graph -Method GET -Uri "https://graph.microsoft.com/v1.0/users/$AdminUpn/messages?`$filter=$filter&`$select=id,conversationId,subject&`$top=50"

    $firsts = @($found.value)
    if ($firsts.Count -eq 0) {
        return [pscustomobject]@{ ConversationIds = @(); MessageCount = 0 }
    }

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

Write-Host "`n===== Seeding Outlook Emails =====" -ForegroundColor Cyan
Write-Host "  Thread key mailbox: $adminUpn" -ForegroundColor Gray

$global:SeedEmailResults = @()

foreach ($thread in $emailData.emailThreads) {
    Write-Host "`n--- Thread: $($thread.threadName) ---" -ForegroundColor Yellow

    $ordered = @($thread.emails | Sort-Object { $_.order })
    if ($ordered.Count -eq 0) { throw "Email thread '$($thread.threadName)' declares no messages." }

    $firstSubject = $ordered[0].subject
    $expectedCount = $ordered.Count

    $state = Get-SeedEmailThreadState -AdminUpn $adminUpn -FirstSubject $firstSubject
    $action = Get-SeedEmailThreadAction -ExistingMessageCount $state.MessageCount `
                                        -ExpectedMessageCount $expectedCount `
                                        -ThreadKey $firstSubject

    if ($action -eq 'Skip') {
        Write-Host "  SKIP: thread already complete ($($state.MessageCount)/$expectedCount messages, conversationId $($state.ConversationIds -join ', '))" -ForegroundColor Yellow
        $global:SeedEmailResults += [pscustomobject]@{
            ThreadName     = $thread.threadName
            Subject        = $firstSubject
            Action         = 'Skip'
            ConversationId = ($state.ConversationIds -join ', ')
        }
        continue
    }

    Write-Host "  CREATE: seeding $expectedCount messages" -ForegroundColor White
    $conversationId = $null

    foreach ($email in $ordered) {
        $fromUpn = Get-Upn $email.fromRole
        $toRecipients = @($email.toRoles | ForEach-Object {
            @{ emailAddress = @{ address = (Get-Upn $_) } }
        })
        $ccRecipients = @($email.ccRoles | ForEach-Object {
            @{ emailAddress = @{ address = (Get-Upn $_) } }
        })

        if ($email.order -eq $ordered[0].order) {
            # -- First email: send new --
            Write-Host "  [1] Sending: [$($email.fromRole)] -> [$($email.toRoles -join ', ')] | $($email.subject)" -ForegroundColor White
            $mailBody = @{
                message = @{
                    subject      = $email.subject
                    body         = @{ contentType = "HTML"; content = $email.bodyHtml }
                    toRecipients = $toRecipients
                }
                saveToSentItems = $true
            }
            if ($ccRecipients.Count -gt 0) { $mailBody.message.ccRecipients = $ccRecipients }

            Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/users/$fromUpn/sendMail" -Body $mailBody

            $sent = Wait-SeedForMailboxMessage -Upn $adminUpn -Subject $email.subject -MaxRetries 12 -DelaySec 5
            if (-not $sent) {
                throw ("Could not locate the first message of thread '$firstSubject' in the $adminUpn mailbox after sending. " +
                       "Conversation tracking failed, so the remaining replies cannot be threaded. " +
                       "The thread is now partially seeded - remove it manually before re-running.")
            }

            $conversationId = $sent.conversationId
            if (-not $conversationId) {
                throw "The first message of thread '$firstSubject' was found but carries no conversationId; cannot thread the replies."
            }
            Write-Host "    -> ConversationId: $conversationId" -ForegroundColor Gray
        }
        else {
            # -- Reply: find message in replier's mailbox, then reply --
            Write-Host "  [$($email.order)] Replying: [$($email.fromRole)] | $($email.subject)" -ForegroundColor White

            $msgInMailbox = Wait-SeedForMailboxMessage -Upn $fromUpn -ConversationId $conversationId -MaxRetries 12 -DelaySec 5
            if (-not $msgInMailbox) {
                throw ("Could not find conversation '$conversationId' in the $fromUpn mailbox to reply to " +
                       "(thread '$firstSubject', message order $($email.order)). The thread is now partially seeded - " +
                       "remove it manually before re-running.")
            }

            Write-Host "    -> Found message to reply to: $($msgInMailbox.id)" -ForegroundColor Gray

            $replyBody = @{
                message = @{
                    toRecipients = $toRecipients
                }
                comment = $email.bodyHtml
            }
            if ($ccRecipients.Count -gt 0) { $replyBody.message.ccRecipients = $ccRecipients }

            Invoke-Graph -Method POST -Uri "https://graph.microsoft.com/v1.0/users/$fromUpn/messages/$($msgInMailbox.id)/reply" -Body $replyBody
            Write-Host "    -> Replied successfully" -ForegroundColor Green

            Start-Sleep -Seconds 5
        }
    }

    $global:SeedEmailResults += [pscustomobject]@{
        ThreadName     = $thread.threadName
        Subject        = $firstSubject
        Action         = 'Create'
        ConversationId = $conversationId
    }
    Write-Host "  Thread '$($thread.threadName)' completed." -ForegroundColor Green
}

Write-Host "`n===== Email Seeding Complete =====" -ForegroundColor Cyan
foreach ($r in $global:SeedEmailResults) {
    Write-Host ("  [{0}] {1} - conversationId: {2}" -f $r.Action, $r.Subject, $r.ConversationId) -ForegroundColor Green
}
