$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptDir
$frontendDir = Join-Path $projectRoot 'frontend'
$distDir = Join-Path $frontendDir 'dist'
$distIndex = Join-Path $distDir 'index.html'

if (-not (Test-Path (Join-Path $frontendDir 'package.json'))) {
    throw "Frontend package.json not found: $frontendDir"
}

Push-Location $frontendDir
try {
    Write-Host 'Building frontend production bundle...'
    & npm.cmd run build
    $buildExitCode = $LASTEXITCODE
}
finally {
    Pop-Location
}

if ($buildExitCode -ne 0) {
    throw "Frontend build failed with exit code $buildExitCode"
}

if (-not (Test-Path $distIndex)) {
    throw "Build finished, but dist index was not found: $distIndex"
}

$bundle = Get-Item $distIndex

Write-Host ''
Write-Host 'Production bundle is ready.'
Write-Host "Dist path : $distDir"
Write-Host "Index file: $($bundle.FullName)"
Write-Host ''
Write-Host 'Next step:'
Write-Host 'powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-dev.ps1'
Write-Host 'Or run only the backend if you want Flask to serve the built frontend.'
