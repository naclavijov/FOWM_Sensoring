"""
Visualization Unified — Consolidated visualization engine for sensor faults

Consolidates:
- Phase4VisualizationEngine (standard mode)
- Phase4BVisualizationEngine (enhanced mode)

Provides unified interface for generating plots in both styles.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional
import logging

from utils import PlottingUtils

logger = logging.getLogger(__name__)


class VisualizationUnified:
    """Unified visualization engine for Phase 4 (Sensor Faults)."""
    
    STYLES = ['standard', 'enhanced']
    
    def __init__(self, style: str = 'enhanced', dpi: int = 100):
        """
        Initialize VisualizationUnified.
        
        Args:
            style: 'standard' or 'enhanced'
            dpi: DPI for saved figures
        """
        if style not in self.STYLES:
            raise ValueError(f"Style must be one of {self.STYLES}")
        
        self.style = style
        self.dpi = dpi
        self.plotter = PlottingUtils({'dpi': dpi})
        
        logger.info(f"VisualizationUnified initialized with style: {style}")
    
    # ======================================================================
    # MAIN PLOT METHODS
    # ======================================================================
    
    def plot_clean_vs_faulted(self, clean_df: pd.DataFrame,
                             faulted_df: pd.DataFrame,
                             signal_column: str,
                             fault_metadata: Dict = None,
                             output_path: Path = None) -> plt.Figure:
        """
        Plot clean vs faulted signal (core comparison plot).
        
        Args:
            clean_df: Clean signal data
            faulted_df: Faulted signal data
            signal_column: Column to plot
            fault_metadata: Metadata with fault info
            output_path: Path to save figure
            
        Returns:
            Matplotlib Figure
        """
        if self.style == 'standard':
            return self._plot_clean_vs_faulted_standard(
                clean_df, faulted_df, signal_column, fault_metadata, output_path
            )
        else:  # enhanced
            return self._plot_clean_vs_faulted_enhanced(
                clean_df, faulted_df, signal_column, fault_metadata, output_path
            )
    
    def _plot_clean_vs_faulted_standard(self, clean_df: pd.DataFrame,
                                       faulted_df: pd.DataFrame,
                                       signal_column: str,
                                       fault_metadata: Dict = None,
                                       output_path: Path = None) -> plt.Figure:
        """Standard visualization: Simple side-by-side plots."""
        fig, axes = plt.subplots(2, 1, figsize=(14, 8))
        
        time_hours = clean_df['time_s'] / 3600
        
        # Top: Clean
        axes[0].plot(time_hours, clean_df[signal_column], 'b-', linewidth=2)
        axes[0].set_title('Clean Signal', fontsize=14, fontweight='bold')
        axes[0].set_ylabel(signal_column, fontsize=11)
        axes[0].grid(True, alpha=0.3)
        
        # Bottom: Faulted
        axes[1].plot(time_hours, faulted_df[signal_column], 'r-', linewidth=2)
        
        # Highlight fault period
        if fault_metadata and 'onset_hour' in fault_metadata:
            onset = fault_metadata['onset_hour']
            duration = fault_metadata.get('duration_hour', 48)
            axes[1].axvspan(onset, onset + duration, alpha=0.2, color='red')
        
        axes[1].set_title('Faulted Signal', fontsize=14, fontweight='bold')
        axes[1].set_xlabel('Time (hours)', fontsize=12)
        axes[1].set_ylabel(signal_column, fontsize=11)
        axes[1].grid(True, alpha=0.3)
        
        fault_type = fault_metadata.get('fault_type', 'Unknown') if fault_metadata else 'Unknown'
        fig.suptitle(f"{signal_column} — {fault_type} Fault", 
                    fontsize=15, fontweight='bold')
        
        if output_path:
            fig.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
            logger.info(f"✓ Saved: {output_path}")
        
        return fig
    
    def _plot_clean_vs_faulted_enhanced(self, clean_df: pd.DataFrame,
                                       faulted_df: pd.DataFrame,
                                       signal_column: str,
                                       fault_metadata: Dict = None,
                                       output_path: Path = None) -> plt.Figure:
        """Enhanced visualization: 4-panel layout with residuals and statistics."""
        fig = plt.figure(figsize=(16, 10))
        gs = GridSpec(3, 2, figure=fig, hspace=0.35, wspace=0.3)
        
        time_hours = clean_df['time_s'] / 3600
        
        # Panel 1: Clean signal
        ax1 = fig.add_subplot(gs[0, :])
        ax1.plot(time_hours, clean_df[signal_column], 'b-', linewidth=2, label='Clean')
        ax1.set_title('Clean Signal', fontsize=12, fontweight='bold')
        ax1.set_ylabel(signal_column, fontsize=10)
        ax1.grid(True, alpha=0.3)
        ax1.legend(loc='best')
        
        # Panel 2: Faulted signal with fault period highlighted
        ax2 = fig.add_subplot(gs[1, :])
        ax2.plot(time_hours, faulted_df[signal_column], 'r-', linewidth=2, label='Faulted')
        
        if fault_metadata and 'onset_hour' in fault_metadata:
            onset = fault_metadata['onset_hour']
            duration = fault_metadata.get('duration_hour', 48)
            ax2.axvspan(onset, onset + duration, alpha=0.15, color='red', label='Fault Period')
        
        ax2.set_title('Faulted Signal', fontsize=12, fontweight='bold')
        ax2.set_ylabel(signal_column, fontsize=10)
        ax2.grid(True, alpha=0.3)
        ax2.legend(loc='best')
        
        # Panel 3: Residuals (error signal)
        ax3 = fig.add_subplot(gs[2, 0])
        residual = faulted_df[signal_column] - clean_df[signal_column]
        ax3.plot(time_hours, residual, 'purple', linewidth=1.5)
        ax3.fill_between(time_hours, residual, alpha=0.3, color='purple')
        ax3.set_title('Fault Signal (Residual)', fontsize=11, fontweight='bold')
        ax3.set_xlabel('Time (hours)', fontsize=10)
        ax3.set_ylabel('Δ ' + signal_column, fontsize=10)
        ax3.grid(True, alpha=0.3)
        ax3.axhline(y=0, color='k', linestyle='--', linewidth=0.5)
        
        # Panel 4: Statistics text box
        ax4 = fig.add_subplot(gs[2, 1])
        ax4.axis('off')
        
        stats_text = self._generate_statistics_text(
            clean_df, faulted_df, signal_column, fault_metadata
        )
        
        ax4.text(0.05, 0.95, stats_text, transform=ax4.transAxes,
                fontsize=9, verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        fault_type = fault_metadata.get('fault_type', 'Unknown') if fault_metadata else 'Unknown'
        fig.suptitle(f"{signal_column} — {fault_type} Fault (Enhanced View)", 
                    fontsize=14, fontweight='bold')
        
        if output_path:
            fig.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
            logger.info(f"✓ Saved: {output_path}")
        
        return fig
    
    # ======================================================================
    # MULTI-SIGNAL VISUALIZATION
    # ======================================================================
    
    def plot_multi_sensor_overview(self, clean_df: pd.DataFrame,
                                  faulted_df: pd.DataFrame,
                                  signal_columns: List[str],
                                  fault_metadata: Dict = None,
                                  output_path: Path = None) -> plt.Figure:
        """
        Plot multiple sensors on single figure for overview.
        
        Args:
            clean_df: Clean data
            faulted_df: Faulted data
            signal_columns: List of columns to plot
            fault_metadata: Fault metadata
            output_path: Path to save
            
        Returns:
            Matplotlib Figure
        """
        n = len(signal_columns)
        fig, axes = plt.subplots(n, 1, figsize=(14, 4 * n))
        if n == 1:
            axes = [axes]
        
        time_hours = clean_df['time_s'] / 3600
        
        for idx, signal in enumerate(signal_columns):
            ax = axes[idx]
            
            # Plot both signals
            ax.plot(time_hours, clean_df[signal], 'b-', linewidth=1.5, label='Clean', alpha=0.7)
            ax.plot(time_hours, faulted_df[signal], 'r-', linewidth=1.5, label='Faulted', alpha=0.7)
            
            # Highlight fault period
            if fault_metadata and 'onset_hour' in fault_metadata:
                onset = fault_metadata['onset_hour']
                duration = fault_metadata.get('duration_hour', 48)
                ax.axvspan(onset, onset + duration, alpha=0.1, color='red')
            
            ax.set_ylabel(signal, fontsize=10)
            ax.legend(loc='best', fontsize=9)
            ax.grid(True, alpha=0.2)
        
        axes[-1].set_xlabel('Time (hours)', fontsize=11)
        
        fault_type = fault_metadata.get('fault_type', 'Unknown') if fault_metadata else 'Unknown'
        fig.suptitle(f"Multi-Sensor Overview — {fault_type} Fault", 
                    fontsize=13, fontweight='bold')
        
        if output_path:
            fig.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
            logger.info(f"✓ Saved: {output_path}")
        
        return fig
    
    # ======================================================================
    # HELPER METHODS
    # ======================================================================
    
    def _generate_statistics_text(self, clean_df: pd.DataFrame,
                                 faulted_df: pd.DataFrame,
                                 signal_column: str,
                                 fault_metadata: Dict = None) -> str:
        """Generate statistics text for enhanced visualization."""
        clean_sig = clean_df[signal_column]
        faulted_sig = faulted_df[signal_column]
        residual = faulted_sig - clean_sig
        
        text = "STATISTICS\n"
        text += "=" * 30 + "\n"
        text += f"Signal: {signal_column}\n"
        
        if fault_metadata and 'fault_type' in fault_metadata:
            text += f"Fault Type: {fault_metadata['fault_type']}\n"
            text += f"Severity: {fault_metadata.get('severity', 'N/A')}\n"
        
        text += "\nCLEAN SIGNAL:\n"
        text += f"  Mean: {clean_sig.mean():.3e}\n"
        text += f"  Std:  {clean_sig.std():.3e}\n"
        text += f"  Min:  {clean_sig.min():.3e}\n"
        text += f"  Max:  {clean_sig.max():.3e}\n"
        
        text += "\nFAULTED SIGNAL:\n"
        text += f"  Mean: {faulted_sig.mean():.3e}\n"
        text += f"  Std:  {faulted_sig.std():.3e}\n"
        text += f"  Min:  {faulted_sig.min():.3e}\n"
        text += f"  Max:  {faulted_sig.max():.3e}\n"
        
        text += "\nRESIDUAL (Fault Signal):\n"
        text += f"  Mean: {residual.mean():.3e}\n"
        text += f"  Std:  {residual.std():.3e}\n"
        text += f"  Min:  {residual.min():.3e}\n"
        text += f"  Max:  {residual.max():.3e}\n"
        
        # RMS error
        rms_error = np.sqrt(np.mean(residual ** 2))
        text += f"  RMS Error: {rms_error:.3e}\n"
        
        return text
