import numpy as np
from typing import Optional, Literal, Union
from scipy.integrate import solve_ivp
from numpy.typing import NDArray

from physics_engine import perturbed_rhs
from models import Trajectory
from conversions import coe_to_rv
from validators import validate_keplerian, validate_cartesian

# Assuming a base AstroPlugin interface exists in the core app.
# If it's a dedicated core package, it would look like: 
# from astro_workbench.core.plugin_system import AstroPlugin
class AstroPlugin:
    """Base interface for Astro-Workbench plugins."""
    def initialize(self, *args, **kwargs):
        pass
    def run(self, *args, **kwargs):
        pass


class PointMassPropagator(AstroPlugin):
    """
    High-Fidelity Propagator Core plugin for Astro-Workbench.
    
    Provides high-fidelity orbital propagation using NumPy-optimized physics
    and Scipy integration routines. Designed for Entry Points dynamic discovery.
    """
    
    def __init__(self):
        """Pre-allocates the configuration variables."""
        self.mu: Optional[float] = None
        self.method: Literal['RK45', 'DOP853'] = 'RK45'
        self.atol: float = 1e-12
        self.rtol: float = 1e-12
        self.settings: dict = {}

    def initialize(
        self, 
        mu: float, 
        method: Literal['RK45', 'DOP853'] = 'RK45', 
        atol: float = 1e-12, 
        rtol: float = 1e-12,
        settings: Optional[dict] = None
    ) -> None:
        """
        Initializes the propagator with physical parameters and integrator settings.
        
        Args:
            mu (float): Standard gravitational parameter.
            method (Literal['RK45', 'DOP853']): Integration method. Defaults to 'RK45'.
            atol (float): Absolute tolerance. Defaults to 1e-12.
            rtol (float): Relative tolerance. Defaults to 1e-12.
            settings (Optional[dict]): Mission configuration payload for perturbation toggles.
        """
        self.mu = mu
        self.method = method
        self.atol = atol
        self.rtol = rtol
        self.settings = settings or {}
        self.settings['mu'] = mu  # Guarantee mu is in settings for physics engine

    def run(
        self, 
        t_span: tuple[float, float], 
        initial_state: NDArray[np.float64], 
        t_eval: Optional[NDArray[np.float64]] = None
    ) -> Trajectory:
        """
        Executes the high-performance orbital propagation.
        
        Args:
            t_span (tuple[float, float]): Interval of integration (t0, tf).
            initial_state (NDArray[np.float64]): Initial state vector [x, y, z, v_x, v_y, v_z].
            t_eval (Optional[NDArray[np.float64]]): Times at which to store the computed solution.
        
        Returns:
            Trajectory: A dataclass containing the 1D time_vector and Nx6 state_matrix.
            
        Raises:
            ValueError: If `initialize()` hasn't been called to set `mu`.
            RuntimeError: If the numerical integration fails.
        """
        if self.mu is None:
            raise ValueError("Propagator must be initialized with a 'mu' value before running.")

        # Pre-allocate time steps dynamically based on orbital period to prevent visual aliasing
        if t_eval is None:
            v_sq = np.sum(initial_state[3:]**2)
            r = np.linalg.norm(initial_state[:3])
            # Semi-major axis calculation (vis-viva)
            sma_inv = 2.0 / r - v_sq / self.mu
            a = 1.0 / sma_inv if sma_inv > 0 else r 
            period_sec = 2 * np.pi * np.sqrt(abs(a)**3 / self.mu)
            
            orbits = (t_span[1] - t_span[0]) / period_sec
            num_points = int(min(max(1000, orbits * 150), 35000))
            t_eval = np.linspace(t_span[0], t_span[1], num_points)

        # Detect if we hit the earth to prevent infinite loops decaying into singularity
        def collision_event(t, y, *args):
            return np.linalg.norm(y[:3]) - 6371.0
        collision_event.terminal = True
        collision_event.direction = -1

        # Execute Scipy's solve_ivp
        result = solve_ivp(
            fun=perturbed_rhs,
            t_span=t_span,
            y0=initial_state,
            method=self.method,
            t_eval=t_eval,
            events=collision_event,
            atol=self.atol,
            rtol=self.rtol,
            args=(self.settings,)
        )

        if not result.success:
            raise RuntimeError(f"Numerical integration failed: {result.message}")

        # solve_ivp returns result.y as a 6xN matrix.
        # We transpose it to provide the required Nx6 state_matrix.
        state_matrix = result.y.T

        return Trajectory(
            time_vector=result.t,
            state_matrix=state_matrix,
            collision=(result.status == 1)
        )

    def propagate_flexible(
        self, 
        input_data: Union[tuple, list, NDArray[np.float64]], 
        t_span: tuple[float, float], 
        mode: Literal['CARTESIAN', 'KEPLERIAN'] = 'CARTESIAN',
        t_eval: Optional[NDArray[np.float64]] = None
    ) -> Trajectory:
        """
        Flexible wrapper to propagate orbits from multiple coordinate systems.
        
        Args:
            input_data: The initial state data. If CARTESIAN, expects a length-6 sequence. 
                        If KEPLERIAN, expects a tuple of (a, e, i, raan, arg_p, ta).
            t_span: Interval of integration (t0, tf).
            mode: Initialization coordinate system.
            t_eval: Times at which to store the computed solution.
            
        Returns:
            Trajectory: The propagated orbital data.
        """
        if self.mu is None:
            raise ValueError("Propagator must be initialized with a 'mu' value before running.")
            
        if mode == 'KEPLERIAN':
            a, e, i, raan, arg_p, ta = input_data
            validate_keplerian(a, e)
            initial_state = coe_to_rv(a, e, i, raan, arg_p, ta, self.mu)
            
        elif mode == 'CARTESIAN':
            initial_state = np.asarray(input_data, dtype=np.float64)
            validate_cartesian(initial_state)
        else:
            raise ValueError(f"Unknown propagation mode: {mode}")
            
        return self.run(t_span=t_span, initial_state=initial_state, t_eval=t_eval)
