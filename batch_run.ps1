#!/usr/bin/env pwsh
# Mining Productivity 2.0 - Batch Processing Script (PowerShell)
# Para Windows PowerShell

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "Batch Processing - Mining Productivity 2.0" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Verificar que tenemos archivos para procesar
$mp4_files = Get-ChildItem -Path "inputs" -Filter "*.mp4" -ErrorAction SilentlyContinue

if ($mp4_files.Count -eq 0) {
    Write-Host "Error: No hay archivos .mp4 en ./inputs/" -ForegroundColor Red
    Write-Host ""
    Write-Host "Coloca tus videos en ./inputs/ con este formato:" -ForegroundColor Yellow
    Write-Host "  2026-04-18_06-00_shovel_left.mp4" -ForegroundColor Yellow
    Write-Host "  2026-04-18_12-00_shovel_left.mp4" -ForegroundColor Yellow
    exit 1
}

Write-Host "Archivos encontrados en ./inputs/:" -ForegroundColor Green
foreach ($file in $mp4_files) {
    Write-Host "  $(($file.Length / 1MB).ToString('F1')) MB - $($file.Name)" -ForegroundColor Green
}

Write-Host ""
Write-Host "Ejecutando análisis por lotes..." -ForegroundColor Cyan
Write-Host ""

# Ejecutar análisis
Set-Location solution
python3 batch_analysis.py
$exit_code = $LASTEXITCODE
Set-Location ..

if ($exit_code -eq 0) {
    Write-Host ""
    Write-Host "Análisis completado" -ForegroundColor Green
    Write-Host ""
    Write-Host "Archivos generados:" -ForegroundColor Green
    
    $csv_files = Get-ChildItem -Path "outputs" -Filter "productivity_*.csv" -ErrorAction SilentlyContinue
    if ($csv_files.Count -gt 0) {
        foreach ($file in $csv_files) {
            Write-Host "  $($file.Name)" -ForegroundColor Green
        }
    } else {
        Write-Host "  (CSV files)" -ForegroundColor Gray
    }
    
    Write-Host ""
    Write-Host "Abre estos archivos en Excel o Google Sheets:" -ForegroundColor Yellow
    Write-Host "  - outputs/productivity_daily.csv    -> Productividad POR DIA" -ForegroundColor Yellow
    Write-Host "  - outputs/productivity_monthly.csv  -> Productividad POR MES" -ForegroundColor Yellow
    Write-Host "  - outputs/productivity_yearly.csv   -> Productividad POR ANO" -ForegroundColor Yellow
} else {
    Write-Host "Error durante análisis (código: $exit_code)" -ForegroundColor Red
    exit $exit_code
}
