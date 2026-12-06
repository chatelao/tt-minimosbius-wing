# Mechanical Dimensions, Footprint Geometry & EMI Zones — ETR Demoboard (`v3.3` / `v3.2`)

This document provides exact KiCad-extracted board dimensions, datum coordinate systems, mounting holes, header pin locations, `50 × 50 mm` breakout envelope clearances, `B.Cu` standoff requirements, EMI keep-out zones, and `v3.2 → v3.3` mechanical deltas for designing a Wing PCB.

---

## 1. Board Outline & PCB Stackup

| Parameter | `v3.3` (`main`) | `v3.2` (`d830790c`) | Notes |
| :--- | :--- | :--- | :--- |
| **Width × Height** | **`85.00 × 85.00 mm`** | **`85.00 × 80.00 mm`** | `v3.3` added `+5.00 mm` at the top edge (`+Y_BL`) to accommodate `J11` (`IREF`) and move `J13`/`MT1`/`J1` clear of the breakout. |
| **Corner Radius** | `3.20 mm` | `3.20 mm` | All four outer corners rounded (`R = 3.20 mm`). |
| **Layer Count** | `4` layers (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`) | `4` layers | Derived from `tinytapeout-demo-job.gbrjob`. |
| **Total PCB Thickness** | **`1.561 mm`** nominal (`~1.6 mm`) | `~1.6 mm` | Copper `0.035 mm` (1 oz) × 4; FR4-7628 dielectrics `0.1855 / 1.030 / 0.1855 mm`; Blue soldermask. |

---

## 2. Datum Coordinate Systems

Two local coordinate conventions are provided in [`interfaces.json`](interfaces.json):

| Coordinate Frame | Origin `(0, 0)` in KiCad World Coords | Axes | Use Case |
| :--- | :--- | :--- | :--- |
| **`Bottom-Left` (`BL`)** *(Recommended)* | `(67.000, 97.500) mm` (`v3.3` & `v3.2`) | `+X` right, **`+Y` up** | **Invariant datum across `v3.2` and `v3.3`!** Bottom edge, PMODs, `MT2`, `J12`, `J7`, `J8`, and breakout `J5` share identical `(x_bl, y_bl)` in both revisions. |
| **`Top-Left` (`TL`)** | `v3.3`: `(67.000, 12.500) mm`<br>`v3.2`: `(67.000, 17.500) mm` | `+X` right, **`+Y` down** | Direct KiCad PCB overlay offset (`x_tl = x_kicad - 67.0`). |

Conversion between frames on **`v3.3`** (`85.00 × 85.00 mm`): `y_bl = 85.000 - y_tl` (`x_bl = x_tl`).  
Conversion on **`v3.2`** (`85.00 × 80.00 mm`): `y_bl = 80.000 - y_tl` (`x_bl = x_tl`).

---

## 3. Top-View Mechanical Layout (`v3.3`, `85.00 × 85.00 mm`)

```text
   X=0                                                                                X=85
Y_BL=85 +----------------------------------------------------------------------------------+ Y_TL=0
        | (MT1) [J11]        [==== J13 ANALOG (2x16) ====]                  [  J1 USB-C  ] |
        | 4,81  Iref         25.2..63.3, Y_BL=79.0/81.54                    76.21, 82.5    |
        |                                                                            (SW2) |
        |            +--------------------------------------------------+            BOOT  |
        |   [SW1]    |                                                  |   (U1)           |
        |   8-DIP    |        50 x 50 mm ASIC / FPGA BREAKOUT           |   LDO       [ ]  |
        |   11.5,55  |        X = 20.225 .. 70.225 mm                   |             [ ]  |
        |            |        Y_BL = 23.200 .. 73.200 mm                |  [J12]      [J7] |
        |  (SW3)     |        (Mates via J5 DF12: 60p L + 50p R)        |  ADC        1x16 |
        |  CLK       |                                                  |  2x5        MUX/ |
        |  3.7,27.5  |            [U6 RP2350B]                          |  74.9/77.4  PWR  |
        |            |            43.32, 33.97                          |             83.0 |
        |  (SW4)     +--------------------------------------------------+   [U4]           |
        |  RST                                                              7-SEG          |
        |  3.7,14.5                                                (MT2)    75.5,23.5 [J8] |
        |                                                          77,8.5             RUN  |
        | [J10]  [ J14 PMOD ]  [J9]  [ J15 PMOD ]  [J6]  [ J16 PMOD ]  [J4]                |
Y_BL=0  +----------------------------------------------------------------------------------+ Y_TL=85
          Bottom 32-pin continuous 2.54mm strip: X_BL = 2.84 .. 81.58 mm, Y_BL = 1.96 mm
```

---

## 4. Master Mechanical Coordinates Table (`v3.3`)

### 4.1 Mounting Holes & Connectors

| Designator | Type / Pitch | Drill (mm) | Rot (°) | Pin 1 `(X_TL, Y_TL)` | Pin 1 `(X_BL, Y_BL)` | Last Pin `(X_TL, Y_TL)` | Last Pin `(X_BL, Y_BL)` | Edge Clearance |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| **`MT1`** | M3 PTH (`GND` pad) | `3.2` | `0.0` | `(4.00, 4.00)` | `(4.00, 81.00)` | — | — | `4.00 mm` from Left & Top edges |
| **`MT2`** | M3 PTH (`GND` pad) | `3.2` | `0.0` | `(77.00, 76.50)` | `(77.00, 8.50)` | — | — | `8.00 mm` from Right, `8.50 mm` from Bottom |
| **`J13`** | `2×16` `2.54 mm` Vert. (`ANALOG`) | `1.0` | `90.0` | Pin 1: `(25.20, 6.00)` | Pin 1: `(25.20, 79.00)` | Pin 32: `(63.30, 3.46)` | Pin 32: `(63.30, 81.54)` | Top row `3.46 mm` from Top edge |
| **`J12`** | `2×5` `2.54 mm` Vert. (`ADC`) | `1.0` | `180.0` | Pin 1: `(74.88, 47.90)` | Pin 1: `(74.88, 37.10)` | Pin 10: `(77.42, 37.74)` | Pin 10: `(77.42, 47.26)` | Right col `7.58 mm` from Right edge |
| **`J11`** | `1×2` `2.54 mm` Vert. (`Iref`) | `1.0` | `-90.0` | Pin 1: `(16.44, 3.44)` | Pin 1: `(16.44, 81.56)` | Pin 2: `(13.90, 3.44)` | Pin 2: `(13.90, 81.56)` | `3.44 mm` from Top edge |
| **`J7`** | `1×16` `2.54 mm` Vert. (`MUX/PWR`) | `1.0` | `180.0` | Pin 1: `(83.00, 70.78)` | Pin 1: `(83.00, 14.22)` | Pin 16: `(83.00, 32.68)` | Pin 16: `(83.00, 52.32)` | `2.00 mm` from Right edge |
| **`J8`** | `1×2` `2.54 mm` Vert. (`RUN`) | `1.0` | `180.0` | Pin 1: `(83.00, 78.40)` | Pin 1: `(83.00, 6.61)` | Pin 2: `(83.00, 75.86)` | Pin 2: `(83.00, 9.15)` | `2.00 mm` from Right edge |
| **`J14`** | `2×6` `2.54 mm` RA Female (`INPUT`) | `1.0` | `90.0` | Pin 1: `(25.70, 80.50)` | Pin 1: `(25.70, 4.50)` | Pin 12: `(13.00, 83.04)` | Pin 12: `(13.00, 1.96)` | Bottom row `1.96 mm` from Bottom edge |
| **`J15`** | `2×6` `2.54 mm` RA Female (`BIDIR`) | `1.0` | `90.0` | Pin 1: `(48.56, 80.50)` | Pin 1: `(48.56, 4.50)` | Pin 12: `(35.86, 83.04)` | Pin 12: `(35.86, 1.96)` | Center `22.86 mm` (`0.900"`) right of `J14` |
| **`J16`** | `2×6` `2.54 mm` RA Female (`OUTPUT`) | `1.0` | `90.0` | Pin 1: `(71.42, 80.50)` | Pin 1: `(71.42, 4.50)` | Pin 12: `(58.72, 83.04)` | Pin 12: `(58.72, 1.96)` | Center `22.86 mm` (`0.900"`) right of `J15` |
| **`J10`** | `1×4` `2.54 mm` Vert. (`ui_in0..3`) | `1.0` | `-90.0` | Pin 1: `(10.46, 83.04)` | Pin 1: `(10.46, 1.96)` | Pin 4: `(2.84, 83.04)` | Pin 4: `(2.84, 1.96)` | `1.96 mm` from Bottom edge |
| **`J9`** | `1×3` `2.54 mm` Vert. (`uio3/RST/CLK`) | `1.0` | `-90.0` | Pin 1: `(33.32, 83.04)` | Pin 1: `(33.32, 1.96)` | Pin 3: `(28.24, 83.04)` | Pin 3: `(28.24, 1.96)` | `1.96 mm` from Bottom edge |
| **`J6`** | `1×3` `2.54 mm` Vert. (`uio0..2`) | `1.0` | `-90.0` | Pin 1: `(56.18, 83.04)` | Pin 1: `(56.18, 1.96)` | Pin 3: `(51.10, 83.04)` | Pin 3: `(51.10, 1.96)` | `1.96 mm` from Bottom edge |
| **`J4`** | `1×4` `2.54 mm` Vert. (`uo_out0..3`) | `1.0` | `-90.0` | Pin 1: `(81.58, 83.04)` | Pin 1: `(81.58, 1.96)` | Pin 4: `(73.96, 83.04)` | Pin 4: `(73.96, 1.96)` | `1.96 mm` from Bottom edge |
| **`J1`** | USB-C RA (`USB-TYPE-C-019`) | SMD + TH | `180.0` | Center: `(76.21, 2.50)` | Center: `(76.21, 82.50)` | — | — | Top edge receptacle (`+Y_BL` exit) |

### 4.2 Bottom 32-Pin Continuity & PMOD Spacing Proof

All 32 pads along `Y_BL = 1.96 mm` (`J10.4..J10.1`, `J14.12..J14.7`, `J9.3..J9.1`, `J15.12..J15.7`, `J6.3..J6.1`, `J16.12..J16.7`, `J4.4..J4.1`) fall on an **unbroken `2.54 mm` (`100 mil`) grid** from `X_BL = 2.84 mm` to `X_BL = 81.58 mm` (`31 × 2.54 = 78.74 mm`). Consecutive PMODs (`J14 → J15 → J16`) are spaced at `9 × 2.54 mm = 22.86 mm` (`0.900"`), enabling standard dual-PMOD or full 32-pin headers without pitch offsets.

### 4.3 Switches & User Controls (`v3.3`)

| Ref | Function | Center `(X_TL, Y_TL)` | Center `(X_BL, Y_BL)` | Clearance Notes |
| :--- | :--- | :--- | :--- | :--- |
| **`SW1`** | 8-pos Piano DIP (`ui_in[0..7]`) | `(11.50, 30.00)` | `(11.50, 55.00)` | Spans `Y_BL ≈ 44.0..66.0 mm` along left edge |
| **`SW2`** | Tactile `BOOT` button | `(80.00, 23.00)` | `(80.00, 62.00)` | Top-right below USB-C; must remain accessible for UF2 flashing |
| **`SW3`** | Tactile `CLOCK` button | `(3.70, 57.50)` | `(3.70, 27.50)` | Left edge (`v3.3` moved `-1.80 mm` closer to left edge vs `v3.2`'s `5.50`) |
| **`SW4`** | Tactile `RESET` button | `(3.70, 70.50)` | `(3.70, 14.50)` | Left edge (`v3.3` moved `-1.80 mm` closer to left edge vs `v3.2`'s `5.50`) |

---

## 5. Breakout Board Envelope, Vertical Stack & Clearances

### 5.1 `50 × 50 mm` Breakout Footprint (`J5` Hirose DF12 Carrier)

- **Breakout PCB Outline on `v3.3`:**
  - `X = 20.225 .. 70.225 mm` (`50.00 mm` wide)
  - `Y_TL = 11.800 .. 61.800 mm` / **`Y_BL = 23.200 .. 73.200 mm`** (`50.00 mm` tall, identical `Y_BL` in `v3.2` and `v3.3`)
- **Hirose `DF12NB(5.0)` Connectors (`0.5 mm` pitch):**
  - Left `60-pin` (`J5.L`, mates with breakout `J1`/`J2`): Pads cover `X = 24.425..28.025 mm`, `Y_BL = 44.000..58.500 mm` (`Y_TL = 26.500..41.000 mm`).
  - Right `50-pin` (`J5.R`, mates with breakout `J3`): Pads cover `X = 62.425..66.025 mm`, `Y_BL = 30.250..42.250 mm` (`Y_TL = 42.750..54.750 mm`).
- **Breakout `1×12` Power/MUX Header:** Located near the top edge of the breakout PCB at `Y_breakout_local ≈ 3.7–4.0 mm` (`Y_BL ≈ 69.2–69.5 mm` on Demoboard).
- **Vertical Stack Height (Above Demoboard `F.Cu`):**
  - `DF12NB(5.0)` mated board-to-board height = **`5.0 mm`**
  - Breakout PCB thickness = **`~1.6 mm`** + QFN/COB height (`~1.0 mm`) → **`~7.6 mm`** nominal total height above Demoboard top face (`~15 mm` if breakout `1×12` pins are populated).
- **Diagonal Pry Access:** Tiny Tapeout specifies popping breakouts off by inserting fingers under the **top-left `(20.23, 73.20) BL`** and **bottom-right `(70.23, 23.20) BL`** corners of the breakout PCB. A Wing must not obstruct these two corners above `F.Cu`.

### 5.2 Edge Overhangs & Bottom-Side (`B.Cu`) Profile (Under-Carrier Design)

- **Edge Clearances:**
  - **Top Edge (`Y_BL = 85`):** `J1` USB-C cable plug exits upward (`+Y_BL`, `X ≈ 71.7..80.7 mm`). Keep tall Wing components (`> 6 mm`) out of the USB-C plug entry corridor.
  - **Bottom Edge (`Y_BL = 0`):** Right-angle female PMODs `J14–J16` sit flush with the bottom edge; allow clear horizontal insertion depth below `Y_BL = 0` if PMOD modules (e.g., detached OLED) will plug in.
- **Bottom Side (`B.Cu`) Flatness & Standoffs:**
  - The Demoboard `B.Cu` is **almost completely flat** — the *only* components on `B.Cu` are the eight `0603` solder jumpers **`JP2..JP9`** at `X = 61.20 mm`, `Y_BL = 18.40..28.50 mm` (`Y_TL = 56.50..66.60 mm`).
  - However, THT solder tails of `J14–J16` (and any populated `J4, J6–J13` vertical headers) protrude **`~1.5–2.5 mm`** below `B.Cu`.
  - When mounting an **under-carrier Wing PCB**, use **`8–12 mm` M3 standoffs** at `MT1` and `MT2` (providing clearance for bottom-side headers/IDC plugs or solder tails) and add **non-conductive support bumpons/rests** beneath the unbolted **Bottom-Left (`~4, 4`)** and **Top-Right (`~81, 81`)** corners so mechanical forces do not flex the `2-bolt` diagonal mount.

---

## 6. EMI & Analog Keep-Out Zones (For Under-Carrier Wings)

Under-carrier Wings place active analog circuitry close beneath `B.Cu` (or on an oversized outer perimeter apron). Keep sensitive high-impedance `ua[x]` traces, gain stages, and op-amp summing nodes **outside** the following noisy switching/thermal footprints (`v3.3` coordinates), and place a solid grounded guard plane on the Wing beneath the Demoboard core:

| Source (`v3.3`) | Component | Center `(X_TL, Y_TL)` | Center `(X_BL, Y_BL)` | Recommended Keep-Out Box (`BL`, mm) | Primary Hazard |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`U6`** | `RP2350B` (`QFN-80`) | `(43.32, 51.04)` | `(43.32, 33.97)` | `X: 37.3..49.3`, `Y: 28.0..40.0` | `150 MHz` clocks, GPIO edges, internal buck |
| **`L1`** | `3.3 µH` SMPS Inductor | `(46.95, 40.60)` | `(46.95, 44.40)` | `X: 44.0..50.0`, `Y: 41.4..47.4` | **Strongest magnetic `dI/dt` switching field (`VREG_LX`)** |
| **`Y1`** | `12.000 MHz` Crystal | `(43.10, 62.30)` | `(43.10, 22.70)` | `X: 40.1..46.1`, `Y: 20.2..25.2` | `12 MHz` fundamental + harmonics |
| **`U7`** | `W25Q32` QSPI Flash | `(45.20, 32.90)` | `(45.20, 52.10)` | `X: 41.2..49.2`, `Y: 48.1..56.1` | High-speed XIP QSPI edges |
| **`J1`** | USB-C (`usb_d+/-`, `VBUS`) | `(76.21, 2.50)` | `(76.21, 82.50)` | `X: 70.2..82.2`, `Y: 77.5..87.5` | `12 Mbps` USB bursts + cable ESD |
| **`U4`** | 7-Segment LED Display | `(75.50, 61.50)` | `(75.50, 23.50)` | `X: 69.5..81.5`, `Y: 15.5..31.5` | `~2.5 mA/seg` digital current steps |
| **`U1`** | `TLV1117LV33` LDO | `(71.65, 31.75)` | `(71.65, 53.25)` | `X: 67.7..75.7`, `Y: 49.3..57.3` | Local thermal rise (keep precision references away) |
| **`SW1`** | 8-pos Input DIP | `(11.50, 30.00)` | `(11.50, 55.00)` | `X: 5.5..17.5`, `Y: 44.0..66.0` | Mechanical force / finger proximity |

---

## 7. Complete Revision Delta Table: ETR Demoboard `v3.2` vs `v3.3`

| Feature | `v3.2` (`d830790c`, late 2025) | `v3.3` (`293a3e21`/`main`, 2026) | Wing Compatibility Impact |
| :--- | :--- | :--- | :--- |
| **Board Size** | `85.00 × 80.00 mm` | **`85.00 × 85.00 mm`** (`+5.00 mm` top edge) | Align using **Bottom-Left `(0, 0)`** datum (`Y_BL` matches for bottom/right features). |
| **`MT1` Position (`BL`)** | `(4.00, 76.00) mm` | **`(4.00, 81.00) mm`** (`+5.00 mm` Y) | **Use slotted mounting holes or dual-position hole (`Y_BL = 76.0` & `81.0`)** on under-carrier Wing to support both `v3.2` and `v3.3`! |
| **`MT2` Position (`BL`)** | `(77.00, 8.50) mm` | `(77.00, 8.50) mm` (Unchanged) | Invariant anchor point. |
| **`J13` / `J14` ANALOG (`BL`)** | Ref `J14` at `(25.20, 75.00) mm` | Ref **`J13`** at **`(25.20, 79.00) mm`** (`+4.00 mm` Y) | Flexible ribbon/IDC cable easily absorbs `4 mm` shift; rigid mating headers do not! |
| **`J12` / `J16` ADC (`BL`)** | Ref `J16` at `(74.88, 37.10) mm` | Ref **`J12`** at `(74.88, 37.10) mm` | Identical coordinates & pinout; only reference designator changed. |
| **PMOD Refs (`BL`)** | `J11` (IN), `J12` (BIDIR), `J13` (OUT) | **`J14`** (IN), **`J15`** (BIDIR), **`J16`** (OUT) | Identical coordinates & pinouts. |
| **MUX / RUN Refs (`BL`)** | `J8` (`1×16`), `J7` (`1×2` RUN) | **`J7`** (`1×16`), **`J8`** (`1×2` RUN) | Identical coordinates & pinouts (designators swapped). |
| **`J1` USB-C (`BL`)** | `(76.21, 77.50) mm` | **`(76.21, 82.50) mm`** (`+5.00 mm` Y) | Moves upward with top edge. |
| **Analog Termination** | `22× 10 MΩ` pull-downs (`R32..R53`) | **`22× SP3022-01ETG-MS` ESD TVS (`D6..D27`)** | Neither provides low-voltage clamping; Wing protection still required. |
| **`IREF` Current Source** | *Absent* | **Added `U5` (`MCP6001`) + `Q1` + `J11` (`1×2`)** | Do not rely solely on `J11` if supporting `v3.2` boards. |
| **Manual Clk / Rst** | Direct RC + `SW3`/`SW4` at `X=5.5 mm` | Added `U2`/`U3` (`NC7SP14P5X`) Schmitt inverters; `SW3`/`SW4` at `X=3.7 mm` | SDK detects `v3.3` via `GPIO15` (`MANUAL_PROJCLK`) idling LOW. |
| **Component Refs (`U*`/`JP*`)** | `U2`=7-seg, `U3`=RP2350, `U4`=Flash, `JP1..8`=7-seg, `JP9`=clk | `U4`=7-seg, `U6`=RP2350, `U7`=Flash, **`JP2..9`**=7-seg, **`JP1`**=clk | `JP2..9` remain the only active `B.Cu` parts (`X=61.2`, `Y_BL=18.4..28.5`). |
