$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$secret = Join-Path $root '.runtime\test-agent\token.dpapi'
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $secret) -or -not (Test-Path $python)) {
    throw 'Agent is not installed. Run Setup Test Agent.ps1 first.'
}
$secure = (Get-Content -Raw $secret).Trim() | ConvertTo-SecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $env:JARVIS_TEST_AGENT_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    Push-Location $root
    try {
        & $python -m jarvis.test_agent.cli run
    } finally {
        Pop-Location
    }
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    Remove-Item Env:JARVIS_TEST_AGENT_TOKEN -ErrorAction SilentlyContinue
    $secure.Dispose()
}
