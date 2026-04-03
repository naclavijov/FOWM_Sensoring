"""
FOWM Benchmark - Perturbations Module

Consolidates Phase 3 functionality:
- PerturbationEngine: Main engine for simulating process perturbations (S0-S9)
- Perturbation definitions, visualization, output management
"""

from .perturbation_engine import PerturbationEngine
from .perturbation_definitions import (
    PERTURBATION_SCENARIOS,
    get_scenario_by_name,
    list_all_scenarios,
)

__all__ = [
    'PerturbationEngine',
    'PERTURBATION_SCENARIOS',
    'get_scenario_by_name',
    'list_all_scenarios',
]
