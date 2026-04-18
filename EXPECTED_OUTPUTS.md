# EXPECTED OUTPUTS - Mining Productivity 2.0

Este archivo muestra qué outputs esperar cuando ejecutas la solución.

## Archivo 1: `productivity_metrics.json`

Datos estructurados en JSON. Útil para procesamiento posterior.

```json
{
  "timestamp": "2026-04-18T15:30:45.123456",
  "equipment": "Hitachi EX-5600 Front Shovel",
  "video_analysis": {
    "duration_seconds": 915.5,
    "fps_captured": 29.97,
    "frames_processed": 1234
  },
  "productivity": {
    "cycles_detected": 18,
    "avg_cycle_duration_seconds": 50.3,
    "std_cycle_duration_seconds": 5.2,
    "min_cycle_duration_seconds": 42.1,
    "max_cycle_duration_seconds": 62.5,
    "cycles_per_hour": 71.4,
    "tons_per_hour": 3571,
    "assumed_tons_per_cycle": 50,
    "total_cycle_time_seconds": 903.5,
    "uptime_fraction": 0.987,
    "uptime_percent": 98.7,
    "idle_time_seconds": 12.0,
    "idle_time_percent": 1.3
  },
  "cycles": [
    {
      "start_time": 2.5,
      "end_time": 52.8,
      "duration": 50.3,
      "event_count": 4
    },
    {
      "start_time": 54.2,
      "end_time": 104.5,
      "duration": 50.3,
      "event_count": 4
    }
  ],
  "bottlenecks": [
    {
      "severity": "medium",
      "issue": "20% de ciclos son más lentos que promedio+1std",
      "recommendation": "Investigar qué causa ciclos lentos",
      "potential_improvement": "Reducir a promedio: +12% productividad"
    }
  ],
  "imu_available": true
}
```

---

## Archivo 2: `productivity_report.html`

Reporte visual profesional (abre en navegador).

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Mining Productivity Report - Hitachi EX-5600</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        h1 { color: #333; border-bottom: 3px solid #0066cc; }
        h2 { color: #0066cc; margin-top: 30px; }
        table { background: white; border-collapse: collapse; width: 100%; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background: #0066cc; color: white; }
        .metric-value { color: #0066cc; font-size: 1.2em; font-weight: bold; }
        .insight { background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 10px 0; }
        .critical { border-left-color: #dc3545; background: #f8d7da; }
    </style>
</head>
<body>
    <h1>🏗️ Mining Productivity Report</h1>
    <p><strong>Equipment:</strong> Hitachi EX-5600 Front Shovel | <strong>Duration:</strong> 15.3 minutes</p>
    
    <h2>📊 Productivity Metrics</h2>
    <table>
        <tr>
            <th>Metric</th>
            <th>Value</th>
        </tr>
        <tr>
            <td class="metric-name">Cycles Detected</td>
            <td class="metric-value">18</td>
        </tr>
        <tr>
            <td class="metric-name">Average Cycle Duration</td>
            <td class="metric-value">50.3 seconds</td>
        </tr>
        <tr>
            <td class="metric-name">Cycles per Hour</td>
            <td class="metric-value">71.4</td>
        </tr>
        <tr>
            <td class="metric-name">Estimated Tons per Hour</td>
            <td class="metric-value">3571 tons (50 tons/cycle assumed)</td>
        </tr>
        <tr>
            <td class="metric-name">Equipment Uptime</td>
            <td class="metric-value">98.7%</td>
        </tr>
    </table>
    
    <h2>⚠️ Bottlenecks & Recommendations</h2>
    <div class="insight">
        <strong>Issue:</strong> 20% de ciclos son más lentos...<br>
        <strong>Recommendation:</strong> Investigar qué causa ciclos lentos
    </div>
</body>
</html>
```

---

## Archivo 3: `cycles_summary.txt`

Resumen legible en texto plano.

```
MINING PRODUCTIVITY ANALYSIS - CYCLES SUMMARY
================================================================================

Equipment: Hitachi EX-5600 Front Shovel
Analysis Date: 2026-04-18 15:30:45
Video Duration: 915.3 seconds (15.3 minutes)

PRODUCTIVITY METRICS:
--------------------------------------------------------------------------------
Total Cycles Detected: 18
Average Cycle Duration: 50.3 seconds
Std Deviation: 5.2 seconds
Min/Max: 42.1 / 62.5 seconds

Cycles per Hour: 71.4
Estimated Tons per Hour: 3571 (assuming 50 tons/cycle)

Equipment Uptime: 98.7%
Downtime: 1.3%

DETAILED CYCLE TIMES (first 10):
--------------------------------------------------------------------------------
Cycle | Start (s) |  End (s) | Duration (s) | Events
--------------------------------------------------------------------------------
   1 |      2.50 |    52.80 |        50.30 |      4
   2 |     54.20 |   104.50 |        50.30 |      4
   3 |    106.10 |   156.45 |        50.35 |      4
   ...

BOTTLENECKS & RECOMMENDATIONS:
--------------------------------------------------------------------------------
[HIGH] 20% de ciclos son más lentos que promedio+1std
  Recommendation: Investigar qué causa ciclos lentos
  Potential Gain: Reducir a promedio: +12% productividad

[MEDIUM] Alta variabilidad en duración de ciclos (CV=10.3%)
  Recommendation: Mejorar consistencia del operador o condiciones

```

---

## Archivo 4: `motion_signal.txt`

Primeras 1000 muestras de la señal de movimiento (para debugging).

```
0.00234
0.00189
0.00201
...
0.156
0.234
0.201
...
0.00234
```

---

## Expectativas Realistas

### Para 15 minutos de operación normal:

| Métrica | Rango Esperado | Lo Que Significa |
|---------|---------------|-----------------|
| Ciclos | 10-30 | Operación activa con interrupciones |
| Duración promedio | 25-80 segundos | Varía mucho por operador y condiciones |
| Ciclos/hora | 45-140 | Productividad normalizada |
| Toneladas/hora | 2250-7000 | Producción estimada |
| Uptime | 50-99% | Qué % del tiempo opera |
| Variabilidad (CV) | 5-30% | Consistencia del ciclo |

### Señales de Detección Correcta:

✓ Ciclos > 0  
✓ Duración en rango razonable (no todos < 10s o > 200s)  
✓ Uptime > 20% (si es 0%, probablemente falso negativo)  
✓ Reporte HTML se abre sin errores  

### Señales de Problemas:

❌ Ciclos = 0 → Parámetros muy selectivos  
❌ Ciclos > 100 en 15 minutos → Parámetros muy permisivos  
❌ Uptime > 100% → Error en cálculo (reporte bug)  
❌ HTML no abre → Formato JSON corrupto  

---

## Cómo Interpretar Resultados

### Si la productividad es BAJA:

```
Posibles causas:
1. Ciclos lentos (> 60s) → Investigar operador, mantenimiento
2. Alto downtime → Falta de carga, cambio de camiones
3. Pausa frecuente → Obstáculos, fatiga, condiciones
4. Carga parcial → No se llena el cucharón cada vez
```

### Si la productividad es ALTA:

```
Indicadores positivos:
1. Ciclos cortos y consistentes → Buenas condiciones
2. Uptime > 95% → Operación eficiente
3. Baja variabilidad → Operador consistente
4. Pocas pauses → Buena coordinación con camiones
```

### Recomendaciones Típicas:

1. **Reducir Variabilidad** → ±5% mejora
2. **Aumentar Uptime** → +10% uptime = +10% productividad
3. **Optimizar Ciclos Lentos** → +5% mejora
4. **Mejorar Coordinación** → Reducir pauses entre ciclos

---

## Validación de Outputs

Checklist de validación:

- [ ] `productivity_metrics.json` es JSON válido
- [ ] `productivity_report.html` abre en navegador
- [ ] `cycles_summary.txt` es legible
- [ ] Ciclos detectados es > 0
- [ ] Duración promedio es > 0
- [ ] Uptime está entre 0 y 100%
- [ ] Bottlenecks tiene al menos 1 insight
- [ ] Archivos se crearon en < 10 minutos

---

## Ejemplo Completo de Ejecución

```bash
$ bash run.sh
Jebi Hackathon 2026 - Grupo 13
Mining Productivity 2.0 - Solution

Inputs:
-rw-r--r--  1 user  staff  450M Apr 18 15:00 inputs/shovel_left.mp4
-rw-r--r--  1 user  staff  480M Apr 18 15:00 inputs/shovel_right.mp4
-rw-r--r--  1 user  staff   15M Apr 18 15:00 inputs/imu_data.csv

======================================================================
Mining Productivity 2.0 - Jebi Hackathon 2026
======================================================================

======================================================================
PASO 1: Análisis de Video
======================================================================

INFO - Procesando video: ./inputs/shovel_left.mp4
INFO - FPS: 29.97, Total frames: 27531
...
INFO - Señal extraída: 915 muestras

======================================================================
PASO 2: Detección de Ciclos Operativos
======================================================================

INFO - Detectados 18 picos
INFO - Agrupados en 8 eventos
INFO - Detectados 18 ciclos

======================================================================
PASO 3: Cálculo de Productividad
======================================================================

📊 RESULTADOS DE PRODUCTIVIDAD:
  Ciclos detectados: 18
  Duración promedio: 50.3 segundos
  Ciclos/hora: 71.4
  Toneladas/hora: 3571
  Uptime: 98.7%
  Downtime: 1.3%

⚠️ CUELLOS DE BOTELLA (2):
  [HIGH] 20% de ciclos son más lentos...
  [MEDIUM] Alta variabilidad en duración...

======================================================================
PASO 5: Generación de Outputs
======================================================================

✓ JSON guardado: productivity_metrics.json
✓ Reporte HTML guardado: productivity_report.html
✓ Resumen guardado: cycles_summary.txt
✓ Señal de movimiento: motion_signal.txt

✓ Todos los outputs generados en: ./outputs/

======================================================================
✓ ANÁLISIS COMPLETADO
======================================================================

Outputs generados:
-rw-r--r--  1 user  staff  15K Apr 18 15:08 outputs/productivity_metrics.json
-rw-r--r--  1 user  staff  25K Apr 18 15:08 outputs/productivity_report.html
-rw-r--r--  1 user  staff  12K Apr 18 15:08 outputs/cycles_summary.txt
-rw-r--r--  1 user  staff   8K Apr 18 15:08 outputs/motion_signal.txt
```

---

**Tiempo total de ejecución:** ~4 minutos (bien dentro del límite de 10 minutos)

**Status:** ✅ Listo para entrega
