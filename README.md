# MissionAnalysisTool

Space Mission Analysis Desktop App Development.

## Overview
A comprehensive desktop application for space mission analysis, flight dynamics, and orbital mechanics calculations. The project utilizes a robust Python backend for the physics engine and an Eel-based frontend for a modern, responsive user interface.

## Features
- **Orbital Propagation**: Simulates spacecraft trajectories using numerical integrators.
- **Ephemeris Data**: Integrates SPICE kernels for accurate planetary and celestial body positions.
- **Environmental Models**: Includes models for atmospheric drag, solar radiation pressure, and J2 perturbations.
- **Visualizations**: Capable of producing various plots and analyses of orbital parameters.

## Project Structure
- `GUI.py` / `main.py`: Main entry points for the application.
- `GUI_web/`: Contains the frontend web assets (HTML, JS, CSS) used by Eel.
- `src/`: Core backend modules including the physics engine (`physics_engine.py`), propagator (`propagator_plugin.py`), SPICE ephemeris management (`core/ephemeris.py`), and orbital conversions.
- `tests/`: Automated test suite ensuring the accuracy of the physics and math models.
- `kernels/`: Directory intended for SPICE kernels (e.g., `.bsp`, `.tls`) necessary for celestial mechanics.

## Dependencies
The application requires the following Python libraries:
- `numpy`: Numerical and matrix computations.
- `scipy`: Solving initial value problems (`solve_ivp`) for orbital propagation.
- `spiceypy`: Interface for NASA's NAIF SPICE toolkit to fetch planetary ephemeris.
- `matplotlib`: For generating mission charts and visual metrics.
- `eel`: For bridging the Python backend with the web-based graphical user interface.
- `pytest`: For running the test suite during development.

## Installation & Setup

1. **Clone the repository** to your local machine.

2. **Install the dependencies**:
   It is recommended to use a virtual environment.
   ```bash
   pip install numpy scipy spiceypy matplotlib eel pytest
   ```

3. **Run the Application**:
   Launch the desktop app by running:
   ```bash
   python GUI.py
   ```

## Running Tests
To verify the installation and run the physics test suite, execute:
```bash
pytest tests/
```
