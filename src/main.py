#!/usr/bin/env python3
"""
FOWM Benchmark — Main Execution Script

Orchestrates the complete benchmark pipeline:
1. Phase 3: Process Perturbations (S0-S9)
2. Phase 4: Sensor Fault Injection
3. Report Generation

Usage:
    python main.py                      # Use default config.yaml
    python main.py --mode perturbations_only
    python main.py --config my_config.yaml
    python main.py --help
"""

import sys
import logging
import argparse
from pathlib import Path
from datetime import datetime

import yaml

# Import engines
from perturbations import PerturbationEngine
from sensors import SensorFaultEngine
from config_defaults import get_default_config


# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging(config: dict):
    """Setup logging configuration."""
    log_config = config.get('logging', {})
    
    level = getattr(logging, log_config.get('level', 'INFO'))
    log_format = log_config.get('format', 
                                '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    logging.basicConfig(
        level=level,
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
        ]
    )
    
    # Add file handler if specified
    log_file = log_config.get('file')
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(logging.Formatter(log_format))
        logging.getLogger().addHandler(file_handler)
    
    return logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION LOADING
# ============================================================================

def load_configuration(config_file: Path = None) -> dict:
    """
    Load and merge configuration.
    
    Priority:
    1. User-provided config file
    2. config.yaml in current directory
    3. Default configuration
    
    Args:
        config_file: Optional path to config YAML
        
    Returns:
        Merged configuration dictionary
    """
    # Start with defaults
    config = get_default_config()
    
    # Load config.yaml if it exists
    default_yaml = Path('./config.yaml')
    if default_yaml.exists():
        try:
            with open(default_yaml, 'r') as f:
                yaml_config = yaml.safe_load(f) or {}
            config.update(yaml_config)
            print(f"✓ Loaded config: {default_yaml}")
        except Exception as e:
            print(f"✗ Error loading {default_yaml}: {e}")
    
    # Load user-provided config file if specified
    if config_file:
        if not config_file.exists():
            raise FileNotFoundError(f"Config file not found: {config_file}")
        
        try:
            with open(config_file, 'r') as f:
                user_config = yaml.safe_load(f) or {}
            config.update(user_config)
            print(f"✓ Loaded config: {config_file}")
        except Exception as e:
            print(f"✗ Error loading {config_file}: {e}")
            raise
    
    return config


# ============================================================================
# MAIN PIPELINE
# ============================================================================

def run_perturbations_phase(config: dict, logger) -> bool:
    """
    Execute Phase 3: Process Perturbations.
    
    Args:
        config: Configuration dictionary
        logger: Logger instance
        
    Returns:
        Success flag
    """
    logger.info("\n" + "="*70)
    logger.info("PHASE 3: PROCESS PERTURBATIONS (S0-S9)")
    logger.info("="*70)
    
    try:
        base_output = Path(config['output_directories']['base'])
        
        perturb_config = config.get('perturbations', {})
        
        # Initialize engine
        engine = PerturbationEngine(
            output_dir=base_output,
            num_processes=perturb_config.get('num_processes'),
            verbose=config.get('logging', {}).get('verbose', True)
        )
        
        # Generate scenarios
        scenarios = perturb_config.get('scenarios') or engine.list_scenarios()
        skip_existing = perturb_config.get('skip_existing', False)
        
        logger.info(f"Generating {len(scenarios)} scenarios...")
        
        all_data = engine.generate_all_scenarios(
            parallel=perturb_config.get('parallel', True),
            save_data=True,
            skip_existing=skip_existing
        )
        
        logger.info(f"✓ Generated {len(all_data)} scenarios")
        
        # Visualization
        if perturb_config.get('visualize', True):
            logger.info("Generating visualizations...")
            engine.visualize_all()
            logger.info("✓ Visualizations complete")
        
        # Metadata
        engine.export_metadata()
        
        logger.info("✓ Phase 3 complete")
        return True
        
    except Exception as e:
        logger.error(f"✗ Phase 3 failed: {e}", exc_info=True)
        return False


def run_sensor_faults_phase(config: dict, logger) -> bool:
    """
    Execute Phase 4: Sensor Fault Injection.
    
    Args:
        config: Configuration dictionary
        logger: Logger instance
        
    Returns:
        Success flag
    """
    logger.info("\n" + "="*70)
    logger.info("PHASE 4: SENSOR FAULT INJECTION")
    logger.info("="*70)
    
    try:
        base_output = Path(config['output_directories']['base'])
        perturb_dir = Path(config['output_directories']['perturbations'])
        
        fault_config = config.get('sensor_faults', {})
        
        # Initialize engine
        engine = SensorFaultEngine(
            perturbations_data_dir=perturb_dir,
            output_dir=base_output,
            num_processes=fault_config.get('num_processes'),
            verbose=config.get('logging', {}).get('verbose', True)
        )
        
        # Generate faults
        scenarios = fault_config.get('scenarios')
        
        logger.info("Generating sensor fault scenarios...")
        
        all_faults = engine.generate_all_faults(
            scenario_names=scenarios,
            parallel=fault_config.get('parallel', True),
            save_data=True
        )
        
        total_faults = sum(len(faults) for faults in all_faults.values())
        logger.info(f"✓ Generated {total_faults} fault scenarios")
        
        # Visualization
        if fault_config.get('visualize', True):
            logger.info("Generating visualizations...")
            engine.visualize_all(
                max_faults_per_scenario=fault_config.get('max_visualizations')
            )
            logger.info("✓ Visualizations complete")
        
        # Report
        if fault_config.get('generate_report', True):
            engine.generate_report()
        
        # Metadata
        engine.export_metadata()
        
        logger.info("✓ Phase 4 complete")
        return True
        
    except Exception as e:
        logger.error(f"✗ Phase 4 failed: {e}", exc_info=True)
        return False


def main():
    """Main execution function."""
    
    # Parse arguments
    parser = argparse.ArgumentParser(
        description='FOWM Benchmark: Perturbations and Sensor Faults',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                           # Full pipeline
  python main.py --mode perturbations_only # Only Phase 3
  python main.py --mode sensor_faults_only # Only Phase 4
  python main.py --config my_config.yaml   # Custom config
        """
    )
    
    parser.add_argument('--config', type=Path,
                       help='Configuration YAML file')
    parser.add_argument('--mode', choices=['perturbations_only', 'sensor_faults_only', 'full'],
                       help='Execution mode (overrides config)')
    parser.add_argument('--verbose', action='store_true',
                       help='Enable verbose output')
    
    args = parser.parse_args()
    
    # Load configuration
    try:
        config = load_configuration(args.config)
    except Exception as e:
        print(f"✗ Configuration loading failed: {e}")
        return 1
    
    # Override mode if specified
    if args.mode:
        config['execution_mode'] = args.mode
    
    # Setup logging
    logger = setup_logging(config)
    
    logger.info("\n" + "="*70)
    logger.info("FOWM BENCHMARK - Main Execution")
    logger.info("="*70)
    logger.info(f"Start time: {datetime.now().isoformat()}")
    logger.info(f"Execution mode: {config.get('execution_mode', 'full')}")
    
    # Determine phases to run
    execution_mode = config.get('execution_mode', 'full')
    
    phases_to_run = []
    if execution_mode == 'perturbations_only':
        phases_to_run = ['perturbations']
    elif execution_mode == 'sensor_faults_only':
        phases_to_run = ['sensor_faults']
    else:  # full
        phases_to_run = ['perturbations', 'sensor_faults']
    
    # Execute phases
    success_count = 0
    failed_count = 0
    
    if 'perturbations' in phases_to_run and config.get('perturbations', {}).get('run', True):
        if run_perturbations_phase(config, logger):
            success_count += 1
        else:
            failed_count += 1
    
    if 'sensor_faults' in phases_to_run and config.get('sensor_faults', {}).get('run', True):
        if run_sensor_faults_phase(config, logger):
            success_count += 1
        else:
            failed_count += 1
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("EXECUTION SUMMARY")
    logger.info("="*70)
    logger.info(f"Successful phases: {success_count}")
    logger.info(f"Failed phases: {failed_count}")
    logger.info(f"End time: {datetime.now().isoformat()}")
    
    if failed_count == 0:
        logger.info("\n✓ BENCHMARK COMPLETED SUCCESSFULLY")
        return 0
    else:
        logger.error(f"\n✗ {failed_count} phase(s) failed")
        return 1


if __name__ == '__main__':
    sys.exit(main())
