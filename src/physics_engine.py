import numpy as np
from numpy.typing import NDArray
from forces import calc_j2, calc_drag, calc_third_body_accel, calc_srp
import spiceypy as spice
from core.ephemeris import SpiceManager

def perturbed_rhs(t: float, state: NDArray[np.float64], settings: dict) -> NDArray[np.float64]:
    """
    Computes the right-hand side of the perturbed equations of motion.

    Args:
        t (float): The current time in seconds (required by the ODE solver).
        state (NDArray[np.float64]): The state vector [x, y, z, v_x, v_y, v_z].
        settings (dict): Configuration dictionary containing 'mu' and active perturbation flags.

    Returns:
        NDArray[np.float64]: The state derivative vector [v_x, v_y, v_z, a_x, a_y, a_z].
    """
    pos = state[:3]
    vel = state[3:]
    
    # Calculate the squared orbital radius
    r_mag_sq = np.dot(pos, pos)
    
    # Optimization: Compute magnitude using inverse cube to minimize 
    # division and square root operations.
    r_inv_cube = r_mag_sq**(-1.5)
    
    mu = settings.get('mu', 398600.4418)
    
    # Compute the accelerations
    accel = -mu * pos * r_inv_cube
    
    # Apply J2 Perturbation
    if settings.get('use_j2', False):
        accel += calc_j2(pos, mu)
        
    # Apply Atmospheric Drag
    if settings.get('use_drag', False):
        Cd = settings.get('Cd', 2.2)
        A = settings.get('A', 1.0)
        m = settings.get('m', 100.0)
        accel += calc_drag(pos, vel, Cd, A, m)
        
    # Calculate ephemeris states if either deep-space force is toggled
    if settings.get('use_third_body', False) or settings.get('use_srp', False):
        epoch_jd = settings.get('epoch_jd', 2451545.0)  # Default to J2000
        
        sm = SpiceManager()
        # Convert JD to Ephemeris Time (ET) and add t seconds
        et_start = sm.jd_to_et(epoch_jd)
        et = et_start + t
        
        sun_pos = sm.get_body_pos("SUN", et)
        
        if settings.get('use_third_body', False):
            moon_pos = sm.get_body_pos("MOON", et)
            
            try:
                mu_sun = sm.get_gm("SUN")
            except Exception:
                mu_sun = 132712440018.0
            accel += calc_third_body_accel(pos, sun_pos, mu_sun)
            
            try:
                mu_moon = sm.get_gm("MOON")
            except Exception:
                mu_moon = 4902.8000
            accel += calc_third_body_accel(pos, moon_pos, mu_moon)
            
        if settings.get('use_srp', False):
            Cr = settings.get('Cr', 1.5)
            A = settings.get('A', 1.0)
            m = settings.get('m', 100.0)
            accel += calc_srp(pos, sun_pos, Cr, A, m)
        
    return np.concatenate([vel, accel])
