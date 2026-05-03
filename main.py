import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
import numpy as np
from propagator_plugin import PointMassPropagator
from visualizer import plot_trajectory
from input_handler import get_initial_state, get_mission_config

def main():
    # Add CLI flag support for test execution
    if "--run-tests" in sys.argv:
        print("=== Astro-Workbench: Running Integrity Test Suite ===")
        retcode = pytest.main(["-v", "tests/"])
        if retcode == 0:
            print("\nMISSION READY")
        sys.exit(retcode)
        
    # 1. Instantiate the plugin
    propagator = PointMassPropagator()
    
    # 2. Interactively define initial state and environment setup
    print("=== Astro-Workbench: Orbital Propagator ===")
    mode, input_data = get_initial_state()
    settings = get_mission_config()
    
    # 3. Initialize with Earth's standard gravitational parameter (km^3/s^2) and custom settings
    earth_mu = 398600.4418
    propagator.initialize(mu=earth_mu, method='RK45', atol=1e-12, rtol=1e-12, settings=settings)
    
    # Display a summary of the interpreted state
    if mode == 'KEPLERIAN':
        print(f"\n[INFO] Initializing {mode} Orbit with a={input_data[0]} km, e={input_data[1]}...")
    else:
        print(f"\n[INFO] Initializing {mode} Orbit at position {input_data[:3]} km...")
    
    # 4. Define time span (e.g., ~1 orbital period for GTO = ~10.5 hours = ~38000s)
    t_span = (0.0, 6357.4)
    
    # 5. Run the propagator
    print(f"Propagating orbit using {mode.capitalize()} mode...")
    trajectory = propagator.propagate_flexible(
        input_data=input_data, t_span=t_span, mode=mode)
    
    # 6. Output the results
    print("Propagation complete!")
    print(f"Time steps calculated: {len(trajectory.time_vector)}")
    print(f"Final state [x, y, z, vx, vy, vz]:\n{trajectory.state_matrix[-1]}")

    # 7. 3D Visualization using the new visualizer
    print("Rendering high-fidelity trajectory plot...")
    plot_trajectory(trajectory)

if __name__ == "__main__":
    main()