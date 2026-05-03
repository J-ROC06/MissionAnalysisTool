import numpy as np
from numpy.typing import NDArray

R_E = 6378.137  # Earth radius in km

def validate_keplerian(a: float, e: float) -> None:
    """
    Validates Keplerian orbital elements for closed, Earth-centered orbits.
    """
    if e >= 1.0 or e < 0.0:
        raise ValueError(f"Eccentricity e={e} must be between 0 and 1.0 (closed orbits only).")
        
    if a <= R_E:
        raise ValueError(f"Semi-major axis a={a} must be strictly greater than Earth's radius ({R_E} km).")

def validate_cartesian(state: NDArray[np.float64]) -> None:
    """
    Validates a Cartesian state vector.
    """
    if state.shape != (6,):
        raise ValueError(f"Cartesian state vector must have exactly 6 elements, got {state.shape}.")