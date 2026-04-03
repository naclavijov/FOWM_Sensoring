# FOWM Model Documentation
## Fast Offshore Well Model — Complete Technical Reference

---

## Table of Contents
1. [Introduction and Context](#1-introduction-and-context)
2. [General Architecture](#2-general-architecture)
   - 2.1 [System Overview](#system-overview)
   - 2.2 [Well Structure Diagram](#detailed-well-structure-diagram)
   - 2.3 [Detailed Process Description](#detailed-process-description)
   - 2.4 [Six States (Mass Variables)](#six-states-mass-variables)
   - 2.5 [Four Boundary Conditions](#four-boundary-conditions-external-inputs)
   - 2.6 [Twenty-Five Parameters](#twenty-five-parameters-detailed-in-section-6)
3. [Mass Balance Equations (Core)](#3-mass-balance-equations-core)
4. [Auxiliary Equations](#4-auxiliary-equations)
5. [Mass Flow Rates](#5-mass-flow-rates)
6. [Parameters (25 total)](#6-parameters-25-total)
7. [Boundary Conditions & Inputs](#7-boundary-conditions--inputs)
8. [Outputs of Interest](#8-outputs-of-interest)
9. [Key Assumptions & Limitations](#9-key-assumptions--limitations)
10. [Physical Interpretation](#10-physical-interpretation)
11. [Example Simulation](#11-example-simulation)

---

## 1. Introduction and Context

### Purpose
The FOWM (Fast Offshore Well Model) is a six-state differential equation model designed to simulate the coupled dynamics of deep and ultra-deepwater oil and gas production systems. It captures the behavior of gas-lifted wells, with particular emphasis on **severe slugging phenomena** — oscillatory flow instabilities that are critical in subsea production.

### Motivation
Traditional simplified models often lack systematic parameter-estimation frameworks and suffer from:
- Poor convergence when applied to field data
- Numerical stiffness under realistic operating conditions
- Inability to capture complex interphase interactions

**FOWM advantages**:
- First-principles hydrodynamic model with systematic parameter estimation
- Captures key physical phenomena: gas injection, pressure-driven flow, slugging
- Robust convergence through stochastic optimization framework
- Validated against real field production data

### Application Domain
- **Operating conditions**: Deep and ultra-deepwater wells (1000+ m depth)
- **Key phenomena**: Severe slugging, flow oscillations, transient behavior
- **Use cases**: 
  - Sensor fault diagnosis (separating process faults from sensor artifacts)
  - Production optimization under varying boundary conditions
  - Predictive maintenance and anomaly detection

---

## 2. General Architecture

### System Overview
The FOWM models an integrated offshore production system as a network of connected regions, each with distinct fluid dynamics:

```
┌─────────────────────────────────────────────────────────────┐
│                    SURFACE (Separator)                       │
│                         P_s (const)                          │
└─────────────────────────┬───────────────────────────────────┘
                          │
                    ┌─────▼──────┐
                    │ Flowline   │
                    │ & Riser    │ ◄─── W_out (production choke)
                    │ (m_gr,m_lr)│
                    └─────┬──────┘
                          │
                    ┌─────▼──────────┐
                    │ Christmas Tree │
                    │ Wellhead       │
                    └─────┬──────────┘
                          │
       ┌──────────────────▼──────────────────┐
       │        TUBING                       │
       │        (m_gt, m_lt)                 │
       │                                     │
       │  ▲ W_wh (wellhead flow)             │
       │  │                                  │
       └──┼──────────────────────────────────┘
          │
    ┌─────┴──────┐
    │  ANNULUS   │ ◄─── W_gc (gas-lift injection)
    │ (m_ga)     │      W_iv (from annulus to tubing)
    └─────┬──────┘
          │
    ┌─────▼──────────────┐
    │   RESERVOIR        │
    │   (m_r ~ const)    │
    │   P_r (const)      │
    │   Pressure driven  │
    │   W_r (Vogel eq.)  │
    └────────────────────┘
```

### Detailed Well Structure Diagram

The figure below shows the complete gas-lifted well configuration as modeled by FOWM, indicating:
- **Red circles**: Measured points (sensors)
- **Green circles**: Process boundary conditions (controllable/fixed)
- **Black circles**: Calculated pressure points
- **All parameters** marked on system components

![Image Alt Text](fig1_Gaslift_Well_Structure_with_FOWM.png)
<p align="center"><i><small>Figure 1: Schematic figure of an offshore process plant</small></i></p>

### Detailed Process Description

#### Phase 1: Reservoir & Gas-Lift Injection
The process begins deep in the subsurface:

1. **Reservoir inflow** ($W_r$):
   - Pressure difference between reservoir ($P_r$) and wellbore bottom ($P_{bh}$) drives oil/gas mixture upward
   - Multiphase inflow follows Vogel equation (decreasing flow with increasing backpressure)
   - Flow splits into gas ($W_r \alpha_{gr}$) and liquid ($W_r(1-\alpha_{gr})$) fractions

2. **Gas-lift injection** ($W_{gc}$):
   - High-pressure gas (from surface compressor or separated gas) is injected into annulus
   - Gas enters annulus with pressure $P_{ai}$ (higher than atmospheric, but lower than downhole)
   - Gas column in annulus reduces "weight" → decreases pressure at bottom of tubing
   - This differential pressure across injection point drives gas from annulus into tubing ($W_{iv}$)

**Result**: Combined reservoir fluid + injected gas enters tubing base as two-phase mixture

#### Phase 2: Tubing Transportation (Wellbore)
Fluid mixture travels upward through production tubing:

1. **Pressure gradient** in tubing:
   - Decreases from bottom ($P_{tb}$) to top ($P_{tt}$) due to:
     - Gravitational lift (positive, drives upward)
     - Acceleration pressure drop (two-phase flow effect)
   - Net effect: $P_{tt} < P_{tb}$ (pressure drops as we rise)

2. **Flow regime instability** (slugging origin):
   - As gas expands upward (lower pressure), small gas bubbles coalesce
   - If bubble accumulates faster than it escapes → forms large slug of gas
   - This is the **precursor to severe slugging**

3. **Exit condition**: 
   - At wellhead, two-phase mixture exits tubing with flow rate $W_{wh}$
   - Fractions: gas fraction $\alpha_{gt}$, liquid fraction $(1-\alpha_{gt})$
   - Wellhead pressure $P_{tt}$ is measured (or derived from PDG + correction)

#### Phase 3: Riser Dynamics & Bubble Accumulation
The critical zone where slugging develops:

1. **Bubble trapping at riser base**:
   - When two-phase mixture exits tubing into riser base, gas may trap
   - Large gas volume $V_{gb}$ cannot escape immediately
   - Entrapped gas pressurizes ("bubble pressure" $P_{eb}$)
   - Liquid behind bubble backs up, creating high pressure at riser base $P_{rb}$

2. **Bubble growth phase** (accumulation):
   - While $P_{eb} < P_{rb}$, bubble growth is suppressed
   - Liquid continues to feed into riser, creating dense column
   - Pressure at flowline base $P_{rb}$ rises significantly
   - This is the **high-pressure, low-production phase** of slugging cycle

3. **Bubble release phase** (violent):
   - When $P_{eb}$ finally exceeds $P_{rb}$, bubble escapes explosively via virtual valve $W_g$
   - Large mass $m_{gb}$ converted from mass state to flow state
   - Sudden pressure drop in riser
   - Liquid column that was "held up" now surges downward → liquid surge

**Result**: Boom-and-bust cycles every 2-10 minutes in severe slugging scenarios

#### Phase 4: Production & Control (Surface)
All fluids reach separator:

1. **Choke valve** (production control):
   - Restricts flow with opening $z$ (0-100%)
   - Creates backpressure that affects entire wellbore
   - Lowering $z$ → higher $P_{rt}, P_{rb}, P_{pdg}$ → may suppress slugging
   - Raising $z$ → production increases, but backpressure drops

2. **Separator** (surface equipment):
   - Receives mixture at $P_{rt}$ (riser top pressure, ~1 MPa near surface)
   - Separates into:
     - Liquid phase: flows to storage/export ($W_{lout}$)
     - Gas phase: flows to gas handling ($W_{gout}$)
   - Separation principle: gravitational settling (oil heavier than gas)

3. **Feedback to system**:
   - Separator maintains constant pressure $P_s$ (boundary condition)
   - This "holds the exit" for all upwell pressure
   - Riser top pressure $P_{rt}$ responds to separator pressure

#### Integrated Cycle Summary

```
RESERVOIR PRESSURE drop P_r → P_bh
    ↓ (drives W_r)
TUBING: Mixed fluid + GL gas rises
    ↓ 
RISER BASE: Bubble accumulation phase (pressure rises)
    ↓ (when P_eb > threshold)
BUBBLE ESCAPE: Virtual valve opens, m_gb → W_g
    ↓
PRODUCTION: Liquid surge + gas release to separator
    ↓ (liquid heavier, separates first)
SURFACE: W_lout + W_gout measured
    ↓
FEEDBACK: Choke setting z controls P_s → affects all upstream
    ↑════════════════════════════════════════════════↑
```

**Why FOWM matters for offshore**:
- Slugging cause: competition between gravity, pressure drops, and phase separation
- Control challenge: small changes in $z$ or $W_{gc}$ can trigger/suppress slugging
- Sensor challenge: PDG measurements are noisy/intermittent during slug cycles → hard to distinguish sensor fault from process slugging
- This is exactly why fault diagnosis is critical: you need to know if pressure variations are real (process) or artifact (sensor)!

### Six States (Mass Variables)
The model tracks mass accumulation in six locations:

| Variable | Location | Physical Meaning |
|----------|----------|------------------|
| $m_{ga}$ | Annulus | Gas mass (from gas-lift injection) |
| $m_{gt}$ | Tubing | Gas mass (from reservoir + annulus injection) |
| $m_{lt}$ | Tubing | Liquid mass (from reservoir) |
| $m_{gb}$ | Riser base | Entrapped gas (slugging bubble) |
| $m_{gr}$ | Riser/Flowline | Gas mass (after tubing exit + slug release) |
| $m_{lr}$ | Riser/Flowline | Liquid mass (transported to surface) |

### Four Boundary Conditions (External Inputs)
| Input | Symbol | Type | Physical Meaning |
|-------|--------|------|------------------|
| Choke opening | $z$ | Control (0-1) | Fraction valve open (0%=closed, 100%=open) |
| Gas-lift rate | $W_{gc}$ | Control | Mass flow of injected gas per unit time |
| Reservoir pressure | $P_r$ | Fixed boundary | Constant upstream pressure (MPa) |
| Separator pressure | $P_s$ | Fixed boundary | Constant downstream pressure (Pa) |

### Twenty-Five Parameters (Detailed in Section 6)

| Category | Count | Details |
|----------|-------|---------|
| **Geometry (known)** | 16 | Diameters, lengths, heights, inclinations |
| **Fitting (estimated)** | 9 | Valve coefficients, volumes, fraction parameters |

---

## 3. Mass Balance Equations (Core)

The heart of FOWM: six first-order differential equations for conservation of mass in each segment. These are the **state equations** that integrate forward in time.

### 3.1 Annulus Gas Mass

$$\frac{dm_{ga}}{dt} = W_{gc} - W_{iv}$$

**Physical interpretation**: 
- Gas accumulates from external injection ($W_{gc}$)
- Depletes as gas flows into tubing ($W_{iv}$)
- Controls annulus pressure → drives tubing injection

### 3.2 Tubing Gas Mass

$$\frac{dm_{gt}}{dt} = W_r \alpha_{gr} + W_{iv} - W_{wh} \alpha_{gt}$$

**Physical interpretation**:
- Sourced from: reservoir (fraction $\alpha_{gr}$) + annulus injection ($W_{iv}$)
- Depleted by: wellhead flow (fraction $\alpha_{gt}$)
- Sets tubing density/pressure → drives downstream flow

### 3.3 Tubing Liquid Mass

$$\frac{dm_{lt}}{dt} = W_r(1 - \alpha_{gr}) - W_{wh}(1 - \alpha_{gt})$$

**Physical interpretation**:
- Sourced from: reservoir (fraction $(1-\alpha_{gr})$)
- Depleted by: wellhead flow (fraction $(1-\alpha_{gt})$)
- Liquid hold-up in tubing is critical for hydrodynamic stability

### 3.4 Riser Base Bubble Gas Mass

$$\frac{dm_{gb}}{dt} = (1 - E) W_{wh} \alpha_{gt} - W_g$$

**Physical interpretation**:
- Accumulates from wellhead flow gas (fraction not bypassing: $1-E$)
- Depleted by virtual valve (slugging mechanism): $W_g$
- **Key to slugging**: Controls bubble growth/release cycles

### 3.5 Riser Gas Mass

$$\frac{dm_{gr}}{dt} = E W_{wh} \alpha_{gt} + W_g - W_{out} \alpha_g$$

**Physical interpretation**:
- Sourced from: wellhead gas (fraction bypassing bubble: $E$) + released bubble ($W_g$)
- Depleted by: production flow (fraction $\alpha_g$)
- Represents continuous gas phase transporting to separator

### 3.6 Riser Liquid Mass

$$\frac{dm_{lr}}{dt} = W_{wh}(1 - \alpha_{gt}) - W_{out}(1 - \alpha_g)$$

**Physical interpretation**:
- Sourced from: wellhead liquid (fraction $(1-\alpha_{gt})$)
- Depleted by: production liquid (fraction $(1-\alpha_g)$)
- Liquid carry-over to separator

---

## 4. Auxiliary Equations

These are **algebraic equations** (not differential) that compute derived quantities from the six state variables.

### 4.1 Pressure Equations (8 equations)

#### Annular Gas Injection Pressure
$$P_{ai} = \left(\frac{RT}{V_a M} - \frac{g L_a}{V_a}\right) m_{ga}$$

**Interpretation**: 
- Ideal gas law with hydrostatic correction in annulus
- $\frac{RT}{V_a M}$ = ideal gas coefficient
- $\frac{g L_a}{V_a}$ = hydrostatic gradient effect (negative contribution)

#### Gas Injection Tubing Pressure (bottom of tubing/top of wellhead)
$$P_{tb} = P_{tt} + \rho_{mt} g H_{vgl}$$

**Interpretation**: 
- Pressure at tubing bottom = pressure at top + hydrostatic column
- $H_{vgl}$ = vertical distance from tubing top to wellhead (m)
- $\rho_{mt}$ = mixture density in tubing

#### Tubing Top Pressure (wellhead)
$$P_{tt} = \frac{\rho_{gt} RT}{M}$$

**Interpretation**: 
- Wellhead pressure from gas phase in tubing (ideal gas)
- Uses only gas density $\rho_{gt}$ (gas dominates pressure)

#### Riser Base Pressure (at flow regime change)
$$P_{rb} = P_{rt} + \frac{(m_{lr} + m_{l,still}) g \sin(\theta)}{A_{ss}}$$

**Interpretation**:
- Pressure at riser base = riser top + hydrostatic column in riser
- $m_{l,still}$ = static liquid hold-up at riser low point
- $\sin(\theta)$ = inclination effect (vertical component)
- $A_{ss}$ = subsea pipe cross-sectional area

#### Riser Top Pressure
$$P_{rt} = \frac{m_{gr} RT}{M \left(V_r - \frac{m_{lr} + m_{l,still}}{\rho_l}\right)}$$

**Interpretation**:
- Riser top (near separator) pressure from gas phase
- Denominator = effective gas volume (total minus liquid volume)
- **Critical**: $V_r$ is an adjusted parameter (residence time correction)

#### Bottom Hole Pressure (PDG measurement point)
$$P_{bh} = P_{pdg} + \rho_{rems} g (H_t - H_{pdg})$$

**Interpretation**:
- PDG is positioned above bottom hole at depth $H_{pdg}$
- Reconstructed from PDG measurement + hydrostatic correction
- $H_t$ = total depth; $(H_t - H_{pdg})$ = vertical distance from PDG to bottom

#### Pressure Downhole Gauge (PDG) Pressure (Measurement point)
$$P_{pdg} = P_{tb} + \rho_{rems} g (H_{pdg} - H_{vgl})$$

**Interpretation**:
- **Most important measured pressure**
- PDG located between wellhead ($H_{vgl}$) and bottom hole ($H_t$)
- $\rho_{rems}$ = mixture density correction
- **Critical output for sensor fault diagnosis**

#### Riser Base Bubble Pressure (Virtual)
$$P_{eb} = \frac{m_{gb} RT}{M V_{eb}}$$

**Interpretation**:
- Pressure of entrapped bubble using ideal gas law
- $V_{eb}$ = effective bubble volume (adjusted parameter)
- Drives virtual valve mechanism (slugging)

### 4.2 Density Equations (3 equations)

#### Gas Density at Annular Injection Point
$$\rho_{ai} = \frac{M P_{ai}}{RT}$$

**Interpretation**: Ideal gas law → density depends on pressure and temperature

#### Mixture Density in Tubing
$$\rho_{mt} = \frac{m_{gt} + m_{lt}}{V_t}$$

**Interpretation**: Average density of two-phase mixture (critical for pressure drops)

#### Gas Density in Tubing
$$\rho_{gt} = \frac{m_{gt}}{V_{gt}}$$

**Interpretation**: Gas phase only; used for pressure calculation at wellhead

### 4.3 Gas Mass Fraction Equations (3 equations)

#### Gas Mass Fraction at Reservoir
$$\alpha_{gr} \text{ = constant (assumed)}$$

**Interpretation**: 
- Gas quality (GOR - Gas-Oil Ratio) at reservoir conditions is fixed
- Derived from PVT correlations for specific well/fluid

#### Gas Mass Fraction in Tubing
$$\alpha_{gt} = \frac{m_{gt}}{m_{gt} + m_{lt}}$$

**Interpretation**: Instantaneous gas quality in tubing (varies with flow regime)

#### Gas Mass Fraction in Production Stream
$$\alpha_g = \frac{m_{gr}}{m_{gr} + m_{lr}}$$

**Interpretation**: Gas quality exiting riser → goes to separator

### 4.4 Volume Equations (4 equations)

#### Annulus Volume
$$V_a = \frac{\pi D_a^2 L_a}{4}$$

**Interpretation**: Cylindrical annular space between outer casing and tubing

#### Total Tubing Volume
$$V_t = \frac{\pi D_t^2 L_t}{4}$$

**Interpretation**: Interior of tubing column

#### Gas Volume in Tubing (Time-varying)
$$V_{gt} = V_t - \frac{m_{lr}}{\rho_l}$$

**Interpretation**: 
- Total tubing volume minus liquid volume
- Liquid volume = mass / density (assuming liquid incompressible)
- **Dynamic**: changes as liquid mass changes

#### Subsea Pipe Cross-Sectional Area
$$A_{ss} = \frac{\pi D_{ss}^2}{4}$$

**Interpretation**: Pipeline diameter at subsea/riser (used for pressure drop calculations)

---

## 5. Mass Flow Rates

Five independent mass flows govern all exchange between regions. These use simplified **valve equations** (square root approximations) and **Vogel correlation** for reservoir inflow.

### 5.1 Valve Equations (Three Standard Flows)

#### Gas Injection Valve (Annulus → Tubing)
$$W_{iv} = K_a \sqrt{\rho_{ai} (P_{ai} - P_{tb})}$$

**Physical basis**: Orifice equation for compressible flow
- Flow proportional to $\sqrt{\Delta P}$ across valve
- $K_a$ = valve conductance (fitting parameter)
- $\rho_{ai}$ = density of flowing gas at annular side
- **Threshold**: inactive if $P_{ai} < P_{tb}$

#### Wellhead Valve (Tubing → Riser)
$$W_{wh} = K_w \sqrt{\rho_l (P_{tt} - P_{rb})}$$

**Physical basis**: 
- Drives two-phase flow from tubing to riser
- Uses liquid density $\rho_l$ (conservative approximation)
- Pressure drop: $P_{tt} - P_{rb}$ (top of tubing minus riser base)
- **Critical node**: divides upwell from production

#### Production Choke Valve (Riser → Separator)
$$W_{out} = C_{out} z \sqrt{\rho_l (P_{rt} - P_s)}$$

**Physical basis**:
- Controlled by **choke opening** $z$ (0 to 1)
- Pressure drop: $P_{rt} - P_s$ (riser top minus separator)
- **Key manipulated variable**: adjusting $z$ controls production rate
- **Critical output**: $W_{out}$ is primary production measurement

### 5.2 Reservoir Inflow (Vogel Correlation)

$$W_r = K_r \left[1 - 0.2\left(\frac{P_{bh}}{P_r}\right) - 0.8\left(\frac{P_{bh}}{P_r}\right)^2\right]$$

**Physical basis**: 
- Vogel equation for multiphase inflow (Petroleum Eng. standard)
- $K_r$ = well productivity index (max potential production)
- Pressure ratio $(P_{bh}/P_r)$ captures drawdown effect
- Quadratic dependency → flow decreases rapidly as bottomhole pressure rises
- **Threshold**: $W_r = 0$ if $P_{bh} > P_r$ (no inflow)

### 5.3 Virtual Valve (Slugging Mechanism)

$$W_g = C_g (P_{eb} - P_{rb})$$

**Physical basis**:
- Simplified representation of bubble release in riser
- $C_g$ = bubbling efficiency (fitting parameter)
- Pressure difference $(P_{eb} - P_{rb})$ drives bubble escape
- **Key to slugging physics**: when $P_{eb}$ builds up (large bubble), gas is released suddenly
- **Non-linear behavior**: this creates oscillatory slugging cycles

---

## 6. Parameters (25 Total)

All parameters with their physical meaning, typical ranges, and whether they are known or fitted.

### 6.1 Geometric Parameters (16 — Known from Bathymetry/Design)

| Parameter | Symbol | Unit | Typical Range | Physical Meaning |
|-----------|--------|------|----------------|-----------------|
| Annular diameter | $D_a$ | m | 0.08-0.12 | Outer casing inner diameter |
| Tubing diameter | $D_t$ | m | 0.10-0.15 | Production tubing inner diameter |
| Subsea pipe diameter | $D_{ss}$ | m | 0.30-0.60 | Flowline/riser pipe diameter |
| Annular length | $L_a$ | m | 800-1800 | Vertical extent of annulus |
| Tubing length | $L_t$ | m | 1000-2000 | Total tubing depth |
| Wellhead to gas-lift valve | $H_{vgl}$ | m | 500-1500 | Vertical distance |
| Wellhead to PDG | $H_{pdg}$ | m | 1000-2000 | Depth of pressure gauge |
| Wellhead to bottom hole | $H_t$ | m | 2000-4000 | Total well depth |
| Riser inclination | $\theta$ | rad | 0-π/2 | Angle from vertical (0=vertical, π/2=horizontal) |
| — | — | — | — | — |
| **Fluid properties** | — | — | — | Assumed constant |
| Liquid density | $\rho_l$ | kg/m³ | 800-900 | Oil phase |
| Gas molar mass | $M$ | kg/kmol | 16-20 | Natural gas (mixture) |
| Gas constant | $R$ | J/(kmol·K) | 8314 | Universal constant |
| Temperature | $T$ | K | 290-310 | Average system temperature |
| Gravity | $g$ | m/s² | 9.81 | Earth's acceleration |

### 6.2 Fitted Parameters (9 — Estimated from Field Data)

| Parameter | Symbol | Unit | Typical Range | Physical Meaning |
|-----------|--------|------|----------------|-----------------|
| Annular valve coeff. | $K_a$ | kg/(s·Pa⁰·⁵) | 0.005-0.015 | Governs gas-lift efficiency |
| Wellhead valve coeff. | $K_w$ | kg/(s·Pa⁰·⁵) | 0.0005-0.002 | Controls tubing → riser flow |
| Production valve coeff. | $C_{out}$ | — | 0.0005-0.003 | Choke valve conductance |
| Reservoir productivity index | $K_r$ | kg/s | 10-100 | Max production potential |
| Virtual valve coeff. | $C_g$ | kg/(s·Pa) | 0.001-0.05 | Slugging bubble release rate |
| Riser gas volume (effective) | $V_r$ | m³ | 20-100 | Residence time correction |
| Bubble hold-up volume | $V_{eb}$ | m³ | 30-80 | Effective slug volume |
| Gas bypass fraction | $E$ | — | 0.2-0.5 | Fraction bypassing bubble |
| Liquid hold-up (still) | $m_{l,still}$ | kg | 5000-20000 | Static liquid in low points |

### 6.3 Parameter Definition Summary

**Geometric Parameters**: Obtained from well design drawings and bathymetry surveys — **do not change** during operation.

**Fitted Parameters**: Estimated through **parameter identification** using field production data (historical trends, transient tests). These capture:
- Valve conductances (uncertainties in flow coefficients)
- Residence time corrections (turbulence, mixing)
- Slugging parameters (bubble dynamics, complex phase interactions)

---

## 7. Boundary Conditions & Inputs

Four external conditions that define the simulation environment and are user-controllable or fixed.

### 7.1 Manipulated Inputs (Real-Time Control)

#### Choke Valve Opening — $z$
- **Range**: [0, 1] (0% = fully closed, 100% = fully open)
- **Effect on production**: 
  - $z \uparrow$ → $W_{out}$ ↑ (more production)
  - $z \uparrow$ → $P_{rt}$ ↓ (riser pressure drops)
  - $z \uparrow$ → $P_{pdg}$ ↓ (wellhead pressure drops)
- **Slugging impact**: Lower $z$ can trigger slugging by backing up pressure
- **Control purpose**: Stabilize/optimize production, manage back-pressure

#### Gas-Lift Injection Rate — $W_{gc}$
- **Range**: [0, max injection capacity] (typically kg/s or MMscf/d)
- **Effect on production**:
  - $W_{gc}$ ↑ → $P_{ai}$ ↑ → $W_{iv}$ ↑ (more gas injected to tubing)
  - $W_{gc}$ ↑ → $W_{wh}$ ↑ → $W_{out}$ ↑ (overall production increases)
  - $W_{gc}$ ↑ → tubing density ↓ (less pressure drop)
- **Slugging impact**: Excessive GL can stabilize or destabilize depending on balance
- **Control purpose**: Lift heavier fluids, maintain production under pressure depletion

### 7.2 Fixed Boundary Pressures (Not Controllable)

#### Reservoir Pressure — $P_r$
- **Type**: Fixed, represents static reservoir (or maintained by aquifer/compaction)
- **Default**: 25 MPa (typical deepwater)
- **Change mechanism**: Depletion (slow, over years/months) or pressure maintenance
- **Parameter**: Input to simulator as constant during run

#### Separator Pressure — $P_s$
- **Type**: Fixed, represents topside separator (platform design)
- **Default**: 1.0 MPa (atmospheric + platform design margin)
- **Effect**: Higher $P_s$ → backpressures entire well, reduces production but may suppress slugging
- **Parameter**: Input to simulator as constant during run

---

## 8. Outputs of Interest

### 8.1 Primary Outputs (Critical for Diagnosis & Control)

These six variables are **measured in real wells** and directly relate to process/sensor faults:

| Output | Symbol | Unit | Measurement Point | Physical Meaning |
|--------|--------|------|-------------------|-----------------|
| **Liquid production rate** | $W_{lout}$ | kg/s | Surface (separator) | Actual oil production (fractional part of $W_{out}$) |
| **Gas production rate** | $W_{gout}$ | kg/s | Surface (separator) | Actual gas production (fractional part of $W_{out}$) |
| **Downhole pressure (PDG)** | $P_{pdg}$ | Pa | Tubing (depth $H_{pdg}$) | **Most critical pressure measurement** |
| **Flowline/riser pressure** | $P_{rb}$ | Pa | Base of riser | Cold-line pressure indicator |
| **Wellhead pressure** | $P_{tt}$ | Pa | Christmas tree | Surface pressure indication |
| **Reservoir/bottom-hole pressure** | $P_{bh}$ | Pa | Well depth | Reconstructed from PDG |

**Why these outputs?**
- **Directly measurable** in production systems via sensors
- **Sensitive to both process and sensor faults** → enables discrimination
- **Used for control feedback** → critical for safe operation

### 8.2 Secondary Outputs (Diagnostics & System Understanding)

These are the **six state variables** and key **intermediate flows**:

| Variable | Physical Meaning | Diagnostic Use |
|----------|-----------------|-----------------|
| $m_{ga}, m_{gt}, m_{lt}$ | Tubing mass composition | Indicates flow regime changes |
| $m_{gr}, m_{lr}$ | Riser mass composition | Slugging detection (liquid surges) |
| $m_{gb}$ | Trapped bubble mass | Directly indicates slugging onset |
| $W_{iv}$ | Injected gas flow | Gas-lift system performance |
| $W_{wh}$ | Wellhead two-phase flow | Overall production rate |
| $W_r$ | Reservoir inflow | Reservoir condition indicator |
| $W_g$ | Virtual bubble release | Slugging cycle indicator |
| $\alpha_{gt}, \alpha_g$ | Gas quality (fractions) | Phase separation/composition state |

### 8.3 Output Calculations

**Liquid production** (from total and fraction):
$$W_{lout} = W_{out} \times (1 - \alpha_g) = W_{out} \times \frac{m_{lr}}{m_{gr} + m_{lr}}$$

**Gas production** (from total and fraction):
$$W_{gout} = W_{out} \times \alpha_g = W_{out} \times \frac{m_{gr}}{m_{gr} + m_{lr}}$$

---

## 9. Key Assumptions & Limitations

### 9.1 Assumptions Built Into Model

| Assumption | Impact | Validity |
|-----------|--------|----------|
| **Constant temperature** ($T$ = const) | Simplifies gas law, ignores subsea cooling | Valid for first 24-48 hrs; longer runs need thermal model |
| **Ideal gas behavior** | Simplifies pressure equations | Valid for most natural gas at < 100 MPa; breaks down at very high P |
| **Gravitational pressure drops only** (ignores friction, acceleration) | Underestimates total pressure drop | Valid in low-friction regimes; overestimates flow at high velocities |
| **Homogeneous mixtures** in each region | Simplifies density calculation | Valid for short regions; breaks down in long vertical sections |
| **Liquid incompressible** | Simplifies volume calculation | Valid for oil; some dissolution of gas violates this |
| **Constant liquid density** ($\rho_l$) | Ignores compositional changes | Valid for stable water/oil ratio |
| **Instantaneous pressure equilibrium** | Neglects acoustic/transient waves | Valid for slow (~minutes) timescales; not for rapid transients |
| **Six lumped compressibility regions** | Oversimplifies complex flow patterns | Good for slugging prediction; misses small-scale oscillations |

### 9.2 Model Limitations

1. **Not suitable for**:
   - Compressibility transients (pressure waves < 1 sec)
   - Thermal transients (well cooling after injection)
   - Viscous pressure drops (low-temperature, high-viscosity oils)
   - Phase change (hydrate formation, dissolution)

2. **Requires calibration**:
   - 9 fitting parameters must be identified from field data
   - Calibration typically requires 72 hours of production data
   - Poor calibration → poor predictions (garbage in, garbage out)

3. **Resolution limits**:
   - Lumped model → cannot resolve flow profiles within each region
   - No spatial variation of pressure/temperature within pipe segments

---

## 10. Physical Interpretation

### 10.1 Slugging Phenomenon Explained

**Slugging** is a severe flow instability where production oscillates between periods of high gas circulation and periods of liquid "slug" production.

**Mechanism (simplified)**:

1. **Bubble accumulation phase**:
   - Gas from tubing enters riser base → accumulates (bubble)
   - $P_{eb}$ (bubble pressure) rises
   - Liquid backs up in riser

2. **Bubble release phase**:
   - When $P_{eb} > P_{rb} + \text{threshold}$ → virtual valve opens ($W_g$ large)
   - Bubble escapes suddenly to surface
   - Riser depressurizes → liquid surges down

3. **Cycle repeats**:
   - At oscillation frequency typically 2-10 cycles per minute
   - Can cause:
     - Separator flooding (slugs of liquid)
     - Compressor surge (gas spikes)
     - vibration/fatigue in equipment

**FOWM captures this** through:
- State $m_{gb}$ (bubble mass accumulation)
- Virtual valve $W_g$ (pressure-dependent release)
- Feedback: $P_{eb}$ ↑ → $W_g$ ↑ → $m_{gb}$ ↓ (negative feedback creates oscillation)

### 10.2 Typical Operating Ranges

| Scenario | $z$ (Choke) | $W_{gc}$ | $P_{pdg}$ | Behavior |
|----------|-------------|----------|-----------|----------|
| **High production** | 0.8-1.0 (open) | High | Low (5-10 MPa) | Stable, risking slugging prevention |
| **Optimized** | 0.5-0.8 | Medium | Medium (15-20 MPa) | Stable flow, maximum production |
| **Pressure maintenance** | 0.2-0.4 (choked) | Low-Medium | High (25-30 MPa) | Stable, conservative |
| **Shut-in** | 0.0 (closed) | 0 | Very high (≈ $P_r$) | No production, hydrostatic |

### 10.3 Response to Input Variations

**Effect of choke opening change**:
```
z increases (more open)
    ↓
W_out increases (more production)
    ↓
P_rt decreases (riser top pressure drops)
    ↓
P_rb decreases (riser base follows)
    ↓
P_pdg decreases (wellhead pressure drops)
    ↓
W_wh may increase (lower downwell backpressure)
```

**Effect of gas-lift increase**:
```
W_gc increases (more gas injected)
    ↓
P_ai increases (annular pressure rises)
    ↓
W_iv increases (more gas flows to tubing)
    ↓
Tubing density decreases (less liquid, more gas)
    ↓
P_tt, P_tb decrease
    ↓
W_wh increases (easier flow to riser)
    ↓
Overall W_out increases
```

---

## 11. Example Simulation

### 11.1 Setup Parameters

**Well configuration** (RO-66 example):
- Depth: 2000 m (subsea)
- Tubing: 1300 m @ 0.1242 m diameter
- Annulus: 1100 m @ 0.1016 m diameter
- Riser: 700 m subsea, inclined
- Reservoir pressure: 25 MPa
- Separator pressure: 1.0 MPa

**Operating conditions**:
- Gas-lift: 132,130 kg/d (GL unit throughput)
- Choke setting: 43% open
- Simulation time: 30,000 seconds (≈ 8.3 hours)

### 11.2 Simulated Outputs

**Expected behavior** with stable operation at 43% choke:

1. **Transient phase (0-2000 sec)**: 
   - Starting from dead well (all at hydrostatic)
   - Rapid pressure rise as gas injection begins
   - High initial fluctuations

2. **Pseudo-steady state (2000-30000 sec)**:
   - Production rates stabilize
   - Periodic oscillations (slugging cycles) appear
   - PDG pressure oscillates 15-22 MPa with ~3 min period

| Metric | Typical Value |
|--------|---------------|
| $W_{out}$ (steady avg) | 50-70 kg/s |
| $W_{lout}$ (liquid) | 40-60 kg/s |
| $W_{gout}$ (gas) | 10-20 kg/s |
| $P_{pdg}$ (avg) | 18 MPa |
| $P_{pdg}$ (oscillation amplitude) | ±5 MPa |
| $P_{tt}$ (steady) | 2-4 MPa |
| Slugging frequency | 0.005-0.02 Hz (3-200 sec period) |

### 11.3 Interpretation

**What the simulation reveals**:

- **Slugging presence**: Amplitude of $P_{pdg}$ oscillation > 3 MPa indicates slugging
- **Stability margin**: Choke 43% is near stability limit; lowering to 30% likely stabilizes
- **Gas-lift efficiency**: GL injection drives 30-40% of production (rest from reservoir)
- **Control sensitivity**: 
  - Increasing GL by 10% → $W_{out}$ increases 10-15%
  - Opening choke by 10% → $W_{pdg}$ drops 5-10%

**Sensor interpretation**:
- PDG reading of 18 MPa is **normal** (within 15-25 MPa range)
- If PDG freezes at 18 MPa while $W_{out}$ varies → **sensor fault**
- If PDG slowly drifts down over hours 18→5 MPa → **process fault** (reservoir depletion or choke erosion)

---

## References & Further Reading

1. **Original FOWM development**: 
   - Meglio, Diehl, et al. "Fast Offshore Well Model" (2009)
   - Diehl et al. "Parameter Identification in Offshore Production Systems" (2017)

2. **Physical basis**:
   - Vogel, J.L. (1968). "Inflow Performance Relationships for Solution-Gas Drive Wells"
   - Jahanshahi, et al. (2011). "Simplified Slugging Model for Deepwater Wells"

3. **Implementation**:
   - FOWM_RO66.py — Direct simulation (scipy odeint)
   - Parameter identification framework (in development)

---

**Document Version**: 1.0 — March 25, 2026
**Model**: FOWM (Fast Offshore Well Model)
**Configuration**: RO-66 Well System
**Purpose**: Technical reference for sensor fault diagnosis & production simulation
