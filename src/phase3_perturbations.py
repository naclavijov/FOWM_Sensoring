"""
Phase 3: Perturbations — Process Faults and Parameter Variations

Simulates multiple perturbation scenarios for Confidence Index validation:

1. MANIPULABLE PERTURBATIONS (Operational control):
   - Step changes in choke opening
   - Choke drift (gradual variation)
   - Gas-lift rate variations
   - Separator pressure changes

2. WELL PERTURBATIONS (Geological/Fluid parameters):
   - Reservoir pressure drift (decline)
   - BSW changes (water cut increase)
   - Alpha_gr changes (gas fraction variation)
   - Rho_mres changes (reservoir mixture density)

Output: Time series data for each scenario (for IC training/validation)
"""

import numpy as np
import pandas as pd
from FOWM_RO66_Refactored import FOWMSimulator
from pathlib import Path
import json

# matplotlib will be imported only if plotting is enabled
use_plotting = False  # Set to True if matplotlib is available

print("\n" + "="*80)
print("PHASE 3 — Process Perturbations & Fault Scenarios")
print("Base Condition: Constant Choke at 8% (stable operating point)")
print("="*80 + "\n")

# ════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ════════════════════════════════════════════════════════════════════════════

# Simulation parameters
DURATION = 290 * 3600  # 290 hours in seconds
N_STEPS = 50000        # Adaptive ODE stepping
TRANSIENT_SKIP = 200

# Output directory
OUTPUT_DIR = Path("./outputs_phase3")
OUTPUT_DIR.mkdir(exist_ok=True)

# ════════════════════════════════════════════════════════════════════════════
# PHASE 3 BASE CONDITION: CONSTANT CHOKE AT 8%
# ════════════════════════════════════════════════════════════════════════════
# RATIONALE:
# - Stable operating point below slugging threshold (~21%)
# - All perturbation scenarios start from same consistent baseline
# - Allows pure evaluation of perturbation effects without choke variation
# ════════════════════════════════════════════════════════════════════════════

BASE_CHOKE_CONSTANT = 0.08  # 8% - stable point for all scenarios

# ════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS FOR PERTURBATIONS
# ════════════════════════════════════════════════════════════════════════════

def create_base_choke_interp():
    """
    Create base choke function (CONSTANT 8%).
    
    Returns a callable that always returns 0.08, independent of time.
    This provides a stable baseline for all perturbation scenarios.
    """
    return lambda t: BASE_CHOKE_CONSTANT

def apply_choke_step_change(t, magnitude=0.15, onset_time=72*3600, duration=48*3600):
    """
    Apply step change to choke opening (RELATIVE to base 8%).
    
    Args:
        t: Time [s]
        magnitude: Relative change fraction (0.15 = 15% of base value)
                  Example: 0.15 means ±15% of 8% base = ±1.2% absolute change
        onset_time: When perturbation starts [s]
        duration: How long it lasts [s]
    
    Returns:
        Perturbation delta to add to base choke
    """
    # Apply as relative change to base (8%)
    base = BASE_CHOKE_CONSTANT
    if onset_time <= t <= onset_time + duration:
        return magnitude * base  # Returns 0.15*0.08 = 0.012 for 15% case
    return 0.0

def apply_choke_drift(t, drift_rate=0.001, onset_time=48*3600):
    """
    Apply gradual drift to choke (e.g., valve stiction).
    
    Args:
        t: Time [s]
        drift_rate: Change rate [fraction/second]
        onset_time: When drift starts [s]
    
    Returns:
        Perturbation delta
    """
    if t >= onset_time:
        return drift_rate * (t - onset_time)
    return 0.0

def apply_wgc_variation(t, magnitude=0.15, onset_time=96*3600, duration=72*3600):
    """
    Apply variation to gas-lift rate (multiplicative).
    
    Args:
        t: Time [s]
        magnitude: Fractional change (-0.15 ~ 15% reduction)
        onset_time: When starts [s]
        duration: Duration [s]
    
    Returns:
        Multiplicative factor (1.0 = no change, 0.85 = 15% reduction)
    """
    if onset_time <= t <= onset_time + duration:
        return 1.0 + magnitude
    return 1.0

def apply_separator_pressure_change(t, delta_pressure=50000, onset_time=120*3600, duration=60*3600):
    """
    Apply step change to separator pressure.
    
    Args:
        t: Time [s]
        delta_pressure: Pressure change [Pa]
        onset_time: When starts [s]
        duration: Duration [s]
    
    Returns:
        New absolute pressure [Pa]
    """
    base_ps = 1013250.  # From sample1.py
    if onset_time <= t <= onset_time + duration:
        return base_ps + delta_pressure
    return base_ps

def apply_reservoir_pressure_drift(t, drift_rate=-100, onset_time=0):
    """
    Apply gradual reservoir pressure decline (production decline).
    
    Args:
        t: Time [s]
        drift_rate: Rate of change [Pa/s] (negative = declining)
        onset_time: When drift starts [s]
    
    Returns:
        Multiplicative factor for pressure
    """
    base_pr = 2.25e7  # From sample1.py
    if t >= onset_time:
        pressure = base_pr + drift_rate * (t - onset_time)
        return pressure
    return base_pr

def apply_bsw_change(t, new_value=25.0, onset_time=100*3600, duration=48*3600):
    """
    Apply step change to BSW (water cut increase).
    
    Args:
        t: Time [s]
        new_value: New BSW value [%] (e.g., 25.0 for 25%)
        onset_time: When change starts [s]
        duration: How long it lasts [s]
    
    Returns:
        BSW value at time t [%]
    """
    base_bsw = 13.04  # Baseline BSW [%]
    if onset_time <= t <= onset_time + duration:
        return new_value
    elif t > onset_time + duration:
        return new_value  # Stays at new value after duration
    return base_bsw

def apply_alpha_gr_change(t, new_value=0.025, onset_time=100*3600, duration=48*3600):
    """
    Apply step change to alpha_gr (gas fraction increase).
    
    Args:
        t: Time [s]
        new_value: New alpha_gr value [fraction] (e.g., 0.025 for 2.5%)
        onset_time: When change starts [s]
        duration: How long it lasts [s]
    
    Returns:
        alpha_gr value at time t [fraction]
    """
    base_alpha_gr = 0.0188  # Baseline α_gr [fraction] (1.88%)
    if onset_time <= t <= onset_time + duration:
        return new_value
    elif t > onset_time + duration:
        return new_value  # Stays at new value after duration
    return base_alpha_gr

# ════════════════════════════════════════════════════════════════════════════
# SCENARIO DEFINITIONS
# ════════════════════════════════════════════════════════════════════════════

class PerturbationScenario:
    """Defines a single perturbation scenario."""
    
    def __init__(self, name, description, manipulable_params=None, well_params=None):
        self.name = name
        self.description = description
        self.manipulable_params = manipulable_params or {}
        self.well_params = well_params or {}
    
    def __repr__(self):
        return f"{self.name}: {self.description}"

# Define scenarios
scenarios = [
    # SCENARIO 1: Normal operation (baseline for comparison)
    PerturbationScenario(
        name="S0_Baseline",
        description="Stable baseline at constant 8% choke (no perturbations)"
    ),
    
    # SCENARIO 2: Abrupt choke closure
    PerturbationScenario(
        name="S1_ChokeStepClose",
        description="Abrupt 15% choke closure at t=72h, 48h duration",
        manipulable_params={'choke_step': {'magnitude': -0.15, 'onset': 72*3600, 'duration': 48*3600}}
    ),
    
    # SCENARIO 3: Abrupt choke opening
    PerturbationScenario(
        name="S2_ChokeStepOpen",
        description="Abrupt 15% choke opening at t=96h, 48h duration",
        manipulable_params={'choke_step': {'magnitude': 0.15, 'onset': 96*3600, 'duration': 48*3600}}
    ),
    
    # SCENARIO 4: Choke drift (stiction)
    PerturbationScenario(
        name="S3_ChokeDrift",
        description="Gradual choke drift starting at t=48h",
        # manipulable_params={'choke_drift': {'rate': -0.0002, 'onset': 48*3600}}
        manipulable_params={'choke_drift': {'rate': 0.0002e-3, 'onset': 48*3600}}
    ),
    
    # SCENARIO 5: Gas-lift reduction
    PerturbationScenario(
        name="S4_GLTuneDown",
        description="15% reduction in gas-lift rate, t=120h-180h",
        manipulable_params={'wgc_variation': {'magnitude': -0.15, 'onset': 120*3600, 'duration': 60*3600}}
    ),
    
    # SCENARIO 6: Separator pressure increase
    PerturbationScenario(
        name="S5_SepPressureUp",
        description="Separator pressure +50 kPa at t=144h, 48h duration",
        manipulable_params={'sep_pressure': {'delta': 50000, 'onset': 144*3600, 'duration': 48*3600}}
    ),
    
    # SCENARIO 7: Reservoir pressure decline
    PerturbationScenario(
        name="S6_ReservoirDrift",
        description="Reservoir pressure gradual decline (-10 Pa/s) from t=96h",
        well_params={'pr_drift': {'rate': -10, 'onset': 96*3600}}
    ),
    
    # SCENARIO 8: BSW increase (water cut)
    PerturbationScenario(
        name="S7_BSWIncrease",
        description="BSW increase from 13.04% to 25% at t=100h, 48h duration",
        well_params={'bsw_increase': {'new_value': 25.0, 'onset': 100*3600, 'duration': 48*3600}}
    ),
    
    # SCENARIO 9: Alpha_gr variation
    PerturbationScenario(
        name="S8_AlphaGrChange",
        description="Gas fraction increase from 1.88% to 2.5% at t=100h, 48h duration",
        well_params={'alpha_gr_change': {'new_value': 0.025, 'onset': 100*3600, 'duration': 48*3600}}
    ),
    
    # SCENARIO 10: Combined perturbations
    PerturbationScenario(
        name="S9_Combined",
        description="Choke step + GL reduction + Reservoir drift (slower) combined",
        manipulable_params={
            'choke_step': {'magnitude': -0.15, 'onset': 72*3600, 'duration': 48*3600},
            'wgc_variation': {'magnitude': -0.10, 'onset': 96*3600, 'duration': 60*3600}
        },
        well_params={'pr_drift': {'rate': -5, 'onset': 96*3600}}
    ),
]

print(f"Defined {len(scenarios)} scenarios:")
for i, s in enumerate(scenarios):
    print(f"  {i}. {s}")
print()

# ════════════════════════════════════════════════════════════════════════════
# SIMULATION ENGINE
# ════════════════════════════════════════════════════════════════════════════

def run_scenario(scenario, verbose=True):
    """
    Execute a single perturbation scenario.
    
    Returns:
        (time_array, outputs_dict, scenario_info)
    """
    if verbose:
        print(f"Running: {scenario.name}")
    
    # Create simulator
    sim = FOWMSimulator(well_name=f"RO-66-{scenario.name}")
    
    # Set base control inputs
    sim.set_control_inputs(W_gc_rate=165000)
    
    # Create base BSW and AlphaGr functions (default: constant values)
    def create_base_bsw_func():
        return lambda t: 13.04  # Default BSW [%]
    
    def create_base_alpha_gr_func():
        return lambda t: 0.0188  # Default α_gr [fraction]
    
    # Create adaptive z(t) function with perturbations
    base_z_interp = create_base_choke_interp()
    
    def z_perturbed(t):
        z_base = base_z_interp(t)
        
        # Apply choke perturbations
        if 'choke_step' in scenario.manipulable_params:
            p = scenario.manipulable_params['choke_step']
            z_base += apply_choke_step_change(t, p['magnitude'], p['onset'], p['duration'])
        
        if 'choke_drift' in scenario.manipulable_params:
            p = scenario.manipulable_params['choke_drift']
            z_base += apply_choke_drift(t, p['rate'], p['onset'])
        
        # Clamp to valid range [0, 1]
        return np.clip(z_base, 0, 1)
    
    # Create adaptive Wgc(t) function with perturbations
    def wgc_perturbed(t):
        base_wgc = sim.W_gc
        
        if 'wgc_variation' in scenario.manipulable_params:
            p = scenario.manipulable_params['wgc_variation']
            factor = apply_wgc_variation(t, p['magnitude'], p['onset'], p['duration'])
            return base_wgc * factor
        
        return base_wgc
    
    # Create adaptive Ps(t) function
    def ps_perturbed(t):
        if 'sep_pressure' in scenario.manipulable_params:
            p = scenario.manipulable_params['sep_pressure']
            return apply_separator_pressure_change(t, p['delta'], p['onset'], p['duration'])
        return sim.P_s
    
    # Create adaptive Pr(t) function
    def pr_perturbed(t):
        if 'pr_drift' in scenario.well_params:
            p = scenario.well_params['pr_drift']
            return apply_reservoir_pressure_drift(t, p['rate'], p['onset'])
        return sim.P_r
    
    # Create adaptive BSW(t) function
    def bsw_perturbed(t):
        if 'bsw_increase' in scenario.well_params:
            p = scenario.well_params['bsw_increase']
            return apply_bsw_change(t, p['new_value'], p['onset'], p['duration'])
        return 13.04  # Default BSW [%]
    
    # Create adaptive AlphaGr(t) function
    def alpha_gr_perturbed(t):
        if 'alpha_gr_change' in scenario.well_params:
            p = scenario.well_params['alpha_gr_change']
            return apply_alpha_gr_change(t, p['new_value'], p['onset'], p['duration'])
        return 0.0188  # Default α_gr [fraction]
    
    # Store functions for use in velocity calculation
    sim._z_func_perturbed = z_perturbed
    sim._wgc_func_perturbed = wgc_perturbed
    sim._ps_func_perturbed = ps_perturbed
    sim._pr_func_perturbed = pr_perturbed
    sim._bsw_func_perturbed = bsw_perturbed
    sim._alpha_gr_func_perturbed = alpha_gr_perturbed
    
    # Override the velocity calculation to use perturbed inputs
    original_velocity_fn = sim._velocity_derivatives
    
    def velocity_perturbed(state, t):
        # Temporarily modify sim attributes for this time step
        # Store originals
        orig_ps = sim.P_s
        orig_pr = sim.P_r
        orig_bsw = sim.BSW
        orig_alpha_gr = sim.alpha_gr
        orig_rho_l = sim.rho_l
        
        # Apply time-dependent parameter perturbations
        sim.P_s = ps_perturbed(t)
        sim.P_r = pr_perturbed(t)
        
        # Apply BSW change and update liquid density
        new_bsw = bsw_perturbed(t)
        sim.BSW = new_bsw
        sim.rho_l = 0.01 * (1000 * new_bsw + 885 * (100 - new_bsw))
        
        # Apply AlphaGr change
        sim.alpha_gr = alpha_gr_perturbed(t)
        
        # Temporarily override z_func for this call
        orig_z_func = sim.z_func
        sim.z_func = lambda _: z_perturbed(t)
        
        # Temporarily override W_gc for this call
        orig_wgc = sim.W_gc
        sim.W_gc = wgc_perturbed(t)
        
        try:
            # Call original with modified state
            result = original_velocity_fn(state, t)
        finally:
            # Always restore originals
            sim.P_s = orig_ps
            sim.P_r = orig_pr
            sim.BSW = orig_bsw
            sim.alpha_gr = orig_alpha_gr
            sim.rho_l = orig_rho_l
            sim.z_func = orig_z_func
            sim.W_gc = orig_wgc
        
        return result
    
    sim._velocity_derivatives = velocity_perturbed
    
    # Run simulation
    t_array, states, outputs = sim.run_simulation(
        duration=DURATION,
        steps=N_STEPS,
        transient_skip=TRANSIENT_SKIP,
        z=z_perturbed
    )
    
    if verbose:
        print(f"  ✓ Completed: {len(t_array)} time points, {DURATION/3600:.0f} hours\n")
    
    return t_array, outputs, scenario

# ════════════════════════════════════════════════════════════════════════════
# RUN ALL SCENARIOS
# ════════════════════════════════════════════════════════════════════════════

print("STEP 1: Execute all scenarios")
print("-" * 80)

results = {}
for scenario in scenarios:
    try:
        t_array, outputs, scenario_info = run_scenario(scenario)
        results[scenario.name] = {
            'time': t_array,
            'outputs': outputs,
            'scenario': scenario_info
        }
    except Exception as e:
        print(f"  ✗ Error in {scenario.name}: {e}\n")

print(f"✓ Successfully completed {len(results)}/{len(scenarios)} scenarios")
print()

# ════════════════════════════════════════════════════════════════════════════
# SAVE RESULTS
# ════════════════════════════════════════════════════════════════════════════

print("STEP 2: Save results to CSV files")
print("-" * 80)

for scenario_name, data in results.items():
    t_array = data['time']
    outputs = data['outputs']
    
    # Create DataFrame
    df = pd.DataFrame({
        'time_s': t_array,
        'time_h': t_array / 3600,
        'P_pdg_bar': outputs['P_pdg'],
        'P_rb_bar': outputs['P_rb'],
        'P_rt_bar': outputs['P_rt'],
        'W_lout_kg_s': outputs['W_lout'],
        'W_gout_kg_s': outputs['W_gout'],
        'W_gc_kg_s': outputs['W_gc'],  # Gas-lift injection rate (control input)
        'W_r_kg_s': outputs['W_r'],
    })
    
    # Save
    outfile = OUTPUT_DIR / f"{scenario_name}.csv"
    df.to_csv(outfile, index=False)
    print(f"  ✓ Saved: {outfile.name}")

print()

# ════════════════════════════════════════════════════════════════════════════
# GENERATE COMPARISON PLOTS
# ════════════════════════════════════════════════════════════════════════════

print("STEP 3: Generate comparison plots")
print("-" * 80)

# Plot 1: All scenarios P_pdg overlay
if use_plotting and len(results) > 0:
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(3, 1, figsize=(16, 12))
    fig.suptitle('Phase 3 — Perturbation Scenarios Comparison', fontsize=14, fontweight='bold')
    
    # PDG Pressure
    ax = axes[0]
    for scenario_name, data in results.items():
        t_h = data['time'] / 3600
        pdg = data['outputs']['P_pdg']
        ax.plot(t_h, pdg, linewidth=1.5, alpha=0.7, label=scenario_name)
    ax.set_ylabel('P_pdg [bar]', fontsize=11)
    ax.set_xlabel('Time [hours]', fontsize=11)
    ax.legend(loc='best', fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 350])
    
    # Liquid production
    ax = axes[1]
    for scenario_name, data in results.items():
        t_h = data['time'] / 3600
        wlout = data['outputs']['W_lout']
        ax.plot(t_h, wlout, linewidth=1.5, alpha=0.7, label=scenario_name)
    ax.set_ylabel('W_lout [kg/s]', fontsize=11)
    ax.set_xlabel('Time [hours]', fontsize=11)
    ax.legend(loc='best', fontsize=8)
    ax.grid(True, alpha=0.3)
    
    # Riser base pressure
    ax = axes[2]
    for scenario_name, data in results.items():
        t_h = data['time'] / 3600
        prb = data['outputs']['P_rb']
        ax.plot(t_h, prb, linewidth=1.5, alpha=0.7, label=scenario_name)
    ax.set_ylabel('P_rb [bar]', fontsize=11)
    ax.set_xlabel('Time [hours]', fontsize=11)
    ax.legend(loc='best', fontsize=8)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    figfile = OUTPUT_DIR / "comparison_all_scenarios.png"
    plt.savefig(figfile, dpi=300, bbox_inches='tight')
    print(f"  ✓ Saved: {figfile.name}")
    plt.close()
else:
    print("  (Matplotlib not available - skipping plots)")

print()

# ════════════════════════════════════════════════════════════════════════════
# SUMMARY STATISTICS
# ════════════════════════════════════════════════════════════════════════════

print("STEP 4: Summary Statistics")
print("-" * 80)
print()

summary_data = []
for scenario_name, data in results.items():
    outputs = data['outputs']
    summary_data.append({
        'Scenario': scenario_name,
        'P_pdg_mean': f"{np.mean(outputs['P_pdg']):.1f}",
        'P_pdg_std': f"{np.std(outputs['P_pdg']):.1f}",
        'P_pdg_amp': f"{np.max(outputs['P_pdg']) - np.min(outputs['P_pdg']):.1f}",
        'W_lout_mean': f"{np.mean(outputs['W_lout']):.2f}",
        'W_lout_min_max': f"{np.min(outputs['W_lout']):.2f}—{np.max(outputs['W_lout']):.2f}",
    })

summary_df = pd.DataFrame(summary_data)
print(summary_df.to_string(index=False))
print()

# Save summary
summary_file = OUTPUT_DIR / "summary_statistics.csv"
summary_df.to_csv(summary_file, index=False)
print(f"  ✓ Summary saved: {summary_file.name}")
print()

# ════════════════════════════════════════════════════════════════════════════
# METADATA
# ════════════════════════════════════════════════════════════════════════════

metadata = {
    'phase': 'Phase 3 - Perturbations',
    'date': pd.Timestamp.now().isoformat(),
    'duration_hours': DURATION / 3600,
    'n_steps': N_STEPS,
    'transient_skip': TRANSIENT_SKIP,
    'scenarios_completed': len(results),
    'scenarios_total': len(scenarios),
    'output_directory': str(OUTPUT_DIR),
}

with open(OUTPUT_DIR / "metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

print("="*80)
print("✓ Phase 3 Complete!")
print("="*80)
print(f"\nGenerated {len(results)} scenario simulations")
print(f"Output directory: {OUTPUT_DIR.absolute()}")
print("\nNext: Use IC (Confidence Index) analysis on these scenarios")
print("="*80)
