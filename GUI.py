import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))
import threading
import uuid
import datetime
import numpy as np
import io
import base64
import json
import eel

from propagator_plugin import PointMassPropagator
from conversions import rv_to_coe, eci_to_lla, TimeConverter, OrbitalConverter
from workspace import WorkspaceManager, SimulationRun
from core.ephemeris import SpiceManager

workspace = WorkspaceManager()
sidebar_check_vars = {} # run_id -> bool
active_analytics = [] # List of dicts for analytics

@eel.expose
def initiate_simulation(params):
    def run_thread():
        try:
            dur_val = float(params.get('dur_val', 1.0))
            dur_unit = params.get('dur_unit', 'Days')
            duration_sec = TimeConverter.to_seconds(dur_val, dur_unit)
            
            settings = {
                'use_j2': params.get('use_j2'),
                'use_drag': params.get('use_drag'),
                'use_srp': params.get('use_srp'),
                'use_third_body': params.get('use_third_body'),
                'm': float(params.get('mass', 100)),
                'A': float(params.get('area', 1.0)),
                'Cd': float(params.get('cd', 2.2)),
                'Cr': float(params.get('cr', 1.5)),
                'epoch_jd': 2451545.0
            }
            
            a = float(params.get('a', 7000))
            e = float(params.get('e', 0.001))
            i = np.radians(float(params.get('i', 45)))
            raan = np.radians(float(params.get('raan', 0)))
            arg_p = np.radians(float(params.get('arg_p', 0)))
            ta = np.radians(float(params.get('ta', 0)))
            input_data = (a, e, i, raan, arg_p, ta)
            
            if settings.get('use_third_body') or settings.get('use_srp'):
                SpiceManager().load_kernels()
            
            propagator = PointMassPropagator()
            propagator.initialize(mu=398600.4418, method='DOP853', settings=settings)
            trajectory = propagator.propagate_flexible(input_data, (0.0, duration_sec), 'KEPLERIAN')
            
            p = trajectory.state_matrix[:, :3]
            v = trajectory.state_matrix[:, 3:]
            lat, lon = eci_to_lla(trajectory.state_matrix, trajectory.time_vector)
            ecc, inc, ta_list = [], [], []
            earth_mu = 398600.4418
            for state in trajectory.state_matrix:
                try:
                    a_c, e_c, i_c, raan_c, arg_p_c, ta_c = rv_to_coe(state, earth_mu)
                    ecc.append(e_c)
                    inc.append(np.degrees(i_c))
                    ta_list.append(np.degrees(ta_c))
                except:
                    ecc.append(np.nan); inc.append(np.nan); ta_list.append(np.nan)
                    
            reg = {
                "Time (s)": trajectory.time_vector.tolist(),
                "Altitude (km)": (np.linalg.norm(p, axis=1) - 6378.137).tolist(),
                "Radius Vector Mag (km)": np.linalg.norm(p, axis=1).tolist(),
                "Velocity Mag (km/s)": np.linalg.norm(v, axis=1).tolist(),
                "Latitude (deg)": lat.tolist(), 
                "Longitude (deg)": lon.tolist(),
                "True Anomaly (deg)": ta_list,
                "Eccentricity": ecc, 
                "Inclination (deg)": inc
            }
            
            run_id = str(uuid.uuid4())
            mission_name_param = params.get('mission_name', '').strip()
            name = mission_name_param if mission_name_param else f"Sim Run {len(workspace.runs) + 1}"
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            sim = SimulationRun(run_id, name, ts, params, trajectory, reg, trajectory.collision)
            workspace.add_run(sim)
            sidebar_check_vars[run_id] = True
            
            _update_frontend_registry()
            _redraw_dynamics_plots()
            
            eel.enableInitiateBtn()()
        except Exception as ex:
            print("Error during propagation:", ex)
            eel.enableInitiateBtn(str(ex))()

    threading.Thread(target=run_thread, daemon=True).start()
    return "Started"

def _update_frontend_registry():
    runs = []
    for run_id, run in workspace.runs.items():
        runs.append({
            "id": run_id,
            "name": run.name,
            "timestamp": run.timestamp,
            "checked": sidebar_check_vars.get(run_id, False)
        })
    eel.updateRunRegistry(runs)()
    
@eel.expose
def toggle_run(run_id, is_checked):
    sidebar_check_vars[run_id] = is_checked
    _redraw_dynamics_plots()
    
def _redraw_dynamics_plots():
    selected_ids = [k for k, v in sidebar_check_vars.items() if v]
    
    if not selected_ids:
        eel.updatePlots(None, None)()
        return
        
    colors = ['#8EFF71', '#00F1FE', '#FF6B6B', '#FCA311', '#B388EB']
    all_run_ids = list(workspace.runs.keys())
    
    traces_3d = []
    traces_2d = []
    
    for run_id in selected_ids:
        run = workspace.get_run(run_id)
        traj = run.trajectory
        run_index = all_run_ids.index(run_id)
        c = colors[run_index % len(colors)]
        
        x = traj.state_matrix[:, 0].tolist()
        y = traj.state_matrix[:, 1].tolist()
        z = traj.state_matrix[:, 2].tolist()
        
        traces_3d.append({
            'type': 'scatter3d',
            'mode': 'lines',
            'x': x, 'y': y, 'z': z,
            'line': {'color': c, 'width': 3},
            'name': run.name
        })
        
        lat, lon = eci_to_lla(traj.state_matrix, traj.time_vector)
        wrap_indices = np.where(np.abs(np.diff(lon)) > 180)[0]
        lon_plot = np.insert(lon, wrap_indices + 1, np.nan).tolist()
        lat_plot = np.insert(lat, wrap_indices + 1, np.nan).tolist()
        
        # Replace np.nan with None for JSON serialization
        lon_plot = [v if not np.isnan(v) else None for v in lon_plot]
        lat_plot = [v if not np.isnan(v) else None for v in lat_plot]
        
        traces_2d.append({
            'type': 'scattergeo',
            'mode': 'lines',
            'lon': lon_plot,
            'lat': lat_plot,
            'line': {'color': c, 'width': 2},
            'name': run.name
        })
        
        # Always plot the final satellite position for 2D (fixes visibility for geostationary point-orbits)
        traces_2d.append({
            'type': 'scattergeo', 'mode': 'markers',
            'lon': [lon[-1] if not np.isnan(lon[-1]) else 0],
            'lat': [lat[-1] if not np.isnan(lat[-1]) else 0],
            'marker': {'color': '#ffffff', 'size': 6, 'line': {'color': c, 'width': 2}},
            'showlegend': False, 'hoverinfo': 'skip'
        })
        
        if traj.collision:
            traces_3d.append({
                'type': 'scatter3d', 'mode': 'markers',
                'x': [x[-1]], 'y': [y[-1]], 'z': [z[-1]],
                'marker': {'color': '#FF6B6B', 'size': 5, 'symbol': 'x'},
                'showlegend': False
            })
            traces_2d.append({
                'type': 'scattergeo', 'mode': 'markers',
                'lon': [lon[-1] if not np.isnan(lon[-1]) else 0], 
                'lat': [lat[-1] if not np.isnan(lat[-1]) else 0],
                'marker': {'color': '#FF6B6B', 'size': 8, 'symbol': 'x'},
                'showlegend': False
            })

    u = np.linspace(0, 2 * np.pi, 30)
    v = np.linspace(0, np.pi, 30)
    x_earth = 6378.137 * np.outer(np.cos(u), np.sin(v))
    y_earth = 6378.137 * np.outer(np.sin(u), np.sin(v))
    z_earth = 6378.137 * np.outer(np.ones(np.size(u)), np.cos(v))
    traces_3d.append({
        'type': 'surface',
        'x': x_earth.tolist(), 'y': y_earth.tolist(), 'z': z_earth.tolist(),
        'colorscale': [[0, '#001b3a'], [1, '#001b3a']],
        'showscale': False, 'opacity': 0.8, 'hoverinfo': 'skip'
    })

    # Add Latitude / Longitude lines (Graticules)
    for lat_deg in range(-75, 90, 15):
        lat_rad = np.radians(lat_deg)
        x_lat = 6380.0 * np.cos(lat_rad) * np.cos(u) # slightly larger radius to prevent z-fighting
        y_lat = 6380.0 * np.cos(lat_rad) * np.sin(u)
        z_lat = 6380.0 * np.sin(lat_rad) * np.ones_like(u)
        traces_3d.append({
            'type': 'scatter3d', 'mode': 'lines',
            'x': x_lat.tolist(), 'y': y_lat.tolist(), 'z': z_lat.tolist(),
            'line': {'color': 'rgba(255,255,255,0.04)', 'width': 1},
            'showlegend': False, 'hoverinfo': 'skip'
        })
        
    v_lon = np.linspace(0, 2 * np.pi, 50)
    for lon_deg in range(0, 360, 15):
        lon_rad = np.radians(lon_deg)
        x_lon = 6380.0 * np.cos(v_lon) * np.cos(lon_rad)
        y_lon = 6380.0 * np.cos(v_lon) * np.sin(lon_rad)
        z_lon = 6380.0 * np.sin(v_lon)
        traces_3d.append({
            'type': 'scatter3d', 'mode': 'lines',
            'x': x_lon.tolist(), 'y': y_lon.tolist(), 'z': z_lon.tolist(),
            'line': {'color': 'rgba(255,255,255,0.04)', 'width': 1},
            'showlegend': False, 'hoverinfo': 'skip'
        })
        
    # Add Explicit ECI Axes
    axis_length = 10000.0
    traces_3d.append({
        'type': 'scatter3d', 'mode': 'lines+text',
        'x': [0, axis_length], 'y': [0, 0], 'z': [0, 0],
        'line': {'color': 'rgba(150, 150, 150, 0.4)', 'width': 2},
        'text': ['', 'X (ECI)'], 'textposition': 'middle right',
        'textfont': {'color': 'rgba(150, 150, 150, 0.7)', 'size': 10},
        'showlegend': False, 'hoverinfo': 'skip'
    })
    traces_3d.append({
        'type': 'scatter3d', 'mode': 'lines+text',
        'x': [0, 0], 'y': [0, axis_length], 'z': [0, 0],
        'line': {'color': 'rgba(150, 150, 150, 0.4)', 'width': 2},
        'text': ['', 'Y (ECI)'], 'textposition': 'middle right',
        'textfont': {'color': 'rgba(150, 150, 150, 0.7)', 'size': 10},
        'showlegend': False, 'hoverinfo': 'skip'
    })
    traces_3d.append({
        'type': 'scatter3d', 'mode': 'lines+text',
        'x': [0, 0], 'y': [0, 0], 'z': [0, axis_length],
        'line': {'color': 'rgba(150, 150, 150, 0.4)', 'width': 2},
        'text': ['', 'Z (ECI)'], 'textposition': 'top center',
        'textfont': {'color': 'rgba(150, 150, 150, 0.7)', 'size': 10},
        'showlegend': False, 'hoverinfo': 'skip'
    })

    layout_3d = {
        'paper_bgcolor': 'rgba(0,0,0,0)',
        'plot_bgcolor': 'rgba(0,0,0,0)',
        'margin': {'l':0, 'r':0, 'b':0, 't':0},
        'scene': {
            'aspectmode': 'data',
            'xaxis': {'visible': False},
            'yaxis': {'visible': False},
            'zaxis': {'visible': False},
            'bgcolor': 'rgba(0,0,0,0)',
            'camera': {'eye': {'x': 1.5, 'y': 1.5, 'z': 0.5}}
        },
        'showlegend': True,
        'legend': {'font': {'color': 'white'}, 'yanchor': 'top', 'y': 0.99, 'xanchor': 'left', 'x': 0.01}
    }
    
    layout_2d = {
        'paper_bgcolor': 'rgba(0,0,0,0)',
        'plot_bgcolor': 'rgba(0,0,0,0)',
        'margin': {'l':0, 'r':0, 'b':0, 't':0},
        'geo': {
            'bgcolor': 'rgba(0,0,0,0)',
            'showcoastlines': True, 'coastlinecolor': '#3f4a39',
            'showland': True, 'landcolor': '#1c1b1b',
            'showocean': True, 'oceancolor': '#0e0e0e',
            'projection': {'type': 'equirectangular'}
        },
        'showlegend': False
    }

    eel.updatePlots({'data': traces_3d, 'layout': layout_3d}, {'data': traces_2d, 'layout': layout_2d})()
    
    if active_analytics:
        _redraw_analytics()

@eel.expose
def add_overlay_plot(xk, yk):
    if not xk or not yk: return
    active_analytics.append({'xk': xk, 'yk': yk})
    _redraw_analytics()

@eel.expose
def clear_analytics():
    global active_analytics
    active_analytics = []
    _redraw_analytics()
    
def _redraw_analytics():
    selected_ids = [k for k, v in sidebar_check_vars.items() if v]
    plots_data = []
    colors = ['#8EFF71', '#00F1FE', '#FF6B6B', '#FCA311', '#B388EB']
    all_run_ids = list(workspace.runs.keys())
    
    for analytic in active_analytics:
        xk, yk = analytic['xk'], analytic['yk']
        traces = []
        for run_id in selected_ids:
            run = workspace.get_run(run_id)
            run_index = all_run_ids.index(run_id)
            x_data = run.registry[xk]
            y_data = run.registry[yk]
            
            x_clean = [v if not np.isnan(v) else None for v in x_data]
            y_clean = [v if not np.isnan(v) else None for v in y_data]
            
            traces.append({
                'type': 'scatter',
                'mode': 'lines',
                'x': x_clean,
                'y': y_clean,
                'line': {'color': colors[run_index % len(colors)], 'width': 2},
                'name': run.name
            })
            
        layout = {
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'margin': {'l':40, 'r':20, 'b':40, 't':20},
            'xaxis': {'color': '#889481', 'gridcolor': '#2a2a2a', 'zeroline': False, 'automargin': True},
            'yaxis': {'color': '#889481', 'gridcolor': '#2a2a2a', 'zeroline': False, 'automargin': True},
            'showlegend': False
        }
        
        plots_data.append({
            "title": f"{yk.split(' ')[0]} VS {xk.split(' ')[0]}",
            "x_label": xk,
            "y_label": yk,
            "data": traces,
            "layout": layout
        })
        
    eel.renderAnalyticsPlots(plots_data)()

@eel.expose
def export_txt(filepath=None):
    selected_ids = [k for k, v in sidebar_check_vars.items() if v]
    if not selected_ids:
        return
    
    if not filepath:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.attributes("-topmost", True)
        root.withdraw()
        filepath = filedialog.asksaveasfilename(parent=root, defaultextension=".txt", title="Export Runs")
        
    if filepath:
        try:
            workspace.export_runs(selected_ids, filepath)
        except Exception as e:
            print("Export Error:", e)

@eel.expose
def export_plots(plots_b64_dict):
    if not plots_b64_dict:
        return
        
    import tkinter as tk
    from tkinter import filedialog
    import base64
    import datetime
    
    root = tk.Tk()
    root.attributes("-topmost", True)
    root.withdraw()
    folderpath = filedialog.askdirectory(parent=root, title="Select Folder to Export Plots")
    
    if folderpath:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        try:
            count = 0
            for name, b64_str in plots_b64_dict.items():
                if "," in b64_str:
                    header, encoded = b64_str.split(",", 1)
                    data = base64.b64decode(encoded)
                    safe_name = "".join([c if c.isalnum() else "_" for c in name])
                    filepath = os.path.join(folderpath, f"Export_{safe_name}_{timestamp}.png")
                    with open(filepath, "wb") as f:
                        f.write(data)
                    count += 1
            print(f"Successfully exported {count} plots to {folderpath}")
        except Exception as e:
            print("Export Plots Error:", e)

if __name__ == '__main__':
    web_dir = os.path.join(os.path.dirname(__file__), 'GUI_web')
    eel.init(web_dir)
    try:
        eel.start('index.html', size=(1400, 900), mode='chrome')
    except EnvironmentError:
        # Fallback to Edge if Chrome is not found
        eel.start('index.html', size=(1400, 900), mode='edge')
