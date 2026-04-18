"""
Video Processor for Mining Shovel Productivity Analysis

Detecta movimiento en video usando frame differencing.
Convierte video en señal 1D de actividad que puede ser analizada
para detectar ciclos operativos.
"""

import cv2
import numpy as np
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class VideoProcessor:
    """
    Procesa video de pala minera y extrae señal de movimiento.
    
    Estrategia:
    1. Leer frames del video
    2. Convertir a escala de grises y redimensionar (velocidad)
    3. Calcular diferencia entre frames consecutivos
    4. Suavizar y normalizar la señal
    """
    
    def __init__(self, video_path, frame_skip=1, resize_scale=0.3):
        """
        Args:
            video_path: ruta al archivo MP4
            frame_skip: procesar cada N frames (para velocidad)
            resize_scale: escala de redimensión (0.3 = 30% del original)
        """
        self.video_path = str(video_path)
        self.frame_skip = frame_skip
        self.resize_scale = resize_scale
        self.fps = None
        self.motion_signal = None
        self.frame_count = 0
        
    def extract_motion_signal(self):
        """
        Extrae señal de movimiento del video.
        
        Returns:
            tuple: (motion_signal: ndarray, fps: float, frame_count: int)
        """
        logger.info(f"Procesando video: {self.video_path}")
        
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise IOError(f"No se puede abrir video: {self.video_path}")
        
        self.fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        logger.info(f"FPS: {self.fps}, Total frames: {total_frames}")
        
        motion_values = []
        prev_frame = None
        frame_idx = 0
        processed_frames = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Procesar cada N frames
            if frame_idx % self.frame_skip == 0:
                # Convertir a escala de grises y redimensionar
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.resize(gray, None, fx=self.resize_scale, fy=self.resize_scale)
                
                # Calcular diferencia con frame anterior
                if prev_frame is not None:
                    # Diferencia absoluta
                    diff = cv2.absdiff(prev_frame, gray)
                    
                    # Movimiento = cantidad de píxeles que cambiaron significativamente
                    # Threshold para ignorar ruido pequeño
                    _, thresh = cv2.threshold(diff, 10, 255, cv2.THRESH_BINARY)
                    motion = np.sum(thresh) / 255.0  # Píxeles activos
                    
                    # Normalizar por área de imagen
                    area = gray.shape[0] * gray.shape[1]
                    motion_normalized = motion / area
                    
                    motion_values.append(motion_normalized)
                
                prev_frame = gray.copy()
                processed_frames += 1
                
                if processed_frames % 100 == 0:
                    logger.debug(f"Procesados {processed_frames} frames")
            
            frame_idx += 1
        
        cap.release()
        
        self.motion_signal = np.array(motion_values, dtype=np.float32)
        self.frame_count = len(motion_values)
        
        logger.info(f"Señal extraída: {len(motion_values)} muestras")
        logger.info(f"Rango de movimiento: [{self.motion_signal.min():.4f}, {self.motion_signal.max():.4f}]")
        
        return self.motion_signal, self.fps, self.frame_count
    
    def smooth_signal(self, window_size=15):
        """
        Suaviza la señal de movimiento usando media móvil.
        Reduce ruido de corto plazo sin perder cambios significativos.
        
        Args:
            window_size: tamaño de ventana para suavizado
            
        Returns:
            ndarray: señal suavizada
        """
        if self.motion_signal is None:
            raise ValueError("Primero llamar extract_motion_signal()")
        
        # Media móvil simple
        kernel = np.ones(window_size) / window_size
        smoothed = np.convolve(self.motion_signal, kernel, mode='same')
        
        logger.info(f"Señal suavizada (ventana={window_size})")
        
        return smoothed
    
    def get_signal_stats(self):
        """Retorna estadísticas útiles de la señal."""
        if self.motion_signal is None:
            raise ValueError("Primero llamar extract_motion_signal()")
        
        return {
            'samples': len(self.motion_signal),
            'fps': self.fps,
            'duration_seconds': len(self.motion_signal) / self.fps if self.fps else 0,
            'mean': float(self.motion_signal.mean()),
            'std': float(self.motion_signal.std()),
            'min': float(self.motion_signal.min()),
            'max': float(self.motion_signal.max()),
        }


def process_video_file(video_path, output_signal=False):
    """
    Procesa un archivo de video y retorna señal de movimiento.
    
    Args:
        video_path: ruta al video
        output_signal: si True, retorna la señal sin suavizar
        
    Returns:
        dict con señal, fps, duración, stats
    """
    processor = VideoProcessor(video_path)
    signal, fps, frame_count = processor.extract_motion_signal()
    smoothed = processor.smooth_signal(window_size=15)
    stats = processor.get_signal_stats()
    
    return {
        'signal_raw': signal if output_signal else None,
        'signal_smooth': smoothed,
        'fps': fps,
        'frame_count': frame_count,
        'stats': stats,
        'processor': processor
    }
