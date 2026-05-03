import numpy as np
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import matplotlib.patches as patches
from typing import Optional
from models import Trajectory
from conversions import eci_to_lla

R_E = 6378.137  # Earth radius in kilometers

def set_axes_equal(ax) -> None:
    """
    Makes axes of 3D plot have equal scale so that spheres appear as spheres,
    cubes as cubes, etc. Matplotlib's `ax.set_aspect('equal')` can be finicky in 3D.
    This manually calculates the bounding box and forces equidistant limits.
    """
    x_limits = ax.get_xlim3d()
    y_limits = ax.get_ylim3d()
    z_limits = ax.get_zlim3d()

    x_range = abs(x_limits[1] - x_limits[0])
    x_middle = np.mean(x_limits)
    y_range = abs(y_limits[1] - y_limits[0])
    y_middle = np.mean(y_limits)
    z_range = abs(z_limits[1] - z_limits[0])
    z_middle = np.mean(z_limits)

    # Find the maximum range to determine the uniform plot radius
    plot_radius = 0.5 * max([x_range, y_range, z_range])

    ax.set_xlim3d([x_middle - plot_radius, x_middle + plot_radius])
    ax.set_ylim3d([y_middle - plot_radius, y_middle + plot_radius])
    ax.set_zlim3d([z_middle - plot_radius, z_middle + plot_radius])

def draw_earth(ax) -> None:
    """Plots a 3D transparent solid sphere representing the Earth."""
    u = np.linspace(0, 2 * np.pi, 25)
    v = np.linspace(0, np.pi, 15)
    x = R_E * np.outer(np.cos(u), np.sin(v))
    y = R_E * np.outer(np.sin(u), np.sin(v))
    z = R_E * np.outer(np.ones(np.size(u)), np.cos(v))
    ax.plot_surface(x, y, z, color='#1E40AF', alpha=1.0, shade=True)
    
    # Draw Equator
    u_eq = np.linspace(0, 2 * np.pi, 100)
    ax.plot(R_E * np.cos(u_eq), R_E * np.sin(u_eq), np.zeros(100), color='cyan', linewidth=1.5, label='Equator')
    
    # Draw Prime Meridian (approximate for visual reference at X-axis)
    v_pm = np.linspace(0, np.pi, 100)
    ax.plot(R_E * np.sin(v_pm), np.zeros(100), R_E * np.cos(v_pm), color='cyan', linewidth=1.5, linestyle='--', label='Prime Meridian')

def plot_trajectory(trajectory: Trajectory, ax=None, save_path: Optional[str] = None) -> None:
    """
    Plots the orbital trajectory, Earth, and orientation markers.
    """
    show_plot = False
    if ax is None:
        fig = plt.figure(figsize=(10, 8))
        ax = fig.add_subplot(111, projection='3d')
        show_plot = True
        
    # Extract positions from the state matrix
    positions = trajectory.state_matrix[:, :3]
    x, y, z = positions[:, 0], positions[:, 1], positions[:, 2]
    
    # Plot Trajectory (Full vector, Neon Green, Fast Render)
    ax.plot(x, y, z, label='Orbit Trajectory', color='#39FF14', linewidth=1.5, zorder=3, antialiased=False, animated=True)
    
    if show_plot:
        draw_earth(ax)
    
    # Orientation Markers (Vectors)
    # Multiply R_E by 1.5 to ensure vectors peek outside the Earth sphere
    ax.quiver(0, 0, 0, R_E * 1.5, 0, 0, color='red', arrow_length_ratio=0.1, label='Vernal Equinox (+X)')
    ax.quiver(0, 0, 0, 0, 0, R_E * 1.5, color='green', arrow_length_ratio=0.1, label='North Pole (+Z)')
    
    # Formatting & Limits
    ax.set_title("High-Fidelity Earth-Centered Orbital Trajectory")
    ax.set_xlabel("X (km)")
    ax.set_ylabel("Y (km)")
    ax.set_zlabel("Z (km)")
    
    ax.xaxis.set_pane_color((0, 0, 0, 0))
    ax.yaxis.set_pane_color((0, 0, 0, 0))
    ax.zaxis.set_pane_color((0, 0, 0, 0))
    ax.legend(loc='center left', bbox_to_anchor=(1.05, 0.5), fontsize='small')
    
    set_axes_equal(ax)
    
    if show_plot:
        plt.show()

def plot_ground_track(trajectory: Trajectory, ax) -> None:
    """Plots the 2D ground track on the provided axes."""
    ax.set_xlim([-180, 180])
    ax.set_ylim([-90, 90])
    
    try:
        import os
        img_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'earthmap.jpg')
        img = mpimg.imread(img_path)
        ax.imshow(img, extent=[-180, 180, -90, 90], zorder=0, aspect='auto')
    except (FileNotFoundError, OSError):
        ax.add_patch(patches.Rectangle((-180, -90), 360, 180, color='teal', zorder=0))
        
    lat, lon = eci_to_lla(trajectory.state_matrix, trajectory.time_vector)
    
    wrap_indices = np.where(np.abs(np.diff(lon)) > 180)[0]
    lon_plot = np.insert(lon, wrap_indices + 1, np.nan)
    lat_plot = np.insert(lat, wrap_indices + 1, np.nan)
    
    ax.plot(lon_plot, lat_plot, color='#39FF14', linewidth=1.5, zorder=1)
    ax.set_title("2D Ground Track")
    ax.set_xlabel("Longitude (deg)")
    ax.set_ylabel("Latitude (deg)")
    ax.grid(True, linestyle='--', alpha=0.5)