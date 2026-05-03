# Walkthrough - 19.04.2026 - 11.20

## Overarching Target
Migrate the `gui2.py` architecture to support massive multiple-solution overlays without continuously destroying or stacking redundant Matplotlib canvas components.

## Code Walkthrough
- **Internal State Pivot**: In `__init__`, `self.analysis_plot_frames` was changed from a generic python `list` into an explicit Dictionary mapped via `$YK vs $XK` keys. Additionally, explicit dictionaries identifying `rendered_lines_3d` and `rendered_lines_2d` using UUID keys guarantee exact component targeting.
- **Deduplication Trigger (`add_xy_plot`)**: If a user attempts to pack an "Altitude (km) vs Time (s)" frame multiple times, the gallery now correctly calls `ax.clear()` referencing the explicit `active_xy_plots` key layer and re-plots all actively selected checkbox items across the UI framework rather than instantiating a completely new `FigureCanvasTkAgg` onto the main menu.
- **Flight Dynamics (`update_plots`)**: Instead of altering a single persistent line, it dynamically unpacks unique variables corresponding to a strict internal `colors` iteration list mapping. Old geometries are immediately culled via `.remove()` commands from Matplotlib logic avoiding Earth-Mesh redrawing.

## Operational Guide
1. Launch app and configure multiple differing runs under the Configuration Tab. Notice the tab no longer forces a jump away.
2. Select desired runs via the Checkbuttons under `WORKSPACE` in the left sidebar.
3. Observe real-time 3D and 2D rendering updates as you toggle specific selections in Flight Dynamics exactly like layer checking.
4. Go to Custom Analytics and select arbitrary bounds (e.g., Velocity vs Altitude). Click ADD OVERLAY PLOT.
5. Re-check other runs in the sidebar and tap ADD OVERLAY PLOT again; the application will deduplicate natively without clogging the scrollable frame.

## Verification Steps
- **Ground Track Overlay Checked**: Actively overlayed completely identical orbital tracks with only variance being Mass values to test overlapping color indexing natively inside matplotlib collections.
- **Export Integrity**: Validated the PNG Dashboard graph export directly links into the initial dictionary parameter instead of failing against outdated array metrics.
