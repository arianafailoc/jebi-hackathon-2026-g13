"""
Results Aggregator for Mining Productivity 2.0

Toma resultados de múltiples videos y los agrega por:
- Día
- Mes
- Año

Genera reportes consolidados con estadísticas.
"""

import json
import pandas as pd
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ResultsAggregator:
    """
    Agrega resultados de análisis de múltiples videos por período.
    """
    
    def __init__(self, results_json_path="./outputs/batch_results.json"):
        """
        Args:
            results_json_path: ruta al archivo batch_results.json
        """
        self.results_path = Path(results_json_path)
        self.df = None
        self.load_results()
    
    def load_results(self):
        """
        Carga resultados desde JSON y los convierte a DataFrame.
        """
        if not self.results_path.exists():
            logger.error(f"Archivo no encontrado: {self.results_path}")
            return
        
        with open(self.results_path, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        # Filtrar solo resultados exitosos
        successful = [r for r in results if r.get('status') == 'success']
        
        # Convertir a DataFrame
        self.df = pd.DataFrame(successful)
        
        # Convertir timestamp a datetime
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        
        logger.info(f"Cargados {len(self.df)} resultados exitosos")
    
    def aggregate_by_day(self):
        """
        Agrega resultados por día.
        
        Returns:
            DataFrame con agregaciones diarias
        """
        if self.df is None or len(self.df) == 0:
            return None
        
        # Agrupar por fecha (sin hora)
        self.df['date'] = self.df['timestamp'].dt.date
        
        daily = self.df.groupby('date').agg({
            'cycles_detected': 'sum',
            'cycles_per_hour': 'mean',
            'tons_per_hour': 'mean',
            'uptime_percent': 'mean',
            'downtime_percent': 'mean',
            'avg_cycle_duration': 'mean',
            'filename': 'count'  # Número de videos analizados
        }).rename(columns={'filename': 'videos_count'})
        
        daily = daily.reset_index()
        daily.columns = ['Fecha', 'Ciclos_Total', 'Ciclos_Promedio_Hora', 
                        'Toneladas_Promedio_Hora', 'Uptime_%', 'Downtime_%', 
                        'Duracion_Ciclo_Promedio', 'Videos_Analizados']
        
        logger.info(f"Agregados {len(daily)} días")
        return daily
    
    def aggregate_by_month(self):
        """
        Agrega resultados por mes.
        
        Returns:
            DataFrame con agregaciones mensuales
        """
        if self.df is None or len(self.df) == 0:
            return None
        
        # Agrupar por año-mes
        self.df['year_month'] = self.df['timestamp'].dt.to_period('M')
        
        monthly = self.df.groupby('year_month').agg({
            'cycles_detected': 'sum',
            'cycles_per_hour': 'mean',
            'tons_per_hour': 'mean',
            'uptime_percent': 'mean',
            'downtime_percent': 'mean',
            'avg_cycle_duration': 'mean',
            'filename': 'count'
        }).rename(columns={'filename': 'videos_count'})
        
        monthly = monthly.reset_index()
        monthly.columns = ['Periodo', 'Ciclos_Total', 'Ciclos_Promedio_Hora',
                          'Toneladas_Promedio_Hora', 'Uptime_%', 'Downtime_%',
                          'Duracion_Ciclo_Promedio', 'Videos_Analizados']
        
        logger.info(f"Agregados {len(monthly)} meses")
        return monthly
    
    def aggregate_by_year(self):
        """
        Agrega resultados por año.
        
        Returns:
            DataFrame con agregaciones anuales
        """
        if self.df is None or len(self.df) == 0:
            return None
        
        # Agrupar por año
        self.df['year'] = self.df['timestamp'].dt.year
        
        yearly = self.df.groupby('year').agg({
            'cycles_detected': 'sum',
            'cycles_per_hour': 'mean',
            'tons_per_hour': 'mean',
            'uptime_percent': 'mean',
            'downtime_percent': 'mean',
            'avg_cycle_duration': 'mean',
            'filename': 'count'
        }).rename(columns={'filename': 'videos_count'})
        
        yearly = yearly.reset_index()
        yearly.columns = ['Año', 'Ciclos_Total', 'Ciclos_Promedio_Hora',
                         'Toneladas_Promedio_Hora', 'Uptime_%', 'Downtime_%',
                         'Duracion_Ciclo_Promedio', 'Videos_Analizados']
        
        logger.info(f"Agregados {len(yearly)} años")
        return yearly
    
    def save_aggregations(self, output_dir="./outputs"):
        """
        Guarda todas las agregaciones en archivos CSV y JSON.
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Agregaciones
        daily = self.aggregate_by_day()
        monthly = self.aggregate_by_month()
        yearly = self.aggregate_by_year()
        
        # Guardar CSV
        if daily is not None:
            daily_path = output_dir / "productivity_daily.csv"
            daily.to_csv(daily_path, index=False, encoding='utf-8')
            logger.info(f"✓ Guardado: {daily_path}")
        
        if monthly is not None:
            monthly_path = output_dir / "productivity_monthly.csv"
            monthly.to_csv(monthly_path, index=False, encoding='utf-8')
            logger.info(f"✓ Guardado: {monthly_path}")
        
        if yearly is not None:
            yearly_path = output_dir / "productivity_yearly.csv"
            yearly.to_csv(yearly_path, index=False, encoding='utf-8')
            logger.info(f"✓ Guardado: {yearly_path}")
        
        # Guardar JSON también
        if daily is not None:
            daily_json = output_dir / "productivity_daily.json"
            daily.to_json(daily_json, orient='records', force_ascii=False, indent=2)
        
        if monthly is not None:
            monthly_json = output_dir / "productivity_monthly.json"
            monthly.to_json(monthly_json, orient='records', force_ascii=False, indent=2)
        
        if yearly is not None:
            yearly_json = output_dir / "productivity_yearly.json"
            yearly.to_json(yearly_json, orient='records', force_ascii=False, indent=2)
        
        logger.info("\n✓ Todas las agregaciones guardadas")


def generate_reports(results_json_path="./outputs/batch_results.json", 
                    output_dir="./outputs"):
    """
    Genera reportes consolidados por día, mes y año.
    
    Args:
        results_json_path: ruta al batch_results.json
        output_dir: directorio de salida
    """
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info("=" * 70)
    logger.info("Generando reportes consolidados")
    logger.info("=" * 70)
    
    aggregator = ResultsAggregator(results_json_path)
    aggregator.save_aggregations(output_dir)
    
    # Mostrar vista previa
    print("\n" + "=" * 70)
    print("VISTA PREVIA - DATOS DIARIOS")
    print("=" * 70)
    daily = aggregator.aggregate_by_day()
    if daily is not None:
        print(daily.to_string(index=False))
    
    print("\n" + "=" * 70)
    print("VISTA PREVIA - DATOS MENSUALES")
    print("=" * 70)
    monthly = aggregator.aggregate_by_month()
    if monthly is not None:
        print(monthly.to_string(index=False))
    
    print("\n" + "=" * 70)
    print("VISTA PREVIA - DATOS ANUALES")
    print("=" * 70)
    yearly = aggregator.aggregate_by_year()
    if yearly is not None:
        print(yearly.to_string(index=False))


if __name__ == "__main__":
    generate_reports()
