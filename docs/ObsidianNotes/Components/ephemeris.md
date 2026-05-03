---
Status: Active - Stable Version 1.1
Last_Update: 2026-04-19
---

## ephemeris Overview
**Primary Function**: Serves as the system's centralized SPICE wrapper (`SpiceManager` Singleton), safely managing ephemeris kernel loading and precise time/state coordinate calculations across Python threads.
**Integration Points**: `physics_engine.py` (fetching Ephemeris states for 3rd Body/SRP checks), `gui2.py` (early kernel loading during application startup).

## Technical Methodology & Approach
The component uses a Singleton pattern instantiated with a strict internal `threading.Lock()` across all major class pathways (e.g. `load_kernels`, `utc_to_et`, `get_body_pos`). Because the underlying JPL CSPICE toolkits (`spiceypy`) act internally on C-level states memory that is strictly not thread-safe, the Python-level lock prevents race condition failures when the GUI thread or a loose background query might attempt to access a SPICE pool independently while the `SimulationThread` is active.

Kernels loaded strictly include:
- `naif0012.tls` (Leapseconds chronometry)
- `pck00011.tpc` (Target bodies fundamental constants like GM/radii, noting version 11 explicitly loaded rather than legacy 10)
- `de440.bsp` (High-precision planetary ECI mappings used for interactions like Sun/Moon gravity mapping)

## Engineering Trade-off Analysis
| Decision/Approach | Advantage (The "Why") | Disadvantage (The "Cost") |
|---|---|---|
| SPICE Singleton Concept | Enforces data synchronization and prevents heavy repetitive file I/O loading times during active loops. | Retains a permanent static memory footprint across the entire application lifecycle. |
| Threading Lock implementation | Ensures rigid thread safety for CSPICE C-libraries, eliminating race conditions while querying conversions. | Introduces a distinct threading lock bottleneck preventing rapid parallel state querying. |

## History
```dataview
LIST FROM "Logs"
WHERE contains(Component_Affected, this.file.link)
SORT file.ctime DESC
```
