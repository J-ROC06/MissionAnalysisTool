# Plan - 19.04.2026 - 11.35

This is the Technical Blueprint for the Batch Exporter & UI Tile System.

## Architecture Impact
- **Classes/Functions Modified**: `AstroWorkbenchAppV2` in `gui2.py`.
- **Primary Method Updates**: `add_xy_plot()`, `export_dashboard_image()` -> `export_selected_plots()`, and `_build_tab_dynamics()`.
- **Data Structures**: The `self.analysis_plot_frames` dictionary will be migrated/aliased to `self.active_plots` matching the new tracking specification. Each dictionary item will now contain a distinct `ctk.BooleanVar` referencing its active checkbox state.

## Logic Flow
1. **Plot Tile Refactor (Smart Frames)**: In `add_xy_plot()`, instead of packing the canvas straight into the `gallery_frame`, a "Smart Frame" (`ctk.CTkFrame`) will act as the master container. 
2. **Header Bar Injection**: Inside this container, a top-anchored header frame will hold the `ctk.CTkCheckBox`. The checkbox serves dual-purpose as the title identity of the plot (e.g. "Velocity vs Time") and the batch inclusion logic flag.
3. **Iteration Logic**: `export_selected_plots()` opens a single `filedialog.askdirectory`. It iterates strictly over `self.active_plots.items()`.
4. **Execution Protocol**: For every `BooleanVar` returning `True`, it runs `fig.savefig(path, dpi=300)`. The `path` relies on string sanitization extracting `$Y vs $X` keys into valid OS filenames (e.g. replacing `(deg)` with `_deg_`). A final `messagebox` aggregates the success metrics securely.

## Mathematical Formulation
No explicit calculus/transform math required. Path sanitization string algorithms simply require escaping forbidden Windows file characters securely via `replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_")`.

## Risk Assessment
- **Drawback (UI Layout Limits)**: Wrapping matplotlib canvases within double-nested `CTkFrame` boundaries sometimes impacts responsive scaling under `pack(fill="both", expand=True)`. Close attention to weight rendering constraints is vital to prevent squashed plots.
- **DPI Impact**: 300 DPI exports force heavier Matplotlib buffer allocations during `savefig`. For extensive arrays (e.g., 20+ plots generated over severe datasets), the looping logic might visibly stutter the Tkinter thread natively.

## User Review Required

> [!WARNING]
> **Clarification Guardrail Invoked**: 
> 1. **Header Color Design**: You requested a `#E5E7EB` light grey header. Our system is explicitly running a dark Kinetic Lab aesthetic (`#0E0E0E` and `#131313`). Shall I stick rigidly to the `#E5E7EB` hex precisely, or override it and use `#262626` with bright font?
> 2. **Static Specific Logs**: Since the 3D and Ground Track plots live inside the static "FLIGHT DYNAMICS" tab separately from the dynamically spawned XY grid, I plan to manually inject them into `self.active_plots` and wrap them natively with checkboxes so they are also caught natively in the Batch Exporter algorithm. Does this perfectly capture your intention?
