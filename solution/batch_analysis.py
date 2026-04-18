#!/usr/bin/env python3
"""
Batch Analysis Master Script - Mining Productivity 2.0

Procesa múltiples videos y genera reportes consolidados por:
- Día
- Mes
- Año

Uso:
    python batch_analysis.py              # Procesa todos los videos en ./inputs/
    python batch_analysis.py --aggregate  # Solo agrega resultados existentes
"""

import sys
import logging
from pathlib import Path
from batch_processor import BatchProcessor
from results_aggregator import ResultsAggregator

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """
    Ejecuta análisis completo de batch.
    """
    
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    # ========== PASO 1: BATCH PROCESSING ==========
    
    if "--aggregate-only" not in args:
        logger.info("=" * 70)
        logger.info("PASO 1: Procesando videos en lote")
        logger.info("=" * 70)
        
        processor = BatchProcessor(
            inputs_dir="./inputs",
            outputs_dir="./outputs"
        )
        
        # Procesar todos los videos
        processor.process_batch()
        
        # Guardar resultados
        processor.save_results("batch_results.json")
        
        # Mostrar resumen
        summary = processor.generate_summary()
    
    # ========== PASO 2: AGREGACIÓN ==========
    
    logger.info("\n" + "=" * 70)
    logger.info("PASO 2: Agregando resultados por período")
    logger.info("=" * 70)
    
    results_json = Path("./outputs/batch_results.json")
    
    if not results_json.exists():
        logger.error(f"No encontrado: {results_json}")
        logger.error("Ejecuta sin --aggregate-only primero")
        return 1
    
    aggregator = ResultsAggregator(str(results_json))
    aggregator.save_aggregations("./outputs")
    
    # ========== RESUMEN FINAL ==========
    
    logger.info("\n" + "=" * 70)
    logger.info("ARCHIVOS GENERADOS")
    logger.info("=" * 70)
    
    outputs = [
        "batch_results.json",
        "productivity_daily.csv",
        "productivity_daily.json",
        "productivity_monthly.csv",
        "productivity_monthly.json",
        "productivity_yearly.csv",
        "productivity_yearly.json",
    ]
    
    output_dir = Path("./outputs")
    for filename in outputs:
        filepath = output_dir / filename
        if filepath.exists():
            size = filepath.stat().st_size / 1024  # KB
            logger.info(f"✓ {filename} ({size:.1f} KB)")
    
    logger.info("\n" + "=" * 70)
    logger.info("✓ ANÁLISIS COMPLETO")
    logger.info("=" * 70)
    
    print("\n📊 DATOS DISPONIBLES EN ./outputs/:")
    print("  - productivity_daily.csv    → Productividad por DÍA")
    print("  - productivity_monthly.csv  → Productividad por MES")
    print("  - productivity_yearly.csv   → Productividad por AÑO")
    print("\n  Abre los archivos CSV en Excel o Google Sheets para visualizar")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
