# FOWM Benchmark Framework Guide
## Complete Guide to Simulador, Perturbations & Sensor Faults

**Date:** March 31, 2026  
**Last Updated:** March 31, 2026  
**Status:** Framework Documentation v1.0

---

## Table of Contents

- [FOWM Benchmark Framework Guide](#fowm-benchmark-framework-guide)
  - [Complete Guide to Simulador, Perturbations \& Sensor Faults](#complete-guide-to-simulador-perturbations--sensor-faults)
  - [Table of Contents](#table-of-contents)
  - [1. Framework Overview](#1-framework-overview)
    - [1.1 Purpose](#11-purpose)
    - [1.2 Why This Framework?](#12-why-this-framework)
    - [1.3 The Three Layers](#13-the-three-layers)
  - [2. The Simulator: FOWM\_RO66\_Refactored.py](#2-the-simulator-fowm_ro66_refactoredpy)
    - [2.1 Core Architecture](#21-core-architecture)
      - [Model States (6 states = 6 differential equations)](#model-states-6-states--6-differential-equations)
      - [System Inputs (Boundary Conditions)](#system-inputs-boundary-conditions)
      - [System Outputs (Available Measurements)](#system-outputs-available-measurements)
    - [2.2 FOWMSimulator Class Reference](#22-fowmsimulator-class-reference)
      - [Initialization](#initialization)
      - [Main Methods](#main-methods)
      - [Complete Example](#complete-example)
    - [2.3 Quick Start Tutorial](#23-quick-start-tutorial)
  - [3. Process Perturbations (Phase 3)](#3-process-perturbations-phase-3)
    - [3.1 Perturbation Categories](#31-perturbation-categories)
      - [A. Manipulable Perturbations (6 scenarios)](#a-manipulable-perturbations-6-scenarios)
      - [B. Well Parameter Variations (4 scenarios)](#b-well-parameter-variations-4-scenarios)
    - [3.2 Scenario Overview](#32-scenario-overview)
    - [3.3 Key Findings \& IC Implications](#33-key-findings--ic-implications)
      - [1. Fault Detectability by Type](#1-fault-detectability-by-type)
      - [2. Physical Insights](#2-physical-insights)
    - [3.4 Output Files Generated](#34-output-files-generated)
      - [Data Files (CSV format)](#data-files-csv-format)
      - [Data Format](#data-format)
      - [Metadata File (metadata.json)](#metadata-file-metadatajson)
    - [3.5 Quick Start Tutorial: Perturbations](#35-quick-start-tutorial-perturbations)
      - [Example: Choke Closure (S1)](#example-choke-closure-s1)
  - [4. Sensor Fault Injection (Phase 4)](#4-sensor-fault-injection-phase-4)
    - [4.1. The Discrimination Challenge](#41-the-discrimination-challenge)
      - [Physical Correlation Rules (Expected Responses to Manipulations)](#physical-correlation-rules-expected-responses-to-manipulations)
      - [Discrimination Cases](#discrimination-cases)
    - [4.2 Fault Framework Architecture](#42-fault-framework-architecture)
      - [Coverage Matrix](#coverage-matrix)
    - [4.3 Fault Types \& Sensors](#43-fault-types--sensors)
      - [Matrix: Which Faults Apply to Which Sensors](#matrix-which-faults-apply-to-which-sensors)
      - [B. Soft Faults (Degraded Accuracy / Progressive)](#b-soft-faults-degraded-accuracy--progressive)
      - [C. Dynamic Faults (Mode-Dependent / Rate-Limited Response)](#c-dynamic-faults-mode-dependent--rate-limited-response)
      - [Fault Type Injection Mathematics](#fault-type-injection-mathematics)
      - [Severity Framework](#severity-framework)
      - [Data Generation Process Flowchart](#data-generation-process-flowchart)
      - [Data Structure Example](#data-structure-example)
    - [4.4 Data Format: Phase 4 CSV Structure](#44-data-format-phase-4-csv-structure)
    - [4.5 EXPECTED OUTPUT \& DATA VOLUME](#45-expected-output--data-volume)
      - [Generation Matrix](#generation-matrix)
      - [Expected Directory Structure](#expected-directory-structure)
    - [4.6 Quick Start Tutorial: Sensor Faults](#46-quick-start-tutorial-sensor-faults)
      - [Prerequisites](#prerequisites)
      - [Example: Quick PDG Freeze Fault Injection](#example-quick-pdg-freeze-fault-injection)
    - [4.7 Benchmark Usage: Feature Engineering \& Visualization](#47-benchmark-usage-feature-engineering--visualization)
      - [4.7.1 Loading and Exploring Data](#471-loading-and-exploring-data)
      - [4.7.2 Access metadata](#472-access-metadata)
      - [4.7.3 Train/Test Split Strategies](#473-traintest-split-strategies)
        - [**Strategy 1: Scenario-Based Split** (Recommended)](#strategy-1-scenario-based-split-recommended)
        - [**Strategy 2: Random Split by Fault Type**](#strategy-2-random-split-by-fault-type)
        - [**Strategy 3: Sensor-Based Split**](#strategy-3-sensor-based-split)
      - [4.7.4 Feature Engineering Examples](#474-feature-engineering-examples)
        - [Extract Features for IC Training](#extract-features-for-ic-training)
        - [Correlation Monitoring](#correlation-monitoring)
        - [Multivariate Distance Metrics](#multivariate-distance-metrics)
      - [4.7.5 Visualization \& Guide](#475-visualization--guide)
        - [Pre-Generated Visualizations](#pre-generated-visualizations)
          - [**Before/After Comparisons** (15 files)](#beforeafter-comparisons-15-files)
          - [**Fault Signature Library** (7 files)](#fault-signature-library-7-files)
          - [**Scenario Comparison** (1 file)](#scenario-comparison-1-file)
          - [**Correlation Heatmaps** (1 file)](#correlation-heatmaps-1-file)
        - [Create Custom Visualizations](#create-custom-visualizations)
  - [5. Dataset Organization](#5-dataset-organization)
    - [5.1 Directory Structure Rationale](#51-directory-structure-rationale)
      - [`core/` — Original Simulators (Preserved)](#core--original-simulators-preserved)
      - [`utils/` — Reusable Components (Shared)](#utils--reusable-components-shared)
      - [`perturbations/` — Phase 3 Implementation](#perturbations--phase-3-implementation)
      - [`sensors/` — Phase 4 Implementation](#sensors--phase-4-implementation)
      - [`outputs/` — Results Directory](#outputs--results-directory)
    - [5.2 Data File Organization](#52-data-file-organization)
      - [Phase 3 Outputs (Clean Data): `outputs/perturbations/`](#phase-3-outputs-clean-data-outputsperturbations)
      - [Phase 4 Outputs (Faulted Data): `outputs/sensor_faults/scenarios_with_sensor_faults/`](#phase-4-outputs-faulted-data-outputssensor_faultsscenarios_with_sensor_faults)
    - [5.3 Metadata \& Configuration](#53-metadata--configuration)
      - [`outputs/sensor_faults/fault_metadata/`](#outputssensor_faultsfault_metadata)
    - [5.4 Running the Framework](#54-running-the-framework)
      - [Quick Start: Use CLI](#quick-start-use-cli)
      - [Programmatic Usage](#programmatic-usage)
    - [5.5 Configuration Management](#55-configuration-management)
    - [5.6 File Relationships](#56-file-relationships)
    - [5.7 Version Control \& Reproducibility](#57-version-control--reproducibility)
    - [5.8 Storage Recommendations](#58-storage-recommendations)
  - [Final Notes](#final-notes)

---

## 1. Framework Overview

### 1.1 Purpose

The FOWM Benchmark Framework is a comprehensive system for generating **physics-based synthetic datasets** of offshore oil and gas production systems. It enables testing and validation of **Confidence Index (IC)** techniques that must discriminate between:

- ✓ **Process faults** (operational anomalies)
- ✓ **Sensor faults** (instrumentation failures)
- ✓ **Normal operation** (reference baseline)

### 1.2 Why This Framework?

Real-world sensor monitoring faces a fundamental challenge:

> **When a measurement changes, is it because the process changed or because the sensor failed?**

Traditional approaches:
- ❌ Field data: Unknown ground truth, confounded causes
- ❌ Simulation alone: Perfect sensors, unrealistic
- ❌ Laboratory tests: Limited scope, cannot capture field complexity

**This framework provides:**
- ✓ **Ground truth**: Exact fault injection parameters known
- ✓ **Multivariate physics**: Coupled dynamics from FOWM model
- ✓ **Realistic complexity**: Process perturbations + sensor faults
- ✓ **Scalable dataset**: 10 scenarios × ~46 variants each = 450+ files

### 1.3 The Three Layers

```
┌───────────────────────────────────────────────────────┐
│ LAYER 1: SIMULATION (FOWM_RO66_Refactored.py)        │
│ - Physics-based dynamic model                        │
│ - Six mass balance states                            │
│ - Real-time pressure/flow outputs                    │
└───────────────────────────────────────────────────────┘
                          ↓
┌───────────────────────────────────────────────────────┐
│ LAYER 2: PERTURBATIONS                               │
│ - Operational parameter changes                      │
│ - 10 process scenarios (baseline + 9 variations)     │
│ - Time-varying dynamics captured                     │
└───────────────────────────────────────────────────────┘
                          ↓
┌───────────────────────────────────────────────────────┐
│ LAYER 3: SENSOR FAULTS                              │
│ - 7 fault types across 5 sensors                    │
│ - 3 severity levels (mild, moderate, severe)        │
│ - 450+ ground-truth files with metadata             │
└───────────────────────────────────────────────────────┘
```

---

## 2. The Simulator: FOWM_RO66_Refactored.py

### 2.1 Core Architecture

The **FOWMSimulator** is a Python class implementing the Fast Offshore Well Model — a six-state differential equation system modeling deep-water gas-lifted wells.

#### Model States (6 states = 6 differential equations)

| # | Symbol | Description | Value Range |
|---|--------|-------------|-------------|
| 1 | $m_{gb}$ | Bubble gas mass at riser base | 100–500 kg |
| 2 | $m_{gr}$ | Gas mass in riser/flowline | 500–5000 kg |
| 3 | $m_{lr}$ | Liquid mass in riser/flowline | 10000–30000 kg |
| 4 | $m_{ga}$ | Gas mass in annulus | 50–300 kg |
| 5 | $m_{gt}$ | Gas mass in tubing | 200–1500 kg |
| 6 | $m_{lt}$ | Liquid mass in tubing | 15000–40000 kg |

#### System Inputs (Boundary Conditions)

| Input | Symbol | Typical Range | Meaning |
|-------|--------|---------------|---------|
| Reservoir pressure | $P_r$ | 15–30 MPa | Energy source |
| Gas-lift rate | $W_{gl}$ | 50–200 k kg/d | Production control |
| Choke opening | $z$ | 0–100% | Backpressure control |
| Separator pressure | $P_s$ | 1.0–2.0 bar | Load pressure |

#### System Outputs (Available Measurements)

| Output | Symbol | Unit | Comment |
|--------|--------|------|---------|
| Downhole pressure (PDG) | $P_{pdg}$ | bar | Key monitoring point |
| Riser base pressure | $P_{rb}$ | bar | Pressure profile |
| Tubing pressure | $P_t$ | bar | Annular pressure |
| Wellhead pressure | $P_{rt}$ | bar | Surface measurement |
| Liquid production | $W_{lout}$ | kg/s | Flow rate |
| Gas production | $W_{gout}$ | kg/s | Flow rate |

### 2.2 FOWMSimulator Class Reference

#### Initialization

```python
from FOWM_RO66_Refactored import FOWMSimulator

# Create simulator instance
simulator = FOWMSimulator(well_name="RO-66")
```

**Default Well Parameters (RO-66 from field data):**
- Well depth: 4497 m
- Reservoir pressure: 22.5 MPa
- Separator pressure: 1.0 bar
- Tubing & annulus geometry: Pre-calibrated

#### Main Methods

**1. `set_control_inputs(z=None, W_gc_rate=None)`**

Set constant control parameters:

```python
# Example: Set choke at 43%, gas-lift at 132,130 kg/d
simulator.set_control_inputs(z=0.43, W_gc_rate=132130)
```

**2. `run_simulation(duration, steps, transient_skip=200, z=None)`**

Execute the simulation:

```python
# Run 30,000 seconds (≈8.3 hours) with 10,000 time steps
time_array, states, outputs = simulator.run_simulation(
    duration=30000,           # seconds
    steps=10000,              # number of time steps
    transient_skip=200,       # skip first 200 steps (transient)
    z=0.5                     # choke function (constant or callable)
)
```

**Parameters:**
- `duration`: Total simulation time (seconds)
- `steps`: Number of ODE integration steps
- `transient_skip`: Number of steps to skip before saving (for steady-state approach)
- `z`: Choke opening (can be float or function z(t))

**Returns:**
- `time_array`: Simulation time points (seconds)
- `states`: State matrix [n_points × 6] with mass values
- `outputs`: Dictionary with computed measurements:
  - `outputs['P_pdg']`: Downhole pressure (bar)
  - `outputs['P_rb']`: Riser base pressure (bar)
  - `outputs['P_rt']`: Riser top pressure (bar)
  - `outputs['W_lout']`: Liquid production (kg/s)
  - `outputs['W_gout']`: Gas production (kg/s)
  - `outputs['t_hours']`: Time in hours

#### Complete Example

```python
from FOWM_RO66_Refactored import FOWMSimulator
import numpy as np

# Create simulator
sim = FOWMSimulator(well_name="RO-66")

# Set steady-state inputs (constant choke, constant gas-lift)
sim.set_control_inputs(z=0.50, W_gc_rate=150000)

# Run simulation for 24 hours = 86,400 seconds
time, states, outputs = sim.run_simulation(
    duration=86400,
    steps=50000
)

# Access outputs
print(f"Average PDG: {np.mean(outputs['P_pdg']):.2f} bar")
print(f"PDG Amplitude: {np.max(outputs['P_pdg']) - np.min(outputs['P_pdg']):.2f} bar")
print(f"Average Production: {np.mean(outputs['W_lout']):.2f} kg/s")
```

---

### 2.3 Quick Start Tutorial
The `sample1_reproduction.py` scripts allows to run an complete example, which demonstrates:
- ✓ Time-varying choke control (27-sample pattern)
- ✓ 290-hour production simulation
- ✓ Output saving to CSV
- ✓ Basic visualization

**Quick invocation:**
```bash
cd Benchmarks/FOWM/
python sample1_reproduction.py
```

**Output:** CSV file with columns:
```
t_array, states, outputs
```

A visualization figure showing the dynamic behavior and model responses against changes in the manipulated variable.

![Image Alt Text](sample1_detailed_choke_analysis.png)
<p align="center"><i><small>Figure 1: Dynamic responses obtained with FOWM model</small></i></p>

## 3. Process Perturbations (Phase 3)
Here were implemented systematic generation of perturbation scenarios for testing and validating Confidence Index (IC) fault detection capabilities. The implementation covers both **manipulable operational parameters** and **well-related parameter variations**, simulating realistic process faults and equipment degradation.

**Key Achievement:** Successfully generated 10 distinct perturbation scenarios with 49,800 simulation points each (290 hours operating time), creating a comprehensive dataset for IC training and validation.

### 3.1 Perturbation Categories

During Phase 3, **10 distinct process scenarios** were generated by applying systematic perturbations to operational and design parameters:

#### A. Manipulable Perturbations (6 scenarios)
These represent **operator-controlled changes** or common process faults:

| Scenario | Type | Effect | Duration | Status |
|----------|------|--------|----------|--------|
| **S0** | Baseline | Reference (no perturbation) | 290 h | ✓ |
| **S1** | Choke close | Abrupt 15% choke closure | 48 h (72–100 h) | ⚠️ Critical |
| **S2** | Choke open | Abrupt 15% choke opening | 48 h (96–144 h) | ✓ |
| **S3** | Choke drift | Continuous drift downward | Continuous | ⚠️ Divergence |
| **S4** | GL decrease | Gas-lift reduction by 15% | 60 h (120–180 h) | ✓ |
| **S5** | Sep pressure↑ | Separator pressure +50 kPa | 48 h (144–192 h) | ✓ |

#### B. Well Parameter Variations (4 scenarios)
These represent **reservoir/equipment changes** (aging, sand production):

| Scenario | Type | Effect | Duration | Status |
|----------|------|--------|----------|--------|
| **S6** | Reservoir drift | P_reservoir decline (-100 Pa/s) | Continuous | ⚠️ Decline |
| **S7** | BSW increase | Water fraction 13% → 25% | Continuous | ✓ |
| **S8** | Gas fraction↑ | Reservoir gas 1.88% → 2.5% | Continuous | ✓ |
| **S9** | Combined | Multiple faults simultaneously | Multi-window | ⚠️ Critical |

### 3.2 Scenario Overview

Each scenario produces **clean output** (no sensor faults) with:
- 49,800 data points
- Time span: 290 hours (≈ 12 days)
- Sampling rate: 1 Hz (effectively 1-minute for output)
- 6 output variables (pressures + flows)

**Key Results Summary (10/10 Complete):**

| Scenario | Type | P_pdg Mean (bar) | Std Dev | Amplitude (bar) | W_lout (kg/s) | Interpretation |
|----------|------|------------------|---------|-----------------|---------------|------------|
| **S0** | Baseline | 193.7 | 3.9 | 29.6 | 31.93 | Healthy reference operation |
| **S1** | Choke-close | 365.4 | 457.2 | 2111.2 | 26.59 | Severe instability: extreme pressure spikes, violent oscillations |
| **S2** | Choke-open | 195.0 | 6.7 | 39.0 | 29.49 | Controlled response: stable pressure, improved smoothness |
| **S3** | Choke-drift | 4669.4 | 3455.7 | 10716.5 | 3.71 | System divergence: catastrophic instability, model failure |
| **S4** | GL-down | 195.4 | 5.6 | 29.8 | 28.83 | Modest adjustment: stable operation, slight production decline |
| **S5** | Sep-pressure↑ | 193.8 | 3.9 | 29.6 | 31.98 | Neutral effect: minimal impact, no coupling change |
| **S6** | Reservoir-drift | 45.4 | 37.0 | 167.1 | 2.16 | Severe depletion: sustained low pressure, 93% production loss |
| **S7** | BSW-increase | 193.7 | 4.0 | 29.9 | 32.05 | Robust behavior: fluid change compensated, maintained performance |
| **S8** | Gas-fraction↑ | 192.6 | 3.3 | 15.4 | 33.76 | Beneficial: reduced oscillations by 48%, improved separation |
| **S9** | Combined | 60.0 | 48.7 | 169.0 | 4.57 | Critical multi-fault: cumulative effects overwhelm capacity |

### 3.3 Key Findings & IC Implications

Analysis of the 10 Phase 3 scenarios reveals critical insights for designing effective Confidence Index models and understanding fault signatures.

#### 1. Fault Detectability by Type

**Easily Detectable (High IC Sensitivity):**
- ✓ **S1_ChokeStepClose**: Extreme pressure spikes (std dev 457 bar) with violent flow reversals
- ✓ **S3_ChokeDrift**: Runaway divergence and system instability with mass explosion
- ✓ **S6_ReservoirDrift**: Sustained pressure decline (45.4 bar) with 93% production loss
- ✓ **S9_Combined**: Multiple simultaneous indicators with catastrophic effects

**Moderately Detectable (Medium IC Sensitivity):**
- ✓ **S4_GLTuneDown**: Subtle production changes (-1.1 kg/s) but stable structure
- ✓ **S5_SepPressureUp**: Minimal quantifiable effects but distinct signatures when multivariate analysis applied

**Difficult to Distinguish (IC Challenge - "Looks Normal"):**
- ~ **S7_BSWIncrease**: Very stable operation despite parameter change (P_pdg = 193.7 bar, minimal variance)
- ~ **S8_AlphaGrChange**: Actually improves operation (lower amplitude 15.4 bar, 48% oscillation reduction)
- ~ **S2_ChokeStepOpen**: Resembles normal operation with moderate production increase

**IC Development Implication:** These three scenarios (S2, S7, S8) form the discrimination challenge—they require multivariate or temporal IC approaches to differentiate from baseline S0.

#### 2. Physical Insights

**Key Findings:**

1. **Choke dynamics dominate:** Choke changes (S1, S2, S3) produce the most dramatic system responses compared to reservoir changes (S6, S7, S8). Choke-related faults have ~10× greater amplitude than geological variations.

2. **Gradual faults worse than sudden:** S3_ChokeDrift (continuous closure) diverges catastrophically despite smaller step changes. Positive feedback loops accumulate over time. **This has major implications for IC tuning—gradual faults can evade threshold-based detection.**

3. **Valve stiction is critical:** The continuous drift mechanism in S3 leads to numerical divergence, suggesting that valve hysteresis or stiction phenomena require special IC attention.

4. **Reservoir depletion inevitable:** S6 shows consistent depressurization pattern (-100 Pa/s applied rate results in final P_pdg = 45.4 bar from 193.7 bar baseline). This represents an unavoidable aging failure mode that IC must track.

5. **Multi-fault effects are non-additive:** S9_Combined (S6 + S4) does NOT equal simple superposition. Final state (60.0 bar, 4.57 kg/s) differs from expected arithmetic sum, indicating coupled nonlinear effects.

---

### 3.4 Output Files Generated

Phase 3 generates a complete dataset organized in the `outputs_phase3/` directory:

#### Data Files (CSV format)

```
outputs_phase3/
├── S0_Baseline.csv                    # Reference case (49,800 points)
├── S1_ChokeStepClose.csv              # Abrupt choke closure
├── S2_ChokeStepOpen.csv               # Abrupt choke opening
├── S3_ChokeDrift.csv                  # Continuous choke drift (divergence)
├── S4_GLTuneDown.csv                  # Gas-lift reduction
├── S5_SepPressureUp.csv               # Separator pressure increase
├── S6_ReservoirDrift.csv              # Reservoir depletion
├── S7_BSWIncrease.csv                 # Water cut increase
├── S8_AlphaGrChange.csv               # Gas fraction increase
├── S9_Combined.csv                    # Multiple simultaneous faults
├── summary_statistics.csv             # Aggregated statistics (10 scenarios)
└── metadata.json                      # Simulation parameters, timestamps, fault windows
```

#### Data Format

Each CSV file contains **49,800 rows** (1 Hz sampling over 290 hours ≈ 12 days) with columns:

| Column | Units | Meaning |
|--------|-------|----------|
| `time_s` | seconds | Absolute simulation time (0 to 1,044,000 s) |
| `time_h` | hours | Time in hours (0 to 290 h) |
| `P_pdg_bar` | bar | Downhole flowing pressure (primary signal) |
| `P_rb_bar` | bar | Riser base pressure |
| `P_rt_bar` | bar | Riser top pressure |
| `W_lout_kg/s` | kg/s | Liquid production rate |
| `W_gout_kg/s` | kg/s | Gas production rate |
| `W_r_kg/s` | kg/s | Reservoir inflow |

#### Metadata File (metadata.json)

Simulation parameters and scenario definitions:

```json
{
  "simulation_info": {
    "model": "FOWM_RO66",
    "duration_hours": 290,
    "sampling_frequency_hz": 1,
    "total_points": 49800
  },
  "scenario_windows": {
    "S1": {"type": "ChokeClose", "onset_h": 72, "duration_h": 48},
    "S2": {"type": "ChokeOpen", "onset_h": 96, "duration_h": 48},
    "S3": {"type": "ChokeDrift", "onset_h": 48, "duration_h": "continuous"},
    "S4": {"type": "GLTuneDown", "onset_h": 120, "duration_h": 60},
    "S5": {"type": "SepPressureUp", "onset_h": 144, "duration_h": 48},
    "S6": {"type": "ReservoirDrift", "onset_h": 0, "duration_h": "continuous"},
    "S7": {"type": "BSWIncrease", "onset_h": 0, "duration_h": "continuous"},
    "S8": {"type": "GasFractionIncrease", "onset_h": 0, "duration_h": "continuous"},
    "S9": {"type": "Combined", "components": ["S6", "S4"], "onset_h": 0}
  },
  "statistic_summary": {
    "S0": {"P_pdg_mean": 193.7, "P_pdg_std": 3.9, "W_lout_mean": 31.93},
    "...": "..."
  }
}
```
---

### 3.5 Quick Start Tutorial: Perturbations

**Goal:** Understand how a single perturbation affects system response.

#### Example: Choke Closure (S1)

```python
from FOWM_RO66_Refactored import FOWMSimulator
import numpy as np
import pandas as pd

print("Scenario S1: Choke Sudden Closure")
print("=" * 70)

# Create simulator
sim = FOWMSimulator(well_name="RO-66")
sim.set_control_inputs(W_gc_rate=150000)

# Define choke pattern: Normal operation → Closure → Back to normal
def choke_pattern_S1(t):
    """50% baseline, reduce to 35% at t=72h, return to normal at t=100h"""
    t_hours = t / 3600
    
    if t_hours < 72:
        return 0.50       # Normal operation
    elif t_hours < 100:
        return 0.35       # Closed (15% reduction)
    else:
        return 0.50       # Return to normal

# Run simulation for 290 hours
print(f"\nRunning 290-hour simulation with choke perturbation...")
time, states, outputs = sim.run_simulation(
    duration=290 * 3600,  # 290 hours in seconds
    steps=50000,
    z=choke_pattern_S1
)

# Convert to DataFrame for analysis
df = pd.DataFrame({
    'time_h': outputs['t_hours'],
    'P_pdg_bar': outputs['P_pdg'],
    'P_rb_bar': outputs['P_rb'],
    'P_rt_bar': outputs['P_rt'],
    'W_lout_kg/s': outputs['W_lout'],
    'W_gout_kg/s': outputs['W_gout']
})

# Analyze perturbation window (72–100 hours)
perturbation_window = df[(df['time_h'] >= 72) & (df['time_h'] <= 100)]
normal_baseline = df[df['time_h'] < 72]

print(f"\n--- Normal Baseline (before perturbation) ---")
print(f"  P_pdg: {normal_baseline['P_pdg_bar'].mean():.2f} ± {normal_baseline['P_pdg_bar'].std():.2f} bar")
print(f"  W_lout: {normal_baseline['W_lout_kg/s'].mean():.2f} ± {normal_baseline['W_lout_kg/s'].std():.2f} kg/s")

print(f"\n--- During Choke Closure (72–100h) ---")
print(f"  P_pdg: {perturbation_window['P_pdg_bar'].mean():.2f} ± {perturbation_window['P_pdg_bar'].std():.2f} bar")
print(f"  P_pdg Max: {perturbation_window['P_pdg_bar'].max():.2f} bar")
print(f"  W_lout: {perturbation_window['W_lout_kg/s'].mean():.2f} ± {perturbation_window['W_lout_kg/s'].std():.2f} kg/s")

print(f"\n--- Signature of Choke Closure ---")
print(f"  ΔP_pdg: {perturbation_window['P_pdg_bar'].mean() - normal_baseline['P_pdg_bar'].mean():+.2f} bar")
print(f"  ΔW_lout: {perturbation_window['W_lout_kg/s'].mean() - normal_baseline['W_lout_kg/s'].mean():+.2f} kg/s")

# Save to CSV
df.to_csv('S1_ChokeClose_Example.csv', index=False)
print(f"\n✓ Saved to: S1_ChokeClose_Example.csv")
```

**Expected Output:**
```
--- Normal Baseline (before perturbation) ---
  P_pdg: 193.71 ± 3.90 bar
  W_lout: 31.93 ± 12.45 kg/s

--- During Choke Closure (72–100h) ---
  P_pdg: 365.45 ± 457.23 bar
  P_pdg Max: 2010.33 bar [EXTREME!]
  W_lout: 26.59 ± 38.67 kg/s

--- Signature of Choke Closure ---
  ΔP_pdg: +171.73 bar (PRESSURE SPIKE)
  ΔW_lout: -5.34 kg/s (PRODUCTION CUT)
```

**Key Insight:** Choke closure causes **coupled changes**:
- ✓ Pressure increases dramatically (backpressure effect)
- ✓ Production decreases (flow restriction)
- ✓ Both changes synchronized (physical process fault signature)

---

## 4. Sensor Fault Injection (Phase 4)

This project phase extends the phase above by injecting **synthetic sensor faults** into clean simulation data. This creates a benchmark dataset where:

- **Ground Truth**: Exact fault injection parameters are known (when, which sensor, what type, how severe)
- **Training Target**: IC systems learn to differentiate **process faults** (normal system dynamics) from **sensor faults** (instrumentation failures)
- **Key Challenge**: Faults break expected correlations between sensors, which IC must learn to detect

### 4.1. The Discrimination Challenge

The **multivariate correlation signature** is the IC's key discriminator. Process faults create physically coupled directional changes; sensor faults break these expected couplings.

#### Physical Correlation Rules (Expected Responses to Manipulations)

```
When CHOKE OPENING (Z) INCREASES:
  ├─ P_pdg:  DECREASES (lower backpressure)
  ├─ P_rb:   DECREASES (riser base pressure reduced)
  ├─ P_rt:   DECREASES (riser top pressure reduced)
  ├─ W_lout: INCREASES (more liquid production)
  ├─ W_gout: INCREASES (more gas production)
  └─ Direction: All changes PREDICTABLE and CORRELATED

When RESERVOIR PRESSURE (P_r) DECLINES:
  ├─ P_pdg:  DECREASES (lower reservoir energy)
  ├─ P_rb:   DECREASES (cascade effect downwell)
  ├─ P_rt:   DECREASES (reduced pressure support)
  ├─ W_lout: DECREASES (lower reservoir inflow)
  ├─ W_gout: DECREASES (less gas available)
  └─ Direction: All changes show SYNCHRONIZED DECLINE

When GAS LIFT RATE (W_gl) INCREASES:
  ├─ P_pdg:  INCREASES (lift gas reduces liquid head)
  ├─ P_rb:   INCREASES (annular pressure rises)
  ├─ W_lout: INCREASES (more liquid handled by gas)
  ├─ W_gout: INCREASES (GL gas reaches riser)
  └─ Direction: All changes show CO-MOVEMENT pattern
```

#### Discrimination Cases

```
┌─────────────────────────────────────────────────────────────────┐
│ What must the IC learn to differentiate?                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│ Case 1: NORMAL OPERATION                                        │
│   P_pdg≈198 | P_rb≈190 | P_rt≈190 | W_lout≈205 | W_GL≈50      │
│   Correlations: All stable, expected noise only                │
│   → Decision: "All nominal"                                    │
│   → Confidence: HIGH ✓                                         │
│                                                                 │
│ Case 2: Z INCREASES (Choke Opening Process Change)            │
│   P_pdg↓ | P_rb↓ | P_rt↓ | W_lout↑ | W_GL≈stable              │
│   Correlations: PREDICTABLE PATTERN - all coupled to Z change │
│   → Decision: "Choke adjustment detected"                       │
│   → Confidence: HIGH ✓ (directional consistency)              │
│                                                                 │
│ Case 3: RESERVOIR DRIFT (Process Fault - P_r Declining)       │
│   P_pdg↓ | P_rb↓ | P_rt↓ | W_lout↓ | W_GL≈stable              │
│   Correlations: SYNCHRONIZED DECLINE - all pressure/flows drop│
│   → Decision: "Reservoir pressure declining"                   │
│   → Confidence: HIGH ✓ (physical causality)                    │
│                                                                 │
│ Case 4: PDG FREEZE (Sensor Fault - Hard Failure)              │
│   P_pdg=STUCK@195 | P_rb↓ | P_rt↓ | W_lout↓ | W_GL↓           │
│   Correlations: PDG DECOUPLED - doesn't follow process trend  │
│   Expected: P_pdg should follow P_rb↓  but DOESN'T            │
│   → Decision: "PDG sensor NOT tracking expected correlation"  │
│   → Confidence: HIGH ✓ (anomalous independence)              │
│                                                                 │
│ Case 5: COMBINED (Process Fault + Sensor Fault)               │
│   P_pdg=STUCK | P_rb↓↓ | P_rt↓↓ | W_lout↓↓ | W_GL↑ (drift)     │
│   Correlations: Multiple mismatches - PDG stuck, W_GL drifting│
│   → Decision: "Multiple issues detected"                       │
│   → Confidence: MEDIUM ~ (multiple hypotheses possible)        │
│                                                                 │
│ Key Insight: IC wins by learning EXPECTED CROSS-VARIABLE      │
│ CORRELATIONS. Sensor faults break these known patterns.        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---


### 4.2 Fault Framework Architecture

Once clean Phase 3 scenarios are generated, Phase 4 **injects synthetic sensor faults** into specific measurements. This creates a multi-dimensional fault dataset for IC training.

#### Coverage Matrix

Phase 4 covers:

- **5 Sensors**: PDG (pressure), TPT (pressure), Ptop (pressure), Z (position), W_GL (flow)
- **7 Fault Types**: Freeze, Zero, Drift, Bias, Noise, Descalibration, Hysteresis
- **3 Severity Levels**: Mild, Moderate, Severe
- **10 Scenarios**: All Phase 3 scenarios extended with faults

**Total Variants:** ~450 files with ground-truth metadata

The following diagram summarizes the sensor fault injection architecture: 
```
╔════════════════════════════════════════════════════════════════════════════╗
║                    PHASE 4: SENSOR FAULTS INJECTION                        ║
╚════════════════════════════════════════════════════════════════════════════╝

                              INPUT LAYER
                              ───────────
                
                        Phase 3 Clean Outputs
                              (10 scenarios)
                          [S0_Baseline.csv]
                          [S1_ChokeClose.csv]
                                 ...
                          [S9_Combined.csv]


                          SENSOR LAYER (5 sensors)
                          ─────────────────────────
        
        ┌─────────────────┬──────────────────┬──────────────────┬──────────────────┬──────────────────┐
        │      PDG        │      TPT         │      Ptop        │        Z         │      W_GL        │
        │   (Pressure)    │   (Pressure)     │   (Pressure)     │   (Position)     │     (Flow)       │
        │                 │                  │                  │                  │                  │
        │ ALL 6 FAULTS    │ 3 FAULT TYPES    │ 2 FAULT TYPES    │ 2 FAULT TYPES    │ 3 FAULT TYPES    │
        │ × 3 SEVERITY    │ × 3 SEVERITY     │ × 3 SEVERITY     │ × 2 SEVERITY     │ × 3 SEVERITY     │
        │                 │                  │                  │                  │                  │
        │ = 18 variants   │ = 9 variants     │ = 6 variants     │ = 4 variants     │ = 9 variants     │
        └─────────────────┴──────────────────┴──────────────────┴──────────────────┴──────────────────┘
                        │          │              │              │              │
                        └──────────┴──────────────┴──────────────┴──────────────┘
                                        │
                               Total: ~46 variants/scenario


                          FAULT INJECTION LOOP
                          ──────────────────────

                ┌─ For each Scenario (S0-S9)
                │       ├─ For each Sensor (5)
                │       │   ├─ For each FaultType
                │       │   │   ├─ For each Severity
                │       │   │   │   ├─ Create FaultDefinition
                │       │   │   │   ├─ Run SensorFaultInjector
                │       │   │   │   ├─ Output: Augmented CSV
                │       │   │   │   └─ Log: Metadata JSON
                │       │   │   └─
                │       │   └─
                │       └─
                └──> TOTAL FILES: 375-450


                          OUTPUT LAYER
                          ────────────

        ┌────────────────────────────────────────────────────────────────┐
        │              outputs_phase4/                                   │
        │         ┌─────────────────────────────────────────┐            │
        │         │ scenarios_with_sensor_faults/           │            │
        │         ├─ S0_Baseline_PDG_Freeze_mild_*.csv     │            │
        │         ├─ S0_Baseline_PDG_Drift_moderate_*.csv  │            │
        │         ├─ S0_Baseline_TPT_Bias_severe_*.csv     │            │
        │         ├─ S1_ChokeClose_PDG_Freeze_*.csv        │            │
        │         ├─ ...                    (375+ files)    │            │
        │         └─ S9_Combined_W_GL_Hysteresis_*.csv     │            │
        │                                                   │            │
        │         ┌─────────────────────────────────────────┐            │
        │         │ fault_metadata/                         │            │
        │         ├─ sensor_definitions.json                │            │
        │         ├─ fault_type_definitions.json            │            │
        │         ├─ fault_injection_log.json               │            │
        │         └─ combination_matrix.csv                 │            │
        │                                                   │            │
        │         ┌─────────────────────────────────────────┐            │
        │         │ visualization_phase4/                   │            │
        │         ├─ PDG_FaultComparison_all.png           │            │
        │         ├─ Sensor_Fault_Heatmap.png              │            │
        │         └─ IC_Training_Guide.png                 │            │
        │                                                   │            │
        │         ┌─────────────────────────────────────────┐            │
        │         │ README_PHASE4.md                        │            │
        │         └─ (IC Developer Guide)                   │            │
        └────────────────────────────────────────────────────────────────┘
```

---

### 4.3 Fault Types & Sensors

#### Matrix: Which Faults Apply to Which Sensors

The following table summarizes the faul type matrix:

```
╔═══════════════════╦═══════════╦═══════════╦═══════════╦═══════════╦═══════════╦════════════╗
║   FAULT TYPE      ║    PDG    ║    TPT    ║   Ptop    ║     Z     ║   W_GL    ║ Category   ║
║ (Physics)         ║ (Pressure)║ (Pressure)║ (Pressure)║ (Position)║ (Flow)    ║            ║
╠═══════════════════╬═══════════╬═══════════╬═══════════╬═══════════╬═══════════╬════════════╣
║ FREEZE            ║     ✓✓✓   ║     ✓✓    ║     ✓     ║     ✗     ║     ✗     ║ Hard Fault ║
║ (stuck at value)  ║    +++    ║    +++    ║    ++     ║           ║           ║            ║
├─────────────────  ├───────────┼───────────┼───────────┼───────────┼───────────┼────────────┤
║ ZERO              ║     ✓✓    ║     ✓✓    ║     ✓     ║     ✗     ║     ✓✓    ║ Hard Fault ║
║ (signal loss)     ║     ++    ║     ++    ║     +     ║           ║     ++    ║ (Binary)   ║
├─────────────────  ├───────────┼───────────┼───────────┼───────────┼───────────┼────────────┤
║ DRIFT             ║     ✓✓✓   ║     ✓     ║     ✗     ║     ✗     ║     ✓✓    ║ Soft Fault ║
║ (aging, cable)    ║    +++    ║     ++    ║           ║           ║     ++    ║ (progr.)   ║
├─────────────────  ├───────────┼───────────┼───────────┼───────────┼───────────┼────────────┤
║ BIAS              ║     ✓✓✓   ║     ✓     ║     ✓     ║     ✗     ║     ✓     ║ Soft Fault ║
║ (calib error)     ║    +++    ║     ++    ║     ++    ║           ║     +     ║ (constant) ║
├─────────────────  ├───────────┼───────────┼───────────┼───────────┼───────────┼────────────┤
║ NOISE             ║     ✓✓✓   ║     ✓     ║     ✓     ║     ✗     ║     ✓     ║ Soft Fault ║
║ (instrument)      ║    +++    ║     ++    ║     +     ║           ║     ++    ║ (random)   ║
├─────────────────  ├───────────┼───────────┼───────────┼───────────┼───────────┼────────────┤
║ DESCALIBRATION    ║     ✓✓    ║     ✗     ║     ✗     ║     ✓✓    ║     ✓     ║ Soft Fault ║
║ (gain error)      ║     ++    ║           ║           ║     ++    ║     +     ║ (scaling)  ║
├─────────────────  ├───────────┼───────────┼───────────┼───────────┼───────────┼────────────┤
║ HYSTERESIS        ║     ✓     ║     ✗     ║     ✗     ║     ✓✓    ║     ✗     ║ Dynamic    ║
║ (rate limiting)   ║     +     ║           ║           ║     ++    ║           ║ (lag)      ║
╚═══════════════════╩═══════════╩═══════════╩═══════════╩═══════════╩═══════════╩════════════╝

Legend:
  ✓✓✓ = MUST INJECT (HIGH PRIORITY)  [+++ importance]
  ✓✓  = SHOULD INJECT (MEDIUM)       [++ importance]
  ✓   = CAN INJECT (LOW)             [+ importance]
  ✗   = SKIP (unrealistic)           [don't inject]
```

**1. FREEZE — Sensor output stuck at arbitrary value**
- Onset: At perturbation start time
- Duration: Fixed (e.g., 48 hours)
- Effect: Measurement unmoves from initial value
- Example: PDG stuck at 250 bar for 2 days
- Physical interpretation: Telemetry cable failure, transducer lockup

```python
# Freeze example: PDG sticks at 200 bar starting at t=72h
t_fault_start = 72 * 3600
t_fault_duration = 48 * 3600

for i, t in enumerate(time_array):
    if t_fault_start <= t < t_fault_start + t_fault_duration:
        measurement[i] = 200  # Frozen value
```

**2. ZERO — Sensor output stuck at zero (signal loss)**
- Onset: At perturbation start
- Duration: Fixed interval
- Effect: Signal shows zero irrespective of true value
- Example: Flow meter reads 0 kg/s while production continues
- Physical interpretation: Cable disconnection, power loss, transducer output failure

#### B. Soft Faults (Degraded Accuracy / Progressive)

**3. DRIFT — Linear time-varying bias (progressive aging)**
- Formula: $m_{measured}(t) = m_{true}(t) + k_d(t - t_{start})$
- Parameters: Drift rate $k_d$ (units/second)
- onset and duration bracket the drift window
- Example: PDG drifts downward at 1 bar/hour for 3 days
- Physical interpretation: Cable corrosion, transducer aging, electronic drift

**4. BIAS — Constant additive offset (calibration error)**
- Formula: $m_{measured}(t) = m_{true}(t) + b$ (constant)
- Parameters: Bias offset $b$
- Example: All pressure readings 5 bar too high → systematic miscalibration
- Physical interpretation: Pressure transducer calibration error, zero-shift

**5. NOISE — Random signal perturbation (instrumentation noise)**
- Formula: $m_{measured}(t) = m_{true}(t) + \mathcal{N}(0, \sigma_{noise}^2)$
- Severity: Controls $\sigma_{noise}$ (std dev of Gaussian noise)
- Example: Flow measurement jittery, ±2 kg/s random fluctuation
- Physical interpretation: EMI, digitization quantization, sensor vibration

**6. DESCALIBRATION — Multiplicative scaling error (gain drift)**
- Formula: $m_{measured}(t) = k \cdot m_{true}(t)$ (constant gain $k$)
- Severity: varies gain (e.g., 0.8, 1.0, 1.2)
- Example: PDG reads 20% high (gain 1.2): true 100 bar reads as 120 bar
- Physical interpretation: Transducer gain drift, amplifier setting wrong

#### C. Dynamic Faults (Mode-Dependent / Rate-Limited Response)

**7. HYSTERESIS — Rate limiting / lag behavior (slow sensor response)**
- Mechanism: First-order lag filter on measurement
- Formula: $\frac{dm_{measured}}{dt} = \frac{1}{\tau}(m_{true}(t) - m_{measured}(t))$
- Parameters: Time constant $\tau$ (severity increases $\tau$)
- Example: Choke position meter responds slowly, delayed by 5 seconds
- Physical interpretation: Transmitter response lag, pneumatic delay, bandwidth limit

---



#### Fault Type Injection Mathematics

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          FAULT TYPE FORMULAS                                │
├─────────────────────────────────────────────────────────────────────────────┤

1. FREEZE (Sensor Output Stuck at Arbitrary Value)
   ───────────────────────────────
   measured(t) = {
       true(t)       if t < t_onset
       frozen_val    if t_onset ≤ t < t_end
       true(t)       if t ≥ t_end
   }
   
   Example: PDG reads 195.3 bar for 48 hours, then resumes


2. ZERO (Sensor Output Stuck at Zero - Signal Loss)
   ──────────────────────────────────────────────────
   measured(t) = {
       true(t)    if t < t_onset
       0.0        if t_onset ≤ t < t_end
       true(t)    if t ≥ t_end
   }
   
   Example: PDG cable disconnection → reads 0 bar
            W_GL meter failure → outputs 0 kg/s
   
   Distinct from FREEZE:
   • FREEZE: Stuck at LAST VALID value (still looks like data)
   • ZERO: Stuck at zero (obviously wrong/unphysical in many cases)
   • Zero is easier for IC to detect (physically unrealistic state)
   
   Physical origin: Cable break, connector disconnect, power loss,
                    signal line failure (open circuit)


3. DRIFT (Linear Increasing/Decreasing Bias)
   ──────────────────────────────────────────
   bias(t) = {
       0                        if t < t_onset
       rate × (t - t_onset)    if t_onset ≤ t < t_end
       rate × duration          if t ≥ t_end
   }
   measured(t) = true(t) + bias(t)
   
   Example: PDG drifts at -0.15 bar/hour over 48 hours = -7.2 bar total


4. BIAS (Constant Additive Error)
   ────────────────────────────────
   measured(t) = {
       true(t)           if t < t_onset
       true(t) + offset  if t_onset ≤ t < t_end
       true(t)           if t ≥ t_end
   }
   
   Example: PDG systematically reads +3.0 bar high


5. NOISE (Random Signal Perturbation)
   ──────────────────────────────────
   noise(t) ~ N(0, σ²)    [Gaussian white noise]
   measured(t) = {
       true(t)           if t < t_onset
       true(t) + noise   if t_onset ≤ t < t_end
       true(t)           if t ≥ t_end
   }
   where σ is fraction of signal magnitude
   
   Example: W_GL noisy with σ = 0.05 × mean_flow


5. DESCALIBRATION (Multiplicative gain error)
   ───────────────────────────────────────────
   measured(t) = {
       true(t)                   if t < t_onset
       true(t) × scale_factor    if t_onset ≤ t < t_end
       true(t)                   if t ≥ t_end
   }
   
   Example: Z position reads 95% of actual (positioner drift)


6. HYSTERESIS (Rate limiting / first-order lag)
   ─────────────────────────────────────────────
   α = exp(-2π × fc × Δt)    [lag parameter]
   measured(t) = α × measured(t) + (1-α) × measured(t-Δt)
   
   Example: Z position lags behind command signal
           (slow actuator response)

└─────────────────────────────────────────────────────────────────────────────┘
```

---

#### Severity Framework

```
╔═════════════════════════════════════════════════════════════════════════════╗
║                     FAULT SEVERITY CLASSIFICATION                           ║
╠═════════════════════╬════════════════════════════════════════════════════════╣
║  SEVERITY LEVEL     ║               MAGNITUDE BY FAULT TYPE                  ║
╠═════════════════════╬════════════════════════════════════════════════════════╣
║                     ║                                                        ║
║  MILD               ║  • Freeze: ±2% of normal range    (barely noticeable) ║
║  (detectable by     ║  • Zero:   Immediate (binary state)                   ║
║   sophisticated IC) ║  • Drift:  ±0.05 unit/hour    (slow degradation)     ║
║                     ║  • Bias:   ±1% offset          (small constant error) ║
║                     ║  • Noise:  σ = 2% of value     (low noise level)      ║
║                     ║  • Descal: 0.98× scale         (2% gain error)        ║
║                     ║  • Hyst:   fc = 0.01 Hz        (very slow lag)        ║
║                     ║                                                        ║
├─────────────────────┼────────────────────────────────────────────────────────┤
║                     ║                                                        ║
║  MODERATE           ║  • Freeze: ±5% of normal range    (clearly off)       ║
║  (detectable by     ║  • Zero:   Immediate (binary state)                   ║
║   standard IC)      ║  • Drift:  ±0.15 unit/hour    (obvious change)       ║
║                     ║  • Bias:   ±3% offset          (obvious constant)     ║
║                     ║  • Noise:  σ = 5% of value     (moderate noise)       ║
║                     ║  • Descal: 0.95× scale         (5% gain error)        ║
║                     ║  • Hyst:   fc = 0.005 Hz       (moderate lag)         ║
║                     ║                                                        ║
├─────────────────────┼────────────────────────────────────────────────────────┤
║                     ║                                                        ║
║  SEVERE             ║  • Freeze: ±10% of normal range   (totally off)       ║
║  (obvious to any    ║  • Zero:   Immediate (binary state)                   ║
║   observer)         ║  • Drift:  ±0.30 unit/hour    (rapid deterioration)   ║
║                     ║  • Bias:   ±5% offset          (large offset)         ║
║                     ║  • Noise:  σ = 10% of value    (high noise)          ║
║                     ║  • Descal: 0.90× scale         (10% gain error)       ║
║                     ║  • Hyst:   fc = 0.001 Hz       (very slow response)   ║
║                     ║                                                        ║
╚═════════════════════╩════════════════════════════════════════════════════════╝

EXAMPLES FOR PDG (normal range: 150-250 bar, ~100 bar span):

Severity  Freeze Value    Zero    Drift (48h)      Bias Offset    Noise StdDev
────────  ─────────────   ─────   ──────────────   ──────────────  ──────────────
MILD      195 ± 2 bar     [0.0]   -7.2 bar total   +1 bar        ± 0.5 bar
MODERATE  195 ± 5 bar     [0.0]   -14.4 bar total  +3 bar        ± 1.5 bar
SEVERE    195 ± 10 bar    [0.0]   -28.8 bar total  +5 bar        ± 3.0 bar

NOTE: ZERO fault does not have severity gradients - it is a binary state
      (either connected/transmitting or disconnected/at 0). When present,
      it is equally detectable regardless of "severity" classification.
      Severity classifications apply only to FREEZE, not to ZERO.
```

---

#### Data Generation Process Flowchart

```
START
  │
  ├─ Load sensor_definitions.json (5 sensors)
  ├─ Load fault_type_definitions.json (7 types)
  │
  └─► FOR each Scenario (S0...S9)
        │
        ├─ Load Phase 3 CSV
        │  (P_pdg, P_rb, P_rt, W_lout, W_gout, W_r)
        │
        └─► FOR each Sensor (PDG, TPT, Ptop, Z, W_GL)
              │
              ├─ Check: Is this sensor recommended for injection?
              │  (from MATRIX: PDG→YES, Ptop→LIMITED, etc.)
              │
              └─► FOR each FaultType (applicable types only)
                    │
                    ├─ Check: Valid for this sensor?
                    │  (from MATRIX: PDG+Freeze→YES, Z+Freeze→NO)
                    │
                    └─► FOR each Severity (Mild, Moderate, Severe)
                          │
                          ├─ Create FaultDefinition(sensor, type, severity)
                          ├─ Run SensorFaultInjector.apply_to_timeseries()
                          │  (Output: perturbed values)
                          │
                          ├─ Create augmented DataFrame:
                          │  [time | P_pdg_clean | P_pdg_faulted | P_rb | ...]
                          │
                          ├─ Save CSV:
                          │  S0_Baseline_PDG_Freeze_mild_100h48h.csv
                          │
                          ├─ Log metadata:
                          │  {
                          │    "fault_id": "PDG_Freeze_mild_100h48h",
                          │    "fault_type": "freeze",
                          │    "onset": 100, "duration": 48,
                          │    "frozen_value": 195.23,
                          │    "magnitude_percent": 1.2
                          │  }
                          │
                          └─ Progress: X/375 files generated
  │
  └─ DONE: Generate summary statistics
      ├─ Total files: 375
      ├─ Per sensor breakdown
      ├─ Per fault type breakdown
      └─ Create visualization scripts
  │
END

OUTPUT:
  ├─ 375 augmented CSV files
  ├─ fault_injection_log.json (all metadata)
  ├─ combination_matrix.csv
  └─ PNG visualizations
```

---

#### Data Structure Example

**Clean Phase 3 Data (S0_Baseline.csv)**:
```
time_hours, P_pdg_bar, P_rb_bar, P_rt_bar, W_lout_kg_s, W_gout_kg_s, W_r_kg_s
0.0,        198.5,    190.2,    189.8,    205.3,       0.5,         210.8
0.1,        198.6,    190.3,    189.9,    205.4,       0.5,         210.9
...
290.0,      198.7,    190.4,    190.0,    205.5,       0.5,         211.0
```

**Augmented Phase 4 Data (S0_Baseline_PDG_Freeze_mild_100h48h.csv)**:
```
time_hours, P_pdg_bar_clean, P_pdg_bar_faulted, P_rb_bar, P_rt_bar, ..., 
            fault_active, fault_type, fault_severity, onset_h, duration_h
0.0,        198.5,          198.5,               190.2,    189.8,   ...,
            0,              freeze,              mild,     100,     48
...
100.0,      197.3,          195.23,              189.1,    188.7,   ...,
            1,              freeze,              mild,     100,     48
...
148.0,      198.1,          195.23,              190.3,    189.9,   ...,
            1,              freeze,              mild,     100,     48
...
148.1,      198.2,          198.2,               190.4,    190.0,   ...,
            0,              freeze,              mild,     100,     48
...
290.0,      198.7,          198.7,               190.4,    190.0,   ...,
            0,              freeze,              mild,     100,     48
```

**Metadata Log (fault_injection_log.json)**:
```json
{
  "timestamp": "2026-03-30T14:30:00Z",
  "total_combinations": 375,
  "scenarios_processed": 10,
  "sensors": {
    "PDG": {"variant_count": 18, "fault_types": ["freeze", "drift", "bias", "noise", "descalib", "hysteresis"]},
    "TPT": {"variant_count": 9, "fault_types": ["freeze", "bias", "noise"]},
    "Ptop": {"variant_count": 6, "fault_types": ["bias", "noise"]},
    "Z": {"variant_count": 4, "fault_types": ["descalib", "hysteresis"]},
    "W_GL": {"variant_count": 6, "fault_types": ["drift", "bias", "noise"]}
  },
  "injections": [
    {
      "file": "S0_Baseline_PDG_Freeze_mild_100h48h.csv",
      "scenario": "S0_Baseline",
      "sensor": "PDG",
      "fault_type": "freeze",
      "fault_severity": "mild",
      "onset_hour": 100,
      "duration_hour": 48,
      "frozen_value": 195.23,
      "fault_magnitude_percent": 1.2,
      "signal_disruption_score": 0.85
    },
    ...
  ]
}
```

---

### 4.4 Data Format: Phase 4 CSV Structure

**Filename Convention**:
```
{Scenario}_{Sensor}_{FaultType}_{Severity}_{OnsetH}h{DurationH}h.csv

Examples:
  S0_Baseline_PDG_Freeze_mild_100h48h.csv
  S3_ChokeDrift_TPT_Bias_moderate_96h72h.csv
  S9_Combined_W_GL_Noise_severe_80h96h.csv
```

**CSV Columns**:
```
time_hours, P_pdg_bar_clean, P_pdg_bar_faulted, P_rb_bar, P_rt_bar, 
W_lout_kg_s, W_gout_kg_s, W_gout_kg_s, W_r_kg_s,
fault_active (0/1), scenario_name, sensor_name, fault_type,
fault_severity, fault_onset_h, fault_duration_h, ...
```

**Metadata Columns** (appended):
```json
{
  "fault_id": "PDG_Freeze_mild_100h48h",
  "fault_type": "freeze",
  "fault_severity": "mild",
  "onset_hour": 100,
  "duration_hour": 48,
  "frozen_value": 195.23,
  "fault_magnitude_percent": 1.2,
  "signal_disruption_score": 0.85
}
```

---

### 4.5 EXPECTED OUTPUT & DATA VOLUME

####  Generation Matrix

```
Phase 3:     10 scenarios (S0-S9)
Sensors:     5 measurement points (PDG, TPT, Ptop, Z, W_GL)
Fault Types: 6 types (Freeze, Drift, Bias, Noise, Descalib, Hysteresis)
Severity:    3 levels (Mild, Moderate, Severe)

Combinations: 10 × 5 × 6 × 3 = 900 potential files

ACTUAL GENERATION (with smart filtering):
  - Some combinations excluded (e.g., hard failures on robust sensors)
  - Reduce to ~375 representative scenarios
  - Balance: discrimination challenge vs. computational feasibility
```

#### Expected Directory Structure

```
outputs_phase4/
├── scenarios_with_sensor_faults/
│   ├── S0_Baseline_PDG_Freeze_mild_100h48h.csv       (49,800 rows)
│   ├── S0_Baseline_PDG_Freeze_moderate_100h48h.csv
│   ├── S0_Baseline_PDG_Freeze_severe_100h48h.csv
│   ├── S0_Baseline_PDG_Drift_mild_100h48h.csv
│   ├── ... (many more combinations)
│   ├── S9_Combined_W_GL_Hysteresis_severe_80h96h.csv
│
├── fault_metadata/
│   ├── sensor_definitions.json              (5 sensors with specs)
│   ├── fault_type_definitions.json          (6 fault types with math)
│   ├── fault_injection_log.json             (all 375 injections documented)
│   ├── combination_matrix.csv               (which combinations generated)
│
├── visualization_phase4/
│   ├── PDG_Freeze_Comparison_all_severities.png
│   ├── TPT_Drift_vs_ProcessFault_discrimination.png
│   ├── Multi_Sensor_Fault_Patterns.png
│   ├── Sensor_Fault_Heatmap.png             (severity × detection difficulty)
│   ├── IC_Training_Guide_Phase4.png
│
└── README_PHASE4.md                        (Usage guide for IC developers)
```

---

### 4.6 Quick Start Tutorial: Sensor Faults

**Goal:** Understand how sensor faults break expected process correlations using the refactored architecture.

#### Prerequisites

The new refactored architecture provides **modular components** for sensor fault generation:

```
Benchmarks/FOWM/src/
├── core/                      # Original simulators
├── utils/                     # Shared utilities (DataIOManager, PlottingUtils)
├── perturbations/             # Phase 3: PerturbationEngine
├── sensors/                   # Phase 4: SensorFaultEngine
└── outputs/
    ├── perturbations/         # Phase 3 outputs (clean data)
    └── sensor_faults/         # Phase 4 outputs (faulted data)
```

**To run this tutorial:**
1. First generate Phase 3 data: `python -c "from perturbations import PerturbationEngine; ..."`
2. Or use pre-generated data already in `outputs/perturbations/`

#### Example: Quick PDG Freeze Fault Injection

```python
from pathlib import Path
from utils import DataIOManager
import pandas as pd

print("=" * 70)
print("Sensor Fault Tutorial: PDG Freeze Detection")
print("=" * 70)
print()

# Step 1: Load clean baseline data from Phase 3
print("Step 1: Load Clean Phase 3 Data")
print("-" * 70)

data_io = DataIOManager(Path('outputs'))
df_clean = data_io.load_perturbation_data('S0_Baseline')

print(f"✓ Loaded S0_Baseline: {len(df_clean)} rows × {len(df_clean.columns)} columns")
print(f"  Time range: {df_clean['time_s'].min():.0f} - {df_clean['time_s'].max():.0f} seconds")
print(f"               ({df_clean['time_s'].max()/3600:.1f} hours)")
print()

# Step 2: Create time_h column for convenience
df_faulty = df_clean.copy()
df_faulty['time_h'] = df_faulty['time_s'] / 3600

# Step 2: Inject PDG Freeze fault
print("Step 2: Inject PDG Freeze Fault")
print("-" * 70)

# Fault parameters
fault_start_h = 24      # Start at 24 hours
fault_duration_h = 48   # Last 48 hours
fault_value = 200       # PDG frozen at 200 bar

# Find indices
fault_start_idx = (df_faulty['time_h'] - fault_start_h).abs().argmin()
fault_end_idx = (df_faulty['time_h'] - (fault_start_h + fault_duration_h)).abs().argmin()

# Apply fault to PDG sensor
df_faulty.loc[fault_start_idx:fault_end_idx, 'P_pdg'] = fault_value

print(f"Fault applied: t = {fault_start_h}h to {fault_start_h + fault_duration_h}h")
print(f"  P_pdg frozen at: {fault_value} bar")
print(f"  Affected rows: {fault_end_idx - fault_start_idx + 1}")
print()

# Step 3: Compare signatures
print("Step 3: Analyze Fault Impact")
print("-" * 70)

normal_window = df_faulty[df_faulty['time_h'] < fault_start_h]
fault_window = df_faulty[(df_faulty['time_h'] >= fault_start_h) & 
                          (df_faulty['time_h'] < fault_start_h + fault_duration_h)]

print("NORMAL OPERATION (Before 24h):")
print(f"  P_pdg: Mean = {normal_window['P_pdg'].mean():.2f} ± {normal_window['P_pdg'].std():.2f} bar")
print(f"  W_lout: Mean = {normal_window['W_lout'].mean():.2f} ± {normal_window['W_lout'].std():.2f} kg/s")
print()

print("DURING PDG FREEZE (24-72h):")
print(f"  P_pdg: CONSTANT = {fault_window['P_pdg'].mean():.2f} bar (std = {fault_window['P_pdg'].std():.6f})")
print(f"  W_lout: Normal = {fault_window['W_lout'].mean():.2f} ± {fault_window['W_lout'].std():.2f} kg/s")
print()

print("KEY INSIGHT:")
print("  ✓ P_pdg FROZEN → Sensor decoupled from process")
print("  ✓ W_lout NORMAL → Other sensors unchanged")
print("  ✗ CORRELATION BROKEN → IC detection possible!")
print()

# Step 4: Save faulty data
print("Step 4: Save Faulty Data")
print("-" * 70)

# Remove temporary time_h column before saving
df_faulty_save = df_faulty.drop('time_h', axis=1)
data_io.save_fault_scenario(df_faulty_save, 'S0_Baseline', 'PDG_Freeze_Mild')

print(f"✓ Saved: outputs/sensor_faults/scenarios_with_sensor_faults/")
print(f"         S0_Baseline_PDG_Freeze_Mild.csv")
print()

print("=" * 70)
print("✓ Fault Injection Complete!")
print("=" * 70)
```

**Expected Output:**

```
NORMAL OPERATION (Before 24h):
  P_pdg: Mean = 193.74 ± 3.89 bar
  W_lout: Mean = 22.85 ± 0.09 kg/s

DURING PDG FREEZE (24-72h):
  P_pdg: CONSTANT = 200.00 bar (std = 0.000000)
  W_lout: Normal = 22.86 ± 0.09 kg/s

KEY INSIGHT:
  ✓ P_pdg FROZEN → Sensor decoupled from process
  ✓ W_lout NORMAL → Other sensors unchanged
  ✗ CORRELATION BROKEN → IC detection possible!
```

**Advanced: Using SensorFaultEngine for Multiple Faults**

For production use, the `SensorFaultEngine` class automatically generates 60+ fault combinations:

```python
from sensors import SensorFaultEngine
from pathlib import Path

engine = SensorFaultEngine(
    perturbations_data_dir=Path('outputs/perturbations'),
    output_dir=Path('outputs'),
    verbose=False
)

# Generate all faults for S0_Baseline (60 variants)
# Covers: 5 sensors × 3 fault types × 4 severity levels
faults = engine.generate_faults_for_scenario('S0_Baseline')

print(f"Generated {len(faults)} fault scenarios")
# Output: 60 CSV files in outputs/sensor_faults/scenarios_with_sensor_faults/
```

**Key Learning Points:**

1. **Broken Correlations:** Sensor faults disrupt multivariate relationships
2. **Signal Characteristics:** Freeze faults show zero variance (std=0)
3. **Data Location:** 
   - Phase 3 (clean): `outputs/perturbations/S0_Baseline.csv`
   - Phase 4 (faulted): `outputs/sensor_faults/scenarios_with_sensor_faults/S0_Baseline_PDG_Freeze_Mild.csv`
4. **Automation:** Use `SensorFaultEngine` for batch generation of all ~450 fault combinations across 10 scenarios

---


### 4.7 Benchmark Usage: Feature Engineering & Visualization

This section covers practical techniques for extracting value from Phase 4 benchmark data.

#### 4.7.1 Loading and Exploring Data  

```python
import pandas as pd
import json
from pathlib import Path

# Load a single scenario
df = pd.read_csv('outputs_phase4/scenarios_with_sensor_faults/S0_Baseline_PDG_bias_mild_100h48h.csv')

# Inspect structure
print("Columns:", df.columns.tolist())
print("Shape:", df.shape)
print("Time range:", df['time_h'].min(), "to", df['time_h'].max(), "hours")

# Check fault window
print("\nFault Info:")
print("Type:", df['fault_type'].iloc[0])
print("Sensor:", df['sensor'].iloc[0])
print("Severity:", df['fault_severity'].iloc[0])
print("Onset:", df['fault_onset_h'].iloc[0], "hours")
print("Duration:", df['fault_duration_h'].iloc[0], "hours")

# Plot clean vs faulted
import matplotlib.pyplot as plt

plt.figure(figsize=(12, 4))
plt.plot(df['time_h'], df['P_pdg_bar_clean'], 'g-', label='Clean', alpha=0.7)
plt.plot(df['time_h'], df['P_pdg_bar_faulted'], 'r-', label='Faulted', alpha=0.7)
plt.xlabel('Time (hours)')
plt.ylabel('Pressure (bar)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.title('PDG Sensor - BIAS Fault (Mild)')
plt.show()
```

#### 4.7.2 Access metadata

```python
import json

# Load sensor definitions
with open('outputs_phase4/fault_metadata/sensor_definitions.json', 'r') as f:
    sensors = json.load(f)

print("Available sensors:", list(sensors['sensors'].keys()))
for sensor_name, sensor_info in sensors['sensors'].items():
    print(f"\n{sensor_name}:")
    print(f"  Unit: {sensor_info['unit']}")
    print(f"  Baseline: {sensor_info['baseline']} {sensor_info['unit']}")
    print(f"  Range: {sensor_info['range']}")

# Load fault type definitions
with open('outputs_phase4/fault_metadata/fault_type_definitions.json', 'r') as f:
    faults = json.load(f)

print("\nFault Type Definitions:")
for fault_name, fault_info in faults['fault_types'].items():
    print(f"\n{fault_name}:")
    print(f"  Description: {fault_info['description']}")
    print(f"  Physics: {fault_info['physics']}")

# Load injection log (all 600 scenarios)
with open('outputs_phase4/fault_metadata/fault_injection_log.json', 'r') as f:
    log = json.load(f)

print(f"\nTotal injections: {len(log['injections'])}")
for i, injection in enumerate(log['injections'][:3]):  # First 3
    print(f"\n{i}. {injection['filename']}")
    print(f"   Scenario: {injection['scenario']}")
    print(f"   Fault: {injection['fault_type']} ({injection['severity']})")
```
#### 4.7.3 Train/Test Split Strategies

##### **Strategy 1: Scenario-Based Split** (Recommended)
```python
from sklearn.model_selection import train_test_split
from pathlib import Path

# Get all files
all_files = list(Path('outputs_phase4/scenarios_with_sensor_faults').glob('*.csv'))

# Extract scenario from filename
scenarios = set([f.name.split('_')[0] for f in all_files])
print("Scenarios:", sorted(scenarios))

# Split scenarios (not files!)
train_scenarios = ['S0', 'S1', 'S2', 'S3', 'S4']
test_scenarios = ['S5', 'S6', 'S7', 'S8', 'S9']

train_files = [f for f in all_files if any(s in f.name for s in train_scenarios)]
test_files = [f for f in all_files if any(s in f.name for s in test_scenarios)]

print(f"Training files: {len(train_files)}")
print(f"Testing files: {len(test_files)}")
```

##### **Strategy 2: Random Split by Fault Type**
```python
# Stratified by fault type
fault_types = set([f.name.split('_')[3] for f in all_files])

for fault_type in fault_types:
    fault_files = [f for f in all_files if fault_type in f.name]
    
    # 80/20 split
    n_train = int(0.8 * len(fault_files))
    train = fault_files[:n_train]
    test = fault_files[n_train:]
    
    print(f"{fault_type}: {len(train)} train, {len(test)} test")
```

##### **Strategy 3: Sensor-Based Split**
```python
# Different training/test sensors
train_sensors = ['PDG', 'TPT', 'W_lout']
test_sensors = ['W_GL', 'Ptop']

train_files = [f for f in all_files if any(s in f.name for s in train_sensors)]
test_files = [f for f in all_files if any(s in f.name for s in test_sensors)]

print(f"Training files: {len(train_files)} (sensors: {train_sensors})")
print(f"Testing files: {len(test_files)} (sensors: {test_sensors})")
```

---
#### 4.7.4 Feature Engineering Examples

##### Extract Features for IC Training

```python
import numpy as np
import pandas as pd
 
def extract_features(df, window_size=10):
    """Extract features for IC multivariate detector"""
    
    sensors = ['P_pdg_bar_faulted', 'P_rb_bar', 'P_rt_bar', 'W_lout_kg_s', 'W_gout_kg_s']
    features = []
    
    for i in range(window_size, len(df)):
        window = df.iloc[i-window_size:i][sensors].values
        
        # Statistical features
        feature_row = {
            'mean': window.mean(axis=0),
            'std': window.std(axis=0),
            'min': window.min(axis=0),
            'max': window.max(axis=0),
            'slope': np.polyfit(np.arange(window_size), window, 1)[0],  # 1st order
            'fault_label': df.iloc[i]['fault_active'],
            'fault_type': df.iloc[i]['fault_type'],
        }
        features.append(feature_row)
    
    return pd.DataFrame(features)

# Example usage
df = pd.read_csv('S0_Baseline_PDG_bias_mild_100h48h.csv')
features_df = extract_features(df, window_size=20)
print(features_df.head())
```

##### Correlation Monitoring

```python
def monitor_correlations(df, sensor_cols, window_size=20):
    """Track correlation breakdowns during fault"""
    
    correlations = []
    smooth_df = df[sensor_cols].rolling(window=window_size, center=True).mean()
    
    for i in range(window_size, len(df)):
        window = smooth_df.iloc[i-window_size:i]
        corr_matrix = window.corr()  # NxN correlation
        
        # Extract correlations as features
        corr_dict = {
            'time_h': df.iloc[i]['time_h'],
            'fault_active': df.iloc[i]['fault_active'],
        }
        
        # Store upper triangle of correlation matrix
        for j in range(len(sensor_cols)):
            for k in range(j+1, len(sensor_cols)):
                col_name = f'{sensor_cols[j]}_{sensor_cols[k]}_corr'
                corr_dict[col_name] = corr_matrix.iloc[j, k]
        
        correlations.append(corr_dict)
    
    return pd.DataFrame(correlations)
```

##### Multivariate Distance Metrics

```python
from scipy.spatial.distance import mahalanobis
from scipy.stats import zscore

def mahalanobis_distance(df, sensor_cols, window_size=20):
    """Calculate Mahalanobis distance for anomaly detection"""
    
    distances = []
    
    for i in range(window_size, len(df)):
        window = df.iloc[i-window_size:i][sensor_cols].values
        
        # Normalize
        z_scores = np.abs(zscore(window, axis=0))
        
        # Calculate covariance
        cov_matrix = np.cov(window.T)
        
        # Current point
        point = df.iloc[i][sensor_cols].values.reshape(-1, 1)
        
        # Mahalanobis distance
        try:
            inv_cov = np.linalg.pinv(cov_matrix)
            diff = point - window.mean(axis=0).reshape(-1, 1)
            mah_dist = np.sqrt(diff.T @ inv_cov @ diff)[0, 0]
        except:
            mah_dist = 0
        
        distances.append({
            'time_h': df.iloc[i]['time_h'],
            'fault_active': df.iloc[i]['fault_active'],
            'mahalanobis_dist': mah_dist,
            'z_score_mean': z_scores.mean(),
        })
    
    return pd.DataFrame(distances)
```

---
#### 4.7.5 Visualization & Guide

##### Pre-Generated Visualizations

All Phase 4 visualizations are in: `outputs_phase4/visualization_phase4/`

###### **Before/After Comparisons** (15 files)
- `comparison_S0_PDG_bias_mild.png`: Single fault example with residual plots
- Shows: (1) all sensors normalized, (2) clean vs faulted, (3) residual pattern, (4) distribution, (5) correlation impact

###### **Fault Signature Library** (7 files)
- `fault_signature_freeze.png` through `fault_signature_hysteresis.png`
- Each shows 3 examples (mild, moderate, severe)
- Visual training guide: "This is what each fault type looks like"

###### **Scenario Comparison** (1 file)
- `scenario_comparison_faults.png`: How different scenarios display faults

###### **Correlation Heatmaps** (1 file)
- `correlation_heatmaps.png`: Before/after correlation matrices

##### Create Custom Visualizations

```python
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

def plot_fault_comparison(csv_file, title=''):
    """Custom comparison plot"""
    
    df = pd.read_csv(csv_file)
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    
    # Plot 1: All sensors
    ax = axes[0, 0]
    sensor_cols = [c for c in df.columns if c.endswith('_bar') or c.endswith('_kg_s')]
    for col in sensor_cols[:5]:
        normalized = (df[col] - df[col].min()) / (df[col].max() - df[col].min())
        ax.plot(df['time_h'], normalized, label=col, alpha=0.7)
    ax.set_title('All Sensors (Normalized)')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    
    # Plot 2: Faulted sensor - clean vs faulted
    ax = axes[0, 1]
    fault_col = [c for c in df.columns if 'faulted' in c][0]
    clean_col = fault_col.replace('faulted', 'clean')
    ax.plot(df['time_h'], df[clean_col], 'g-', label='Clean', linewidth=2)
    ax.plot(df['time_h'], df[fault_col], 'r-', label='Faulted', linewidth=2)
    ax.set_title('Faulted Sensor Comparison')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot 3: Residual
    ax = axes[1, 0]
    residual = df[fault_col] - df[clean_col]
    ax.fill_between(df['time_h'], residual, alpha=0.3)
    ax.axhline(y=0, color='k', linestyle='--', alpha=0.5)
    ax.set_title('Fault Signature (Residual)')
    ax.grid(True, alpha=0.3)
    
    # Plot 4: Fault status
    ax = axes[1, 1]
    ax.plot(df['time_h'], df['fault_active'], 'r-', linewidth=3, label='Fault Active')
    ax.fill_between(df['time_h'], df['fault_active'], alpha=0.2, color='red')
    ax.set_ylabel('Fault Active Binary')
    ax.set_ylim([-0.1, 1.1])
    ax.set_title('Ground Truth: Fault Window')
    ax.grid(True, alpha=0.3)
    
    plt.suptitle(title or csv_file.split('/')[-1], fontsize=12, fontweight='bold')
    plt.tight_layout()
    return fig

# Use it
fig = plot_fault_comparison('outputs_phase4/scenarios_with_sensor_faults/S0_Baseline_PDG_bias_mild_100h48h.csv')
plt.show()
```

---


## 5. Dataset Organization

After the refactoring (Phase 5), the framework now uses a **modular, class-based architecture** with clear separation of concerns. The complete project structure is:

```
Benchmarks/FOWM/
│
├── docs/
│   ├── FOWM_Model_Documentation.md           (Physics/model details)
│   ├── FOWM_Framework_Guide.md               (THIS FILE - Framework usage guide)
│   ├── PHASE3_RESULTS.md                     (Phase 3 detailed results)
│   └── PHASE4_PROPOSAL.md                    (Phase 4 technical specifications)
│
├── src/
│   ├── core/                                 (Original simulators - preserved)
│   │   ├── FOWM_RO66_Refactored.py          (Main FOWM simulator class)
│   │   ├── sensor_faults.py                 (Sensor fault injection framework)
│   │   └── __init__.py
│   │
│   ├── utils/                                (Reusable utilities - shared by all)
│   │   ├── data_io.py                       (DataIOManager: CSV/JSON I/O)
│   │   ├── plotting_utils.py                (PlottingUtils: plot generation)
│   │   ├── parallel.py                      (ParallelExecutor: multiprocessing)
│   │   └── __init__.py
│   │
│   ├── perturbations/                        (Phase 3: Process Perturbations)
│   │   ├── perturbation_engine.py           (PerturbationEngine: main orchestrator)
│   │   ├── perturbation_definitions.py      (Scenario definitions S0-S9)
│   │   └── __init__.py
│   │
│   ├── sensors/                              (Phase 4: Sensor Faults)
│   │   ├── sensor_fault_engine.py           (SensorFaultEngine: main orchestrator)
│   │   ├── visualization_unified.py         (VisualizationUnified: plotting)
│   │   ├── validators.py                    (Validation utilities)
│   │   └── __init__.py
│   │
│   ├── main.py                              (Main CLI entry point)
│   ├── config.yaml                          (User-editable configuration)
│   ├── config_defaults.py                   (Default settings fallback)
│   ├── __init__.py
│   │
│   ├── README.md                            (Quick start guide)
│   ├── REFACTORING_SUMMARY.md               (Refactoring details)
│   ├── POST_REFACTORING_CHECKLIST.md        (Deployment checklist)
│   ├── TESTING_RESULTS.md                   (Final test results)
│   │
│   └── [Original files - PRESERVED for backward compatibility]
│       ├── FOWM_RO66_Refactored.py          (Also in core/)
│       ├── sample1_reproduction.py
│       └── ...
│
└── outputs/
    ├── perturbations/                        (Phase 3: Clean simulation data)
    │   ├── S0_Baseline.csv                  (10 scenario CSVs × 54-350 MB each)
    │   ├── S1_ChokeStepClose.csv
    │   ├── ...
    │   └── S9_Combined.csv
    │
    └── sensor_faults/                        (Phase 4: Faulted simulation data)
        ├── scenarios_with_sensor_faults/      (450+ fault scenario CSVs)
        │   ├── S0_Baseline_PDG_FaultType.BIAS_mild.csv
        │   ├── S0_Baseline_PDG_FaultType.DRIFT_moderate.csv
        │   ├── S0_Baseline_TPT_FaultType.FREEZE_severe.csv
        │   ├── ...
        │   └── S9_Combined_W_GL_FaultType.HYSTERESIS_severe.csv
        │
        ├── fault_metadata/                    (Metadata and definitions)
        │   ├── sensor_definitions.json        (Sensor specs)
        │   ├── fault_type_definitions.json    (Fault physics)
        │   ├── fault_injection_log.json       (All injections performed)
        │   └── combination_matrix.csv         (Coverage summary)
        │
        └── visualization/                     (Optional: plots of faults)
            ├── fault_comparison_6_panel.png
            └── correlation_breakdown_heatmap.png
```

---

### 5.1 Directory Structure Rationale

#### `core/` — Original Simulators (Preserved)
- **Purpose:** Maintain backward compatibility with original code
- **Contents:**
  - `FOWM_RO66_Refactored.py` — Phenomenological model (copied from root)
  - `sensor_faults.py` — Fault injection framework (copied from root)
- **Why:** Imported as modules: `from core import FOWMSimulator, SensorFaultInjector`
- **Usage:** Prefer using these through the high-level engines (`PerturbationEngine`, `SensorFaultEngine`)

#### `utils/` — Reusable Components (Shared)
- **Purpose:** Eliminate code duplication across Phase 3 and Phase 4
- **Components:**
  - `DataIOManager` — Centralized CSV/JSON I/O
  - `PlottingUtils` — Consistent visualization functions
  - `ParallelExecutor` — Multiprocessing wrapper with progress bars
- **Usage:** Imported by both engines: `from utils import DataIOManager, ParallelExecutor`
- **Benefit:** Maintained once, used everywhere

#### `perturbations/` — Phase 3 Implementation
- **Purpose:** Generate 10 clean process perturbation scenarios
- **Main Class:** `PerturbationEngine` (520+ lines)
  - Methods: `simulate_scenario()`, `generate_all_scenarios()`, `visualize()`, `export_metadata()`
- **Scenarios:** S0-S9 defined in `perturbation_definitions.py`
- **Output:** CSV files in `outputs/perturbations/`

#### `sensors/` — Phase 4 Implementation
- **Purpose:** Inject sensor faults into Phase 3 data
- **Main Class:** `SensorFaultEngine` (400+ lines)
  - Methods: `generate_faults_for_scenario()`, `generate_all_faults()`, `visualize_scenario()`
- **Coverage:** 5 sensors × 12 fault types × 1 severity = 60 variants per scenario
- **Output:** CSV files in `outputs/sensor_faults/scenarios_with_sensor_faults/`

#### `outputs/` — Results Directory
- **Two-level organization:**
  - **Level 1:** `perturbations/` and `sensor_faults/` (Phase 3 and Phase 4 outputs)
  - **Level 2:** Within each, organized by data type (scenarios, metadata, visualizations)

---

### 5.2 Data File Organization

#### Phase 3 Outputs (Clean Data): `outputs/perturbations/`

```
outputs/perturbations/
├── S0_Baseline.csv                         # Reference case (173,600 rows)
├── S1_ChokeStepClose.csv                   # Abrupt choke closure
├── S2_ChokeStepOpen.csv                    # Abrupt choke opening
├── S3_ChokeDrift.csv                       # Continuous choke drift
├── S4_GLTuneDown.csv                       # Gas-lift reduction
├── S5_SepPressureUp.csv                    # Separator pressure increase
├── S6_ReservoirDrift.csv                   # Reservoir depletion
├── S7_BSWIncrease.csv                      # Water cut increase
├── S8_AlphaGrChange.csv                    # Gas fraction increase
└── S9_Combined.csv                         # Multiple simultaneous faults
```

**File Format:**
- Each CSV contains **173,600 rows** (290 hours @ 1 sample/second)
- **17 columns:** time, pressures, flows, temperatures, etc.
- **Size:** Each file ~54 MB
- **Total:** ~540 MB for all 10 scenarios

**Column Documentation:**
| Column | Units | Meaning |
|--------|-------|---------|
| `time_s` | seconds | Simulation time (0 to 624,000 s = 290 hours) |
| `W_lout` | kg/s | Liquid production rate |
| `W_gout` | kg/s | Gas production rate |
| `P_pdg` | bar | Downhole flowing pressure |
| `P_rb` | bar | Riser base pressure |
| ... | ... | (Plus 12 more columns) |

#### Phase 4 Outputs (Faulted Data): `outputs/sensor_faults/scenarios_with_sensor_faults/`

```
outputs/sensor_faults/scenarios_with_sensor_faults/
├── S0_Baseline_PDG_FaultType.BIAS_mild.csv              # 5 sensors × 12 types × ...
├── S0_Baseline_PDG_FaultType.BIAS_moderate.csv
├── S0_Baseline_PDG_FaultType.BIAS_severe.csv
├── S0_Baseline_PDG_FaultType.DRIFT_mild.csv
├── ...                                                   (60 files for S0 alone)
│
├── S1_ChokeStepClose_PDG_FaultType.FREEZE_severe.csv   (× 10 scenarios = 450+ total)
├── S1_ChokeStepClose_TPT_FaultType.ZERO_mild.csv
├── ...
│
└── S9_Combined_W_GL_FaultType.HYSTERESIS_severe.csv     (Last file)
```

**Naming Convention:**
- `{ScenarioName}_{SensorName}_{FaultType}_{SeverityLevel}.csv`
- Example: `S0_Baseline_PDG_FaultType.BIAS_mild.csv`
  - Scenario: S0_Baseline
  - Sensor: PDG (pressure)
  - Fault: BIAS (constant offset)
  - Severity: mild

**Total Coverage:**
- **Scenarios:** 10 (S0-S9)
- **Sensors per scenario:** ~5 (PDG, TPT, Ptop, T, C)
- **Fault types per sensor:** 7 (Freeze, Zero, Drift, Bias, Noise, Descalibration, Hysteresis)
- **Severity levels:** 1-3 (Mild, Moderate, Severe)
- **Total files:** ~450-500 CSVs

---

### 5.3 Metadata & Configuration

#### `outputs/sensor_faults/fault_metadata/`

**sensor_definitions.json**
```json
{
  "PDG": {
    "type": "pressure",
    "units": "bar",
    "range": [0, 500],
    "priority": 1
  },
  "W_lout": {
    "type": "flow",
    "units": "kg/s",
    "range": [0, 100],
    "priority": 2
  },
  ...
}
```

**fault_type_definitions.json**
```json
{
  "FREEZE": {
    "description": "Sensor output stuck at a value",
    "physics": "telemetry cable failure, transducer lockup",
    "severity_multipliers": {
      "mild": 1.0,
      "moderate": 2.0,
      "severe": 5.0
    }
  },
  ...
}
```

**fault_injection_log.json**
- Records all fault injections performed
- Timestamps, parameters, output files
- Enables reproducibility and validation

---

### 5.4 Running the Framework

#### Quick Start: Use CLI

```bash
# From src/ directory
cd Benchmarks/FOWM/src

# Activate virtual environment
. ../.sensores_env/Scripts/Activate.ps1   # Windows PowerShell
# or
source ../.sensores_env/bin/activate      # Linux/Mac

# Run full pipeline
python main.py --mode full

# Or Phase-specific
python main.py --mode perturbations_only  # Phase 3 only
python main.py --mode sensor_faults_only  # Phase 4 only
```

#### Programmatic Usage

```python
# Phase 3: Generate clean perturbations
from perturbations import PerturbationEngine

engine = PerturbationEngine(output_dir=Path('outputs'))
engine.generate_all_scenarios(parallel=True)
# Creates: outputs/perturbations/S0_Baseline.csv, ..., S9_Combined.csv

# Phase 4: Inject sensor faults
from sensors import SensorFaultEngine

engine = SensorFaultEngine(
    perturbations_data_dir=Path('outputs/perturbations'),
    output_dir=Path('outputs')
)
engine.generate_all_faults(parallel=True)
# Creates: outputs/sensor_faults/scenarios_with_sensor_faults/*.csv
```

---

### 5.5 Configuration Management

**config.yaml** - User-editable settings:
```yaml
execution_mode: full  # or perturbations_only, sensor_faults_only
perturbations:
  run: true
  parallel: true
  max_scenarios: null  # null = all 10

sensor_faults:
  run: true
  parallel: true
  max_faults_per_scenario: null  # null = all

visualization:
  style: enhanced  # or standard
  dpi: 100
  
logging:
  level: INFO
  file: log.txt
```

**config_defaults.py** - Fallback when config.yaml not specified

---

### 5.6 File Relationships

```
Phase 3 Output              →            Phase 4 Input
┌─────────────────────┐                ┌──────────────────────┐
│ S0_Baseline.csv     │                │ DataIOManager        │
│ S1_ChokeClose.csv   │ ─loaded by──→  │ .load_perturbation   │  ─→ SensorFaultEngine
│ ...                 │                │ _data()              │
│ S9_Combined.csv     │                └──────────────────────┘
└─────────────────────┘
        (54 MB each)                           │
      (173,600 rows)                           │
         (290 hours)                           │ injects faults
                                               ↓
                        Phase 4 Output
                    ┌─────────────────────┐
                    │ S0_Baseline_PDG_    │
                    │ FaultType.BIAS_     │ ─→ CSV (same 173,600 rows)
                    │ mild.csv            │
                    │ (1 of 450+ files)   │
                    └─────────────────────┘
```

---

### 5.7 Version Control & Reproducibility

- **Phase 3 generated files:** Reproducible from code + random seed
- **Phase 4 generated files:** Reproducible from Phase 3 + fault definitions
- **Metadata JSON files:** Document all parameters and timestamps
- **Git:** Repository tracks only code, not output CSVs (excluded via `.gitignore`)

Use `metadata.json` to regenerate outputs with identical parameters:

```python
import json
with open('outputs/sensor_faults/fault_metadata/fault_injection_log.json') as f:
    log = json.load(f)
    # Re-run with same parameters to reproduce identical results
```

---

### 5.8 Storage Recommendations

**For Development:**
- Keep only Phase 3 outputs locally (~500 MB)
- Generate Phase 4 on-demand (~5 GB for all scenarios)

**For Archive/Publication:**
- Phase 3: Keep all 10 scenarios (~540 MB)
- Phase 4: Sample faults only (~2 GB, not all 450+)
- Metadata: Keep all JSON files (~5 MB)
- Code/docs: Always included

**For Deployment:**
```
Dataset Size Estimates:
├── 1 Scenario Phase 3: 54 MB
├── 1 Scenario Phase 4 (60 faults): ~3.2 GB
├── All 10 Scenarios Phase 3: 540 MB
└── All 10 Scenarios Phase 4: ~32 GB (not typically stored)
```
```

---

## Final Notes

This framework is designed to evolve. As IC techniques improve or new fault types are identified, phase updates can:
- Add new scenarios
- Inject additional fault types
- Increase dataset size
- Provide higher resolution data

Current status:
- ✓ Phase 1: Model documentation complete
- ✓ Phase 2: Baseline simulation complete
- ✓ Phase 3: 10 perturbation scenarios complete
- ✓ Phase 4: 450+ sensor fault dataset complete

---

**Last Updated:** March 31, 2026  
**Framework Version:** 1.0  
**Maintainer:** PETROBRAS Confiança em Sensores Project

