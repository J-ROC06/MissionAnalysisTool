import os
import sys
import numpy as np
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from propagator_plugin import PointMassPropagator
from forces import calc_third_body_accel, calc_srp
from core.ephemeris import SpiceManager
import spiceypy as spice

def compute_eccentricity_vector(state, mu):
    """Calculates the eccentricity vector to test for deep space drift."""
    r = state[:3]
    v = state[3:]
    r_norm = np.linalg.norm(r)
    h = np.cross(r, v)
    e_vec = np.cross(v, h) / mu - r / r_norm
    return e_vec

def test_srp_drift():
    """SRP Test: Propagate a GEO orbit and verify eccentricity drift over 48h."""
    try:
        SpiceManager().load_kernels()
    except FileNotFoundError:
        pytest.skip("SPICE Kernels Missing. Skipping test.")
        
    propagator = PointMassPropagator()
    settings = {
        'use_j2': False, 'use_drag': False, 'use_third_body': False, 'use_srp': True,
        'Cr': 1.5, 'A': 50.0, 'm': 1000.0, 'epoch_jd': 2451545.0
    }
    mu = 398600.4418
    propagator.initialize(mu=mu, settings=settings)
    
    a = 42164.0  # GEO
    e = 0.0001
    i = 0.0
    T_48h = 48 * 3600
    
    traj = propagator.propagate_flexible(
        input_data=(a, e, i, 0.0, 0.0, 0.0), t_span=(0, T_48h), mode='KEPLERIAN'
    )
    
    e_vec_0 = compute_eccentricity_vector(traj.state_matrix[0], mu)
    e_vec_f = compute_eccentricity_vector(traj.state_matrix[-1], mu)
    
    diff = np.linalg.norm(e_vec_f - e_vec_0)
    assert diff > 1e-6, "Eccentricity vector did not drift significantly under continuous SRP."

def test_third_body_lunar():
    """Third-Body Test: Position satellite near Moon and check gravity pull direction."""
    try:
        sm = SpiceManager()
        sm.load_kernels()
    except FileNotFoundError:
        pytest.skip("SPICE Kernels Missing.")
        
    et = spice.str2et("2000-01-01T12:00:00")
    r_moon = sm.get_body_pos("MOON", et)
    mu_moon = sm.get_gm("MOON")
    r_sat = r_moon * 0.9  # Positioned 10% closer to Earth than Moon, directly on the line
    
    accel = calc_third_body_accel(r_sat, r_moon, mu_moon)
    
    # Acceleration direct term dominates when close to the moon
    r_sat_moon = r_moon - r_sat
    dot_prod = np.dot(r_sat_moon / np.linalg.norm(r_sat_moon), accel / np.linalg.norm(accel))
    assert dot_prod > 0.9, "Lunar gravity pull is not pointing toward the Moon."

def test_srp_shadow():
    """Shadow Test: Verify SRP acceleration is zero when satellite is behind Earth."""
    try:
        sm = SpiceManager()
        sm.load_kernels()
    except FileNotFoundError:
        pytest.skip("SPICE Kernels Missing.")
        
    et = spice.str2et("2000-01-01T12:00:00")
    r_sun = sm.get_body_pos("SUN", et)
    r_sat = -(r_sun / np.linalg.norm(r_sun)) * 10000.0  # 10,000 km directly behind Earth
    
    accel = calc_srp(r_sat, r_sun, Cr=1.0, A=1.0, m=1.0)
    assert np.all(accel == 0), "SRP acceleration did not drop to zero inside Earth's shadow."