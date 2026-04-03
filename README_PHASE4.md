# Phase 4: Sensor Fault Injection Benchmark

**Date**: March 30, 2026  
**Dataset Size**: 600 synthetic fault scenarios  
**Time Range**: 170-200 hours each  
**Scenarios**: 11 (10 process variations + summary)  
**Sensors**: 5 pressure/flow measurements  
**Fault Types**: 7 physics-based sensor faults  
**Severities**: 3 levels (mild, moderate, severe)

---

## 1. Dataset Overview

Phase 4 extends Phase 3 by injecting **synthetic sensor faults** into clean simulation data. This creates a benchmark dataset where:

- **Ground Truth**: Exact fault injection parameters are known (when, which sensor, what type, how severe)
- **Training Target**: IC systems learn to differentiate **process faults** (normal system dynamics) from **sensor faults** (instrumentation failures)
- **Key Challenge**: Faults break expected correlations between sensors, which IC must learn to detect

### 1.1 File Naming Convention

```
{scenario}_{sensor}_{fault_type}_{severity}_{time_window}.csv

Examples:
- S0_Baseline_PDG_freeze_mild_100h48h.csv
  → Scenario: Baseline operation
  → Sensor: PDG (bottom-hole pressure)
  → Fault: Freeze (stuck value)
  → Severity: Mild
  → Time: Fault starts at 100h, lasts 48h

- S3_ChokeDrift_TPT_bias_moderate_100h48h.csv
  → Scenario: Choke drifting downward
  → Sensor: TPT (tubing pressure)
  → Fault: Bias (constant offset)
  → Severity: Moderate
```

### 1.2 CSV Structure

Every CSV contains these columns:

```
time_s              : Time in seconds (simulation time)
time_h              : Time in hours
P_pdg_bar           : Downhole pressure (measurements)
P_rb_bar            : Riser base pressure
P_rt_bar            : Riser top/wellhead pressure
W_lout_kg_s         : Liquid production rate
W_gout_kg_s         : Gas output rate
W_r_kg_s            : Recycled gas rate
───────────────────────────────────────────────────
P_pdg_bar_clean     : Clean signal (no fault) - REFERENCE
P_pdg_bar_faulted   : Faulted signal - USE FOR TRAINING
───────────────────────────────────────────────────
fault_active        : Binary flag (0=no fault, 1=fault present)
fault_type          : String: freeze, zero, drift, bias, noise, descalib, hysteresis
fault_severity      : String: mild, moderate, severe
fault_onset_h       : Hour when fault starts
fault_duration_h    : How long fault lasts (hours)
sensor              : Name of faulted sensor
```

**Key Insight**: Each row has BOTH clean and faulted measurements, plus ground truth labels. This is perfect for supervised learning.

---

## 2. Fault Types Explained

### 2.1 Physical Definitions

#### **1. FREEZE** (Hard Sensor Failure)
```
Signal becomes stuck at a fixed value during fault window
Physics: Sensor electronics frozen, no response to process changes
Detection Challenge: OTHER sensors still respond normally
→ Correlation breakdown is the key discriminator
```

#### **2. ZERO** (Catastrophic Failure) ⭐ NEW
```
Sensor outputs exactly 0 (physically impossible during operation)
Physics: Complete sensor failure or wiring disconnection
Detection Challenge: EXTREME outlier - but should be last resort detector
→ IC learns that 0 is impossible given other sensor states
```

#### **3. DRIFT** (Gradual Degradation)
```
Linear degradation over time at constant rate
Physics: Cable aging, electronics aging, calibration drift
Rate: ±0.05 to ±0.30 unit/hour (depending on severity)
Detection Challenge: Slow - difficult to distinguish from process changes
```

#### **4. BIAS** (Constant Offset)
```
Constant additive error throughout fault window
Physics: Calibration offset, zero error, DAQ offset
Magnitude: ±2% to ±10% of sensor range (depending on severity)
Detection Challenge: CORRELATED errors - other sensors should still track changes
```

#### **5. NOISE** (Random Signal Degradation)
```
Gaussian white noise added to measurements
Physics: EMI, poor signal conditioning, damaged cable
StdDev: σ = 2-10% of signal range (depending on severity)
Detection Challenge: Looks like measurement noise but synchronized across samples
```

#### **6. DESCALIB** (Multiplicative Error/Gain Error)
```
Scaling error: faulted = clean × scale_factor
Physics: Sensor gain error, transmitter calibration
Scale: 0.90-0.98 (gain reduction) or 1.02-1.10 (gain increase)
Detection Challenge: Proportional error - correlations may persist!
```

#### **7. HYSTERESIS** (Slow Response/Damping)
```
First-order lag filter: faulted(t) = α·faulted(t-1) + (1-α)·clean(t)
Physics: Slow-responding sensor, damped membrane, clogged gauge line
Lag Time: 5-30 minute response time (depending on severity)
Detection Challenge: Delayed response - out of phase with other sensors
```

---

## 3. Dataset Statistics

### 3.1 Distribution by Sensor

| Sensor | Count | Notes |
|--------|-------|-------|
| **PDG** | 210 | Bottom-hole pressure - HIGHEST PRIORITY. All 7 fault types injected |
| **TPT** | 120 | Tubing pressure - Secondary reference. Key for correlation detection |
| **W_lout** | 120 | Liquid production - Critical process measurement |
| **W_GL** | 90 | Gas lift input - Virtual/control measurement |
| **Ptop** | 60 | Surface pressure - Lower priority, use as correlation check |
| **TOTAL** | 600 | Selective injection strategy (not all combinations) |

### 3.2 Distribution by Fault Type

| Fault Type | Count | Why |
|------------|-------|-----|
| BIAS | 150 | **Most realistic** - common calibration issue |
| NOISE | 150 | **Very common** - instrumentation noise is ubiquitous |
| FREEZE | 90 | **Critical** - hard sensor failure |
| ZERO | 90 | **New type** - catastrophic failure |
| DRIFT | 60 | **Important** - aging/degradation |
| DESCALIB | 30 | **Subtle** - gain error is easy to miss |
| HYSTERESIS | 30 | **Interesting** - lag/damping effects |

### 3.3 Distribution by Severity

| Severity | Count | Characteristics |
|----------|-------|-----------------|
| MILD | 200 | σ=2%, rate=±0.05/h, barely detectable |
| MODERATE | 200 | σ=5%, rate=±0.15/h, clearly evident |
| SEVERE | 200 | σ=10%, rate=±0.30/h, obvious failure |

### 3.4 Distribution by Scenario

```
S0_Baseline       : 100 files (clean stable operation)
S1_ChokeStepClose :  60 files
S2_ChokeDrift     :  50 files
S3_GasliftStepOpen:  50 files
S4_GasliftDrift   :  50 files
S5_ReservoirDraw  :  50 files
S6_GasLiftControl :  50 files
S7_CombinedClosed :  50 files
S8_CombinedOpen   :  50 files
S9_Combined       :  50 files
S10_SummaryStats  :  100 files (statistical verification)
──────────────────────────────────
TOTAL             : 600 files
```

---

## 4. Using the Benchmark

### 4.1 Load and Explore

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

### 4.2 Access Metadata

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

### 4.3 Train/Test Split Strategies

#### **Strategy 1: Scenario-Based Split** (Recommended)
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

#### **Strategy 2: Random Split by Fault Type**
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

#### **Strategy 3: Sensor-Based Split**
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

## 5. Feature Engineering Examples

### 5.1 Extract Features for IC Training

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

### 5.2 Correlation Monitoring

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

### 5.3 Multivariate Distance Metrics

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

## 6. Visualization Guide

### 6.1 Pre-Generated Visualizations

All Phase 4 visualizations are in: `outputs_phase4/visualization_phase4/`

#### **Before/After Comparisons** (15 files)
- `comparison_S0_PDG_bias_mild.png`: Single fault example with residual plots
- Shows: (1) all sensors normalized, (2) clean vs faulted, (3) residual pattern, (4) distribution, (5) correlation impact

#### **Fault Signature Library** (7 files)
- `fault_signature_freeze.png` through `fault_signature_hysteresis.png`
- Each shows 3 examples (mild, moderate, severe)
- Visual training guide: "This is what each fault type looks like"

#### **Scenario Comparison** (1 file)
- `scenario_comparison_faults.png`: How different scenarios display faults

#### **Correlation Heatmaps** (1 file)
- `correlation_heatmaps.png`: Before/after correlation matrices

### 6.2 Create Custom Visualizations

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

## 7. Classification Task Definition

### 7.1 Multi-Class Problem

**Input**: Time-series measurements from 5 sensors (univariate or windowed)  
**Output**: Fault type classification  
**Classes**: 7 fault types + 1 "No Fault" class = 8 classes

```python
classes = {
    0: 'no_fault',
    1: 'freeze',
    2: 'zero',
    3: 'drift',
    4: 'bias',
    5: 'noise',
    6: 'descalib',
    7: 'hysteresis',
}
```

### 7.2 Difficulty Assessment

| Challenge | Difficulty | Why |
|-----------|-----------|-----|
| **Detect presence of fault** | ⭐⭐ Easy | Obvious when many sensors break correlation |
| **Classify fault type** | ⭐⭐⭐ Medium | Different types have distinct signatures |
| **BIAS vs NOISE** | ⭐⭐⭐⭐ Hard | Both additive, but BIAS is constant, NOISE is random |
| **DESCALIB** | ⭐⭐⭐⭐ Hard | Multiplicative - correlations partially preserved |
| **HYSTERESIS** | ⭐⭐⭐⭐ Hard | Delayed response - looks like legitimate lag |
| **Single severity** | ⭐ Easy | 3 different "intensities" clearly separated |

### 7.3 Expected IC Performance

Based on Phase 3 physics modeling:

| Metric | Expected Value | Notes |
|--------|---|---|
| **Overall Accuracy** | 75-85% | 600 files, multiclass, realistic faults |
| **Recall (No Fault)** | 90%+ | Easy to detect when correlations break |
| **Precision (Freeze)** | 95%+ | Extreme signature, easy to identify |
| **Most Confused With** | BIAS ↔ NOISE | Both additive, need temporal features |
| **Worst Performing** | DESCALIB | Correlations partially persisted |

---

## 8. Quick Start: End-to-End Example

```python
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# 1. Load all Phase 4 data
data_dir = Path('outputs_phase4/scenarios_with_sensor_faults')
all_files = list(data_dir.glob('*.csv'))

print(f"Loading {len(all_files)} files...")

# 2. Prepare dataset
X_list, y_list = [], []

for csv_file in all_files[:100]:  # Start with 100 for testing
    df = pd.read_csv(csv_file)
    
    # Select sensor columns (faulted versions)
    sensor_cols = [c for c in df.columns if 'faulted' in c]
    
    # Use 5-sample windows
    for i in range(5, len(df), 5):
        window = df.iloc[i-5:i][sensor_cols].values.flatten()
        X_list.append(window)
        y_list.append(df.iloc[i]['fault_active'])

X = np.array(X_list)
y = np.array(y_list)

print(f"Dataset shape: {X.shape}")
print(f"Fault distribution: {np.bincount(y)}")

# 3. Train/test split
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

# 4. Normalize
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# 5. Train simple classifier
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

# 6. Evaluate
y_pred = clf.predict(X_test)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# 7. Feature importance
feature_importance = pd.DataFrame({
    'feature_idx': range(len(clf.feature_importances_)),
    'importance': clf.feature_importances_
}).sort_values('importance', ascending=False)

print("\nTop 10 Important Features:")
print(feature_importance.head(10))
```

---

## 9. Known Limitations & Future Work

### 9.1 Current Limitations

1. **Single Fault Per File**: Each scenario has ONE faulted sensor. Real systems may have multiple simultaneous faults.

2. **Rectangular Fault Windows**: Faults start/stop abruptly. Real faults may have gradual onset/recovery.

3. **Physics Simplifications**: Fault models are deterministic. Real equipment failures may have stochastic components.

4. **Simulation-Only Data**: No real well data. IC trained here may not transfer to real wellhead equipment.

### 9.2 Recommended Extensions

- **Phase 5A**: Multiple simultaneous faults (2-3 sensors at once)
- **Phase 5B**: Intermittent faults (fault occurs/disappears randomly)
- **Phase 5C**: Real well data validation (transfer learning)
- **Phase 5D**: Time-varying sensor faults (faults get worse over time)

---

## 10. Citation & Reproducibility

### 10.1 Benchmark Citation

If you use this benchmark, please cite:

```bibtex
@dataset{PETROBRAS_Phase4_SensorFaults_2026,
  title = {Phase 4: Sensor Fault Injection Benchmark for Intelligent Confidence Indices},
  author = {PETROBRAS Energy Research Team},
  year = {2026},
  url = {https://your-repo-url/phase4/},
}
```

### 10.2 Reproduction Script

To regenerate Phase 4:

```bash
# Requires Phase 3 outputs in ./outputs_phase3/
python phase4_sensor_fault_injection.py

# Generates visualizations
python visualization_phase4.py

# Output files in ./outputs_phase4/
```

### 10.3 Version Information

```
Dataset Version: 1.0
Generation Date: 2026-03-30
Python Version: 3.13
Dependencies: pandas, numpy, matplotlib, seaborn, scipy, tqdm
```

---

## 11. Support & Troubleshooting

### Issue: "Missing 'time_h' column"
**Solution**: Ensure you're using Phase 4 CSV files from `outputs_phase4/scenarios_with_sensor_faults/`, not Phase 3 files.

### Issue: "Correlations don't change with fault"
**Solution**: You may be using the wrong column. Always use `*_faulted` columns for analysis, not `*_clean` columns.

### Issue: "Class imbalance (600 fault, 5400 no-fault samples)"
**Solution**: Use stratified k-fold cross-validation and consider SMOTE oversampling for minority classes.

### Issue: "Random Forest gets 99% accuracy"
**Solution**: Check if your train/test split leaks files from same scenario. Use scenario-based split, not random split.

---

## Appendix A: File Structure Reference

```
outputs_phase4/
│
├── scenarios_with_sensor_faults/           ← Main dataset
│   ├── S0_Baseline_PDG_bias_mild_100h48h.csv
│   ├── S0_Baseline_PDG_bias_moderate_100h48h.csv
│   ├── S0_Baseline_PDG_bias_severe_100h48h.csv
│   ├── S0_Baseline_PDG_descalib_mild_100h48h.csv
│   ├── ... (600 total)
│
├── fault_metadata/                         ← Metadata & definitions
│   ├── sensor_definitions.json             (Sensor configs)
│   ├── fault_type_definitions.json         (Fault physics equations)
│   ├── fault_injection_log.json            (All 600 parameters)
│   ├── combination_matrix.json             (Injection strategy)
│   └── phase4_summary.json                 (Statistics)
│
├── visualization_phase4/                   ← Reference visualizations
│   ├── comparison_S0_*.png                 (15 before/after plots)
│   ├── fault_signature_*.png               (7 signature libraries)
│   ├── scenario_comparison_faults.png
│   ├── correlation_heatmaps.png
│   └── ... (24 total PNG files)
│
└── README_PHASE4.md                        ← This file
```

---

**Last Updated**: March 30, 2026  
**Maintainer**: PETROBRAS Energy Research Team  
**Questions?** See PHASE4_PROPOSAL.md for detailed technical specifications.
