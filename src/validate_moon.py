import numpy as np
from core.ephemeris import SpiceManager

def test_moon_position():
    print("Initializing SPICE Manager...")
    sm = SpiceManager()
    
    try:
        sm.load_kernels()
    except FileNotFoundError as e:
        print("Validation Skipped:", e)
        print("Please download 'naif0012.tls', 'pck00010.tpc', and 'de440.bsp' into the 'kernels/' directory to run this test.")
        return

    # Convert UTC to Ephemeris Time
    target_date = "2026-04-05T00:00:00"
    et = sm.utc_to_et(target_date)
    
    # Get Moon's position relative to Earth in J2000
    pos_km = sm.get_body_pos("MOON", et)
    dist_km = np.linalg.norm(pos_km)
    
    print(f"Date: {target_date} UTC")
    print(f"Moon ECI Position (km): {pos_km}")
    print(f"Moon Distance: {dist_km:.2f} km")
    
    # Real-world validation logic
    assert 350000 <= dist_km <= 410000, f"Distance {dist_km} km is outside expected lunar bounds!"
    print("Validation Successful: Moon distance closely matches real-world expectations (~384,400 km).")

if __name__ == "__main__":
    test_moon_position()