"""
Configuration Defaults — Default settings for FOWM Benchmark

Provides default values for all configuration parameters.
Can be overridden via config.yaml or environment variables.
"""

from pathlib import Path
from typing import Dict, List


# ============================================================================
# DIRECTORY CONFIGURATION
# ============================================================================

DEFAULT_DIRS = {
    'base_output': Path('./outputs'),
    'perturbations': Path('./outputs/perturbations'),
    'sensor_faults': Path('./outputs/sensor_faults'),
    'visualizations': Path('./outputs/sensor_faults/visualization'),
}


# ============================================================================
# SIMULATION CONFIGURATION
# ============================================================================

SIMULATION_CONFIG = {
    # Phase 3: Perturbations
    'perturbations': {
        'duration_hours': 290,
        'timestep_seconds': 6,
        'transient_skip_steps': 200,
        'parallel': True,
        'num_processes': None,  # None = use CPU count
    },
    
    # Phase 4: Sensor Faults
    'sensor_faults': {
        'parallel': True,
        'num_processes': None,
        'max_scenarios': None,  # None = all
        'max_faults_per_scenario': None,
    },
}


# ============================================================================
# WELL & OPERATING CONDITIONS
# ============================================================================

WELL_CONFIG = {
    'well_name': 'RO-66',
    'well_type': 'subsea_deepwater',
    
    # Operating conditions
    'base_choke_fraction': 0.08,
    'base_wgc_rate_kg_per_day': 165000,
    'base_separator_pressure_pa': 1013250,
    'base_reservoir_pressure_pa': 2.25e7,
    
    # Well parameters
    'bsw_percent': 13.04,
    'alpha_gr': 0.0188,
    'rho_mres': 900,
}


# ============================================================================
# PERTURBATION PHASES (S0-S9)
# ============================================================================

PERTURBATION_SCENARIOS = [
    'S0_Baseline',
    'S1_ChokeStepClose',
    'S2_ChokeStepOpen',
    'S3_ChokeDrift',
    'S4_GLTuneDown',
    'S5_SepPressureUp',
    'S6_ReservoirDrift',
    'S7_BSWIncrease',
    'S8_AlphaGrChange',
    'S9_Combined',
]


# ============================================================================
# SENSOR FAULT CONFIGURATION
# ============================================================================

SENSOR_FAULT_CONFIG = {
    'onset_hour_default': 100,
    'duration_hour_default': 48,
    'severity_levels': ['Mild', 'Moderate', 'Severe'],
}


# ============================================================================
# VISUALIZATION CONFIGURATION
# ============================================================================

VISUALIZATION_CONFIG = {
    'style': 'enhanced',  # 'standard' or 'enhanced'
    'dpi': 100,
    'figsize': (14, 8),
    'font_size': 10,
    'line_width': 1.5,
}


# ============================================================================
# EXECUTION MODES
# ============================================================================

EXECUTION_MODES = {
    'perturbations_only': {
        'description': 'Generate only Phase 3 perturbations (S0-S9)',
        'steps': ['perturbations'],
    },
    'sensor_faults_only': {
        'description': 'Generate only Phase 4 sensor faults (requires existing perturbations)',
        'steps': ['sensor_faults'],
    },
    'full': {
        'description': 'Full pipeline: perturbations → sensor faults → reports',
        'steps': ['perturbations', 'sensor_faults', 'reports'],
    },
}

DEFAULT_MODE = 'full'


# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': None,  # None = console only
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_default_config() -> Dict:
    """
    Get complete default configuration dictionary.
    
    Returns:
        Dictionary with all default settings
    """
    return {
        'directories': DEFAULT_DIRS,
        'simulation': SIMULATION_CONFIG,
        'well': WELL_CONFIG,
        'perturbations': PERTURBATION_SCENARIOS,
        'sensor_faults': SENSOR_FAULT_CONFIG,
        'visualization': VISUALIZATION_CONFIG,
        'logging': LOGGING_CONFIG,
        'execution_mode': DEFAULT_MODE,
    }
