"""
Perturbation Engine — Main engine for Phase: Process Perturbations (S0-S9)

Consolidates:
- Scenario simulation
- Signal perturbation injection
- Visualization
- Data management

Usage:
    engine = PerturbationEngine(output_dir='./outputs')
    
    # Generate single scenario
    df = engine.simulate_scenario('S1_ChokeStepClose')
    
    # Generate all scenarios
    all_data = engine.generate_all_scenarios(parallel=True)
    
    # Visualize
    engine.visualize('S1_ChokeStepClose', signals=['P_pdg_bar', 'W_lout_kg/s'])
"""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import json
import logging
from datetime import datetime

from core import FOWMSimulator
from utils import DataIOManager, PlottingUtils, ParallelExecutor
from .perturbation_definitions import (
    PERTURBATION_SCENARIOS,
    SIMULATION_DURATION_HOURS,
    SIMULATION_TIMESTEP_SECONDS,
    TRANSIENT_SKIP_STEPS,
    BASE_CHOKE_FRACTION,
    BASE_WGC_RATE_KG_PER_DAY,
    BASE_SEPARATOR_PRESSURE_PA,
    BASE_RESERVOIR_PRESSURE_PA,
)


logger = logging.getLogger(__name__)


class PerturbationEngine:
    """
    Main engine for generating perturbation scenarios (Phase 3).
    
    Coordinates:
    - Simulator setup
    - Perturbation injection
    - Data output
    - Visualization
    """
    
    def __init__(self, output_dir: Path = None, 
                 num_processes: int = None,
                 verbose: bool = True):
        """
        Initialize PerturbationEngine.
        
        Args:
            output_dir: Output directory (default: ./outputs/perturbations)
            num_processes: Number of parallel workers
            verbose: Print progress information
        """
        self.output_dir = (output_dir or Path("./outputs")) / "perturbations"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.verbose = verbose
        
        # Initialize sub-components
        self.data_io = DataIOManager(output_dir.parent if output_dir else Path("./outputs"))
        self.plotter = PlottingUtils()
        self.executor = ParallelExecutor(num_processes=num_processes, use_tqdm=verbose)
        
        # Simulator instance
        self.simulator = FOWMSimulator(well_name="RO-66")
        
        self.scenarios = PERTURBATION_SCENARIOS.copy()
        
        if verbose:
            logger.info(f"PerturbationEngine initialized")
            logger.info(f"Output dir: {self.output_dir}")
            logger.info(f"Scenarios available: {len(self.scenarios)}")
    
    # ======================================================================
    # MAIN SIMULATION METHODS
    # ======================================================================
    
    def simulate_scenario(self, scenario_name: str, 
                         save_data: bool = True) -> pd.DataFrame:
        """
        Execute a single perturbation scenario.
        
        Args:
            scenario_name: Name of scenario (e.g., 'S0_Baseline')
            save_data: Whether to save CSV immediately
            
        Returns:
            DataFrame with time series data
        """
        if scenario_name not in self.scenarios:
            raise ValueError(f"Unknown scenario: {scenario_name}")
        
        scenario = self.scenarios[scenario_name]
        
        if self.verbose:
            logger.info(f"\n{'='*70}")
            logger.info(f"Simulating: {scenario_name}")
            logger.info(f"Description: {scenario.description}")
            logger.info(f"{'='*70}")
        
        # Setup simulator
        self.simulator.set_control_inputs(
            z=BASE_CHOKE_FRACTION,
            W_gc_rate=BASE_WGC_RATE_KG_PER_DAY
        )
        
        # Configure perturbations
        self._configure_perturbations(scenario)
        
        # Run simulation
        duration_seconds = SIMULATION_DURATION_HOURS * 3600
        n_steps = int(duration_seconds / SIMULATION_TIMESTEP_SECONDS)
        
        time_array, states, outputs = self.simulator.run_simulation(
            duration=duration_seconds,
            steps=n_steps
        )
        
        # Convert to DataFrame
        df = pd.DataFrame(outputs)
        df.insert(0, 'time_s', time_array)
        
        # Skip transient
        skip_indices = TRANSIENT_SKIP_STEPS
        df = df.iloc[skip_indices:].reset_index(drop=True)
        
        if self.verbose:
            logger.info(f"✓ Simulation complete: {len(df)} samples")
        
        # Save data
        if save_data:
            self.data_io.save_perturbation_data(df, scenario_name, self.output_dir)
        
        return df
    
    def generate_all_scenarios(self, parallel: bool = True,
                              save_data: bool = True,
                              skip_existing: bool = False) -> Dict[str, pd.DataFrame]:
        """
        Generate all scenarios (S0-S9).
        
        Args:
            parallel: Use parallel execution
            save_data: Save each scenario immediately
            skip_existing: Skip if CSV already exists
            
        Returns:
            Dictionary {scenario_name: DataFrame}
        """
        scenario_names = list(self.scenarios.keys())
        
        # filter existing if skip_existing=True
        if skip_existing:
            scenario_names = [
                name for name in scenario_names
                if not (self.output_dir / f"{name}.csv").exists()
            ]
        
        if len(scenario_names) == 0:
            logger.warning("All scenarios already exist, skipping generation")
            return {}
        
        if self.verbose:
            logger.info(f"\n{'='*70}")
            logger.info(f"Generating {len(scenario_names)} scenarios...")
            logger.info(f"Parallel: {parallel}")
            logger.info(f"{'='*70}\n")
        
        if parallel and len(scenario_names) > 1:
            # Create wrapper for parallel execution
            def _simulate_wrapper(name):
                return self.simulate_scenario(name, save_data=save_data)
            
            results = self.executor.execute_task_dict(
                _simulate_wrapper,
                {name: name for name in scenario_names},
                task_name="Perturbation Scenarios"
            )
            
            return results
        else:
            results = {}
            for name in scenario_names:
                results[name] = self.simulate_scenario(name, save_data=save_data)
            return results
    
    # ======================================================================
    # PERTURBATION CONFIGURATION
    # ======================================================================
    
    def _configure_perturbations(self, scenario):
        """
        Configure the simulator with scenario-specific perturbations.
        
        Args:
            scenario: PerturbationScenario object
        """
        # TODO: Implement perturbation functions from original phase3_perturbations.py
        # This section bridges the old scripts with the new engine
        
        # For now, add logging placeholder
        if scenario.manipulable_params:
            logger.debug(f"Manipulable params: {scenario.manipulable_params}")
        
        if scenario.well_params:
            logger.debug(f"Well params: {scenario.well_params}")
    
    # ======================================================================
    # VISUALIZATION
    # ======================================================================
    
    def visualize(self, scenario_name: str,
                 signals: Optional[List[str]] = None,
                 output_dir: Optional[Path] = None) -> List[Path]:
        """
        Generate visualization plots for a scenario.
        
        Args:
            scenario_name: Scenario to visualize
            signals: Columns to plot (defaults to all numeric)
            output_dir: Output directory for plots
            
        Returns:
            List of saved figure paths
        """
        if output_dir is None:
            output_dir = self.output_dir / "visualizations"
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load data
        df = self.data_io.load_perturbation_data(scenario_name, self.output_dir)
        
        # Default signals if not specified
        if signals is None:
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if 'time_s' in numeric_cols:
                numeric_cols.remove('time_s')
            signals = numeric_cols[:6]  # Limit to first 6
        
        saved_paths = []
        
        # Plot each signal
        for signal in signals:
            if signal not in df.columns:
                logger.warning(f"Signal not found: {signal}")
                continue
            
            fig_path = output_dir / f"{scenario_name}_{signal.replace('/', '_')}.png"
            
            self.plotter.plot_perturbation_signal(
                df, signal,
                scenario_name=scenario_name,
                output_path=fig_path
            )
            
            saved_paths.append(fig_path)
            self.plotter.close_all_figures()
        
        if self.verbose:
            logger.info(f"✓ Generated {len(saved_paths)} visualizations for {scenario_name}")
        
        return saved_paths
    
    def visualize_all(self, signals: Optional[List[str]] = None,
                     num_signals: int = 3) -> Dict[str, List[Path]]:
        """
        Generate visualizations for all scenarios.
        
        Args:
            signals: Specific signals to plot
            num_signals: Number of signals to plot per scenario (if signals=None)
            
        Returns:
            Dictionary {scenario_name: [figure_paths]}
        """
        output_dir = self.output_dir / "visualizations"
        
        results = {}
        for scenario_name in self.scenarios.keys():
            csv_path = self.output_dir / f"{scenario_name}.csv"
            
            if csv_path.exists():
                results[scenario_name] = self.visualize(
                    scenario_name,
                    signals=signals,
                    output_dir=output_dir
                )
        
        return results
    
    # ======================================================================
    # DATA EXPORT & ANALYSIS
    # ======================================================================
    
    def export_metadata(self) -> Path:
        """
        Export metadata for all scenarios.
        
        Returns:
            Path to metadata JSON file
        """
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'simulation': {
                'duration_hours': SIMULATION_DURATION_HOURS,
                'timestep_seconds': SIMULATION_TIMESTEP_SECONDS,
                'transient_skip_steps': TRANSIENT_SKIP_STEPS,
            },
            'base_conditions': {
                'choke_fraction': BASE_CHOKE_FRACTION,
                'wgc_rate_kg_per_day': BASE_WGC_RATE_KG_PER_DAY,
                'separator_pressure_pa': BASE_SEPARATOR_PRESSURE_PA,
                'reservoir_pressure_pa': BASE_RESERVOIR_PRESSURE_PA,
            },
            'scenarios': self._get_scenario_metadata(),
        }
        
        metadata_path = self.output_dir / "metadata.json"
        self.data_io.save_metadata(metadata, metadata_path)
        
        return metadata_path
    
    def _get_scenario_metadata(self) -> Dict[str, Any]:
        """Get metadata for all scenarios."""
        return {name: {
            'description': scenario.description,
            'manipulable_params': scenario.manipulable_params,
            'well_params': scenario.well_params,
        } for name, scenario in self.scenarios.items()}
    
    def get_scenario_statistics(self, scenario_name: str) -> Dict[str, Any]:
        """
        Compute statistics for a scenario.
        
        Args:
            scenario_name: Scenario to analyze
            
        Returns:
            Dictionary with statistics
        """
        return self.data_io.get_perturbation_statistics(scenario_name, self.output_dir)
    
    # ======================================================================
    # UTILITY
    # ======================================================================
    
    def list_scenarios(self, detailed: bool = False) -> List[str] or Dict:
        """
        List available scenarios.
        
        Args:
            detailed: Include descriptions
            
        Returns:
            List of names or dictionary with details
        """
        if detailed:
            return {name: scenario.description 
                   for name, scenario in self.scenarios.items()}
        else:
            return list(self.scenarios.keys())
    
    def load_existing_scenario(self, scenario_name: str) -> pd.DataFrame:
        """Load an existing scenario from disk."""
        return self.data_io.load_perturbation_data(scenario_name, self.output_dir)
