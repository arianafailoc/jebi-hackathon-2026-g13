# NEXT STEPS - Mining Productivity 2.0

Mientras la solución actual es sólida y defendible, hay varias mejoras que pueden implementarse si queda tiempo.

## Fase 1: Validación Base (✅ HECHO)

- [x] Detección de ciclos con frame differencing
- [x] Cálculo de productividad básica
- [x] Identificación de cuellos de botella
- [x] Generación de reportes
- [x] Documentación completa

---

## Fase 2: Mejoras Rápidas (⏱️ 30-60 minutos)

### 2.1 Usar Segundo Video para Validación Cruzada

**Idea:** Procesar `shovel_right.mp4` igual que izquierdo, promediar señales.

**Beneficio:** Más robusto ante obstáculos, mejor detección.

**Implementación:**
```python
# En main.py, después de procesar video_left
video_right = inputs_dir / "shovel_right.mp4"
if video_right.exists():
    result_right = process_video_file(str(video_right))
    signal_right = result_right['signal_smooth']
    signal_smooth = (signal_smooth + signal_right) / 2  # Promedia
    logger.info("Usando ambos videos para detección")
```

**Esfuerzo:** 5 líneas de código

---

### 2.2 Sincronización con Datos IMU

**Idea:** Correlacionar picos de video con picos de aceleración IMU.

**Beneficio:** Validación cruzada, elimina falsos positivos.

**Implementación:**
```python
# En main.py, después de procesar IMU
if imu_data and imu_data.get('success'):
    imu_peaks = imu_data['peaks']
    video_peaks = analysis['peaks']
    
    # Contar cuántos picos coinciden
    overlap = len(set(video_peaks) & set(imu_peaks))
    confidence = overlap / max(len(video_peaks), 1)
    
    logger.info(f"Confianza de detección: {confidence:.1%}")
```

**Esfuerzo:** 10 líneas de código

---

### 2.3 Detección de Carga Parcial

**Idea:** Detectar si la pala no se llena completamente cada ciclo.

**Beneficio:** Insights sobre carga irregular, causas de baja productividad.

**Implementación:**
```python
# Analizar picos dentro de cada ciclo
for cycle in cycles:
    # Contar cuántos picos en el ciclo
    peak_count = sum(1 for p in peaks 
                    if cycle['start_sample'] <= p <= cycle['end_sample'])
    
    # Menos picos = carga parcial
    if peak_count < 4:  # Esperamos ~4-5 picos por ciclo normal
        cycle['load_status'] = 'partial'
    else:
        cycle['load_status'] = 'full'
```

**Esfuerzo:** 8 líneas de código

---

## Fase 3: Mejoras Intermedias (⏱️ 1-2 horas)

### 3.1 Análisis Temporal de Productividad

**Idea:** Ver cómo cambia la productividad a lo largo del tiempo.

**Beneficio:** Detectar fatiga del operador, degradación de equipo.

**Implementación:**
```python
# Dividir análisis en bloques de 5 minutos
def analyze_by_time_blocks(cycles, fps, block_duration=300):
    blocks = []
    for t_start in range(0, int(total_duration), block_duration):
        t_end = t_start + block_duration
        
        block_cycles = [c for c in cycles 
                       if t_start <= c['start_time'] <= t_end]
        
        if block_cycles:
            avg_duration = np.mean([c['duration'] for c in block_cycles])
            blocks.append({
                'time_block': t_start,
                'cycles_in_block': len(block_cycles),
                'avg_cycle_duration': avg_duration,
                'cycles_per_hour': 3600 / avg_duration
            })
    
    return blocks
```

**Esfuerzo:** ~20 líneas, genera gráfico temporal

---

### 3.2 Predicción de Mantenimiento

**Idea:** Detectar patrones que predicen necesidad de mantenimiento.

**Síntomas:**
- Aumento gradual de duración de ciclos
- Aumento de variabilidad
- Cambio en patrón de movimiento

**Implementación:**
```python
def detect_maintenance_needed(cycle_durations):
    # Tendencia: están los ciclos empeorando?
    if len(cycle_durations) > 10:
        early = np.mean(cycle_durations[:5])
        late = np.mean(cycle_durations[-5:])
        degradation = (late - early) / early
        
        if degradation > 0.15:  # >15% degradation
            return True, f"Degradation: {degradation:.1%}"
    
    return False, "OK"
```

**Esfuerzo:** ~15 líneas

---

### 3.3 Análisis de Pauses Entre Ciclos

**Idea:** Identificar y clasificar interrupciones.

**Tipos:**
- Mantenimiento planeado
- Cambio de camión
- Falta de carga
- Operador

**Implementación:**
```python
# Analizar gaps entre ciclos
gaps = []
for i in range(len(cycles) - 1):
    gap_duration = cycles[i+1]['start_time'] - cycles[i]['end_time']
    gaps.append({
        'gap_duration': gap_duration,
        'between_cycles': (i, i+1)
    })

# Identificar gaps anómalos
avg_gap = np.mean([g['gap_duration'] for g in gaps])
for gap in gaps:
    if gap['gap_duration'] > avg_gap * 3:
        gap['type'] = 'long_pause'  # Requiere investigación
```

**Esfuerzo:** ~15 líneas

---

## Fase 4: Mejoras Avanzadas (⏱️ 2+ horas)

### 4.1 Machine Learning para Clasificación de Ciclos

**Idea:** Entrenar classifier para tipos de ciclos.

**Categorías:**
- Normal
- Parcial (carga incompleta)
- Lento (por obstáculo/fatiga)
- Fallo (ciclo abortado)

**Stack:** sklearn + pickle

**Esfuerzo:** ~100+ líneas

---

### 4.2 Análisis Espectral (FFT)

**Idea:** Análisis de frecuencias para detectar vibraciones anormales.

**Beneficio:** Detectar problemas mecánicos (cable, engranaje, etc.)

**Implementación:**
```python
from scipy.fft import fft

fft_signal = np.fft.fft(signal_smooth)
frequencies = np.fft.fftfreq(len(signal_smooth), 1/fps)

# Detectar picos en espectro
dominant_freq = frequencies[np.argmax(np.abs(fft_signal))]
logger.info(f"Frecuencia dominante: {dominant_freq:.2f} Hz")
```

**Esfuerzo:** ~20 líneas

---

### 4.3 Integración de Cámara Térmica

**Idea:** Si tienen datos térmicos, detectar sobrecalentamiento.

**Síntoma de fallo:** Aumento anómalo de temperatura

**Esfuerzo:** ~50 líneas

---

## Recomendaciones de Prioridad

### Si quedan 30 minutos:
1. ✅ Usar segundo video (mejora robustez)
2. ✅ Sincronización IMU básica (validación)

### Si quedan 1-2 horas:
1. ✅ Temporal analysis (muestra degradación)
2. ✅ Análisis de pauses (insights operativos)
3. ✅ Detección de carga parcial

### Si quedan > 2 horas:
1. ✅ Predicción de mantenimiento
2. ✅ Análisis espectral
3. ✅ ML classifier

---

## Cambios Mínimos a Hacer

Todas las mejoras de Fase 2 se pueden hacer agregando funciones a `solution/productivity.py` sin tocar `main.py`.

Ejemplo:
```python
# En productivity.py, agregar función nueva
def analyze_temporal_productivity(cycles, fps):
    # ... implementación ...
    return temporal_stats

# En main.py, simplemente llamar:
from productivity import analyze_temporal_productivity
temporal = analyze_temporal_productivity(cycles, fps)
```

---

## Qué NO Hacer (Tiempo Perdido)

❌ Neural Networks (no hay data de training)  
❌ Computer Vision avanzada (overkill para este problema)  
❌ Web dashboards (no hay tiempo)  
❌ Integración de bases de datos (out of scope)  
❌ Múltiples equipos (no hay data)  

---

## Validación Entre Fases

Después de cada mejora:
1. Ejecutar `bash run.sh`
2. Verificar que JSON/HTML se generen correctamente
3. Validar que ciclos tengan sentido
4. Comparar con ejecución anterior

Ejemplo de diferencia esperada:
```
Antes (Fase 1):  18 ciclos, 50.3s promedio
Después (Fase 2): 18 ciclos, 50.2s promedio (más consistente)
```

Si empeora significativamente, deshacer cambio.

---

## Debugging Entre Fases

Usa script de debugging:
```bash
cd solution/
python debug.py debug  # Genera gráficos
python debug.py tune   # Prueba parámetros
```

---

## Última Recomendación

**Keep it simple.** Cada mejora agrega complejidad. Las mejoras de Fase 2 son "quick wins" que se ven bien. Las de Fase 3+ son para diferenciar si compiten en finales.

**Prioritario:**
1. Que corra sin errores ✅
2. Que detecte ciclos correctos ✅
3. Que genere reportes útiles ✅
4. Opcionalmente: validaciones cruzadas (si tiempo)

---

**¡Buena suerte en la implementación! 🚀**
