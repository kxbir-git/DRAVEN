$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

$StorePath = Join-Path $Root "elvntee_clone"
$AdminBackendPath = Join-Path $Root "admin-dashboard\backend"
$AdminFrontendPath = Join-Path $Root "admin-dashboard\frontend"

Write-Host "Starting DRAVEN Storefront + Admin Dashboard inside this terminal..." -ForegroundColor Cyan

$jobs = @()

$jobs += Start-Job -Name "Storefront" -ScriptBlock {
    param($dir)
    Set-Location $dir
    & ".\.venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8001 --noreload 2>&1
} -ArgumentList $StorePath

$jobs += Start-Job -Name "AdminAPI" -ScriptBlock {
    param($dir)
    Set-Location $dir
    & ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 2>&1
} -ArgumentList $AdminBackendPath

$jobs += Start-Job -Name "AdminUI" -ScriptBlock {
    param($dir)
    Set-Location $dir
    & npm.cmd run dev -- --port 5173 2>&1
} -ArgumentList $AdminFrontendPath

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "==========================================" -ForegroundColor DarkCyan
Write-Host " DRAVEN Storefront:      http://127.0.0.1:8001" -ForegroundColor Green
Write-Host " DRAVEN Django Admin:    http://127.0.0.1:8001/admin/" -ForegroundColor Green
Write-Host " DRAVEN Admin Dashboard: http://localhost:5173" -ForegroundColor Magenta
Write-Host " Admin API Swagger Docs: http://127.0.0.1:8000/docs" -ForegroundColor Yellow
Write-Host " Press Ctrl+C to stop all servers." -ForegroundColor Gray
Write-Host "==========================================" -ForegroundColor DarkCyan
Write-Host ""

try {
    while ($true) {
        foreach ($job in $jobs) {
            $out = Receive-Job -Job $job
            if ($out) {
                foreach ($line in $out) {
                    Write-Host "[$($job.Name)] $line"
                }
            }
        }
        Start-Sleep -Milliseconds 400
    }
}
finally {
    Write-Host "`nStopping all DRAVEN servers..." -ForegroundColor Yellow
    $jobs | Stop-Job -PassThru | Remove-Job -Force
}
