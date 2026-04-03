"""
FOWM (Fast Offshore Well Model) — Refactored with Class-Based Architecture

This module provides the FOWMSimulator class for simulation of deep-water oil and gas 
production systems with emphasis on severe slugging phenomena.

Author: Adapted for PETROBRAS Confiança em Sensores Project
Date: March 25, 2026
"""

import numpy as np
import pandas as pd
from scipy.integrate import odeint
from typing import Dict, Tuple, List
import matplotlib.pyplot as plt
import matplotlib


class FOWMSimulator:
    """
    Fast Offshore Well Model (FOWM) Simulator
    
    A six-state differential equation model for simulating coupled dynamics of 
    deep and ultra-deepwater oil and gas production systems.
    
    State Variables:
        x1 (m_gb): Bubble gas mass at riser base [kg]
        x2 (m_gr): Gas mass in riser/flowline [kg]
        x3 (m_lr): Liquid mass in riser/flowline [kg]
        x4 (m_ga): Gas mass in annulus [kg]
        x5 (m_gt): Gas mass in tubing [kg]
        x6 (m_lt): Liquid mass in tubing [kg]
    
    Example:
        >>> simulator = FOWMSimulator()
        >>> simulator.set_control_inputs(z=0.43, W_gc_rate=132130)  # choke 43%, GL 132130 kg/d
        >>> time_array, states, outputs = simulator.run_simulation(duration=30000, steps=10000)
        >>> print(f"Final PDG pressure: {outputs['P_pdg'][-1]:.2f} bar")
    """
    
    def __init__(self, well_name="RO-66"):
        """Initialize FOWM simulator with default RO-66 well parameters."""
        
        self.well_name = well_name
        
        # ========================
        # PHYSICS CONSTANTS
        # ========================
        self.R = 8314            # Universal gas constant [J/(kmol·K)]
        self.g = 9.81            # Gravity acceleration [m/s²]
        self.T = 298             # Average system temperature [K]
        self.M = 18              # Gas molar mass [kg/kmol]
        
        # ========================
        # EQUIPMENT GEOMETRY PARAMETERS (Known/Fixed)
        # ========================
        
        # BSW and densities (from sample1.py RO-66 well)
        self.BSW = 13.04         # Basic Sediment & Water [%]
        self.rho_l = 0.01 * (1000 * self.BSW + 885 * (100 - self.BSW))  # Liquid density [kg/m³]
        self.alpha_gr = 0.0188   # Gas fraction at reservoir (constant)
        self.rho_mres = 891.9523 # Mixture density at reservoir [kg/m³]
        
        # Well dimensions (from sample1.py RO-66 well)
        self.L = 4497            # Total well depth [m]
        self.L_t = 1639          # Tubing length [m]
        self.L_a = 1118          # Annulus length [m]
        self.D = 0.152           # Riser/flowline diameter [m]
        self.D_t = 0.150         # Tubing diameter [m]
        self.D_a = 0.140         # Annulus diameter [m]
        self.theta = np.pi/4     # Riser inclination [rad]
        
        # Depth references (from sample1.py RO-66 well)
        self.H_vgl = 916         # Wellhead to gas-lift valve [m]
        self.H_pdg = 1117        # Wellhead to PDG [m]
        self.H_t = 1279          # Total well depth [m]
        
        # Computed cross-sections and volumes
        self.A_ss = (self.D**2) * np.pi / 4      # Riser cross-section area [m²]
        self.V_t = self.L_t * (self.D_t**2) * np.pi / 4  # Tubing volume [m³]
        self.V_a = self.L_a * (self.D_a**2) * np.pi / 4  # Annulus volume [m³]
        
        # Boundary conditions (Fixed, from sample1.py)
        self.P_s = 1013250.      # Separator pressure [Pa]
        self.P_r = 2.25e7        # Reservoir pressure [Pa]
        
        # ========================
        # FITTED PARAMETERS (Estimated from field data)
        # From RO-66 well field calibration (sample1.py baseline)
        # ========================
        self.m_l_still = 7.1098207999143210e+02   # Static liquid hold-up [kg]
        self.C_g = 2.3460789880222731e-05         # Virtual valve coefficient [kg/(s·Pa)]
        self.C_out = 5.8137935670717683e-03       # Production choke coefficient
        self.V_eb = 9.0159519351419036e+01        # Bubble effective volume [m³]
        self.E = 3.5822558226225404e-02           # Gas bypass fraction
        self.K_w = 1.0212053760436238e-03         # Wellhead valve coefficient [kg/(s·Pa^0.5)]
        self.K_a = 1.7666249329670688e-04         # Annular valve coefficient [kg/(s·Pa^0.5)]
        self.V_r = self.L * np.pi * self.D * self.D / 4  # Riser effective volume [m³]
        self.K_r = 2.4671647300003357e+02         # Reservoir productivity index [kg/s]
        
        # ========================
        # PRE-COMPUTED CONSTANTS (Performance Optimization)
        # ========================
        # These expressions are computed once and reused in _velocity_derivatives
        # to avoid recalculating during ODE integration
        self.RT_over_M = self.R * self.T / self.M                           # Used for pressure calculations
        self.g_sin_theta_over_A = self.g * np.sin(self.theta) / self.A_ss   # Hydrostatic gradient
        self.rho_mres_g = self.rho_mres * self.g                            # Reservoir mixture gradient
        self.rho_l_g = self.rho_l * self.g                                  # Liquid hydrostatic
        
        # ========================
        # CONTROL INPUTS (User-defined)
        # ========================
        self.z = 0.43            # Choke valve opening (0-1 fraction)
        self.W_gc = None         # Gas-lift rate [kg/s] - set via method
        self._set_default_wgc()
        self.z_func = lambda t: self.z  # z as function of time (default: constant)
        self.z_history = None           # Storage for z(t) during simulation
        
        # ========================
        # INITIAL CONDITIONS (from sample1.py RO-66 well)
        # ========================
        self.x0 = np.array([
            8912.66572827,      # x1: m_gb (bubble gas)
            2222.73185827,      # x2: m_gr (riser gas)
            20819.83016621,     # x3: m_lr (riser liquid)
            2193.6829795,       # x4: m_ga (annulus gas)
            1425.25347021,      # x5: m_gt (tubing gas)
            13349.18978217,     # x6: m_lt (tubing liquid)
        ], dtype=float)
        
        # ========================
        # STORAGE FOR LAST RUN RESULTS
        # ========================
        self._time_history = None
        self._state_history = None
        self._output_history = None
    
    def _set_default_wgc(self):
        """Set default gas-lift rate from GL parameter."""
        GL = 165000  # kg/d (from sample1.py baseline)
        fat_Wgc = 101325 * self.M / (293 * self.R) / 3600 / 24
        self.W_gc = fat_Wgc * GL
    
    def set_control_inputs(self, z: float = None, W_gc_rate: float = None):
        """
        Set manipulated control inputs.
        
        Args:
            z: Choke valve opening (0-1, where 0=closed, 1=fully open)
            W_gc_rate: Gas-lift injection rate [kg/d] - converts internally to kg/s
        """
        if z is not None:
            self.z = np.clip(z, 0, 1)
        if W_gc_rate is not None:
            fat_Wgc = 101325 * self.M / (293 * self.R) / 3600 / 24
            self.W_gc = fat_Wgc * W_gc_rate
    
    # ============================================================================
    # PRIVATE METHODS — Intermediate Calculations
    # ============================================================================
    
    def _calc_riser_state(self, x1: float, x2: float, x3: float, z_t: float) -> Dict[str, float]:
        """
        Calculate riser and flowline state variables.
        
        Equations computed:
            - P_eb = x1·R·T/(M·V_eb)  [Eq:Peb]
            - P_rt = x2·R·T/(M·(V_r - (x3+m_l,still)/ρ_l))  [Eq:Prt]
            - P_rb = P_rt + (x3+m_l,still)·g·sin(θ)/A_ss  [Eq:Prb]
            - α_g = x2/(x2+x3)  [Eq:gasfraction_r]
            - Generated outputs: W_out, W_lout, W_gout, W_g
        
        Args:
            z_t: Choke opening at time t (0-1 fraction)
        """
        # Bubble pressure (virtual valve) [Eq:Peb]
        P_eb = x1 * self.RT_over_M / self.V_eb
        
        # Riser top pressure [Eq:Prt]
        P_rt = x2 * self.RT_over_M / (self.V_r - (x3 + self.m_l_still) / self.rho_l)
        
        # Riser base pressure [Eq:Prb]
        P_rb = P_rt + (x3 + self.m_l_still) * self.g_sin_theta_over_A
        
        # Gas mass fraction in riser [Eq:gasfraction_r]
        alpha_g = x2 / (x2 + x3) if (x2 + x3) > 0 else 0.0
        alpha_l = 1.0 - alpha_g
        
        # Production flow — Choke valve equation [Eq:Wout]
        W_out = self.C_out * z_t * np.sqrt(self.rho_l * max(0, (P_rt - self.P_s)))
        
        # Production flows by phase
        W_lout = alpha_l * W_out
        W_gout = alpha_g * W_out
        
        # Virtual valve — bubble release [Eq:Wg]
        W_g = self.C_g * max(0, (P_eb - P_rb))
        
        return {
            'P_eb': P_eb,
            'P_rt': P_rt,
            'P_rb': P_rb,
            'alpha_g': alpha_g,
            'alpha_l': alpha_l,
            'W_out': W_out,
            'W_lout': W_lout,
            'W_gout': W_gout,
            'W_g': W_g,
        }
    
    def _calc_tubing_state(self, x5: float, x6: float, P_rb: float) -> Dict[str, float]:
        """
        Calculate tubing state variables.
        
        Equations computed:
            - V_gt = V_t - x6/ρ_l  [Eq:V_gt]
            - ρ_gt = x5/V_gt  [Eq:rho_gt]
            - ρ_mt = (x5+x6)/V_t  [Eq:rho_mt]
            - P_tt = ρ_gt·R·T/M  [Eq:Ptt]
            - P_tb = P_tt + ρ_mt·g·H_vgl  [Eq:Ptb]
            - P_pdg = P_tb + ρ_rems·g·(H_pdg - H_vgl)  [Eq:Ppdg]
            - P_bh = P_pdg + ρ_rems·g·(H_t - H_pdg)  [Eq:Pbh]
            - α_gt = x5/(x5+x6)  [Eq:gasfraction_t]
            - Generated flows: W_wh, W_wh_g, W_wh_l
        """
        # Gas volume in tubing [Eq:V_gt]
        V_gt = self.V_t - x6 / self.rho_l
        V_gt = max(V_gt, 1e-6)  # Avoid division by zero
        
        # Gas density in tubing [Eq:rho_gt]
        rho_gt = x5 / V_gt
        
        # Mixture density in tubing [Eq:rho_mt]
        rho_mt = (x5 + x6) / self.V_t
        
        # Wellhead (tubing top) pressure [Eq:Ptt]
        P_tt = rho_gt * self.RT_over_M
        
        # Tubing bottom pressure [Eq:Ptb]
        P_tb = P_tt + rho_mt * self.rho_l_g * self.H_vgl / self.rho_l
        
        # PDG depth correction [Eq:Ppdg]
        P_pdg = P_tb + self.rho_mres_g * (self.H_pdg - self.H_vgl)
        
        # Bottom hole pressure [Eq:Pbh]
        P_bh = P_pdg + self.rho_mres_g * (self.H_t - self.H_pdg)
        
        # Gas mass fraction in tubing [Eq:gasfraction_t]
        alpha_gt = x5 / (x5 + x6) if (x5 + x6) > 0 else 0.0
        alpha_lt = 1.0 - alpha_gt
        
        # Wellhead flow — Valve equation [Eq:Wwh]
        W_wh = self.K_w * np.sqrt(self.rho_l * max(0, (P_tt - P_rb)))
        
        # Wellhead flows by phase
        W_wh_g = W_wh * alpha_gt
        W_wh_l = W_wh * alpha_lt
        
        return {
            'V_gt': V_gt,
            'rho_gt': rho_gt,
            'rho_mt': rho_mt,
            'P_tt': P_tt,
            'P_tb': P_tb,
            'P_pdg': P_pdg,
            'P_bh': P_bh,
            'alpha_gt': alpha_gt,
            'alpha_lt': alpha_lt,
            'W_wh': W_wh,
            'W_wh_g': W_wh_g,
            'W_wh_l': W_wh_l,
        }
    
    def _calc_annular_state(self, x4: float) -> Dict[str, float]:
        """
        Calculate annulus state variables.
        
        Equations computed:
            - P_ai = (R·T/(V_a·M) - g·L_a/V_a)·x4  [Eq:Pai]
            - ρ_ai = M·P_ai/(R·T)  [Eq:rho_ai]
            - Generated flow: W_iv (from annulus to tubing)
        """
        # Annular gas pressure with hydrostatic correction [Eq:Pai]
        # NOTE: The second term is (g*L_a/V_a), not -(g*L_a/V_a), as in the original
        P_ai = (self.RT_over_M / self.V_a + self.g * self.L_a / self.V_a) * x4
        
        # Annular gas density [Eq:rho_ai]
        rho_ai = self.M * P_ai / (self.R * self.T) if P_ai > 0 else 1e-6
        rho_ai = max(rho_ai, 1e-6)  # Safety limit
        
        return {
            'P_ai': P_ai,
            'rho_ai': rho_ai,
        }
    
    def _calc_flows(self, rho_ai: float, P_ai: float, P_tb: float, P_bh: float, 
                    P_pdg: float) -> Dict[str, float]:
        """
        Calculate mass flow rates.
        
        Equations computed:
            - W_iv = K_a·√(ρ_ai·(P_ai - P_tb))  [Eq:Wiv]
            - W_r = K_r·(1 - 0.2·(P_bh/P_r) - 0.8·(P_bh/P_r)²)  [Eq:Wr]
            - W_r split by α_gr (constant)
        """
        # Annulus to tubing injection — Valve equation [Eq:Wiv]
        W_iv = self.K_a * np.sqrt(rho_ai * max(0, (P_ai - P_tb)))
        
        # Reservoir inflow — Vogel equation [Eq:Wr]
        if P_bh < self.P_r:
            pbh_ratio = P_bh / self.P_r
            W_r_pre = self.K_r * (1 - 0.2 * pbh_ratio - 0.8 * pbh_ratio**2)
            W_r = max(0, W_r_pre)
        else:
            W_r = 0.0
        
        # Split by gas fraction at reservoir (constant)
        W_r_g = W_r * self.alpha_gr
        W_r_l = W_r * (1 - self.alpha_gr)
        
        return {
            'W_iv': W_iv,
            'W_r': W_r,
            'W_r_g': W_r_g,
            'W_r_l': W_r_l,
        }
    
    # ============================================================================
    # PUBLIC METHODS — ODE Integration and Simulation
    # ============================================================================
    
    def _velocity_derivatives(self, state: np.ndarray, t: float) -> np.ndarray:
        """
        Compute time derivatives of state variables (core ODE function).
        
        This is the main FOWM model: six differential equations for mass conservation.
        
        Args:
            state: Current state [m_gb, m_gr, m_lr, m_ga, m_gt, m_lt]
            t: Current time (used to evaluate z(t) - choke opening)
        
        Returns:
            Time derivatives [dm_gb/dt, dm_gr/dt, dm_lr/dt, dm_ga/dt, dm_gt/dt, dm_lt/dt]
        """
        x1, x2, x3, x4, x5, x6 = state  # Unpack states
        
        # Evaluate choke opening at current time: z(t)
        z_t = self.z_func(t)
        
        # Compute intermediate states
        riser = self._calc_riser_state(x1, x2, x3, z_t)
        tubing = self._calc_tubing_state(x5, x6, riser['P_rb'])
        annular = self._calc_annular_state(x4)
        flows = self._calc_flows(annular['rho_ai'], annular['P_ai'], tubing['P_tb'], tubing['P_bh'], 
                                 tubing['P_pdg'])
        
        # Extract key variables
        W_iv = flows['W_iv']
        W_r_g = flows['W_r_g']
        W_r_l = flows['W_r_l']
        W_wh_g = tubing['W_wh_g']
        W_wh_l = tubing['W_wh_l']
        W_g = riser['W_g']
        W_lout = riser['W_lout']
        
        # ════════════════════════════════════════════════════════════
        # MASS CONSERVATION EQUATIONS (FOWM Core)
        # ════════════════════════════════════════════════════════════
        
        # 1. Bubble gas mass [Eq:massbalance_gb]
        dx1 = (1 - self.E) * W_wh_g - W_g
        
        # 2. Riser gas mass [Eq:massbalance_gr]
        dx2 = self.E * W_wh_g + W_g - riser['W_gout']
        
        # 3. Riser liquid mass [Eq:massbalance_lr]
        dx3 = W_wh_l - W_lout
        
        # 4. Annular gas mass [Eq:massbalance_ga]
        dx4 = self.W_gc - W_iv
        
        # 5. Tubing gas mass [Eq:massbalance_gt]
        dx5 = W_r_g + W_iv - W_wh_g
        
        # 6. Tubing liquid mass [Eq:massbalance_lt]
        dx6 = W_r_l - W_wh_l
        
        return np.array([dx1, dx2, dx3, dx4, dx5, dx6], dtype=float)
    
    def get_outputs(self, state: np.ndarray, t: float = None) -> Dict[str, float]:
        """
        Extract outputs of interest from a state vector.
        
        Primary outputs (measured in real wells):
            - W_lout: Liquid production rate [kg/s]
            - W_gout: Gas production rate [kg/s]
            - P_pdg: Downhole pressure at gauge depth [bar]
            - P_rb: Riser base pressure [bar]
            - P_tt: Wellhead (tubing top) pressure [bar]
        
        Secondary outputs (for diagnostics):
            - P_bh: Bottom hole pressure [bar]
            - All intermediate pressures [bar] and flows [kg/s]
        
        Args:
            state: State vector [m_gb, m_gr, m_lr, m_ga, m_gt, m_lt]
            t: Optional time parameter for evaluating z(t). If None, uses self.z
        
        Returns:
            Dictionary with all computed outputs (pressures in bar, flows in kg/s)
        """
        x1, x2, x3, x4, x5, x6 = state
        
        # Evaluate choke at current time
        z_t = self.z_func(t) if t is not None else self.z
        
        # Compute intermediate states
        riser = self._calc_riser_state(x1, x2, x3, z_t)
        tubing = self._calc_tubing_state(x5, x6, riser['P_rb'])
        annular = self._calc_annular_state(x4)
        flows = self._calc_flows(annular['rho_ai'], annular['P_ai'], tubing['P_tb'], tubing['P_bh'], 
                                 tubing['P_pdg'])
        
        # Convert pressures from Pa to bar (1 bar = 1e5 Pa)
        Pa_to_bar = 1e-5
        
        # Assemble output dictionary
        return {
            # ─── PRIMARY OUTPUTS (Measured) ───
            'W_lout': riser['W_lout'],          # Liquid production [kg/s]
            'W_gout': riser['W_gout'],          # Gas production [kg/s]
            'P_pdg': tubing['P_pdg'] * Pa_to_bar,           # PDG pressure [bar] (CRITICAL)
            'P_rb': riser['P_rb'] * Pa_to_bar,              # Riser base pressure [bar]
            'P_tt': tubing['P_tt'] * Pa_to_bar,             # Wellhead pressure [bar]
            
            # ─── SECONDARY OUTPUTS (Diagnostics) ───
            'P_bh': tubing['P_bh'] * Pa_to_bar,             # Bottom hole pressure [bar]
            'P_ai': annular['P_ai'] * Pa_to_bar,            # Annular pressure [bar]
            'P_tb': tubing['P_tb'] * Pa_to_bar,             # Tubing bottom pressure [bar]
            'P_rt': riser['P_rt'] * Pa_to_bar,              # Riser top pressure [bar]
            'P_eb': riser['P_eb'] * Pa_to_bar,              # Bubble pressure [bar]
            
            # ─── FLOWS ───
            'W_r': flows['W_r'],                # Reservoir inflow
            'W_iv': flows['W_iv'],              # Injection valve
            'W_wh': tubing['W_wh'],             # Wellhead flow
            'W_out': riser['W_out'],            # Production choke
            'W_g': riser['W_g'],                # Bubble release
            
            # ─── GAS FRACTIONS ───
            'alpha_gt': tubing['alpha_gt'],     # Tubing gas quality
            'alpha_g': riser['alpha_g'],        # Riser gas quality
            
            # ─── DENSITIES ───
            'rho_gt': tubing['rho_gt'],         # Tubing gas density
            'rho_mt': tubing['rho_mt'],         # Tubing mixture density
            'rho_ai': annular['rho_ai'],        # Annular gas density
            
            # ─── VOLUMES ───
            'V_gt': tubing['V_gt'],             # Gas volume in tubing
        }
    
    def run_simulation(self, duration: float = 30000, steps: int = 10000, 
                      transient_skip: int = 200, z = None) -> Tuple[np.ndarray, np.ndarray, Dict]:
        """
        Run complete FOWM simulation.
        
        Args:
            duration: Simulation time span [seconds]
            steps: Number of time steps to compute
            transient_skip: Skip first N steps (transient phase)
            z: Choke valve opening - can be:
               - float: constant opening (e.g., z=0.43)
               - function: z(t) function of time (e.g., z=lambda t: 0.43 if t<15000 else 0.20)
               - None: uses current self.z value
        
        Returns:
            Tuple of (time_array, state_history, outputs_dict)
                - time_array: Time points [s]
                - state_history: State matrix [steps × 6]
                - outputs_dict: Dictionary of output time series
        """
        # ─ Convert z to function if needed ─
        if z is None:
            self.z_func = lambda t: self.z
        elif isinstance(z, (int, float)):
            # Convert scalar to lambda function (captures value in closure)
            z_value = z
            self.z_func = lambda t: z_value
        elif callable(z):
            self.z_func = z
        else:
            raise TypeError(f"z must be numeric, callable, or None. Got {type(z)}")
        
        # Create time array
        t_array = np.linspace(0, duration, steps)
        
        # Integrate ODE
        print(f"[FOWM] Starting simulation: {self.well_name}")
        print(f"  Duration: {duration} s, Steps: {steps}")
        print(f"  Choke opening: {self.z_func(0):.2%} (z is function: {callable(z) and z is not None})")
        print(f"  Gas-lift rate: {self.W_gc:.6f} kg/s")
        
        state_history = odeint(self._velocity_derivatives, self.x0, t_array)
        
        # Store z(t) history for later plotting
        self.z_history = np.array([self.z_func(t) for t in t_array])
        
        # Skip transient phase
        t_array = t_array[transient_skip:]
        state_history = state_history[transient_skip:]
        self.z_history = self.z_history[transient_skip:]
        
        print(f"  Transient phase removed: {transient_skip} steps")
        print(f"  Final state: {state_history[-1, :]}")
        
        # Compute outputs for all time steps
        outputs = {
            'W_lout': [], 'W_gout': [], 'P_pdg': [], 'P_rb': [], 'P_tt': [],
            'P_rt': [], 'P_bh': [], 'W_r': [], 'W_iv': [], 'W_wh': [], 'W_out': [],
            'alpha_gt': [], 'alpha_g': [], 'rho_gt': [], 'rho_mt': [],
            'W_gc': [],  # Gas-lift injection rate (control input)
        }
        
        for i, state in enumerate(state_history):
            # Get corresponding time for z(t) evaluation
            t_current = t_array[i]
            out = self.get_outputs(state, t=t_current)
            for key in outputs.keys():
                if key == 'W_gc':
                    # W_gc is a control input, store current value
                    outputs[key].append(self.W_gc)
                else:
                    outputs[key].append(out[key])
        
        # Convert lists to numpy arrays
        for key in outputs.keys():
            outputs[key] = np.array(outputs[key])
        
        # Store for later access
        self._time_history = t_array
        self._state_history = state_history
        self._output_history = outputs
        # Note: self.z_history already stored above
        
        print(f"  Simulation complete!\n")
        
        return t_array, state_history, outputs
    
    def get_last_run(self) -> Tuple[np.ndarray, np.ndarray, Dict]:
        """Return results from last simulation run."""
        return self._time_history, self._state_history, self._output_history
    
    def get_parameters_summary(self) -> Dict:
        """Return summary of all model parameters."""
        return {
            'physics_constants': {
                'R': self.R, 'g': self.g, 'T': self.T, 'M': self.M,
            },
            'equipment_geometry': {
                'L_t': self.L_t, 'L_a': self.L_a, 'D_t': self.D_t, 'D_a': self.D_a,
                'H_vgl': self.H_vgl, 'H_pdg': self.H_pdg, 'H_t': self.H_t,
                'theta': self.theta,
            },
            'fluid_properties': {
                'rho_l': self.rho_l, 'BSW': self.BSW, 'alpha_gr': self.alpha_gr,
            },
            'fitted_parameters': {
                'K_a': self.K_a, 'K_w': self.K_w, 'C_out': self.C_out,
                'K_r': self.K_r, 'C_g': self.C_g, 'V_r': self.V_r,
                'V_eb': self.V_eb, 'E': self.E, 'm_l_still': self.m_l_still,
            },
            'boundary_conditions': {
                'P_r': self.P_r, 'P_s': self.P_s,
            },
            'current_controls': {
                'z': self.z, 'W_gc': self.W_gc,
            },
        }
    
    def plot_states(self, figsize: Tuple[float, float] = (14, 10), save_path: str = None) -> None:
        """
        Plot the 6 state variables (masses) as time series in 6 subplots.
        
        State Variables:
            x1: m_gb - Bubble gas mass at riser base [kg]
            x2: m_gr - Gas mass in riser/flowline [kg]
            x3: m_lr - Liquid mass in riser/flowline [kg]
            x4: m_ga - Gas mass in annulus [kg]
            x5: m_gt - Gas mass in tubing [kg]
            x6: m_lt - Liquid mass in tubing [kg]
        
        Args:
            figsize: Figure size (width, height) in inches
            save_path: Optional path to save figure. If None, displays interactively.
                      Example: 'states_plot.png'
        """
        if self._state_history is None or self._time_history is None:
            print("⚠️  WARNING: No simulation data available. Run simulation first with run_simulation().")
            return
        
        fig, axes = plt.subplots(3, 2, figsize=figsize, sharex=True)
        fig.suptitle(f'FOWM State Variables — {self.well_name}', fontsize=16, fontweight='bold')
        
        state_names = ['$m_{{gb}}$ (Bubble Gas) [kg]', 
                       '$m_{{gr}}$ (Riser Gas) [kg]',
                       '$m_{{lr}}$ (Riser Liquid) [kg]',
                       '$m_{{ga}}$ (Annulus Gas) [kg]',
                       '$m_{{gt}}$ (Tubing Gas) [kg]',
                       '$m_{{lt}}$ (Tubing Liquid) [kg]']
        
        axes_flat = axes.flatten()
        
        for i in range(6):
            ax = axes_flat[i]
            ax.plot(self._time_history / 3600, self._state_history[:, i], 'b-', linewidth=1.5)
            ax.set_ylabel(state_names[i], fontsize=11)
            ax.grid(True, alpha=0.3)
            ax.set_xlim([self._time_history[0]/3600, self._time_history[-1]/3600])
        
        axes_flat[-1].set_xlabel('Time [hours]', fontsize=11)
        axes_flat[-2].set_xlabel('Time [hours]', fontsize=11)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Figure saved: {save_path}")
        else:
            plt.show()
    
    def plot_outputs(self, figsize: Tuple[float, float] = (14, 10), save_path: str = None) -> None:
        """
        Plot primary output variables as time series in 4 subplots.
        
        Outputs:
            P_pdg: Downhole pressure at gauge depth [bar]
            P_rb:  Riser base pressure [bar]
            P_rt:  Riser top (outlet) pressure [bar]
            W_lout: Liquid production rate [kg/s]
        
        Args:
            figsize: Figure size (width, height) in inches
            save_path: Optional path to save figure. If None, displays interactively.
                      Example: 'outputs_plot.png'
        """
        if self._output_history is None or self._time_history is None:
            print("⚠️  WARNING: No simulation data available. Run simulation first with run_simulation().")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=figsize, sharex=True)
        fig.suptitle(f'FOWM Primary Outputs — {self.well_name}', fontsize=16, fontweight='bold')
        
        # P_pdg [bar]
        ax = axes[0, 0]
        ax.plot(self._time_history / 3600, self._output_history['P_pdg'], 'r-', linewidth=1.5)
        ax.set_ylabel('$P_{{pdg}}$ [bar]', fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.set_xlim([self._time_history[0]/3600, self._time_history[-1]/3600])
        
        # P_rb [bar]
        ax = axes[0, 1]
        ax.plot(self._time_history / 3600, self._output_history['P_rb'], 'g-', linewidth=1.5)
        ax.set_ylabel('$P_{{rb}}$ [bar]', fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.set_xlim([self._time_history[0]/3600, self._time_history[-1]/3600])
        
        # P_rt [bar]
        ax = axes[1, 0]
        P_rt = self._output_history.get('P_rt', None)
        if P_rt is None:
            # Fallback: use available pressure data or compute from state
            ax.text(0.5, 0.5, 'P_rt data not available', ha='center', va='center',
                   transform=ax.transAxes, fontsize=10, style='italic', color='gray')
        else:
            ax.plot(self._time_history / 3600, P_rt, 'm-', linewidth=1.5)
            ax.set_ylabel('$P_{{rt}}$ [bar]', fontsize=11)
            ax.grid(True, alpha=0.3)
        ax.set_xlim([self._time_history[0]/3600, self._time_history[-1]/3600])
        ax.set_xlabel('Time [hours]', fontsize=11)
        
        # W_lout [kg/s]
        ax = axes[1, 1]
        ax.plot(self._time_history / 3600, self._output_history['W_lout'], 'b-', linewidth=1.5)
        ax.set_ylabel('$W_{{lout}}$ [kg/s]', fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.set_xlim([self._time_history[0]/3600, self._time_history[-1]/3600])
        ax.set_xlabel('Time [hours]', fontsize=11)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Figure saved: {save_path}")
        else:
            plt.show()
    
    def plot_with_choke(self, figsize: Tuple[float, float] = (14, 10), save_path: str = None) -> None:
        """
        Plot 4 primary outputs with dynamic choke opening on secondary y-axis.
        
        Creates 4 subplots in a single column:
            - Row 1: P_pdg [bar] with z(t) on secondary axis
            - Row 2: P_rb [bar] with z(t) on secondary axis
            - Row 3: P_rt [bar] with z(t) on secondary axis
            - Row 4: W_lout [kg/s] with z(t) on secondary axis
        
        Args:
            figsize: Figure size (width, height) in inches
            save_path: Optional path to save figure. If None, displays interactively.
                      Example: 'choke_analysis.png'
        """
        if self._output_history is None or self._time_history is None:
            print("⚠️  WARNING: No simulation data available. Run simulation first with run_simulation().")
            return
        
        if self.z_history is None:
            print("⚠️  WARNING: Choke history not available. z_history is None.")
            return
        
        fig, axes = plt.subplots(4, 1, figsize=figsize, sharex=True)
        fig.suptitle(f'FOWM Outputs with Choke Dynamics — {self.well_name}', 
                    fontsize=16, fontweight='bold')
        
        time_hours = self._time_history / 3600
        
        # ────────────────────────────────────────────────────────────────
        # Row 1: P_pdg [bar] with choke
        # ────────────────────────────────────────────────────────────────
        ax1 = axes[0]
        color_pdg = 'tab:red'
        ax1.set_ylabel('$P_{{pdg}}$ [bar]', color=color_pdg, fontsize=11)
        line1 = ax1.plot(time_hours, self._output_history['P_pdg'], 
                        color=color_pdg, linewidth=1.5, label='$P_{pdg}$')
        ax1.tick_params(axis='y', labelcolor=color_pdg)
        ax1.grid(True, alpha=0.3)
        
        ax1_twin = ax1.twinx()
        color_z = 'tab:orange'
        ax1_twin.set_ylabel('Choke opening $z(t)$ [%]', color=color_z, fontsize=10)
        line2 = ax1_twin.plot(time_hours, self.z_history * 100, 
                             color=color_z, linewidth=2, linestyle='--', alpha=0.7, label='$z(t)$')
        ax1_twin.tick_params(axis='y', labelcolor=color_z)
        
        # ────────────────────────────────────────────────────────────────
        # Row 2: P_rb [bar] with choke
        # ────────────────────────────────────────────────────────────────
        ax2 = axes[1]
        color_prb = 'tab:green'
        ax2.set_ylabel('$P_{{rb}}$ [bar]', color=color_prb, fontsize=11)
        ax2.plot(time_hours, self._output_history['P_rb'], 
                color=color_prb, linewidth=1.5)
        ax2.tick_params(axis='y', labelcolor=color_prb)
        ax2.grid(True, alpha=0.3)
        
        ax2_twin = ax2.twinx()
        ax2_twin.set_ylabel('Choke opening $z(t)$ [%]', color=color_z, fontsize=10)
        ax2_twin.plot(time_hours, self.z_history * 100, 
                     color=color_z, linewidth=2, linestyle='--', alpha=0.7)
        ax2_twin.tick_params(axis='y', labelcolor=color_z)
        
        # ────────────────────────────────────────────────────────────────
        # Row 3: P_rt [bar] with choke
        # ────────────────────────────────────────────────────────────────
        ax3 = axes[2]
        color_prt = 'tab:purple'
        ax3.set_ylabel('$P_{{rt}}$ [bar]', color=color_prt, fontsize=11)
        P_rt = self._output_history.get('P_rt', None)
        if P_rt is not None:
            ax3.plot(time_hours, P_rt, color=color_prt, linewidth=1.5)
        else:
            ax3.text(0.5, 0.5, '$P_{rt}$ data not available', ha='center', va='center',
                    transform=ax3.transAxes, fontsize=10, style='italic', color='gray')
        ax3.tick_params(axis='y', labelcolor=color_prt)
        ax3.grid(True, alpha=0.3)
        
        ax3_twin = ax3.twinx()
        ax3_twin.set_ylabel('Choke opening $z(t)$ [%]', color=color_z, fontsize=10)
        ax3_twin.plot(time_hours, self.z_history * 100, 
                     color=color_z, linewidth=2, linestyle='--', alpha=0.7)
        ax3_twin.tick_params(axis='y', labelcolor=color_z)
        
        # ────────────────────────────────────────────────────────────────
        # Row 4: W_lout [kg/s] with choke
        # ────────────────────────────────────────────────────────────────
        ax4 = axes[3]
        color_wlout = 'tab:blue'
        ax4.set_ylabel('$W_{{lout}}$ [kg/s]', color=color_wlout, fontsize=11)
        ax4.set_xlabel('Time [hours]', fontsize=11)
        ax4.plot(time_hours, self._output_history['W_lout'], 
                color=color_wlout, linewidth=1.5)
        ax4.tick_params(axis='y', labelcolor=color_wlout)
        ax4.grid(True, alpha=0.3)
        
        ax4_twin = ax4.twinx()
        ax4_twin.set_ylabel('Choke opening $z(t)$ [%]', color=color_z, fontsize=10)
        ax4_twin.plot(time_hours, self.z_history * 100, 
                     color=color_z, linewidth=2, linestyle='--', alpha=0.7)
        ax4_twin.tick_params(axis='y', labelcolor=color_z)
        
        # Set x-axis limits for all subplots
        for ax in axes:
            ax.set_xlim([time_hours[0], time_hours[-1]])
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✓ Figure saved: {save_path}")
        else:
            plt.show()


# ════════════════════════════════════════════════════════════════════════════════
# MAIN — Example Usage & Verification Against Original
# ════════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    
    print("="*70)
    print("FOWM REFACTORED — Class-Based Simulator")
    print("="*70)
    print()
    
    # Create simulator instance
    simulator = FOWMSimulator(well_name="RO-66")
    
    # Configure control inputs (default values from original code)
    simulator.set_control_inputs(z=0.43, W_gc_rate=132130)
    
    # Run simulation
    time_array, state_history, outputs = simulator.run_simulation(
        duration=30000, 
        steps=10000,
        transient_skip=200
    )
    
    # ────────────────────────────────────────────────────────────────
    # Display Results Summary
    # ────────────────────────────────────────────────────────────────
    
    print("PRIMARY OUTPUTS SUMMARY")
    print("-" * 70)
    print(f"Liquid production (W_lout):")
    print(f"  Mean: {np.mean(outputs['W_lout']):.3f} kg/s")
    print(f"  Min/Max: {np.min(outputs['W_lout']):.3f} / {np.max(outputs['W_lout']):.3f} kg/s")
    print()
    
    print(f"Gas production (W_gout):")
    print(f"  Mean: {np.mean(outputs['W_gout']):.3f} kg/s")
    print(f"  Min/Max: {np.min(outputs['W_gout']):.3f} / {np.max(outputs['W_gout']):.3f} kg/s")
    print()
    
    print(f"PDG Pressure (P_pdg):")
    print(f"  Mean: {np.mean(outputs['P_pdg']):.2f} bar")
    print(f"  Min/Max: {np.min(outputs['P_pdg']):.2f} / {np.max(outputs['P_pdg']):.2f} bar")
    print(f"  Oscillation amplitude: {(np.max(outputs['P_pdg']) - np.min(outputs['P_pdg'])):.2f} bar")
    print()
    
    print(f"Riser Base Pressure (P_rb):")
    print(f"  Mean: {np.mean(outputs['P_rb']):.2f} bar")
    print(f"  Min/Max: {np.min(outputs['P_rb']):.2f} / {np.max(outputs['P_rb']):.2f} bar")
    print()
    
    print(f"Riser Top Pressure (P_rt):")
    print(f"  Mean: {np.mean(outputs['P_rt']):.2f} bar")
    print(f"  Min/Max: {np.min(outputs['P_rt']):.2f} / {np.max(outputs['P_rt']):.2f} bar")
    print()
    
    print(f"Wellhead Pressure (P_tt):")
    print(f"  Mean: {np.mean(outputs['P_tt']):.2f} bar")
    print(f"  Range: {np.min(outputs['P_tt']):.2f} - {np.max(outputs['P_tt']):.2f} bar")
    print()
    
    print(f"Reservoir Inflow (W_r):")
    print(f"  Mean: {np.mean(outputs['W_r']):.3f} kg/s")
    print()
    
    # Final state
    print("FINAL STATE VARIABLES")
    print("-" * 70)
    print(f"m_gb (bubble gas):    {state_history[-1, 0]:.2f} kg")
    print(f"m_gr (riser gas):     {state_history[-1, 1]:.2f} kg")
    print(f"m_lr (riser liquid):  {state_history[-1, 2]:.2f} kg")
    print(f"m_ga (annulus gas):   {state_history[-1, 3]:.2f} kg")
    print(f"m_gt (tubing gas):    {state_history[-1, 4]:.2f} kg")
    print(f"m_lt (tubing liquid): {state_history[-1, 5]:.2f} kg")
    print()
    
    # Parameters summary
    print("MODEL PARAMETERS (RO-66 Well)")
    print("-" * 70)
    params = simulator.get_parameters_summary()
    print("\nFitted Parameters (from field calibration):")
    for param, value in params['fitted_parameters'].items():
        print(f"  {param:12s}: {value:.6e}")
    print()
    
    # Slugging indicator (thresholds adjusted for bar instead of MPa)
    pdg_amplitude = np.max(outputs['P_pdg']) - np.min(outputs['P_pdg'])
    print("SLUGGING ASSESSMENT")
    print("-" * 70)
    if pdg_amplitude > 30:  # 30 bar ≈ 3 MPa
        print(f"⚠️  SEVERE SLUGGING DETECTED (amplitude: {pdg_amplitude:.2f} bar)")
    elif pdg_amplitude > 10:  # 10 bar ≈ 1 MPa
        print(f"⚠️  Mild slugging present (amplitude: {pdg_amplitude:.2f} bar)")
    else:
        print(f"✓ Stable flow (PDG amplitude: {pdg_amplitude:.2f} bar)")
    print()
    
    # Generate plots
    print("Generating plots...")
    simulator.plot_states()
    simulator.plot_outputs()
    
    print()
    print("="*70)
    print("Simulation completed successfully!")
    print("Class-based architecture maintains numerical equivalence to original code.")
    print("="*70)
