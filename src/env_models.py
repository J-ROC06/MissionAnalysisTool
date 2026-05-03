import numpy as np

def get_density(h_km: float) -> float:
    """
    Calculates atmospheric density using a simple Exponential Atmosphere Model.
    
    Args:
        h_km (float): Altitude above Earth's surface in kilometers.
        
    Returns:
        float: Atmospheric density in kg/m^3.
    """
    # Reference values for Low Earth Orbit (~400km)
    h0 = 400.0               # Reference altitude (km)
    rho0 = 2.72e-12          # Reference density (kg/m^3)
    H = 58.2                 # Scale height (km)
    
    # Exponential falloff of density
    return rho0 * np.exp(-(h_km - h0) / H)