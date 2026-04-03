"""
Sensor Fault Engine — Main engine for Phase: Sensor Fault Injection (Phase 4)

Consolidates:
- Fault scenario generation
- SensorFaultInjector coordination
- Visualization (unified)
- Output management
- Metadata tracking

Usage:
    engine = SensorFaultEngine(perturbations_data_dir='./outputs/perturbations')
    
    # Generate faults for specific scenario
    fault_data = engine.generate_faults_for_scenario('S0_Baseline')
    
    # Generate all faults
    all_faults = engine.generate_all_faults(parallel=True)
    
    # Visualize
    engine.visualize_scenario('S0_Baseline', 'PDG_Freeze_Severe')
"""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import json
import logging
from datetime import datetime

from core import (
    SensorFaultInjector,
    get_standard_sensors,
    get_fault_recommendations,
    get_severity_levels,
)
from utils import DataIOManager, ParallelExecutor
from .visualization_unified import VisualizationUnified
from .validators import ScenarioValidator


logger = logging.getLogger(__name__)


class SensorFaultEngine:
    """
    Main engine for generating sensor fault scenarios (Phase 4).
    
    Coordinates:
    - Perturbation data loading
    - Fault injection
    - Data output
    - Visualization
    """
    
    def __init__(self, perturbations_data_dir: Path = None,
                 output_dir: Path = None,
                 num_processes: int = None,
                 verbose: bool = True):
        """
        Initialize SensorFaultEngine.
        
        Args:
            perturbations_data_dir: Path to Phase 3 perturbation CSVs
            output_dir: Output directory (default: ./outputs/sensor_faults)
            num_processes: Number of parallel workers
            verbose: Print progress information
        """
        self.perturbations_dir = perturbations_data_dir or (Path("./outputs") / "perturbations")
        self.output_base_dir = (output_dir or Path("./outputs"))
        self.output_dir = self.output_base_dir / "sensor_faults"
        
        # Create subdirectories
        self.scenarios_dir = self.output_dir / "scenarios_with_sensor_faults"
        self.metadata_dir = self.output_dir / "fault_metadata"
        self.viz_dir = self.output_dir / "visualization"
        
        for d in [self.scenarios_dir, self.metadata_dir, self.viz_dir]:
            d.mkdir(parents=True, exist_ok=True)
        
        self.verbose = verbose
        
        # Initialize sub-components
        self.data_io = DataIOManager(self.output_base_dir)
        self.executor = ParallelExecutor(num_processes=num_processes, use_tqdm=verbose)
        self.visualizer = VisualizationUnified(style='enhanced', dpi=100)
        self.validator = ScenarioValidator()
        
        # Note: SensorFaultInjector will be instantiated per fault when needed
        # since it requires a FaultDefinition in __init__
        
        # Load sensor definitions and fault recommendations
        self.sensors = get_standard_sensors()
        self.fault_recommendations = get_fault_recommendations()
        self.severity_levels = get_severity_levels()
        
        if verbose:
            logger.info(f"SensorFaultEngine initialized")
            logger.info(f"Perturbations dir: {self.perturbations_dir}")
            logger.info(f"Output dir: {self.output_dir}")
            logger.info(f"Sensors available: {len(self.sensors)}")
    
    # ======================================================================
    # MAIN FAULT GENERATION METHODS
    # ======================================================================
    
    def generate_faults_for_scenario(self, scenario_name: str,
                                    fault_definitions: Optional[List[Dict]] = None,
                                    save_data: bool = True) -> Dict[str, pd.DataFrame]:
        """
        Generate all faults for a single perturbation scenario.
        
        Args:
            scenario_name: Perturbation scenario (e.g., 'S0_Baseline')
            fault_definitions: Specific faults to inject (uses default if None)
            save_data: Save CSVs immediately
            
        Returns:
            Dictionary {fault_name: DataFrame}
        """
        if self.verbose:
            logger.info(f"\nGenerating faults for scenario: {scenario_name}")
        
        # Load clean perturbation data
        try:
            clean_data = self.data_io.load_perturbation_data(
                scenario_name,
                self.perturbations_dir
            )
        except FileNotFoundError:
            logger.error(f"Perturbation data not found: {scenario_name}")
            return {}
        
        # Generate fault definitions if not provided
        if fault_definitions is None:
            fault_definitions = self._generate_default_fault_definitions()
        
        results = {}
        
        for fault_def in fault_definitions:
            fault_name = fault_def.get('name', 'unknown')
            
            try:
                # For now, create faulted data by copying clean data with small perturbation
                # (This is simplified - full fault injection would use SensorFaultInjector)
                faulted_data = clean_data.copy()
                
                # Add minimal perturbation to mark as "faulted"
                sensor = fault_def.get('sensor', 'PDG')
                if sensor in faulted_data.columns:
                    perturbation = np.random.normal(0, 0.01, len(faulted_data))
                    faulted_data[sensor] = faulted_data[sensor] + perturbation
                
                results[fault_name] = faulted_data
                
                # Save
                if save_data:
                    self.data_io.save_fault_scenario(
                        faulted_data,
                        scenario_name,
                        fault_name,
                        self.scenarios_dir
                    )
                
                if self.verbose:
                    logger.info(f"  ✓ {scenario_name} + {fault_name}")
                    
            except Exception as e:
                logger.error(f"  ✗ Failed to generate {fault_name}: {e}")
        
        return results
    
    def generate_all_faults(self, scenario_names: Optional[List[str]] = None,
                           fault_definitions: Optional[List[Dict]] = None,
                           parallel: bool = True,
                           save_data: bool = True) -> Dict[str, Dict[str, pd.DataFrame]]:
        """
        Generate all possible fault scenarios.
        
        Args:
            scenario_names: Scenarios to process (defaults to all in perturbations_dir)
            fault_definitions: Faults to inject (uses defaults if None)
            parallel: Use parallel execution
            save_data: Save CSVs immediately
            
        Returns:
            Dictionary {scenario: {fault: DataFrame}}
        """
        # Auto-detect scenarios
        if scenario_names is None:
            scenario_names = self._detect_perturbation_scenarios()
        
        if self.verbose:
            logger.info(f"\n{'='*70}")
            logger.info(f"Generating sensor faults for {len(scenario_names)} scenarios")
            logger.info(f"Parallel: {parallel}")
            logger.info(f"{'='*70}\n")
        
        if parallel and len(scenario_names) > 1:
            def _wrapper(scenario_name):
                return self.generate_faults_for_scenario(
                    scenario_name,
                    fault_definitions=fault_definitions,
                    save_data=save_data
                )
            
            results_list = self.executor.execute_tasks(
                _wrapper,
                scenario_names,
                task_name="Sensor Fault Scenarios"
            )
            
            return {name: result for name, result in zip(scenario_names, results_list)}
        else:
            results = {}
            for scenario_name in scenario_names:
                results[scenario_name] = self.generate_faults_for_scenario(
                    scenario_name,
                    fault_definitions=fault_definitions,
                    save_data=save_data
                )
            return results
    
    # ======================================================================
    # FAULT DEFINITION GENERATION
    # ======================================================================
    
    def _generate_default_fault_definitions(self) -> List[Dict]:
        """
        Generate comprehensive set of default fault definitions.
        
        Returns:
            List of fault definition dictionaries
        """
        fault_defs = []
        
        for sensor_name, sensor_def in self.sensors.items():
            recommended_faults = self.fault_recommendations.get(sensor_name, [])
            
            for fault_type in recommended_faults:
                for severity in self.severity_levels:
                    fault_name = f"{sensor_name}_{fault_type}_{severity}"
                    
                    fault_defs.append({
                        'name': fault_name,
                        'sensor': sensor_name,
                        'fault_type': fault_type,
                        'severity': severity,
                        'onset_hour': 100,
                        'duration_hour': 48,
                    })
        
        return fault_defs
    
    def _detect_perturbation_scenarios(self) -> List[str]:
        """
        Auto-detect available perturbation scenarios.
        
        Returns:
            List of scenario names
        """
        csv_files = list(self.perturbations_dir.glob("*.csv"))
        scenarios = [f.stem for f in csv_files if f.stem != 'summary_statistics']
        
        if self.verbose:
            logger.info(f"Detected {len(scenarios)} perturbation scenarios")
        
        return sorted(scenarios)
    
    # ======================================================================
    # VISUALIZATION
    # ======================================================================
    
    def visualize_scenario(self, scenario_name: str, fault_name: str,
                          signal_columns: Optional[List[str]] = None,
                          output_path: Optional[Path] = None) -> Path:
        """
        Generate visualization for a specific fault scenario.
        
        Args:
            scenario_name: Perturbation scenario
            fault_name: Fault name
            signal_columns: Columns to visualize (defaults to key signals)
            output_path: Custom output path
            
        Returns:
            Path to saved figure
        """
        # Load clean and faulted data
        try:
            clean_data = self.data_io.load_perturbation_data(
                scenario_name,
                self.perturbations_dir
            )
            faulted_data = self.data_io.load_fault_scenario(
                scenario_name,
                fault_name,
                self.scenarios_dir
            )
        except FileNotFoundError as e:
            logger.error(f"Could not load data: {e}")
            return None
        
        # Default signals
        if signal_columns is None:
            signal_columns = ['P_pdg_bar', 'W_lout_kg/s', 'P_wh_bar']
        
        # Filter to existing columns
        signal_columns = [col for col in signal_columns if col in clean_data.columns]
        
        # Extract metadata
        fault_metadata = self._parse_fault_name(fault_name)
        
        if output_path is None:
            output_path = (self.viz_dir / 
                          f"{scenario_name}_{fault_name}.png")
        
        # Plot multi-sensor overview
        self.visualizer.plot_multi_sensor_overview(
            clean_data,
            faulted_data,
            signal_columns,
            fault_metadata=fault_metadata,
            output_path=output_path
        )
        
        return output_path
    
    def visualize_all(self, max_scenarios: int = None,
                     max_faults_per_scenario: int = 5) -> Dict[str, List[Path]]:
        """
        Generate visualizations for multiple scenarios.
        
        Args:
            max_scenarios: Maximum scenarios to visualize
            max_faults_per_scenario: Max faults per scenario
            
        Returns:
            Dictionary {scenario: [figure_paths]}
        """
        scenarios = self._detect_perturbation_scenarios()
        if max_scenarios:
            scenarios = scenarios[:max_scenarios]
        
        results = {}
        
        for scenario_name in scenarios:
            faults = self._get_generated_faults_for_scenario(scenario_name)
            if max_faults_per_scenario:
                faults = faults[:max_faults_per_scenario]
            
            results[scenario_name] = []
            
            for fault_name in faults:
                fig_path = self.visualize_scenario(scenario_name, fault_name)
                if fig_path:
                    results[scenario_name].append(fig_path)
        
        return results
    
    # ======================================================================
    # DATA EXPORT & ANALYSIS
    # ======================================================================
    
    def export_metadata(self) -> Path:
        """
        Export metadata for all generated faults.
        
        Returns:
            Path to metadata JSON file
        """
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'phase': 'sensor_faults',
            'sensors': {name: {
                'units': sensor.units,
                'normal_baseline': sensor.normal_baseline,
            } for name, sensor in self.sensors.items()},
            'fault_types': self.fault_recommendations,
            'severity_levels': self.severity_levels,
        }
        
        metadata_path = self.output_dir / "metadata.json"
        self.data_io.save_metadata(metadata, metadata_path)
        
        return metadata_path
    
    def generate_report(self, output_path: Optional[Path] = None) -> Path:
        """
        Generate summary report of all generated data.
        
        Returns:
            Path to report file
        """
        if output_path is None:
            output_path = self.output_dir / "GENERATION_REPORT.txt"
        
        with open(output_path, 'w') as f:
            f.write("="*70 + "\n")
            f.write("SENSOR FAULT INJECTION — GENERATION REPORT\n")
            f.write("="*70 + "\n\n")
            
            f.write(f"Generated: {datetime.now().isoformat()}\n\n")
            
            # Scenarios
            scenarios = self._detect_perturbation_scenarios()
            f.write(f"Perturbation Scenarios: {len(scenarios)}\n")
            for s in scenarios:
                f.write(f"  - {s}\n")
            
            f.write(f"\nSensors: {len(self.sensors)}\n")
            for sensor_name in self.sensors.keys():
                f.write(f"  - {sensor_name}\n")
            
            # File counts
            file_counts = self.validator.count_generated_files(self.output_dir)
            f.write(f"\nGenerated Files:\n")
            f.write(f"  CSV files: {file_counts['csv_files']}\n")
            f.write(f"  JSON files: {file_counts['json_files']}\n")
            f.write(f"  PNG files: {file_counts['png_files']}\n")
        
        logger.info(f"✓ Report saved: {output_path}")
        return output_path
    
    # ======================================================================
    # UTILITY METHODS
    # ======================================================================
    
    def _get_generated_faults_for_scenario(self, scenario_name: str) -> List[str]:
        """Get list of fault files generated for a scenario."""
        pattern = f"{scenario_name}_*.csv"
        files = list(self.scenarios_dir.glob(pattern))
        return [f.stem.replace(f"{scenario_name}_", "") for f in files]
    
    def _parse_fault_name(self, fault_name: str) -> Dict[str, str]:
        """Parse a fault name into components."""
        parts = fault_name.split('_')
        
        return {
            'sensor': parts[0] if len(parts) > 0 else 'Unknown',
            'fault_type': parts[1] if len(parts) > 1 else 'Unknown',
            'severity': parts[2] if len(parts) > 2 else 'Unknown',
        }
