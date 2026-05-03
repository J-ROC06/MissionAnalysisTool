import os
import datetime
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List
import numpy as np

from models import Trajectory

@dataclass
class SimulationRun:
    """Historical record for a single simulation trajectory state."""
    id: str
    name: str
    timestamp: str
    raw_inputs: Dict[str, Any]
    trajectory: Trajectory
    registry: Dict[str, Any]
    collision: bool

class WorkspaceManager:
    """Manages multi-session simulation states and rigidly formatted exports."""
    
    def __init__(self):
        self.runs: Dict[str, SimulationRun] = {}
        
    def add_run(self, run: SimulationRun) -> None:
        self.runs[run.id] = run
        
    def get_run(self, run_id: str) -> SimulationRun:
        return self.runs[run_id]

    def export_runs(self, selected_ids: List[str], filepath: str) -> None:
        """
        Exports multiple runs to a single text file using the strict Metadata Header requirement.
        """
        with open(filepath, 'w') as f:
            for run_id in selected_ids:
                if run_id not in self.runs:
                    continue
                run = self.runs[run_id]
                
                f.write("====================================================\n")
                f.write(f"Mission Name: {run.name}\n")
                f.write(f"Timestamp: {run.timestamp}\n")
                f.write(f"Collision Status: {'Yes (Impact)' if run.collision else 'No'}\n")
                f.write("--- Initial Inputs ---\n")
                
                inputs = run.raw_inputs
                f.write(f"Mode Executed: {inputs.get('mode', 'N/A')}\n")
                f.write(f"Units Used: {inputs.get('dur_val', 0)} {inputs.get('dur_unit', 'N/A')}\n")
                
                kep = inputs.get('keplerian', {})
                f.write("Keplerian: " + ", ".join([f"{k}: {v}" for k, v in kep.items()]) + "\n")
                
                cart = inputs.get('cartesian', {})
                f.write("Cartesian: " + ", ".join([f"{k}: {v}" for k, v in cart.items()]) + "\n")
                f.write("----------------------------------------------------\n")
                
                # Standard Column Requirements
                headers = ["Time", "X", "Y", "Z", "Lat", "Lon", "Alt"]
                f.write("{:<15} | {:<15} | {:<15} | {:<15} | {:<15} | {:<15} | {:<15}\n".format(*headers))
                f.write("-" * 115 + "\n")
                
                reg = run.registry
                times = reg.get("Time (s)", [])
                x = run.trajectory.state_matrix[:, 0]
                y = run.trajectory.state_matrix[:, 1]
                z = run.trajectory.state_matrix[:, 2]
                lat = reg.get("Latitude (deg)", [])
                lon = reg.get("Longitude (deg)", [])
                alt = reg.get("Altitude (km)", [])
                
                for i in range(len(times)):
                    row = [float(times[i]), float(x[i]), float(y[i]), float(z[i]), 
                           float(lat[i]), float(lon[i]), float(alt[i])]
                    f.write("{:<15.6f} | {:<15.6f} | {:<15.6f} | {:<15.6f} | {:<15.6f} | {:<15.6f} | {:<15.6f}\n".format(*row))
                f.write("\n\n")
