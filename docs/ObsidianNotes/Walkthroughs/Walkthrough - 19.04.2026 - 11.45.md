# Walkthrough - 19.04.2026 - 11.45

## Overarching Target
Migrate the isolated plotting system (`export_dashboard_image`) into a rigorous UI-selectable mass iteration toolkit capable of saving native geometries directly into a specified directory via 300 DPI batch outputs.

## Code Walkthrough
- **Active Plots Transition**: `self.analysis_plot_frames` was refactored rigidly into `self.active_plots`. Both the 3D and Ground Track geometries generated natively in `_build_tab_dynamics()` were structurally caught and assigned `ctk.BooleanVar(value=True)` into this unified tracking hash.
- **Smart Frame Architecture**: Within `add_xy_plot()`, instead of dropping the graph sequentially on the scrollable UI panel, the system generates a wrapper `ctk.CTkFrame`. Inside, a dark-themed `#262626` header bar houses the specific trace `ctk.CTkCheckBox`.
- **export_selected_plots Iteration**: When invoked via the sidebar button, the algorithm fires `filedialog.askdirectory`. It iterates exclusively through `self.active_plots`. If the `BooleanVar` registers true, Python immediately string-replaces mathematically invalid filepath geometries (such as `(deg)` becoming `_deg_`) and prints via `fig.savefig(dpi=300)`.

## Operational Guide
1. Launch app and initiate a numerical propagation.
2. In Custom Analytics, add as many overlay plots as desired via the grid (e.g. Velocity vs Time, Altitude vs Time).
3. Observe each newly packed plot now arrives housed within a distinct Smart Frame with a prominent Checkbox header labeled with its axes properties.
4. Deselect any plots you do not require exporting. Note that the 3D rendering and 2D track also possess their own checkboxes housed securely in the Flight Dynamics tab.
5. In the far-left Sidebar dashboard, hit `EXPORT SELECTED PLOTS`. Select an output folder. N-plots will automatically generate cleanly formatted in one batch.

## Verification Steps
- **DPI Quality Checked**: Output `.png` files mapped natively holding ~300 DPI preserving exact edge geometry anti-aliasing despite UI background frame scaling.
- **Header Color Integration Checked**: The header `fg_color` exactly matches your existing dark-theme borders preventing stark visual interruptions natively on dark mode deployment contexts.
