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

if (-not (Test-Path $configPath)) {
    Write-Host 'JARVIS Test Agent setup — fixed private repository: laacollins00-tech/JARVIS'
    $target = Read-Host 'Agent target ID (press Enter for windows-primary)'
    if (-not $target) { $target = 'windows-primary' }
    if ($target -cnotmatch '^[a-z][a-z0-9-]{2,47}$') {
        throw 'Invalid target ID: use 3–48 lowercase letters, numbers and hyphens.'
    }
    $extra = Read-Host 'Additional trusted GitHub request author, if known (otherwise Enter)'
    $authors = @('laacollins00-tech')
    if ($extra) {
        if ($extra -notmatch '^[a-zA-Z0-9-]{1,39}(\[bot\])? {
            throw 'Invalid GitHub account name.'
        }
        $authors += $extra.ToLowerInvariant()
    }
    $config = @{repo='laacollins00-tech/JARVIS'; target=$target; authors=$authors; poll_seconds=30}
    $config | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $configPath
    Write-Host "Agent target ID: $target"
} else {
    Write-Host 'Existing local agent configuration preserved.'
    $existing = Get-Content -Raw $configPath | ConvertFrom-Json
    $extra = Read-Host 'Add an explicitly trusted GitHub request author (or Enter to keep)'
    if ($extra) {
        if ($extra -notmatch '^[a-zA-Z0-9-]{1,39}(\[bot\])?
    Write-Host 'Create a fine-grained GitHub PAT, scoped only to this private repository.'
    Write-Host 'Required permission: Issues = Read and write; Metadata = Read (automatic).'
    Write-Host 'Do not grant Contents write or repository administration.'
    $token = Read-Host 'Paste PAT (input hidden, encrypted for your Windows user)' -AsSecureString
    if ($token.Length -lt 16) { throw 'Token was not provided.' }
    $token | ConvertFrom-SecureString | Set-Content -Encoding ASCII $secretPath
    $token.Dispose()
    Write-Host 'Encrypted local token stored under ignored .runtime/test-agent.'
} else {
    Write-Host 'Existing Windows DPAPI-encrypted token preserved.'
}
if ($InstallStartup) {
    $principalName = "$env:USERDOMAIN\$env:USERNAME"
    $script = Join-Path $root 'Start Test Agent.ps1'
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -ExecutionPolicy Bypass -File "{0}"' -f $script)
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $principalName
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Seconds 0)
    $principal = New-ScheduledTaskPrincipal -UserId $principalName -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName 'JARVIS Local Test Agent' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    Write-Host 'Scheduled task installed. It runs in your Windows user session at sign-in.'
}
Write-Host 'Setup completed. To run now, double-click Start Test Agent.cmd.'
) {
            throw 'Invalid GitHub account name.'
        }
        $authors += $extra.ToLowerInvariant()
    }
    $config = @{repo='laacollins00-tech/JARVIS'; target=$target; authors=$authors; poll_seconds=30}
    $config | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $configPath
    Write-Host "Agent target ID: $target"
} else {
    Write-Host 'Existing local agent configuration preserved.'
}
if (-not (Test-Path $secretPath)) {
    Write-Host 'Create a fine-grained GitHub PAT, scoped only to this private repository.'
    Write-Host 'Required permission: Issues = Read and write; Metadata = Read (automatic).'
    Write-Host 'Do not grant Contents write or repository administration.'
    $token = Read-Host 'Paste PAT (input hidden, encrypted for your Windows user)' -AsSecureString
    if ($token.Length -lt 16) { throw 'Token was not provided.' }
    $token | ConvertFrom-SecureString | Set-Content -Encoding ASCII $secretPath
    $token.Dispose()
    Write-Host 'Encrypted local token stored under ignored .runtime/test-agent.'
} else {
    Write-Host 'Existing Windows DPAPI-encrypted token preserved.'
}
if ($InstallStartup) {
    $principalName = "$env:USERDOMAIN\$env:USERNAME"
    $script = Join-Path $root 'Start Test Agent.ps1'
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -ExecutionPolicy Bypass -File "{0}"' -f $script)
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $principalName
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Seconds 0)
    $principal = New-ScheduledTaskPrincipal -UserId $principalName -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName 'JARVIS Local Test Agent' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    Write-Host 'Scheduled task installed. It runs in your Windows user session at sign-in.'
}
Write-Host 'Setup completed. To run now, double-click Start Test Agent.cmd.'
) {
            throw 'Invalid GitHub request author login.'
        }
        $authors = @($existing.authors) + @($extra.ToLowerInvariant()) |
            Select-Object -Unique
        if ($authors.Count -gt 4) { throw 'At most four authorized authors are supported.' }
        $existing.authors = @($authors)
        $existing | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $configPath
        Write-Host 'Authorized author list updated locally.'
    }
}
if (-not (Test-Path $secretPath)) {
    Write-Host 'Create a fine-grained GitHub PAT, scoped only to this private repository.'
    Write-Host 'Required permission: Issues = Read and write; Metadata = Read (automatic).'
    Write-Host 'Do not grant Contents write or repository administration.'
    $token = Read-Host 'Paste PAT (input hidden, encrypted for your Windows user)' -AsSecureString
    if ($token.Length -lt 16) { throw 'Token was not provided.' }
    $token | ConvertFrom-SecureString | Set-Content -Encoding ASCII $secretPath
    $token.Dispose()
    Write-Host 'Encrypted local token stored under ignored .runtime/test-agent.'
} else {
    Write-Host 'Existing Windows DPAPI-encrypted token preserved.'
}
if ($InstallStartup) {
    $principalName = "$env:USERDOMAIN\$env:USERNAME"
    $script = Join-Path $root 'Start Test Agent.ps1'
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -ExecutionPolicy Bypass -File "{0}"' -f $script)
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $principalName
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Seconds 0)
    $principal = New-ScheduledTaskPrincipal -UserId $principalName -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName 'JARVIS Local Test Agent' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    Write-Host 'Scheduled task installed. It runs in your Windows user session at sign-in.'
}
Write-Host 'Setup completed. To run now, double-click Start Test Agent.cmd.'
) {
            throw 'Invalid GitHub account name.'
        }
        $authors += $extra.ToLowerInvariant()
    }
    $config = @{repo='laacollins00-tech/JARVIS'; target=$target; authors=$authors; poll_seconds=30}
    $config | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $configPath
    Write-Host "Agent target ID: $target"
} else {
    Write-Host 'Existing local agent configuration preserved.'
}
if (-not (Test-Path $secretPath)) {
    Write-Host 'Create a fine-grained GitHub PAT, scoped only to this private repository.'
    Write-Host 'Required permission: Issues = Read and write; Metadata = Read (automatic).'
    Write-Host 'Do not grant Contents write or repository administration.'
    $token = Read-Host 'Paste PAT (input hidden, encrypted for your Windows user)' -AsSecureString
    if ($token.Length -lt 16) { throw 'Token was not provided.' }
    $token | ConvertFrom-SecureString | Set-Content -Encoding ASCII $secretPath
    $token.Dispose()
    Write-Host 'Encrypted local token stored under ignored .runtime/test-agent.'
} else {
    Write-Host 'Existing Windows DPAPI-encrypted token preserved.'
}
if ($InstallStartup) {
    $principalName = "$env:USERDOMAIN\$env:USERNAME"
    $script = Join-Path $root 'Start Test Agent.ps1'
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument ('-NoProfile -ExecutionPolicy Bypass -File "{0}"' -f $script)
    $trigger = New-ScheduledTaskTrigger -AtLogOn -User $principalName
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Seconds 0)
    $principal = New-ScheduledTaskPrincipal -UserId $principalName -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName 'JARVIS Local Test Agent' -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force | Out-Null
    Write-Host 'Scheduled task installed. It runs in your Windows user session at sign-in.'
}
Write-Host 'Setup completed. To run now, double-click Start Test Agent.cmd.'
