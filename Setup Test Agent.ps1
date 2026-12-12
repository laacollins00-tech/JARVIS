param([switch]$InstallStartup)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    throw 'JARVIS Python environment is missing. Run Setup Jarvis.cmd first.'
}
$state = Join-Path $root '.runtime\test-agent'
New-Item -ItemType Directory -Force -Path $state | Out-Null
$configPath = Join-Path $state 'config.json'
$secretPath = Join-Path $state 'token.dpapi'

function Read-TrustedAuthor {
    param([string]$prompt)
    $answer = Read-Host $prompt
    if (-not $answer) { return '' }
    if ($answer -notmatch '^[a-zA-Z0-9-]{1,39}(\[bot\])?$') {
        throw 'Invalid trusted GitHub author login.'
    }
    return $answer.ToLowerInvariant()
}

if (-not (Test-Path $configPath)) {
    Write-Host 'JARVIS Test Agent — configured repo: laacollins00-tech/JARVIS'
    $target = Read-Host 'Agent target ID (Enter for windows-primary)'
    if (-not $target) { $target = 'windows-primary' }
    if ($target -cnotmatch '^[a-z][a-z0-9-]{2,47}$') {
        throw 'Invalid target ID: use 3–48 lowercase letters, numbers and hyphens.'
    }
    $authors = @('laacollins00-tech')
    $extra = Read-TrustedAuthor 'Additional trusted GitHub request author (Enter for none)'
    if ($extra) { $authors += $extra }
    $config = @{
        repo = 'laacollins00-tech/JARVIS'
        target = $target
        authors = @($authors | Select-Object -Unique)
        poll_seconds = 30
    }
    $config | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $configPath
    Write-Host "Agent target ID: $target"
} else {
    Write-Host 'Existing local agent settings preserved.'
    $existing = Get-Content -Raw $configPath | ConvertFrom-Json
    $extra = Read-TrustedAuthor 'Add an explicitly trusted request author (Enter to keep)'
    if ($extra) {
        $authors = @(@($existing.authors) + @($extra) | Select-Object -Unique)
        if ($authors.Count -gt 4) { throw 'At most four authorized authors.' }
        $existing.authors = $authors
        $existing | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $configPath
        Write-Host 'Updated trusted author list.'
    }
}

if (-not (Test-Path $secretPath)) {
    Write-Host 'Create a fine-grained GitHub PAT for this repository. Public reporting defaults to disabled.'
    Write-Host 'Grant Issues: Read and write. Do not grant Contents write or admin.'
    $token = Read-Host 'Enter PAT (hidden; encrypted for your Windows user)' -AsSecureString
    if ($token.Length -lt 16) { throw 'Token was not provided.' }
    $token | ConvertFrom-SecureString | Set-Content -Encoding ASCII $secretPath
    $token.Dispose()
    Write-Host 'DPAPI-encrypted local credential saved under ignored .runtime.'
} else {
    Write-Host 'Existing encrypted credential preserved.'
}
if ($InstallStartup) {
    $principalName = "$env:USERDOMAIN\$env:USERNAME"
    $script = Join-Path $root 'Start Test Agent.ps1'
    $arguments = '-NoProfile -ExecutionPolicy Bypass -File "{0}"' -f $script
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $arguments
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $principalName
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Seconds 0)
    $principal = New-ScheduledTaskPrincipal -UserId $principalName -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName 'JARVIS Local Test Agent' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    Write-Host 'Scheduled startup installed under your existing Windows user.'
}
Write-Host 'Setup complete. Run Start Test Agent.cmd to start now.'
