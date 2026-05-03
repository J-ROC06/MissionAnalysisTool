import numpy as np
from numpy.typing import NDArray

AU_KM = 149597870.7

def get_jd(t_sec: float, epoch_jd: float = 2451545.0) -> float:
    """Converts simulation seconds to Julian Date. Defaults to J2000 epoch."""
    return epoch_jd + (t_sec / 86400.0)

def get_sun_eci(jd: float) -> NDArray[np.float64]:
    """Calculates the Sun's geocentric ECI position vector (km) using low-precision analytical model."""
    T = (jd - 2451545.0) / 36525.0
    
    L = np.radians((280.460 + 36000.771 * T) % 360)
    M = np.radians((357.5277233 + 35999.05034 * T) % 360)
    
    lamb = L + np.radians(1.914666471 * np.sin(M) + 0.019994643 * np.sin(2 * M))
    eps = np.radians(23.439291 - 0.0130042 * T)
    
    r_sun_au = 1.000140612 - 0.016708617 * np.cos(M) - 0.000139589 * np.cos(2 * M)
    r_km = r_sun_au * AU_KM
    
    x = r_km * np.cos(lamb)
    y = r_km * np.cos(eps) * np.sin(lamb)
    z = r_km * np.sin(eps) * np.sin(lamb)
    
    return np.array([x, y, z], dtype=np.float64)

def get_moon_eci(jd: float) -> NDArray[np.float64]:
    """Calculates the Moon's geocentric ECI position vector (km) using simplified Meeus algorithm."""
    T = (jd - 2451545.0) / 36525.0
    
    D = np.radians((297.850 + 445267.1115 * T) % 360)
    M = np.radians((357.529 + 35999.050 * T) % 360)     # Sun's mean anomaly
    Mp = np.radians((134.963 + 477198.8675 * T) % 360)  # Moon's mean anomaly
    F = np.radians((93.272 + 483202.0175 * T) % 360)
    Lp = (218.316 + 481267.8813 * T) % 360
    
    lamb = Lp + 6.289 * np.sin(Mp) + 1.274 * np.sin(2*D - Mp) \
           + 0.658 * np.sin(2*D) + 0.214 * np.sin(2*Mp) - 0.186 * np.sin(M) - 0.114 * np.sin(2*F)
           
    beta = 5.128 * np.sin(F) + 0.280 * np.sin(Mp + F) \
           + 0.277 * np.sin(Mp - F) + 0.173 * np.sin(2*D - F)
           
    dist_km = 385000.56 - 20905 * np.cos(Mp) - 3699 * np.cos(2*D - Mp) - 2956 * np.cos(2*D)
    
    lamb_r = np.radians(lamb)
    beta_r = np.radians(beta)
    eps = np.radians(23.439291 - 0.0130042 * T)
    
    x_ecl = dist_km * np.cos(beta_r) * np.cos(lamb_r)
    y_ecl = dist_km * np.cos(beta_r) * np.sin(lamb_r)
    z_ecl = dist_km * np.sin(beta_r)
    
    return np.array([
        x_ecl,
        y_ecl * np.cos(eps) - z_ecl * np.sin(eps),
        y_ecl * np.sin(eps) + z_ecl * np.cos(eps)
    ], dtype=np.float64)