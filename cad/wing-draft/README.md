# Analog-Wing Under-Carrier 3D Layout Draft & Complete Stack

Mechanical 3D draft of the **Multi-PDK Analog-Wing (`140.0 × 125.0 mm`)** stacked beneath the **Tiny Tapeout ETR Demoboard (`v3.3`)** and **SKY130 QFN ASIC Carrier (`breakout-sky-qfn v3.2`)**.

![Complete 3-Board Stack Render](renders/stack_render.png)

---

## 1. Deliverables

| File | Format | Size | Purpose |
| :--- | :--- | :---: | :--- |
| [`devboard_carrier_wing_stack.step`](devboard_carrier_wing_stack.step) | STEP AP214 (colored, hierarchical) | ~21.3 MiB | Complete 3-board stack (Wing + ETR Demoboard v3.3 + SKY130 QFN Carrier) |
| [`wing_layout_draft.step`](wing_layout_draft.step) | STEP AP214 (colored, hierarchical) | ~610 KiB | Standalone Wing PCB (`140 × 125 mm`), mounting hardware, and outer-apron component placement |
| [`devboard_carrier_wing_stack.glb`](devboard_carrier_wing_stack.glb) | Binary glTF 2.0 | ~5.4 MiB | Mesh preview of the complete 3-board stack |
| [`build_wing_stack.py`](build_wing_stack.py) | Python 3 (OpenCascade `OCP`) | — | Generator, automated EMI/THT/USB-C/PMOD collision checker, and renderer |
| [`renders/`](renders/) | PNG | 5 images | `stack_render.png`, `01_stack_iso_top.png`, `02_stack_iso_bottom.png`, `03_stack_side_profiles.png`, `04_wing_top_layout.png` |

---

## 2. Stackup & Mechanical Dimensions

- **Datum `(0, 0, 0)`**: Bottom-Left outer corner of ETR Demoboard `v3.3` `B.Cu`.
- **Wing Envelope**: `X ∈ [-27.5, +112.5] mm` (`140.0 mm` wide), `Y ∈ [-15.0, +110.0] mm` (`125.0 mm` tall), `R = 4.0 mm` corners.
- **Z-Stackup**:
  - `Z = -16.600 .. -11.600 mm`: 4× `5.0 mm` rubber bench feet at outer corners
  - `Z = -11.600 .. -10.000 mm`: 4-layer Wing PCB (`1.600 mm` FR4)
  - `Z = -10.000 .. 0.000 mm`: `10.0 mm` M3 brass standoffs at `MT1` (slotted `Y = 76.0..81.0` for `v3.2`/`v3.3`) & `MT2` `(77.0, 8.5)`, plus 2× nylon corner support bumpers at `(4.0, 4.0)` and `(81.0, 81.0)`
  - `Z = 0.000 .. +1.561 mm`: ETR Demoboard `v3.3` (`85.0 × 85.0 mm`)
  - `Z = +1.556 .. +6.556 mm`: Hirose `DF12NB(5.0)` mated stack
  - `Z = +6.641 .. +8.112 mm`: SKY130 QFN Carrier (`50.0 × 50.0 mm`)

---

## 3. Wing Apron Partitioning (`0` Collisions Verified)

![Wing Top Layout Plan](renders/04_wing_top_layout.png)

- **Demoboard Shadow (`X ∈ [0, 85], Y ∈ [0, 85]`)**: Solid grounded `AGND` shield pour only — **0 active components**, clearing all THT solder tails (`Z_min = -1.544 mm`) and all 9 EMI keep-out zones (`U6`, `L1`, `Y1`, `U7`, `J1`, `U4`, `U1`, `U5`, `SW1`).
- **Top Apron (`Y = 85..110 mm`, `X < 68 mm`)**: `J_ANALOG_IDC_2x16`, `J_PATCH_MATRIX_6CH` (6-ch crosspoint), `U_CLAMP_ARRAY` (`1 kΩ + BAT54S`), `J_EXT_GEN_BNC`, `J_AUDIO_IN_TRS`, `RV_AUDIO_LVL`, and Keystone scope probe/GND test loops — leaving `USB_C_Plug_Corridor` (`X ∈ [70.2, 82.2]`) completely open.
- **Left Apron (`X = -27.5..0 mm`)**: `J_DMM_3POS` (`GND`, `VREF_ASIC`, `I_BIAS_MEAS`), `U_LM334_BIAS` + `SW_KF_RANGE`, `RV_DC_SWEEP`, `RV_IBIAS`, `SW_STEP`, and `SW_TRIG`.
- **Right Apron (`X = 85..112.5 mm`)**: `J_USB_WING_5V` (optional isolated `5 V`), `SW_VREF_SEL` (`1.2V/1.5V/1.8V/3.3V/Sense`), `U_LDO_3V3`, `J_PWR_IDC_2x8` (`J7` tap), `J_ADC_IDC_2x5` (`J12` tap), `U_MCP4922_DAC`, `U_QUAD_OPAMP`, `LED_LEVEL_WHT` & `LED_CLIP_RED`, `J_CH1_OUT_BNC`, `J_CH2_OUT_BNC`, and `J_HP_OUT_TRS` (`3.5 mm` headphone out).
- **Front Edge (`Y < 0`)**: Keeps `PMOD_Insertion_Corridor` (`X ∈ [11, 74], Z > 0`) completely unobstructed for detached SPI OLED / PMOD modules.

---

## 4. Bill of Materials (BOM) — Analog-Wing (`v1` Draft)

### 4.1 PCB & Mechanical Hardware

| Ref | Qty | Component / Spec | Package / Form Factor | Role & Notes |
| :--- | :---: | :--- | :--- | :--- |
| `PCB1` | 1 | 4-Layer FR4 PCB (`140.0 × 125.0 × 1.6 mm`, `R=4 mm`) | `ENIG` / Matte Soldermask | Under-carrier baseboard with `AGND` guard plane under `85 × 85 mm` shadow |
| `MT1, MT2` | 2 | `10.0 mm` M3 Brass Standoffs + Screws/Nuts | M3 Hex / Cylindrical | `MT1` slotted (`Y=76..81 mm`) for `v3.2`/`v3.3`; `MT2` fixed at `(77.0, 8.5)` |
| `SUP1, SUP2` | 2 | `10.0 mm` Non-Conductive Support Bumpers | Nylon / Silicone Post | Supports unbolted BL `(4, 4)` and TR `(81, 81)` Demoboard corners |
| `FT1–FT4` | 4 | `5.0 mm` Rubber Bench Feet | Adhesive / M3 Corner | Transfers BNC & pushbutton forces directly to bench (`Z = -16.6..-11.6 mm`) |

### 4.2 Active ICs, Power & Protection

| Ref | Qty | Part / Value | Package | Role & Notes |
| :--- | :---: | :--- | :--- | :--- |
| `U_LDO` | 1 | `RT9013-33GB` or `TPS7A2033` (`+3.3 V` / opt. `+3.6 V`) | `SOT-23-5` | Low-noise analog LDO (`≥ 1.45 V` dropout margin at `4.75 V` USB sag) |
| `U_DAC` | 1 | `MCP4922-E/SL` (12-bit Dual SPI DAC) | `SOIC-14` | Driven over `J12` `SPI1` (`GPIO41–43`), `LDAC` tied low, `VREF = V_REF,ASIC` |
| `U_BUF` | 1 | `MCP664-E/SL` or `OPA4376` (Quad RRIO Op-Amp) | `SOIC-14` | Buffers `bus1/2/4`, DC sweep pot, and `V_REF,ASIC` / `V_MID` |
| `U_REF` | 1 | `MCP6002` (Dual RRIO Op-Amp) | `SOIC-8` | Buffers `V_REF,ASIC` and `V_MID = 1/2 V_REF,ASIC` |
| `U_LED_SIG` | 1 | `MCP6002` (Dual RRIO Op-Amp) | `SOIC-8` | Active precision rectifier + RC decay for `LED_SIG` (zero `0.6 V` dead zone) |
| `U_CLIP` | 1 | `TLV3202` or `LM393` (Dual Comparator) | `SOIC-8` | Window comparator (`< 10%` & `> 90%` `V_REF,ASIC`) driving `LED_CLIP` |
| `U_LM334` | 1 | `LM334M` / `LM334Z` + `1N4148` diode | `SOIC-8` / `TO-92` | Temp-compensated `13–250 µA` bias current source (`> 2 V` compliance) |
| `U_CLAMP` | 6 | `BAT54S` (Dual Series Schottky Diode) | `SOT-23` | Adaptive clamping to `GND` & `V_REF,ASIC` on all external `ua[x]` paths |

### 4.3 Controls, Indicators & Connectors

| Ref | Qty | Part / Value | Mounting / Pitch | Role & Notes |
| :--- | :---: | :--- | :--- | :--- |
| `J_ANALOG_IDC` | 1 | `2×16` Shrouded Box Header + `≤ 4 cm` IDC Cable | `2.54 mm` THT | Wrap-around link to Demoboard `J13` (`ANALOG`) |
| `J_PATCH_MATRIX` | 1 | `6-ch` Crosspoint Header (`2×16` / `6×6`) + Jumpers | `2.54 mm` THT | Shuttle- & PDK-agnostic mapping (`ua[0..5]` / `bus1..5`, `ibias`) |
| `J_PWR_IDC` | 1 | `2×8` Shrouded Box Header + `≤ 4 cm` IDC Cable | `2.54 mm` THT | Taps `VBUS` (`5 V`, `≤ 150 mA` budget), `+3V3`, & MUX from Demoboard `J7` |
| `J_ADC_IDC` | 1 | `2×5` Shrouded Box Header + `≤ 4 cm` IDC Cable | `2.54 mm` THT | Bridges `SPI1` DAC & `48.2 kHz` AAF `ADC4/5` to Demoboard `J12` |
| `J_VSENSE` | 1 | `1×2` Pin Header + Flying Lead | `2.54 mm` THT | Optional `Auto-Sense` tap to Breakout `1×12` (`VCCD` / `VDD_CORE`) |
| `SW_VREF` | 1 | `4/5-pos` Slide or Rotary Selector Switch | THT | Selects `1.2 V / 1.5 V / 1.8 V / 3.3 V / Auto-Sense` target rail |
| `SW_KF` | 1 | `SPDT` Slide Switch | THT | Selects `LM334` bias range (`K` / `F`) |
| `SW_STEP, SW_TRIG` | 2 | Tactile Pushbuttons (`6×6 mm`) | THT / SMD | Ratiometric `20% → 80%` step stimulus & spare `uio` trigger |
| `RV_DC, RV_BIAS` | 2 | `10 kΩ` Linear Thumbwheel / Rotary Potentiometers | THT | Manual DC sweep (`0..V_REF,ASIC`) and bias current control |
| `RV_AUDIO_LVL` | 1 | `10 kΩ` Logarithmic Potentiometer | THT | Scales `1–2 V_rms` audio-in down to `1.2–3.3 V` ASIC range |
| `J_AUDIO_IN, J_HP_OUT` | 2 | `3.5 mm` TRS Audio Jacks | THT RA | Stereo-to-mono Audio-In & `68 Ω`-protected Headphone-Out |
| `LED_SIG, LED_CLIP` | 2 | Neutral-White (`4000–5000 K`) & Red LEDs | `3 mm` THT / `0603` | Signal activity and ratiometric clipping indicators |
| `J_USB_WING` | 1 | USB Type-C Receptacle (`5 V` only) + Schottky | SMD + THT (`Opt.`) | Isolated `5 V` input bypassing ETR `F1` (`350 mA` PTC) |
| `J_EXT_GEN, J_CH1, J_CH2` | 3 | BNC / SMA Combo Coax Jacks | THT (`DNP Opt.`) | Robust benchtop lab stimulus (`EXT_GEN_IN`) & `50 Ω` outputs |
| `TP_LOOP` | 10+ | Keystone `5000/5010` Test Loops (Signal + `GND` pairs) | THT (`DNP Opt.`) | `10:1` scope probe + ground-spring taps (`ua[0..4]`, `VREF`, `V_MID`, `DAC`) |
| `J_DMM` | 3 | `2 mm` Banana Jacks / `5.08 mm` Screw Terminals | THT (`DNP Opt.`) | `GND`, `VREF_ASIC`, and inline `I_BIAS_MEAS` current-shunt jumper |

### 4.4 Key Passives

| Ref | Qty | Value / Spec | Role |
| :--- | :---: | :--- | :--- |
| `R_PROT` | 6 | `1 kΩ`, `0.25 W` (`1206`) | Series fault-limiting resistor ahead of `BAT54S` clamp on each `ua[x]` |
| `R_AAF, C_AAF` | 2 ea | `1 kΩ` + `3.3 nF` (`C0G/NP0`) | `48.2 kHz` Nyquist anti-aliasing low-pass filter ahead of `J12` `ADC4/5` |
| `R_SUM, R_BT, C_IN` | 2 / 1 / 1 | `10 kΩ` (×2), `100 kΩ`, `2.2 µF` | Audio-In stereo-to-mono summing + `0.72 Hz` `V_MID` bias-tee |
| `C_HP, R_HP` | 2 ea | `100 µF` + `68 Ω` | Headphone-Out `20 Hz` DC blocker + short/ear protection |
| `R_50R` | 3 | `50 Ω`, `1%` | Coax series output impedance (`CH1/2`) & selectable `EXT_GEN_IN` termination |
| `C_DEC` | ~12 | `100 nF` (`0603` X7R) + `10 µF` (`0805`) | Local supply decoupling for LDO, DAC, op-amps, and comparators |

