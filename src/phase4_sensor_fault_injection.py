"""
PHASE 4: SENSOR FAULT INJECTION - EXECUTION SCRIPT

This script generates all Phase 4 sensor fault scenarios from Phase 3 clean data.

Usage:
    python phase4_sensor_fault_injection.py

Output:
    - outputs_phase4/scenarios_with_sensor_faults/  [400+ CSV files]
    - outputs_phase4/fault_metadata/                [JSON configuration files]
    - outputs_phase4/visualization_phase4/          [Statistics & guides]

Author: PETROBRAS Confiança em Sensores Project
Date: March 30, 2026
"""

import numpy as np
import pandas as pd
from pathlib import Path
import json
from tqdm import tqdm
from multiprocessing import Pool
from typing import Dict, List, Tuple
import logging

from sensor_faults import (
    SensorDefinition,
    FaultDefinition,
    FaultType,
    SensorFaultInjector,
    get_standard_sensors,
    get_fault_recommendations,
    get_severity_levels,
    is_valid_combination
)


# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_DIR = Path("./outputs_phase3")
OUTPUT_DIR = Path("./outputs_phase4")
OUTPUT_DIR_SCENARIOS = OUTPUT_DIR / "scenarios_with_sensor_faults"
OUTPUT_DIR_METADATA = OUTPUT_DIR / "fault_metadata"
OUTPUT_DIR_VIZ = OUTPUT_DIR / "visualization_phase4"

ONSET_HOUR_DEFAULT = 100.0      # Faults start at 100 hours
DURATION_HOUR_DEFAULT = 48.0    # Faults last 48 hours

# Parallel execution
NUM_PROCESSES = 4

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# CLASS: Phase4Generator
# ============================================================================

class Phase4Generator:
    """Generate Phase 4 sensor fault scenarios."""
    
    def __init__(self):
        """Initialize generator."""
        self.sensors = get_standard_sensors()
        self.recommendations = get_fault_recommendations()
        self.severities = get_severity_levels()
        self.scenarios = []
        self.metadata_log = []
        
        # Create output directories
        self._create_output_dirs()
    
    def _create_output_dirs(self):
        """Create output directory structure."""
        OUTPUT_DIR_SCENARIOS.mkdir(parents=True, exist_ok=True)
        OUTPUT_DIR_METADATA.mkdir(parents=True, exist_ok=True)
        OUTPUT_DIR_VIZ.mkdir(parents=True, exist_ok=True)
        logger.info(f"Output directories created: {OUTPUT_DIR}")
    
    def _load_phase3_scenario(self, scenario_file: Path) -> pd.DataFrame:
        """Load a Phase 3 CSV file."""
        try:
            df = pd.read_csv(scenario_file)
            return df
        except Exception as e:
            logger.error(f"Failed to load {scenario_file}: {e}")
            return None
    
    def _inject_fault(
        self,
        scenario_name: str,
        sensor: SensorDefinition,
        df: pd.DataFrame,
        fault_type: FaultType,
        severity: str
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Inject a single fault into a scenario.
        
        Returns:
            (augmented_df, fault_metadata)
        """
        # Get source column
        source_col = sensor.source_column
        
        # Skip if column doesn't exist
        if source_col not in df.columns:
            logger.debug(f"Column {source_col} not found in {scenario_name}")
            return None, None
        
        # Create fault definition
        fault_def = FaultDefinition(
            sensor=sensor,
            fault_type=fault_type,
            onset_hour=ONSET_HOUR_DEFAULT,
            duration_hour=DURATION_HOUR_DEFAULT,
            severity=severity
        )
        
        # Create injector
        injector = SensorFaultInjector(fault_def)
        
        # Extract time and values
        time_hours = df['time_h'].values
        true_values = df[source_col].values
        
        # Apply fault
        faulted_values = injector.apply_to_timeseries(time_hours, true_values)
        
        # Create augmented dataframe
        df_aug = df.copy()
        
        # Add clean and faulted columns
        clean_col = f"{source_col}_clean"
        faulted_col = f"{source_col}_faulted"
        
        df_aug[clean_col] = true_values
        df_aug[faulted_col] = faulted_values
        
        # Add fault metadata columns
        df_aug['fault_active'] = 0
        df_aug['fault_type'] = fault_type.value
        df_aug['fault_severity'] = severity
        df_aug['fault_onset_h'] = ONSET_HOUR_DEFAULT
        df_aug['fault_duration_h'] = DURATION_HOUR_DEFAULT
        df_aug['sensor'] = sensor.name
        
        # Mark fault active window
        fault_mask = (
            (time_hours >= ONSET_HOUR_DEFAULT) &
            (time_hours < ONSET_HOUR_DEFAULT + DURATION_HOUR_DEFAULT)
        )
        df_aug.loc[fault_mask, 'fault_active'] = 1
        
        # Get metadata
        fault_metadata = injector.get_fault_signature()
        fault_metadata['scenario'] = scenario_name
        
        return df_aug, fault_metadata
    
    def _generate_scenario_faults(self, scenario_file: Path) -> List[Dict]:
        """
        Generate all faults for a single scenario.
        
        Returns:
            List of result metadata dictionaries
        """
        scenario_name = scenario_file.stem  # e.g., "S0_Baseline"
        logger.info(f"Processing scenario: {scenario_name}")
        
        # Load clean data
        df = self._load_phase3_scenario(scenario_file)
        if df is None:
            return []
        
        results = []
        
        # Iterate through sensors and faults
        for sensor_name, sensor_def in self.sensors.items():
            # Check if sensor column exists
            if sensor_def.source_column not in df.columns:
                logger.debug(f"Skipping {sensor_name} - column not in Phase 3 data")
                continue
            
            # Get fault types for this sensor
            fault_types = self.recommendations.get(sensor_name, [])
            
            for fault_type in fault_types:
                for severity in self.severities:
                    # Inject fault
                    df_aug, fault_meta = self._inject_fault(
                        scenario_name,
                        sensor_def,
                        df,
                        fault_type,
                        severity
                    )
                    
                    if df_aug is None:
                        continue
                    
                    # Generate output filename
                    fault_id = (
                        f"{scenario_name}_{sensor_name}_"
                        f"{fault_type.value}_{severity}_"
                        f"{int(ONSET_HOUR_DEFAULT)}h{int(DURATION_HOUR_DEFAULT)}h"
                    )
                    output_file = OUTPUT_DIR_SCENARIOS / f"{fault_id}.csv"
                    
                    # Save CSV
                    try:
                        df_aug.to_csv(output_file, index=False)
                        logger.debug(f"Saved: {output_file.name}")
                    except Exception as e:
                        logger.error(f"Failed to save {output_file}: {e}")
                        continue
                    
                    # Record metadata
                    result_meta = {
                        'file': output_file.name,
                        'fault_id': fault_id,
                        'scenario': scenario_name,
                        'sensor': sensor_name,
                        'fault_type': fault_type.value,
                        'severity': severity,
                        'rows': len(df_aug),
                        'fault_metadata': fault_meta
                    }
                    results.append(result_meta)
        
        return results
    
    def generate_all_scenarios(self):
        """Generate Phase 4 data for all Phase 3 scenarios."""
        logger.info("=" * 70)
        logger.info("PHASE 4: SENSOR FAULT INJECTION - GENERATION STARTED")
        logger.info("=" * 70)
        
        # Find all Phase 3 CSV files
        phase3_files = sorted(INPUT_DIR.glob("S*.csv"))
        
        if not phase3_files:
            logger.error(f"No Phase 3 CSV files found in {INPUT_DIR}")
            return False
        
        logger.info(f"Found {len(phase3_files)} Phase 3 scenarios")
        
        # Process scenarios
        for scenario_file in tqdm(phase3_files, desc="Scenarios"):
            results = self._generate_scenario_faults(scenario_file)
            self.metadata_log.extend(results)
        
        logger.info(f"Total fault scenarios generated: {len(self.metadata_log)}")
        return True
    
    def save_metadata(self):
        """Save fault injection metadata."""
        logger.info("Saving metadata...")
        
        # Main injection log
        log_file = OUTPUT_DIR_METADATA / "fault_injection_log.json"
        try:
            with open(log_file, 'w') as f:
                json.dump(self.metadata_log, f, indent=2)
            logger.info(f"Metadata saved: {log_file}")
        except Exception as e:
            logger.error(f"Failed to save metadata: {e}")
            return False
        
        # Sensor definitions
        sensors_file = OUTPUT_DIR_METADATA / "sensor_definitions.json"
        try:
            sensors_dict = {name: sensor.to_dict() for name, sensor in self.sensors.items()}
            with open(sensors_file, 'w') as f:
                json.dump(sensors_dict, f, indent=2)
            logger.info(f"Sensor definitions saved: {sensors_file}")
        except Exception as e:
            logger.error(f"Failed to save sensor definitions: {e}")
            return False
        
        # Fault type information
        faults_file = OUTPUT_DIR_METADATA / "fault_type_definitions.json"
        try:
            faults_dict = {
                "types": [ft.value for ft in FaultType],
                "descriptions": {
                    "freeze": "Sensor stuck at arbitrary value",
                    "zero": "Sensor stuck at zero (signal loss)",
                    "drift": "Linear time-varying bias",
                    "bias": "Constant additive offset",
                    "noise": "Random signal perturbation",
                    "descalib": "Multiplicative scaling error",
                    "hysteresis": "Rate-limiting / lag behavior"
                },
                "severities": self.severities,
                "onset_hour_default": ONSET_HOUR_DEFAULT,
                "duration_hour_default": DURATION_HOUR_DEFAULT
            }
            with open(faults_file, 'w') as f:
                json.dump(faults_dict, f, indent=2)
            logger.info(f"Fault definitions saved: {faults_file}")
        except Exception as e:
            logger.error(f"Failed to save fault definitions: {e}")
            return False
        
        # Combination matrix
        matrix_file = OUTPUT_DIR_METADATA / "combination_matrix.json"
        try:
            with open(matrix_file, 'w') as f:
                json.dump(self.recommendations, f, indent=2,
                         default=lambda x: x.value if isinstance(x, FaultType) else str(x))
            logger.info(f"Combination matrix saved: {matrix_file}")
        except Exception as e:
            logger.error(f"Failed to save combination matrix: {e}")
            return False
        
        return True
    
    def generate_summary(self):
        """Generate summary statistics."""
        logger.info("Generating summary statistics...")
        
        # Count by sensor
        sensor_counts = {}
        fault_counts = {}
        severity_counts = {}
        
        for item in self.metadata_log:
            sensor = item['sensor']
            fault_type = item['fault_type']
            severity = item['severity']
            
            sensor_counts[sensor] = sensor_counts.get(sensor, 0) + 1
            fault_counts[fault_type] = fault_counts.get(fault_type, 0) + 1
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        summary = {
            "total_files_generated": len(self.metadata_log),
            "scenarios_processed": len(set(item['scenario'] for item in self.metadata_log)),
            "sensors": {
                "count": len(self.sensors),
                "names": list(self.sensors.keys()),
                "fault_counts": sensor_counts
            },
            "faults": {
                "fault_type_counts": fault_counts,
                "severity_counts": severity_counts,
                "total_fault_types": len(FaultType),
                "total_severities": len(self.severities)
            }
        }
        
        # Save summary
        summary_file = OUTPUT_DIR_METADATA / "phase4_summary.json"
        try:
            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2)
            logger.info(f"Summary saved: {summary_file}")
        except Exception as e:
            logger.error(f"Failed to save summary: {e}")
        
        # Log summary to console
        logger.info("\n" + "=" * 70)
        logger.info("PHASE 4 GENERATION SUMMARY")
        logger.info("=" * 70)
        logger.info(f"Total files generated: {summary['total_files_generated']}")
        logger.info(f"Scenarios processed: {summary['scenarios_processed']}")
        logger.info(f"Sensors covered: {summary['sensors']['count']}")
        logger.info(f"Fault types injected: {summary['faults']['total_fault_types']}")
        logger.info(f"Severity levels: {summary['faults']['total_severities']}")
        logger.info("\nFault counts by sensor:")
        for sensor, count in sorted(sensor_counts.items()):
            logger.info(f"  {sensor:10s}: {count:3d} scenarios")
        logger.info("\nFault counts by type:")
        for fault_type, count in sorted(fault_counts.items()):
            logger.info(f"  {fault_type:12s}: {count:3d} scenarios")
        logger.info("\n" + "=" * 70)
        
        return summary


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main execution function."""
    try:
        # Initialize generator
        generator = Phase4Generator()
        
        # Generate all scenarios
        if not generator.generate_all_scenarios():
            logger.error("Failed to generate scenarios")
            return False
        
        # Save metadata
        if not generator.save_metadata():
            logger.error("Failed to save metadata")
            return False
        
        # Generate summary
        generator.generate_summary()
        
        logger.info("=" * 70)
        logger.info("PHASE 4 GENERATION COMPLETED SUCCESSFULLY")
        logger.info("=" * 70)
        logger.info(f"Output directory: {OUTPUT_DIR}")
        
        return True
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
