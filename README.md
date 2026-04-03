# FOWM Sensoring

**Confiança em Sensores: FOWM Fault and Monitoring Framework**

A comprehensive benchmark and framework for sensor fault detection and confidence index (IC) development in offshore oil/gas production systems using phenomenological well models.

## Overview

This repository contains:
- **Phase 3: Process Perturbations** — 10 realistic perturbation scenarios for well dynamics testing
- **Phase 4: Sensor Fault Injection** — 450+ synthetic sensor fault datasets for IC training and validation
- **Refactored Architecture** — Modular, class-based framework (PerturbationEngine, SensorFaultEngine)

## Structure

```
FOWM_Sensoring/
├── src/                          # Main source code
│   ├── core/                     # Original simulators
│   ├── utils/                    # Reusable utilities
│   ├── perturbations/            # Phase 3: PerturbationEngine
│   ├── sensors/                  # Phase 4: SensorFaultEngine
│   ├── main.py                   # CLI orchestrator
│   ├── config.yaml               # User configuration
│   └── README.md                 # Usage guide
│
├── docs/                         # Documentation
│   ├── FOWM_Framework_Guide.md   # Complete framework documentation
│   ├── FOWM_Model_Documentation.md
│   ├── PHASE3_RESULTS.md
│   └── PHASE4_PROPOSAL.md
│
├── test/                         # Test suite
│   └── test_tutorial.py          # Tutorial validation
│
└── outputs/                      # Generated data (not in git)
    ├── perturbations/            # Phase 3: Clean scenarios
    └── sensor_faults/            # Phase 4: Faulted scenarios
```

## Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/PETROBRAS/FOWM_Sensoring.git
cd FOWM_Sensoring

# Setup virtual environment
python -m venv .sensores_env
source .sensores_env/bin/activate  # Linux/Mac
# or
.sensores_env\Scripts\Activate.ps1  # Windows

# Install dependencies (if requirements.txt exists)
pip install -r requirements.txt
```

### Generate Data

```bash
cd src

# Full pipeline (Phase 3 + Phase 4)
python main.py --mode full

# Phase 3 only
python main.py --mode perturbations_only

# Phase 4 only
python main.py --mode sensor_faults_only
```

### Run Tests

```bash
cd test
python test_tutorial.py
```

## Documentation

- [Framework Guide](docs/FOWM_Framework_Guide.md) — Complete usage and architecture documentation
- [Phase 3 Results](docs/PHASE3_RESULTS.md) — Perturbation scenario details
- [Phase 4 Proposal](docs/PHASE4_PROPOSAL.md) — Sensor fault injection specifications
- [Source README](src/README.md) — Code-level documentation

## Features

✅ **Phase 3: Process Perturbations**
- 10 perturbation scenarios (S0-S9)
- 173,600 sample points per scenario (290 hours simulation)
- Manipulable and well-parameter variations

✅ **Phase 4: Sensor Faults**
- 5 sensor types with 7 fault types each
- ~450 fault combinations across 10 scenarios
- Complete metadata and validation

✅ **Modular Architecture**
- `PerturbationEngine` — Phase 3 orchestration
- `SensorFaultEngine` — Phase 4 orchestration
- Reusable utilities (DataIOManager, PlottingUtils, ParallelExecutor)

## Key Sections (Documentation)

### Tutorial 4.6: Quick Start (Sensor Faults)
How to inject sensor faults and analyze fault signatures using the refactored architecture.

### Section 5: Dataset Organization
Complete guide to directory structure, file formats, data relationships, and storage recommendations.

## System Requirements

- Python 3.8+
- numpy, pandas, scipy, matplotlib
- Virtual environment: `.sensores_env`

## Authors & Maintainers

PETROBRAS Confiança em Sensores Project

## License

[Specify your license here]

---

**Last Updated:** April 2, 2026  
**Version:** 1.0 (Refactored)
