# Mining Productivity 2.0 - Technical Documentation

## Visión General del Sistema

El sistema detecta ciclos operativos de una pala minera mediante **análisis de movimiento en video** combinado con **análisis de señales**.

## Pipeline Completo

```
Video (MP4) 
    ↓
[VideoProcessor] → Frame Differencing → Señal de Movimiento (1D array)
    ↓
[SignalAnalysis] → Detección de picos → Agrupación de eventos → Detección de ciclos
    ↓
[ProductivityCalculator] → Métricas → Cuellos de botella → Recomendaciones
    ↓
Outputs: JSON, HTML, TXT
```

## Módulos Detallados

### 1. VideoProcessor (`video_processor.py`)

#### Estrategia: Frame Differencing
Detecta movimiento comparando frames consecutivos:

```
Frame(t) y Frame(t+1)
    ↓
Gray conversion & resize (30% del original para velocidad)
    ↓
Diferencia absoluta: diff = |Frame(t) - Frame(t+1)|
    ↓
Threshold: pixels_active = sum(diff > 10) / 255
    ↓
Normalizar por área: motion = pixels_active / image_area
    ↓
Señal de movimiento normalizada
```

#### Parámetros Clave
- **frame_skip**: Procesar cada N frames (default=1, puedes aumentar para velocidad)
- **resize_scale**: Escala de redimensión (default=0.3 = 30% velocidad, 10x menos píxeles)
- **threshold**: 10 (value change para contar como "movimiento")
- **window_size**: 15 frames para suavizado (reduce ruido de corto plazo)

#### Salida
```
motion_signal: array de flotantes [0, 1]
- 0 = sin movimiento
- 1 = máximo movimiento
fps: frames por segundo capturados
frame_count: número total de frames procesados
```

#### Optimizaciones
✓ Redimensión agresiva (30%) → 9x menos datos
✓ Threshold adaptativo → ignora ruido
✓ Suavizado local → elimina peaks espurios

### 2. SignalAnalysis (`signal_analysis.py`)

#### Estrategia: Peak Detection + Event Grouping

**Paso 1: Detectar Picos**
```
motion_signal
    ↓
threshold = percentile(signal, 70)  [ajustable: 60-80 para sensibilidad]
    ↓
find_peaks(signal, height=threshold, distance=2*fps)
    ↓
peaks: índices de máximos locales
```

**Paso 2: Agrupar Eventos**
Picos muy cercanos (< 3 segundos) = un evento operativo
```
peaks → [peak1, peak2, peak3 (grouped), peak4, ...]
                ↑
        separación < 3s
```

**Paso 3: Detectar Ciclos**
Eventos separated por tiempo largo = límite de ciclo
```
Intervalo promedio entre eventos: 5-10 segundos
Si intervalo > mean + 2*std → límite de ciclo
    ↓
Agrupa eventos entre límites = un ciclo
```

#### Parámetros Ajustables

| Parámetro | Valor Default | Rango | Efecto |
|-----------|---------------|-------|--------|
| `height_percentile` | 70 | 60-85 | Mayor valor = más selectivo, menos picos falsos |
| `distance` | 2*fps | 1-4*fps | Mayor valor = menos picos, ciclos más separados |
| `peak_separation_threshold` | 5s | 2-10s | Máximo para agrupar picos en un evento |
| `min_cycle_duration` | 20s | 15-30s | Ciclo mínimo esperado |
| `max_cycle_duration` | 120s | 90-180s | Ciclo máximo esperado |

#### Salida
```
cycles: lista de ciclos detectados
  {
    'start_sample': índice
    'end_sample': índice
    'start_time': segundos
    'end_time': segundos
    'duration': duración en segundos
    'event_count': número de eventos en el ciclo
  }

stats: estadísticas
  {
    'total_cycles': int
    'cycle_duration_mean': float
    'cycle_duration_std': float
    'cycles_per_hour': float
  }
```

### 3. ProductivityCalculator (`productivity.py`)

#### Métricas Calculadas

**Productividad Bruta**
```
cycles_per_hour = 3600 / avg_cycle_duration
tons_per_hour = cycles_per_hour * tons_per_cycle  [default: 50 tons]
```

**Uptime / Downtime**
```
uptime = (time_in_cycles) / total_video_duration
downtime = 1 - uptime
```

**Variabilidad de Ciclos**
```
coefficient_of_variation = std_cycle_duration / mean_cycle_duration
```

#### Detección Automática de Cuellos de Botella

El sistema identifica problemas y propone mejoras:

1. **Alta Variabilidad** (CV > 25%)
   - Problema: Ciclos inconsistentes
   - Causa probable: Operador inconsistente o condiciones variables
   - Mejora: Reducir variabilidad a ±10%

2. **Ciclos Lentos** (>20% de ciclos > mean+1std)
   - Problema: Algunos ciclos mucho más lentos
   - Causa probable: Obstáculos, carga irregular, fatiga
   - Mejora: Investigar y normalizar

3. **Downtime Alto** (>20% del tiempo)
   - Problema: Mucho tiempo sin ciclos
   - Causa probable: Mantenimiento, cambio camiones, falta de carga
   - Mejora: Optimizar logística

#### Salida
```
metrics: diccionario con todas las métricas
bottlenecks: lista de problemas detectados + recomendaciones
html: reporte HTML formateado
```

### 4. IMUProcessor (`imu_processor.py`)

#### Estrategia
Lee datos CSV del acelerómetro e intenta:
1. Auto-detectar columnas de aceleración (ax, ay, az)
2. Calcular magnitud: sqrt(ax² + ay² + az²)
3. Detectar eventos de alta aceleración (picos)

#### Parámetros
- **threshold_percentile**: Percentil para detección (default: 75)

#### Salida
```
timestamps: tiempos de muestreo
acceleration_magnitude: magnitud de aceleración
peaks: índices de eventos
```

#### Notas
- Formato CSV flexible (auto-detecta delimitador)
- Asume muestreo regular a 100 Hz si no hay timestamp
- Integral con análisis de video para validación cruzada

---

## Ajuste de Parámetros por Situación

### Escenario 1: Ciclos Muy Bien Definidos
```python
height_percentile = 75  # Más selectivo
distance = 3*fps        # Mayor separación
min_cycle_duration = 25
max_cycle_duration = 100
```

### Escenario 2: Muchos Ciclos Cortos o Movimiento Ruidoso
```python
height_percentile = 65  # Menos selectivo
distance = 1.5*fps      # Menor separación
window_size = 25        # Más suavizado
min_cycle_duration = 15
```

### Escenario 3: Video Muy Borroso o Mala Iluminación
```python
resize_scale = 0.5      # Resize más pequeño para estabilidad
window_size = 25        # Más suavizado
height_percentile = 60  # Menos selectivo
```

---

## Debugging / Troubleshooting

### Problema: "No se detectaron ciclos"

**Causas posibles:**
1. Video muy oscuro o borroso
2. Parámetros de detección muy selectivos
3. Equipo no se mueve suficientemente

**Soluciones:**
```python
# Reducir selectividad
height_percentile = 60  # Default 70
distance = 1*fps        # Default 2*fps

# Aumentar suavizado para ignorar ruido
window_size = 25        # Default 15

# Verificar la señal bruta
signal_raw = result['signal_raw']
print(f"Signal stats: min={signal_raw.min()}, max={signal_raw.max()}, mean={signal_raw.mean()}")
```

### Problema: Demasiados ciclos falsos detectados

**Causas posibles:**
1. Parámetros muy permisivos
2. Movimiento no relevante en el video (gente, sombras, etc.)

**Soluciones:**
```python
# Aumentar selectividad
height_percentile = 80
distance = 3*fps

# Aumentar separación mínima entre eventos
peak_separation_threshold = 5  # segundos

# Aumentar duración mínima de ciclo
min_cycle_duration = 25
```

### Problema: Ciclos con duración anómala

**Causas posibles:**
1. Pausa en la operación agrupada con ciclo siguiente
2. Validación de duración débil

**Soluciones:**
```python
# Aumentar rango de duración permitida
min_cycle_duration = 20
max_cycle_duration = 150

# O reducir si esperas ciclos más cortos
min_cycle_duration = 15
max_cycle_duration = 100
```

### Problema: Ejecución muy lenta

**Soluciones:**
```python
# Procesar menos frames
frame_skip = 2  # Procesar cada 2 frames en lugar de cada 1

# Resize más agresivo
resize_scale = 0.2  # De 0.3 a 0.2

# Reducir ventana de suavizado
window_size = 10  # De 15 a 10
```

---

## Validación

Para validar que la detección es correcta:

1. **Visual**: Abre `motion_signal.txt` y gráfica
   - Debe haber picos claros y repetitivos
   
2. **Estadístico**: Verifica `cycles_detected` > 0
   - Para 15 minutos de operación típica: 10-30 ciclos
   
3. **Lógica**: Verifica `cycle_duration_mean`
   - Para pala típica: 30-60 segundos es razonable
   - Outliers > 150s sugieren problemas

4. **Cruzado**: Compare con logs de operador si disponibles

---

## Fórmulas Finales

### Productividad Estimada
```
Ciclos/Hora = 3600 / Duración_Promedio_Ciclo

Toneladas/Hora = Ciclos/Hora × Toneladas_por_Ciclo
                [Asumiendo 50 ton por ciclo para Hitachi EX-5600]

Disponibilidad = Tiempo_en_Ciclos / Tiempo_Total
```

### Mejora Potencial
Si se reduce duración de ciclo en X% → productividad mejora X%

Ej: Si promedio es 45s y se logra 40s:
```
Mejora = (45 - 40) / 40 = 12.5% más ciclos/hora
```

---

## Extensiones Futuras

1. **Segundo Video**: Procesar video derecho y hacer detección cruzada
2. **Sincronización IMU**: Correlacionar aceleración con ciclos de video
3. **Detección de Anomalías**: Machine Learning para detectar ciclos anormales
4. **Seguimiento Temporal**: Cómo cambia la productividad a lo largo del tiempo
5. **Análisis de Fatiga**: Degradación de performance con tiempo de operación

---

**Última actualización:** 2026-04-18  
**Versión:** 1.0.0  
**Status:** Production Ready
