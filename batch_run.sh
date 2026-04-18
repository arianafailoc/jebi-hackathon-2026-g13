#!/bin/bash
# Mining Productivity 2.0 - Batch Processing Script

set -e

echo "=================================="
echo "Batch Processing - Mining Productivity 2.0"
echo "=================================="
echo ""

# Verificar que tenemos archivos para procesar
if [ -z "$(find inputs -name "*.mp4" 2>/dev/null)" ]; then
    echo "❌ Error: No hay archivos .mp4 en ./inputs/"
    echo ""
    echo "Coloca tus videos en ./inputs/ con este formato:"
    echo "  2026-04-18_06-00_shovel_left.mp4"
    echo "  2026-04-18_12-00_shovel_left.mp4"
    echo "  ..."
    exit 1
fi

echo "Archivos encontrados en ./inputs/:"
ls -lh inputs/*.mp4

echo ""
echo "Ejecutando análisis por lotes..."
echo ""

cd solution/
python3 batch_analysis.py
cd ..

echo ""
echo "✓ Análisis completado"
echo ""
echo "Archivos generados:"
ls -lh outputs/productivity_*.csv 2>/dev/null || echo "  (CSV files)"

echo ""
echo "Abre estos archivos en Excel o Google Sheets:"
echo "  - outputs/productivity_daily.csv    → Productividad POR DÍA"
echo "  - outputs/productivity_monthly.csv  → Productividad POR MES"
echo "  - outputs/productivity_yearly.csv   → Productividad POR AÑO"
