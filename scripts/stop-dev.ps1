$ErrorActionPreference = 'Stop'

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

        Write-Warning "Skipped $($process.ProcessName) (PID $processId) on port $Port"
    }
}

Stop-DevPortProcesses -Port 5000
Stop-DevPortProcesses -Port 5173
