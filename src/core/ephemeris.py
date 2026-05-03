import os
import sys
import threading
import numpy as np
import spiceypy as spice

def get_base_dir():
    """Get absolute path to resource, works for dev and for PyInstaller"""
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return sys._MEIPASS
    return os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class SpiceManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(SpiceManager, cls).__new__(cls)
                cls._instance._kernels_loaded = False
        return cls._instance

    def load_kernels(self):
        with self._lock:
            if not self._kernels_loaded:
                try:
                    base_dir = get_base_dir()
                    tls_path = os.path.abspath(os.path.join(base_dir, 'kernels', 'naif0012.tls'))
                    tpc_path = os.path.abspath(os.path.join(base_dir, 'kernels', 'pck00011.tpc'))
                    bsp_path = os.path.abspath(os.path.join(base_dir, 'kernels', 'de440.bsp'))
                    
                    for path in [tls_path, tpc_path, bsp_path]:
                        if not os.path.exists(path):
                            raise FileNotFoundError(f"Missing kernel file: {path}")
                        print(f"Loading SPICE kernel: {path}")
                        spice.furnsh(path)
                    
                    # Kernel Pool Audit
                    num_kernels = spice.ktotal('ALL')
                    loaded_files = [spice.kdata(i, 'ALL')[0] for i in range(num_kernels)]
                    print(f"SPICE Debug: {num_kernels} kernels loaded.")
                    print(f"Files: {loaded_files}")
                    
                    if not any('pck00011.tpc' in f or 'pck00010.tpc' in f for f in loaded_files):
                        raise RuntimeError(f"PCK kernel is missing from loaded files! Loaded: {loaded_files}")
                        
                    self._kernels_loaded = True
                except Exception as e:
                    raise FileNotFoundError(f"Failed to load SPICE kernels: {e}")

    def utc_to_et(self, utc_str: str) -> float:
        with self._lock:
            return spice.utc2et(utc_str)

    def jd_to_et(self, jd: float) -> float:
        with self._lock:
            return spice.unitim(jd, 'JED', 'ET')

    def get_body_pos(self, target: str, et: float, obs: str = 'EARTH', frame: str = 'J2000'):
        with self._lock:
            state, _ = spice.spkezr(target, et, frame, 'NONE', obs)
            return np.array(state[:3], dtype=np.float64)
            
    def get_gm(self, body: str) -> float:
        with self._lock:
            _, values = spice.bodvrd(body, 'GM', 1)
            return values[0]
