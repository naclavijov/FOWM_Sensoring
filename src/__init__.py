"""
FOWM Benchmark Package

A comprehensive benchmark for oil & gas production simulation:

Phase 3: Process Perturbations (S0-S9)
- Manipulable perturbations (choke control, gas-lift)
- Well parameter variations (reservoir, fluid properties)
- Dynamic system response analysis

Phase 4: Sensor Fault Injection
- Multiple fault types (Freeze, Drift, Bias, Noise, etc.)
- Severity levels and combinations
- IC (Confidence Index) training datasets

Main Components:
    - perturbations.PerturbationEngine: Phase 3 orchestrator
    - sensors.SensorFaultEngine: Phase 4 orchestrator
    - core.FOWMSimulator: Phenomenological well model
    - core.SensorFaultInjector: Fault injection engine

Quick Start:
    from perturbations import PerturbationEngine
    from sensors import SensorFaultEngine
    
    # Phase 3
    pe = PerturbationEngine()
    pe.generate_all_scenarios(parallel=True)
    
    # Phase 4
    se = SensorFaultEngine()
    se.generate_all_faults(parallel=True)

For full orchestration:
    python main.py

See docs/ for detailed documentation.
"""

__version__ = '1.0.0'
__author__ = 'PETROBRAS Confiança em Sensores Project'
__date__ = 'April 2026'


# Import main components for convenience
try:
    from perturbations import PerturbationEngine
    from sensors import SensorFaultEngine
    from core import FOWMSimulator, SensorFaultInjector
except ImportError as e:
    print(f"Warning: Could not import some components: {e}")

__all__ = [
    'PerturbationEngine',
    'SensorFaultEngine',
    'FOWMSimulator',
    'SensorFaultInjector',
]
