# Jebi Hackathon 2026 - Grupo 13 - Mining Productivity 2.0

## Solución: Detección de Ciclos Operativos mediante Análisis de Video e IMU

### El Reto

Analizar **~15 minutos de datos reales** de una pala frontal **Hitachi EX-5600** cargando camiones en mina:
- 2 videos (izquierdo y derecho)
- Datos de IMU (acelerómetro/giroscopio)

**Objetivo:** Definir, medir y mejorar la productividad del equipo.

---

## 🚀 NUEVO: Batch Processing (Procesar Múltiples Videos)

**¡Ahora puedes procesar múltiples videos y obtener reportes consolidados por día, mes y año!**

```bash
# Coloca múltiples videos en ./inputs/ con fecha
# 2026-04-18_06-00_shovel_left.mp4  ← Reconoce fecha automáticamente
# 2026-04-18_14-00_shovel_left.mp4
# 2026-04-19_06-00_shovel_left.mp4
# ...

# Procesa todo en lote
bash batch_run.sh

# Genera automáticamente:
# outputs/batch_results.json         → Detalle de cada video
# outputs/productivity_daily.csv     → Totales POR DÍA
# outputs/productivity_monthly.csv   → Totales POR MES
# outputs/productivity_yearly.csv    → Totales POR AÑO
```

**Ver [BATCH_PROCESSING.md](BATCH_PROCESSING.md) para guía completa.**

---

### Nuestra Solución

Implementamos un **pipeline de análisis automatizado** que:

1. **Detección de Movimiento** (Video)
   - Frame differencing en escala de grises
   - Extrae señal 1D de actividad operativa
   
2. **Detección de Ciclos** (Análisis de Señales)
   - Encuentra picos de movimiento
   - Agrupa eventos cercanos
   - Identifica ciclos completos: Cargar → Girar → Descargar → Volver
   
3. **Cálculo de Productividad**
   - Ciclos/hora
   - Toneladas/hora (asumiendo 50 ton/ciclo)
   - Uptime/Downtime
   - Identificación de cuellos de botella
   
4. **Análisis IMU** (Opcional)
   - Procesa aceleración e inercia
   - Correlaciona con ciclos de video

### Arquitectura

```
solution/
├── main.py                    # Single video analysis
├── batch_analysis.py          # Master script para múltiples videos
├── batch_processor.py         # Procesa videos en lote
├── results_aggregator.py      # Agrega por fecha (día/mes/año)
├── video_processor.py         # Procesamiento de video (frame differencing)
├── signal_analysis.py         # Detección de ciclos (peak detection)
├── productivity.py            # Cálculos y recomendaciones
├── imu_processor.py           # Procesamiento de datos IMU
├── config.py                  # Parámetros ajustables
├── debug.py                   # Herramienta de debugging
└── __init__.py
```

### Ejecución

#### Opción 1: Un Solo Video

```bash
# Coloca 1 video en ./inputs/
# shovel_left.mp4

bash run.sh

# Genera:
# outputs/productivity_metrics.json      (datos estructurados)
# outputs/productivity_report.html       (reporte visual)
# outputs/cycles_summary.txt             (resumen de ciclos)
# outputs/motion_signal.txt              (señal extraída para debugging)
```

#### Opción 2: Múltiples Videos (Batch)

```bash
# Coloca múltiples videos en ./inputs/
# 2026-04-18_06-00_shovel_left.mp4
# 2026-04-18_14-00_shovel_left.mp4
# 2026-04-18_22-00_shovel_left.mp4

bash batch_run.sh

# Genera:
# outputs/batch_results.json             (detalle de cada video)
# outputs/productivity_daily.csv         (agregado por DÍA)
# outputs/productivity_monthly.csv       (agregado por MES)
# outputs/productivity_yearly.csv        (agregado por AÑO)
```

### Outputs Generados

#### Análisis Individual (run.sh)
1. **productivity_metrics.json** - Métricas completas en formato JSON
2. **productivity_report.html** - Reporte visual HTML
3. **cycles_summary.txt** - Resumen legible de ciclos
4. **motion_signal.txt** - Señal extraída para debugging

#### Batch Processing (batch_run.sh)
1. **batch_results.json** - Resultado detallado de cada video
2. **productivity_daily.csv** - Agregado por **DÍA** (abre en Excel)
3. **productivity_monthly.csv** - Agregado por **MES** (abre en Excel)
4. **productivity_yearly.csv** - Agregado por **AÑO** (abre en Excel)

### Métricas Clave

| Métrica | Descripción |
|---------|-------------|
| **Ciclos Detectados** | Número de ciclos completos identificados |
| **Duración Promedio** | Tiempo medio de un ciclo en segundos |
| **Ciclos/Hora** | Productividad estimada |
| **Toneladas/Hora** | Producción en toneladas (50 ton/ciclo asumido) |
| **Uptime %** | Porcentaje de tiempo con operación activa |
| **Downtime %** | Porcentaje de pausa/inactividad |

### Enfoque Técnico

#### Ventajas
✓ **Simple**: No requiere training, funciona con reglas heurísticas
✓ **Rápido**: Procesa video en minutos
✓ **Defendible**: Cada paso es explicable y validable
✓ **Modular**: Componentes independientes y reutilizables
✓ **Escalable**: Fácil de extender (ej: segundo video, más sensores)

#### Limitaciones (Conocidas)
- Sensible a cambios de iluminación (se mitiga con threshold adaptativo)
- Requiere calibración de parámetros por ubicación
- Necesita ~15 min mínimo para estabilizar detección

#### Parámetros Ajustables

En `signal_analysis.py`:
```python
min_cycle_duration = 20      # Ciclo mínimo en segundos
max_cycle_duration = 120     # Ciclo máximo en segundos
height_percentile = 70       # Sensibilidad de detección (0-100)
peak_separation = 3          # Separación mínima entre eventos (segundos)
```

### Cuellos de Botella Detectados (Automático)

El sistema identifica automáticamente:
- **Alta variabilidad**: Ciclos inconsistentes
- **Ciclos lentos**: Desempeño por debajo de promedio
- **Downtime alto**: Pausa prolongada entre ciclos

Con recomendaciones específicas para cada caso.

### Mejoras Futuras (Si hay tiempo)

1. Usar video derecho para validación cruzada
2. Sincronizar con datos IMU para confirmación
3. Detectar tipo de carga (parcial vs completa)
4. Análisis de fatiga del operador
5. Predicción de mantenimiento por patrones

### Dependencias

```
opencv-python>=4.8.0
numpy>=1.24.0
pandas>=2.0.0
scipy>=1.11.0
matplotlib>=3.7.0
```

### Notas Importantes

- ⏱️ **Tiempo de ejecución**: < 10 minutos por video en laptop estándar
- 📊 **Reproducibilidad**: Sin paths absolutos, sin claves externas
- 🔄 **Tolerancia a fallos**: Procesa gracefully incluso con datos parciales
- 📈 **Escalabilidad**: Preparado para test dataset distinto
- 📋 **Batch Processing**: Procesa 10-100+ videos automáticamente
- 📅 **Consolidación**: Agrega resultados por día, mes, año
- 📱 **Formato CSV**: Compatible con Excel, Google Sheets, Tableau, Power BI

### Contacto

Grupo 13 - Jebi Hackathon 2026

