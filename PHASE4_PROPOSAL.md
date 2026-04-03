# PHASE 4: SENSOR FAULTS FRAMEWORK
## Comprehensive Proposal for Multivariate Sensor Fault Injection

**Date**: March 30, 2026  
**Purpose**: Extend benchmark to include sensor faults, enabling IC discriminability between process anomalies and sensor failures

---

## 1. RATIONALE

### Why Phase 4 is Essential

The benchmark's primary goal is to enable **multivariate IC techniques that differentiate sensor faults from process drifts**. 

Without Phase 4:
- Benchmark only shows "what process anomalies look like"
- No training data for IC to learn sensor fault patterns
- Cannot evaluate IC's diagnostic capability

With Phase 4:
- IC learns to distinguish process vs. sensor issues
- Benchmark becomes usable for real-world well monitoring
- Enables development of robust multivariate anomaly detection

### The Discrimination Challenge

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

## 2. SENSOR PORTFOLIO SPECIFICATION

### 2.1 Pressure Measurements

#### **PDG - Pressure Downhole Gauge** [bar]
- **Model Source**: `P_pdg` from tubing state calculation
- **Physical Location**: Wellhead to PDG gauge depth (~1117 m)
- **Operational Role**: Critical measurement for well diagnosis
- **Failure Modes**: High (electronic sensor, prone to cable issues)
- **Fault Types to Inject**: Freeze, Drift, Bias, Noise, Descalibration

#### **TPT/Prb - Temperature Pressure Transducer at Tubing Top** [bar]
- **Model Source**: `P_rb` (riser base pressure point)
- **Physical Location**: Upper tubing/riser transition region
- **Operational Role**: Secondary pressure reference
- **Failure Modes**: Medium (temperature sensor more robust than PDG)
- **Fault Types to Inject**: Freeze, Bias, Noise
- **Note**: Model is isothermal (T=298K). Faults represent measurement errors, not temperature changes

#### **Ptop/Prt - Pressure at Riser Top/Wellhead** [bar]
- **Model Source**: `P_rt` (riser top pressure)
- **Physical Location**: Surface manifold/wellhead
- **Operational Role**: Reference for pressure calculations
- **Failure Modes**: Low-medium (surface equipment generally robust)
- **Fault Types to Inject**: Freeze, Bias, Noise
- **Rationale**: Some wells measure this; adds redundancy for IC training

### 2.2 Flow Measurements

#### **W_GL - Gas Lift Injection Flow Rate** [kg/s]
- **Model Source**: `W_gc` (controlled injection rate) or derived from model
- **Physical Location**: Gas lift valve outlet (not in current model physics)
- **Operational Role**: Indirect measurement of GL effectiveness
- **Note**: Model doesn't include GL measurement physics, treat as virtual/derived measurement
- **Failure Modes**: Medium (flow instrumentation prone to swapping/miscalibration)
- **Fault Types to Inject**: Drift, Bias, Noise
- **Rationale**: Important for GL optimization; unreliable measurement is realistic

### 2.3 Actuator Position

#### **Z - Production Choke Position** [fraction 0-1]
- **Model Source**: Controlled input `z(t)`
- **Physical Location**: Production choke valve at wellhead
- **Operational Role**: Primary feedback for well control
- **Failure Modes**: LOW (mechanical valve very robust)
- **Fault Types to Inject**: Descalibration, Hysteresis only
- **Rationale**: Hard failures rare. Soft failures (positioner drift) are realistic

---

## 3. FAULT TYPES & INJECTION METHODOLOGY

### 3.1 Fault Type Definitions

#### **Type 1: FREEZE**
```
Description: Sensor output stuck at a value
Injection Pattern:
  t < t_onset:      true_value
  t_onset ≤ t < t_end:  frozen_value (last_good or random)
  t ≥ t_end:        true_value
  
Examples:
  - PDG reads 195.3 bar for 48 hours, then resumes
  - TPT stuck at 298 K while everything else changing
  
Implementation: value = value if t < onset else frozen_val if t < end else value
```

#### **Type 2: DRIFT**
```
Description: Linearly increasing/decreasing bias
Injection Pattern:
  bias(t) = rate × (t - t_onset)  for t_onset ≤ t < t_end
  
Examples:
  - PDG drifts at -0.1 bar/hour (cable issue, sensor degradation)
  - W_GL drifts +0.05 kg/s/hour (calibration drift)
  
Physical origin: Temperature sensitivity, cable resistance change, 
  transmitter drift, electronics aging
  
Implementation: 
  drift = 0 if t < onset else rate * (t - onset) if t < end else final_drift
  meas = meas + drift
```

#### **Type 3: BIAS**
```
Description: Constant additive error throughout fault window
Injection Pattern:
  bias = offset (constant)
  
Examples:
  - PDG systematically reads +3 bar high (calibration error)
  - TPT reads -5°C (RTD head error)
  
Physical origin: Calibration error, zero-point shift, temperature 
  compensation malfunction
  
Implementation:
  meas = meas + offset if t_onset ≤ t < t_end else meas
```

#### **Type 4: NOISE**
```
Description: Additive random signal degradation
Injection Pattern:
  noise ~ N(0, σ²) [Gaussian white noise]
  
Variants:
  - White: Independent random samples
  - Colored: Autocorrelated noise (more realistic)
  - Non-Gaussian: Spikes, outliers, transients
  
Examples:
  - PDG noisy: σ = 0.5 bar (cable contamination)
  - W_GL noisy: σ = 0.1 × mean (instrumentation noise floor)
  
Implementation:
  noise = np.random.normal(0, sigma, N)
  meas_noisy = meas + noise if onset ≤ t < end
```

#### **Type 5: DESCALIBRATION**
```
Description: Multiplicative scaling error
Injection Pattern:
  measured = true_value × scale_factor
  
Examples:
  - PDG reads 90% of true value (electronic gain error)
  - Z position sensor reads 105% of actual (positioner drift)
  - W_GL reads 95% due to meter calibration drift
  
Physical origin: Transmitter gain error, flow meter orifice plate obstruction,
  level gauge optical clouding
  
Implementation:
  meas = meas × scale_factor if onset ≤ t < end else meas
```

#### **Type 6: HYSTERESIS**
```
Description: Rate-limiting or lag behavior
Injection Pattern:
  meas(t) = α × meas(t) + (1-α) × meas(t-Δt)  [first-order lag]
  
Examples:
  - Z position sensor lags behind command (slow positioner response)
  - Pressure gauge slow response (damping in tubing)
  
Physical origin: Electronic filter, mechanical damping, 
  slow transmitter response time
  
Implementation:
  alpha = exp(-2*pi*fc*dt)  # first-order lag
  meas_filtered = alpha * meas + (1-alpha) * meas_prev
```

#### **Type 7: ZERO** *(New: Distinct from Freeze)*
```
Description: Sensor output stuck at zero (signal loss/disconnection)
Injection Pattern:
  t < t_onset:      true_value
  t_onset ≤ t < t_end:  0.0  (complete signal loss)
  t ≥ t_end:        true_value
  
Examples:
  - PDG cable disconnection → reads 0 bar (completely off)
  - W_GL meter failure → outputs 0 kg/s
  - TPT wiring problem → stuck at signal ground (0)
  
Physical origin: Cable break, connector disconnect, signal line failure,
  transmitter power loss (HART signal loss)
  
Why separate from Freeze?
  - Freeze: Sensor stuck at LAST VALID value (still looks like data)
  - Zero: Sensor output ZERO (obviously wrong / unphysical in some cases)
  - Example: W_GL at 0 kg/s is UNPHYSICAL during operation
  - Example: P_pdg at 0 bar is IMPOSSIBLE downwell at depth
  - Zero is easier for IC to detect (unphysical state)
  - But both belong in a comprehensive fault taxonomy
  
Implementation:
  meas = meas if t < onset else 0.0 if t < end else meas
  
Discrimination Impact: IC learns to flag "physically unrealistic values"
as immediate sensor faults (higher confidence). Distinguishable from
freeze because magnitude of fault is extreme.
```

### 3.2 Severity Levels

To manage data volume while maintaining discrimination challenge:

| Severity | Freeze | Zero | Drift | Bias | Noise | Descalib | Hysteresis |
|----------|--------|------|-------|------|-------|----------|----------|
| **MILD** | Hold ±2% of range | - | ±0.05 unit/h | ±1% of range | σ=2% | 0.98× | fc=0.01 Hz |
| **MODERATE** | Hold ±5% of range | - | ±0.15 unit/h | ±3% of range | σ=5% | 0.95× | fc=0.005 Hz |
| **SEVERE** | Hold ±10% of range | - | ±0.3 unit/h | ±5% of range | σ=10% | 0.90× | fc=0.001 Hz |

**Example for PDG (range 150-250 bar, ~100 bar span)**:
- MILD Freeze: Stuck at ±2 bar from baseline (198±2 bar)
- MODERATE Bias: +3 bar constant offset  
- SEVERE Drift: -0.3 bar/h over 48h = -14.4 bar total decline
- Zero (any severity): Reads 0.0 bar (cable disconnection)

**Note on Zero**: Zero severity is constant (not graduated) because the fault state is binary - either connected or disconnected. Detection is straightforward since zero sensor reading is often physically impossible (e.g., pressure downhole cannot be 0 bar).

---

## 4. IMPLEMENTATION ARCHITECTURE

### 4.1 File Structure

```
Benchmarks/FOWM/
├── FOWM_RO66_Refactored.py          [EXISTING - Process model]
├── phase3_perturbations.py          [EXISTING - Process faults]
├── visualization_phase3.py          [EXISTING - Process visualization]
│
├── sensor_faults.py                 [NEW - Sensor fault framework]
├── phase4_sensor_fault_injection.py  [NEW - Execute Phase 4 generation]
├── visualization_phase4.py          [NEW - Sensor fault visualization]
│
└── outputs_phase4/
    ├── scenarios_with_sensor_faults/    [370+ CSV datasets]
    ├── fault_metadata/                   [Configuration + parameters]
    └── visualization_phase4/             [Comparison plots]
```

### 4.2 Class Design: `sensor_faults.py`

```python
# ============================================================================
# CLASS: SensorDefinition
# ============================================================================
class SensorDefinition:
    """Metadata for a sensor/measurement point."""
    
    def __init__(self, 
                 name: str,                          # "PDG", "TPT", etc.
                 source_column: str,                 # Column in Phase 3 CSV: "P_pdg_bar"
                 units: str,                         # "bar", "kg/s", "fraction"
                 normal_baseline: float,             # Typical operating value
                 normal_range: Tuple[float, float]): # (min, max) expected
    
    @property
    def magnitude_scale(self) -> float:
        """Return typical signal size for relative fault sizing."""
        return abs(self.normal_baseline) or 1.0


# ============================================================================
# CLASS: FaultDefinition
# ============================================================================
class FaultDefinition:
    """Parameters for a specific fault injection."""
    
    def __init__(self,
                 sensor: SensorDefinition,
                 fault_type: str,                    # "freeze", "drift", "bias", etc.
                 onset_hour: float,                  # When fault starts
                 duration_hour: float,               # How long it lasts
                 severity: str = "moderate"):        # "mild", "moderate", "severe"
    
    def get_parameters(self) -> Dict:
        """Return fault parameters based on type and severity."""
        # Returns: {'rate': -0.15, 'offset': 3.2, ...} etc.
    
    def get_metadata(self) -> Dict:
        """Return human-readable fault description."""
        # Returns: {"fault_id": "PDG_Drift_Moderate_100h48h", ...}


# ============================================================================
# CLASS: SensorFaultInjector
# ============================================================================
class SensorFaultInjector:
    """Apply fault to clean time-series data."""
    
    def __init__(self, fault_def: FaultDefinition):
        self.fault = fault_def
        self.time_s = None
        self.true_values = None
    
    def apply_to_timeseries(self, 
                           time_hours: np.ndarray,     # Time [hours]
                           true_values: np.ndarray) -> np.ndarray:
        """
        Apply fault to clean signal.
        
        Returns: perturbed_values (same shape as input)
        """
        self.time_s = time_hours * 3600  # Convert to seconds
        self.true_values = true_values.copy()
        
        perturbed = self.true_values.copy()
        
        if self.fault.fault_type == 'freeze':
            perturbed = self._apply_freeze()
        elif self.fault.fault_type == 'drift':
            perturbed = self._apply_drift()
        elif self.fault.fault_type == 'bias':
            perturbed = self._apply_bias()
        elif self.fault.fault_type == 'noise':
            perturbed = self._apply_noise()
        elif self.fault.fault_type == 'descalib':
            perturbed = self._apply_descalibration()
        elif self.fault.fault_type == 'hysteresis':
            perturbed = self._apply_hysteresis()
        
        return perturbed
    
    def _apply_freeze(self) -> np.ndarray:
        """Sensor output stuck during [t_onset, t_end]."""
        # Implementation details...
    
    # ... similar methods for other fault types
    
    def get_fault_signature(self) -> Dict:
        """Return fault injection metadata for analysis."""


# ============================================================================
# FUNCTION: generate_phase4_data()
# ============================================================================
def generate_phase4_data(
    input_dir: Path = Path("./outputs_phase3"),
    output_dir: Path = Path("./outputs_phase4"),
    sensor_list: List[SensorDefinition] = None,
    fault_types: List[str] = None,
    severity_levels: List[str] = None,
    processes: int = 4                 # Parallel execution
) -> Dict[str, Dict]:
    """
    Main function: For each Phase 3 scenario, inject all sensor faults.
    
    Algorithm:
      for scenario in S0...S9:
          data = load(scenario.csv)
          for sensor in SENSOR_LIST:
              for fault_type in FAULT_TYPES:
                  for severity in SEVERITY_LEVELS:
                      fault = FaultDefinition(sensor, fault_type, ...)
                      injector = SensorFaultInjector(fault)
                      perturbed = injector.apply_to_timeseries(...)
                      save_augmented_csv(perturbed)
                      log_metadata(fault.get_metadata())
    
    Returns:
      {
        'count_total': 375,
        'count_per_sensor': {...},
        'metadata': {...},
        'csv_files_generated': [...]
      }
    """
```

### 4.3 Data Format: Phase 4 CSV Structure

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

## 5. EXPECTED OUTPUT & DATA VOLUME

### 5.1 Generation Matrix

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

### 5.2 Expected Directory Structure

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

## 6. METHODOLOGY SUMMARY

### 6.1 Generation Flow

```
┌──────────────────────────────────────────────────────────┐
│ INPUT: Phase 3 outputs (clean process perturbations)    │
├──────────────────────────────────────────────────────────┤
│                                                          │
│   Phase 3 S0_Baseline.csv                                │
│   ├─→ Load: P_pdg, P_rb, P_rt, W_lout, W_gout           │
│   ├─→ For each sensor (5):                               │
│   │   ├─→ For each fault type (6):                       │
│   │   │   ├─→ For each severity (3):                     │
│   │   │   │   ├─→ Inject fault via SensorFaultInjector   │
│   │   │   │   ├─→ Create augmented CSV                   │
│   │   │   │   └─→ Log metadata → fault_injection_log.json│
│   │   │   └─→                                            │
│   │   └─→                                                │
│   ├─→ Repeat for S1-S9                                   │
│   └─→ TOTAL: 375 files generated                         │
│                                                          │
│   Generate visualizations:                               │
│   ├─→ Fault contrast plots (clean vs faulted)            │
│   ├─→ Multi-sensor comparison matrices                   │
│   └─→ IC Training guide (show discrimination challenge)  │
│                                                          │
└──────────────────────────────────────────────────────────┘
│ OUTPUT: 375 CSV files + metadata + visualizations       │
└──────────────────────────────────────────────────────────┘
```

### 6.2 Key Implementation Steps

1. **Sensor Definition** (Line 1-50 in sensor_faults.py)
   - Define 5 sensors with baseline values and ranges
   - Map to Phase 3 CSV columns

2. **Fault Type Math** (Line 51-200)
   - Implement each fault injection formula
   - Vectorized using NumPy for efficiency

3. **Core Injector Loop** (Line 201-300)
   - `generate_phase4_data()` main loop
   - Parallel execution using `multiprocessing.Pool`
   - Progress tracking for 375 combinations

4. **Metadata Logging** (Line 301-350)
   - Record every injection with parameters
   - Enable reproducibility and IC analysis

5. **Visualization** (Line 351-450)
   - Compare clean vs. faulted signals
   - Show IC discrimination features

---

## 7. SENSOR-SPECIFIC INJECTION STRATEGIES

### 7.1 PDG (Pressure Downhole Gauge) - ALL FAULT TYPES
```
Role: Critical measurement → HIGH injection priority
Strategy: Full suite of 6 fault types across 3 severities

S0 + PDG Freeze mild:      P_pdg stuck 48h at t=100h
S0 + PDG Drift moderate:   P_pdg slopes -0.15 bar/h over 48h
S0 + PDG Bias severe:      P_pdg shifts +5 bar
S0 + PDG Noise moderate:   P_pdg random ±2 bar, σ=0.75
S0 + PDG Descalib mild:    P_pdg reads 98% of true
S0 + PDG Hysteresis sev:   P_pdg lags dynamics, fc=0.001 Hz

Subtotal: 18 files for S0 + PDG alone
```

### 7.2 TPT (Tubing Top Pressure)  - SELECTIVE FAULTS
```
Role: Secondary pressure reference → MEDIUM injection priority
Strategy: Main fault types (freeze, bias, noise), less drift

Inject: Freeze, Bias, Noise  [3 × 3 = 9 combinations]
Skip: Drift (less physically realistic for this location)
Skip: Descalib, Hysteresis (too similar to other sensors)

Rationale: TPT is more robust than PDG; fewer variations
           still provide discrimination challenge
```

### 7.3 Ptop (Riser Top Pressure) - MINIMAL FAULTS
```
Role: Surface reference, very robust → LOW injection priority
Strategy: Only key fault types

Inject: Bias, Noise           [2 × 3 = 6 combinations]
Skip: Others (rare in practice, clutters training set)

Rationale: Surface pressure rarely fails; focuses on
          realistic scenarios that IC needs to learn
```

### 7.4 Z (Choke Position) - SOFT FAULTS ONLY
```
Role: Actuator, mechanically robust → SPECIAL STRATEGY
Strategy: Only descalibration and hysteresis

Inject: Descalib mild/moderate    [2 combinations]
Inject: Hysteresis mild/moderate  [2 combinations]

Skip: Freeze, Drift, Bias (hard failures extremely rare)

Subtotal: 4 scenarios for Z across all sensitivity levels
```

### 7.5 W_GL (Gas Lift Flow) - VIRTUAL MEASUREMENT
```
Role: Indirect measurement, derived → EXPERIMENTAL
Strategy: Drift and bias (most common in flow instrumentation)

Inject: Drift mild/moderate       [2 combinations]
Inject: Bias mild/moderate/severe [3 combinations]
Inject: Noise moderate            [1 combination]

This is lower priority since W_GL is not explicitly modeled;
focus on PDG, TPT, Z for core functionality.

Total: ~6 combinations for W_GL
```

---

## 8. IMPLEMENTATION TIMELINE

### Phase 4A: Framework Setup (1-1.5 hours)
- [ ] Create `sensor_faults.py` with class architecture
- [ ] Implement `SensorDefinition` and `FaultDefinition` classes
- [ ] Implement `SensorFaultInjector` base class
- [ ] Unit test each fault type on synthetic data

### Phase 4B: Fault Injection (1-2 hours)
- [ ] Implement `_apply_freeze()`, `_apply_drift()`, etc. methods
- [ ] Load Phase 3 S0-S9 CSV files
- [ ] Generate all sensor fault combinations (375 files)
- [ ] Create fault metadata JSON files

### Phase 4C: Validation & Testing (1 hour)
- [ ] Verify fault magnitudes within expected ranges
- [ ] Cross-check: no measurements exceed physical bounds
- [ ] Random sample spot-checks (20 files)
- [ ] Generate diagnostic plots

### Phase 4D: Visualization & Documentation (1 hour)
- [ ] Create `visualization_phase4.py`
- [ ] Generate comparison plots (clean vs. faulted)
- [ ] Write README_PHASE4.md with IC developer guide
- [ ] Create fault type quick reference

**Total Estimated Time**: 4-5 hours for complete Phase 4 implementation

---

## 9. EXPECTED BENCHMARK CAPABILITIES

### What IC Developers Can Do With Phase 4:

1. **Training Data**
   - 375 scenarios representing realistic fault combinations
   - Balanced mix: process faults vs. sensor faults vs. combined
   - Multiple severity levels to test IC robustness

2. **Discrimination Testing**
   - IC trained on typical patterns (S0-S2)
   - Tested on rare combinations (S9 + multiple sensors)
   - Metrics: Detection rate, False positive rate, Diagnostic accuracy

3. **Sensitivity Analysis**
   - How does IC perform with mild faults vs. severe?
   - Which sensors/faults does IC struggle with?
   - Multi-sensor vs. single-sensor capabilities

4. **Robustness Evaluation**
   - Can IC handle sensor faults during process changes?
   - How does it perform with combined faults?
   - Cross-well generalization testing

---

## 10. CRITICAL DECISIONS SUMMARY

**To proceed with Phase 4, please confirm:**

1. **Sensor Portfolio** ✓ Confirmed
   - PDG, TPT, Ptop, Z_sensor, W_GL

2. **Fault Type Coverage**
   - All 6 types (Freeze, Drift, Bias, Noise, Descalib, Hysteresis)?
   - Or subset first, expand later?

3. **Severity Framework**
   - 3 levels (Mild, Moderate, Severe)?
   - Or 2 levels to reduce volume?

4. **Selective vs. Full Matrix**
   - Generate all 375 combinations?
   - Or smartly filter to ~200 most realistic?

5. **Temperature Modeling**
   - Keep isothermal (T=298K constant)?
   - Or add simple energy balance?

6. **Parallelization**
   - Use multiprocessing for speed?
   - Sequential with progress updates?

---

## Next Steps

Once you approve the above decisions, implementation will proceed:

1. Create `sensor_faults.py` with confirmed parameters
2. Generate Phase 4 datasets
3. Produce visualizations and IC developer guide
4. Document lessons learned for future improvements

**Question**: Should we proceed with this architecture? Any modifications to the sensor portfolio, fault types, or methodology?

