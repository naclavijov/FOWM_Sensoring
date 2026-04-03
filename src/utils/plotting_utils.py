"""
Plotting Utilities — Common plotting functions for FOWM Benchmark

Provides:
- Standard plot styling and configuration
- Perturbation comparison plots
- Sensor signal plots with fault highlighting
- Correlation/heatmap helpers
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional, Tuple


class PlottingUtils:
    """Centralized plotting utilities for FOWM benchmark."""
    
    # Default styling
    DEFAULT_STYLE = {
        'figsize': (14, 8),
        'dpi': 100,
        'font_size': 10,
        'line_width': 1.5,
    }
    
    # Scenario colors (for consistent coloring)
    SCENARIO_COLORS = {
        'S0_Baseline': 'blue',
        'S1_ChokeStepClose': 'red',
        'S2_ChokeStepOpen': 'green',
        'S3_ChokeDrift': 'darkred',
        'S4_GLTuneDown': 'orange',
        'S5_SepPressureUp': 'purple',
        'S6_ReservoirDrift': 'brown',
        'S7_BSWIncrease': 'pink',
        'S8_AlphaGrChange': 'cyan',
        'S9_Combined': 'black',
    }
    
    def __init__(self, style_config: Dict = None):
        """
        Initialize PlottingUtils with optional custom styling.
        
        Args:
            style_config: Dictionary with custom style settings
        """
        self.style = {**self.DEFAULT_STYLE}
        if style_config:
            self.style.update(style_config)
        
        plt.rcParams['figure.figsize'] = self.style['figsize']
        plt.rcParams['figure.dpi'] = self.style['dpi']
        plt.rcParams['font.size'] = self.style['font_size']
    
    # ======================================================================
    # PERTURBATION PLOTS
    # ======================================================================
    
    def plot_perturbation_signal(self, df: pd.DataFrame, signal_column: str,
                                 scenario_name: str = None,
                                 title: str = None,
                                 output_path: Path = None) -> plt.Figure:
        """
        Plot a single signal over time for a perturbation.
        
        Args:
            df: DataFrame with time series (must have 'time_s' column)
            signal_column: Column name to plot (e.g., 'P_pdg_bar')
            scenario_name: Optional scenario name
            title: Optional custom title
            output_path: Optional path to save figure
            
        Returns:
            Matplotlib Figure object
        """
        if 'time_s' not in df.columns:
            raise ValueError("DataFrame must have 'time_s' column")
        
        fig, ax = plt.subplots(figsize=self.style['figsize'])
        
        # Convert time to hours
        time_hours = df['time_s'] / 3600
        
        ax.plot(time_hours, df[signal_column], linewidth=self.style['line_width'])
        ax.set_xlabel('Time (hours)', fontsize=self.style['font_size'] + 2)
        ax.set_ylabel(signal_column, fontsize=self.style['font_size'] + 2)
        
        if title:
            ax.set_title(title, fontsize=self.style['font_size'] + 4, fontweight='bold')
        elif scenario_name:
            ax.set_title(f"{scenario_name} — {signal_column}", 
                        fontsize=self.style['font_size'] + 4, fontweight='bold')
        
        ax.grid(True, alpha=0.3)
        
        if output_path:
            fig.savefig(output_path, dpi=self.style['dpi'], bbox_inches='tight')
            print(f"✓ Saved plot: {output_path}")
        
        return fig
    
    def plot_multi_signal_comparison(self, signals_dict: Dict[str, pd.DataFrame],
                                    signal_columns: List[str],
                                    output_path: Path = None) -> plt.Figure:
        """
        Plot multiple signals from different scenarios for comparison.
        
        Args:
            signals_dict: {scenario_name: DataFrame}
            signal_columns: Columns to plot
            output_path: Optional path to save figure
            
        Returns:
            Matplotlib Figure object
        """
        n_signals = len(signal_columns)
        fig, axes = plt.subplots(n_signals, 1, figsize=(14, 4 * n_signals))
        if n_signals == 1:
            axes = [axes]
        
        for idx, signal in enumerate(signal_columns):
            ax = axes[idx]
            
            for scenario_name, df in signals_dict.items():
                if signal not in df.columns:
                    continue
                
                time_hours = df['time_s'] / 3600
                color = self.SCENARIO_COLORS.get(scenario_name, 'gray')
                ax.plot(time_hours, df[signal], label=scenario_name, 
                       color=color, linewidth=self.style['line_width'])
            
            ax.set_ylabel(signal, fontsize=self.style['font_size'] + 1)
            ax.legend(loc='best')
            ax.grid(True, alpha=0.3)
        
        axes[-1].set_xlabel('Time (hours)', fontsize=self.style['font_size'] + 2)
        fig.suptitle('Multi-Scenario Signal Comparison', 
                    fontsize=self.style['font_size'] + 4, fontweight='bold')
        
        if output_path:
            fig.savefig(output_path, dpi=self.style['dpi'], bbox_inches='tight')
            print(f"✓ Saved comparison plot: {output_path}")
        
        return fig
    
    # ======================================================================
    # FAULT VISUALIZATION
    # ======================================================================
    
    def plot_sensor_signal_with_fault(self, clean_data: pd.DataFrame,
                                     faulted_data: pd.DataFrame,
                                     signal_column: str,
                                     fault_info: Dict = None,
                                     output_path: Path = None) -> plt.Figure:
        """
        Plot clean vs faulted signal side-by-side.
        
        Args:
            clean_data: Clean signal DataFrame
            faulted_data: Faulted signal DataFrame
            signal_column: Column to plot
            fault_info: Dictionary with fault metadata
            output_path: Optional path to save figure
            
        Returns:
            Matplotlib Figure object
        """
        fig, axes = plt.subplots(2, 1, figsize=(14, 8))
        
        time_hours = clean_data['time_s'] / 3600
        
        # Top: Clean signal
        axes[0].plot(time_hours, clean_data[signal_column], 'b-', linewidth=2, label='Clean')
        axes[0].set_ylabel(signal_column, fontsize=self.style['font_size'] + 1)
        axes[0].set_title('Clean Signal', fontsize=self.style['font_size'] + 3)
        axes[0].grid(True, alpha=0.3)
        axes[0].legend()
        
        # Bottom: Faulted signal
        axes[1].plot(time_hours, faulted_data[signal_column], 'r-', linewidth=2, label='Faulted')
        
        # Highlight fault period if available
        if fault_info and 'onset_hour' in fault_info and 'duration_hour' in fault_info:
            fault_start = fault_info['onset_hour']
            fault_end = fault_start + fault_info['duration_hour']
            axes[1].axvspan(fault_start, fault_end, alpha=0.2, color='red', label='Fault Period')
        
        axes[1].set_xlabel('Time (hours)', fontsize=self.style['font_size'] + 2)
        axes[1].set_ylabel(signal_column, fontsize=self.style['font_size'] + 1)
        axes[1].set_title('Faulted Signal', fontsize=self.style['font_size'] + 3)
        axes[1].grid(True, alpha=0.3)
        axes[1].legend()
        
        fault_title = f"{signal_column}"
        if fault_info:
            fault_title += f" — {fault_info.get('fault_type', 'Unknown')} Fault"
        
        fig.suptitle(fault_title, fontsize=self.style['font_size'] + 4, fontweight='bold')
        
        if output_path:
            fig.savefig(output_path, dpi=self.style['dpi'], bbox_inches='tight')
            print(f"✓ Saved fault comparison: {output_path}")
        
        return fig
    
    # ======================================================================
    # CORRELATION PLOTS
    # ======================================================================
    
    def plot_correlation_heatmap(self, df: pd.DataFrame,
                                scenario_name: str = None,
                                output_path: Path = None) -> plt.Figure:
        """
        Plot correlation matrix as heatmap.
        
        Args:
            df: DataFrame with sensor signals
            scenario_name: Optional scenario name for title
            output_path: Optional path to save figure
            
        Returns:
            Matplotlib Figure object
        """
        # Drop time column if present
        data_cols = df.select_dtypes(include=[np.number]).columns
        if 'time_s' in data_cols:
            data_cols = data_cols.drop('time_s')
        
        corr_matrix = df[data_cols].corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        im = ax.imshow(corr_matrix, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
        
        # Set ticks and labels
        ax.set_xticks(np.arange(len(corr_matrix.columns)))
        ax.set_yticks(np.arange(len(corr_matrix.columns)))
        ax.set_xticklabels(corr_matrix.columns, rotation=45, ha='right')
        ax.set_yticklabels(corr_matrix.columns)
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Correlation Coefficient', rotation=270, labelpad=20)
        
        title = "Sensor Correlation Matrix"
        if scenario_name:
            title += f" — {scenario_name}"
        ax.set_title(title, fontsize=self.style['font_size'] + 3, fontweight='bold')
        
        if output_path:
            fig.savefig(output_path, dpi=self.style['dpi'], bbox_inches='tight')
            print(f"✓ Saved correlation heatmap: {output_path}")
        
        return fig
    
    # ======================================================================
    # UTILITY FUNCTIONS
    # ======================================================================
    
    @staticmethod
    def close_all_figures():
        """Close all matplotlib figures."""
        plt.close('all')
    
    @staticmethod
    def get_scenario_color(scenario_name: str) -> str:
        """Get color for a scenario."""
        return PlottingUtils.SCENARIO_COLORS.get(scenario_name, 'gray')
