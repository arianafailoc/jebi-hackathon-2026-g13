"""
Batch Processor for Mining Productivity 2.0

Procesa múltiples videos de una carpeta y guarda resultados de cada uno.
Luego agregamos por fecha para sacar reportes diarios/mensuales/anuales.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
import sys

# Importar módulos de análisis
from video_processor import process_video_file
from signal_analysis import analyze_signal
from productivity import calculate_productivity

logger = logging.getLogger(__name__)


class BatchProcessor:
    """
    Procesa múltiples archivos de video en lote.
    
    Estructura esperada de inputs:
    ./inputs/
    ├── 2026-04-18_06-00_shovel_left.mp4    (formato: YYYY-MM-DD_HH-MM_camera.mp4)
    ├── 2026-04-18_12-00_shovel_left.mp4
    ├── 2026-04-18_18-00_shovel_left.mp4
    └── ...
    """
    
    def __init__(self, inputs_dir="./inputs", outputs_dir="./outputs"):
        self.inputs_dir = Path(inputs_dir)
        self.outputs_dir = Path(outputs_dir)
        self.results = []
        
    def find_video_files(self):
        """
        Encuentra todos los archivos .mp4 en inputs_dir.
        
        Returns:
            lista de (ruta, timestamp estimado) tuplas
        """
        video_files = []
        
        for mp4_file in sorted(self.inputs_dir.glob("*.mp4")):
            # Intentar extraer timestamp del nombre
            timestamp = self._extract_timestamp_from_filename(mp4_file.name)
            video_files.append((mp4_file, timestamp))
        
        logger.info(f"Encontrados {len(video_files)} archivos de video")
        return video_files
    
    def _extract_timestamp_from_filename(self, filename):
        """
        Extrae timestamp del nombre de archivo.
        
        Formatos soportados:
        - 2026-04-18_06-00_shovel_left.mp4  → 2026-04-18 06:00
        - 2026-04-18T06-00_shovel_left.mp4  → 2026-04-18 06:00
        - shovel_left_2026-04-18_06-00.mp4  → 2026-04-18 06:00
        
        Si no se encuentra timestamp, usa hora de creación del archivo.
        """
        import re
        
        # Patrón: YYYY-MM-DD y HH-MM
        patterns = [
            r'(\d{4})-(\d{2})-(\d{2})[_T](\d{2})-(\d{2})',  # 2026-04-18_06-00
            r'(\d{4})(\d{2})(\d{2})[_T](\d{2})(\d{2})',      # 20260418_0600
        ]
        
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                groups = match.groups()
                if len(groups) == 5:
                    year, month, day, hour, minute = groups
                    try:
                        dt = datetime(int(year), int(month), int(day), 
                                     int(hour), int(minute))
                        return dt
                    except ValueError:
                        continue
        
        # Si no se encuentra, retornar None (se usará fecha del sistema)
        logger.warning(f"No se pudo extraer timestamp de: {filename}")
        return None
    
    def process_single_video(self, video_path, timestamp=None):
        """
        Procesa un único video.
        
        Args:
            video_path: ruta al archivo .mp4
            timestamp: datetime del video (si None, usa actual)
            
        Returns:
            dict con resultados del análisis
        """
        logger.info(f"\nProcesando: {video_path.name}")
        
        try:
            # Procesar video
            video_result = process_video_file(str(video_path))
            signal_smooth = video_result['signal_smooth']
            fps = video_result['fps']
            video_stats = video_result['stats']
            
            # Detectar ciclos
            analysis = analyze_signal(signal_smooth, fps)
            cycles = analysis['cycles']
            cycle_stats = analysis['stats']
            
            # Calcular productividad
            video_duration = video_stats['duration_seconds']
            productivity = calculate_productivity(cycles, video_duration)
            metrics = productivity['metrics']
            
            # Construir resultado
            result = {
                'filename': video_path.name,
                'filepath': str(video_path),
                'timestamp': timestamp.isoformat() if timestamp else datetime.now().isoformat(),
                'duration_seconds': video_duration,
                'cycles_detected': cycle_stats['total_cycles'],
                'cycles_per_hour': cycle_stats['cycles_per_hour'],
                'tons_per_hour': metrics.get('tons_per_hour', 0),
                'uptime_percent': metrics.get('uptime_percent', 0),
                'downtime_percent': metrics.get('idle_time_percent', 0),
                'avg_cycle_duration': cycle_stats['cycle_duration_mean'],
                'status': 'success'
            }
            
            logger.info(f"✓ {cycle_stats['total_cycles']} ciclos, {cycle_stats['cycles_per_hour']:.1f} ciclos/hora")
            
            return result
        
        except Exception as e:
            logger.error(f"✗ Error procesando {video_path.name}: {e}")
            return {
                'filename': video_path.name,
                'filepath': str(video_path),
                'timestamp': timestamp.isoformat() if timestamp else datetime.now().isoformat(),
                'status': 'error',
                'error': str(e)
            }
    
    def process_batch(self):
        """
        Procesa todos los videos encontrados.
        
        Returns:
            lista de resultados
        """
        logger.info("=" * 70)
        logger.info("BATCH PROCESSING - Mining Productivity 2.0")
        logger.info("=" * 70)
        
        video_files = self.find_video_files()
        
        if not video_files:
            logger.warning("No hay archivos .mp4 en ./inputs/")
            return []
        
        results = []
        for video_path, timestamp in video_files:
            result = self.process_single_video(video_path, timestamp)
            results.append(result)
            self.results.append(result)
        
        return results
    
    def save_results(self, filename="batch_results.json"):
        """
        Guarda todos los resultados en JSON.
        
        Args:
            filename: nombre del archivo de salida
        """
        output_path = self.outputs_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✓ Resultados guardados: {output_path}")
        return output_path
    
    def generate_summary(self):
        """
        Genera resumen de batch processing.
        
        Returns:
            dict con estadísticas
        """
        successful = [r for r in self.results if r.get('status') == 'success']
        failed = [r for r in self.results if r.get('status') == 'error']
        
        summary = {
            'total_videos': len(self.results),
            'successful': len(successful),
            'failed': len(failed),
            'total_cycles': sum(r.get('cycles_detected', 0) for r in successful),
            'average_cycles_per_hour': (
                sum(r.get('cycles_per_hour', 0) for r in successful) / len(successful)
                if successful else 0
            ),
            'average_tons_per_hour': (
                sum(r.get('tons_per_hour', 0) for r in successful) / len(successful)
                if successful else 0
            ),
            'average_uptime_percent': (
                sum(r.get('uptime_percent', 0) for r in successful) / len(successful)
                if successful else 0
            ),
        }
        
        logger.info("\n" + "=" * 70)
        logger.info("RESUMEN BATCH")
        logger.info("=" * 70)
        logger.info(f"Total procesados: {summary['total_videos']}")
        logger.info(f"Exitosos: {summary['successful']}")
        logger.info(f"Con error: {summary['failed']}")
        logger.info(f"Total ciclos: {summary['total_cycles']}")
        logger.info(f"Promedio ciclos/hora: {summary['average_cycles_per_hour']:.1f}")
        logger.info(f"Promedio toneladas/hora: {summary['average_tons_per_hour']:.0f}")
        logger.info(f"Promedio uptime: {summary['average_uptime_percent']:.1f}%")
        
        return summary


def run_batch_processing():
    """
    Ejecuta procesamiento por lotes.
    """
    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Procesar lote
    processor = BatchProcessor()
    processor.process_batch()
    processor.save_results()
    summary = processor.generate_summary()
    
    return summary


if __name__ == "__main__":
    run_batch_processing()
