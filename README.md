# Multi-PDK Analog-Wing (`tt-minimosbius-wing`)

An open-source **analog & mixed-signal add-on board ("Analog-Wing")** for the **Tiny Tapeout ETR Demoboard** (`v3.3` and `v3.2`) and **mini-MOSbius** analog ASICs. It mounts cleanly underneath an unmodified stock Demoboard, turning a tiny USB-powered chip carrier into a safe, hands-on analog electronics lab.

---

## Summary & Overall Goals

Testing analog microchips (like op-amps, filters, and current mirrors on `mini-MOSbius`) normally requires delicate wiring, benchtop power supplies, and careful voltage limiting so a `1.2 V` or `1.8 V` chip is not damaged. **The goal of this project is to remove those barriers** for students, hobbyists, and lab courses:

1. **Three Ways to Experiment:**
   - **Stand-Alone Mode (No Laptop Needed):** Turn potentiometers for DC sweeps and bias currents, press a step-response button, watch level/clipping LEDs, or plug in a phone and headphones (`3.5 mm` audio jacks) to *hear* how your analog circuit filters or distorts sound.
   - **Compact Laptop Lab Mode:** Use the Demoboard's built-in **RP2350B** microcontroller over USB as a programmable signal generator (via an on-Wing 12-bit SPI DAC) and a dual-channel oscilloscope / Bode plotter.
   - **Classic Benchtop Lab Mode:** Connect standard lab oscilloscopes, function generators, and multimeters using optional through-hole **SMA** coax jacks, scope-probe test loops, and `2 mm` multimeter taps.
2. **Safe Across Multiple Silicon Technologies (`1.2 V` – `3.3 V`):**
   - Supports **IHP CMOS5** (`1.2 V` / `1.5 V`), **SKY130 core** (`1.8 V`), and **SKY130 `VAPWR`** (`3.3 V`, as used by `ttsky25b-minimosbius`) with automatic ratiometric scaling and fast Schottky clamping so external audio or lab signals cannot overvoltage the chip.
3. **100% Backward-Compatible & Low-Cost (`100 × 100 mm`):**
   - Requires **zero modifications** to off-the-shelf Tiny Tapeout ETR Demoboards (`v3.2` and `v3.3`), leaves the `50 × 50 mm` ASIC breakout completely open for chip swapping, and fits within **JLCPCB's `100 × 100 mm` promo PCB tier**.

---

## System Architecture

The system splits cleanly into three domains so noisy digital clocks stay physically separated from sensitive microamp-level analog signals:

![Multi-Tech Analog Wing & RP2350 Lab System Overview](tt-mosi-wing.webp)

- **Digital Domain (Stock ETR Demoboard + Laptop):** The RP2350B handles USB communication (`WebUSB`/`USB-CDC`), digital shift-register configuration (`ui_in` / `uo_out`), optional detached SPI OLED display (`J15`), and communicates with the Wing's DAC and ADCs over `J12` (`SPI1` + `ADC4/5`) without colliding with any Tiny Tapeout project pins.
- **Low-Noise Analog Wing (Under-Carrier Board):** Generates a clean `+3.3 V` analog supply, derives a selectable target reference `V_REF,ASIC` (`1.2 V / 1.5 V / 1.8 V / 3.3 V`) and mid-rail virtual ground `V_MID`, protects all `ua[x]` chip pins with `1 kΩ + BAT54S` clamping, and provides the `LM334` bias current source, `MCP4922` 12-bit DAC, `48.2 kHz` anti-aliasing filters, quad rail-to-rail buffers, audio I/O, and level/clipping LEDs.
- **Lab Instrument I/O (Optional DNP):** Robust through-hole `SMA` coax connectors, Keystone test loops with adjacent `GND` loops, and multimeter current-shunt jumpers along the outer board edge.

---

## Physical Stack & 3D Reference Models

The platform stacks three boards vertically using standard hardware:
1. **Top (`Z = +6.64 .. +8.11 mm`):** `50 × 50 mm` **SKY130 / IHP ASIC Carrier** mated via Hirose `DF12NB(5.0)` connectors (`5.0 mm` stack height).
2. **Middle (`Z = 0.00 .. +1.56 mm`):** `85 × 85 mm` **Tiny Tapeout ETR Demoboard (`v3.3`)**, elevated on `10 mm` M3 standoffs.
3. **Bottom (`Z = -11.60 .. -10.00 mm`):** `100 × 100 mm` **Analog-Wing Under-Carrier** resting on `5 mm` rubber bench feet, with an offset `14 mm` L-shaped apron on the top and right edges for all connectors and controls.

![Complete 3-Board Stack Render](cad/wing-draft/renders/stack_render.png)

---

## Detailed Board Maps (In-Depth Reference)

### 1. Analog-Wing Layout (`100 × 100 mm`)

All user controls, headers, and jacks sit on the `14 mm` outer L-apron (`F.Cu`), while low-profile SMD analog ICs sit on the underside of that same outer apron (`B.Cu`)—keeping the entire `85 × 85 mm` area directly beneath the Demoboard free of active analog parts and EMI.

![Analog-Wing Top Layout with Signal Descriptions](cad/wing-draft/renders/04_wing_top_layout.png)

### 2. ETR DevBoard (`v3.3`) + SKY130 Carrier Reference

![ETR DevBoard v3.3 + SKY130 QFN Carrier Connector & Signal Map](cad/devboard-ref/renders/01_iso_top_labeled.png)

![ETR DevBoard v3.3 + SKY130 QFN Carrier 3D STEP Render](cad/devboard-ref/renders/devboard_step_render.png)

---

## Repository Guide & CAD Downloads

| Area | Contents & Links |
| :--- | :--- |
| **Hardware Specification** | [`hw_design.md`](hw_design.md) / [`hw_design.tex`](hw_design.tex) — Complete electrical architecture, protection stages, and subsystem calculations ([`DESIGN.md`](DESIGN.md) for initial draft) |
| **DevBoard Electrical & Mechanical Spec** | [`devboard-desc/README.md`](devboard-desc/README.md) — KiCad-verified ETR `v3.3` / `v3.2` pinouts, EMI keep-outs, dimensions, and [`interfaces.json`](devboard-desc/interfaces.json) |
| **DevBoard + Carrier 3D Reference** | [`cad/devboard-ref/README.md`](cad/devboard-ref/README.md) — [`etr_devboard_v3p3_with_carrier.step`](cad/devboard-ref/etr_devboard_v3p3_with_carrier.step) (`20.96 MiB`), [`etr_devboard_v3p3_wing_guides.step`](cad/devboard-ref/etr_devboard_v3p3_wing_guides.step), and [`.glb`](cad/devboard-ref/etr_devboard_v3p3_with_carrier.glb) |
| **Analog-Wing 3D Layout, Stack & BOM** | [`cad/wing-draft/README.md`](cad/wing-draft/README.md) — [`wing_layout_draft.step`](cad/wing-draft/wing_layout_draft.step), [`devboard_carrier_wing_stack.step`](cad/wing-draft/devboard_carrier_wing_stack.step) (`21.30 MiB`), [`.glb`](cad/wing-draft/devboard_carrier_wing_stack.glb), and full [**Bill of Materials (BOM)**](cad/wing-draft/README.md#4-bill-of-materials-bom--100--100-mm-analog-wing-v2-compact) |
