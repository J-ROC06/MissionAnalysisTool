import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

@pytest.fixture
def earth_mu() -> float:
    """Standard gravitational parameter of Earth (km^3/s^2)."""
    return 398600.4418

@pytest.fixture
def earth_r_e() -> float:
    """Standard Earth equatorial radius (km)."""
    return 6378.137