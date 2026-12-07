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
