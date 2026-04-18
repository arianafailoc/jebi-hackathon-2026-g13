"""
Signal Analysis for Mining Shovel Cycle Detection

Detecta ciclos operativos a partir de la señal de movimiento.
Un ciclo = cargar → girar → descargar → volver
Aproximación: detectar picos significativos en la señal
"""

import numpy as np
from scipy.signal import find_peaks, butter, filtfilt
from scipy.ndimage import label
import logging

logger = logging.getLogger(__name__)


class CycleDetector:
    """
    Detecta ciclos en señal de movimiento de pala minera.
    
    Estrategia:
    1. Normalizar señal
    2. Detectar picos (movimiento activo)
    3. Agrupar picos cercanos en eventos
    4. Estimar duración de ciclos
    5. Estimar productividad
    """
    
    def __init__(self, signal, fps, min_cycle_duration=20, max_cycle_duration=120):
        """
        Args:
            signal: señal de movimiento (ndarray)
            fps: frames por segundo capturados (después de downsample)
            min_cycle_duration: ciclo mínimo esperado en segundos
            max_cycle_duration: ciclo máximo esperado en segundos
        """
        self.signal = np.array(signal, dtype=np.float32)
        self.fps = fps
        self.min_cycle_samples = int(min_cycle_duration * fps)
        self.max_cycle_samples = int(max_cycle_duration * fps)
        
        self.cycles = []
        self.peaks = None
        self.detected_events = []
        
        logger.info(f"CycleDetector init: {len(signal)} samples @ {fps:.2f} fps")
        logger.info(f"Ciclo esperado: {min_cycle_duration}-{max_cycle_duration}s")
    
    def detect_peaks(self, height_percentile=75, distance=None):
        """
        Detecta picos en la señal (actividad operativa).
        
        Args:
            height_percentile: percentil para threshold de altura
            distance: distancia mínima entre picos (en samples)
            
        Returns:
            array de índices de picos
        """
        # Threshold basado en percentil
        threshold = np.percentile(self.signal, height_percentile)
        
        if distance is None:
            # Distancia mínima = 2 segundos entre picos
            distance = int(2 * self.fps)
        
        # Detectar picos
        peaks, properties = find_peaks(
            self.signal,
            height=threshold,
            distance=distance,
            prominence=threshold * 0.3  # Prominencia mínima
        )
        
        self.peaks = peaks
        
        logger.info(f"Detectados {len(peaks)} picos (threshold={threshold:.4f})")
        if len(peaks) > 0:
            logger.info(f"Primeros 5 picos en índices: {peaks[:5]}")
        
        return peaks
    
    def group_events(self, peak_separation_threshold=5):
        """
        Agrupa picos cercanos en eventos únicos.
        Varios picos muy próximos = un evento.
        
        Args:
            peak_separation_threshold: segundos mínimos entre eventos distintos
            
        Returns:
            lista de eventos (tuplas de índices)
        """
        if self.peaks is None:
            raise ValueError("Primero llamar detect_peaks()")
        
        if len(self.peaks) == 0:
            return []
        
        separation_samples = int(peak_separation_threshold * self.fps)
        events = []
        current_event = [self.peaks[0]]
        
        for peak in self.peaks[1:]:
            if peak - current_event[-1] < separation_samples:
                # Pico cercano, agregar al evento actual
                current_event.append(peak)
            else:
                # Pico lejano, terminar evento y empezar uno nuevo
                events.append(tuple(current_event))
                current_event = [peak]
        
        # Agregar último evento
        events.append(tuple(current_event))
        
        self.detected_events = events
        logger.info(f"Agrupados en {len(events)} eventos")
        
        return events
    
    def detect_cycles(self):
        """
        Detecta ciclos a partir de eventos.
        Heurística: buscar patrones repetitivos en la secuencia de eventos.
        
        Para una pala: esperar un patrón de ~4-5 eventos por ciclo
        (carga: picos múltiples, giro, descarga, retorno)
        
        Returns:
            lista de ciclos detectados (tuplas de (inicio, fin) en segundos)
        """
        if not self.detected_events:
            logger.warning("No hay eventos detectados")
            return []
        
        events = self.detected_events
        cycles = []
        
        # Estrategia: en cada ciclo debe haber explosiones de actividad
        # Buscar intervalos grandes entre eventos = fin de ciclo
        
        event_times = np.array([
            (evt[0] + evt[-1]) / 2 for evt in events  # Tiempo central de cada evento
        ]) / self.fps  # Convertir a segundos
        
        event_intervals = np.diff(event_times)
        
        # Threshold para "fin de ciclo" = mucho tiempo sin actividad
        mean_interval = np.mean(event_intervals) if len(event_intervals) > 0 else 0
        std_interval = np.std(event_intervals) if len(event_intervals) > 0 else 0
        
        cycle_boundary_threshold = mean_interval + 2 * std_interval
        
        logger.info(f"Intervalo promedio entre eventos: {mean_interval:.2f}s")
        logger.info(f"Threshold de ciclo: {cycle_boundary_threshold:.2f}s")
        
        # Encontrar boundaries de ciclos
        cycle_boundaries = [0]
        for i, interval in enumerate(event_intervals):
            if interval > cycle_boundary_threshold:
                # Límite de ciclo encontrado
                cycle_boundaries.append(i + 1)
        cycle_boundaries.append(len(events))
        
        # Crear ciclos entre boundaries
        for i in range(len(cycle_boundaries) - 1):
            start_idx = cycle_boundaries[i]
            end_idx = cycle_boundaries[i + 1]
            
            if start_idx < len(events) and end_idx <= len(events):
                start_time = events[start_idx][0] / self.fps
                end_time = events[end_idx - 1][-1] / self.fps
                duration = end_time - start_time
                
                # Validar duración
                if self.min_cycle_samples <= (end_time - start_time) * self.fps <= self.max_cycle_samples:
                    cycles.append({
                        'start_sample': events[start_idx][0],
                        'end_sample': events[end_idx - 1][-1],
                        'start_time': start_time,
                        'end_time': end_time,
                        'duration': duration,
                        'event_count': end_idx - start_idx,
                    })
        
        self.cycles = cycles
        logger.info(f"Detectados {len(cycles)} ciclos")
        
        for i, cycle in enumerate(cycles[:3]):  # Log primeros 3 ciclos
            logger.info(f"  Ciclo {i+1}: {cycle['duration']:.1f}s ({cycle['event_count']} eventos)")
        
        return cycles
    
    def get_cycle_stats(self):
        """Estadísticas de ciclos detectados."""
        if not self.cycles:
            return {
                'total_cycles': 0,
                'cycle_duration_mean': 0,
                'cycle_duration_std': 0,
                'cycles_per_hour': 0,
            }
        
        durations = np.array([c['duration'] for c in self.cycles])
        
        return {
            'total_cycles': len(self.cycles),
            'cycle_duration_mean': float(durations.mean()),
            'cycle_duration_std': float(durations.std()),
            'cycle_duration_min': float(durations.min()),
            'cycle_duration_max': float(durations.max()),
            'cycles_per_hour': float(3600 / durations.mean()) if len(durations) > 0 else 0,
        }


def analyze_signal(signal, fps, min_cycle_duration=20, max_cycle_duration=120):
    """
    Analiza señal y detecta ciclos.
    
    Args:
        signal: señal de movimiento
        fps: frames por segundo
        min_cycle_duration, max_cycle_duration: rango esperado de ciclos
        
    Returns:
        dict con resultados de análisis
    """
    detector = CycleDetector(signal, fps, min_cycle_duration, max_cycle_duration)
    
    # Pipeline de detección
    detector.detect_peaks(height_percentile=70)
    detector.group_events(peak_separation_threshold=3)
    detector.detect_cycles()
    
    stats = detector.get_cycle_stats()
    
    return {
        'detector': detector,
        'cycles': detector.cycles,
        'events': detector.detected_events,
        'peaks': detector.peaks,
        'stats': stats,
    }
