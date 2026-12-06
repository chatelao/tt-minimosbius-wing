# Tiny Tapeout ETR DevBoard Interface Summary (Wing Design Guide)

This directory provides a KiCad-verified electrical and mechanical interface specification for the **Tiny Tapeout ETR Demoboard** (`v3.3` primary, with full `v3.2` revision deltas) and its interchangeable **SKY130 / IHP / GF180** ASIC breakout boards. It is intended as the authoritative hardware reference for designing plug-on, under-carrier, or mezzanine **Analog/Mixed-Signal Wings** (such as the multi-PDK `mini-MOSbius` Analog Wing).

## Document Index

| File | Contents | Audience |
| :--- | :--- | :--- |
| **[README.md](README.md)** | Executive overview, master connector summary, 9 critical Wing architecture findings, and interconnection strategies. | System & Wing Architects |
| **[interfaces-electrical.md](interfaces-electrical.md)** | Complete pinouts, power tree & `350 mA` fuse budget, `J13` cross-PDK/shuttle analog mapping, `J12` ADC/SPI1 muxing, `J11` `/IREF` circuit, PMOD/bottom-strip/MUX headers, `DF12` breakout interface, breakout 1×12 power/sense headers, and full 48-GPIO RP2350B allocation. | Schematic & Firmware Engineers |
| **[mechanical-dimensions.md](mechanical-dimensions.md)** | Board outlines (`v3.3` vs `v3.2`), dual datum coordinate systems (`Bottom-Left` invariant vs `Top-Left`), mounting holes, exact pin coordinates, 32-pin bottom strip geometry, 50×50 mm breakout envelope & `DF12` stack height, `B.Cu` clearances, EMI keep-out zones, and `v3.2 → v3.3` deltas. | PCB Layout & Mechanical Engineers |
| **[interfaces.json](interfaces.json)** | Machine-readable KiCad-parsed coordinates (`x_tl`, `y_tl`, `x_bl`, `y_bl`), pinout nets, drill sizes, cross-PDK analog table, RP2350B GPIO map, and EMI keep-out boxes. | KiCad / CAD / Test Automation Scripts |

## Authoritative Sources

All electrical nets, BOM values, stackup data, and PCB coordinates in this directory were extracted directly from the official Tiny Tapeout repositories and verified against the local `mini-MOSbius` design:

- **Demoboard PCB & Schematics:** `TinyTapeout/tt-demo-pcb` (`main` commit `bbf3dd1f` / PCB `293a3e21` = **v3.3**; commit `d830790c` = **v3.2**)
- **Production Gerbers, Stackup & BOM:** `TinyTapeout/pcb-files` (`ETR/demoboard/v3p3/`, `ETR/demoboard/v3p2/`, `ETR/breakout-skyqfn-v3p2/`, `ETR/breakout-ihp-qfn-v1p2/`)
- **ASIC Breakout PCBs:** `TinyTapeout/breakout-pcb` (`breakout-sky-qfn`, `breakout-ihp-qfn`, `breakout-gf-cob`)
- **MicroPython Firmware & SDK:** `TinyTapeout/tt-micropython-firmware` (`gpio_map_dbv3.py`, `adc.py`, `analog_current_source.py`, `demoboard_detect.py`)
- **Target ASIC Reference:** [`info.yaml`](../../ttsky25b-minimosbius/info.yaml), [`src/project.v`](../../ttsky25b-minimosbius/src/project.v), [`docs/info.md`](../../ttsky25b-minimosbius/docs/info.md), and Tiny Tapeout shuttle pages (`ttsky25a` #490, `ttsky25b` #526, `ttsky26a` #494).

---

## 1. Demoboard Architecture Overview

The **Tiny Tapeout ETR Demoboard** is an `85 × 85 mm` (`v3.3`) or `85 × 80 mm` (`v3.2`), 4-layer carrier PCB built around a **Raspberry Pi RP2350B** (`QFN-80`, 48 GPIOs, 8× 12-bit SAR ADC channels on `GPIO40..47`). It hosts interchangeable `50 × 50 mm` ASIC or FPGA breakout boards via two keyed **Hirose DF12** surface-mount board-to-board connectors (`60-pin` + `50-pin`, `0.5 mm` pitch, `5.0 mm` stacked height).

Two features define the Wing integration model:
1. **The Demoboard carries only `VBUS` (`5 V` USB) and `+3V3` (`TLV1117LV33`)**: ASIC core rails (`1.8 V` on SKY130, `1.2 V` on IHP) are regulated locally on the `50 × 50 mm` breakout board and are *not* brought back to any Demoboard header.
2. **All analog pins route passively from the ASIC breakout to `J13` (`ANALOG`), while RP2350B ADCs and SPI1 route to `J12` (`ADC`)**: There is no internal switch matrix linking `ua[x]` to RP2350B ADCs on the Demoboard—the Wing (or jumper wires) bridges `J13` and `J12`.

---

## 2. Master Interface Quick-Reference Table

> **Population Note:** In the official `v3.3` JLC PCBA BOM/CPL (`pcb-files/ETR/demoboard/v3p3`), only `J1` (USB-C), `J2`/`J3` (Hirose DF12), and `J14–J16` (the 3 right-angle female PMOD sockets) are SMT factory-populated; all vertical `2.54 mm` pin headers (`J4, J6–J13`) are marked `[DNP]` in KiCad, though shipped analog/demo kits commonly hand-populate `J13`, `J12`, and/or `J11`. A Wing design must account for both unpopulated and pre-soldered vertical headers.

| Function / Silkscreen | `v3.3` Ref | `v3.2` Ref | Form Factor / Pitch | KiCad BOM Status | Key Signals | Wing Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ANALOG Header** | `J13` | `J14` | `2×16` vertical, `2.54 mm` | DNP (often kit-populated) | 22× analog nets (`/A../X`), 9× `GND`, 1× `+3V3` | **Primary ASIC analog I/O** (`ua[0..5]` / `an0..21`) |
| **ADC / Aux-SPI Header** | `J12` | `J16` | `2×5` vertical, `2.54 mm` | DNP (often kit-populated) | `/ADC1..5` (`GPIO41..45`), 4× `GND`, 1× `+3V3` | **2× ADC capture + collision-free `SPI1` DAC bus** |
| **IREF Current Source** | `J11` | *N/A* | `1×2` vertical, `2.54 mm` | DNP (`v3.3` only) | `/IREF` (`0–330 µA` PWM source), `GND` | Built-in programmable bias current source (`v3.3+`) |
| **INPUT PMOD** | `J14` | `J11` | `2×6` RA female, `2.54 mm` | **SMT Populated** | `ui_in[0..7]`, 2× `GND`, 2× `+3V3` | Drive/monitor digital inputs (e.g., MOSbius shift reg) |
| **BIDIR PMOD** | `J15` | `J12` | `2×6` RA female, `2.54 mm` | **SMT Populated** | `uio[0..7]`, 2× `GND`, 2× `+3V3` | Digital bidir expansion / detached SPI OLED / PSRAM |
| **OUTPUT PMOD** | `J16` | `J13` | `2×6` RA female, `2.54 mm` | **SMT Populated** | `uo_out[0..7]`, 2× `GND`, 2× `+3V3` | Read ASIC digital outputs (`dat_out`, etc.) |
| **Bottom 32-Pin Strip Aux** | `J10, J9, J6, J4` | `J10, J9, J6, J4` | `1×4, 1×3, 1×3, 1×4` (`2.54 mm`) | DNP | `ui_in[0..3]`, `uio[0..3]`, `uo_out[0..3]`, `~project_rst`, `ext_project_clk` | Continuous `2.54 mm` single-edge mezzanine option |
| **MUX / Power / Reserved** | `J7` | `J8` | `1×16` vertical, `2.54 mm` | DNP | `VBUS` (`5V`), `+3V3`, `GND`, `ctrl_ena/inc/rst`, `res0..4` | **Only Demoboard header exposing `VBUS` (`5V`)** |
| **RP2350B RUN / Reset** | `J8` | `J7` | `1×2` vertical, `2.54 mm` | DNP | `/RUN`, `GND` | External MCU hardware reset |
| **USB-C Receptacle** | `J1` | `J1` | 16-pin USB-C RA | **SMT Populated** | `VBUSRW`, `usb_d+`, `usb_d-`, `5.1k` CC | Host PC data (`USB-CDC/WebUSB`) & `5V` input (`F1=350mA`) |
| **Breakout Carrier Mating** | `J5` (`J2/J3`) | `J5` (`J2/J3`) | `DF12NB(5.0)` `60p + 50p`, `0.5 mm` | **SMT Populated** | All ASIC digital/analog, `VBUS`, `+3V3`, `mng0..7`, `res0..4` | Hosts `50 × 50 mm` SKY130 / IHP / GF180 / FPGA card |
| **Breakout Local Power/MUX** | *Breakout `J2` (SKY) / `J1` (IHP)* | *same* | `1×12` vertical, `2.54 mm` | DNP on breakout | `VCCD/VDD_CORE`, `VCC_REG/VCORE_REG`, `VDDA/VAA`, `VDD_IO`, `GND`, MUX | **Only tap for ASIC `V_CORE` (`1.8V`/`1.2V`) & `V_ASIC_SENSE`** |

---

## 3. Nine Critical Findings & Pitfalls for Wing Architects

These findings highlight essential hardware constraints verified directly from the KiCad PCBs and schematics—including several places where earlier assumptions (e.g., in [`../DESIGN.md`](../DESIGN.md) and [`../hw_design.md`](../hw_design.md)) need concrete hardware adjustments:

1. **`J12` (`ADC`) Solves Both ADC Capture AND On-Wing SPI DAC Without `uio` Collisions**
   - On the **RP2350B (`QFN-80`)**, ADC inputs are **GPIO40–GPIO47**—*not* `GPIO26–29` (`uio[1..4]`), which are purely digital on QFN-80 (unlike RP2040 / RP2350A QFN-60).
   - `J12` exposes `ADC1..ADC5` = **`GPIO41..GPIO45`**. Because `GPIO41–43` map directly to **`SPI1_CSn` / `SPI1_SCK` / `SPI1_TX`**, a Wing can drive a write-only 12-bit SPI DAC (e.g., MCP4922, tying `LDAC` to `GND` or another pin) on `GPIO41..43` *and* simultaneously digitize 2× analog channels on `ADC4`/`ADC5` (`GPIO44`/`GPIO45`) using **only `J12`**, with **zero collisions** against any Tiny Tapeout `ui_in`/`uio`/`uo_out` pin on an unmodified stock ETR board!
   - **Pin-Order Trap on `J12`:** Pins 7 and 8 are swapped relative to numeric order—**Pin 7 = `/ADC5` (`GPIO45`)** and **Pin 8 = `/ADC4` (`GPIO44`)**.

2. **`J13` (`ANALOG`) Pinout Varies Across PDKs, Across Shuttles, and Even Non-Alternates in Row Order**
   - `J13` exposes 22 analog letters (`/A`–`/X`, skipping `I` and `O`). SKY130 uses 12 (`C,D,F,G,J,K` and `X,W,U,T,R,Q`), IHP uses 16, and GF180 uses all 22.
   - Even for the exact same `mini-MOSbius` design (`tt_um_mosbius`), **shuttle pinouts change**: `ttsky25a` (#490) and `ttsky26a` (#494) route `ua[0..5]` to **`K, C, J, D, G, F`**, whereas `ttsky25b` (#526) routes `ua[0..5]` to **`Q, W, X, R, T, U`**.
   - **Row-Order Trap on `J13`:** While most letters sit sequentially on alternating top/bottom rows, three pairs are inverted vertically in pin numbering (`E` is Pin 8 top while `F` is Pin 7 bottom; `L` is Pin 16 top while `M` is Pin 15 bottom; `S` is Pin 24 top while `T` is Pin 23 bottom).
   - **Implication:** A multi-shuttle, multi-PDK Wing **cannot hardwire 6 fixed `J13` pins** to `bus1..5` and `ibias`; it must use a pin-patch matrix, DIP/jumper selector, or analog crosspoint/mux.

3. **Strict `350 mA` PTC Fuse Budget (`F1`) on Demoboard `VBUS`**
   - USB-C `VBUSRW` passes through `F1` (`0ZCK0035FF2G`, **`350 mA` hold** PTC fuse) and `FB1` (`120 Ω`) before feeding `U1` (`TLV1117LV33`, `1 A` LDO), `J7.16` (`VBUS`), and the breakout board.
   - Because a stock ETR Demoboard + ASIC breakout already draws **~180–200 mA**, tapping `J7.16` (`VBUS`) or `+3V3` leaves **at most ~150 mA continuous** for the Wing (including op-amps, DAC, clipping/level LEDs, and headphone load). Wings requiring higher current or guaranteed noise isolation should include their own USB-C or bench `5 V` input (with reverse/backfeed protection).

4. **ASIC Core Supply (`1.8 V` / `1.2 V`) Is Not on Any Demoboard Header**
   - The Demoboard exposes only `VBUS` (`5 V`) and `+3V3`. The ASIC core rail (`VCCD = 1.8 V` via `AP2112K-1.8` on SKY130; `VDD_CORE = 1.2 V` via `AP2112K-1.2` on IHP) is regulated locally on the `50 × 50 mm` breakout board and broken out **only** on the breakout's `1×12` header (`SKY130 J2` / `IHP J1`).
   - Also note: `ttsky25b-minimosbius` sets `uses_3v3: true`, so its internal analog switches (`tt_asw_3v3`) and analog blocks use **`VAPWR = VDDA = 3.3 V`** alongside **`VDPWR = VCCD = 1.8 V`** (`V_IO` on `breakout-skyqfn-v3p2` is strapped to `3.3 V` via `R4` + `R8`). A ratiometric Wing must offer a local `1.2V / 1.5V / 1.8V / 3.3V` selector *plus* an optional flying lead to the breakout `1×12` header for true `Auto-Sense` (`VCCD` / `VDD_CORE`).

5. **Only Two Diagonal `M3` Mounting Holes (`MT1`, `MT2`)**
   - The Demoboard has **no 4-corner mounting holes**: only `MT1` (top-left, `(4.0, 81.0)` BL) and `MT2` (bottom-right, `(77.0, 8.5)` BL) exist. An under-carrier Wing must combine M3 standoffs at `MT1`/`MT2` with non-conductive rubber/nylon support bumpers or corner rests at Bottom-Left `(4, 4)` and Top-Right `(81, 81)` to resist pushbutton and BNC torque.

6. **`v3.2` vs `v3.3` Dimensional Shift — Use Bottom-Left `(0, 0)` as the Mechanical Datum**
   - `v3.2` is `85.0 × 80.0 mm`, whereas `v3.3` extended `+5.0 mm` at the top edge to **`85.0 × 85.0 mm`**.
   - Relative to **Bottom-Left `(0, 0)`**, `MT2`, `J14–J16` PMODs, the 32-pin bottom strip, `J7`, `J8`, `J12` (`ADC`), and the `J5` breakout footprint are **100% coordinate-identical** across `v3.2` and `v3.3`. Only `MT1` (`+5.0 mm` Y), `J1` USB-C (`+5.0 mm` Y), `J13` ANALOG (`+4.0 mm` Y), and the newly added `J11` (`IREF`) moved.

7. **Demoboard `v3.3` Analog Protection Is `5 V / 6 V` ESD-Only — Not Low-Voltage ASIC Clamping**
   - `v3.3` replaced `v3.2`'s `10 MΩ` pull-downs (`R32..R53`) with 22× `SP3022-01ETG-MS` TVS diodes (`0.25 pF`, `5 V` standoff $V_{\text{RWM}}$, `6 V` breakdown $V_{\text{BR}}$, `500 nA` max leakage). They protect against ESD, **not** gate-oxide overvoltage on `1.2 V` / `1.5 V` / `1.8 V` ASIC inputs—so external ratiometric clamping (e.g., `1 kΩ` + Schottky to `GND` / `V_REF,ASIC`) remains mandatory on the Wing.

8. **Built-In `/IREF` Current Source (`v3.3` Only)**
   - `J11` outputs a PWM-filtered `0–330 µA` (`~250 µA` SDK nominal) sourcing current from `GPIO12` → `U5` (`MCP6001`) + `Q1` (`DMG2305UX-7`) + `10 kΩ` sense resistor (`R25`). Compliance is roughly `2.2 V` at `100 µA` and `0.7 V` at `250 µA`. Useful for `v3.3` boards, though an on-Wing `LM334` + compensation diode is still needed for `v3.2` compatibility and higher compliance headroom.

9. **Digital Loading, Shuttle-ROM Boot Interference & RP2350B Errata**
   - **Boot Detection:** Do not actively drive `ui_in[0..7]` during RP2350B boot (or keep `SW1` OFF); otherwise the Tiny Tapeout SDK cannot read the breakout I2C/ROM properly and reports `"unknown"` shuttle.
   - **Output Loading:** `uo_out[0..7]` permanently drive `U4` 7-segment LEDs (`Vf ≈ 2.0 V`) through `510 Ω` resistors unless `JP2..JP9` on `B.Cu` are severed.
   - **RP2350B ADC & Erratum E9:** `ADC_AVDD` shares digital `+3V3` (expect digital switching noise floor; add external RC anti-aliasing + optional `×2` gain for `1.2 V` IHP signals). On RP2350 **A2** stepping silicon, disable digital input enable (`IE=0`) when reading ADCs and avoid `> 8.2 kΩ` passive pull-downs on digital inputs (fixed in A4 stepping).

---

## 4. Wing Physical Interconnection Strategies

| Strategy | Headers Used | Pros | Cons / Mitigations |
| :--- | :--- | :--- | :--- |
| **A. Oversized Under-Carrier + Wrap-Around IDC** *(Recommended for Lab/Teaching Wing)* | `J13` (ANALOG), `J12` (ADC/SPI1), `J7` (`VBUS` / MUX), optional `J14–16` / `J11` | Zero ETR mods; absorbs BNC/button torque directly into bench via `MT1`/`MT2` + corner feet; leaves `50 × 50 mm` DF12 breakout completely open for ASIC swapping; isolates analog front-end on outer perimeter apron away from RP2350B/SMPS. | Requires `≤ 4 cm` ribbon jumpers (`J13`, `J12`, `J7`) or optional flying lead to breakout `1×12` for `V_ASIC_SENSE`; needs non-conductive support pads at unbolted corners. |
| **B. Bottom-Edge Continuous 32-Pin Mezzanine** | `J10 + J14(row 2) + J9 + J15(row 2) + J6 + J16(row 2) + J4` | All 32 bottom pins lie on an exact `2.54 mm` grid (`X = 2.84..81.58 mm`, `Y_BL = 1.96 mm`); clean digital PMOD + `CLK`/`RST` access without cables. | Requires populating DNP headers `J10, J9, J6, J4`; exposes **no analog pins** (`J13`) and **no ADC pins** (`J12`). |
| **C. Top / Right Plug-In Wing** | `J13` + `J12` + `J7` (vertical headers) | Direct stack onto `J13` and `J12` if vertical headers are populated. | Cantilevered torque stresses `2.54 mm` pins; top `J13` shifts `+4 mm` BL between `v3.2` and `v3.3`; risks blocking USB-C (`J1`) or DF12 breakout pry access. |
