$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:OLLAMA_HOST = '127.0.0.1:11435'
$env:OLLAMA_MODELS = Join-Path $PSScriptRoot '.runtime\models'
$env:OLLAMA_NO_CLOUD = '1'
try {
    $null = Invoke-RestMethod -Uri 'http://127.0.0.1:11435/api/tags' -TimeoutSec 2
} catch {
    $ollamaCommand = (Get-Command ollama -ErrorAction Stop).Source
    Start-Process -FilePath $ollamaCommand -ArgumentList 'serve' -WindowStyle Hidden -RedirectStandardOutput '.runtime\ollama-stdout.log' -RedirectStandardError '.runtime\ollama-stderr.log'
    Start-Sleep -Seconds 2
}
Write-Host 'Open http://127.0.0.1:8765. Ctrl+C stops the dashboard.'
& '.\.venv\Scripts\python.exe' -m jarvis.dashboard
