"""
FOWM Benchmark - Core Module

Contains fundamental simulator and sensor fault classes:
- FOWMSimulator: The phenomenological offshore well model
- SensorFaultInjector: Sensor fault injection capabilities
"""

from .FOWM_RO66_Refactored import FOWMSimulator
from .sensor_faults import (
    SensorFaultInjector,
    SensorDefinition,
    FaultDefinition,
    FaultType,
    get_standard_sensors,
    get_fault_recommendations,
    get_severity_levels,
    is_valid_combination,
)

__all__ = [
    'FOWMSimulator',
    'SensorFaultInjector',
    'SensorDefinition',
    'FaultDefinition',
    'FaultType',
    'get_standard_sensors',
    'get_fault_recommendations',
    'get_severity_levels',
    'is_valid_combination',
]
