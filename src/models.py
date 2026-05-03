import numpy as np
from dataclasses import dataclass
from numpy.typing import NDArray

@dataclass
class Trajectory:
    """
    Data model representing a propagated orbital trajectory.

    Attributes:
        time_vector (NDArray[np.float64]): 1D array of time points corresponding 
            to the integration steps.
        state_matrix (NDArray[np.float64]): Nx6 array representing the state vector 
            [x, y, z, v_x, v_y, v_z] at each time step.
        collision (bool): Flag indicating if the trajectory ended in a ground impact.
    """
    time_vector: NDArray[np.float64]
    state_matrix: NDArray[np.float64]
    collision: bool = False
