#!/bin/bash
# Jebi Hackathon 2026 - Entrypoint
#
# Este script lo va a ejecutar Jebi contra un dataset de testeo distinto
# al de desarrollo. Editen este archivo para que llame a su solucion.
#
# Inputs disponibles en ./inputs/:
#   - shovel_left.mp4
#   - shovel_right.mp4
#   - imu_data.csv
#
# Outputs deben escribirse en ./outputs/

set -e  # Salir al primer error

echo "Jebi Hackathon 2026 - Grupo 13"
echo "Mining Productivity 2.0 - Solution"
echo ""
echo "Inputs:"
ls -la inputs/
echo ""

# Ejecutar la solución
cd solution/
python main.py
cd ..

echo ""
echo "Outputs generados:"
ls -la outputs/
echo "Done."
