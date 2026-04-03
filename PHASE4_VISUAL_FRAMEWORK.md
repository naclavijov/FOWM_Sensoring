# PHASE 4: VISUAL FRAMEWORK OVERVIEW

## Architecture Diagram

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

## Fault Type Matrix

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

---

┌─────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                                       │
│   HARD FAILURES (Complete instrument dysfunction)                                                   │
│   ─────────────────────────────────────────────────────────────────────────────────────────────────  │
│   • FREEZE: Sensor output stuck at arbitrary value                                                  │
│   • ZERO: Sensor output stuck at zero (signal disconnection/loss)                                   │
│                                                                                                       │
│   SOFT FAILURES (Degraded accuracy / progressive)                                                   │
│   ─────────────────────────────────────────────────────────────────────────────────────────────────  │
│   • DRIFT: Linear time-varying bias (aging, cable effects)                                          │
│   • BIAS: Constant additive offset (calibration error)                                              │
│   • NOISE: Random signal perturbation (EMI, instrumentation noise)                                  │
│   • DESCALIBRATION: Multiplicative scaling error (gain drift)                                       │
│                                                                                                       │
│   DYNAMIC FAILURES (Mode-dependent / responsive)                                                    │
│   ─────────────────────────────────────────────────────────────────────────────────────────────────  │
│   • HYSTERESIS: Rate-limiting / lag behavior (slow response)                                        │
│                                                                                                       │
└─────────────────────────────────────────────────────────────────────────────────────────────────────┘

## Fault Type Injection Mathematics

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

## Severity Framework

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

## Data Generation Process Flowchart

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

## Data Structure Example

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

## Key Performance Metrics for Phase 4

```
┌────────────────────────────────────────────────────────────────────┐
│               IC Performance Evaluation Framework                  │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│ For each Phase 4 scenario, IC must predict:                       │
│                                                                    │
│ 1. FAULT DETECTION RATE                                            │
│    └─ Can IC identify that ANY fault exists?                      │
│    └─ False negative rate (missed faults)                         │
│                                                                    │
│ 2. SENSOR ATTRIBUTION                                              │
│    └─ If fault detected, is it assigned to correct sensor?        │
│    └─ Confusion matrix: P_pdg vs. TPT vs. Z misattribution      │
│                                                                    │
│ 3. FAULT TYPE CLASSIFICATION                                       │
│    └─ If sensor identified, is fault type correct?                │
│    └─ Freeze vs. Drift vs. Bias vs. Noise discrimination         │
│                                                                    │
│ 4. PROCESS vs. SENSOR DISCRIMINATION                               │
│    └─ Can IC distinguish S6 (process drift) from S0+PDG_Drift?   │
│    └─ This is THE key benchmark challenge                         │
│                                                                    │
│ 5. SEVERITY ESTIMATION                                             │
│    └─ Can IC rank fault severity (mild/moderate/severe)?          │
│    └─ Magnitude estimation error (%RMS)                           │
│                                                                    │
│ 6. COMBINED FAULT HANDLING                                         │
│    └─ Performance degradation with multiple simultaneous faults   │
│    └─ S9_Combined + sensor faults = toughest cases              │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

