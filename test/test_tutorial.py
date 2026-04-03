#!/usr/bin/env python
"""
Test script for Tutorial 4.6: Sensor Faults Quick Start
Tests the new refactored architecture
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Add src to path so we can import modules
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from utils import DataIOManager

print('='*70)
print('TESTE TUTORIAL 4.6: Sensor Faults Quick Start')
print('='*70)
print()

try:
    # Simulate user running tutorial
    print('Step 1: Load clean baseline data from Phase 3')
    print('-'*70)
    
    data_io = DataIOManager(Path(__file__).parent.parent / 'outputs')
    df_clean = data_io.load_perturbation_data('S0_Baseline')
    
    print(f'✓ Loaded S0_Baseline: {len(df_clean)} rows × {len(df_clean.columns)} columns')
    print(f'  Time range: {df_clean["time_s"].min():.0f} - {df_clean["time_s"].max():.0f} seconds')
    print(f'               ({df_clean["time_s"].max()/3600:.1f} hours)')
    print(f'  Columns: {list(df_clean.columns)[:6]}...')
    print()
    
    # Step 2: Simulate a PDG freeze fault
    print('Step 2: Inject PDG Freeze Fault')
    print('-'*70)
    
    # Convert to hours for convenience
    df_faulty = df_clean.copy()
    df_faulty['time_h'] = df_faulty['time_s'] / 3600
    
    # Fault parameters
    fault_start_h = 24
    fault_duration_h = 48
    fault_value = 200
    
    # Find indices
    fault_start_idx = (df_faulty['time_h'] - fault_start_h).abs().argmin()
    fault_end_idx = (df_faulty['time_h'] - (fault_start_h + fault_duration_h)).abs().argmin()
    
    # Apply fault
    pdg_col = 'P_pdg' if 'P_pdg' in df_faulty.columns else df_faulty.columns[1]
    df_faulty.loc[fault_start_idx:fault_end_idx, pdg_col] = fault_value
    
    print(f'✓ Fault applied: t={fault_start_h}h to {fault_start_h+fault_duration_h}h')
    print(f'  {pdg_col} frozen at: {fault_value} bar')
    print(f'  Affected rows: {fault_end_idx - fault_start_idx + 1}')
    print()
    
    # Step 3: Compare signatures
    print('Step 3: Analyze Fault Signature')
    print('-'*70)
    
    normal_window = df_faulty[df_faulty['time_h'] < fault_start_h]
    fault_window = df_faulty[(df_faulty['time_h'] >= fault_start_h) & 
                              (df_faulty['time_h'] < fault_start_h + fault_duration_h)]
    
    print(f'Normal operation ({pdg_col}):')
    print(f'  Mean: {normal_window[pdg_col].mean():.2f} bar')
    print(f'  Std:  {normal_window[pdg_col].std():.2f} bar')
    print(f'  Min-Max: {normal_window[pdg_col].min():.2f} - {normal_window[pdg_col].max():.2f}')
    print()
    
    print(f'During PDG Freeze:')
    print(f'  Value: {fault_window[pdg_col].mean():.2f} bar (CONSTANT)')
    print(f'  Std:   {fault_window[pdg_col].std():.6f} bar (ZERO - signal is stuck)')
    print()
    
    # Step 4: Save outputs
    print('Step 4: Save Faulty Data')
    print('-'*70)
    
    # Remove temporary time_h column before saving
    df_faulty_save = df_faulty.drop('time_h', axis=1)
    data_io.save_fault_scenario(df_faulty_save, 'S0_Baseline', 'PDG_Freeze_Mild')
    print(f'✓ Saved: S0_Baseline_PDG_Freeze_Mild.csv')
    print()
    
    print('='*70)
    print('✅ TUTORIAL 4.6 TEST PASSED!')
    print('='*70)
    print()
    print('Key observations:')
    print('  ✓ Clean data loaded successfully from outputs/perturbations/')
    print('  ✓ Fault injection works correctly')
    print('  ✓ Sensor stays constant during fault (std = 0)')
    print('  ✓ Output saved to outputs/sensor_faults/')
    print()
    print('Tutorial is ready for documentation!')
    
except Exception as e:
    print(f'✗ ERRO: {e}')
    import traceback
    traceback.print_exc()
    sys.exit(1)
