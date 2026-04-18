# BATCH PROCESSING - Procesar Múltiples Videos

Guía de cómo procesar múltiples videos de minería y obtener reportes consolidados por **día, mes y año**.

---

## 📋 Estructura de Carpetas

Coloca tus archivos de video así:

```
jebi-hackathon-2026-g13-main/
├── inputs/
│   ├── 2026-04-18_06-00_shovel_left.mp4    ← Video del 18 de abril, 6:00 AM
│   ├── 2026-04-18_12-00_shovel_left.mp4    ← Video del 18 de abril, 12:00 PM
│   ├── 2026-04-18_18-00_shovel_left.mp4    ← Video del 18 de abril, 6:00 PM
│   ├── 2026-04-19_06-00_shovel_left.mp4    ← Video del 19 de abril, 6:00 AM
│   └── ...
├── outputs/
└── solution/
```

### Formatos de Nombre de Archivo Soportados

El sistema reconoce automáticamente la fecha y hora del video:

```
✓ 2026-04-18_06-00_shovel_left.mp4       ← Mejor (año-mes-día_hora-minuto)
✓ 2026-04-18T06-00_shovel_left.mp4       ← También válido (con T)
✓ shovel_left_2026-04-18_06-00.mp4       ← También válido (al final)
✓ 20260418_0600_camera.mp4               ← Formato compacto
✗ shovel_video.mp4                       ← No reconoce fecha (usará fecha actual)
```

**Recomendación:** Usa el formato `YYYY-MM-DD_HH-MM_camera.mp4`

---

## 🚀 Cómo Ejecutar

### Opción 1: Procesamiento Completo (Recomendado)

```bash
# Procesa todos los videos + genera reportes por día/mes/año
python solution/batch_analysis.py

# ↓ Genera automáticamente:
# outputs/batch_results.json          ← Resultado de cada video
# outputs/productivity_daily.csv      ← Totales por DÍA
# outputs/productivity_monthly.csv    ← Totales por MES
# outputs/productivity_yearly.csv     ← Totales por AÑO
```

### Opción 2: Solo Procesar Videos

```bash
python solution/batch_processor.py
# Solo genera batch_results.json
```

### Opción 3: Solo Agregar Resultados Existentes

```bash
python solution/batch_analysis.py --aggregate-only
# Si ya tienes batch_results.json y quieres regenerar reportes
```

---

## 📊 Archivos Generados

### 1. `batch_results.json`

Detalle de cada video procesado:

```json
[
  {
    "filename": "2026-04-18_06-00_shovel_left.mp4",
    "timestamp": "2026-04-18T06:00:00",
    "cycles_detected": 18,
    "cycles_per_hour": 71.4,
    "tons_per_hour": 3571,
    "uptime_percent": 98.7,
    "avg_cycle_duration": 50.3,
    "status": "success"
  },
  ...
]
```

---

### 2. `productivity_daily.csv`

Agregado por **día**:

```csv
Fecha,Ciclos_Total,Ciclos_Promedio_Hora,Toneladas_Promedio_Hora,Uptime_%,Downtime_%,Duracion_Ciclo_Promedio,Videos_Analizados
2026-04-18,54,71.4,3571,98.7,1.3,50.3,3
2026-04-19,61,72.1,3605,97.9,2.1,49.8,3
2026-04-20,52,70.2,3510,96.5,3.5,51.2,2
```

**Cómo leer:**
- **Fecha**: 18 de abril de 2026
- **Ciclos_Total**: 54 ciclos en todo el día
- **Ciclos_Promedio_Hora**: 71.4 ciclos por hora (productividad)
- **Toneladas_Promedio_Hora**: 3571 toneladas por hora
- **Uptime_%**: 98.7% del tiempo operando
- **Videos_Analizados**: Se procesaron 3 videos (probablemente 3 turnos)

---

### 3. `productivity_monthly.csv`

Agregado por **mes**:

```csv
Periodo,Ciclos_Total,Ciclos_Promedio_Hora,Toneladas_Promedio_Hora,Uptime_%,Videos_Analizados
2026-04,1500,71.2,3560,97.8,40
```

**Interpretación:**
- En abril 2026: 1500 ciclos totales
- Productividad: 71.2 ciclos/hora
- Uptime: 97.8%
- Analizados 40 videos (aprox. 10-15 días de operación)

---

### 4. `productivity_yearly.csv`

Agregado por **año**:

```csv
Año,Ciclos_Total,Ciclos_Promedio_Hora,Toneladas_Promedio_Hora,Uptime_%,Videos_Analizados
2026,18000,71.5,3575,97.6,480
```

---

## 💡 Casos de Uso

### Caso 1: Monitoreo Diario

Cada día, procesa los 3 videos de turno:

```bash
# Coloca 3 videos de hoy en ./inputs/
# 2026-04-18_06-00_shovel_left.mp4
# 2026-04-18_14-00_shovel_left.mp4
# 2026-04-18_22-00_shovel_left.mp4

python solution/batch_analysis.py
# → outputs/productivity_daily.csv tiene productividad del día
```

---

### Caso 2: Análisis Mensual

Después de 30 días, coloca todos los videos mensuales:

```bash
# Coloca 90 videos (3 por día × 30 días) en ./inputs/

python solution/batch_analysis.py
# → outputs/productivity_monthly.csv

# Abre en Excel y crea gráficos:
# - Línea: Productividad vs Fecha
# - Barras: Ciclos por día
# - Tendencia: ¿Mejora o empeora?
```

---

### Caso 3: Comparativa Multi-Año

```bash
# Coloca videos de 2024, 2025, 2026

python solution/batch_analysis.py
# → outputs/productivity_yearly.csv

# Compara:
# - 2024: 65 ciclos/hora
# - 2025: 69 ciclos/hora
# - 2026: 72 ciclos/hora  ← Mejorando!
```

---

## 📈 Cómo Visualizar Datos en Excel

### Paso 1: Abre el CSV

```
Abre: outputs/productivity_daily.csv
En: Excel o Google Sheets
```

### Paso 2: Crea Gráficos

**Gráfico 1: Productividad por Día**
```
- Eje X: Fecha
- Eje Y: Ciclos_Promedio_Hora
- Tipo: Línea con marcadores
```

**Gráfico 2: Uptime por Día**
```
- Eje X: Fecha
- Eje Y: Uptime_%
- Tipo: Línea (tendencia)
```

**Gráfico 3: Ciclos Totales**
```
- Eje X: Fecha
- Eje Y: Ciclos_Total
- Tipo: Barras
```

### Paso 3: Análisis

```
Pregunta: ¿Hay tendencia?
- Si suben líneas → Productividad mejora
- Si bajan líneas → Productividad empeora
- Si hay picos → Días especiales (cambio, mantenimiento)

Pregunta: ¿Hay variabilidad?
- Gran diferencia día a día → Inconsistencia
- Valores similares → Operación estable
```

---

## 🔧 Solución de Problemas

### Problema: "No reconoce la fecha del video"

**Síntoma:** El archivo aparece en batch_results.json con timestamp actual.

**Solución:** Renombra el archivo con fecha:

```bash
# Antes: shovel_video.mp4
# Después: 2026-04-18_06-00_shovel_left.mp4

# El sistema extraerá automáticamente 2026-04-18 06:00
```

---

### Problema: Hay errores en algunos videos

**Síntoma:** `status: "error"` en batch_results.json

```json
{
  "filename": "video_corrupto.mp4",
  "status": "error",
  "error": "Cannot read video file"
}
```

**Solución:**
1. Elimina el video corrupto de ./inputs/
2. Ejecuta `python solution/batch_analysis.py --aggregate-only`
3. Los videos válidos se procesarán correctamente

---

### Problema: Quiero reprocesar solo algunos videos

**Solución:**

```bash
# 1. Elimina batch_results.json anterior
rm outputs/batch_results.json

# 2. Mantén SOLO los videos que quieres en ./inputs/
# Mueve otros a una carpeta temporal

# 3. Ejecuta
python solution/batch_analysis.py

# 4. Devuelve otros videos a ./inputs/ si necesitas
```

---

## 📋 Mejores Prácticas

### ✅ Haz

```
✓ Nombra archivos con fecha y hora: 2026-04-18_06-00_camera.mp4
✓ Coloca solo videos a procesar en ./inputs/
✓ Ejecuta batch_analysis.py de vez en cuando
✓ Guarda los CSV en otro lugar para comparación histórica
✓ Monitorea uptime% para problemas de mantenimiento
```

### ❌ No Hagas

```
✗ No mezcles videos de diferentes equipos en una carpeta
✗ No modifiques batch_results.json a mano
✗ No dejes archivos corruptos sin eliminar
✗ No renombres archivos después de que los procesó
✗ No intentes procesar > 100 videos de una vez (muy lento)
```

---

## 📊 Interpretación de Métricas

| Métrica | Bueno | Malo | Acción |
|---------|-------|------|--------|
| **Ciclos/Hora** | > 70 | < 50 | Investigar operador/mantenimiento |
| **Uptime%** | > 95% | < 80% | Mejorar logística/cambios |
| **Downtime%** | < 5% | > 20% | Reducir pauses entre ciclos |
| **Duración Ciclo** | < 60s | > 100s | Equipo lento, necesita mantenimiento |
| **Variabilidad** | Estable | ±30% | Operador inconsistente |

---

## 🎯 Ejemplo Completo

```bash
# Día 1: Coloca 3 videos del 18 de abril
inputs/
├── 2026-04-18_06-00_shovel_left.mp4
├── 2026-04-18_14-00_shovel_left.mp4
└── 2026-04-18_22-00_shovel_left.mp4

# Ejecuta
python solution/batch_analysis.py

# Resultado
outputs/productivity_daily.csv:
Fecha,Ciclos_Total,Ciclos_Promedio_Hora,Uptime_%
2026-04-18,54,71.4,98.7

---

# Día 2: Coloca 3 videos del 19 de abril
# (mantén los del 18 o mete todos)
inputs/
├── 2026-04-18_06-00_shovel_left.mp4
├── 2026-04-18_14-00_shovel_left.mp4
├── 2026-04-18_22-00_shovel_left.mp4
├── 2026-04-19_06-00_shovel_left.mp4
├── 2026-04-19_14-00_shovel_left.mp4
└── 2026-04-19_22-00_shovel_left.mp4

# Ejecuta
python solution/batch_analysis.py

# Resultado
outputs/productivity_daily.csv:
Fecha,Ciclos_Total,Ciclos_Promedio_Hora,Uptime_%
2026-04-18,54,71.4,98.7
2026-04-19,61,72.1,97.9  ← ¡Mejoró!
```

---

## 🚀 Próximos Pasos

Una vez que tengas reportes CSV:

1. **Copia a Excel/Google Sheets** para histórico
2. **Crea dashboard** para monitoreo en tiempo real
3. **Compara períodos** para detectar tendencias
4. **Identifica días anómalos** para investigación
5. **Mide impacto** de cambios/mejoras

---

**¡Listo para procesar múltiples videos! 📊**
