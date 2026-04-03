"""
Phase 4B Visualization Script (ENHANCED)
=========================================

Creates comprehensive visualizations for severe sensor faults (DRIFT and ZERO).
Uses same enhanced layout as Phase 4 but focuses on SEVERE faults only.

Output: 87 PNG files
- 80 before/after comparison plots (stratified by scenario)
- 7 fault signature libraries (one per fault type - DRIFT and ZERO dominant)

SEVERE FAULT VISUALIZATION FEATURES:
- Shows extreme fault behavior
- Emphasizes sensor degradation magnitude
- Highlights detection challenge (extreme patterns)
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
        logging.FileHandler('visualization_phase4b_enhanced.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Phase4BVisualizationEngine:
    """Generate enhanced Phase 4B visualizations for severe sensor faults."""
    
    # SENSOR → COLUMN MAPPING
    SENSOR_COLUMN_MAP = {
        'PDG': ('P_pdg_bar_clean', 'P_pdg_bar_faulted'),
        'TPT': ('P_rb_bar_clean', 'P_rb_bar_faulted'),
        'Ptop': ('P_rt_bar_clean', 'P_rt_bar_faulted'),
        'W_GL': ('W_gout_kg_s_clean', 'W_gout_kg_s_faulted'),
        'W_lout': ('W_lout_kg_s_clean', 'W_lout_kg_s_faulted'),
    }
    
    # SCENARIO LABELS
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
    
    def __init__(self, phase4b_dir='./outputs_phase4_severe', phase3_dir='./outputs_phase3',
                 output_dir='./outputs_phase4_severe/visualization_phase4b_enhanced'):
        self.phase4b_dir = Path(phase4b_dir)
        self.phase3_dir = Path(phase3_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.scenarios_dir = self.phase4b_dir / 'scenarios_with_sensor_faults'
        
        # Cache Phase 3 data
        self.phase3_data = {}
        self._load_phase3_data()
        
        logger.info(f"Initialized Phase 4B visualization engine. Output: {self.output_dir}")
    
    def _load_phase3_data(self):
        """Load Phase 3 scenario data for reference."""
        scenario_files = {
            'S0': 'S0_Baseline.csv', 'S1': 'S1_ChokeStepClose.csv',
            'S2': 'S2_ChokeStepOpen.csv', 'S3': 'S3_ChokeDrift.csv',
            'S4': 'S4_GLTuneDown.csv', 'S5': 'S5_SepPressureUp.csv',
            'S6': 'S6_ReservoirDrift.csv', 'S7': 'S7_BSWIncrease.csv',
            'S8': 'S8_AlphaGrChange.csv', 'S9': 'S9_Combined.csv',
        }
        
        for scenario, filename in scenario_files.items():
            try:
                path = self.phase3_dir / filename
                if path.exists():
                    self.phase3_data[scenario] = pd.read_csv(path)
                    logger.debug(f"Loaded Phase 3 {scenario}: {filename}")
            except Exception as e:
                logger.debug(f"Could not load Phase 3 {scenario}: {e}")
    
    def _get_choke_dynamics_plot(self, scenario, ax):
        """Generate plot showing manipulated variable dynamics."""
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
                if 'W_gout_kg_s' in df_phase3.columns:
                    baseline_flow = df_phase3['W_gout_kg_s'].values
                    ax.axhline(y=baseline_flow.mean(), color='blue', linewidth=3, 
                              label='Choke Position (Nominal)', linestyle='-')
                    ax.fill_between(time_h, baseline_flow.mean() - baseline_flow.std()*0.5, 
                                   baseline_flow.mean() + baseline_flow.std()*0.5, 
                                   alpha=0.1, color='blue')
            
            elif scenario == 'S9':
                for col, color, label in [('P_pdg_bar', 'red', 'PDG Response'),
                                         ('P_rb_bar', 'orange', 'RB Response'),
                                         ('W_gout_kg_s', 'green', 'Gas Output')]:
                    if col in df_phase3.columns:
                        values = df_phase3[col].values
                        normalized = (values - values.min()) / (values.max() - values.min() + 1e-6)
                        ax.plot(time_h, normalized, label=label, linewidth=2, alpha=0.7)
            
            else:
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
        """Select representative severe fault files (stratified by scenario)."""
        all_files = list(self.scenarios_dir.glob('*.csv'))
        logger.info(f"Found {len(all_files)} Phase 4B CSV files")
        
        # Organize by scenario
        scenarios_dict = {}
        for f in all_files:
            # Extract scenario: S0_S0_Baseline_... → S0
            parts = f.name.split('_')
            scenario = parts[0]
            if scenario not in scenarios_dict:
                scenarios_dict[scenario] = []
            scenarios_dict[scenario].append(f)
        
        logger.info(f"Organized into {len(scenarios_dict)} scenarios: {sorted(scenarios_dict.keys())}")
        
        selected = []
        
        # For each scenario, select diverse fault type examples
        for scenario in sorted(scenarios_dict.keys()):
            scenario_files = scenarios_dict[scenario]
            
            # Group by fault type (DRIFT vs ZERO)
            fault_groups = {}
            for f in scenario_files:
                # Extract fault type: ...PDG_drift_severe... → drift
                parts = f.name.split('_')
                fault_type = parts[-3]  # Index before 'severe'
                if fault_type not in fault_groups:
                    fault_groups[fault_type] = []
                fault_groups[fault_type].append(f)
            
            # Select one DRIFT and one ZERO per scenario
            for fault_type in sorted(fault_groups.keys()):
                files = fault_groups[fault_type]
                if files:
                    # Take first example of each fault type
                    selected.append(files[0])
                    # If we have space, take one more with different sensor
                    if len(files) > 1 and len(selected) < max_samples:
                        first_sensor = files[0].name.split('_')[2]
                        alternate = [f for f in files if f.name.split('_')[2] != first_sensor]
                        if alternate:
                            selected.append(alternate[0])
            
            if len(selected) >= max_samples:
                break
        
        result = selected[:max_samples]
        logger.info(f"Selected {len(result)} files for visualization")
        return result
    
    def plot_before_after_comparison_enhanced(self, csv_file):
        """Create enhanced before/after severe fault comparison plot."""
        try:
            df = pd.read_csv(csv_file)
            
            # Extract metadata from CSV
            sensor_faulted = df['sensor'].iloc[0]
            fault_type = df['fault_type'].iloc[0]
            severity = df['fault_severity'].iloc[0]
            scenario = csv_file.name.split('_')[0]
            
            if sensor_faulted not in self.SENSOR_COLUMN_MAP:
                logger.warning(f"Sensor '{sensor_faulted}' not in mapping for {csv_file.name}")
                return False
            
            clean_col, faulted_col = self.SENSOR_COLUMN_MAP[sensor_faulted]
            
            if clean_col not in df.columns or faulted_col not in df.columns:
                logger.warning(f"Missing columns for {csv_file.name}: {clean_col}, {faulted_col}")
                return False
            
            time_h = df['time_h'].values
            
            # Create figure with enhanced GridSpec (3 rows, 2 cols)
            fig = plt.figure(figsize=(18, 12))
            gs = GridSpec(3, 2, figure=fig, hspace=0.35, wspace=0.3)
            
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
                    ax_main.axvspan(t_onset, t_offset, alpha=0.2, color='red', label='Fault Active (SEVERE)')
            
            ax_main.set_xlabel('Time (hours)', fontsize=11, fontweight='bold')
            ax_main.set_ylabel('Normalized Value', fontsize=11, fontweight='bold')
            ax_main.set_title(f'{scenario} - {sensor_faulted} {fault_type.upper()} ({severity.upper()}) - All Sensors Response',
                            fontsize=12, fontweight='bold')
            ax_main.legend(loc='upper left', fontsize=8, ncol=3)
            ax_main.grid(True, alpha=0.3)
            
            # ========== PLOT B: Manipulated Variable Dynamics (ROW 1, spanning both columns) ==========
            ax_choke = fig.add_subplot(gs[1, :])
            self._get_choke_dynamics_plot(scenario, ax_choke)
            
            # ========== PLOT C: Faulted Sensor + Choke Secondary Axis + Inset Histogram (gs[2, 0]) ==========
            ax_sensor = fig.add_subplot(gs[2, 0])
            
            # Primary axis: Clean vs Faulted (SEVERE FAULT VISUALIZATION)
            line_clean = ax_sensor.plot(time_h, df[clean_col].values, 'g-', linewidth=2.5, 
                                       label='Clean Signal', alpha=0.8)
            line_faulted = ax_sensor.plot(time_h, df[faulted_col].values, 'r-', linewidth=2.5, 
                                         label='SEVERE Faulted Signal', alpha=0.8)
            
            # Highlight fault window
            if 'fault_active' in df.columns:
                fault_active = df['fault_active'].values
                transitions = np.diff(fault_active.astype(int))
                onset_idx = np.where(transitions == 1)[0]
                offset_idx = np.where(transitions == -1)[0]
                if len(onset_idx) > 0 and len(offset_idx) > 0:
                    t_onset = time_h[onset_idx[0]]
                    t_offset = time_h[offset_idx[0]]
                    ax_sensor.axvspan(t_onset, t_offset, alpha=0.15, color='darkred', label='Severe Fault Window')
            
            ax_sensor.set_ylabel(f'{sensor_faulted} Value (bar/kg·s)', fontsize=10, fontweight='bold', color='darkred')
            ax_sensor.set_xlabel('Time (hours)', fontsize=10, fontweight='bold')
            ax_sensor.set_title(f'{sensor_faulted}: Clean vs SEVERE {fault_type.upper()}', fontsize=11, fontweight='bold')
            ax_sensor.tick_params(axis='y', labelcolor='darkred')
            ax_sensor.grid(True, alpha=0.3)
            
            # Add legend for Plot C
            handles_c = line_clean + line_faulted
            labels_c = ['Clean Signal', 'SEVERE Faulted Signal']
            if 'fault_active' in df.columns:
                ax_sensor.legend(handles_c, labels_c, loc='upper left', fontsize=8, framealpha=0.95)
            
            # Secondary axis: Choke dynamics (for non-S0, non-S9)
            if scenario not in ['S0', 'S9'] and scenario in self.phase3_data:
                ax_choke2 = ax_sensor.twinx()
                df_phase3 = self.phase3_data[scenario]
                if 'W_gout_kg_s' in df_phase3.columns and len(df_phase3) == len(df):
                    ax_choke2.plot(time_h, df_phase3['W_gout_kg_s'].values, 'b--', 
                                  linewidth=2, alpha=0.6, label='Choke Control')
                    ax_choke2.set_ylabel('Gas Output (W_gout)', fontsize=9, fontweight='bold', color='blue')
                    ax_choke2.tick_params(axis='y', labelcolor='blue')
            
            # Inset histogram
            fault_vals = df[faulted_col].values
            fault_active = df['fault_active'].values
            
            active_vals = fault_vals[fault_active > 0] if any(fault_active > 0) else []
            inactive_vals = fault_vals[fault_active == 0]
            
            if len(active_vals) > 5 and len(inactive_vals) > 5:
                ax_histy = ax_sensor.inset_axes([1.00, 0, 0.15, 1], sharey=ax_sensor)
                ax_histy.hist([inactive_vals, active_vals], bins=20, orientation='horizontal',
                            label=['No Fault', 'SEVERE Fault'], color=['green', 'darkred'], 
                            alpha=0.7, edgecolor='black')
                ax_histy.set_xlabel('Frequency', fontsize=8)
                ax_histy.set_xticks([])
                ax_histy.tick_params(axis='y', labelleft=False)
                ax_histy.grid(True, alpha=0.2, axis='x')
            
            # ========== PLOT D: Fault Signature - Residual (gs[2, 1]) ==========
            ax_residual = fig.add_subplot(gs[2, 1])
            residual = df[faulted_col].values - df[clean_col].values
            scatter = ax_residual.scatter(time_h, residual, c=residual, cmap='RdYlGn_r', s=25, alpha=0.6)
            ax_residual.axhline(y=0, color='k', linestyle='--', linewidth=1.5, alpha=0.7)
            
            # Highlight fault window (SEVERE)
            if 'fault_active' in df.columns:
                fault_active = df['fault_active'].values
                transitions = np.diff(fault_active.astype(int))
                onset_idx = np.where(transitions == 1)[0]
                offset_idx = np.where(transitions == -1)[0]
                if len(onset_idx) > 0 and len(offset_idx) > 0:
                    t_onset = time_h[onset_idx[0]]
                    t_offset = time_h[offset_idx[0]]
                    ax_residual.axvspan(t_onset, t_offset, alpha=0.15, color='darkred', label='Severe Fault')
            
            ax_residual.set_ylabel('Residual (Faulted - Clean)', fontsize=10, fontweight='bold')
            ax_residual.set_xlabel('Time (hours)', fontsize=10, fontweight='bold')
            ax_residual.set_title('SEVERE Fault Signature (Residual Pattern)', fontsize=11, fontweight='bold')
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
        """Create severe fault signature library (DRIFT and ZERO focus)."""
        logger.info("Creating SEVERE fault signature library...")
        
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
                fig.suptitle(f'SEVERE SENSOR FAULT SIGNATURE LIBRARY: {fault_type.upper()}\n' + 
                           'High-severity fault patterns for extreme IC detector training', 
                           fontsize=14, fontweight='bold')
                
                fault_files = [f for f in all_files if f.name.lower().count(fault_type) > 0]
                
                # Sample across scenarios and sensors
                sampled_files = []
                for scenario_code in ['S0', 'S3', 'S6', 'S9']:
                    scenario_files = [f for f in fault_files if f.name.startswith(scenario_code)]
                    if scenario_files:
                        sampled_files.append(scenario_files[0])
                
                axes = axes.flatten()
                plot_idx = 0
                
                for i, csv_file in enumerate(sampled_files[:6]):
                    try:
                        df = pd.read_csv(csv_file)
                        sensor = df['sensor'].iloc[0]
                        scenario = csv_file.name.split('_')[0]
                        
                        if sensor in self.SENSOR_COLUMN_MAP:
                            clean_col, faulted_col = self.SENSOR_COLUMN_MAP[sensor]
                            
                            if clean_col in df.columns and faulted_col in df.columns:
                                time_h = df['time_h'].values
                                residual = df[faulted_col].values - df[clean_col].values
                                
                                scatter = axes[plot_idx].scatter(time_h, residual, 
                                                                c=residual, cmap='RdYlGn_r', s=20, alpha=0.6)
                                axes[plot_idx].axhline(y=0, color='k', linestyle='--', linewidth=1, alpha=0.5)
                                
                                # Highlight fault window
                                if 'fault_active' in df.columns:
                                    fault_active = df['fault_active'].values
                                    transitions = np.diff(fault_active.astype(int))
                                    onset_idx = np.where(transitions == 1)[0]
                                    offset_idx = np.where(transitions == -1)[0]
                                    if len(onset_idx) > 0 and len(offset_idx) > 0:
                                        t_onset = time_h[onset_idx[0]]
                                        t_offset = time_h[offset_idx[0]]
                                        axes[plot_idx].axvspan(t_onset, t_offset, alpha=0.15, color='darkred')
                                
                                axes[plot_idx].set_title(f'{scenario} - {sensor} (SEVERE)', 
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
                output_file = self.output_dir / f'fault_signature_severe_{fault_type}.png'
                plt.savefig(output_file, dpi=150, bbox_inches='tight')
                logger.info(f"Saved: {output_file.name}")
                plt.close()
                
            except Exception as e:
                logger.error(f"Error creating signature plot for {fault_type}: {e}")
    
    def generate_all_visualizations(self):
        """Generate all Phase 4B visualizations."""
        logger.info("=" * 70)
        logger.info("PHASE 4B VISUALIZATION GENERATION STARTED (ENHANCED VERSION)")
        logger.info("=" * 70)
        
        representative_files = self._get_representative_files(max_samples=100)
        logger.info(f"Generating {len(representative_files)} severe fault comparison plots...")
        
        success_count = 0
        for i, csv_file in enumerate(representative_files):
            if i % 10 == 0:
                logger.info(f"Progress: {i}/{len(representative_files)}")
            if self.plot_before_after_comparison_enhanced(csv_file):
                success_count += 1
        
        logger.info(f"Successfully generated {success_count}/{len(representative_files)} comparison plots")
        
        self.plot_fault_signatures()
        
        total_files = len(list(self.output_dir.glob('*.png')))
        logger.info("=" * 70)
        logger.info(f"PHASE 4B VISUALIZATION COMPLETE")
        logger.info(f"Total PNG files generated: {total_files}")
        logger.info(f"Output directory: {self.output_dir}")
        logger.info("=" * 70)


if __name__ == '__main__':
    # Get script directory for relative paths
    script_dir = Path(__file__).parent
    
    engine = Phase4BVisualizationEngine(
        phase4b_dir=script_dir / 'outputs_phase4_severe',
        phase3_dir=script_dir / 'outputs_phase3',
        output_dir=script_dir / 'outputs_phase4_severe' / 'visualization_phase4b_enhanced'
    )
    engine.generate_all_visualizations()
