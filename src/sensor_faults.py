"""
PHASE 4: SENSOR FAULTS FRAMEWORK
Sensor Fault Injection for FOWM Benchmark

This module provides classes and functions to inject realistic sensor faults
into clean Phase 3 process perturbation data. Enables IC techniques to learn
to distinguish process anomalies (Phase 3) from sensor failures (Phase 4).

Author: PETROBRAS Confiança em Sensores Project
Date: March 30, 2026
"""

import numpy as np
import pandas as pd
from typing import Dict, Tuple, List, Optional
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
import json


# ============================================================================
# ENUMERATION: Fault Types
# ============================================================================

class FaultType(Enum):
    """Enumeration of supported sensor fault types."""
    FREEZE = "freeze"           # Sensor stuck at arbitrary value
    ZERO = "zero"               # Sensor stuck at zero (signal loss)
    DRIFT = "drift"             # Linear time-varying bias
    BIAS = "bias"               # Constant additive offset
    NOISE = "noise"             # Random signal perturbation
    DESCALIB = "descalib"       # Multiplicative scaling error
    HYSTERESIS = "hysteresis"   # Rate-limiting / lag behavior


# ============================================================================
# DATACLASS: SensorDefinition
# ============================================================================

@dataclass
class SensorDefinition:
    """Metadata for a sensor/measurement point."""
    
    name: str                           # "PDG", "TPT", "Ptop", "Z", "W_GL"
    source_column: str                  # Column in Phase 3 CSV: "P_pdg_bar"
    units: str                          # "bar", "kg/s", "fraction"
    normal_baseline: float              # Typical operating value
    normal_range: Tuple[float, float]   # (min, max) expected range
    
    @property
    def magnitude_scale(self) -> float:
        """Return typical signal size for relative fault sizing."""
        return abs(self.normal_baseline) if self.normal_baseline != 0 else 1.0
    
    @property
    def range_span(self) -> float:
        """Return the range width for percentage calculations."""
        return abs(self.normal_range[1] - self.normal_range[0])
    
    def to_dict(self) -> Dict:
        """Serialize to dictionary."""
        return {
            "name": self.name,
            "source_column": self.source_column,
            "units": self.units,
            "normal_baseline": self.normal_baseline,
            "normal_range": list(self.normal_range),
            "magnitude_scale": self.magnitude_scale,
            "range_span": self.range_span
        }


# ============================================================================
# DATACLASS: FaultDefinition
# ============================================================================

@dataclass
class FaultDefinition:
    """Parameters for a specific fault injection."""
    
    sensor: SensorDefinition
    fault_type: FaultType
    onset_hour: float                   # When fault starts
    duration_hour: float                # How long it lasts
    severity: str = "moderate"          # "mild", "moderate", "severe"
    
    def get_parameters(self) -> Dict:
        """Return fault parameters based on type and severity."""
        params = {
            "onset_hour": self.onset_hour,
            "duration_hour": self.duration_hour,
            "onset_second": self.onset_hour * 3600,
            "duration_second": self.duration_hour * 3600,
            "severity": self.severity,
        }
        
        scale = self.sensor.magnitude_scale
        range_span = self.sensor.range_span
        
        if self.fault_type == FaultType.FREEZE:
            if self.severity == "mild":
                magnitude_percent = 0.02
            elif self.severity == "moderate":
                magnitude_percent = 0.05
            else:  # severe
                magnitude_percent = 0.10
            params["freeze_offset"] = magnitude_percent * range_span
            
        elif self.fault_type == FaultType.ZERO:
            params["zero_value"] = 0.0
            
        elif self.fault_type == FaultType.DRIFT:
            if self.severity == "mild":
                rate_unit_per_h = 0.05
            elif self.severity == "moderate":
                rate_unit_per_h = 0.15
            else:  # severe
                rate_unit_per_h = 0.30
            params["drift_rate"] = rate_unit_per_h
            
        elif self.fault_type == FaultType.BIAS:
            if self.severity == "mild":
                bias_percent = 0.01
            elif self.severity == "moderate":
                bias_percent = 0.03
            else:  # severe
                bias_percent = 0.05
            params["bias_offset"] = bias_percent * range_span
            
        elif self.fault_type == FaultType.NOISE:
            if self.severity == "mild":
                std_percent = 0.02
            elif self.severity == "moderate":
                std_percent = 0.05
            else:  # severe
                std_percent = 0.10
            params["noise_std"] = std_percent * scale
            
        elif self.fault_type == FaultType.DESCALIB:
            if self.severity == "mild":
                scale_factor = 0.98
            elif self.severity == "moderate":
                scale_factor = 0.95
            else:  # severe
                scale_factor = 0.90
            params["scale_factor"] = scale_factor
            
        elif self.fault_type == FaultType.HYSTERESIS:
            if self.severity == "mild":
                fc_hz = 0.01
            elif self.severity == "moderate":
                fc_hz = 0.005
            else:  # severe
                fc_hz = 0.001
            params["corner_frequency"] = fc_hz
        
        return params
    
    def get_metadata(self) -> Dict:
        """Return human-readable fault description."""
        fault_id = f"{self.sensor.name}_{self.fault_type.value.capitalize()}_{self.severity}_{int(self.onset_hour)}h{int(self.duration_hour)}h"
        
        return {
            "fault_id": fault_id,
            "sensor": self.sensor.name,
            "sensor_units": self.sensor.units,
            "fault_type": self.fault_type.value,
            "severity": self.severity,
            "onset_hour": self.onset_hour,
            "duration_hour": self.duration_hour,
            "parameters": self.get_parameters()
        }


# ============================================================================
# CLASS: SensorFaultInjector
# ============================================================================

class SensorFaultInjector:
    """Apply fault to clean time-series data."""
    
    def __init__(self, fault_def: FaultDefinition):
        """Initialize with fault definition."""
        self.fault = fault_def
        self.time_hours = None
        self.true_values = None
        self.params = fault_def.get_parameters()
        self.metadata = fault_def.get_metadata()
    
    def apply_to_timeseries(self, time_hours: np.ndarray, true_values: np.ndarray) -> np.ndarray:
        """
        Apply fault to clean signal.
        
        Parameters:
            time_hours: Time array in hours [hours]
            true_values: Clean signal values
            
        Returns:
            perturbed_values: Signal with injected fault
        """
        self.time_hours = time_hours
        self.true_values = true_values.copy()
        
        perturbed = self.true_values.copy()
        
        if self.fault.fault_type == FaultType.FREEZE:
            perturbed = self._apply_freeze()
        elif self.fault.fault_type == FaultType.ZERO:
            perturbed = self._apply_zero()
        elif self.fault.fault_type == FaultType.DRIFT:
            perturbed = self._apply_drift()
        elif self.fault.fault_type == FaultType.BIAS:
            perturbed = self._apply_bias()
        elif self.fault.fault_type == FaultType.NOISE:
            perturbed = self._apply_noise()
        elif self.fault.fault_type == FaultType.DESCALIB:
            perturbed = self._apply_descalibration()
        elif self.fault.fault_type == FaultType.HYSTERESIS:
            perturbed = self._apply_hysteresis()
        
        return perturbed
    
    def _apply_freeze(self) -> np.ndarray:
        """Sensor output stuck during [t_onset, t_end]."""
        onset = self.params["onset_second"]
        duration = self.params["duration_second"]
        end = onset + duration
        
        # Find frozen value: midpoint of fault window
        fault_start_idx = np.argmin(np.abs(self.time_hours * 3600 - onset))
        frozen_value = self.true_values[fault_start_idx]
        
        # Add random offset to frozen value for realism
        freeze_offset = self.params["freeze_offset"]
        frozen_value += np.random.uniform(-freeze_offset, freeze_offset)
        
        # Store metadata
        self.metadata["frozen_value"] = frozen_value
        
        # Create time mask
        time_seconds = self.time_hours * 3600
        mask = (time_seconds >= onset) & (time_seconds < end)
        
        result = self.true_values.copy()
        result[mask] = frozen_value
        
        return result
    
    def _apply_zero(self) -> np.ndarray:
        """Sensor output stuck at zero - signal loss."""
        onset = self.params["onset_second"]
        duration = self.params["duration_second"]
        end = onset + duration
        
        zero_value = self.params["zero_value"]
        
        # Create time mask
        time_seconds = self.time_hours * 3600
        mask = (time_seconds >= onset) & (time_seconds < end)
        
        result = self.true_values.copy()
        result[mask] = zero_value
        
        return result
    
    def _apply_drift(self) -> np.ndarray:
        """Linear increasing/decreasing bias."""
        onset = self.params["onset_second"]
        duration = self.params["duration_second"]
        end = onset + duration
        rate = self.params["drift_rate"]
        
        # Create bias array
        time_seconds = self.time_hours * 3600
        bias = np.zeros_like(time_seconds)
        
        # Calculate drift within fault window
        in_fault = (time_seconds >= onset) & (time_seconds < end)
        bias[in_fault] = rate * (time_seconds[in_fault] - onset) / 3600  # Convert back to hours
        
        # After fault ends, keep final drift value
        after_fault = time_seconds >= end
        if np.any(after_fault):
            final_drift = rate * duration
            bias[after_fault] = final_drift
        
        result = self.true_values + bias
        
        self.metadata["drift_rate_unit_per_h"] = rate
        self.metadata["total_drift_magnitude"] = rate * duration
        
        return result
    
    def _apply_bias(self) -> np.ndarray:
        """Constant additive error throughout fault window."""
        onset = self.params["onset_second"]
        duration = self.params["duration_second"]
        end = onset + duration
        offset = self.params["bias_offset"]
        
        # Create time mask
        time_seconds = self.time_hours * 3600
        mask = (time_seconds >= onset) & (time_seconds < end)
        
        result = self.true_values.copy()
        result[mask] += offset
        
        self.metadata["bias_offset"] = offset
        
        return result
    
    def _apply_noise(self) -> np.ndarray:
        """Additive random signal perturbation."""
        onset = self.params["onset_second"]
        duration = self.params["duration_second"]
        end = onset + duration
        std_dev = self.params["noise_std"]
        
        # Create time mask
        time_seconds = self.time_hours * 3600
        mask = (time_seconds >= onset) & (time_seconds < end)
        
        # Generate noise only where fault is active
        noise = np.zeros_like(self.true_values)
        noise[mask] = np.random.normal(0, std_dev, np.sum(mask))
        
        result = self.true_values + noise
        
        self.metadata["noise_std"] = std_dev
        
        return result
    
    def _apply_descalibration(self) -> np.ndarray:
        """Multiplicative scaling error."""
        onset = self.params["onset_second"]
        duration = self.params["duration_second"]
        end = onset + duration
        scale_factor = self.params["scale_factor"]
        
        # Create time mask
        time_seconds = self.time_hours * 3600
        mask = (time_seconds >= onset) & (time_seconds < end)
        
        result = self.true_values.copy()
        result[mask] *= scale_factor
        
        self.metadata["scale_factor"] = scale_factor
        self.metadata["gain_error_percent"] = (1.0 - scale_factor) * 100
        
        return result
    
    def _apply_hysteresis(self) -> np.ndarray:
        """Rate-limiting / first-order lag behavior."""
        onset = self.params["onset_second"]
        duration = self.params["duration_second"]
        end = onset + duration
        fc_hz = self.params["corner_frequency"]
        
        # Estimate sampling rate
        time_seconds = self.time_hours * 3600
        dt = np.mean(np.diff(time_seconds[time_seconds > 0]))
        
        # First-order lag coefficient
        alpha = np.exp(-2 * np.pi * fc_hz * dt)
        
        # Create time mask
        mask = (time_seconds >= onset) & (time_seconds < end)
        
        # Apply lag filter only during fault window
        result = self.true_values.copy()
        
        for i in range(1, len(result)):
            if mask[i]:
                result[i] = alpha * self.true_values[i] + (1 - alpha) * result[i - 1]
        
        self.metadata["corner_frequency_hz"] = fc_hz
        self.metadata["alpha"] = alpha
        
        return result
    
    def get_fault_signature(self) -> Dict:
        """Return fault injection metadata for analysis."""
        return self.metadata.copy()


# ============================================================================
# FUNCTION: Define Standard Sensors
# ============================================================================

def get_standard_sensors() -> Dict[str, SensorDefinition]:
    """
    Return dictionary of standard sensor definitions.
    
    Returns:
        Dict mapping sensor names to SensorDefinition objects
    """
    sensors = {
        "PDG": SensorDefinition(
            name="PDG",
            source_column="P_pdg_bar",
            units="bar",
            normal_baseline=198.5,
            normal_range=(150.0, 250.0)
        ),
        "TPT": SensorDefinition(
            name="TPT",
            source_column="P_rb_bar",
            units="bar",
            normal_baseline=190.2,
            normal_range=(150.0, 230.0)
        ),
        "Ptop": SensorDefinition(
            name="Ptop",
            source_column="P_rt_bar",
            units="bar",
            normal_baseline=189.8,
            normal_range=(150.0, 230.0)
        ),
        "W_lout": SensorDefinition(
            name="W_lout",
            source_column="W_lout_kg_s",
            units="kg/s",
            normal_baseline=205.0,
            normal_range=(0.0, 400.0)
        ),
        "W_GL": SensorDefinition(
            name="W_GL",
            source_column="W_gc_kg_s",  # Gas-lift injection rate (correct mapping)
            units="kg/s",
            normal_baseline=0.5,
            normal_range=(0.0, 5.0)
        )
    }
    return sensors


# ============================================================================
# FUNCTION: Get Fault Type Recommendations by Sensor
# ============================================================================

def get_fault_recommendations() -> Dict[str, List[FaultType]]:
    """
    Return recommended fault types for each sensor based on physical realism.
    
    Returns:
        Dict mapping sensor names to list of FaultTypes to inject
    """
    return {
        "PDG": [
            FaultType.FREEZE, FaultType.ZERO, FaultType.DRIFT,
            FaultType.BIAS, FaultType.NOISE, FaultType.DESCALIB, FaultType.HYSTERESIS
        ],
        "TPT": [
            FaultType.FREEZE, FaultType.ZERO,
            FaultType.BIAS, FaultType.NOISE
        ],
        "Ptop": [
            FaultType.BIAS, FaultType.NOISE
        ],
        "W_lout": [
            FaultType.FREEZE, FaultType.ZERO,
            FaultType.BIAS, FaultType.NOISE
        ],
        "W_GL": [
            FaultType.DRIFT, FaultType.BIAS, FaultType.NOISE
        ]
    }


# ============================================================================
# FUNCTION: Get Severity Levels
# ============================================================================

def get_severity_levels() -> List[str]:
    """Return standard severity levels."""
    return ["mild", "moderate", "severe"]


# ============================================================================
# FUNCTION: Check if Combination is Valid
# ============================================================================

def is_valid_combination(
    sensor_name: str,
    fault_type: FaultType,
    recommendations: Dict[str, List[FaultType]]
) -> bool:
    """
    Check if a sensor-fault combination is physically realistic.
    
    Parameters:
        sensor_name: Name of sensor
        fault_type: Type of fault
        recommendations: Dict from get_fault_recommendations()
        
    Returns:
        True if combination should be injected
    """
    if sensor_name not in recommendations:
        return False
    
    return fault_type in recommendations[sensor_name]


# ============================================================================
# END OF MODULE
# ============================================================================

if __name__ == "__main__":
    # Quick test
    print("Sensor Faults Framework loaded successfully")
    sensors = get_standard_sensors()
    print(f"Available sensors: {list(sensors.keys())}")
    print(f"Fault types: {[ft.value for ft in FaultType]}")
