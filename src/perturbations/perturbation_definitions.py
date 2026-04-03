"""
Perturbation Scenario Definitions — All 10 scenarios (S0-S9)

Defines:
- PERTURBATION_SCENARIOS: Dictionary of all scenarios
- Helper functions to access scenario information
"""

from dataclasses import dataclass
from typing import Dict, Optional, List


@dataclass
class PerturbationScenario:
    """Defines a single perturbation scenario."""
    
    name: str                           # S0_Baseline, S1_ChokeStepClose, etc
    description: str                    # Human-readable description
    manipulable_params: Optional[Dict] = None  # Operational parameters (e.g., choke)
    well_params: Optional[Dict] = None        # Geological parameters (e.g., reservoir)
    
    def __repr__(self) -> str:
        return f"{self.name}: {self.description}"
    
    def __str__(self) -> str:
        return self.name


# ============================================================================
# SCENARIO DEFINITIONS (S0-S9)
# ============================================================================

PERTURBATION_SCENARIOS = {
    # ========================================================================
    # SCENARIO 0: Baseline (No Perturbations)
    # ========================================================================
    'S0_Baseline': PerturbationScenario(
        name='S0_Baseline',
        description='Stable baseline at constant 8% choke (no perturbations)',
        manipulable_params={},
        well_params={},
    ),
    
    # ========================================================================
    # MANIPULABLE PERTURBATIONS (Operational Control)
    # ========================================================================
    
    'S1_ChokeStepClose': PerturbationScenario(
        name='S1_ChokeStepClose',
        description='Abrupt 15% choke closure at t=72h, 48h duration',
        manipulable_params={
            'choke_step': {
                'magnitude': -0.15,     # Close by 15% of current value
                'onset_hour': 72,
                'duration_hour': 48,
            }
        },
        well_params={},
    ),
    
    'S2_ChokeStepOpen': PerturbationScenario(
        name='S2_ChokeStepOpen',
        description='Abrupt 15% choke opening at t=96h, 48h duration',
        manipulable_params={
            'choke_step': {
                'magnitude': 0.15,      # Open by 15% of current value
                'onset_hour': 96,
                'duration_hour': 48,
            }
        },
        well_params={},
    ),
    
    'S3_ChokeDrift': PerturbationScenario(
        name='S3_ChokeDrift',
        description='Gradual choke drift starting at t=48h (valve stiction)',
        manipulable_params={
            'choke_drift': {
                'rate': 0.0002e-3,      # Drift rate [1/s]
                'onset_hour': 48,
            }
        },
        well_params={},
    ),
    
    'S4_GLTuneDown': PerturbationScenario(
        name='S4_GLTuneDown',
        description='15% reduction in gas-lift rate, t=120h-180h',
        manipulable_params={
            'wgc_variation': {
                'magnitude': -0.15,     # Reduce by 15%
                'onset_hour': 120,
                'duration_hour': 60,
            }
        },
        well_params={},
    ),
    
    'S5_SepPressureUp': PerturbationScenario(
        name='S5_SepPressureUp',
        description='Separator pressure +50 kPa at t=144h, 48h duration',
        manipulable_params={
            'sep_pressure': {
                'delta_pa': 50000,      # +50 kPa
                'onset_hour': 144,
                'duration_hour': 48,
            }
        },
        well_params={},
    ),
    
    # ========================================================================
    # WELL PARAMETER VARIATIONS (Geological/Fluid Properties)
    # ========================================================================
    
    'S6_ReservoirDrift': PerturbationScenario(
        name='S6_ReservoirDrift',
        description='Reservoir pressure gradual decline (-10 Pa/s) from t=96h',
        manipulable_params={},
        well_params={
            'pr_drift': {
                'rate_pa_per_s': -10,   # Decline rate
                'onset_hour': 96,
            }
        },
    ),
    
    'S7_BSWIncrease': PerturbationScenario(
        name='S7_BSWIncrease',
        description='BSW increase from 13.04% to 25% at t=100h, 48h duration',
        manipulable_params={},
        well_params={
            'bsw_increase': {
                'base_value': 13.04,    # Original BSW
                'new_value': 25.0,      # New BSW (%)
                'onset_hour': 100,
                'duration_hour': 48,
            }
        },
    ),
    
    'S8_AlphaGrChange': PerturbationScenario(
        name='S8_AlphaGrChange',
        description='Gas fraction increase from 1.88% to 2.5% at t=100h, 48h duration',
        manipulable_params={},
        well_params={
            'alpha_gr_change': {
                'base_value': 0.0188,   # Original gas fraction
                'new_value': 0.025,     # New gas fraction (fraction, not %)
                'onset_hour': 100,
                'duration_hour': 48,
            }
        },
    ),
    
    # ========================================================================
    # COMBINED PERTURBATIONS
    # ========================================================================
    
    'S9_Combined': PerturbationScenario(
        name='S9_Combined',
        description='Choke step + GL reduction + Reservoir drift combined',
        manipulable_params={
            'choke_step': {
                'magnitude': -0.15,
                'onset_hour': 72,
                'duration_hour': 48,
            },
            'wgc_variation': {
                'magnitude': -0.10,
                'onset_hour': 96,
                'duration_hour': 60,
            }
        },
        well_params={
            'pr_drift': {
                'rate_pa_per_s': -5,    # Slower decline than S6
                'onset_hour': 96,
            }
        },
    ),
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_scenario_by_name(name: str) -> Optional[PerturbationScenario]:
    """
    Get scenario by name.
    
    Args:
        name: Scenario name (e.g., 'S0_Baseline')
        
    Returns:
        PerturbationScenario object or None if not found
    """
    return PERTURBATION_SCENARIOS.get(name)


def list_all_scenarios() -> List[str]:
    """
    Get list of all scenario names.
    
    Returns:
        List of scenario names in order (S0-S9)
    """
    return sorted(PERTURBATION_SCENARIOS.keys())


def get_scenarios_by_type(scenario_type: str) -> List[str]:
    """
    Get scenarios filtered by type.
    
    Args:
        scenario_type: One of 'baseline', 'manipulable', 'well_params', 'combined'
        
    Returns:
        List of matching scenario names
    """
    type_map = {
        'baseline': ['S0_Baseline'],
        'manipulable': ['S1_ChokeStepClose', 'S2_ChokeStepOpen', 'S3_ChokeDrift', 
                       'S4_GLTuneDown', 'S5_SepPressureUp'],
        'well_params': ['S6_ReservoirDrift', 'S7_BSWIncrease', 'S8_AlphaGrChange'],
        'combined': ['S9_Combined'],
    }
    
    return type_map.get(scenario_type, [])


def get_scenario_summary() -> Dict[str, str]:
    """
    Get summary of all scenarios.
    
    Returns:
        Dictionary {scenario_name: description}
    """
    return {name: scenario.description 
            for name, scenario in PERTURBATION_SCENARIOS.items()}


# ============================================================================
# SIMULATION CONFIGURATION CONSTANTS
# ============================================================================

# Standard simulation parameters
SIMULATION_DURATION_HOURS = 290      # Total simulation time
SIMULATION_TIMESTEP_SECONDS = 6      # ODE solver timestep (290h / 10000 steps)
TRANSIENT_SKIP_STEPS = 200           # Skip first N steps (settle)

# Base operating conditions
BASE_CHOKE_FRACTION = 0.08            # 8% choke (stable point)
BASE_WGC_RATE_KG_PER_DAY = 165000    # Gas-lift rate
BASE_SEPARATOR_PRESSURE_PA = 1013250 # Atmospheric equivalent
BASE_RESERVOIR_PRESSURE_PA = 2.25e7  # 225 bar

# Default well parameters (RO-66)
DEFAULT_WELL_PARAMS = {
    'well_name': 'RO-66',
    'bsw_percent': 13.04,               # Produced water cut (%)
    'alpha_gr': 0.0188,                 # Gas fraction in riser
    'rho_mres': 900,                    # Mixture density at reservoir
}
