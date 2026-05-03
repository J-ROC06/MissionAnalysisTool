---
name: Kinetic Lab
colors:
  surface: '#131313'
  surface-dim: '#131313'
  surface-bright: '#3a3939'
  surface-container-lowest: '#0e0e0e'
  surface-container-low: '#1c1b1b'
  surface-container: '#201f1f'
  surface-container-high: '#2a2a2a'
  surface-container-highest: '#353534'
  on-surface: '#e5e2e1'
  on-surface-variant: '#becab5'
  inverse-surface: '#e5e2e1'
  inverse-on-surface: '#313030'
  outline: '#889481'
  outline-variant: '#3f4a39'
  surface-tint: '#70df55'
  primary: '#ffffff'
  on-primary: '#053900'
  primary-container: '#8bfc6e'
  on-primary-container: '#127500'
  inverse-primary: '#106e00'
  secondary: '#ddfcff'
  on-secondary: '#00363a'
  secondary-container: '#00f1fe'
  on-secondary-container: '#006a70'
  tertiary: '#ffffff'
  on-tertiary: '#68000f'
  tertiary-container: '#ffdad8'
  on-tertiary-container: '#b6353a'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#8bfc6e'
  primary-fixed-dim: '#70df55'
  on-primary-fixed: '#022100'
  on-primary-fixed-variant: '#0a5300'
  secondary-fixed: '#74f5ff'
  secondary-fixed-dim: '#00dbe7'
  on-secondary-fixed: '#002022'
  on-secondary-fixed-variant: '#004f54'
  tertiary-fixed: '#ffdad8'
  tertiary-fixed-dim: '#ffb3b0'
  on-tertiary-fixed: '#410006'
  on-tertiary-fixed-variant: '#8c1520'
  background: '#131313'
  on-background: '#e5e2e1'
  surface-variant: '#353534'
typography:
  headline-lg:
    fontFamily: inter
    fontSize: 24px
    fontWeight: '700'
    lineHeight: 32px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: inter
    fontSize: 18px
    fontWeight: '600'
    lineHeight: 24px
    letterSpacing: -0.01em
  body-md:
    fontFamily: inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-caps:
    fontFamily: inter
    fontSize: 11px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.08em
  telemetry-lg:
    fontFamily: Consolas
    fontSize: 20px
    fontWeight: '400'
    lineHeight: 24px
  telemetry-sm:
    fontFamily: Consolas
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
spacing:
  unit: 4px
  gutter: 8px
  margin: 16px
  panel-padding: 12px
  stack-sm: 4px
  stack-md: 8px
  stack-lg: 16px
---

## Brand & Style
The design system is engineered for high-stakes aerospace environments where cognitive load management and data precision are paramount. The personality is strictly utilitarian, professional, and clinical. Drawing from **Brutalism** and **Modernism**, the style rejects decorative embellishments in favor of a rigid structural grid and high-density information architecture. 

The aesthetic is characterized by a "glass-cockpit" philosophy: every pixel must serve a functional purpose. The interface should evoke a sense of absolute control, reliability, and technical sophistication, suitable for mission-critical telemetry and complex system monitoring.

## Colors
The palette is built on a "True Dark" foundation to preserve operator night vision and reduce eye strain during extended monitoring sessions. 

- **Primary Green (#8EFF71):** Reserved for "Go" status, nominal telemetry, and active primary actions.
- **Neon Cyan (#00F1FE):** Used for data visualization, secondary system paths, and interactive highlights.
- **Warning Red (#FF6B6B):** Strictly limited to critical errors, system failures, and out-of-bounds parameters.
- **Neutrals:** The background (#0E0E0E) and panels (#131313) provide a low-contrast base, allowing the high-chroma accent colors to pop only when attention is required.

## Typography
This design system employs a dual-font strategy. **Inter** is the workhorse for all UI labels, navigation, and instructional text, chosen for its exceptional legibility at small scales. 

For all numerical data, coordinates, and live code feeds, **Consolas** is utilized. Its monospaced nature ensures that fluctuating telemetry values do not cause layout "jitter," maintaining a stable visual field for the operator. All headings should be kept concise; use uppercase sparingly for labels to imply hierarchy without increasing font size.

## Layout & Spacing
The layout follows a **Fluid Grid** model constrained by a strict 4px baseline unit. Efficiency is prioritized over whitespace; the "High-Density" requirement means margins are kept to a functional minimum (16px) to maximize the data-to-pixel ratio.

Panels are arranged in a modular, interlocking system. Components within panels should use an 8px gutter to maintain clear separation while packing information tightly. Use vertical stacks for telemetry readouts to allow for rapid scanning of columnar data.

## Elevation & Depth
In this design system, depth is communicated through **Tonal Layers** and **Bold Borders** rather than shadows. 

The background (#0E0E0E) represents the lowest floor. Panels (#131313) sit immediately above it, defined by 1px solid borders in a slightly lighter neutral (#2A2A2A). Interactive elements may use a 1px Primary Green or Neon Cyan border to indicate focus or active state. Shadows are prohibited to ensure the interface remains crisp and avoids "muddiness" on high-resolution displays.

## Shapes
The shape language is strictly **Sharp (0px)**. Every element—buttons, panels, input fields, and chips—features 90-degree corners. This reinforces the rigid, industrial nature of the aerospace equipment and ensures that complex tiling of data panels leaves no wasted "dead air" at the intersections.

## Components
- **Buttons:** Rectangular with 1px borders. Default state uses a ghost-style border; active/hover states utilize a solid fill of Primary Green with black text.
- **Chips/Status Indicators:** Small, rectangular blocks. For status, use a solid fill (Red for Error, Green for Nominal) with "Telemetry-sm" typography.
- **Input Fields:** Background #0E0E0E with a 1px #2A2A2A border. Upon focus, the border shifts to Neon Cyan.
- **Data Tables:** No row banding. Use 1px horizontal dividers and Consolas for all cell values. Align numerical data to the right for decimal alignment.
- **Telemetry Gauges:** Use linear bar charts or simple "pill" indicators with Neon Cyan to represent percentage-based data. Avoid circular gauges to conserve horizontal space.
- **Control Toggles:** Square checkboxes that fill with Primary Green when checked. No smooth transitions; state changes should be instantaneous.