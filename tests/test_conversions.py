import os
import sys
import pytest
import numpy as np

# Ensure parent directory is in the path to import the workbench modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from conversions import coe_to_rv, rv_to_coe

def test_coe_rv_inversion(earth_mu):
    """Test that coe_to_rv and rv_to_coe are strict inverses for a standard orbit."""
    a_in = 7000.0
    e_in = 0.05
    i_in = np.radians(45.0)
    raan_in = np.radians(30.0)
    arg_p_in = np.radians(60.0)
    ta_in = np.radians(90.0)
    
    # Convert to Cartesian
    state = coe_to_rv(a_in, e_in, i_in, raan_in, arg_p_in, ta_in, earth_mu)
    
    # Convert back to Keplerian
    a_out, e_out, i_out, raan_out, arg_p_out, ta_out = rv_to_coe(state, earth_mu)
    
    # Verify they match closely
    assert a_out == pytest.approx(a_in, rel=1e-8)
    assert e_out == pytest.approx(e_in, rel=1e-8)
    assert i_out == pytest.approx(i_in, rel=1e-8)
    assert raan_out == pytest.approx(raan_in, rel=1e-8)
    assert arg_p_out == pytest.approx(arg_p_in, rel=1e-8)
    assert ta_out == pytest.approx(ta_in, rel=1e-8)

def test_circular_equatorial(earth_mu):
    """Tests edge case handling in rv_to_coe for circular (e=0) equatorial (i=0) orbits."""
    # For strictly circular equatorial orbits, angles like RAAN and arg_p become undefined
    # and our algorithm is designed to gracefully absorb them into zeroes instead of throwing NaNs.
    state = coe_to_rv(7000.0, 0.0, 0.0, 0.0, 0.0, np.radians(90.0), earth_mu)
    a_out, e_out, i_out, _, _, _ = rv_to_coe(state, earth_mu)

    assert a_out == pytest.approx(7000.0, rel=1e-8)
    assert e_out < 1e-10
    assert i_out < 1e-10