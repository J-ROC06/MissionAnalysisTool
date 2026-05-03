import os
import sys
import pytest
import numpy as np

# Ensure parent directory is in the path to import the workbench modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from env_models import get_density

def test_get_density_reference():
    """At reference altitude 400km, density should exactly match rho0."""
    rho = get_density(400.0)
    assert rho == pytest.approx(2.72e-12)

def test_get_density_decay():
    """Density at a higher altitude should decrease exponentially."""
    rho_400 = get_density(400.0)
    rho_500 = get_density(500.0)
    
    assert rho_500 < rho_400
    assert rho_500 == pytest.approx(2.72e-12 * np.exp(-100.0 / 58.2))