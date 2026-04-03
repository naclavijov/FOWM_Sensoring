"""
PHASE 4B: SEVERE SENSOR FAULT INJECTION - FOCUSED GENERATION

This script generates Phase 4B sensor fault scenarios with SEVERE severity,
focusing on DRIFT and ZERO fault types for all scenarios (S0-S9).

Key Features:
- Only SEVERE severity faults
- Focus on DRIFT and ZERO fault types (physically realistic failures)
- All 5 sensors: PDG, TPT, Ptop, W_GL, W_lout
- All 10 scenarios: S0-S9
- Onset: 100h, Duration: 48h

Output:
    - outputs_phase4_severe/scenarios_with_sensor_faults/  [400-500 CSV files]
    - outputs_phase4_severe/fault_metadata/                [JSON configuration files]

Author: PETROBRAS Confiança em Sensores Project
Date: March 30, 2026
"""

import numpy as np
import pandas as pd
from pathlib import Path
import json
import logging

from sensor_faults import (
    SensorDefinition,
    FaultDefinition,
    FaultType,
    SensorFaultInjector,
    get_standard_sensors,
    get_fault_recommendations,
)

# ============================================================================
# CONFIGURATION
# ============================================================================

# Get the script directory
SCRIPT_DIR = Path(__file__).parent

INPUT_DIR = SCRIPT_DIR / "outputs_phase3"
OUTPUT_DIR = SCRIPT_DIR / "outputs_phase4_severe"
OUTPUT_DIR_SCENARIOS = OUTPUT_DIR / "scenarios_with_sensor_faults"
OUTPUT_DIR_METADATA = OUTPUT_DIR / "fault_metadata"

ONSET_HOUR_DEFAULT = 100.0      # Faults start at 100 hours
DURATION_HOUR_DEFAULT = 48.0    # Faults last 48 hours

# FOCUSED CONFIGURATION
TARGET_FAULT_TYPES = [FaultType.DRIFT, FaultType.ZERO]
TARGET_SEVERITY = "severe"
TARGET_SCENARIOS = ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9"]

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# CLASS: Phase4SevereGenerator
# ============================================================================

class Phase4SevereGenerator:
    """Generate Phase 4B with severely faulted sensor scenarios."""
    
    def __init__(self):
        """Initialize generator."""
        self.sensors = get_standard_sensors()
        self.recommendations = get_fault_recommendations()
        self.scenarios = []
        self.metadata_log = []
        
        # Create output directories
        self._create_output_dirs()
    
    def _create_output_dirs(self):
        """Create output directory structure."""
        OUTPUT_DIR_SCENARIOS.mkdir(parents=True, exist_ok=True)
        OUTPUT_DIR_METADATA.mkdir(parents=True, exist_ok=True)
        logger.info(f"Output directories created: {OUTPUT_DIR}")
    
    def _load_phase3_scenario(self, scenario_file: Path) -> pd.DataFrame:
        """Load a Phase 3 CSV file."""
        try:
            df = pd.read_csv(scenario_file)
            logger.debug(f"Loaded: {scenario_file.name} ({len(df)} rows)")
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
    ) -> tuple:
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
        
        try:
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
            
            # FIX: OVERWRITE original column with faulted values during fault window
            # This ensures that df[source_col] reflects REALITY (what actually happens in the system)
            # Outside fault window: original column = clean data
            # During fault window:  original column = faulted data
            # This makes the data semantically correct and visualizations coherent
            df_aug.loc[fault_mask, source_col] = faulted_values[fault_mask]
            
            # Get metadata
            fault_metadata = injector.get_fault_signature()
            fault_metadata['scenario'] = scenario_name
            fault_metadata['scenario_file'] = df.get('scenario_file', 'unknown')
            
            return df_aug, fault_metadata
            
        except Exception as e:
            logger.error(f"Error injecting fault for {scenario_name}/{sensor.name}/{fault_type.value}: {e}")
            return None, None
    
    def _generate_scenario_faults(self, scenario_file: Path, scenario_code: str) -> list:
        """
        Generate SEVERE faults (DRIFT and ZERO only) for a single scenario.
        
        Returns:
            List of result metadata dictionaries
        """
        scenario_name = scenario_file.stem  # e.g., "S0_Baseline"
        logger.info(f"Processing: {scenario_code} - {scenario_name}")
        
        # Load clean data
        df = self._load_phase3_scenario(scenario_file)
        if df is None:
            return []
        
        results = []
        fault_count = 0
        skip_count = 0
        
        # Iterate through sensors
        for sensor_name, sensor_def in self.sensors.items():
            # Check if sensor column exists
            if sensor_def.source_column not in df.columns:
                logger.debug(f"  Skipping {sensor_name} - column not in Phase 3 data")
                skip_count += 1
                continue
            
            # Inject each target fault type
            for fault_type in TARGET_FAULT_TYPES:
                # Inject fault with SEVERE severity
                df_aug, fault_meta = self._inject_fault(
                    scenario_name,
                    sensor_def,
                    df,
                    fault_type,
                    TARGET_SEVERITY
                )
                
                if df_aug is None:
                    skip_count += 1
                    continue
                
                # Generate output filename
                fault_id = (
                    f"{scenario_code}_{scenario_name}_{sensor_name}_"
                    f"{fault_type.value}_{TARGET_SEVERITY}_"
                    f"{int(ONSET_HOUR_DEFAULT)}h{int(DURATION_HOUR_DEFAULT)}h"
                )
                output_file = OUTPUT_DIR_SCENARIOS / f"{fault_id}.csv"
                
                # Save CSV
                try:
                    df_aug.to_csv(output_file, index=False)
                    logger.debug(f"  Saved: {output_file.name}")
                    fault_count += 1
                except Exception as e:
                    logger.error(f"Failed to save {output_file}: {e}")
                    skip_count += 1
                    continue
                
                # Record metadata
                result_meta = {
                    'file': output_file.name,
                    'fault_id': fault_id,
                    'scenario_code': scenario_code,
                    'scenario_name': scenario_name,
                    'sensor': sensor_name,
                    'fault_type': fault_type.value,
                    'severity': TARGET_SEVERITY,
                    'rows': len(df_aug),
                    'fault_active_rows': int(df_aug['fault_active'].sum()),
                    'fault_onset_h': ONSET_HOUR_DEFAULT,
                    'fault_duration_h': DURATION_HOUR_DEFAULT,
                    'fault_metadata': fault_meta
                }
                results.append(result_meta)
        
        logger.info(f"  Generated: {fault_count} faults, Skipped: {skip_count}")
        return results
    
    def generate_all_scenarios(self):
        """Generate Phase 4B data for all specified scenarios."""
        logger.info("=" * 80)
        logger.info("PHASE 4B: SEVERE SENSOR FAULT INJECTION - GENERATION STARTED")
        logger.info("=" * 80)
        logger.info(f"Target fault types: {[ft.value for ft in TARGET_FAULT_TYPES]}")
        logger.info(f"Target severity: {TARGET_SEVERITY}")
        logger.info(f"Target scenarios: {TARGET_SCENARIOS}")
        logger.info("=" * 80)
        
        # Find Phase 3 CSV files matching target scenarios
        phase3_files = []
        for scenario_code in TARGET_SCENARIOS:
            matching_files = list(INPUT_DIR.glob(f"{scenario_code}_*.csv"))
            if matching_files:
                phase3_files.append((scenario_code, matching_files[0]))
            else:
                logger.warning(f"Could not find Phase 3 file for {scenario_code}")
        
        if not phase3_files:
            logger.error(f"No Phase 3 CSV files found for target scenarios")
            return False
        
        logger.info(f"Found {len(phase3_files)} matching Phase 3 scenarios")
        
        # Process scenarios
        for i, (scenario_code, scenario_file) in enumerate(phase3_files):
            logger.info(f"Processing scenario {i+1}/{len(phase3_files)}")
            results = self._generate_scenario_faults(scenario_file, scenario_code)
            self.metadata_log.extend(results)
        
        logger.info("=" * 80)
        logger.info(f"Total fault scenarios generated: {len(self.metadata_log)}")
        logger.info("=" * 80)
        return True
    
    def save_metadata(self):
        """Save fault injection metadata and summaries."""
        logger.info("Saving metadata...")
        
        # Main injection log
        log_file = OUTPUT_DIR_METADATA / "fault_injection_log_severe.json"
        try:
            with open(log_file, 'w') as f:
                json.dump(self.metadata_log, f, indent=2)
            logger.info(f"Injection log saved: {log_file}")
        except Exception as e:
            logger.error(f"Failed to save injection log: {e}")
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
        
        # Phase 4B Summary
        summary_file = OUTPUT_DIR_METADATA / "phase4b_summary.json"
        try:
            summary = {
                'title': 'PHASE 4B: Severe Sensor Fault Measurements',
                'severity': TARGET_SEVERITY,
                'fault_types': [ft.value for ft in TARGET_FAULT_TYPES],
                'scenarios': TARGET_SCENARIOS,
                'total_files': len(self.metadata_log),
                'faults_per_scenario': len(TARGET_FAULT_TYPES) * len(self.sensors),
                'onset_hour': ONSET_HOUR_DEFAULT,
                'duration_hour': DURATION_HOUR_DEFAULT,
                'description': (
                    'High-severity sensor faults (DRIFT and ZERO) for all 10 scenarios. '
                    'DRIFT: Linear time-varying bias simulating sensor drift over time. '
                    'ZERO: Sensor stuck at zero (signal loss) simulating complete sensor failure.'
                ),
                'use_cases': [
                    'Training robust IC detectors for severe faults',
                    'Benchmarking fault detection algorithms',
                    'Validating sensor redundancy systems',
                    'Extreme case analysis'
                ]
            }
            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2)
            logger.info(f"Phase 4B summary saved: {summary_file}")
        except Exception as e:
            logger.error(f"Failed to save summary: {e}")
            return False
        
        # Scenario breakdown
        breakdown_file = OUTPUT_DIR_METADATA / "scenario_breakdown.json"
        try:
            breakdown = {}
            for metadata in self.metadata_log:
                scenario = metadata['scenario_code']
                if scenario not in breakdown:
                    breakdown[scenario] = {
                        'name': metadata['scenario_name'],
                        'fault_files': 0,
                        'fault_types': set(),
                        'sensors': set()
                    }
                breakdown[scenario]['fault_files'] += 1
                breakdown[scenario]['fault_types'].add(metadata['fault_type'])
                breakdown[scenario]['sensors'].add(metadata['sensor'])
            
            # Convert sets to lists for JSON serialization
            breakdown_serializable = {
                k: {**v, 'fault_types': list(v['fault_types']), 'sensors': list(v['sensors'])}
                for k, v in breakdown.items()
            }
            
            with open(breakdown_file, 'w') as f:
                json.dump(breakdown_serializable, f, indent=2)
            logger.info(f"Scenario breakdown saved: {breakdown_file}")
        except Exception as e:
            logger.error(f"Failed to save breakdown: {e}")
            return False
        
        logger.info("All metadata saved successfully")
        return True
    
    def generate_statistics(self):
        """Generate dataset statistics."""
        logger.info("Generating dataset statistics...")
        
        stats = {
            'total_files': len(self.metadata_log),
            'total_rows': sum(m['rows'] for m in self.metadata_log),
            'total_fault_hours': sum(m['fault_active_rows'] for m in self.metadata_log),
            'fault_type_count': {},
            'sensor_count': {},
            'scenario_count': {}
        }
        
        for metadata in self.metadata_log:
            fault_type = metadata['fault_type']
            sensor = metadata['sensor']
            scenario = metadata['scenario_code']
            
            stats['fault_type_count'][fault_type] = stats['fault_type_count'].get(fault_type, 0) + 1
            stats['sensor_count'][sensor] = stats['sensor_count'].get(sensor, 0) + 1
            stats['scenario_count'][scenario] = stats['scenario_count'].get(scenario, 0) + 1
        
        return stats


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == '__main__':
    try:
        # Create generator
        generator = Phase4SevereGenerator()
        
        # Generate all fault scenarios
        success = generator.generate_all_scenarios()
        
        if success:
            # Save metadata
            generator.save_metadata()
            
            # Generate statistics
            stats = generator.generate_statistics()
            
            logger.info("=" * 80)
            logger.info("PHASE 4B: GENERATION COMPLETE")
            logger.info("=" * 80)
            logger.info(f"Total fault files: {stats['total_files']}")
            logger.info(f"Fault types: {stats['fault_type_count']}")
            logger.info(f"Sensors: {stats['sensor_count']}")
            logger.info(f"Scenarios: {stats['scenario_count']}")
            logger.info(f"Output directory: {OUTPUT_DIR}")
            logger.info("=" * 80)
        else:
            logger.error("Generation failed")
            
    except KeyboardInterrupt:
        logger.warning("Generation interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise
