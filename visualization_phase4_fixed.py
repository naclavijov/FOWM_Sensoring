"""
Phase 4 Visualization Script (FIXED)
====================================

Creates comprehensive visualizations comparing fault-injected signals with clean baselines.

FIXES APPLIED:
- Bug #1: Use CSV 'sensor' column + explicit SENSOR_COLUMN_MAP (not filename parsing)
- Bug #2: Stratified sampling by scenario with sensor diversity
- Bug #3: Skip files if columns missing (don't create empty plots)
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
plt.rcParams['figure.figsize'] = (16, 9)
plt.rcParams['font.size'] = 9

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('visualization_phase4_fixed.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Phase4VisualizationEngine:
    """Generate comprehensive Phase 4 visualizations for IC developers"""
    
    # SENSOR → COLUMN MAPPING (explicit, not extracted from filenames)
    SENSOR_COLUMN_MAP = {
        'PDG': ('P_pdg_bar_clean', 'P_pdg_bar_faulted'),
        'TPT': ('P_rb_bar_clean', 'P_rb_bar_faulted'),
        'Ptop': ('P_rt_bar_clean', 'P_rt_bar_faulted'),
        'W_GL': ('W_gout_kg_s_clean', 'W_gout_kg_s_faulted'),
        'W_lout': ('W_lout_kg_s_clean', 'W_lout_kg_s_faulted'),
    }
    
    def __init__(self, phase4_dir='./outputs_phase4', output_dir='./outputs_phase4/visualization_phase4'):
        self.phase4_dir = Path(phase4_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.scenarios_dir = self.phase4_dir / 'scenarios_with_sensor_faults'
        self.metadata_dir = self.phase4_dir / 'fault_metadata'
        
        logger.info(f"Initialized visualization engine. Output: {self.output_dir}")
        
    def _get_representative_files(self, max_samples=100):
        """
        Select representative files for visualization (STRATIFIED BY SCENARIO).
        Strategy: For each scenario, select 1-2 examples showing sensor + fault type diversity.
        """
        all_files = list(self.scenarios_dir.glob('*.csv'))
        logger.info(f"Found {len(all_files)} CSV files")
        
        # Organize files by scenario
        scenarios_dict = {}
        for f in all_files:
            scenario = f.name.split('_')[0]  # Extract scenario (S0, S1, etc.)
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
                
                # Take first file from this sensor for this scenario (different fault types)
                if files:
                    selected.append(files[0])
                
                # If scenario has multiple sensors AND we haven't hit limit, take one more from different fault type
                if len(files) > 1 and len(selected) < max_samples and len(sensor_groups) > 1:
                    first_fault_type = files[0].name.split('_')[3]
                    alternate = [f for f in files if f.name.split('_')[3] != first_fault_type]
                    if alternate and len(selected) < max_samples:
                        selected.append(alternate[0])
            
            if len(selected) >= max_samples:
                break
        
        result = selected[:max_samples]
        logger.info(f"Selected {len(result)} files for visualization")
        return result
    
    def plot_before_after_comparison(self, csv_file):
        """Create before/after fault injection comparison plot"""
        try:
            df = pd.read_csv(csv_file)
            
            # BUG FIX #1: GET SENSOR FROM CSV, NOT FROM FILENAME
            sensor_faulted = df['sensor'].iloc[0]
            fault_type = df['fault_type'].iloc[0]
            severity = df['fault_severity'].iloc[0]
            scenario = csv_file.name.split('_')[0]
            
            # BUG FIX #1: USE EXPLICIT SENSOR → COLUMN MAPPING
            if sensor_faulted not in self.SENSOR_COLUMN_MAP:
                logger.warning(f"Sensor '{sensor_faulted}' not in mapping for {csv_file.name}")
                return False
            
            clean_col, faulted_col = self.SENSOR_COLUMN_MAP[sensor_faulted]
            
            # BUG FIX #3: SKIP IF COLUMNS DON'T EXIST
            if clean_col not in df.columns or faulted_col not in df.columns:
                logger.warning(f"Missing columns for {csv_file.name}: {clean_col}, {faulted_col}")
                return False
            
            time_h = df['time_h'].values
            
            # Create figure with GridSpec
            fig = plt.figure(figsize=(16, 9))
            gs = GridSpec(3, 2, figure=fig, hspace=0.4, wspace=0.3)
            
            # ========== PLOT 1: All sensors normalized (top, spanning both columns) ==========
            ax_main = fig.add_subplot(gs[0, :])
            
            # Get all measurement columns (not metadata or clean/faulted)
            sensor_cols = [col for col in df.columns if col.endswith('_bar') or col.endswith('_kg_s')]
            sensor_cols = [col for col in sensor_cols if 'clean' not in col and 'faulted' not in col]
            
            # Plot all sensors (normalized to [0, 1])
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
            
            ax_main.set_xlabel('Time (hours)', fontsize=10, fontweight='bold')
            ax_main.set_ylabel('Normalized Value', fontsize=10, fontweight='bold')
            ax_main.set_title(f'{scenario} - {sensor_faulted} {fault_type.upper()} ({severity.upper()}) - All Sensors',
                            fontsize=12, fontweight='bold')
            ax_main.legend(loc='upper left', fontsize=8, ncol=3)
            ax_main.grid(True, alpha=0.3)
            
            # ========== PLOT 2: Faulted sensor - Clean vs Faulted (middle-left) ==========
            ax1 = fig.add_subplot(gs[1, 0])
            ax1.plot(time_h, df[clean_col].values, 'g-', linewidth=2.5, label='Clean Signal', alpha=0.8)
            ax1.plot(time_h, df[faulted_col].values, 'r-', linewidth=2.5, label='Faulted Signal', alpha=0.8)
            
            # Highlight fault window
            if 'fault_active' in df.columns:
                fault_active = df['fault_active'].values
                transitions = np.diff(fault_active.astype(int))
                onset_idx = np.where(transitions == 1)[0]
                offset_idx = np.where(transitions == -1)[0]
                if len(onset_idx) > 0 and len(offset_idx) > 0:
                    t_onset = time_h[onset_idx[0]]
                    t_offset = time_h[offset_idx[0]]
                    ax1.axvspan(t_onset, t_offset, alpha=0.15, color='red')
            
            ax1.set_ylabel(f'{sensor_faulted} Value', fontsize=9, fontweight='bold')
            ax1.set_xlabel('Time (hours)', fontsize=9, fontweight='bold')
            ax1.set_title(f'{sensor_faulted}: Clean vs {fault_type.upper()}', fontsize=10, fontweight='bold')
            ax1.legend(fontsize=8, loc='best')
            ax1.grid(True, alpha=0.3)
            
            # ========== PLOT 3: Fault signature - residual (middle-right) ==========
            ax2 = fig.add_subplot(gs[1, 1])
            residual = df[faulted_col].values - df[clean_col].values
            scatter = ax2.scatter(time_h, residual, c=residual, cmap='RdYlGn_r', s=25, alpha=0.6)
            ax2.axhline(y=0, color='k', linestyle='--', linewidth=1.5, alpha=0.7)
            
            # Highlight fault window
            if 'fault_active' in df.columns:
                fault_active = df['fault_active'].values
                transitions = np.diff(fault_active.astype(int))
                onset_idx = np.where(transitions == 1)[0]
                offset_idx = np.where(transitions == -1)[0]
                if len(onset_idx) > 0 and len(offset_idx) > 0:
                    t_onset = time_h[onset_idx[0]]
                    t_offset = time_h[offset_idx[0]]
                    ax2.axvspan(t_onset, t_offset, alpha=0.15, color='red')
            
            ax2.set_ylabel('Residual (Faulted - Clean)', fontsize=9, fontweight='bold')
            ax2.set_xlabel('Time (hours)', fontsize=9, fontweight='bold')
            ax2.set_title('Fault Signature (Residual Pattern)', fontsize=10, fontweight='bold')
            ax2.grid(True, alpha=0.3)
            plt.colorbar(scatter, ax=ax2, label='Deviation')
            
            # ========== PLOT 4: Signal distribution (bottom-left) ==========
            ax3 = fig.add_subplot(gs[2, 0])
            fault_vals = df[faulted_col].values
            fault_active = df['fault_active'].values
            
            active_vals = fault_vals[fault_active > 0]
            inactive_vals = fault_vals[fault_active == 0]
            
            if len(active_vals) > 5 and len(inactive_vals) > 5:
                ax3.hist([inactive_vals, active_vals], bins=25, label=['No Fault', 'Fault Active'],
                        color=['green', 'red'], alpha=0.7, edgecolor='black')
                ax3.set_xlabel(f'{sensor_faulted} Value', fontsize=9, fontweight='bold')
                ax3.set_ylabel('Frequency', fontsize=9, fontweight='bold')
                ax3.set_title('Signal Distribution', fontsize=10, fontweight='bold')
                ax3.legend(fontsize=8, loc='upper right')
                ax3.grid(True, alpha=0.3, axis='y')
            else:
                ax3.text(0.5, 0.5, 'Insufficient data for histogram', 
                        ha='center', va='center', transform=ax3.transAxes, fontsize=10)
                ax3.set_title('Signal Distribution', fontsize=10, fontweight='bold')
            
            # ========== PLOT 5: Correlation breakdown (bottom-right) ==========
            ax4 = fig.add_subplot(gs[2, 1])
            
            # Calculate correlation with other sensors
            sensor_names = []
            corr_before = []
            corr_after = []
            
            for col in sensor_cols:
                if col in df.columns and col != faulted_col:
                    try:
                        sensor_names.append(col.replace('_bar', '').replace('_kg_s', ''))
                        cb = np.corrcoef(df[clean_col].values, df[col].values)[0, 1]
                        ca = np.corrcoef(df[faulted_col].values, df[col].values)[0, 1]
                        corr_before.append(cb)
                        corr_after.append(ca)
                    except:
                        continue
            
            if len(sensor_names) > 0 and len(sensor_names) <= 5:
                x = np.arange(len(sensor_names))
                width = 0.35
                ax4.bar(x - width/2, corr_before, width, label='Before Fault', alpha=0.8, color='green')
                ax4.bar(x + width/2, corr_after, width, label='During Fault', alpha=0.8, color='red')
                ax4.set_ylabel('Correlation Coeff.', fontsize=9, fontweight='bold')
                ax4.set_title('Correlation Degradation', fontsize=10, fontweight='bold')
                ax4.set_xticks(x)
                ax4.set_xticklabels(sensor_names, rotation=45, ha='right', fontsize=8)
                ax4.legend(fontsize=8, loc='best')
                ax4.axhline(y=0, color='k', linestyle='-', linewidth=0.8, alpha=0.5)
                ax4.set_ylim([-1.1, 1.1])
                ax4.grid(True, alpha=0.3, axis='y')
            else:
                ax4.text(0.5, 0.5, 'Correlation plot unavailable', 
                        ha='center', va='center', transform=ax4.transAxes, fontsize=10)
                ax4.set_title('Correlation Degradation', fontsize=10, fontweight='bold')
            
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
        
        # Find all fault types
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
                
                # Find files for this fault type
                fault_files = [f for f in all_files if f.name.lower().count(fault_type) > 0]
                
                # Sample by severity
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
                                
                                # Highlight fault window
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
        """Generate all Phase 4 visualizations"""
        logger.info("=" * 70)
        logger.info("PHASE 4 VISUALIZATION GENERATION STARTED (FIXED VERSION)")
        logger.info("=" * 70)
        
        # Get representative files
        representative_files = self._get_representative_files(max_samples=100)
        logger.info(f"Generating {len(representative_files)} before/after comparison plots...")
        
        success_count = 0
        for csv_file in tqdm(representative_files, desc="Comparison plots"):
            if self.plot_before_after_comparison(csv_file):
                success_count += 1
        
        logger.info(f"Successfully generated {success_count}/{len(representative_files)} comparison plots")
        
        # Generate fault signatures
        self.plot_fault_signatures()
        
        total_files = len(list(self.output_dir.glob('*.png')))
        logger.info("=" * 70)
        logger.info(f"PHASE 4 VISUALIZATION COMPLETE")
        logger.info(f"Total PNG files generated: {total_files}")
        logger.info(f"Output directory: {self.output_dir}")
        logger.info("=" * 70)


if __name__ == '__main__':
    engine = Phase4VisualizationEngine()
    engine.generate_all_visualizations()
