"""
PHASE 3 - Advanced Visualization Suite
Temporal Analysis & Perturbation Dynamics Visualization
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from pathlib import Path
import json

# Configuration
OUTPUT_DIR = Path("./outputs_phase3")
VIZ_DIR = OUTPUT_DIR / "visualizations"
VIZ_DIR.mkdir(exist_ok=True)

# Scenario metadata
SCENARIOS = {
    'S0_Baseline': {'color': 'blue', 'label': 'S0: Baseline', 'perturb': None},
    'S1_ChokeStepClose': {'color': 'red', 'label': 'S1: Choke Step Close', 'perturb': 'step'},
    'S2_ChokeStepOpen': {'color': 'green', 'label': 'S2: Choke Step Open', 'perturb': 'step'},
    'S3_ChokeDrift': {'color': 'darkred', 'label': 'S3: Choke Drift', 'perturb': 'drift'},
    'S4_GLTuneDown': {'color': 'orange', 'label': 'S4: GL Tune Down', 'perturb': 'step'},
    'S5_SepPressureUp': {'color': 'purple', 'label': 'S5: Sep Pressure Up', 'perturb': 'step'},
    'S6_ReservoirDrift': {'color': 'brown', 'label': 'S6: Reservoir Drift', 'perturb': 'drift'},
    'S7_BSWIncrease': {'color': 'pink', 'label': 'S7: BSW Increase', 'perturb': None},
    'S8_AlphaGrChange': {'color': 'cyan', 'label': 'S8: AlphaGr Change', 'perturb': None},
    'S9_Combined': {'color': 'black', 'label': 'S9: Combined', 'perturb': 'multi'},
}

PERTURBATION_DESCRIPTIONS = {
    'S0_Baseline': {'onset': None, 'duration': None, 'param': 'None', 'var': 'z', 'var_label': 'Choke z(t)', 'base_value': 0.08, 'unit': ''},
    'S1_ChokeStepClose': {'onset': 72, 'duration': 48, 'param': 'z(t) -15% (relative)', 'var': 'z', 'var_label': 'Choke z(t)', 'base_value': 0.08, 'unit': ''},
    'S2_ChokeStepOpen': {'onset': 96, 'duration': 48, 'param': 'z(t) +15% (relative)', 'var': 'z', 'var_label': 'Choke z(t)', 'base_value': 0.08, 'unit': ''},
    'S3_ChokeDrift': {'onset': 48, 'duration': 242, 'param': 'z(t) drift -0.0002e-3/s', 'var': 'z', 'var_label': 'Choke z(t)', 'base_value': 0.08, 'unit': ''},
    'S4_GLTuneDown': {'onset': 120, 'duration': 60, 'param': 'W_gc -15%', 'var': 'wgc', 'var_label': 'Gas-Lift Rate W_gc', 'base_value': 165000, 'unit': 'kg/d'},
    'S5_SepPressureUp': {'onset': 144, 'duration': 48, 'param': 'P_sep +50 kPa', 'var': 'ps', 'var_label': 'Separator Pressure P_s', 'base_value': 1013250, 'unit': 'Pa'},
    'S6_ReservoirDrift': {'onset': 96, 'duration': 194, 'param': 'P_res -10 Pa/s', 'var': 'pr', 'var_label': 'Reservoir Pressure P_r', 'base_value': 2.25e7, 'unit': 'Pa'},
    'S7_BSWIncrease': {'onset': 100, 'duration': 48, 'param': 'BSW 13.04% → 25%', 'var': 'bsw', 'var_label': 'BSW (%)', 'base_value': 13.04, 'unit': '%'},
    'S8_AlphaGrChange': {'onset': 100, 'duration': 48, 'param': 'α_gr 1.88% → 2.5%', 'var': 'alpha_gr', 'var_label': 'Gas Fraction α_gr', 'base_value': 0.0188, 'unit': 'fraction'},
    'S9_Combined': {'onset': 96, 'duration': 194, 'param': 'Multiple perturbations', 'var': 'multi', 'var_label': 'Combined Perturbations', 'base_value': None, 'unit': ''},
}


def load_scenario_data(scenario_name):
    """Load CSV data for a scenario."""
    csv_path = OUTPUT_DIR / f"{scenario_name}.csv"
    return pd.read_csv(csv_path)


# ════════════════════════════════════════════════════════════════════════════
# PERTURBATION VALUE CALCULATIONS
# ════════════════════════════════════════════════════════════════════════════

BASE_CHOKE = 0.08
BASE_WGC = 165000  # kg/d
BASE_PS = 1013250  # Pa
BASE_PR = 2.25e7   # Pa

def calc_z_perturbed(t_array, scenario_name):
    """Calculate actual choke values z(t) for a scenario."""
    z_values = np.full_like(t_array, BASE_CHOKE, dtype=float)
    
    if scenario_name == 'S1_ChokeStepClose':
        mask = (t_array >= 72*3600) & (t_array < (72+48)*3600)
        z_values[mask] = np.clip(BASE_CHOKE - 0.15*BASE_CHOKE, 0.05, 0.19)
    
    elif scenario_name == 'S2_ChokeStepOpen':
        mask = (t_array >= 96*3600) & (t_array < (96+48)*3600)
        z_values[mask] = np.clip(BASE_CHOKE + 0.15*BASE_CHOKE, 0.05, 0.19)
    
    elif scenario_name == 'S3_ChokeDrift':
        drift_rate = 0.0002e-3
        onset = 48*3600
        for i, t in enumerate(t_array):
            if t >= onset:
                z_values[i] = np.clip(BASE_CHOKE + drift_rate * (t - onset), 0.05, 0.19)
    
    return z_values

def calc_wgc_perturbed(t_array, scenario_name):
    """Calculate actual gas-lift rate values W_gc(t) for a scenario."""
    wgc_values = np.full_like(t_array, BASE_WGC, dtype=float)
    
    if scenario_name == 'S4_GLTuneDown':
        mask = (t_array >= 120*3600) & (t_array < (120+60)*3600)
        wgc_values[mask] = BASE_WGC * (1 - 0.15)
    
    elif scenario_name == 'S9_Combined':
        mask = (t_array >= 96*3600) & (t_array < (96+60)*3600)
        wgc_values[mask] = BASE_WGC * (1 - 0.10)
    
    return wgc_values

def calc_ps_perturbed(t_array, scenario_name):
    """Calculate actual separator pressure values P_s(t) for a scenario."""
    ps_values = np.full_like(t_array, BASE_PS, dtype=float)
    
    if scenario_name == 'S5_SepPressureUp':
        mask = (t_array >= 144*3600) & (t_array < (144+48)*3600)
        ps_values[mask] = BASE_PS + 50000  # +50 kPa = 50000 Pa
    
    return ps_values

def calc_pr_perturbed(t_array, scenario_name):
    """Calculate actual reservoir pressure values P_r(t) for a scenario."""
    pr_values = np.full_like(t_array, BASE_PR, dtype=float)
    
    if scenario_name == 'S6_ReservoirDrift':
        drift_rate = -10  # Pa/s (reduced from -100 for physical realism)
        onset = 96*3600  # Start drift at t=96h to see baseline first
        for i, t in enumerate(t_array):
            if t >= onset:
                pr_values[i] = max(BASE_PR + drift_rate * (t - onset), 0)  # Clamp to non-negative
            else:
                pr_values[i] = BASE_PR
    
    elif scenario_name == 'S9_Combined':
        drift_rate = -5  # Pa/s (even slower for combined case)
        onset = 96*3600  # Start drift at t=96h to see baseline first
        for i, t in enumerate(t_array):
            if t >= onset:
                pr_values[i] = max(BASE_PR + drift_rate * (t - onset), 0)  # Clamp to non-negative
            else:
                pr_values[i] = BASE_PR
    
    return pr_values

def calc_bsw_perturbed(t_array, scenario_name):
    """Calculate BSW values with temporal evolution."""
    bsw_values = np.full_like(t_array, 13.04, dtype=float)  # Default/baseline BSW
    
    if scenario_name == 'S7_BSWIncrease':
        onset = 100*3600  # t = 100h [s]
        duration = 48*3600  # 48h duration [s]
        mask = (t_array >= onset) & (t_array <= onset + duration)
        bsw_values[mask] = 25.0
        bsw_values[t_array > onset + duration] = 25.0  # Stays at new value after duration
    
    return bsw_values

def calc_alpha_gr_perturbed(t_array, scenario_name):
    """Calculate gas fraction α_gr with temporal evolution."""
    alpha_values = np.full_like(t_array, 0.0188, dtype=float)  # Default/baseline α_gr (1.88%)
    
    if scenario_name == 'S8_AlphaGrChange':
        onset = 100*3600  # t = 100h [s]
        duration = 48*3600  # 48h duration [s]
        mask = (t_array >= onset) & (t_array <= onset + duration)
        alpha_values[mask] = 0.025
        alpha_values[t_array > onset + duration] = 0.025  # Stays at new value after duration
    
    return alpha_values


def create_temporal_analysis_figure(scenario_name):
    """
    Create 5-subplot figure:
    - P_pdg (Downhole Pressure) [key indicator]
    - P_rb (Riser Base Pressure) [response]
    - W_lout (Liquid Production) [response]
    - W_gout (Gas Production) [response]
    - Perturbation Dynamics [what was applied]
    """
    df = load_scenario_data(scenario_name)
    perturb_info = PERTURBATION_DESCRIPTIONS[scenario_name]
    
    fig = plt.figure(figsize=(16, 12))
    gs = GridSpec(5, 1, figure=fig, hspace=0.35)
    
    scenario_color = SCENARIOS[scenario_name]['color']
    scenario_label = SCENARIOS[scenario_name]['label']
    
    # Convert time to hours for x-axis
    time_h = df['time_h'].values
    
    # Plot 1: P_pdg (Downhole Pressure) - PRIMARY
    ax1 = fig.add_subplot(gs[0])
    ax1.plot(time_h, df['P_pdg_bar'].values, color=scenario_color, linewidth=1.5, label='P_pdg')
    ax1.set_ylabel('P_pdg (bar)', fontsize=11, fontweight='bold')
    ax1.set_title(f"{scenario_label} - Temporal Dynamics Analysis", fontsize=13, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc='upper left')
    mean_pdg = df['P_pdg_bar'].mean()
    std_pdg = df['P_pdg_bar'].std()
    ax1.text(0.98, 0.95, f'μ={mean_pdg:.1f} σ={std_pdg:.1f}', 
             transform=ax1.transAxes, ha='right', va='top',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8), fontsize=9)
    
    # Plot 2: P_rb (Riser Base Pressure)
    ax2 = fig.add_subplot(gs[1])
    ax2.plot(time_h, df['P_rb_bar'].values, color=scenario_color, linewidth=1.5, label='P_rb', alpha=0.8)
    ax2.set_ylabel('P_rb (bar)', fontsize=11, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc='upper left')
    mean_rb = df['P_rb_bar'].mean()
    std_rb = df['P_rb_bar'].std()
    ax2.text(0.98, 0.95, f'μ={mean_rb:.1f} σ={std_rb:.1f}', 
             transform=ax2.transAxes, ha='right', va='top',
             bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8), fontsize=9)
    
    # Plot 3: W_lout (Liquid Production Rate)
    ax3 = fig.add_subplot(gs[2])
    ax3.plot(time_h, df['W_lout_kg_s'].values, color=scenario_color, linewidth=1.5, label='W_lout')
    ax3.set_ylabel('W_lout (kg/s)', fontsize=11, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.legend(loc='upper left')
    mean_wl = df['W_lout_kg_s'].mean()
    std_wl = df['W_lout_kg_s'].std()
    ax3.text(0.98, 0.95, f'μ={mean_wl:.2f} σ={std_wl:.2f}', 
             transform=ax3.transAxes, ha='right', va='top',
             bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.8), fontsize=9)
    
    # Plot 4: P_rt (Riser Top Pressure)
    ax4 = fig.add_subplot(gs[3])
    ax4.plot(time_h, df['P_rt_bar'].values, color=scenario_color, linewidth=1.5, label='P_rt')
    ax4.set_ylabel('P_rt (bar)', fontsize=11, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.legend(loc='upper left')
    mean_rt = df['P_rt_bar'].mean()
    std_rt = df['P_rt_bar'].std()
    ax4.text(0.98, 0.95, f'μ={mean_rt:.1f} σ={std_rt:.1f}', 
             transform=ax4.transAxes, ha='right', va='top',
             bbox=dict(boxstyle='round', facecolor='lightcyan', alpha=0.8), fontsize=9)
    
    # Plot 5: Perturbation Dynamics (ACTUAL VALUES, not magnitude)
    ax5 = fig.add_subplot(gs[4])
    
    perturb_info = PERTURBATION_DESCRIPTIONS[scenario_name]
    var_type = perturb_info['var']
    var_label = perturb_info['var_label']
    unit_str = perturb_info['unit']
    
    if var_type == 'z':
        # Choke opening z(t)
        z_values = calc_z_perturbed(time_h * 3600, scenario_name)
        ax5.plot(time_h, z_values, color=scenario_color, linewidth=2, label='z(t)')
        ax5.fill_between(time_h, z_values - 0.005, z_values + 0.005, 
                        color=scenario_color, alpha=0.3)
        ax5.set_ylabel(f'{var_label}\n(fraction)', fontsize=10, fontweight='bold')
    
    elif var_type == 'wgc':
        # Gas-lift rate W_gc(t)
        wgc_values = calc_wgc_perturbed(time_h * 3600, scenario_name)
        ax5.plot(time_h, wgc_values, color=scenario_color, linewidth=2, label='W_gc(t)')
        ax5.fill_between(time_h, wgc_values * 0.98, wgc_values * 1.02, 
                        color=scenario_color, alpha=0.3)
        ax5.set_ylabel(f'{var_label}\n({unit_str})', fontsize=10, fontweight='bold')
    
    elif var_type == 'ps':
        # Separator pressure P_s(t)
        ps_values = calc_ps_perturbed(time_h * 3600, scenario_name)
        ps_bar = ps_values / 100000  # Convert Pa to bar
        ax5.plot(time_h, ps_bar, color=scenario_color, linewidth=2, label='P_s(t)')
        ax5.fill_between(time_h, ps_bar * 0.995, ps_bar * 1.005, 
                        color=scenario_color, alpha=0.3)
        ax5.set_ylabel(f'{var_label}\n(bar)', fontsize=10, fontweight='bold')
    
    elif var_type == 'pr':
        # Reservoir pressure P_r(t)
        pr_values = calc_pr_perturbed(time_h * 3600, scenario_name)
        pr_bar = pr_values / 100000  # Convert Pa to bar
        ax5.plot(time_h, pr_bar, color=scenario_color, linewidth=2, label='P_r(t)')
        ax5.fill_between(time_h, pr_bar - 5, pr_bar + 5, 
                        color=scenario_color, alpha=0.3)
        ax5.set_ylabel(f'{var_label}\n(bar)', fontsize=10, fontweight='bold')
    
    elif var_type == 'bsw':
        # BSW step change with onset and duration
        bsw_values = calc_bsw_perturbed(time_h * 3600, scenario_name)
        ax5.axhline(y=13.04, color='lightgray', linestyle='--', linewidth=2, label='BSW baseline (13.04%)', alpha=0.7)
        ax5.plot(time_h, bsw_values, color=scenario_color, linewidth=2, label='BSW perturbed (25%)')
        ax5.set_ylabel('BSW (%)', fontsize=10, fontweight='bold')
        ax5.set_ylim([10, 30])
        ax5.legend(loc='upper right', fontsize=9)
    
    elif var_type == 'alpha_gr':
        # AlphaGr step change with onset and duration
        alpha_values = calc_alpha_gr_perturbed(time_h * 3600, scenario_name)
        alpha_base = 0.0188 * 100  # Convert to percentage
        alpha_new = 0.025 * 100
        ax5.axhline(y=alpha_base, color='lightgray', linestyle='--', linewidth=2, label=f'α_gr baseline ({alpha_base:.2f}%)', alpha=0.7)
        ax5.plot(time_h, alpha_values * 100, color=scenario_color, linewidth=2, label=f'α_gr perturbed ({alpha_new:.2f}%)')
        ax5.set_ylabel('Gas Fraction α_gr (%)', fontsize=10, fontweight='bold')
        ax5.set_ylim([1.5, 3.0])
        ax5.legend(loc='upper right', fontsize=9)
    
    elif var_type == 'multi':
        # Multiple perturbations - show all three
        ax5_twin1 = ax5.twinx()
        ax5_twin2 = ax5.twinx()
        ax5_twin2.spines['right'].set_position(('outward', 60))
        
        # Plot 1: Choke
        z_values = calc_z_perturbed(time_h * 3600, scenario_name)
        line1 = ax5.plot(time_h, z_values, color='red', linewidth=1.5, linestyle='-', label='z(t) [left]', alpha=0.7)
        ax5.set_ylabel('Choke z(t)', fontsize=9, fontweight='bold', color='red')
        ax5.set_ylim([0, 0.3])
        ax5.tick_params(axis='y', labelcolor='red')
        
        # Plot 2: GL rate
        wgc_values = calc_wgc_perturbed(time_h * 3600, scenario_name)
        wgc_kd = wgc_values
        line2 = ax5_twin1.plot(time_h, wgc_kd, color='orange', linewidth=1.5, linestyle='--', label='W_gc(t) [center]', alpha=0.7)
        ax5_twin1.set_ylabel('Gas-Lift W_gc (kg/d)', fontsize=9, fontweight='bold', color='orange')
        ax5_twin1.tick_params(axis='y', labelcolor='orange')
        
        # Plot 3: Reservoir pressure
        pr_values = calc_pr_perturbed(time_h * 3600, scenario_name)
        pr_bar = pr_values / 100000
        line3 = ax5_twin2.plot(time_h, pr_bar, color='brown', linewidth=1.5, linestyle=':', label='P_r(t) [right]', alpha=0.7)
        ax5_twin2.set_ylabel('Reservoir P_r (bar)', fontsize=9, fontweight='bold', color='brown')
        ax5_twin2.tick_params(axis='y', labelcolor='brown')
        
        # Combined legend
        lines = line1 + line2 + line3
        labels = [l.get_label() for l in lines]
        ax5.legend(lines, labels, loc='upper left', fontsize=8)
    
    ax5.set_xlabel('Time (hours)', fontsize=10, fontweight='bold')
    ax5.grid(True, alpha=0.3)
    if var_type != 'multi':
        ax5.legend(loc='upper left', fontsize=9)
    ax5.set_title(f"Perturbation Values: {perturb_info['param']}", fontsize=10, style='italic', fontweight='bold')
    
    plt.tight_layout()
    fig.savefig(VIZ_DIR / f"01_temporal_{scenario_name}.png", dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✓ Generated: 01_temporal_{scenario_name}.png")


def create_comparison_figure():
    """
    Compare all scenarios for key variables (P_pdg and W_lout)
    Side-by-side: All scenarios on same axis
    """
    fig, axes = plt.subplots(2, 1, figsize=(16, 10))
    
    # Load all scenarios
    scenarios_data = {}
    for scenario_name in SCENARIOS.keys():
        scenarios_data[scenario_name] = load_scenario_data(scenario_name)
    
    # Plot 1: P_pdg Comparison
    ax_pdg = axes[0]
    for scenario_name, df in scenarios_data.items():
        color = SCENARIOS[scenario_name]['color']
        label = SCENARIOS[scenario_name]['label']
        time_h = df['time_h'].values
        # Downsample for clarity (every 10th point)
        ax_pdg.plot(time_h[::10], df['P_pdg_bar'].values[::10], 
                   color=color, linewidth=1, alpha=0.7, label=label)
    
    ax_pdg.set_ylabel('P_pdg (bar)', fontsize=12, fontweight='bold')
    ax_pdg.set_title('PHASE 3: Downhole Pressure - All Scenarios Comparison', 
                     fontsize=13, fontweight='bold')
    ax_pdg.grid(True, alpha=0.3)
    ax_pdg.legend(loc='best', ncol=2, fontsize=9)
    ax_pdg.set_ylim(-500, 5500)  # Include extreme ranges
    
    # Plot 2: W_lout Comparison
    ax_wl = axes[1]
    for scenario_name, df in scenarios_data.items():
        color = SCENARIOS[scenario_name]['color']
        label = SCENARIOS[scenario_name]['label']
        time_h = df['time_h'].values
        # Downsample for clarity
        ax_wl.plot(time_h[::10], df['W_lout_kg_s'].values[::10], 
                  color=color, linewidth=1, alpha=0.7, label=label)
    
    ax_wl.set_ylabel('W_lout (kg/s)', fontsize=12, fontweight='bold')
    ax_wl.set_xlabel('Time (hours)', fontsize=12, fontweight='bold')
    ax_wl.set_title('PHASE 3: Liquid Production Rate - All Scenarios Comparison', 
                    fontsize=13, fontweight='bold')
    ax_wl.grid(True, alpha=0.3)
    ax_wl.legend(loc='best', ncol=2, fontsize=9)
    ax_wl.set_ylim(-10, 150)
    
    plt.tight_layout()
    fig.savefig(VIZ_DIR / "02_comparison_all_scenarios.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✓ Generated: 02_comparison_all_scenarios.png")


def create_perturbation_zoom_figures():
    """
    Create zoomed-in views of perturbation regions for step/drift scenarios
    """
    zoom_specs = {
        'S1_ChokeStepClose': {'t_start': 70, 't_end': 130, 'title': 'Choke Step Close - Perturbation Region'},
        'S3_ChokeDrift': {'t_start': 45, 't_end': 150, 'title': 'Choke Drift - Early Evolution'},
        'S6_ReservoirDrift': {'t_start': 0, 't_end': 100, 'title': 'Reservoir Drift - Complete History'},
        'S9_Combined': {'t_start': 0, 't_end': 200, 'title': 'Combined Perturbations - Full Evolution'},
    }
    
    for scenario_name, zoom_info in zoom_specs.items():
        df = load_scenario_data(scenario_name)
        time_h = df['time_h'].values
        
        # Filter to zoom range
        mask = (time_h >= zoom_info['t_start']) & (time_h <= zoom_info['t_end'])
        time_zoom = time_h[mask]
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        color = SCENARIOS[scenario_name]['color']
        
        # P_pdg
        ax = axes[0, 0]
        ax.plot(time_zoom, df['P_pdg_bar'].values[mask], color=color, linewidth=1.5)
        ax.set_ylabel('P_pdg (bar)', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_title('Downhole Pressure')
        
        # P_rb
        ax = axes[0, 1]
        ax.plot(time_zoom, df['P_rb_bar'].values[mask], color=color, linewidth=1.5)
        ax.set_ylabel('P_rb (bar)', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_title('Riser Base Pressure')
        
        # W_lout
        ax = axes[1, 0]
        ax.plot(time_zoom, df['W_lout_kg_s'].values[mask], color=color, linewidth=1.5)
        ax.set_ylabel('W_lout (kg/s)', fontweight='bold')
        ax.set_xlabel('Time (hours)', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_title('Liquid Production Rate')
        
        # W_gout
        ax = axes[1, 1]
        ax.plot(time_zoom, df['W_gout_kg_s'].values[mask], color=color, linewidth=1.5)
        ax.set_ylabel('W_gout (kg/s)', fontweight='bold')
        ax.set_xlabel('Time (hours)', fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_title('Gas Production Rate')
        
        fig.suptitle(f"{zoom_info['title']} ({zoom_info['t_start']}-{zoom_info['t_end']}h)", 
                     fontsize=13, fontweight='bold', y=0.995)
        plt.tight_layout()
        
        fig.savefig(VIZ_DIR / f"03_zoom_{scenario_name}.png", dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ Generated: 03_zoom_{scenario_name}.png")


def create_scenario_severity_heatmap():
    """
    Create a heatmap showing severity metrics for each scenario
    Metrics: P_pdg_mean, P_pdg_std, W_lout_mean, W_lout_std, Divergence_flag
    """
    metrics = []
    scenario_labels = []
    
    for scenario_name in SCENARIOS.keys():
        df = load_scenario_data(scenario_name)
        
        # Check for divergence (very large values or negative production)
        divergence = 1 if (df['P_pdg_bar'].std() > 1000 or (df['W_lout_kg_s'] < 0).any()) else 0
        
        metrics.append([
            df['P_pdg_bar'].mean(),
            df['P_pdg_bar'].std(),
            df['W_lout_kg_s'].mean(),
            abs(df['W_lout_kg_s'].std()),
            divergence * 100
        ])
        scenario_labels.append(SCENARIOS[scenario_name]['label'])
    
    metrics = np.array(metrics)
    
    # Normalize metrics for heatmap (0-1 scale)
    metrics_norm = np.zeros_like(metrics, dtype=float)
    for i in range(metrics.shape[1]):
        col_min, col_max = metrics[:, i].min(), metrics[:, i].max()
        if col_max > col_min:
            metrics_norm[:, i] = (metrics[:, i] - col_min) / (col_max - col_min)
        else:
            metrics_norm[:, i] = 0.5
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    im = ax.imshow(metrics_norm, cmap='RdYlGn_r', aspect='auto', vmin=0, vmax=1)
    
    ax.set_xticks(np.arange(5))
    ax.set_yticks(np.arange(len(scenario_labels)))
    ax.set_xticklabels(['P_pdg Mean', 'P_pdg Std', 'W_lout Mean', 'W_lout Std', 'Divergence'], 
                       fontsize=10)
    ax.set_yticklabels(scenario_labels, fontsize=10)
    
    # Add text annotations
    for i in range(len(scenario_labels)):
        for j in range(5):
            if j == 0:
                text = f"{metrics[i, j]:.0f}"
            elif j == 1:
                text = f"{metrics[i, j]:.0f}"
            elif j == 2:
                text = f"{metrics[i, j]:.2f}"
            elif j == 3:
                text = f"{metrics[i, j]:.2f}"
            else:
                text = f"{metrics[i, j]:.0f}%"
            
            color = 'white' if metrics_norm[i, j] > 0.5 else 'black'
            ax.text(j, i, text, ha='center', va='center', color=color, fontsize=8, fontweight='bold')
    
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Normalized Severity (0=Low → 1=High)', fontweight='bold')
    
    ax.set_title('PHASE 3: Scenario Severity Heatmap', fontsize=13, fontweight='bold', pad=20)
    plt.tight_layout()
    fig.savefig(VIZ_DIR / "04_severity_heatmap.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✓ Generated: 04_severity_heatmap.png")


def create_statistical_summary_figure():
    """
    Create summary statistics figure with key metrics for each scenario
    """
    fig = plt.figure(figsize=(16, 10))
    gs = GridSpec(3, 2, figure=fig, hspace=0.35, wspace=0.3)
    
    scenarios_list = list(SCENARIOS.keys())
    colors_list = [SCENARIOS[s]['color'] for s in scenarios_list]
    labels_list = [SCENARIOS[s]['label'] for s in scenarios_list]
    
    stats_data = {}
    for scenario_name in scenarios_list:
        df = load_scenario_data(scenario_name)
        stats_data[scenario_name] = {
            'P_pdg_mean': df['P_pdg_bar'].mean(),
            'P_pdg_std': df['P_pdg_bar'].std(),
            'W_lout_mean': df['W_lout_kg_s'].mean(),
            'W_lout_std': df['W_lout_kg_s'].std(),
            'P_pdg_max': df['P_pdg_bar'].max(),
            'P_pdg_min': df['P_pdg_bar'].min(),
        }
    
    # 1. P_pdg Mean
    ax = fig.add_subplot(gs[0, 0])
    values = [stats_data[s]['P_pdg_mean'] for s in scenarios_list]
    ax.bar(range(len(scenarios_list)), values, color=colors_list, alpha=0.7, edgecolor='black')
    ax.set_ylabel('Pressure (bar)', fontweight='bold')
    ax.set_title('Mean Downhole Pressure', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_xticks(range(len(scenarios_list)))
    ax.set_xticklabels([f"S{i}" for i in range(len(scenarios_list))], fontsize=9)
    
    # 2. P_pdg Standard Deviation
    ax = fig.add_subplot(gs[0, 1])
    values = [stats_data[s]['P_pdg_std'] for s in scenarios_list]
    ax.bar(range(len(scenarios_list)), values, color=colors_list, alpha=0.7, edgecolor='black')
    ax.set_ylabel('Std Dev (bar)', fontweight='bold')
    ax.set_title('P_pdg Variability (Oscillation Amplitude)', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_xticks(range(len(scenarios_list)))
    ax.set_xticklabels([f"S{i}" for i in range(len(scenarios_list))], fontsize=9)
    
    # 3. W_lout Mean
    ax = fig.add_subplot(gs[1, 0])
    values = [stats_data[s]['W_lout_mean'] for s in scenarios_list]
    ax.bar(range(len(scenarios_list)), values, color=colors_list, alpha=0.7, edgecolor='black')
    ax.set_ylabel('Production (kg/s)', fontweight='bold')
    ax.set_title('Mean Liquid Production Rate', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_xticks(range(len(scenarios_list)))
    ax.set_xticklabels([f"S{i}" for i in range(len(scenarios_list))], fontsize=9)
    
    # 4. W_lout Variability
    ax = fig.add_subplot(gs[1, 1])
    values = [stats_data[s]['W_lout_std'] for s in scenarios_list]
    ax.bar(range(len(scenarios_list)), values, color=colors_list, alpha=0.7, edgecolor='black')
    ax.set_ylabel('Std Dev (kg/s)', fontweight='bold')
    ax.set_title('W_lout Variability', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_xticks(range(len(scenarios_list)))
    ax.set_xticklabels([f"S{i}" for i in range(len(scenarios_list))], fontsize=9)
    
    # 5. P_pdg Range (Max - Min)
    ax = fig.add_subplot(gs[2, 0])
    values = [stats_data[s]['P_pdg_max'] - stats_data[s]['P_pdg_min'] for s in scenarios_list]
    ax.bar(range(len(scenarios_list)), values, color=colors_list, alpha=0.7, edgecolor='black')
    ax.set_ylabel('Range (bar)', fontweight='bold')
    ax.set_xlabel('Scenario', fontweight='bold')
    ax.set_title('P_pdg Operating Range', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_xticks(range(len(scenarios_list)))
    ax.set_xticklabels([f"S{i}" for i in range(len(scenarios_list))], fontsize=9)
    
    # 6. Comparison vs Baseline
    ax = fig.add_subplot(gs[2, 1])
    baseline_pdg = stats_data['S0_Baseline']['P_pdg_mean']
    values = [(stats_data[s]['P_pdg_mean'] - baseline_pdg) / baseline_pdg * 100 for s in scenarios_list]
    colors_dev = ['green' if v > -5 and v < 5 else ('red' if v < 0 else 'orange') for v in values]
    ax.bar(range(len(scenarios_list)), values, color=colors_dev, alpha=0.7, edgecolor='black')
    ax.axhline(y=0, color='black', linestyle='--', linewidth=1)
    ax.set_ylabel('Deviation (%)', fontweight='bold')
    ax.set_xlabel('Scenario', fontweight='bold')
    ax.set_title('Mean Pressure Deviation from Baseline', fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_xticks(range(len(scenarios_list)))
    ax.set_xticklabels([f"S{i}" for i in range(len(scenarios_list))], fontsize=9)
    
    fig.suptitle('PHASE 3: Statistical Summary Across All Scenarios', 
                 fontsize=14, fontweight='bold', y=0.995)
    plt.tight_layout()
    fig.savefig(VIZ_DIR / "05_statistics_summary.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✓ Generated: 05_statistics_summary.png")


def create_diagnostics_chart():
    """
    Create a diagnostic chart showing fault signatures for IC detection
    Useful for feature extraction and threshold definition
    """
    fig, axes = plt.subplots(5, 2, figsize=(15, 14))
    fig.suptitle('PHASE 3: Fault Signature Diagnostics (IC Feature Extraction)', 
                 fontsize=14, fontweight='bold', y=0.995)
    
    # Key scenarios to analyze
    key_scenarios = ['S0_Baseline', 'S1_ChokeStepClose', 'S3_ChokeDrift', 
                     'S6_ReservoirDrift', 'S9_Combined']
    
    for idx, scenario_name in enumerate(key_scenarios):
        df = load_scenario_data(scenario_name)
        time_h = df['time_h'].values
        color = SCENARIOS[scenario_name]['color']
        label = SCENARIOS[scenario_name]['label']
        
        # Left column: Raw signal
        ax = axes[idx, 0]
        ax.plot(time_h[::5], df['P_pdg_bar'].values[::5], color=color, linewidth=1, label='P_pdg')
        ax.fill_between(time_h[::5], df['P_pdg_bar'].values[::5] - df['P_pdg_bar'].std(), 
                        df['P_pdg_bar'].values[::5] + df['P_pdg_bar'].std(), 
                        color=color, alpha=0.2)
        ax.set_ylabel('Pressure (bar)', fontweight='bold', fontsize=9)
        ax.set_title(f"{label} - Signal", fontweight='bold', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        # Right column: Rate of change (derivative)
        ax = axes[idx, 1]
        dp_dt = np.gradient(df['P_pdg_bar'].values, time_h * 3600)  # Convert to bar/s
        ax.plot(time_h[::5], dp_dt[::5], color=color, linewidth=1, label='dP/dt')
        ax.set_ylabel('Rate (bar/s)', fontweight='bold', fontsize=9)
        ax.set_title(f"{label} - Pressure Gradient", fontweight='bold', fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5, alpha=0.5)
    
    axes[-1, 0].set_xlabel('Time (hours)', fontweight='bold', fontsize=9)
    axes[-1, 1].set_xlabel('Time (hours)', fontweight='bold', fontsize=9)
    
    plt.tight_layout()
    fig.savefig(VIZ_DIR / "06_diagnostics_signatures.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("✓ Generated: 06_diagnostics_signatures.png")


def main():
    """Execute all visualizations"""
    print("\n" + "="*70)
    print("PHASE 3 VISUALIZATION SUITE - Starting")
    print("="*70 + "\n")
    
    print("📊 Generating temporal analysis figures (5-subplot format)...")
    for scenario_name in SCENARIOS.keys():
        create_temporal_analysis_figure(scenario_name)
    
    print("\n📊 Generating comparison figure (all scenarios)...")
    create_comparison_figure()
    
    print("\n📊 Generating perturbation zoom figures...")
    create_perturbation_zoom_figures()
    
    print("\n📊 Generating severity heatmap...")
    create_scenario_severity_heatmap()
    
    print("\n📊 Generating statistical summary...")
    create_statistical_summary_figure()
    
    print("\n📊 Generating diagnostics chart (IC features)...")
    create_diagnostics_chart()
    
    print("\n" + "="*70)
    print(f"✓ ALL VISUALIZATIONS COMPLETE")
    print(f"📁 Output directory: {VIZ_DIR}")
    print("="*70 + "\n")
    
    # List generated files
    viz_files = sorted(VIZ_DIR.glob("*.png"))
    print("Generated Files:")
    for i, f in enumerate(viz_files, 1):
        print(f"  {i:2d}. {f.name}")
    
    print(f"\n✓ Total: {len(viz_files)} visualization files created")


if __name__ == "__main__":
    main()
