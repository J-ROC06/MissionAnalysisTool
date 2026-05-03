import numpy as np
from numpy.typing import NDArray
from typing import Tuple

def eci_to_lla(states: NDArray[np.float64], times: NDArray[np.float64]) -> Tuple[NDArray[np.float64], NDArray[np.float64]]:
    """
    Converts ECI Cartesian state vectors to Geodetic Latitude and Longitude.
    
    Args:
        states (NDArray[np.float64]): Nx6 state matrix.
        times (NDArray[np.float64]): 1D array of times in seconds.
        
    Returns:
        Tuple[NDArray[np.float64], NDArray[np.float64]]: Array of latitudes and longitudes in degrees.
    """
    x = states[:, 0]
    y = states[:, 1]
    z = states[:, 2]
    
    omega_e = 7.2921e-5
    theta = omega_e * times
    
    x_ecef = x * np.cos(theta) + y * np.sin(theta)
    y_ecef = -x * np.sin(theta) + y * np.cos(theta)
    z_ecef = z
    
    lon = np.arctan2(y_ecef, x_ecef)
    lat = np.arctan2(z_ecef, np.sqrt(x_ecef**2 + y_ecef**2))
    
    lon_deg = np.degrees(lon)
    lat_deg = np.degrees(lat)
    
    lon_deg = (lon_deg + 180) % 360 - 180
    
    return lat_deg, lon_deg

def coe_to_rv(a: float, e: float, i: float, raan: float, arg_p: float, ta: float, mu: float) -> NDArray[np.float64]:
    """
    Converts Keplerian Classical Orbital Elements to a Cartesian state vector (ECI).
    
    Args:
        a (float): Semi-major axis (km).
        e (float): Eccentricity.
        i (float): Inclination (radians).
        raan (float): Right Ascension of the Ascending Node (radians).
        arg_p (float): Argument of Periapsis (radians).
        ta (float): True Anomaly (radians).
        mu (float): Standard gravitational parameter (km^3/s^2).
        
    Returns:
        NDArray[np.float64]: The Cartesian state vector [x, y, z, v_x, v_y, v_z].
    """
    # 1. Semi-latus rectum
    p = a * (1 - e**2)
    
    # 2. Position magnitude and Perifocal (PQW) vectors
    r_mag = p / (1 + e * np.cos(ta))
    r_pqw = np.array([r_mag * np.cos(ta), r_mag * np.sin(ta), 0.0])
    v_pqw = np.array([-np.sqrt(mu / p) * np.sin(ta), 
                      np.sqrt(mu / p) * (e + np.cos(ta)), 
                      0.0])
    
    # 3. Apply 3-1-3 Rotation Matrix: PQW to ECI
    c_O, s_O = np.cos(raan), np.sin(raan)
    c_i, s_i = np.cos(i), np.sin(i)
    c_w, s_w = np.cos(arg_p), np.sin(arg_p)

    R = np.array([
        [c_O*c_w - s_O*s_w*c_i, -c_O*s_w - s_O*c_w*c_i,  s_O*s_i],
        [s_O*c_w + c_O*s_w*c_i, -s_O*s_w + c_O*c_w*c_i, -c_O*s_i],
        [s_w*s_i,                c_w*s_i,                c_i]
    ])
    
    return np.concatenate([R @ r_pqw, R @ v_pqw])

def rv_to_coe(state: NDArray[np.float64], mu: float) -> Tuple[float, float, float, float, float, float]:
    """
    Converts a Cartesian state vector (ECI) to Keplerian Classical Orbital Elements.
    
    Args:
        state (NDArray[np.float64]): The Cartesian state vector [x, y, z, v_x, v_y, v_z].
        mu (float): Standard gravitational parameter (km^3/s^2).
        
    Returns:
        Tuple[float, float, float, float, float, float]: 
            (a, e, i, raan, arg_p, ta)
            a: Semi-major axis (km)
            e: Eccentricity
            i: Inclination (radians)
            raan: Right Ascension of the Ascending Node (radians)
            arg_p: Argument of Periapsis (radians)
            ta: True Anomaly (radians)
    """
    r_vec = state[:3]
    v_vec = state[3:]
    
    r = np.linalg.norm(r_vec)
    v = np.linalg.norm(v_vec)
    vr = np.dot(r_vec, v_vec)
    
    h_vec = np.cross(r_vec, v_vec)
    h = np.linalg.norm(h_vec)
    
    n_vec = np.array([-h_vec[1], h_vec[0], 0.0])
    n = np.linalg.norm(n_vec)
    
    e_vec = ((v**2 - mu / r) * r_vec - vr * v_vec) / mu
    e = np.linalg.norm(e_vec)
    
    energy = (v**2) / 2.0 - (mu / r)
    
    if abs(e - 1.0) < 1e-10:
        a = np.inf  # Parabolic orbit
    else:
        a = -mu / (2.0 * energy)
        
    i = np.arccos(np.clip(h_vec[2] / h, -1.0, 1.0))
    
    # RAAN
    if n > 1e-10:
        raan = np.arccos(np.clip(n_vec[0] / n, -1.0, 1.0))
        if n_vec[1] < 0:
            raan = 2 * np.pi - raan
    else:
        raan = 0.0
        
    # Argument of Periapsis
    if n > 1e-10 and e > 1e-10:
        arg_p = np.arccos(np.clip(np.dot(n_vec, e_vec) / (n * e), -1.0, 1.0))
        if e_vec[2] < 0:
            arg_p = 2 * np.pi - arg_p
    elif n <= 1e-10 and e > 1e-10:
        arg_p = np.arccos(np.clip(e_vec[0] / e, -1.0, 1.0))
        if e_vec[1] < 0:
            arg_p = 2 * np.pi - arg_p
    else:
        arg_p = 0.0
        
    # True Anomaly
    if e > 1e-10:
        ta = np.arccos(np.clip(np.dot(e_vec, r_vec) / (e * r), -1.0, 1.0))
        if vr < 0:
            ta = 2 * np.pi - ta
    else:
        ta = 0.0
            
    return float(a), float(e), float(i), float(raan), float(arg_p), float(ta)

class TimeConverter:
    """Utility class to convert various time units to seconds."""
    
    @staticmethod
    def to_seconds(value: float, unit: str) -> float:
        """
        Converts the given value to seconds.
        
        Args:
            value (float): The time magnitude.
            unit (str): The unit ('Seconds', 'Minutes', 'Hours', 'Days').
            
        Returns:
            float: Time in seconds.
        """
        multipliers = {
            'Seconds': 1.0,
            'Minutes': 60.0,
            'Hours': 3600.0,
            'Days': 86400.0
        }
        if unit not in multipliers:
            raise ValueError(f"Unknown time unit {unit}. Must be one of {list(multipliers.keys())}")
        return value * multipliers[unit]

class OrbitalConverter:
    """Utility wrapper for common orbital coordinate conversions."""
    
    @staticmethod
    def from_cartesian_to_keplerian(state: NDArray[np.float64], mu: float) -> Tuple[float, float, float, float, float, float]:
        """Convert Cartesian ECI to Keplerian Elements."""
        return rv_to_coe(state, mu)

    @staticmethod
    def from_keplerian_to_cartesian(a: float, e: float, i: float, raan: float, arg_p: float, ta: float, mu: float) -> NDArray[np.float64]:
        """Convert Keplerian Elements to Cartesian ECI."""
        return coe_to_rv(a, e, i, raan, arg_p, ta, mu)