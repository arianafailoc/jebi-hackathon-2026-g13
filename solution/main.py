#!/usr/bin/env python3
"""
Mining Productivity 2.0 - Main Analysis Pipeline

Jebi Hackathon 2026 - Grupo 13

Pipeline completo:
1. Procesar video izquierdo (frame differencing)
2. Detectar ciclos operativos
3. Procesar IMU (opcional)
4. Calcular productividad
5. Generar reportes
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime
import numpy as np

# Importar módulos locales
from video_processor import process_video_file
from signal_analysis import analyze_signal
from productivity import calculate_productivity
from imu_processor import process_imu_file

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """
    Ejecuta pipeline de análisis de productividad minera.
    """
    
    logger.info("=" * 70)
    logger.info("Mining Productivity 2.0 - Jebi Hackathon 2026")
    logger.info("=" * 70)
    
    # Directorios
    inputs_dir = Path("./inputs")
    outputs_dir = Path("./outputs")
    
    # Validar inputs
    video_left = inputs_dir / "shovel_left.mp4"
    video_right = inputs_dir / "shovel_right.mp4"
    imu_file = inputs_dir / "imu_data.csv"
    
    if not video_left.exists():
        logger.error(f"Video izquierdo no encontrado: {video_left}")
        return 1
    
    logger.info(f"Archivos de entrada:")
    logger.info(f"  Video izquierdo: {video_left.name} ✓")
    logger.info(f"  Video derecho: {video_right.name} {'✓' if video_right.exists() else '✗'}")
    logger.info(f"  Datos IMU: {imu_file.name} {'✓' if imu_file.exists() else '✗'}")
    
    # Crear directorio de salida
    outputs_dir.mkdir(parents=True, exist_ok=True)
    
    # ========== ANÁLISIS DE VIDEO ==========
    logger.info("\n" + "=" * 70)
    logger.info("PASO 1: Análisis de Video")
    logger.info("=" * 70)
    
    try:
        video_result = process_video_file(str(video_left), output_signal=False)
        signal_raw = video_result['signal_raw']
        signal_smooth = video_result['signal_smooth']
        fps = video_result['fps']
        frame_count = video_result['frame_count']
        video_stats = video_result['stats']
        
        logger.info(f"Video procesado correctamente")
        logger.info(f"  Frames procesados: {frame_count}")
        logger.info(f"  FPS capturados: {fps:.2f}")
        logger.info(f"  Duración total: {video_stats['duration_seconds']:.1f} segundos")
        
    except Exception as e:
        logger.error(f"Error procesando video: {e}")
        return 1
    
    # ========== DETECCIÓN DE CICLOS ==========
    logger.info("\n" + "=" * 70)
    logger.info("PASO 2: Detección de Ciclos Operativos")
    logger.info("=" * 70)
    
    try:
        # Analizar señal suavizada
        analysis = analyze_signal(
            signal_smooth,
            fps,
            min_cycle_duration=20,   # Ciclo mínimo: 20 segundos
            max_cycle_duration=120   # Ciclo máximo: 120 segundos
        )
        
        cycles = analysis['cycles']
        cycle_stats = analysis['stats']
        
        logger.info(f"Ciclos detectados: {cycle_stats['total_cycles']}")
        
        if cycle_stats['total_cycles'] > 0:
            logger.info(f"  Duración promedio: {cycle_stats['cycle_duration_mean']:.1f} ± {cycle_stats['cycle_duration_std']:.1f} segundos")
            logger.info(f"  Rango: {cycle_stats['cycle_duration_min']:.1f} - {cycle_stats['cycle_duration_max']:.1f} segundos")
            logger.info(f"  Ciclos/hora estimados: {cycle_stats['cycles_per_hour']:.1f}")
        else:
            logger.warning("⚠️ No se detectaron ciclos. Verificar parámetros de detección.")
    
    except Exception as e:
        logger.error(f"Error detectando ciclos: {e}")
        cycles = []
        cycle_stats = {'total_cycles': 0, 'cycles_per_hour': 0}
    
    # ========== ANÁLISIS DE PRODUCTIVIDAD ==========
    logger.info("\n" + "=" * 70)
    logger.info("PASO 3: Cálculo de Productividad")
    logger.info("=" * 70)
    
    try:
        video_duration = video_stats['duration_seconds']
        
        # Calcular productividad
        # Asumimos 50 toneladas por ciclo (típico para Hitachi EX-5600)
        productivity_report = calculate_productivity(
            cycles,
            video_duration,
            signal=signal_smooth,
            tons_per_cycle=50
        )
        
        metrics = productivity_report['metrics']
        bottlenecks = productivity_report['bottlenecks']
        
        logger.info(f"\n📊 RESULTADOS DE PRODUCTIVIDAD:")
        logger.info(f"  Ciclos detectados: {metrics.get('cycles_detected', 0)}")
        logger.info(f"  Duración promedio: {metrics.get('avg_cycle_duration_seconds', 0):.1f} segundos")
        logger.info(f"  Ciclos/hora: {metrics.get('cycles_per_hour', 0):.1f}")
        logger.info(f"  Toneladas/hora: {metrics.get('tons_per_hour', 0):.0f}")
        logger.info(f"  Uptime: {metrics.get('uptime_percent', 0):.1f}%")
        logger.info(f"  Downtime: {metrics.get('idle_time_percent', 0):.1f}%")
        
        if bottlenecks:
            logger.info(f"\n⚠️ CUELLOS DE BOTELLA ({len(bottlenecks)}):")
            for bn in bottlenecks:
                logger.info(f"  [{bn['severity'].upper()}] {bn['issue']}")
                logger.info(f"    → {bn['recommendation']}")
        
    except Exception as e:
        logger.error(f"Error calculando productividad: {e}")
        metrics = {}
        bottlenecks = []
        productivity_report = {'metrics': {}, 'bottlenecks': []}
    
    # ========== PROCESAMIENTO DE IMU (Opcional) ==========
    logger.info("\n" + "=" * 70)
    logger.info("PASO 4: Análisis IMU (Opcional)")
    logger.info("=" * 70)
    
    imu_data = None
    if imu_file.exists():
        try:
            imu_data = process_imu_file(str(imu_file))
            if imu_data.get('success'):
                imu_stats = imu_data.get('stats', {})
                logger.info(f"IMU procesado correctamente")
                logger.info(f"  Duración: {imu_stats.get('duration_seconds', 0):.1f} segundos")
                logger.info(f"  Aceleración: {imu_stats.get('accel_mean', 0):.2f} ± {imu_stats.get('accel_std', 0):.2f} m/s²")
            else:
                logger.warning(f"Error procesando IMU: {imu_data.get('error')}")
                imu_data = None
        except Exception as e:
            logger.warning(f"Error procesando IMU: {e}")
            imu_data = None
    else:
        logger.info("Archivo IMU no encontrado (opcional)")
    
    # ========== GENERAR OUTPUTS ==========
    logger.info("\n" + "=" * 70)
    logger.info("PASO 5: Generación de Outputs")
    logger.info("=" * 70)
    
    try:
        # Output 1: JSON de métricas
        output_json = {
            'timestamp': datetime.now().isoformat(),
            'equipment': 'Hitachi EX-5600 Front Shovel',
            'video_analysis': {
                'duration_seconds': float(video_stats['duration_seconds']),
                'fps_captured': float(fps),
                'frames_processed': int(frame_count),
            },
            'productivity': metrics,
            'cycles': [
                {
                    'start_time': float(c['start_time']),
                    'end_time': float(c['end_time']),
                    'duration': float(c['duration']),
                    'event_count': int(c['event_count']),
                } for c in cycles
            ],
            'bottlenecks': bottlenecks,
            'imu_available': imu_data is not None,
        }
        
        json_path = outputs_dir / "productivity_metrics.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(output_json, f, indent=2, ensure_ascii=False)
        logger.info(f"✓ JSON guardado: {json_path.name}")
        
        # Output 2: Reporte HTML
        html_path = outputs_dir / "productivity_report.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(productivity_report.get('html', '<html><body>No report generated</body></html>'))
        logger.info(f"✓ Reporte HTML guardado: {html_path.name}")
        
        # Output 3: Resumen de ciclos (CSV-like)
        summary_path = outputs_dir / "cycles_summary.txt"
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("MINING PRODUCTIVITY ANALYSIS - CYCLES SUMMARY\n")
            f.write("=" * 80 + "\n\n")
            
            f.write(f"Equipment: Hitachi EX-5600 Front Shovel\n")
            f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Video Duration: {video_stats['duration_seconds']:.1f} seconds ({video_stats['duration_seconds']/60:.1f} minutes)\n\n")
            
            f.write("PRODUCTIVITY METRICS:\n")
            f.write("-" * 80 + "\n")
            f.write(f"Total Cycles Detected: {metrics.get('cycles_detected', 0)}\n")
            f.write(f"Average Cycle Duration: {metrics.get('avg_cycle_duration_seconds', 0):.1f} seconds\n")
            f.write(f"Std Deviation: {metrics.get('std_cycle_duration_seconds', 0):.1f} seconds\n")
            f.write(f"Min/Max: {metrics.get('min_cycle_duration_seconds', 0):.1f} / {metrics.get('max_cycle_duration_seconds', 0):.1f} seconds\n\n")
            
            f.write(f"Cycles per Hour: {metrics.get('cycles_per_hour', 0):.1f}\n")
            f.write(f"Estimated Tons per Hour: {metrics.get('tons_per_hour', 0):.0f} (assuming 50 tons/cycle)\n\n")
            
            f.write(f"Equipment Uptime: {metrics.get('uptime_percent', 0):.1f}%\n")
            f.write(f"Downtime: {metrics.get('idle_time_percent', 0):.1f}%\n\n")
            
            if cycles:
                f.write("DETAILED CYCLE TIMES (first 10):\n")
                f.write("-" * 80 + "\n")
                f.write("Cycle | Start (s) | End (s) | Duration (s) | Events\n")
                f.write("-" * 80 + "\n")
                for i, c in enumerate(cycles[:10], 1):
                    f.write(f"{i:4d} | {c['start_time']:9.2f} | {c['end_time']:7.2f} | {c['duration']:12.2f} | {c['event_count']:6d}\n")
                f.write("\n")
            
            if bottlenecks:
                f.write("BOTTLENECKS & RECOMMENDATIONS:\n")
                f.write("-" * 80 + "\n")
                for bn in bottlenecks:
                    f.write(f"[{bn['severity'].upper()}] {bn['issue']}\n")
                    f.write(f"  Recommendation: {bn['recommendation']}\n")
                    if 'potential_improvement' in bn:
                        f.write(f"  Potential Gain: {bn['potential_improvement']}\n")
                    f.write("\n")
        
        logger.info(f"✓ Resumen guardado: {summary_path.name}")
        
        # Output 4: Señal de movimiento (para debugging)
        signal_path = outputs_dir / "motion_signal.txt"
        np.savetxt(
            signal_path,
            signal_smooth[:1000],  # Primeros 1000 samples
            fmt='%.6f',
            header='Motion Signal (first 1000 samples)'
        )
        logger.info(f"✓ Señal de movimiento: {signal_path.name}")
        
        logger.info(f"\n✓ Todos los outputs generados en: {outputs_dir}/")
        
    except Exception as e:
        logger.error(f"Error generando outputs: {e}")
        return 1
    
    logger.info("\n" + "=" * 70)
    logger.info("✓ ANÁLISIS COMPLETADO")
    logger.info("=" * 70)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
