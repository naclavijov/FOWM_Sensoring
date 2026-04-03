"""
FOWM Benchmark - Sensors Module

Consolidates Phase 4 functionality:
- SensorFaultEngine: Main engine for sensor fault injection and management
- Unified visualization (standard + enhanced modes)
- Validators for fault scenarios
"""

from .sensor_fault_engine import SensorFaultEngine
from .visualization_unified import VisualizationUnified
from .validators import ScenarioValidator

__all__ = [
    'SensorFaultEngine',
    'VisualizationUnified',
    'ScenarioValidator',
]
