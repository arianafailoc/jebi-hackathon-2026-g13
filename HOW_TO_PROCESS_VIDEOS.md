# CÓMO PROCESAR TUS VIDEOS - Instrucciones Simples

## 3 Pasos Básicos

### Paso 1: Nominar tus videos correctamente

Renombra tus archivos MP4 para que el sistema reconozca la fecha y hora.

**Formato recomendado:**
```
YYYY-MM-DD_HH-MM_camera.mp4

Ejemplo:
2026-04-18_06-00_shovel_left.mp4   (18 abril 2026, 6:00 AM)
2026-04-18_14-00_shovel_left.mp4   (18 abril 2026, 2:00 PM)
2026-04-18_22-00_shovel_left.mp4   (18 abril 2026, 10:00 PM)
2026-04-19_06-00_shovel_left.mp4   (19 abril 2026, 6:00 AM)
```

**¿Por qué?** Así el sistema sabe cuándo se grabó cada video y puede agrupar por día.

---

### Paso 2: Coloca tus videos en la carpeta `inputs/`

```
Tu proyecto:
jebi-hackathon-2026-g13-main/
├── inputs/
│   ├── 2026-04-18_06-00_shovel_left.mp4
│   ├── 2026-04-18_14-00_shovel_left.mp4
│   ├── 2026-04-18_22-00_shovel_left.mp4
│   ├── 2026-04-19_06-00_shovel_left.mp4
│   └── ... más videos ...
├── outputs/
├── solution/
└── ...
```

**Importante:** Solo coloca archivos `.mp4` en `inputs/`. Nada más.

---

### Paso 3: Ejecuta el análisis por lotes

Abre terminal en la carpeta del proyecto y ejecuta:

```bash
bash batch_run.sh
```

**Eso es todo.** El script hace el resto automáticamente.

---

## 📊 ¿Qué Genera?

Cuando termina, en la carpeta `outputs/` tendrás:

### 1. **productivity_daily.csv** ← ABRE ESTE EN EXCEL

```csv
Fecha,Ciclos_Total,Ciclos_Promedio_Hora,Toneladas_Promedio_Hora,Uptime_%,Downtime_%,Videos_Analizados
2026-04-18,54,71.4,3571,98.7,1.3,3
2026-04-19,61,72.1,3605,97.9,2.1,3
2026-04-20,52,70.2,3510,96.5,3.5,2
```

**Qué significa:**
- **Fecha**: 18 de abril
- **Ciclos_Total**: 54 ciclos completos ese día
- **Ciclos_Promedio_Hora**: 71.4 ciclos por hora (productividad)
- **Toneladas_Promedio_Hora**: 3571 toneladas por hora
- **Uptime_%**: 98.7% del tiempo estaba operando
- **Videos_Analizados**: Se procesaron 3 videos (3 turnos)

---

### 2. **productivity_monthly.csv** (Igual pero por mes)

```csv
Periodo,Ciclos_Total,Ciclos_Promedio_Hora,Toneladas_Promedio_Hora,Uptime_%,Videos_Analizados
2026-04,1500,71.2,3560,97.8,40
```

Significa: En abril 2026, 1500 ciclos totales, 71.2 ciclos/hora, etc.

---

### 3. **productivity_yearly.csv** (Igual pero por año)

```csv
Año,Ciclos_Total,Ciclos_Promedio_Hora,Toneladas_Promedio_Hora,Uptime_%,Videos_Analizados
2026,18000,71.5,3575,97.6,480
```

Significa: En 2026 completo, 18000 ciclos totales, etc.

---

## 📈 Cómo Usar los Datos

### Opción 1: Excel/Google Sheets (Recomendado)

```
1. Descarga productivity_daily.csv
2. Abre en Excel o Google Sheets
3. Selecciona los datos
4. Inserta gráfico de línea
5. Visualiza tendencias
```

**Ejemplos de gráficos útiles:**

- **Línea**: Ciclos/Hora vs Fecha → ¿Sube o baja productividad?
- **Barras**: Ciclos_Total por día → ¿Qué días son más productivos?
- **Línea**: Uptime% vs Fecha → ¿Mejora la disponibilidad?

---

### Opción 2: PowerBI / Tableau

Importa los CSV directamente y crea dashboards.

---

### Opción 3: Solo Mira los Números

```
Pregunta: ¿Cómo está la productividad?

Mira: Ciclos_Promedio_Hora (debería ser > 70)

Si es < 50     → Baja (investigar causas)
Si es 50-70    → Normal
Si es > 70     → Buena

Ejemplo: Si baja de 72 a 65, bajó ~10% productividad.
```

---

## 🔍 Problemas Comunes

### "No reconoce la fecha del video"

**Problema:** Video se procesa pero aparece con fecha de hoy.

**Causa:** Nombre de archivo no sigue el formato.

**Solución:** Renombra como:
```
Antes: shovel_video.mp4
Después: 2026-04-18_06-00_shovel_left.mp4
```

---

### "Error: archivo corrupto"

**Problema:** El video no se puede abrir.

**Solución:**
```bash
# 1. Elimina el archivo corrupto de ./inputs/
# 2. Ejecuta de nuevo
bash batch_run.sh
```

---

### "Muy lento"

**Problema:** Tarda demasiado.

**Solución:** Procesa menos videos a la vez.

```bash
# Ejemplo: si tienes 30 videos, procesa de 10 en 10
# Primeros 10 → bash batch_run.sh
# Siguiente 10 → bash batch_run.sh
```

---

## ⏱️ Tiempo Esperado

**Por video:** 2-5 minutos  
**Por 10 videos:** 20-50 minutos  
**Por 30 videos:** 1-2 horas  

Depende de la duración de cada video (la solución procesa ~15 min de video en 2-3 min).

---

## 🎯 Casos de Uso

### Caso 1: Monitoreo Diario

```bash
# Cada día:
# 1. Coloca 3 videos de hoy en ./inputs/
# 2. Ejecuta bash batch_run.sh
# 3. Mira productivity_daily.csv
```

---

### Caso 2: Análisis Semanal

```bash
# Cada semana:
# 1. Coloca 20 videos (4 días × 5 videos/día) en ./inputs/
# 2. Ejecuta bash batch_run.sh
# 3. Crea gráfico de tendencia semanal
```

---

### Caso 3: Reporte Mensual

```bash
# Al final del mes:
# 1. Coloca todos los videos del mes en ./inputs/
# 2. Ejecuta bash batch_run.sh
# 3. Abre productivity_monthly.csv
# 4. Crea reporte para management
```

---

## 📋 Checklist Rápido

- [ ] Renombré videos con fecha: `YYYY-MM-DD_HH-MM_camera.mp4`
- [ ] Coloqué videos en `./inputs/`
- [ ] Ejecuté `bash batch_run.sh`
- [ ] Generó `productivity_daily.csv` en `./outputs/`
- [ ] Abrí CSV en Excel/Google Sheets
- [ ] Creé un gráfico de línea (Ciclos/Hora vs Fecha)
- [ ] Entiendo qué significa cada columna

---

## 🚀 Próximos Pasos

Una vez que tengas los CSV:

1. **Compara períodos**: ¿Mejora o empeora?
2. **Identifica patrones**: ¿Qué días son mejores?
3. **Investiga anomalías**: ¿Por qué baja productividad?
4. **Mide impacto**: ¿Funcionó el cambio que hicimos?
5. **Reporta**: Comparte gráficos con el equipo

---

## 💡 Tips

- **Guarda históricos**: Copia CSV a una carpeta de "reportes históricos"
- **Crea dashboard**: USA los CSV para actualizar un dashboard mensual
- **Comparte datos**: Envía los gráficos al equipo operativo
- **Documenta cambios**: Anota qué cambios hiciste entre reportes

---

## ¿Necesitas Más Ayuda?

Ver:
- [BATCH_PROCESSING.md](../BATCH_PROCESSING.md) → Guía técnica completa
- [QUICK_START.md](../QUICK_START.md) → Para procesar un solo video
- [TECHNICAL_DOCS.md](../TECHNICAL_DOCS.md) → Para entender cómo funciona

---

**¡Listo! Ya puedes procesar tus videos. 🎉**
