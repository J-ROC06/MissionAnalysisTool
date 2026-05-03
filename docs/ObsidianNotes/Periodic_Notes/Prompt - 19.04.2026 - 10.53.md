## Metadata
**Date**: 19.04.2026
**Time**: 10:53
**Linked Log**: [[Log_2026-04-19_Executive_Architecture]]
**Status**: System State Version 1.0

## Current System Architecture
The Astro-Workbench framework maintains a strict decoupling paradigm between its presentation layer and numerical backend. The system operates on an isolated [[gui|Tkinter GUI]] event loop, utilizing a dedicated `SimulationThread` to bridge communications. This architecture ensures that computationally heavy orbital propagations, driven by the [[ephemeris|SPICE-integrated Propagator]], run completely asynchronously and feed purely validated state vectors into the visualization buffers without ever freezing UI render states.

## Physics Core (Validated)
- **Integrator**: Driven by `scipy.integrate.solve_ivp` utilizing adaptive step-size explicit Runge-Kutta 4(5) (RK45) methods to reliably capture chaotic velocity gradient shifts at periapsis.
- **Perturbation Model**: The [[physics_engine]] actively tracks Earth's oblateness using the $J_2$ zonal harmonic vector mathematically determining apsidal advance and nodal precession rates.
- **N-Body Dynamics**: Accurate 3rd-body forces are fully supported via the active integration of fundamental SPICE kernels (specifically `de440.bsp`, `naif0012.tls`, and `pck00010.tpc`), mapping high-precision Cartesian states for solar and lunar gravitational interactions correctly.

## UI & Visualization
The central display logic revolves around the "Integrated Dashboard" applying Progressive Disclosure.
- **Dynamic Right-Frame**: The `right_frame` acts as an expansive visualization grid contextually swapping between complex 3D Matplotlib orbital structures and 2D Lat/Lon equirectangular ground track mapping.
- **Navigation Logic**: Employs a specific "Specific vs XY" sidebar hierarchy. This separates deep physics parameter inputs (Keplerian anomaly tracking) from the purely visual modes, effectively decluttering the operator's mental schema.

## Performance Status
Heavy optimization tuning directed toward modern computational infrastructure (importantly Snapdragon/ARM64 profiles) is alive in the codebase.
- **Decimation Mechanisms**: Implemented for the [[visualizer]], ensuring that extremely array-heavy RK45 outputs (100k+ orbital nodes) are properly decimated before rendering, preventing Matplotlib from exhausting local memory scopes.
- **Vectorized Operations**: Fundamental transformations (e.g. J2000 inertial to ECEF reference frame mapping) utilize strict NumPy vectorized conversions, effectively bypassing natively slow Python block loops.
