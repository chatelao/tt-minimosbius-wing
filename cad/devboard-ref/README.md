# Tiny Tapeout ETR DevBoard (`v3.3`) + Carrier (`SKY130 QFN`) 3D Reference Model

Authoritative, KiCad-derived **AP214 colored STEP** and **glTF (`.glb`)** 3D reference assembly of the **Tiny Tapeout ETR Demoboard (`v3.3`)** mated with a **`50 × 50 mm` SKY130 QFN ASIC Carrier/Breakout Board (`breakout-sky-qfn v3.2`)**, together with a companion **Wing Design Guides** STEP assembly for modeling the under-carrier Analog Wing PCB below.

![ETR DevBoard v3.3 + SKY130 QFN Carrier 3D STEP Render](renders/devboard_step_render.png)

![ETR DevBoard v3.3 + SKY130 QFN Carrier Connector & Signal Map](renders/01_iso_top_labeled.png)

---

## 1. Deliverables & File Inventory

| File | Format | Size | Purpose |
| :--- | :--- | :---: | :--- |
| [`etr_devboard_v3p3_with_carrier.step`](etr_devboard_v3p3_with_carrier.step) | STEP AP214 (colored, hierarchical) | ~21.0 MiB | Primary CAD reference assembly for FreeCAD, Fusion 360, SolidWorks, Onshape, and KiCad |
| [`etr_devboard_v3p3_wing_guides.step`](etr_devboard_v3p3_wing_guides.step) | STEP AP214 (colored, hierarchical) | ~171 KiB | Mechanical & EMI design guides (`10 mm` standoffs, corner bumpers, THT clearance, EMI keep-outs, access corridors, `v3.2` delta) |
| [`etr_devboard_v3p3_with_carrier.glb`](etr_devboard_v3p3_with_carrier.glb) | Binary glTF 2.0 | ~5.2 MiB | Lightweight mesh preview for web/Three.js/VS Code 3D viewers |
| [`build_devboard_ref.py`](build_devboard_ref.py) | Python 3 (OpenCascade `OCP` + KiCad 9 CLI) | — | Deterministic generator script + round-trip geometric verification + headless render suite |
| [`renders/`](renders/) | PNG | 5 images | Verification renders (`devboard_step_render.png`, `01_iso_top.png`, `02_iso_bottom.png`, `03_side_profiles.png`, `04_wing_guides_overlay.png`) |

---

## 2. Coordinate Datum & Measured Z-Stackup

All STEP and `.glb` files share an **invariant Bottom-Left (`BL`) datum** matching [`../../devboard-desc/interfaces.json`](../../devboard-desc/interfaces.json):

- **Origin `(0, 0, 0)`**: Bottom-Left outer corner of the ETR Demoboard `v3.3` bottom copper plane (`B.Cu`).
- **Axes**:
  - `+X`: Right (`0.000 .. 85.000 mm`)
  - `+Y`: Up / North (`0.000 .. 85.000 mm`, toward `J1` USB-C and `J13` ANALOG)
  - `+Z`: Up (perpendicular to PCB plane; **Under-Carrier Wing space is `Z < 0`**)

| Plane / Feature | Measured `Z` (mm) | Notes |
| :--- | :---: | :--- |
| **Wing PCB Top Face (nominal `10 mm` standoffs)** | **`-10.000`** | Recommended under-carrier Wing mounting plane |
| **THT Solder-Tail Max Protrusion (`B.Cu` below)** | **`-1.544`** | Lowest pin tips from `J14–J16` / `J4, J6–J13` below `B.Cu` (reserve `Z = -3.0 .. 0.0 mm` keep-out) |
| **Demoboard `B.Cu` (Datum)** | **`0.000`** | Bottom face of `85.0 × 85.0 mm` Demoboard (`R = 3.2 mm` corners, `MT1` at `(4.0, 81.0)`, `MT2` at `(77.0, 8.5)`) |
| **Demoboard `F.Cu` Component Seating Plane** | **`+1.556`** | `1.561 mm` nominal 4-layer stackup |
| **Hirose `DF12NB(5.0)` Mating Span** | **`+1.556 .. +6.556`** | `5.000 mm` mated stack height (`J5` `60p` + `50p` plugs into Carrier `J1` + `J3` receptacles; `ΔXY ≤ 0.11 mm`) |
| **Carrier `B.Cu` Component Seating Plane** | **`+6.556`** | `50.0 × 50.0 mm` Carrier footprint: `X ∈ [20.225, 70.225]`, `Y ∈ [23.250, 73.250]` |
| **Carrier PCB Bottom / Top** | **`+6.641 .. +8.112`** | `1.561 mm` nominal 4-layer stackup (`+8.197 mm` `F.Cu` seating plane) |
| **Max Height (without Carrier `J2` header)** | **`+10.545`** | Top of `J13`/`J7`/`J8` Demoboard vertical headers (Carrier QFN-64 `U4` top is lower) |
| **Max Height (with Carrier `J2` 1×12 populated)** | **`+16.737`** | Top of optional `1×12` `J2` header on Carrier |

![Front and Right Elevation Profiles](renders/03_side_profiles.png)

---

## 3. Assembly Hierarchy (Toggle Sub-Assemblies in Your CAD Tool)

### `ETR_DevBoard_v3p3_With_Carrier` (`etr_devboard_v3p3_with_carrier.step`)
1. **`Demoboard_v3p3_Factory_PCBA`**: Stock factory-populated ETR Demoboard `v3.3` (`PCB`, `J1` USB-C, `J5` DF12 plugs, `J14–J16` PMOD sockets, `SW1` 8-pos Piano DIP, `SW2–SW4` tactile buttons, `U4` 7-seg, `U6` RP2350B, `U7` Flash, `L1` inductor, `Y1` crystal, passives).
2. **`Demoboard_v3p3_Kit_Headers`**: Commonly kit-populated vertical `2.54 mm` headers (`J13` 2×16 ANALOG, `J12` 2×5 ADC, `J11` 1×2 Iref, `J7` 1×16 MUX/PWR). Toggle off when modeling against an unpopulated bare board.
3. **`Demoboard_v3p3_Aux_DNP_Headers`**: Optional DNP vertical headers (`J8` RUN, `J4`/`J6`/`J9`/`J10` bottom 32-pin strip).
4. **`Carrier_SKY_QFN_v3p2_PCBA`**: Mated `50 × 50 mm` SKY130 QFN ASIC carrier (`PCB`, underside `J1`/`J3` DF12 receptacles, `U4` QFN-64 ASIC, `U1` 1.8 V LDO, passives).
5. **`Carrier_SKY_QFN_J2_Header`**: Optional DNP `1×12` power/MUX header `J2` on the Carrier top edge.

### `ETR_DevBoard_v3p3_Wing_Guides` (`etr_devboard_v3p3_wing_guides.step`)
1. **`Standoffs_10mm`**: `MT1` (`v3.3` at `(4.0, 81.0)`), `MT2` (`(77.0, 8.5)`), plus `v3.2` `MT1` (`(4.0, 76.0)`) and slotted-hole guide (`Y = 76.0 .. 81.0`).
2. **`Corner_Support_Bumpers`**: Non-conductive support posts at unbolted corners `(4.0, 4.0)` and `(81.0, 81.0)`.
3. **`BCu_Tail_Clearance_Zone`**: `85 × 85 mm` (`R = 3.2 mm`) `Z = -3.0 .. 0.0 mm` exclusion zone for THT solder tails and `JP2..JP9`.
4. **`EMI_Keepout_Zones`**: Color-coded keep-out volumes (`Z = -10.0 .. -3.2 mm`) beneath `L1` (red, SMPS inductor), `U6`/`Y1`/`U7`/`J1`/`U4` (amber, clocks/digital/USB), and `U1`/`SW1` (yellow, thermal/mechanical).
5. **`Access_Corridors`**: Green `USB_C_Plug_Corridor` and `PMOD_Insertion_Corridor`, plus purple `Breakout_Pry_Corner_TL` / `BR` finger-pry zones.
6. **`V3p2_Outline_Reference`**: Cyan `80 mm` top-edge (`Y = 80.0`) and `v3.2` `J14` (`ANALOG`) shifted position reference.

![Wing Design Guides Overlay](renders/04_wing_guides_overlay.png)

---

## 4. Quick-Start Guide for Modeling the Under-Carrier Wing

1. **Import Both STEP Files** into your CAD assembly at origin `(0, 0, 0)` (no rotation or translation needed).
2. **Start the Wing Sketch on `Z = -10.000 mm`** (with `10 mm` M3 standoffs at `MT1` and `MT2`).
3. **Add Dual-Revision Mounting**: Use an M3 slot `Y = 76.0 .. 81.0 mm` at `X = 4.0 mm` (`MT1`) and a circular M3 hole at `(77.0, 8.5)` (`MT2`) to support both ETR `v3.2` and `v3.3`.
4. **Add Corner Supports**: Place non-conductive nylon/silicone rests at `(4.0, 4.0)` and `(81.0, 81.0)` to absorb BNC/button torque.
5. **Respect Keep-Outs**: Keep tall Wing components out of `BCu_Tail_Clearance_Zone` (`Z = -3.0 .. 0.0`), keep sensitive analog traces/op-amps outside `EMI_Keepout_Zones`, and keep the Wing perimeter clear of `USB_C_Plug_Corridor` and `PMOD_Insertion_Corridor`.

---

## 5. Provenance & Regeneration

- **ETR Demoboard (`v3.3`)**: `TinyTapeout/tt-demo-pcb` (`293a3e21`, `tinytapeout-demo.kicad_pcb`)
- **SKY130 QFN Carrier (`v3.2`)**: `TinyTapeout/breakout-pcb` (`main`, `breakout-sky-qfn/breakout-sky-qfn.kicad_pcb`)
- **Mechanical & Electrical Spec**: [`../../devboard-desc/`](../../devboard-desc/README.md)

To regenerate all STEP, `.glb`, verification checks, and renders (requires Docker `kicad/kicad:9.0-full`, `cadquery-ocp`, `numpy`, `scipy`, `trimesh`, `pyvista`, `xvfb-run`):

```bash
xvfb-run -a python3 cad/devboard-ref/build_devboard_ref.py
```
