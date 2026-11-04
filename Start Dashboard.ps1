$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

# JARVIS uses a dedicated local-only Ollama service. Never assume the default
# 11434 instance contains the pinned model or has permission to serve it.
$env:OLLAMA_HOST = '127.0.0.1:11435'
$env:OLLAMA_MODELS = Join-Path $PSScriptRoot '.runtime\models'
$env:OLLAMA_NO_CLOUD = '1'
$runtime = Join-Path $PSScriptRoot '.runtime'
New-Item -ItemType Directory -Force -Path $runtime | Out-Null
New-Item -ItemType Directory -Force -Path $env:OLLAMA_MODELS | Out-Null

$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw 'JARVIS Python environment missing. Run Setup Jarvis.cmd first.'
}

function Test-JarvisOllama {
    try {
        $reply = Invoke-RestMethod -Uri 'http://127.0.0.1:11435/api/tags' -TimeoutSec 3
        return ($null -ne $reply.models)
    } catch {
        return $false
    }
}

if (-not (Test-JarvisOllama)) {
    $ollama = Get-Command ollama -ErrorAction SilentlyContinue
    if ($null -ne $ollama) {
        Write-Host 'Starting the dedicated JARVIS Ollama service on 127.0.0.1:11435.'
        $arguments = @{
            FilePath = $ollama.Source
            ArgumentList = 'serve'
            WindowStyle = 'Hidden'
            RedirectStandardOutput = (Join-Path $runtime 'ollama-stdout.log')
            RedirectStandardError = (Join-Path $runtime 'ollama-stderr.log')
        }
        Start-Process @arguments
        $ready = $false
        for ($attempt = 0; $attempt -lt 30; $attempt++) {
            if (Test-JarvisOllama) { $ready = $true; break }
            Start-Sleep -Milliseconds 500
        }
        if (-not $ready) {
            Write-Warning 'Dedicated Ollama did not become ready; check .runtime\ollama-stderr.log.'
        }
    } else {
        Write-Warning 'Ollama is not available on PATH; install Ollama or fix the PATH to enable local chat.'
    }
}

# Read-only diagnosis. Do not pull, replace, re-pin, or generate by default.
Write-Host 'Dedicated local model health (read-only):'
& $python tools/diagnose_local_chat.py
if ($LASTEXITCODE -ne 0) {
    Write-Warning 'Local model is not yet ready. See the diagnostic above. The dashboard can still open.'
}
Write-Host 'Open http://127.0.0.1:8765/#chat. Ctrl+C stops the dashboard.'
& $python -m jarvis.dashboard
