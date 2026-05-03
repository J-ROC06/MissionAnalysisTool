import os
import sys
import pytest
import numpy as np

# Ensure parent directory is in the path to import the workbench modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from propagator_plugin import PointMassPropagator
from forces import J2_CONST

def compute_specific_energy(state: np.ndarray, mu: float) -> float:
    """Calculates specific orbital energy (xi = v^2/2 - mu/r)."""
    r = np.linalg.norm(state[:3])
    v = np.linalg.norm(state[3:])
    return (v**2) / 2.0 - (mu / r)

def get_raan(state: np.ndarray) -> float:
    """Extracts Right Ascension of the Ascending Node (RAAN) from Cartesian state."""
    h = np.cross(state[:3], state[3:])
    n = np.array([-h[1], h[0], 0.0])
    n_mag = np.linalg.norm(n)
    if n_mag < 1e-10:
        return 0.0
    
    raan = np.arccos(np.clip(n[0] / n_mag, -1.0, 1.0))
    if n[1] < 0:
        raan = 2 * np.pi - raan
    return raan

def test_j2_equatorial_symmetry(earth_mu, earth_r_e):
    """Requirement 1: J2 Equatorial Symmetry Test"""
    propagator = PointMassPropagator()
    settings = {'use_j2': True, 'use_drag': False, 'use_srp': False}
    propagator.initialize(mu=earth_mu, settings=settings)
    
    # Initialize LEO at i=0 (Equatorial)
    a = earth_r_e + 400.0
    e = 0.001
    i = 0.0
    
    # Exact period computation T = 2*pi*sqrt(a^3/mu)
    T = 2 * np.pi * np.sqrt(a**3 / earth_mu)
    
    traj = propagator.propagate_flexible(
        input_data=(a, e, i, 0.0, 0.0, 0.0), t_span=(0, T), mode='KEPLERIAN'
    )
    
    final_state = traj.state_matrix[-1]
    z_final = final_state[2]
    vz_final = final_state[5]
    
    # Verify out-of-plane perturbations remain strictly zero
    assert abs(z_final) < 1e-10, f"Out-of-plane position leakage detected: {z_final} km"
    assert abs(vz_final) < 1e-10, f"Out-of-plane velocity leakage detected: {vz_final} km/s"

def test_j2_raan_drift(earth_mu, earth_r_e):
    """Requirement 1 (Advanced): Calculate theoretical RAAN drift vs simulated drift."""
    propagator = PointMassPropagator()
    settings = {'use_j2': True, 'use_drag': False, 'use_srp': False}
    propagator.initialize(mu=earth_mu, settings=settings)
    
    a = earth_r_e + 400.0
    e = 0.001
    i = np.radians(45.0)  # Non-zero inclination to induce drift
    T = 2 * np.pi * np.sqrt(a**3 / earth_mu)
    
    traj = propagator.propagate_flexible(
        input_data=(a, e, i, 0.0, 0.0, 0.0), t_span=(0, T), mode='KEPLERIAN'
    )
    
    initial_raan = get_raan(traj.state_matrix[0])
    final_raan = get_raan(traj.state_matrix[-1])
    
    # Calculate drift and handle 2*pi boundary wrap-around
    actual_drift = final_raan - initial_raan
    if actual_drift > np.pi:
        actual_drift -= 2 * np.pi
    elif actual_drift < -np.pi:
        actual_drift += 2 * np.pi
        
    # Theoretical calculation
    p = a * (1 - e**2)
    n_mean = np.sqrt(earth_mu / a**3)
    dot_raan_theory = -1.5 * n_mean * J2_CONST * (earth_r_e / p)**2 * np.cos(i)
    expected_drift = dot_raan_theory * T
    
    assert actual_drift == pytest.approx(expected_drift, rel=1e-2), "Simulated RAAN drift diverges from theoretical J2 expectation."

def test_atmospheric_drag_energy_decay(earth_mu, earth_r_e):
    """Requirement 2: Atmospheric Drag Energy Decay Test"""
    propagator = PointMassPropagator()
    settings = {
        'use_j2': False, 'use_drag': True, 'use_srp': False,
        'Cd': 2.2, 'A': 10.0, 'm': 500.0
    }
    propagator.initialize(mu=earth_mu, settings=settings)
    
    a = earth_r_e + 400.0
    traj = propagator.propagate_flexible(
        input_data=(a, 0.001, np.radians(45.0), 0.0, 0.0, 0.0), t_span=(0, 86400), mode='KEPLERIAN'
    )
    
    energy_initial = compute_specific_energy(traj.state_matrix[0], earth_mu)
    energy_final = compute_specific_energy(traj.state_matrix[-1], earth_mu)
    
    a_initial = -earth_mu / (2.0 * energy_initial)
    a_final = -earth_mu / (2.0 * energy_final)
    
    assert energy_final < energy_initial, "Energy did not decay. The drag perturbation is broken."
    assert a_final < a_initial, "Semi-major axis did not decay. The drag perturbation is broken."

def test_combined_decoupling(earth_mu, earth_r_e):
    """Requirement 3: Combined Decoupling Test (J2 and Drag simultaneously)"""
    propagator = PointMassPropagator()
    settings = {
        'use_j2': True, 'use_drag': True, 'use_srp': False,
        'Cd': 2.2, 'A': 10.0, 'm': 500.0
    }
    propagator.initialize(mu=earth_mu, settings=settings)
    
    a = earth_r_e + 400.0
    traj = propagator.propagate_flexible(
        input_data=(a, 0.001, np.radians(45.0), 0.0, 0.0, 0.0), t_span=(0, 86400), mode='KEPLERIAN'
    )
    
    energy_initial = compute_specific_energy(traj.state_matrix[0], earth_mu)
    energy_final = compute_specific_energy(traj.state_matrix[-1], earth_mu)
    
    a_initial = -earth_mu / (2.0 * energy_initial)
    a_final = -earth_mu / (2.0 * energy_final)
    
    # Verifying that SciPy solve_ivp didn't blow up and that the satellite is physically behaving
    assert a_final < a_initial, "Semi-major axis decay failed under combined perturbations."
    
    initial_raan = get_raan(traj.state_matrix[0])
    final_raan = get_raan(traj.state_matrix[-1])
    diff = final_raan - initial_raan
    if diff > np.pi: diff -= 2 * np.pi
    elif diff < -np.pi: diff += 2 * np.pi
    
    assert abs(diff) > 1e-4, "Nodal regression failed under combined perturbations."