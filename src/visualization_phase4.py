"""
Phase 4 Visualization Script
=============================

Creates comprehensive visualizations comparing fault-injected signals with clean baselines.
MODE: Multiple fault types (DRIFT, ZERO, BIAS, NOISE, FREEZE, HYSTERESIS, DESCALIB)

MAJOR CHANGES:
- Plot B: Added full-width Choke dynamics plot (gs[1, :])
- Plot C: Integrated histogram as independent subplot + dual-axis with Choke behavior
- Plot D: Residual fault signature (gs[2, 3:])
- Removed standalone correlation plot

FIXES APPLIED:
- Bug #1: Use CSV 'sensor' column + explicit SENSOR_COLUMN_MAP
- Bug #2: Stratified sampling by scenario with sensor diversity
- Bug #3: Skip files if columns missing
"""

import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy import stats
from matplotlib.gridspec import GridSpec
from tqdm import tqdm
import logging

# Configure seaborn and matplotlib
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (18, 12)
plt.rcParams['font.size'] = 9

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('visualization_phase4.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Phase4VisualizationEngine:
    """Generate Phase 4 visualizations with multiple fault types"""
    
    # SENSOR → COLUMN MAPPING
    SENSOR_COLUMN_MAP = {
        'PDG': ('P_pdg_bar_clean', 'P_pdg_bar_faulted'),
        'TPT': ('P_rb_bar_clean', 'P_rb_bar_faulted'),
        'Ptop': ('P_rt_bar_clean', 'P_rt_bar_faulted'),
        'W_GL': ('W_gout_kg_s_clean', 'W_gout_kg_s_faulted'),
        'W_lout': ('W_lout_kg_s_clean', 'W_lout_kg_s_faulted'),
    }
    
    # SCENARIO DESCRIPTIONS FOR CHOKE DYNAMICS
    SCENARIO_LABELS = {
        'S0': 'Baseline (Constant Choke)',
        'S1': 'Choke Step Close',
        'S2': 'Choke Step Open',
        'S3': 'Choke Drift',
        'S4': 'GL Tunedown',
        'S5': 'Sep Pressure Up',
        'S6': 'Reservoir Drift',
        'S7': 'BSW Increase',
        'S8': 'Alpha Gr Change',
        'S9': 'Combined Perturbations',
    }
    
    def __init__(self, phase4_dir='./outputs_phase4', phase3_dir='./outputs_phase3',
                 output_dir='./outputs_phase4/visualization_phase4'):
        self.phase4_dir = Path(phase4_dir)
        self.phase3_dir = Path(phase3_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.scenarios_dir = self.phase4_dir / 'scenarios_with_sensor_faults'
        
        # Cache Phase 3 data
        self.phase3_data = {}
        self._load_phase3_data()
        
        logger.info(f"Initialized enhanced visualization engine. Output: {self.output_dir}")
        
    def _load_phase3_data(self):
        """Load Phase 3 scenario data for reference"""
        scenario_files = {
            'S0': 'S0_Baseline.csv',
            'S1': 'S1_ChokeStepClose.csv',
            'S2': 'S2_ChokeStepOpen.csv',
            'S3': 'S3_ChokeDrift.csv',
            'S4': 'S4_GLTuneDown.csv',
            'S5': 'S5_SepPressureUp.csv',
            'S6': 'S6_ReservoirDrift.csv',
            'S7': 'S7_BSWIncrease.csv',
            'S8': 'S8_AlphaGrChange.csv',
            'S9': 'S9_Combined.csv',
        }
        
        for scenario, filename in scenario_files.items():
            try:
                path = self.phase3_dir / filename
                if path.exists():
                    self.phase3_data[scenario] = pd.read_csv(path)
                    logger.debug(f"Loaded Phase 3 {scenario}: {filename}")
                else:
                    logger.debug(f"Phase 3 file not found: {filename}")
            except Exception as e:
                logger.debug(f"Could not load Phase 3 {scenario}: {e}")
    
    def _get_choke_dynamics_plot(self, scenario, ax):
        """
        Generate plot showing manipulated variable dynamics.
        - S0: Constant line (baseline)
        - S1-S8: Representative perturbation dynamics
        - S9: Multiple perturbations
        """
        try:
            if scenario not in self.phase3_data:
                ax.text(0.5, 0.5, f'No Phase 3 data for {scenario}', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=10)
                ax.set_title(f'{scenario}: {self.SCENARIO_LABELS.get(scenario, "Unknown")}', 
                            fontsize=11, fontweight='bold')
                return
            
            df_phase3 = self.phase3_data[scenario]
            time_h = df_phase3['time_h'].values
            
            if scenario == 'S0':
                # Baseline: constant value
                #Use normalized control output (e.g., W_gout_kg_s normalized)
                if 'W_gout_kg_s' in df_phase3.columns:
                    baseline_flow = df_phase3['W_gout_kg_s'].values
                    ax.axhline(y=baseline_flow.mean(), color='blue', linewidth=3, 
                              label='Choke Position (Nominal)', linestyle='-')
                    ax.fill_between(time_h, baseline_flow.mean() - baseline_flow.std()*0.5, 
                                   baseline_flow.mean() + baseline_flow.std()*0.5, 
                                   alpha=0.1, color='blue')
            
            elif scenario == 'S9':
                # Combined: Show control response overlay of multiple outputs
                for col, color, label in [('P_pdg_bar', 'red', 'PDG Response'),
                                         ('P_rb_bar', 'orange', 'RB Response'),
                                         ('W_gout_kg_s', 'green', 'Gas Output')]:
                    if col in df_phase3.columns:
                        values = df_phase3[col].values
                        normalized = (values - values.min()) / (values.max() - values.min() + 1e-6)
                        ax.plot(time_h, normalized, label=label, linewidth=2, alpha=0.7)
            
            else:
                # S1-S8: Show primary controlled output
                if 'W_gout_kg_s' in df_phase3.columns:
                    values = df_phase3['W_gout_kg_s'].values
                    ax.plot(time_h, values, color='darkblue', linewidth=2.5, 
                           label='Gas Output (Choke-Controlled)')
                    ax.fill_between(time_h, values - values.std()*0.5, 
                                   values + values.std()*0.5, alpha=0.15, color='blue')
            
            ax.set_xlabel('Time (hours)', fontsize=10, fontweight='bold')
            ax.set_ylabel('Control Variable Response', fontsize=10, fontweight='bold')
            ax.set_title(f'{scenario}: {self.SCENARIO_LABELS.get(scenario, "Unknown")}', 
                        fontsize=11, fontweight='bold')
            ax.legend(loc='best', fontsize=8)
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            logger.warning(f"Error plotting Choke dynamics for {scenario}: {e}")
            ax.text(0.5, 0.5, f'Error: {str(e)[:30]}', ha='center', va='center', 
                   transform=ax.transAxes, fontsize=9)
    
    def _get_representative_files(self, max_samples=100):
        """Select representative files for visualization (STRATIFIED BY SCENARIO)"""
        all_files = list(self.scenarios_dir.glob('*.csv'))
        logger.info(f"Found {len(all_files)} CSV files")
        
        # Organize files by scenario
        scenarios_dict = {}
        for f in all_files:
            scenario = f.name.split('_')[0]
            if scenario not in scenarios_dict:
                scenarios_dict[scenario] = []
            scenarios_dict[scenario].append(f)
        
        logger.info(f"Organized into {len(scenarios_dict)} scenarios: {sorted(scenarios_dict.keys())}")
        
        selected = []
        
        # For each scenario, select diverse examples
        for scenario in sorted(scenarios_dict.keys()):
            scenario_files = scenarios_dict[scenario]
            
            # Group by sensor to ensure diversity
            sensor_groups = {}
            for f in scenario_files:
                try:
                    df = pd.read_csv(f)
                    sensor = df['sensor'].iloc[0]
                    if sensor not in sensor_groups:
                        sensor_groups[sensor] = []
                    sensor_groups[sensor].append(f)
                except Exception as e:
                    logger.warning(f"Could not read {f.name}: {e}")
                    continue
            
            # From each sensor group, take 1-2 examples
            for sensor in sorted(sensor_groups.keys()):
                files = sensor_groups[sensor]
                
                # Take first file from this sensor for this scenario
                if files:
                    selected.append(files[0])
                
                # If multiple sensors AND space, take one more with different fault type
                if len(files) > 1 and len(selected) < max_samples and len(sensor_groups) > 1:
                    first_fault_type = files[0].name.split('_')[3] if len(files[0].name.split('_')) > 3 else 'freeze'
                    alternate = [f for f in files if len(f.name.split('_')) > 3 and f.name.split('_')[3] != first_fault_type]
                    if alternate and len(selected) < max_samples:
                        selected.append(alternate[0])
            
            if len(selected) >= max_samples:
                break
        
        result = selected[:max_samples]
        logger.info(f"Selected {len(result)} files for visualization")
        return result
    
    def plot_before_after_comparison_enhanced(self, csv_file):
        """Create enhanced before/after fault injection comparison plot"""
        try:
            df = pd.read_csv(csv_file)
            
            # GET SENSOR INFO FROM CSV
            sensor_faulted = df['sensor'].iloc[0]
            fault_type = df['fault_type'].iloc[0]
            severity = df['fault_severity'].iloc[0]
            scenario = csv_file.name.split('_')[0]
            
            if sensor_faulted not in self.SENSOR_COLUMN_MAP:
                logger.warning(f"Sensor '{sensor_faulted}' not in mapping for {csv_file.name}")
                return False
            
            clean_col, faulted_col = self.SENSOR_COLUMN_MAP[sensor_faulted]
            
            # SKIP IF COLUMNS DON'T EXIST
            if clean_col not in df.columns or faulted_col not in df.columns:
                logger.warning(f"Missing columns for {csv_file.name}: {clean_col}, {faulted_col}")
                return False
            
            time_h = df['time_h'].values
            
            # Create figure with enhanced GridSpec (3 rows, 5 cols)
            fig = plt.figure(figsize=(18, 12))
            gs = GridSpec(3, 5, figure=fig, hspace=0.35, wspace=0.3)
            
            # ========== PLOT A: All sensors normalized (ROW 0, spanning both columns) ==========
            ax_main = fig.add_subplot(gs[0, :])
            
            sensor_cols = [col for col in df.columns if col.endswith('_bar') or col.endswith('_kg_s')]
            sensor_cols = [col for col in sensor_cols if 'clean' not in col and 'faulted' not in col]
            
            for col in sensor_cols[:5]:
                if col in df.columns:
                    values = df[col].values
                    normalized = (values - values.min()) / (values.max() - values.min() + 1e-6)
                    ax_main.plot(time_h, normalized, label=col.replace('_bar', '').replace('_kg_s', ''),
                                linewidth=1.5, alpha=0.7)
            
            # Highlight fault window
            if 'fault_active' in df.columns:
                fault_active = df['fault_active'].values
                transitions = np.diff(fault_active.astype(int))
                onset_idx = np.where(transitions == 1)[0]
                offset_idx = np.where(transitions == -1)[0]
                
                if len(onset_idx) > 0 and len(offset_idx) > 0:
                    t_onset = time_h[onset_idx[0]]
                    t_offset = time_h[offset_idx[0]]
                    ax_main.axvspan(t_onset, t_offset, alpha=0.2, color='red', label='Fault Active')
            
            ax_main.set_xlabel('Time (hours)', fontsize=11, fontweight='bold')
            ax_main.set_ylabel('Normalized Value', fontsize=11, fontweight='bold')
            ax_main.set_title(f'{scenario} - {sensor_faulted} {fault_type.upper()} ({severity.upper()}) - All Sensors Response',
                            fontsize=12, fontweight='bold')
            ax_main.legend(loc='upper left', fontsize=8, ncol=3)
            ax_main.grid(True, alpha=0.3)
            
            # ========== PLOT B: Manipulated Variable Dynamics (ROW 1, spanning both columns) ==========
            ax_choke = fig.add_subplot(gs[1, :])
            self._get_choke_dynamics_plot(scenario, ax_choke)
            
            # ========== PLOT C: Faulted Sensor + Choke Secondary Axis (gs[2, :2]) ==========
            ax_sensor = fig.add_subplot(gs[2, :2])
            
            # Primary axis: Clean vs Faulted
            line_clean = ax_sensor.plot(time_h, df[clean_col].values, 'g-', linewidth=2.5, 
                                       label='Clean Signal', alpha=0.8)
            line_faulted = ax_sensor.plot(time_h, df[faulted_col].values, 'r-', linewidth=2.5, 
                                         label='Faulted Signal', alpha=0.8)
            
            # Highlight fault window
            if 'fault_active' in df.columns:
                fault_active = df['fault_active'].values
                transitions = np.diff(fault_active.astype(int))
                onset_idx = np.where(transitions == 1)[0]
                offset_idx = np.where(transitions == -1)[0]
                if len(onset_idx) > 0 and len(offset_idx) > 0:
                    t_onset = time_h[onset_idx[0]]
                    t_offset = time_h[offset_idx[0]]
                    ax_sensor.axvspan(t_onset, t_offset, alpha=0.15, color='red')
            
            ax_sensor.set_ylabel(f'{sensor_faulted} Value (bar/kg·s)', fontsize=10, fontweight='bold', color='darkred')
            ax_sensor.set_xlabel('Time (hours)', fontsize=10, fontweight='bold')
            ax_sensor.set_title(f'{sensor_faulted}: Clean vs {fault_type.upper()}', fontsize=11, fontweight='bold')
            ax_sensor.tick_params(axis='y', labelcolor='darkred')
            ax_sensor.grid(True, alpha=0.3)
            
            # Secondary axis: Choke dynamics (only if not S0 or S9)
            if scenario not in ['S0', 'S9'] and scenario in self.phase3_data:
                ax_choke2 = ax_sensor.twinx()
                df_phase3 = self.phase3_data[scenario]
                if 'W_gout_kg_s' in df_phase3.columns and len(df_phase3) == len(df):
                    ax_choke2.plot(time_h, df_phase3['W_gout_kg_s'].values, 'b--', 
                                  linewidth=2, alpha=0.6, label='Choke Control')
                    ax_choke2.set_ylabel('Gas Output (W_gout)', fontsize=9, fontweight='bold', color='blue')
                    ax_choke2.tick_params(axis='y', labelcolor='blue')
            
            # ========== PLOT D: Histogram (dedicated subplot gs[2, 2]) ==========
            ax_hist = fig.add_subplot(gs[2, 2])
            fault_vals = df[faulted_col].values
            fault_active = df['fault_active'].values
            
            active_vals = fault_vals[fault_active > 0] if any(fault_active > 0) else []
            inactive_vals = fault_vals[fault_active == 0]
            
            if len(active_vals) > 5 and len(inactive_vals) > 5:
                ax_hist.hist([inactive_vals, active_vals], bins=20, orientation='vertical',
                           label=['No Fault', 'Fault Active'], color=['green', 'red'], 
                           alpha=0.7, edgecolor='black')
                ax_hist.set_xlabel(f'{sensor_faulted} Value Range', fontsize=9, fontweight='bold')
                ax_hist.set_title('Value Distribution', fontsize=10, fontweight='bold')
                ax_hist.legend(loc='upper right', fontsize=8)
                ax_hist.grid(True, alpha=0.2, axis='x')
                # Remove Y-axis to avoid overlap with secondary axis
                ax_hist.set_yticks([])
                ax_hist.spines['left'].set_visible(False)
            else:
                ax_hist.text(0.5, 0.5, 'Insufficient data', ha='center', va='center', 
                           transform=ax_hist.transAxes, fontsize=9)
                ax_hist.set_title('Value Distribution', fontsize=10, fontweight='bold')
                # Remove Y-axis
                ax_hist.set_yticks([])
                ax_hist.spines['left'].set_visible(False)
            
            # ========== PLOT E: Fault Signature - Residual (gs[2, 3:]) ==========
            ax_residual = fig.add_subplot(gs[2, 3:])
            residual = df[faulted_col].values - df[clean_col].values
            scatter = ax_residual.scatter(time_h, residual, c=residual, cmap='RdYlGn_r', s=25, alpha=0.6)
            ax_residual.axhline(y=0, color='k', linestyle='--', linewidth=1.5, alpha=0.7)
            
            # Highlight fault window
            if 'fault_active' in df.columns:
                fault_active = df['fault_active'].values
                transitions = np.diff(fault_active.astype(int))
                onset_idx = np.where(transitions == 1)[0]
                offset_idx = np.where(transitions == -1)[0]
                if len(onset_idx) > 0 and len(offset_idx) > 0:
                    t_onset = time_h[onset_idx[0]]
                    t_offset = time_h[offset_idx[0]]
                    ax_residual.axvspan(t_onset, t_offset, alpha=0.15, color='red')
            
            ax_residual.set_ylabel('Residual (Faulted - Clean)', fontsize=10, fontweight='bold')
            ax_residual.set_xlabel('Time (hours)', fontsize=10, fontweight='bold')
            ax_residual.set_title('Fault Signature (Residual Pattern)', fontsize=11, fontweight='bold')
            ax_residual.grid(True, alpha=0.3)
            cbar = plt.colorbar(scatter, ax=ax_residual, label='Deviation')
            
            plt.tight_layout()
            
            # Save figure
            output_file = self.output_dir / f'comparison_{scenario}_{sensor_faulted}_{fault_type}_{severity}.png'
            plt.savefig(output_file, dpi=150, bbox_inches='tight')
            logger.debug(f"Saved: {output_file.name}")
            plt.close()
            return True
            
        except Exception as e:
            logger.error(f"Error plotting {csv_file.name}: {e}")
            return False
    
    def plot_fault_signatures(self):
        """Create sensor fault signature library (one page per fault type)"""
        logger.info("Creating fault signature library...")
        
        all_files = list(self.scenarios_dir.glob('*.csv'))
        fault_types = set()
        
        for f in all_files:
            try:
                df = pd.read_csv(f)
                fault_types.add(df['fault_type'].iloc[0])
            except:
                continue
        
        fault_types = sorted(list(fault_types))
        logger.info(f"Found fault types: {fault_types}")
        
        for fault_type in fault_types:
            try:
                fig, axes = plt.subplots(2, 3, figsize=(16, 10))
                fig.suptitle(f'SENSOR FAULT SIGNATURE LIBRARY: {fault_type.upper()} Faults\n' + 
                           'Residual patterns for IC detector training', fontsize=14, fontweight='bold')
                
                fault_files = [f for f in all_files if f.name.lower().count(fault_type) > 0]
                
                samples_per_severity = {}
                for severity in ['mild', 'moderate', 'severe']:
                    severity_files = [f for f in fault_files if severity in f.name.lower()]
                    if severity_files:
                        samples_per_severity[severity] = severity_files[0]
                
                axes = axes.flatten()
                plot_idx = 0
                
                for severity in ['mild', 'moderate', 'severe']:
                    if severity not in samples_per_severity or plot_idx >= len(axes):
                        continue
                    
                    csv_file = samples_per_severity[severity]
                    
                    try:
                        df = pd.read_csv(csv_file)
                        sensor = df['sensor'].iloc[0]
                        
                        if sensor in self.SENSOR_COLUMN_MAP:
                            clean_col, faulted_col = self.SENSOR_COLUMN_MAP[sensor]
                            
                            if clean_col in df.columns and faulted_col in df.columns:
                                time_h = df['time_h'].values
                                residual = df[faulted_col].values - df[clean_col].values
                                
                                scatter = axes[plot_idx].scatter(time_h, residual, 
                                                                c=residual, cmap='RdYlGn_r', s=20, alpha=0.6)
                                axes[plot_idx].axhline(y=0, color='k', linestyle='--', linewidth=1, alpha=0.5)
                                
                                if 'fault_active' in df.columns:
                                    fault_active = df['fault_active'].values
                                    transitions = np.diff(fault_active.astype(int))
                                    onset_idx = np.where(transitions == 1)[0]
                                    offset_idx = np.where(transitions == -1)[0]
                                    if len(onset_idx) > 0 and len(offset_idx) > 0:
                                        t_onset = time_h[onset_idx[0]]
                                        t_offset = time_h[offset_idx[0]]
                                        axes[plot_idx].axvspan(t_onset, t_offset, alpha=0.15, color='red')
                                
                                axes[plot_idx].set_title(f'{severity.capitalize()} - {sensor}', 
                                                        fontsize=10, fontweight='bold')
                                axes[plot_idx].set_ylabel('Residual', fontsize=9)
                                axes[plot_idx].set_xlabel('Time (hours)', fontsize=9)
                                axes[plot_idx].grid(True, alpha=0.3)
                                plt.colorbar(scatter, ax=axes[plot_idx], label='Deviation')
                                plot_idx += 1
                    except Exception as e:
                        logger.debug(f"Could not plot {csv_file.name}: {e}")
                        continue
                
                # Hide unused subplots
                for idx in range(plot_idx, len(axes)):
                    axes[idx].axis('off')
                
                plt.tight_layout()
                output_file = self.output_dir / f'fault_signature_{fault_type}.png'
                plt.savefig(output_file, dpi=150, bbox_inches='tight')
                logger.info(f"Saved: {output_file.name}")
                plt.close()
                
            except Exception as e:
                logger.error(f"Error creating signature plot for {fault_type}: {e}")
    
    def generate_all_visualizations(self):
        """Generate all enhanced Phase 4 visualizations"""
        logger.info("=" * 70)
        logger.info("PHASE 4 VISUALIZATION GENERATION STARTED (ENHANCED VERSION)")
        logger.info("=" * 70)
        
        representative_files = self._get_representative_files(max_samples=100)
        logger.info(f"Generating {len(representative_files)} enhanced comparison plots...")
        
        success_count = 0
        for csv_file in tqdm(representative_files, desc="Enhanced comparison plots"):
            if self.plot_before_after_comparison_enhanced(csv_file):
                success_count += 1
        
        logger.info(f"Successfully generated {success_count}/{len(representative_files)} comparison plots")
        
        self.plot_fault_signatures()
        
        total_files = len(list(self.output_dir.glob('*.png')))
        logger.info("=" * 70)
        logger.info(f"PHASE 4 ENHANCED VISUALIZATION COMPLETE")
        logger.info(f"Total PNG files generated: {total_files}")
        logger.info(f"Output directory: {self.output_dir}")
        logger.info("=" * 70)


if __name__ == '__main__':
    engine = Phase4VisualizationEngine()
    engine.generate_all_visualizations()
