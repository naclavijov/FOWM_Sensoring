"""
Data I/O Manager — Load/Save utility for FOWM Benchmark

Handles:
- Loading/saving CSV files for phases
- Reading/writing metadata (JSON)
- Managing output directory structure
"""

import pandas as pd
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime


class DataIOManager:
    """Centralized data I/O operations for FOWM benchmark."""
    
    def __init__(self, base_output_dir: Path = None):
        """
        Initialize DataIOManager.
        
        Args:
            base_output_dir: Root output directory (default: ./outputs)
        """
        self.base_output_dir = base_output_dir or Path("./outputs")
        self.base_output_dir.mkdir(parents=True, exist_ok=True)
        
    # ======================================================================
    # PERTURBATION DATA I/O
    # ======================================================================
    
    def load_perturbation_data(self, scenario_name: str, 
                               scenario_dir: Optional[Path] = None) -> pd.DataFrame:
        """
        Load perturbation scenario data from CSV.
        
        Args:
            scenario_name: e.g., 'S0_Baseline', 'S1_ChokeStepClose'
            scenario_dir: Directory containing scenario files
            
        Returns:
            DataFrame with time series data
        """
        if scenario_dir is None:
            scenario_dir = self.base_output_dir / "perturbations"
        
        csv_path = scenario_dir / f"{scenario_name}.csv"
        
        if not csv_path.exists():
            raise FileNotFoundError(f"Perturbation data not found: {csv_path}")
        
        df = pd.read_csv(csv_path)
        print(f"✓ Loaded perturbation data: {scenario_name} ({len(df)} rows, {len(df.columns)} cols)")
        return df
    
    def save_perturbation_data(self, df: pd.DataFrame, scenario_name: str,
                               scenario_dir: Optional[Path] = None) -> Path:
        """
        Save perturbation scenario data to CSV.
        
        Args:
            df: DataFrame with time series
            scenario_name: e.g., 'S0_Baseline'
            scenario_dir: Output directory
            
        Returns:
            Path to saved file
        """
        if scenario_dir is None:
            scenario_dir = self.base_output_dir / "perturbations"
        
        scenario_dir.mkdir(parents=True, exist_ok=True)
        csv_path = scenario_dir / f"{scenario_name}.csv"
        
        df.to_csv(csv_path, index=False)
        print(f"✓ Saved {scenario_name}: {csv_path}")
        return csv_path
    
    # ======================================================================
    # SENSOR FAULT DATA I/O
    # ======================================================================
    
    def load_fault_scenario(self, scenario_name: str, fault_name: str,
                           fault_dir: Optional[Path] = None) -> pd.DataFrame:
        """
        Load sensor fault scenario data from CSV.
        
        Args:
            scenario_name: e.g., 'S0_Baseline'
            fault_name: e.g., 'PDG_Freeze_Severe'
            fault_dir: Directory containing fault files
            
        Returns:
            DataFrame with faulted data
        """
        if fault_dir is None:
            fault_dir = self.base_output_dir / "sensor_faults" / "scenarios"
        
        csv_path = fault_dir / f"{scenario_name}_{fault_name}.csv"
        
        if not csv_path.exists():
            raise FileNotFoundError(f"Fault scenario not found: {csv_path}")
        
        df = pd.read_csv(csv_path)
        print(f"✓ Loaded fault scenario: {scenario_name}_{fault_name}")
        return df
    
    def save_fault_scenario(self, df: pd.DataFrame, scenario_name: str,
                           fault_name: str, fault_dir: Optional[Path] = None) -> Path:
        """
        Save sensor fault scenario to CSV.
        
        Args:
            df: DataFrame with faulted data
            scenario_name: e.g., 'S0_Baseline'
            fault_name: e.g., 'PDG_Freeze_Severe'
            fault_dir: Output directory
            
        Returns:
            Path to saved file
        """
        if fault_dir is None:
            fault_dir = self.base_output_dir / "sensor_faults" / "scenarios"
        
        fault_dir.mkdir(parents=True, exist_ok=True)
        csv_path = fault_dir / f"{scenario_name}_{fault_name}.csv"
        
        df.to_csv(csv_path, index=False)
        return csv_path
    
    # ======================================================================
    # METADATA I/O
    # ======================================================================
    
    def load_metadata(self, metadata_file: Path) -> Dict[str, Any]:
        """
        Load JSON metadata file.
        
        Args:
            metadata_file: Path to metadata JSON file
            
        Returns:
            Dictionary with metadata
        """
        if not metadata_file.exists():
            raise FileNotFoundError(f"Metadata file not found: {metadata_file}")
        
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        print(f"✓ Loaded metadata: {metadata_file.name}")
        return metadata
    
    def save_metadata(self, metadata: Dict[str, Any], metadata_file: Path) -> Path:
        """
        Save JSON metadata file.
        
        Args:
            metadata: Dictionary with metadata
            metadata_file: Output path for JSON file
            
        Returns:
            Path to saved file
        """
        metadata_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✓ Saved metadata: {metadata_file}")
        return metadata_file
    
    # ======================================================================
    # BATCH OPERATIONS
    # ======================================================================
    
    def load_all_perturbations(self, scenario_names: Optional[List[str]] = None,
                               scenario_dir: Optional[Path] = None) -> Dict[str, pd.DataFrame]:
        """
        Load all perturbation scenarios (or selected ones).
        
        Args:
            scenario_names: List of scenario names (defaults to S0-S9)
            scenario_dir: Directory containing scenario files
            
        Returns:
            Dictionary {scenario_name: DataFrame}
        """
        if scenario_dir is None:
            scenario_dir = self.base_output_dir / "perturbations"
        
        if scenario_names is None:
            scenario_names = [f"S{i}_*" for i in range(10)]  # Will glob
        
        data = {}
        for scenario_name in scenario_names:
            try:
                data[scenario_name] = self.load_perturbation_data(scenario_name, scenario_dir)
            except FileNotFoundError:
                print(f"✗ Could not load: {scenario_name}")
        
        return data
    
    def get_perturbation_statistics(self, scenario_name: str,
                                    scenario_dir: Optional[Path] = None) -> Dict[str, Any]:
        """
        Compute basic statistics for a perturbation scenario.
        
        Args:
            scenario_name: e.g., 'S0_Baseline'
            scenario_dir: Directory containing scenario files
            
        Returns:
            Dictionary with statistics (mean, std, min, max, etc)
        """
        df = self.load_perturbation_data(scenario_name, scenario_dir)
        
        stats = {}
        for col in df.columns:
            if col.lower() != 'time_s':  # Skip time column
                stats[col] = {
                    'mean': float(df[col].mean()),
                    'std': float(df[col].std()),
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'median': float(df[col].median()),
                }
        
        return stats
    
    # ======================================================================
    # SUMMARY OPERATIONS
    # ======================================================================
    
    def create_summary_report(self, output_path: Optional[Path] = None) -> Dict[str, Any]:
        """
        Create summary report of all generated data.
        
        Args:
            output_path: Optional path to save report as JSON
            
        Returns:
            Dictionary with summary information
        """
        summary = {
            'generated_at': datetime.now().isoformat(),
            'perturbations': {},
            'sensor_faults': {},
        }
        
        # Check perturbations
        perturb_dir = self.base_output_dir / "perturbations"
        if perturb_dir.exists():
            csv_files = list(perturb_dir.glob("*.csv"))
            summary['perturbations'] = {
                'count': len(csv_files),
                'files': [f.stem for f in csv_files],
            }
        
        # Check sensor faults
        fault_dir = self.base_output_dir / "sensor_faults"
        if fault_dir.exists():
            csv_files = list(fault_dir.rglob("*.csv"))
            summary['sensor_faults'] = {
                'count': len(csv_files),
                'directory': str(fault_dir),
            }
        
        if output_path:
            self.save_metadata(summary, output_path)
        
        return summary
