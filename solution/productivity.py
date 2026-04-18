"""
Productivity Analysis for Mining Shovel Operations

Calcula métricas de productividad basadas en ciclos detectados.
Define qué es productividad para una pala minera.
"""

import json
import numpy as np
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


class ProductivityCalculator:
    """
    Calcula métricas de productividad para pala minera.
    
    Métricas:
    - Ciclos detectados
    - Duración promedio de ciclo
    - Ciclos por hora
    - Toneladas por hora (asumiendo carga por ciclo)
    - Uptime (% de tiempo con movimiento)
    - Velocidad promedio del ciclo
    """
    
    def __init__(self, video_duration_seconds, cycles_data, signal_data=None):
        """
        Args:
            video_duration_seconds: duración total del video en segundos
            cycles_data: lista de ciclos detectados
            signal_data: señal de movimiento (para uptime)
        """
        self.video_duration = video_duration_seconds
        self.cycles = cycles_data
        self.signal = signal_data
        
    def calculate_metrics(self, tons_per_cycle=50):
        """
        Calcula métricas de productividad.
        
        Args:
            tons_per_cycle: toneladas que carga la pala por ciclo (asumido)
            
        Returns:
            dict con métricas de productividad
        """
        metrics = {}
        
        # Ciclos
        metrics['cycles_detected'] = len(self.cycles)
        
        if len(self.cycles) > 0:
            durations = np.array([c['duration'] for c in self.cycles])
            
            # Duración de ciclo
            metrics['avg_cycle_duration_seconds'] = float(durations.mean())
            metrics['std_cycle_duration_seconds'] = float(durations.std())
            metrics['min_cycle_duration_seconds'] = float(durations.min())
            metrics['max_cycle_duration_seconds'] = float(durations.max())
            
            # Ciclos por hora (normalizado)
            cycles_per_hour = 3600 / durations.mean()
            metrics['cycles_per_hour'] = float(cycles_per_hour)
            
            # Toneladas por hora
            metrics['tons_per_hour'] = float(cycles_per_hour * tons_per_cycle)
            metrics['assumed_tons_per_cycle'] = tons_per_cycle
            
            # Tiempo total en ciclos
            total_cycle_time = sum(c['duration'] for c in self.cycles)
            metrics['total_cycle_time_seconds'] = float(total_cycle_time)
            
            # Uptime
            if self.video_duration > 0:
                uptime = total_cycle_time / self.video_duration
                metrics['uptime_fraction'] = float(uptime)
                metrics['uptime_percent'] = float(uptime * 100)
            
            # Tiempo ocioso
            idle_time = self.video_duration - total_cycle_time
            metrics['idle_time_seconds'] = float(idle_time)
            metrics['idle_time_percent'] = float((idle_time / self.video_duration * 100) if self.video_duration > 0 else 0)
            
        else:
            logger.warning("No hay ciclos detectados")
            metrics['cycles_detected'] = 0
            metrics['avg_cycle_duration_seconds'] = 0
            metrics['cycles_per_hour'] = 0
            metrics['tons_per_hour'] = 0
            metrics['uptime_percent'] = 0
            metrics['idle_time_percent'] = 100
        
        return metrics
    
    def calculate_uptime(self, threshold=0.001):
        """
        Calcula uptime basado en la señal de movimiento.
        Uptime = % de tiempo con movimiento > threshold.
        
        Args:
            threshold: mínimo valor de señal para contar como "activo"
            
        Returns:
            dict con uptime stats
        """
        if self.signal is None:
            return {'uptime_percent': 0, 'method': 'cycles_based'}
        
        active_frames = np.sum(self.signal > threshold)
        total_frames = len(self.signal)
        
        uptime = active_frames / total_frames if total_frames > 0 else 0
        
        return {
            'uptime_percent': float(uptime * 100),
            'uptime_fraction': float(uptime),
            'active_frames': int(active_frames),
            'total_frames': int(total_frames),
            'method': 'signal_based'
        }
    
    def identify_bottlenecks(self):
        """
        Identifica posibles limitaciones en la productividad.
        
        Returns:
            lista de insights y recomendaciones
        """
        insights = []
        
        if len(self.cycles) == 0:
            insights.append({
                'severity': 'critical',
                'issue': 'No se detectaron ciclos',
                'recommendation': 'Verificar configuración de detección de picos'
            })
            return insights
        
        durations = np.array([c['duration'] for c in self.cycles])
        
        # Variabilidad en ciclos
        coeff_var = durations.std() / durations.mean() if durations.mean() > 0 else 0
        if coeff_var > 0.25:  # >25% de variación
            insights.append({
                'severity': 'high',
                'issue': f'Alta variabilidad en duración de ciclos (CV={coeff_var:.1%})',
                'recommendation': 'Verificar consistencia del operador o condiciones operativas',
                'potential_improvement': f'Reducir variabilidad a ±10% podría mejorar 5-10% productividad'
            })
        
        # Ciclos lentos
        slow_cycles = np.sum(durations > durations.mean() + durations.std())
        if slow_cycles / len(self.cycles) > 0.2:  # >20% ciclos lentos
            slow_pct = slow_cycles / len(self.cycles) * 100
            insights.append({
                'severity': 'medium',
                'issue': f'{slow_pct:.0f}% de ciclos son más lentos que promedio+1std',
                'recommendation': 'Investigar qué causa ciclos lentos (obstáculos, fatiga, carga irregular)',
                'potential_improvement': f'Reducir a promedio: +{(durations.mean() + durations.std() - durations.mean())/durations.mean()*100:.0f}% productividad'
            })
        
        # Downtime
        if self.video_duration > 0:
            active_time = sum(c['duration'] for c in self.cycles)
            downtime_pct = (self.video_duration - active_time) / self.video_duration * 100
            
            if downtime_pct > 20:
                insights.append({
                    'severity': 'high',
                    'issue': f'Alto downtime: {downtime_pct:.0f}% del tiempo sin ciclos',
                    'recommendation': 'Analizar causas de pausa (mantenimiento, cambio de camiones, falta de carga)',
                    'potential_improvement': f'Reducir a 10% downtime: +{(downtime_pct - 10) / (100 - downtime_pct) * 100:.0f}% productividad'
                })
        
        return insights
    
    def generate_report(self, tons_per_cycle=50):
        """
        Genera reporte completo de productividad.
        
        Returns:
            dict con reporte estructura
        """
        metrics = self.calculate_metrics(tons_per_cycle)
        bottlenecks = self.identify_bottlenecks()
        
        # Reporte HTML simple
        html = self._generate_html_report(metrics, bottlenecks)
        
        return {
            'metrics': metrics,
            'bottlenecks': bottlenecks,
            'html': html,
        }
    
    def _generate_html_report(self, metrics, bottlenecks):
        """Genera reporte HTML básico."""
        html = """
        <html>
        <head>
            <meta charset="utf-8">
            <title>Mining Productivity Report - Hitachi EX-5600</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
                h1 { color: #333; border-bottom: 3px solid #0066cc; }
                h2 { color: #0066cc; margin-top: 30px; }
                table { background: white; border-collapse: collapse; width: 100%; margin: 20px 0; }
                th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
                th { background: #0066cc; color: white; }
                .metric-name { font-weight: bold; color: #333; }
                .metric-value { color: #0066cc; font-size: 1.2em; font-weight: bold; }
                .insight { background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 10px 0; }
                .critical { border-left-color: #dc3545; background: #f8d7da; }
                .high { border-left-color: #ffc107; background: #fff3cd; }
                .medium { border-left-color: #17a2b8; background: #d1ecf1; }
                .recommendation { margin-top: 10px; font-size: 0.9em; font-style: italic; }
            </style>
        </head>
        <body>
            <h1>🏗️ Mining Productivity Report</h1>
            <p><strong>Equipment:</strong> Hitachi EX-5600 Front Shovel | <strong>Duration:</strong> {:.1f} minutes</p>
            
            <h2>📊 Productivity Metrics</h2>
            <table>
                <tr>
                    <th>Metric</th>
                    <th>Value</th>
                </tr>
                <tr>
                    <td class="metric-name">Cycles Detected</td>
                    <td class="metric-value">{:.0f}</td>
                </tr>
                <tr>
                    <td class="metric-name">Average Cycle Duration</td>
                    <td class="metric-value">{:.1f} seconds</td>
                </tr>
                <tr>
                    <td class="metric-name">Cycles per Hour</td>
                    <td class="metric-value">{:.1f}</td>
                </tr>
                <tr>
                    <td class="metric-name">Estimated Tons per Hour</td>
                    <td class="metric-value">{:.0f} tons ({} tons/cycle assumed)</td>
                </tr>
                <tr>
                    <td class="metric-name">Equipment Uptime</td>
                    <td class="metric-value">{:.1f}%</td>
                </tr>
                <tr>
                    <td class="metric-name">Downtime</td>
                    <td class="metric-value">{:.1f}%</td>
                </tr>
            </table>
            
            <h2>⚠️ Bottlenecks & Recommendations</h2>
        """.format(
            self.video_duration / 60,
            metrics.get('cycles_detected', 0),
            metrics.get('avg_cycle_duration_seconds', 0),
            metrics.get('cycles_per_hour', 0),
            metrics.get('tons_per_hour', 0),
            metrics.get('assumed_tons_per_cycle', 50),
            metrics.get('uptime_percent', 0),
            metrics.get('idle_time_percent', 0),
        )
        
        for insight in bottlenecks:
            severity_class = insight.get('severity', 'medium')
            html += """
            <div class="insight {severity}">
                <strong>Issue:</strong> {issue}<br>
                <strong>Recommendation:</strong> {recommendation}""".format(
                severity=severity_class,
                issue=insight['issue'],
                recommendation=insight['recommendation']
            )
            
            if 'potential_improvement' in insight:
                html += f"<br><strong>Potential Gain:</strong> {insight['potential_improvement']}"
            
            html += "\n</div>\n"
        
        html += """
            <h2>💡 Next Steps</h2>
            <ul>
                <li>Share these metrics with equipment operator and supervisor</li>
                <li>Investigate the highest severity issues first</li>
                <li>Set targets for cycle time reduction (e.g., -5% = +5% productivity)</li>
                <li>Re-measure after implementing changes</li>
            </ul>
        </body>
        </html>
        """
        
        return html


def calculate_productivity(cycles, video_duration, signal=None, tons_per_cycle=50):
    """
    Calcula productividad a partir de ciclos detectados.
    
    Args:
        cycles: lista de ciclos
        video_duration: duración del video en segundos
        signal: señal de movimiento (opcional)
        tons_per_cycle: toneladas por ciclo asumidas
        
    Returns:
        dict con métricas y recomendaciones
    """
    calc = ProductivityCalculator(video_duration, cycles, signal)
    return calc.generate_report(tons_per_cycle)
