import numpy as np
from numpy.typing import NDArray
from env_models import get_density

R_E = 6378.137
J2_CONST = 1.08262668e-3
OMEGA_E = np.array([0.0, 0.0, 7.2921e-5], dtype=np.float64)  # Earth rotation vector (rad/s)
AU_KM = 149597870.7

def calc_j2(pos: NDArray[np.float64], mu: float) -> NDArray[np.float64]:
    """Calculates the Cartesian J2 perturbation acceleration vector."""
    r = np.linalg.norm(pos)
    r2 = r**2
    
    # Common J2 scaling factor
    factor = -1.5 * J2_CONST * mu / r2 * (R_E / r)**2
    
    x, y, z = pos
    z2_r2 = (z**2) / r2
    
    ax = factor * (x / r) * (1.0 - 5.0 * z2_r2)
    ay = factor * (y / r) * (1.0 - 5.0 * z2_r2)
    az = factor * (z / r) * (3.0 - 5.0 * z2_r2)
    
    return np.array([ax, ay, az], dtype=np.float64)

def calc_drag(pos: NDArray[np.float64], vel: NDArray[np.float64], Cd: float, A: float, m: float) -> NDArray[np.float64]:
    """Calculates atmospheric drag acceleration vector accounting for Earth rotation."""
    r = np.linalg.norm(pos)
    h = r - R_E
    
    rho = get_density(h)
    if rho <= 0.0:
        return np.zeros(3, dtype=np.float64)
        
    # Calculate relative velocity: v_rel = v - (omega_e x r)
    v_rel = vel - np.cross(OMEGA_E, pos)
    v_rel_mag = np.linalg.norm(v_rel)
    
    # a_d [km/s^2] = -0.5 * rho [kg/m^3] * (Cd * A [m^2] / m [kg]) * v_rel_mag * v_rel * 1000.0
    # Note: The 1000.0 factor resolves the spatial km-to-m unit mismatch while keeping velocity in km/s.
    factor = -0.5 * rho * (Cd * A / m) * v_rel_mag * 1000.0
    
    return factor * v_rel

def calc_third_body_accel(r_sat: NDArray[np.float64], r_body: NDArray[np.float64], mu_body: float) -> NDArray[np.float64]:
    """Calculates the third-body perturbation acceleration including both direct and indirect terms."""
    r_sat_body = r_body - r_sat
    r_sat_body_norm3 = np.linalg.norm(r_sat_body)**3
    r_body_norm3 = np.linalg.norm(r_body)**3
    
    return mu_body * (r_sat_body / r_sat_body_norm3 - r_body / r_body_norm3)

def calc_srp(r_sat: NDArray[np.float64], r_sun: NDArray[np.float64], Cr: float, A: float, m: float) -> NDArray[np.float64]:
    """
    Calculates Solar Radiation Pressure (SRP) acceleration with a cylindrical shadow model.
    """
    # Cylindrical shadow check: Are we behind Earth relative to the Sun?
    sun_dir = r_sun / np.linalg.norm(r_sun)
    proj = np.dot(r_sat, sun_dir)
    dist_to_axis = np.linalg.norm(r_sat - proj * sun_dir)
    
    if proj < 0 and dist_to_axis < R_E:
        return np.zeros(3, dtype=np.float64)
        
    P_srp = 4.56e-6  # SRP at 1 AU (N/m^2)
    
    # Vector from satellite to sun (used to direct force away from sun)
    r_sat_to_sun = r_sun - r_sat
    dist_km = np.linalg.norm(r_sat_to_sun)
    
    # Acceleration in km/s^2. P_srp * Cr * (A/m) yields m/s^2, scaled by 1e-3
    accel_1au_km = P_srp * Cr * (A / m) * 1e-3
    
    # Scale by distance squared and invert direction to push away
    return -accel_1au_km * (AU_KM / dist_km)**2 * (r_sat_to_sun / dist_km)