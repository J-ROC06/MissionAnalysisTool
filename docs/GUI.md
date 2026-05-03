# Astro-Workbench v2.0 - Current GUI State & Architecture

This document provides an in-depth architectural and functional breakdown of the `AstroWorkbenchAppV2` interface, detailing the "Progressive Disclosure" design, data management, and the high-fidelity physics engine integration.

---

## 🎨 Theme & UI Architecture
- **Framework**: Built on `customtkinter` with heavy `matplotlib` integration (`FigureCanvasTkAgg`) for rendering dynamic 2D/3D environments.
- **Aesthetic Structure**: Kinetic Lab / Dark Mode design philosophy utilizing a rigid column/row grid system.
- **Color Palette**:
  - Main App Background: Deep Charcoal (`#0E0E0E`)
  - Sub-Panel Backgrounds: Darker Charcoal (`#131313`)
  - Primary Accent (Active/Execution): Bright Green (`#8EFF71`)
  - Secondary Accent (Headers/Highlights): Neon Cyan (`#00F1FE`)
  - Warnings/Collisions: Red (`#FF6B6B`)
- **Typography**: Inter (Headers) and Consolas (Monospaced Data/Inputs).
- **Concurrency**: Integrates `threading.Thread` to completely decouple the `solve_ivp` numerical integration from the Tkinter main loop, preventing UI freezes during high-duration or highly perturbed orbital calculations.

---

## 🧠 Core Engineering Capabilities

### 1. High-Fidelity Physics Engine (`PointMassPropagator`)
The GUI natively interfaces with a `scipy.integrate.solve_ivp` powered backend.
- **Dynamic Step Allocation**: Uses the vis-viva equation to calculate the orbital period, dynamically allocating time steps (between 1,000 and 35,000 points) to prevent visual aliasing on the graphs.
- **Collision Detection**: Features a Scipy terminal event that halts integration the exact moment `norm(position) < 6371.0` km (Earth's radius), preventing mathematical singularities. In the UI, this registers as `collision=True` and places a bright red 'X' at the impact coordinates on all plots.
- **Supported Perturbations**: Configurable toggles for $J_2$ Oblateness, Atmospheric Drag ($C_d$, Area, Mass), Solar Radiation Pressure ($C_r$), and 3rd Body Gravity.

### 2. Multi-Session Workspace (`WorkspaceManager`)
- **Simulation History**: Every executed run generates a unique UUID and is stored as a `SimulationRun` dataclass containing the precise timestamp, the raw UI inputs, the generated `Trajectory` (Nx6 state matrix), and an evaluated data `registry`.
- **Reactive Sidebar**: The UI populates a left sidebar with toggleable checkboxes for every run. Toggling visibility runs a cleanup/re-render loop, instantly adding or stripping that specific trajectory's lines from the 3D, 2D, and Custom Analytics plots.

### 3. High-Fidelity Batch Export System
- **Data Export (`.txt`)**: 
  - Iterates over all selected runs in the Workspace sidebar.
  - Generates rigidly formatted metadata headers detailing the exact input configurations.
  - Outputs a standardized, spaced column matrix containing: `[Time, X, Y, Z, Lat, Lon, Alt]`.
- **Plot Export (`.png`)**: 
  - Allows mass-extraction of 3D, 2D, and all currently generated Custom Analytics overlay plots.
  - Renders at publication-grade 300 DPI, preserving the dark mode background canvas.

---

## 🗂️ View Hierarchy & Tab Capabilities

The application employs a primary sidebar + tabbed workspace design.

### 1. The Persistent Sidebar (`WORKSPACE`)
- **Run Registry**: A scrollable `CTkScrollableFrame` that holds the checkboxes for every historical run.
- **Export Selected Runs (.txt)**: Triggers the `workspace.export_runs` routine.
- **Export Selected Plots**: Opens a directory dialog to drop the 300 DPI `.png` batches.

### 2. Tab: MISSION CONFIG
The primary interaction layer for scenario generation.
- **Coordinate Inputs (`CTkTabview`)**:
  - **KEPLERIAN**: Orbital elements ($a, e, i, \Omega, \omega, \nu$).
  - **CARTESIAN**: State vectors ($X, Y, Z, V_x, V_y, V_z$). Automatically calculates and populates corresponding values if switched from Keplerian defaults.
- **Satellite Params**: Inputs for mass, drag area, $C_d$, and $C_r$.
- **Simulation Parameters**:
  - Duration limits (Dropdown unit selection: Seconds, Minutes, Hours, Days).
  - Four boolean checkboxes tracking the perturbation environment.
- **Initiate Button**: Disables itself and changes to "CALCULATING..." while offloading the state to the propagator thread.

### 3. Tab: FLIGHT DYNAMICS
Dedicated to spatial visualization.
- **3D Orbital Track**:
  - Matplotlib `Axes3D` projection.
  - Renders a continuous blue-shaded Earth sphere.
  - Dynamically updates the bounding box (`max_r`) to always keep the highest apoapsis in frame without manual zooming.
  - Includes an export selection checkbox.
- **2D Ground Track**:
  - Flat projection utilizing an `earthmap.jpg` background image via `imshow()`.
  - Automatically handles longitude wrap-around discontinuities by inserting `np.nan`, preventing horizontal lines stretching across the map.
  - Includes an export selection checkbox.

### 4. Tab: CUSTOM ANALYTICS
A flexible data-mining dashboard for analyzing the computed `registry`.
- **Telemetry Registry**: The app computes and stores arrays for: Time, Altitude, Radius Vector Mag, Velocity Mag, Latitude, Longitude, True Anomaly, Eccentricity, and Inclination.
- **Top Dashboard Controls**:
  - Two `CTkComboBox` widgets (X-Axis, Y-Axis) allowing the user to select any two variables to compare.
  - **Add Overlay Plot**: Creates a new Matplotlib figure mapping the selected axes for *every active simulation in the sidebar*, overlaying them with matching colors.
  - **Clear Dashboard**: Purges the UI memory and destroys the plotted widgets.
- **Gallery Frame**: An infinitely scrolling vertical stack of `CTkFrame` items housing the generated comparative plots. Every plot spawns with its own unique title and an individual checkbox to include it in the `.png` batch exporter.
