"""
IMU Data Processor for Mining Shovel

Procesa datos del acelerómetro e IMU para detectar ciclos operativos
y correlacionar con análisis de video.
"""

import pandas as pd
import numpy as np
from scipy.signal import find_peaks
import logging

logger = logging.getLogger(__name__)


class IMUProcessor:
    """
    Procesa datos de IMU (acelerómetro, giroscopio).
    
    Los datos IMU de una pala minera pueden mostrar:
    - Aceleración: cambios en velocidad del movimiento
    - Giroscopio: rotación de la estructura
    
    Estos movimientos correlacionan con ciclos operativos.
    """
    
    def __init__(self, csv_path):
        """
        Args:
            csv_path: ruta al archivo imu_data.csv
        """
        self.csv_path = str(csv_path)
        self.df = None
        self.timestamps = None
        self.acceleration_magnitude = None
        
    def load_data(self):
        """
        Carga datos IMU del CSV.
        Intenta detectar estructura automáticamente.
        
        Returns:
            DataFrame con datos
        """
        logger.info(f"Cargando datos IMU: {self.csv_path}")
        
        try:
            # Intentar cargar con diferentes delimitadores
            for sep in [',', ';', '\t', ' ']:
                try:
                    df = pd.read_csv(self.csv_path, sep=sep)
                    if len(df) > 0 and len(df.columns) > 1:
                        self.df = df
                        logger.info(f"CSV cargado con separador '{sep}'")
                        logger.info(f"Shape: {df.shape}")
                        logger.info(f"Columnas: {list(df.columns)[:10]}")
                        return df
                except:
                    continue
            
            raise IOError(f"No se puede parsear CSV: {self.csv_path}")
        
        except Exception as e:
            logger.error(f"Error al cargar IMU: {e}")
            raise
    
    def extract_acceleration(self):
        """
        Extrae magnitud de aceleración de los datos IMU.
        Busca columnas como "ax", "ay", "az", "accel_x", etc.
        
        Returns:
            tupla (timestamps, acceleration_magnitude)
        """
        if self.df is None:
            raise ValueError("Primero llamar load_data()")
        
        df = self.df
        
        # Intentar encontrar columnas de aceleración
        accel_cols = []
        for col in df.columns:
            if 'acc' in col.lower() and any(x in col.lower() for x in ['x', 'y', 'z', '_x', '_y', '_z']):
                accel_cols.append(col)
        
        if len(accel_cols) < 3:
            # Intento alternativo: primeras 3 columnas numérico
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if len(numeric_cols) >= 3:
                accel_cols = numeric_cols[:3]
                logger.warning(f"No se encontraron columnas de aceleración, usando: {accel_cols}")
        
        if len(accel_cols) < 3:
            logger.warning("No hay suficientes columnas de aceleración")
            return None, None
        
        # Calcular magnitud
        accel_data = df[accel_cols[:3]].values
        magnitude = np.linalg.norm(accel_data, axis=1)
        
        # Timestamp
        timestamp_col = None
        for col in df.columns:
            if 'time' in col.lower() or 'timestamp' in col.lower():
                timestamp_col = col
                break
        
        if timestamp_col:
            timestamps = df[timestamp_col].values
        else:
            # Asumir muestreo regular a 100 Hz
            sampling_rate = 100
            timestamps = np.arange(len(magnitude)) / sampling_rate
        
        self.acceleration_magnitude = magnitude
        self.timestamps = timestamps
        
        logger.info(f"Aceleración extraída: {len(magnitude)} muestras")
        logger.info(f"Magnitud range: [{magnitude.min():.2f}, {magnitude.max():.2f}]")
        
        return timestamps, magnitude
    
    def detect_motion_events(self, threshold_percentile=75):
        """
        Detecta eventos de movimiento en datos IMU.
        
        Args:
            threshold_percentile: percentil para threshold
            
        Returns:
            array de índices de eventos
        """
        if self.acceleration_magnitude is None:
            raise ValueError("Primero llamar extract_acceleration()")
        
        magnitude = self.acceleration_magnitude
        threshold = np.percentile(magnitude, threshold_percentile)
        
        # Detectar picos
        peaks, _ = find_peaks(magnitude, height=threshold, distance=50)
        
        logger.info(f"Eventos IMU detectados: {len(peaks)}")
        
        return peaks
    
    def get_stats(self):
        """Retorna estadísticas de IMU."""
        if self.acceleration_magnitude is None:
            return {}
        
        return {
            'samples': len(self.acceleration_magnitude),
            'duration_seconds': float(self.timestamps[-1]) if len(self.timestamps) > 0 else 0,
            'accel_mean': float(self.acceleration_magnitude.mean()),
            'accel_std': float(self.acceleration_magnitude.std()),
            'accel_min': float(self.acceleration_magnitude.min()),
            'accel_max': float(self.acceleration_magnitude.max()),
        }


def process_imu_file(imu_path):
    """
    Procesa archivo IMU.
    
    Args:
        imu_path: ruta a imu_data.csv
        
    Returns:
        dict con datos procesados
    """
    try:
        processor = IMUProcessor(imu_path)
        processor.load_data()
        timestamps, magnitude = processor.extract_acceleration()
        
        if magnitude is not None:
            peaks = processor.detect_motion_events()
            stats = processor.get_stats()
            
            return {
                'timestamps': timestamps,
                'acceleration_magnitude': magnitude,
                'peaks': peaks,
                'stats': stats,
                'processor': processor,
                'success': True,
            }
        else:
            logger.warning("No se pudo extraer aceleración")
            return {'success': False, 'error': 'No acceleration data found'}
    
    except Exception as e:
        logger.error(f"Error procesando IMU: {e}")
        return {'success': False, 'error': str(e)}
