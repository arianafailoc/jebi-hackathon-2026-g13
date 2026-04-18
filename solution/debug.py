#!/usr/bin/env python3
"""
Mining Productivity 2.0 - Debug & Experimentation Script

Usa este script para:
1. Probar diferentes parámetros rápidamente
2. Visualizar señales y ciclos
3. Validar detección antes de producción
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt

# Importar módulos
sys.path.insert(0, str(Path(__file__).parent))
from video_processor import process_video_file
from signal_analysis import analyze_signal
from productivity import calculate_productivity

def debug_pipeline(video_path, output_dir="debug_output"):
    """
    Ejecuta pipeline completo con debugging.
    Genera gráficos de señal y ciclos detectados.
    """
    
    print("=" * 70)
    print("DEBUGGING: Mining Productivity Analysis")
    print("=" * 70)
    
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    # ========== PASO 1: VIDEO ==========
    print("\n[1/3] Procesando video...")
    video_result = process_video_file(video_path, output_signal=True)
    
    signal_raw = video_result['signal_raw']
    signal_smooth = video_result['signal_smooth']
    fps = video_result['fps']
    video_stats = video_result['stats']
    
    print(f"  Duration: {video_stats['duration_seconds']:.1f}s")
    print(f"  Frames: {video_result['frame_count']}")
    print(f"  Raw signal range: [{signal_raw.min():.4f}, {signal_raw.max():.4f}]")
    print(f"  Smoothed range: [{signal_smooth.min():.4f}, {signal_smooth.max():.4f}]")
    
    # ========== PASO 2: ANÁLISIS ==========
    print("\n[2/3] Detectando ciclos...")
    analysis = analyze_signal(signal_smooth, fps)
    
    cycles = analysis['cycles']
    stats = analysis['stats']
    peaks = analysis['peaks']
    
    print(f"  Ciclos detectados: {len(cycles)}")
    if len(cycles) > 0:
        print(f"  Duración promedio: {stats['cycle_duration_mean']:.1f}s")
        print(f"  Ciclos/hora: {stats['cycles_per_hour']:.1f}")
    
    # ========== PASO 3: PRODUCTIVIDAD ==========
    print("\n[3/3] Calculando productividad...")
    productivity = calculate_productivity(cycles, video_stats['duration_seconds'])
    metrics = productivity['metrics']
    
    print(f"  Toneladas/hora: {metrics.get('tons_per_hour', 0):.0f}")
    print(f"  Uptime: {metrics.get('uptime_percent', 0):.1f}%")
    
    # ========== GRÁFICOS ==========
    print("\n[4/4] Generando gráficos...")
    
    # Crear figura con múltiples subplots
    fig, axes = plt.subplots(3, 1, figsize=(14, 10))
    fig.suptitle('Mining Productivity 2.0 - Debug Analysis', fontsize=16, fontweight='bold')
    
    time_array = np.arange(len(signal_raw)) / fps
    
    # Subplot 1: Raw vs Smoothed Signal
    ax = axes[0]
    ax.plot(time_array, signal_raw, alpha=0.5, label='Raw Signal', linewidth=0.5)
    ax.plot(time_array, signal_smooth, label='Smoothed Signal', linewidth=1.5, color='blue')
    ax.set_ylabel('Motion Intensity')
    ax.set_title('Video Motion Detection')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Subplot 2: Signal + Peaks
    ax = axes[1]
    ax.plot(time_array, signal_smooth, label='Signal', linewidth=1, color='blue')
    
    # Marcar picos detectados
    if peaks is not None and len(peaks) > 0:
        peaks_time = peaks / fps
        peaks_height = signal_smooth[peaks]
        ax.scatter(peaks_time, peaks_height, color='red', s=50, marker='^', label=f'Peaks ({len(peaks)})', zorder=5)
    
    ax.set_ylabel('Motion Intensity')
    ax.set_title(f'Peak Detection ({len(peaks) if peaks is not None else 0} peaks found)')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Subplot 3: Detected Cycles
    ax = axes[2]
    
    # Dibujar barras de ciclos
    for i, cycle in enumerate(cycles):
        start = cycle['start_time']
        end = cycle['end_time']
        duration = cycle['duration']
        
        color = plt.cm.viridis(i / max(len(cycles), 1))
        ax.barh(i, duration, left=start, height=0.8, color=color, edgecolor='black', linewidth=0.5)
        
        # Label con duración
        mid = start + duration / 2
        ax.text(mid, i, f"{duration:.1f}s", va='center', ha='center', fontsize=8, fontweight='bold')
    
    ax.set_xlabel('Time (seconds)')
    ax.set_ylabel(f'Cycle #{i+1 if len(cycles) > 0 else 0}')
    ax.set_title(f'Detected Cycles ({len(cycles)} cycles, avg {stats["cycle_duration_mean"]:.1f}s)')
    ax.set_xlim(0, video_stats['duration_seconds'])
    
    plt.tight_layout()
    
    plot_path = output_dir / "analysis.png"
    plt.savefig(plot_path, dpi=100, bbox_inches='tight')
    print(f"✓ Gráfico guardado: {plot_path}")
    
    # ========== REPORTE DE PARÁMETROS ==========
    print("\n" + "=" * 70)
    print("RESUMEN DE PARÁMETROS USADOS")
    print("=" * 70)
    
    param_report = f"""
Detección de Video:
  - Frame skip: 1
  - Resize scale: 0.3
  - Suavizado (window size): 15

Detección de Picos:
  - Height percentile: 70
  - Distance (fps): 2
  
Detección de Ciclos:
  - Min cycle duration: 20s
  - Max cycle duration: 120s
  - Peak separation threshold: 5s

Resultados:
  - Ciclos detectados: {len(cycles)}
  - Duración promedio: {stats['cycle_duration_mean']:.2f}s ± {stats['cycle_duration_std']:.2f}s
  - Ciclos/hora: {stats['cycles_per_hour']:.2f}
  - Toneladas/hora (50 ton/ciclo): {metrics.get('tons_per_hour', 0):.0f}
  - Uptime: {metrics.get('uptime_percent', 0):.1f}%
"""
    
    print(param_report)
    
    # Guardar reporte
    report_path = output_dir / "debug_report.txt"
    with open(report_path, 'w') as f:
        f.write(param_report)
    print(f"\n✓ Reporte guardado: {report_path}")
    
    return {
        'signal': signal_smooth,
        'cycles': cycles,
        'stats': stats,
        'metrics': metrics,
        'fps': fps,
    }


def test_parameters(video_path, param_variations):
    """
    Prueba múltiples combinaciones de parámetros.
    Útil para encontrar valores óptimos.
    
    Ejemplo:
    variations = {
        'height_percentile': [60, 70, 80],
        'peak_separation': [2, 3, 5]
    }
    """
    
    print("\n" + "=" * 70)
    print("TESTING PARAMETER VARIATIONS")
    print("=" * 70)
    
    # Procesar video una sola vez
    video_result = process_video_file(video_path)
    signal_smooth = video_result['signal_smooth']
    fps = video_result['fps']
    
    # Tabla de resultados
    results = []
    
    for height_pct in param_variations.get('height_percentile', [70]):
        for peak_sep in param_variations.get('peak_separation', [3]):
            try:
                # Crear detector con parámetros
                from signal_analysis import CycleDetector
                detector = CycleDetector(signal_smooth, fps)
                detector.detect_peaks(height_percentile=height_pct)
                detector.group_events(peak_separation_threshold=peak_sep)
                detector.detect_cycles()
                
                stats = detector.get_cycle_stats()
                
                results.append({
                    'height_pct': height_pct,
                    'peak_sep': peak_sep,
                    'cycles': stats['total_cycles'],
                    'avg_duration': stats['cycle_duration_mean'],
                    'cycles_per_hour': stats['cycles_per_hour'],
                })
            except Exception as e:
                print(f"Error with height_pct={height_pct}, peak_sep={peak_sep}: {e}")
    
    # Imprimir tabla
    print(f"\n{'Height%':>10} {'PeakSep':>10} {'Cycles':>10} {'AvgDur':>10} {'Cycles/h':>10}")
    print("-" * 50)
    for r in results:
        print(f"{r['height_pct']:>10} {r['peak_sep']:>10} {r['cycles']:>10} {r['avg_duration']:>10.2f} {r['cycles_per_hour']:>10.2f}")
    
    print("\nℹ️ Use los parámetros que den resultados más razonables")
    print("   (ciclos claramente definidos, duración consistente)")


if __name__ == "__main__":
    
    video_file = Path("./inputs/shovel_left.mp4")
    
    if not video_file.exists():
        print(f"❌ Video no encontrado: {video_file}")
        print("Coloca los archivos en ./inputs/")
        sys.exit(1)
    
    # Mode 1: Full debug analysis
    if len(sys.argv) < 2 or sys.argv[1] == "debug":
        print("Modo: Debug completo")
        debug_pipeline(str(video_file))
    
    # Mode 2: Parameter testing
    elif sys.argv[1] == "tune":
        print("Modo: Tuning de parámetros")
        test_parameters(str(video_file), {
            'height_percentile': [60, 65, 70, 75, 80],
            'peak_separation': [2, 3, 4, 5]
        })
    
    else:
        print("Uso:")
        print("  python debug.py debug      # Análisis completo con gráficos")
        print("  python debug.py tune       # Probar diferentes parámetros")
