"""
Scenario Validators — Validation functions for sensor fault scenarios

Ensures:
- Valid sensor + fault combinations
- Output files are generated correctly
- Metadata consistency
"""

import logging
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)


class ScenarioValidator:
    """Validates sensor fault scenarios and generated files."""
    
    @staticmethod
    def validate_fault_combination(sensor_name: str, fault_type: str,
                                   severity: str) -> Tuple[bool, str]:
        """
        Validate that sensor + fault + severity is a valid combination.
        
        Args:
            sensor_name: Sensor name (PDG, TPT, etc)
            fault_type: Fault type (Freeze, Drift, etc)
            severity: Severity level (Mild, Severe, etc)
            
        Returns:
            (is_valid, message)
        """
        # This would reference the valid combinations from sensor_faults.py
        # Placeholder for now
        return True, "Valid combination"
    
    @staticmethod
    def validate_output_file(csv_path: Path, 
                            expected_columns: Optional[List[str]] = None,
                            expected_rows: Optional[int] = None) -> Tuple[bool, List[str]]:
        """
        Validate that an output CSV file meets requirements.
        
        Args:
            csv_path: Path to CSV file
            expected_columns: Expected column names
            expected_rows: Expected number of rows (approximate)
            
        Returns:
            (is_valid, list_of_issues)
        """
        issues = []
        
        if not csv_path.exists():
            return False, [f"File not found: {csv_path}"]
        
        try:
            df = pd.read_csv(csv_path)
        except Exception as e:
            return False, [f"Failed to read CSV: {e}"]
        
        # Check columns
        if expected_columns:
            missing = set(expected_columns) - set(df.columns)
            if missing:
                issues.append(f"Missing columns: {missing}")
        
        # Check rows
        if expected_rows:
            if len(df) < expected_rows * 0.9:  # Allow 10% variance
                issues.append(f"Too few rows: {len(df)}, expected ~{expected_rows}")
        
        # Check for NaN
        if df.isna().any().any():
            na_cols = df.columns[df.isna().any()].tolist()
            issues.append(f"Contains NaN in columns: {na_cols}")
        
        return len(issues) == 0, issues
    
    @staticmethod
    def validate_directory_structure(root_dir: Path) -> Tuple[bool, List[str]]:
        """
        Validate that outputs directory has expected structure.
        
        Args:
            root_dir: Root outputs directory
            
        Returns:
            (is_valid, list_of_issues)
        """
        issues = []
        
        required_dirs = [
            'scenarios_with_sensor_faults',
            'fault_metadata',
            'visualization_phase4',
        ]
        
        for dirname in required_dirs:
            dir_path = root_dir / dirname
            if not dir_path.exists():
                issues.append(f"Missing directory: {dirname}")
        
        return len(issues) == 0, issues
    
    @staticmethod
    def count_generated_files(root_dir: Path) -> Dict[str, int]:
        """
        Count generated files in outputs directory.
        
        Args:
            root_dir: Root outputs directory
            
        Returns:
            Dictionary with counts
        """
        counts = {
            'csv_files': len(list(root_dir.rglob('*.csv'))),
            'json_files': len(list(root_dir.rglob('*.json'))),
            'png_files': len(list(root_dir.rglob('*.png'))),
            'html_files': len(list(root_dir.rglob('*.html'))),
        }
        
        return counts
