# Multi-PDK Analog-Wing & RP2350B Lab Platform (`tt-minimosbius-wing`)

Hardware specification, KiCad-extracted interface documentation, and 3D CAD reference models for designing an under-carrier **Analog/Mixed-Signal Wing** for the **Tiny Tapeout ETR Demoboard** (`v3.3` & `v3.2`) hosting **mini-MOSbius** (SKY130 / IHP CMOS5) ASICs.

## 3D Reference Model (`ETR DevBoard v3.3 + SKY130 QFN Carrier`)

![ETR DevBoard v3.3 + SKY130 QFN Carrier 3D STEP Render](cad/devboard-ref/renders/devboard_step_render.png)

![ETR DevBoard v3.3 + SKY130 QFN Carrier Connector & Signal Map](cad/devboard-ref/renders/01_iso_top_labeled.png)

- **Primary STEP Assembly:** [`cad/devboard-ref/etr_devboard_v3p3_with_carrier.step`](cad/devboard-ref/etr_devboard_v3p3_with_carrier.step) (`20.96 MiB`, AP214 colored, 5 toggleable sub-assemblies)
- **Wing Design Guides STEP:** [`cad/devboard-ref/etr_devboard_v3p3_wing_guides.step`](cad/devboard-ref/etr_devboard_v3p3_wing_guides.step) (`10 mm` M3 standoffs, corner bumpers, THT clearance, EMI keep-outs, access corridors, `v3.2` outline)
- **glTF Preview:** [`cad/devboard-ref/etr_devboard_v3p3_with_carrier.glb`](cad/devboard-ref/etr_devboard_v3p3_with_carrier.glb)
- **Datum & Build Details:** [`cad/devboard-ref/README.md`](cad/devboard-ref/README.md)

## Complete 3-Board Stack (`Wing + ETR DevBoard v3.3 + SKY130 Carrier`)

![Complete 3-Board Stack Render](cad/wing-draft/renders/stack_render.png)

- **Complete Stack STEP:** [`cad/wing-draft/devboard_carrier_wing_stack.step`](cad/wing-draft/devboard_carrier_wing_stack.step) (`21.30 MiB`, AP214 colored)
- **Wing Layout Draft STEP:** [`cad/wing-draft/wing_layout_draft.step`](cad/wing-draft/wing_layout_draft.step) (`100 × 100 mm` JLCPCB promo-tier under-carrier on `10 mm` standoffs + `5 mm` bench feet)
- **Stack glTF Preview:** [`cad/wing-draft/devboard_carrier_wing_stack.glb`](cad/wing-draft/devboard_carrier_wing_stack.glb)
- **Layout & Bill of Materials (BOM):** [`cad/wing-draft/README.md`](cad/wing-draft/README.md#4-bill-of-materials-bom--100--100-mm-analog-wing-v2-compact)

## System Architecture

![Multi-Tech Analog Wing & RP2350 Lab System Overview](tt-mosi-wing.webp)

## Repository Contents

| Path | Description |
| :--- | :--- |
| [`hw_design.md`](hw_design.md) / [`hw_design.tex`](hw_design.tex) | Validated Multi-PDK Analog-Wing hardware specification (`SKY130` & `IHP CMOS5`) |
| [`devboard-desc/`](devboard-desc/README.md) | KiCad-verified ETR Demoboard `v3.3` / `v3.2` electrical pinouts, mechanical dimensions, and [`interfaces.json`](devboard-desc/interfaces.json) |
| [`cad/devboard-ref/`](cad/devboard-ref/README.md) | 3D STEP / glTF reference models of the ETR DevBoard + Carrier, Wing clearance guides, and renders |
| [`cad/wing-draft/`](cad/wing-draft/README.md) | Draft 3D layout of the under-carrier Analog Wing stacked beneath the DevBoard + Carrier |
| [`DESIGN.md`](DESIGN.md) | Initial hardware specification draft |
