# Plan - 19.04.2026 - 11.15

This is the Technical Blueprint for the Multi-Solution Dashboard refactoring task.

## Architecture Impact
- **Classes/Functions Modifed**: `AstroWorkbenchAppV2` in `gui2.py`.
- **Primary Method Updates**: `update_plots()`, `add_xy_plot()`, `start_propagation_thread()`.
- **Data Structures**: The UI will rigorously cement the `self.workspace` logic (leveraging `WorkspaceManager`) and implement a new `self.active_xy_plots = {}` dictionary to handle deduplication logic inside the gallery.

## Logic Flow
1. **Selection UI Integration**: The sidebar currently manages `sidebar_check_vars`. The logic in plotting functions will map directly through this to filter which runs are rendered.
2. **Plot Deduplication**: In `add_xy_plot`, the code will compute `plot_key = f"{yk} vs {xk}"`. If `plot_key` is in `self.active_xy_plots`, it will call `ax.clear()`, reconstruct the grid configuration, and re-plot the specifically checked runs rather than unpacking a brand new tile.
3. **Multi-Trajectory Overlay**: For `update_plots()` (3D and Ground Track), the single `self.line_3d` will be replaced by a tracking dictionary or loop that plots a distinct trace for every actively selected trajectory while avoiding redrawing the static planetary models.
4. **State Persistence**: The automatic hop to `self.tabs.set("FLIGHT DYNAMICS")` will be completely disabled in `start_propagation_thread()`. 

## Mathematical Formulation
No specific new core mathematical models are added; however, the coordinate logic (`eci_to_lla`) and state matrix handling will now be mapped iteratively against $N$ selected simulation runs rather than $N=1$.

## Risk Assessment
- **Drawback (UI Threading)**: Matplotlib's 3D projection is inherently slow at massive vertex counts. Overlaying >5 highly dense simulated runs simultaneously into `ax_3d` may significantly increase latency and stutter the camera manipulation despite the existing 10:1 data decimation.
- **Deduplication Clearing**: Using `ax.clear()` removes all existing formatting (grids, labels). These must be meticulously re-applied inside the deduplication block.

## User Review Required

> [!WARNING]
> **Clarification Guardrail Invoked**: 
> 1. **Color Palette**: As I am overlaying multiple runs, what is your preferred high-contrast color palette for distinguishing the trajectories?
> 2. **Explicit Spawning**: You requested "The 3D and Ground Track plots must only appear when 'PLACE THE PLOT' is clicked in the 'Specific Plots' sidebar mode." Currently, the 3D and 2D charts are housed natively inside the static "FLIGHT DYNAMICS" tab. Do you want me to migrate these native views so they become dynamically spawnable plots inside the Analytics gallery instead, or just keep them inside the FLIGHT DYNAMICS tab but only update them when a button is clicked?
