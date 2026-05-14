$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$backendDir = Join-Path $projectRoot 'backend'
$frontendDir = Join-Path $projectRoot 'frontend'

$backendOutLog = Join-Path $backendDir 'backend.runtime.out.log'
$backendErrLog = Join-Path $backendDir 'backend.runtime.err.log'
$frontendOutLog = Join-Path $frontendDir 'frontend.runtime.out.log'
$frontendErrLog = Join-Path $frontendDir 'frontend.runtime.err.log'

function Get-ListeningPids([int]$Port) {
    $lines = netstat -ano | Select-String ":$Port"
    $pids = @()

    foreach ($line in $lines) {
        $text = ($line.ToString() -replace '\s+', ' ').Trim()
        if ($text -match "LISTENING ([0-9]+)$") {
            $pids += [int]$Matches[1]
        }
    }

    $pids | Sort-Object -Unique
}

function Stop-DevPortProcesses([int]$Port) {
    $allowedNames = @('python', 'node', 'cmd', 'powershell', 'pwsh')

    foreach ($processId in Get-ListeningPids -Port $Port) {
        $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
        if (-not $process) {
            continue
        }

        if ($allowedNames -contains $process.ProcessName.ToLowerInvariant()) {
            Stop-Process -Id $processId -Force
            Write-Host "Stopped $($process.ProcessName) (PID $processId) on port $Port"
            continue
        }

        throw "Port $Port is occupied by $($process.ProcessName) (PID $processId). Stop it manually before running this script."
    }
}

Write-Host 'Cleaning stale dev servers...'
Stop-DevPortProcesses -Port 5000
Stop-DevPortProcesses -Port 5173

Write-Host 'Starting Flask backend...'
$backendProcess = Start-Process `
    -FilePath 'python' `
    -ArgumentList 'run.py' `
    -WorkingDirectory $backendDir `
    -RedirectStandardOutput $backendOutLog `
    -RedirectStandardError $backendErrLog `
    -PassThru

Write-Host 'Starting Vite frontend...'
$frontendProcess = Start-Process `
    -FilePath 'npm.cmd' `
    -ArgumentList 'run', 'dev', '--', '--host', '127.0.0.1' `
    -WorkingDirectory $frontendDir `
    -RedirectStandardOutput $frontendOutLog `
    -RedirectStandardError $frontendErrLog `
    -PassThru

Start-Sleep -Seconds 4

Write-Host ''
Write-Host "Backend PID : $($backendProcess.Id)"
Write-Host "Frontend PID: $($frontendProcess.Id)"
Write-Host 'Backend URL : http://127.0.0.1:5000/api/health'
Write-Host 'Frontend URL: http://127.0.0.1:5173'
Write-Host ''
Write-Host "Backend logs : $backendErrLog"
Write-Host "Frontend logs: $frontendErrLog"
