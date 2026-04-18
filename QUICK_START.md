# QUICK START - Mining Productivity 2.0

## En 5 Minutos

### 1. Preparar Datos

```bash
# Coloca estos 3 archivos en ./inputs/
./inputs/
├── shovel_left.mp4
├── shovel_right.mp4
└── imu_data.csv
```

### 2. Ejecutar Análisis

```bash
bash run.sh
```

**Tiempo esperado:** 2-8 minutos (según tamaño de video)

### 3. Ver Resultados

```bash
# Resultados disponibles en ./outputs/
cat outputs/cycles_summary.txt        # Resumen legible
# Abre outputs/productivity_report.html en navegador
```

---

## Que Mide la Solución

✓ **Ciclos detectados** - Cantidad de cargas completas  
✓ **Duración promedio** - Tiempo por ciclo (segundos)  
✓ **Ciclos/hora** - Productividad normalizada  
✓ **Toneladas/hora** - Producción estimada (50 ton/ciclo)  
✓ **Uptime** - % de tiempo operando  
✓ **Downtime** - % de pausa  
✓ **Cuellos de botella** - Recomendaciones de mejora  

---

## Si Algo No Funciona

### Problema: "Error opening video"
**Solución:** Verifica que `shovel_left.mp4` exista en `./inputs/`

### Problema: "No cycles detected"
Usa el script de debugging:

```bash
cd solution/
python debug.py debug      # Genera gráficos
python debug.py tune       # Prueba parámetros
```

Ver `outputs/debug_output/analysis.png` para ver la señal detectada.

### Problema: "Demasiados ciclos falsos"
En `solution/signal_analysis.py`, aumenta:

```python
height_percentile = 75  # de 70 a 75 (más selectivo)
```

### Problema: "Muy lento"
En `solution/video_processor.py`, reduce:

```python
resize_scale = 0.2  # de 0.3 a 0.2 (10x más rápido)
frame_skip = 2      # procesa cada 2 frames en lugar de cada 1
```

---

## Explicación Técnica Rápida

```
Video 
  ↓ [Frame Differencing]
Señal de Movimiento
  ↓ [Peak Detection]
Eventos Operativos
  ↓ [Cycle Grouping]
Ciclos Completos
  ↓ [Productividad]
Métricas + Recomendaciones
```

**Ninguna** de estas etapas requiere Machine Learning. Es puro análisis de señales.

---

## Parámetros Clave (Fáciles de Ajustar)

Archivo: `solution/signal_analysis.py` → función `analyze_signal()`

```python
analyze_signal(
    signal_smooth,
    fps,
    min_cycle_duration=20,    # ← Ajusta si esperas ciclos más cortos
    max_cycle_duration=120    # ← Ajusta si esperas ciclos más largos
)
```

Detecta picos en `CycleDetector.detect_peaks()`:

```python
def detect_peaks(self, height_percentile=75):  # ← 75 = selectivo, 65 = permisivo
```

---

## Estructura de Archivos Finales

```
solution/
├── main.py              # Punto de entrada (llamado por run.sh)
├── video_processor.py   # Procesamiento de video
├── signal_analysis.py   # Detección de ciclos
├── productivity.py      # Cálculos de productividad
├── imu_processor.py     # Procesamiento IMU (opcional)
├── debug.py             # Herramienta de debugging
└── __init__.py

outputs/
├── productivity_metrics.json    # Datos brutos (JSON)
├── productivity_report.html     # Reporte visual
├── cycles_summary.txt           # Resumen legible
└── motion_signal.txt            # Datos de debug
```

---

## Para Mejoras Rápidas

1. **Validar detección visualmente**
   ```bash
   python solution/debug.py debug
   # → ver outputs/debug_output/analysis.png
   ```

2. **Probar diferentes parámetros sin modificar código**
   ```bash
   python solution/debug.py tune
   ```

3. **Integrar segundo video**
   - Procesa `shovel_right.mp4` igual que izquierdo
   - Promedia las dos señales
   - Más robusto ante obstáculos

4. **Usar datos IMU**
   - Ya está parcialmente implementado
   - Correlaciona con ciclos de video
   - Validación cruzada

---

## Checklist Pre-Entrega

- [ ] `bash run.sh` se ejecuta sin errores
- [ ] Genera JSON + HTML en `./outputs/`
- [ ] Ciclos detectados > 0
- [ ] Duración de ciclos es razonable (20-120 segundos)
- [ ] Uptime > 0%
- [ ] Reporte HTML es legible
- [ ] Tiempo total < 10 minutos

---

## Contacto / Ayuda

Para ajustes rápidos durante el hackathon:
1. Edita parámetros en `solution/signal_analysis.py`
2. Ejecuta `python solution/debug.py debug` para ver gráficos
3. Ajusta según visual hasta que se vea bien

**No necesitas entender todo el código.** Solo sé consciente de los parámetros.

---

**¡Buena suerte en el hackathon! 🚀**
