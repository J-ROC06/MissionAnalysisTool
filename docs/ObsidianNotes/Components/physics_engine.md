---
Status: Active - Stable Version 1.2
Last_Update: 2026-04-19
---

## physics_engine Overview
**Primary Function**: Computes the exact high-fidelity acceleration derivatives (Right-Hand Side) natively in Cartesian space for numerical propagation over arbitrary durations.
**Integration Points**: `propagator_plugin.py` (which injects the `perturbed_rhs` constraint logic), `forces.py` (where perturbative math models reside natively), `core.ephemeris.py` (for deep space ephemeris tracking). 

## Technical Methodology & Approach
The core module structure centers around `perturbed_rhs()`, resolving complex orbital tracking fundamentally via generic Earth-Centered Inertial **Cartesian ECI coordinates**. Attempting complex n-body perturbations or localized forces (like Atmospheric Drag dynamically scaling relative to atmospheric density) is mathematically cheaper utilizing localized direct vector coordinate geometries compared to constantly running complex Gauss's Variational Equations for Keplerian elements or mapping Lagrangian planetary equations which introduce significant processing overhead.

During calculations, the physics pipeline delegates integrations using `scipy.integrate.solve_ivp` completely bypassing the RK45 default methodology for the explicitly configured higher-order Runge-Kutta Dormand-Prince **method='DOP853'**.

Perturbations mapped actively inside the RHS include:
- $J_2$ Zonal Harmonics: explicitly tracking the vector $a_{J_2} = - \frac{3 J_2 \mu R_E^2}{2 r^4} [(1-5(z/r)^2)\dots ]$
- Atmospheric Drag modeling relative velocity vs Earth's solid rotation matrix tracking parameters $C_d$ and mass.
- Solar Radiation Pressure calculation arrays incorporating spatial cylindrical shadowing checks.
- 3rd Body indirect/direct acceleration tracking mapping Sun/Moon barycenters explicitly.

## Engineering Trade-off Analysis
| Decision/Approach | Advantage (The "Why") | Disadvantage (The "Cost") |
|---|---|---|
| Deep Dictionary Solution Tracking (vs Single-Object Passing) | Entirely uncouples mathematical engine returns; solvers just dump independent payloads without forcing memory-clearing overrides natively. | Exponential RAM stacking if the engine loops >100 configurations via external APIs without dumping historical results. |
| Cartesian ECI State Space Propagation | Summing $a = a_{\text{grav}} + a_{J_2} + a_{\text{drag}} + a_{\text{moon}}$ is natively simple, highly generic, and structurally very fast. | Retains reliance on explicit ODE numeric solvers vs pure analytical algorithms causing compounded numerical limit deviations across highly persistent epoch tracks. |
| Use of `DOP853` integrators over `RK45` | Higher order Runge-Kutta logic explicitly reduces computational propagation step-rejection tracking natively on highly chaotic eccentric flightpaths. | Computations are inherently far more expensive mathematically per calculation step vs primitive Euler or baseline RK45 mapping paths. |

## History
```dataview
LIST FROM "Logs"
WHERE contains(Component_Affected, this.file.link)
SORT file.ctime DESC
```
