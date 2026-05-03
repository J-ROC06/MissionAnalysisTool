import numpy as np
from typing import Literal, Tuple

def get_float_input(prompt: str) -> float:
    """Repeatedly prompts the user until a valid float is entered."""
    while True:
        try:
            value = float(input(prompt))
            return value
        except ValueError:
            print("Invalid input. Please enter a numerical value.")

def get_yes_no(prompt: str) -> bool:
    """Prompts for a clean boolean choice."""
    while True:
        resp = input(prompt).strip().lower()
        if resp in ['y', 'yes']: return True
        if resp in ['n', 'no']: return False
        print("Please enter 'y' or 'n'.")

def get_coordinate_mode() -> Literal['CARTESIAN', 'KEPLERIAN']:
    """Prompts the user to select the initialization coordinate system."""
    while True:
        print("\nSelect Input Mode:")
        print("[1] Cartesian (Inertial)")
        print("[2] Keplerian (Classical Elements)")
        choice = input("Enter 1 or 2: ").strip()
        
        if choice == '1':
            return 'CARTESIAN'
        elif choice == '2':
            return 'KEPLERIAN'
        else:
            print("Invalid choice. Please enter 1 or 2.")

def get_cartesian_input() -> Tuple[float, float, float, float, float, float]:
    """Collects 6 Cartesian state elements from the user."""
    print("\n--- Cartesian Input ---")
    x = get_float_input("x (km): ")
    y = get_float_input("y (km): ")
    z = get_float_input("z (km): ")
    vx = get_float_input("vx (km/s): ")
    vy = get_float_input("vy (km/s): ")
    vz = get_float_input("vz (km/s): ")
    
    return (x, y, z, vx, vy, vz)

def get_keplerian_input() -> Tuple[float, float, float, float, float, float]:
    """Collects 6 Keplerian elements and converts angles to radians."""
    print("\n--- Keplerian Input ---")
    a = get_float_input("Semi-major axis, a (km): ")
    
    # Enforce closed orbits constraint
    while True:
        e = get_float_input("Eccentricity, e [0 to 1): ")
        if 0.0 <= e < 1.0:
            break
        print("Warning: Only closed orbits are currently supported. Eccentricity must be >= 0 and < 1.")
        
    i_deg = get_float_input("Inclination, i (degrees): ")
    raan_deg = get_float_input("RAAN, Omega (degrees): ")
    arg_p_deg = get_float_input("Argument of Perigee, omega (degrees): ")
    ta_deg = get_float_input("True Anomaly, nu (degrees): ")
    
    # Convert user-friendly degrees to radians for the physics engine
    i = np.radians(i_deg)
    raan = np.radians(raan_deg)
    arg_p = np.radians(arg_p_deg)
    ta = np.radians(ta_deg)
    
    return (a, e, i, raan, arg_p, ta)

def get_initial_state() -> Tuple[Literal['CARTESIAN', 'KEPLERIAN'], Tuple[float, ...]]:
    """
    Orchestrates the user dialogue to define the initial orbital state.
    Returns the selected mode and the corresponding data tuple.
    """
    mode = get_coordinate_mode()
    
    if mode == 'CARTESIAN':
        input_data = get_cartesian_input()
    else:
        input_data = get_keplerian_input()
        
    return mode, input_data

def get_mission_config() -> dict:
    """Prompts the user to configure orbital perturbations."""
    print("\n--- Mission Configuration ---")
    print("Note: Engine integration tolerances are strictly bound to 1e-12")
    print("to correctly resolve highly subtle perturbation accelerations.")
    
    settings = {
        'use_j2': False,
        'use_drag': False,
        'use_third_body': False,
        'use_srp': False
    }
    
    settings['use_j2'] = get_yes_no("Enable J2 Perturbation? (y/n): ")
    settings['use_drag'] = get_yes_no("Enable Atmospheric Drag? (y/n): ")
    settings['use_third_body'] = get_yes_no("Enable Third-Body Gravity? (y/n): ")
    settings['use_srp'] = get_yes_no("Enable Solar Radiation Pressure (SRP)? (y/n): ")
    
    if settings['use_drag'] or settings['use_srp']:
        print("\n--- Satellite Parameters ---")
        settings['m'] = get_float_input("Mass (m) in kg [e.g., 100.0]: ")
        settings['A'] = get_float_input("Cross-sectional Area (A) in m^2 [e.g., 1.0]: ")
        if settings['use_drag']:
            settings['Cd'] = get_float_input("Drag Coefficient (Cd) [e.g., 2.2]: ")
        if settings['use_srp']:
            settings['Cr'] = get_float_input("Reflectivity Coefficient (Cr) [e.g., 1.5]: ")
        
    return settings