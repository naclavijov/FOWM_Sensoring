# FOWM Benchmark — Refactored Package Structure

## 🎯 Overview

This is the refactored FOWM (Fast Offshore Well Model) benchmark package with modular, clean architecture consolidating three phases:

1. **Phase 3**: Process Perturbations (S0-S9)
2. **Phase 4**: Sensor Fault Injection
3. **Reports**: Summary generation

## 📂 Directory Structure

```
src/
├── __init__.py              # Package initialization
├── main.py                  # Main orchestrator (entry point)
├── config.yaml              # Configuration (user-editable)
├── config_defaults.py       # Default values
│
├── core/                    # Core simulators
│   ├── __init__.py
│   ├── FOWM_RO66_Refactored.py              # ✓ Original (unchanged)
│   └── sensor_faults.py                      # ✓ Original (unchanged)
│
├── utils/                   # Utilities & helpers
│   ├── __init__.py
│   ├── data_io.py           # Load/save CSV, JSON
│   ├── plotting_utils.py    # Common plot functions
│   └── parallel.py          # Multiprocessing wrapper
│
├── perturbations/           # Phase 3: Perturbations
│   ├── __init__.py
│   ├── perturbation_engine.py              # Main class ⭐
│   └── perturbation_definitions.py         # Scenario definitions (S0-S9)
│
└── sensors/                 # Phase 4: Sensor Faults
    ├── __init__.py
    ├── sensor_fault_engine.py              # Main class ⭐
    ├── visualization_unified.py            # Consolidated visualization
    └── validators.py                       # Validation utilities
```

## 🚀 Quick Start

### Basic Usage

```python
from perturbations import PerturbationEngine
from sensors import SensorFaultEngine

# Phase 3: Generate perturbations
pe = PerturbationEngine(output_dir=Path('./outputs'))
all_scenarios = pe.generate_all_scenarios(parallel=True)

# Phase 4: Generate sensor faults
se = SensorFaultEngine(perturbations_data_dir=Path('./outputs/perturbations'))
all_faults = se.generate_all_faults(parallel=True)
```

### Full Pipeline (Recommended)

```bash
# In src/ directory
python main.py                          # Full pipeline
python main.py --mode perturbations_only  # Only Phase 3
python main.py --config custom.yaml     # Custom configuration
```

## ⚙️ Configuration

Edit `config.yaml` to customize:

- Execution mode (full, perturbations only, sensor faults only)
- Number of parallel workers
- Which scenarios to generate
- Visualization options
- Output directories

```yaml
execution_mode: 'full'

perturbations:
  run: true
  parallel: true
  scenarios: null  # null = all S0-S9

sensor_faults:
  run: true
  parallel: true
  visualization_style: 'enhanced'
```

## 📊 Main Classes

### `PerturbationEngine` (Phase 3)

Unified engine for perturbations:

```python
from perturbations import PerturbationEngine

engine = PerturbationEngine(output_dir='./outputs')

# Single scenario
df = engine.simulate_scenario('S1_ChokeStepClose')

# All scenarios
all_data = engine.generate_all_scenarios(parallel=True)

# Visualization
engine.visualize('S1_ChokeStepClose', signals=['P_pdg_bar', 'W_lout_kg/s'])

# List scenarios
scenarios = engine.list_scenarios(detailed=True)
```

### `SensorFaultEngine` (Phase 4)

Unified engine for sensor faults:

```python
from sensors import SensorFaultEngine

engine = SensorFaultEngine(
    perturbations_data_dir='./outputs/perturbations',
    output_dir='./outputs'
)

# Generate faults for one scenario
faults = engine.generate_faults_for_scenario('S0_Baseline')

# Generate all faults
all_faults = engine.generate_all_faults(parallel=True)

# Visualization
engine.visualize_scenario('S0_Baseline', 'PDG_Freeze_Severe')

# Report
engine.generate_report()
```

## 🔧 Utilities

### `DataIOManager` (utils.data_io)

Load/save data:

```python
from utils import DataIOManager

io = DataIOManager()

# Load perturbation data
df = io.load_perturbation_data('S1_ChokeStepClose')

# Save fault scenario
io.save_fault_scenario(faulted_df, 'S0_Baseline', 'PDG_Freeze_Severe')

# Load metadata
metadata = io.load_metadata(Path('metadata.json'))
```

### `ParallelExecutor` (utils.parallel)

Parallel task execution:

```python
from utils import ParallelExecutor

executor = ParallelExecutor(num_processes=4)

# Execute list of tasks
results = executor.execute_tasks(my_function, task_list)

# With progress bar
results = executor.execute_tasks(
    func, 
    task_list,
    task_name="My Tasks"
)
```

### `PlottingUtils` (utils.plotting_utils)

Common plotting functions:

```python
from utils import PlottingUtils

plotter = PlottingUtils()

# Plot signal
fig = plotter.plot_perturbation_signal(df, 'P_pdg_bar', scenario_name='S1')

# Compare signals
figs = plotter.plot_multi_signal_comparison(
    {'S0': df0, 'S1': df1}, 
    ['P_pdg_bar', 'W_lout_kg/s']
)

# Correlation heatmap
fig = plotter.plot_correlation_heatmap(df, scenario_name='S0')
```

## 📋 Scenario Definitions (S0-S9)

Access scenario information:

```python
from perturbations import PERTURBATION_SCENARIOS, get_scenario_by_name

# Get specific scenario
scenario = get_scenario_by_name('S1_ChokeStepClose')
print(scenario.description)
print(scenario.manipulable_params)

# List all
for name, scenario in PERTURBATION_SCENARIOS.items():
    print(f"{name}: {scenario.description}")
```

## 📚 Important Notes

### Why Refactored?

✅ **Modularity**: Separate concerns into focused classes
✅ **Clean Code**: No duplicated logic between Phase 3 and Phase 4
✅ **Maintainability**: Easier to update one component
✅ **Testability**: Each component can be tested independently
✅ **Configuration**: Single config.yaml for all settings
✅ **Parallelization**: Built-in parallel execution

### Original Files Preserved

All original scripts remain in the repository as backups:
- `FOWM_RO66_Refactored.py` (in `core/`)
- `sensor_faults.py` (in `core/`)
- `phase3_perturbations.py` (original location)
- `phase4_sensor_fault_injection.py` (original location)
- etc.

These can still be used for reference or direct execution.

## 🔗 Relationships

```
FOWMSimulator (core)
    ↓ (used by)
PerturbationEngine (perturbations/)
    ↓ (generates)
Perturbation CSVs (outputs/perturbations/)
    ↓ (loaded by)
SensorFaultEngine (sensors/)
    ↓ (generates)
Fault Scenario CSVs (outputs/sensor_faults/scenarios/)
```

## 📝 Logging

Configure logging in `config.yaml`:

```yaml
logging:
  level: 'INFO'        # DEBUG, INFO, WARNING, ERROR
  file: 'benchmark.log'  # or null for console only
  verbose: true
```

Or programmatically:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 🎓 Examples

### Example 1: Generate only Phase 3

```bash
python main.py --mode perturbations_only
```

### Example 2: Custom scenarios

Edit `config.yaml`:

```yaml
perturbations:
  scenarios: ['S0_Baseline', 'S1_ChokeStepClose', 'S3_ChokeDrift']
```

Then run:
```bash
python main.py
```

### Example 3: Programmatic control

```python
from perturbations import PerturbationEngine
from pathlib import Path

engine = PerturbationEngine(output_dir=Path('./my_outputs'))

# Generate specific scenarios
for scenario in ['S0_Baseline', 'S1_ChokeStepClose']:
    data = engine.simulate_scenario(scenario)
    print(f"Generated {scenario}: {len(data)} samples")
```

## 🐛 Troubleshooting

**Q: ImportError for modules?**
A: Make sure you're running from the `src/` directory:
```bash
cd FOWM/src
python main.py
```

**Q: YAML parsing error?**
A: Make sure `config.yaml` is valid YAML. Use an online validator.

**Q: Out of memory with parallel?**
A: Reduce `num_processes` in config.yaml

## 📞 Support

For issues or questions:
1. Check the documentation in `docs/FOWM_Framework_Guide.md`
2. Review example notebooks in `../../../Homologação/`
3. Check original scripts in backup locations

---

**Version**: 1.0.0  
**Created**: April 2026  
**Project**: PETROBRAS Confiança em Sensores
