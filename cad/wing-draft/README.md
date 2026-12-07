# Analog-Wing Under-Carrier 3D Layout Draft (`100 × 100 mm` JLCPCB Tier) & Complete Stack

Mechanical 3D draft of the compact **`100.0 × 100.0 mm` Multi-PDK Analog-Wing** (sized for JLCPCB's low-cost `≤ 100 × 100 mm` promo tier) stacked beneath the **Tiny Tapeout ETR Demoboard (`v3.3`)** and **SKY130 QFN ASIC Carrier (`breakout-sky-qfn v3.2`)**.

![Complete 3-Board Stack Render](renders/stack_render.png)

---

## 1. Deliverables

| File | Format | Size | Purpose |
| :--- | :--- | :---: | :--- |
| [`devboard_carrier_wing_stack.step`](devboard_carrier_wing_stack.step) | STEP AP214 (colored, hierarchical) | ~21.3 MiB | Complete 3-board stack (`100×100` Wing + ETR Demoboard v3.3 + SKY130 QFN Carrier) |
| [`wing_layout_draft.step`](wing_layout_draft.step) | STEP AP214 (colored, hierarchical) | ~612 KiB | Standalone `100 × 100 mm` Wing PCB, mounting hardware, and L-apron component placement |
| [`devboard_carrier_wing_stack.glb`](devboard_carrier_wing_stack.glb) | Binary glTF 2.0 | ~5.4 MiB | Mesh preview of the complete 3-board stack |
| [`build_wing_stack.py`](build_wing_stack.py) | Python 3 (OpenCascade `OCP`) | — | Generator, automated EMI/THT/USB-C/PMOD/bench collision checker, and renderer |
| [`render_labeled_views.py`](render_labeled_views.py) | Python 3 (PyVista + PIL) | — | Generates callout-labeled connector/signal maps with one-sentence descriptions |
| [`renders/`](renders/) | PNG | 5 images | `stack_render.png`, `01_stack_iso_top.png`, `02_stack_iso_bottom.png`, `03_stack_side_profiles.png`, `04_wing_top_layout.png` |

---

## 2. Stackup & `100 × 100 mm` Offset L-Apron Geometry

- **Datum `(0, 0, 0)`**: Bottom-Left outer corner of ETR Demoboard `v3.3` `B.Cu`.
- **Wing Envelope**: `X ∈ [-1.0, +99.0] mm` (`100.0 mm` wide), `Y ∈ [-1.0, +99.0] mm` (`100.0 mm` tall), `R = 3.2 mm` corners — leaving a **`14.0 mm` L-shaped outer apron** along the **Top (`Y = 85..99 mm`)** and **Right (`X = 85..99 mm`)** edges directly adjacent to `J13`, `J12`, and `J7`.
- **Z-Stackup**:
  - `Z = -16.600 .. -11.600 mm`: 4× `5.0 mm` rubber bench feet at `(4, 4)`, `(94, 4)`, `(94, 94)`, `(4, 94)`
  - `Z = -13.400 .. -11.600 mm`: Low-profile SMD active ICs on **outer L-apron `B.Cu`** (clearing bench by `≥ 3.2 mm`)
  - `Z = -11.600 .. -10.000 mm`: 4-layer Wing PCB (`1.600 mm` FR4)
  - `Z = -10.000 .. 0.000 mm`: `10.0 mm` M3 brass standoffs at `MT1` (slotted `Y = 76.0..81.0` for `v3.2`/`v3.3`) & `MT2` `(77.0, 8.5)`, plus 2× nylon corner support bumpers at `(4.0, 4.0)` and `(81.0, 81.0)`
  - `Z = 0.000 .. +1.561 mm`: ETR Demoboard `v3.3` (`85.0 × 85.0 mm`)
  - `Z = +1.556 .. +6.556 mm`: Hirose `DF12NB(5.0)` mated stack
  - `Z = +6.641 .. +8.112 mm`: SKY130 QFN Carrier (`50.0 × 50.0 mm`)

---

## 3. Wing L-Apron Partitioning (`0` Collisions Verified)

![Wing Top Layout Plan](renders/04_wing_top_layout.png)

- **Demoboard Shadow (`X ∈ [0, 85], Y ∈ [0, 85]`)**: Solid grounded `AGND` shield pour only — **0 active components**, clearing all THT solder tails (`Z_min = -1.544 mm`) and all 9 EMI keep-out zones (`U6`, `L1`, `Y1`, `U7`, `J1`, `U4`, `U1`, `U5`, `SW1`).
- **Top Apron (`Y = 85..99 mm`, `F.Cu` & `B.Cu`)**: `J_EXT_GEN_SMA` (`6.4 mm` SMA), `TP_LOOP` scope/GND loops, `J_PATCH_MATRIX` (6-ch crosspoint), `J_ANALOG_IDC` (`2×16`), `J_DMM` (`3-pos` pin/loop header), `SW_STEP`, `SW_TRIG`, `J_AUDIO_IN` (`3.5 mm` TRS, right of `USB_C_Plug_Corridor`), plus `U_CLAMP`, `U_LM334`, and `SW_KF` on `B.Cu`.
- **Right Apron (`X = 85..99 mm`, `F.Cu` & `B.Cu`)**: `RV_AUDIO_LVL`, `RV_DC_SWEEP`, `RV_IBIAS`, `SW_VREF`, `J_PWR_IDC` (`2×3` `VBUS`/`+3V3` tap), `LED_SIG`/`LED_CLIP`, `J_ADC_IDC` (`2×5`), `J_CH1_OUT_SMA`, `J_CH2_OUT_SMA`, `J_HP_OUT` (`3.5 mm` TRS), plus `J_USB_WING` (opt. `5 V`), `U_LDO`, `U_DAC` (`MCP4922`), `U_BUF` (`MCP664`/`OPA4376`), and `U_CLIP` on `B.Cu`.
- **Flush Bottom & Left Edges (`X = -1`, `Y = -1`)**: Keeps `PMOD_Insertion_Corridor` (`X ∈ [11, 74], Z > 0`) completely unobstructed for detached SPI OLED / PMOD modules.

---

## 4. Bill of Materials (BOM) — `100 × 100 mm` Analog-Wing (`v2` Compact)

### 4.1 PCB & Mechanical Hardware

| Ref | Qty | Component / Spec | Package / Form Factor | Role & Notes |
| :--- | :---: | :--- | :--- | :--- |
| `PCB1` | 1 | 4-Layer FR4 PCB (`100.0 × 100.0 × 1.6 mm`, `R=3.2 mm`) | `ENIG` / Matte Soldermask | **JLCPCB `≤ 100 × 100 mm` promo tier**; `AGND` guard plane under `85 × 85 mm` shadow |
| `MT1, MT2` | 2 | `10.0 mm` M3 Brass Standoffs + Screws/Nuts | M3 Hex / Cylindrical | `MT1` slotted (`Y=76..81 mm`) for `v3.2`/`v3.3`; `MT2` fixed at `(77.0, 8.5)` |
| `SUP1, SUP2` | 2 | `10.0 mm` Non-Conductive Support Bumpers | Nylon / Silicone Post | Supports unbolted BL `(4, 4)` and TR `(81, 81)` Demoboard corners |
| `FT1–FT4` | 4 | `5.0 mm` Adhesive Rubber Bench Feet (`Ø 8 mm`) | Corner Bumpers | Clears `B.Cu` apron SMD parts (`Z = -16.6..-11.6 mm`) |

### 4.2 Active ICs, Power & Protection *(Mounted on Outer L-Apron `B.Cu`)*

| Ref | Qty | Part / Value | Package | Role & Notes |
| :--- | :---: | :--- | :--- | :--- |
| `U_LDO` | 1 | `RT9013-33GB` or `TPS7A2033` (`+3.3 V` / opt. `+3.6 V`) | `SOT-23-5` | Low-noise analog LDO (`≥ 1.45 V` dropout margin at `4.75 V` USB sag) |
| `U_DAC` | 1 | `MCP4922-E/SL` (12-bit Dual SPI DAC) | `SOIC-14` | Driven over `J12` `SPI1` (`GPIO41–43`), `LDAC` tied low, `VREF = V_REF,ASIC` |
| `U_BUF` | 1 | `MCP664-E/SL` or `OPA4376` (Quad RRIO Op-Amp) | `SOIC-14` | Buffers `bus1/2/4`, DC sweep pot, and `V_REF,ASIC` / `V_MID` |
| `U_REF` | 1 | `MCP6002` (Dual RRIO Op-Amp) | `SOIC-8` | Buffers `V_REF,ASIC` and `V_MID = 1/2 V_REF,ASIC` |
| `U_LED_SIG` | 1 | `MCP6002` (Dual RRIO Op-Amp) | `SOIC-8` | Active precision rectifier + RC decay for `LED_SIG` (zero `0.6 V` dead zone) |
| `U_CLIP` | 1 | `TLV3202` or `LM393` (Dual Comparator) | `SOIC-8` | Window comparator (`< 10%` & `> 90%` `V_REF,ASIC`) driving `LED_CLIP` |
| `U_LM334` | 1 | `LM334M` + `1N4148` SMD diode | `SOIC-8` + `SOD-323` | Temp-compensated `13–250 µA` bias current source (`> 2 V` compliance) |
| `U_CLAMP` | 6 | `BAT54S` (Dual Series Schottky Diode) | `SOT-23` | Adaptive clamping to `GND` & `V_REF,ASIC` on all external `ua[x]` paths |

### 4.3 Controls, Indicators & Connectors *(Mounted on Outer L-Apron `F.Cu` unless noted)*

| Ref | Qty | Part / Value | Mounting / Pitch | Role & Notes |
| :--- | :---: | :--- | :--- | :--- |
| `J_ANALOG_IDC` | 1 | `2×16` Shrouded Box Header + `≤ 4 cm` IDC Cable | `2.54 mm` THT | Wrap-around link to Demoboard `J13` (`ANALOG`) |
| `J_PATCH_MATRIX` | 1 | Compact `6-ch` Crosspoint (`2×6` / DIP Switch) | `2.0 / 2.54 mm` THT | Shuttle- & PDK-agnostic mapping (`ua[0..5]` / `bus1..5`, `ibias`) |
| `J_PWR_IDC` | 1 | `2×3` Shrouded / Pin Header + `≤ 4 cm` Ribbon | `2.54 mm` THT | Compact tap for `VBUS` (`5 V`, `≤ 150 mA`), `+3V3`, & `GND` from Demoboard `J7` |
| `J_ADC_IDC` | 1 | `2×5` Shrouded Box Header + `≤ 4 cm` IDC Cable | `2.54 mm` THT | Bridges `SPI1` DAC & `48.2 kHz` AAF `ADC4/5` to Demoboard `J12` |
| `J_VSENSE` | 1 | `1×2` Pin Header + Flying Lead | `2.54 mm` THT | Optional `Auto-Sense` tap to Breakout `1×12` (`VCCD` / `VDD_CORE`) |
| `SW_VREF` | 1 | `4/5-pos` Compact Slide Selector Switch | THT / SMD | Selects `1.2 V / 1.5 V / 1.8 V / 3.3 V / Auto-Sense` target rail |
| `SW_KF` | 1 | `SPDT` SMD Slide Switch (`B.Cu` apron) | SMD | Selects `LM334` bias range (`K` / `F`) |
| `SW_STEP, SW_TRIG` | 2 | Tactile Pushbuttons (`5.2 × 5.2 mm`) | SMD / THT | Ratiometric `20% → 80%` step stimulus & spare `uio` trigger |
| `RV_DC, RV_BIAS` | 2 | `10 kΩ` Linear Thumbwheel / Rotary Potentiometers | THT | Manual DC sweep (`0..V_REF,ASIC`) and bias current control |
| `RV_AUDIO_LVL` | 1 | `10 kΩ` Logarithmic Potentiometer | THT | Scales `1–2 V_rms` audio-in down to `1.2–3.3 V` ASIC range |
| `J_AUDIO_IN, J_HP_OUT` | 2 | `3.5 mm` TRS Audio Jacks (`11.5 × 12 mm`) | THT RA | Stereo-to-mono Audio-In & `68 Ω`-protected Headphone-Out |
| `LED_SIG, LED_CLIP` | 2 | Neutral-White (`4000–5000 K`) & Red LEDs | `3 mm` THT / `0603` | Signal activity and ratiometric clipping indicators |
| `J_USB_WING` | 1 | USB Type-C Receptacle (`5 V` only, `B.Cu` apron) | SMD (`Opt.`) | Isolated `5 V` input bypassing ETR `F1` (`350 mA` PTC) |
| `J_EXT_GEN_SMA, J_CH1_SMA, J_CH2_SMA` | 3 | Right-Angle THT **SMA** Jacks (`6.35 × 6.35 mm`) | THT RA (`DNP Opt.`) | Compact coax I/O fitting `14 mm` apron (pair with SMA-to-BNC bench cables) |
| `TP_LOOP` | 6–8 | Keystone `5015/5019` Miniature Test Loops | SMD / THT (`DNP Opt.`) | `10:1` scope probe + ground-spring taps (`ua[0..4]`, `VREF`, `V_MID`, `DAC`) |
| `J_DMM` | 1 | `1×3` `2.54 mm` Pin / Loop Header | THT (`DNP Opt.`) | Compact `GND`, `VREF_ASIC`, and `I_BIAS_MEAS` jumper taps |

### 4.4 Key Passives

| Ref | Qty | Value / Spec | Role |
| :--- | :---: | :--- | :--- |
| `R_PROT` | 6 | `1 kΩ`, `0.25 W` (`0805` / `1206`) | Series fault-limiting resistor ahead of `BAT54S` clamp on each `ua[x]` |
| `R_AAF, C_AAF` | 2 ea | `1 kΩ` + `3.3 nF` (`C0G/NP0`) | `48.2 kHz` Nyquist anti-aliasing low-pass filter ahead of `J12` `ADC4/5` |
| `R_SUM, R_BT, C_IN` | 2 / 1 / 1 | `10 kΩ` (×2), `100 kΩ`, `2.2 µF` | Audio-In stereo-to-mono summing + `0.72 Hz` `V_MID` bias-tee |
| `C_HP, R_HP` | 2 ea | `100 µF` + `68 Ω` | Headphone-Out `20 Hz` DC blocker + short/ear protection |
| `R_50R` | 3 | `50 Ω`, `1%` | Coax series output impedance (`CH1/2`) & selectable `EXT_GEN_IN` termination |
| `C_DEC` | ~12 | `100 nF` (`0603` X7R) + `10 µF` (`0805`) | Local supply decoupling for LDO, DAC, op-amps, and comparators |
