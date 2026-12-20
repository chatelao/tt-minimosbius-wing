# Hardware Specification: Multi-PDK Analog-Wing Under-Carrier & RP2350B Lab Platform (SKY130 & IHP CMOS5)

> **Canonical Print Source & Verified Pinouts:** This specification is synchronized with [hw_design.tex](hw_design.tex) and validated against the KiCad-extracted Tiny Tapeout ETR Demoboard reference in [devboard-desc/README.md](devboard-desc/README.md) ([electrical](devboard-desc/interfaces-electrical.md), [mechanical](devboard-desc/mechanical-dimensions.md), and [interfaces.json](devboard-desc/interfaces.json)).

## 1. Project Goal & Pedagogical Approach

The goal is a low-barrier, mechanically bulletproof, and fully featured teaching and learning environment for analog circuit design based on a **Tiny Tapeout ETR Demoboard** (revisions `v3.2` and `v3.3`, RP2350B QFN-80) hosting **mini-MOSbius** or other Tiny Tapeout analog/mixed-signal ASICs. The platform safely supports **IHP SG13CMOS5L / SG13G2** ($V_{\text{DD,LV}} = 1.2\,\text{V}$ or $1.5\,\text{V}$, optional HV $3.3\,\text{V}$), **SKY130 core-only analog** ($V_{\text{DD}} = 1.8\,\text{V}$), and **SKY130 dual-rail 3.3 V analog** ($V_{\text{DPWR}} = 1.8\,\text{V}$, $V_{\text{APWR}} = 3.3\,\text{V}$, as used by `ttsky25b-minimosbius` with `uses_3v3: true`) without hardware modifications, while maintaining **100% backward compatibility** with unmodified stock ETR Demoboards.

Students can explore analog ASIC circuits in three modes:

1. **Stand-Alone Mode (Directly on the Board):** Intuitive experimentation without a laptop using potentiometers, push buttons, perceptual/clipping LEDs, and audio I/O (headphones / audio-in from a smartphone or laptop).
2. **Compact Lab Mode (RP2350B + Laptop):** Precise characterization (IV curves, time-domain waveforms, Bode plots) by using the RP2350B Demoboard as a programmable signal generator (via an on-Wing SPI DAC on `J12`) and dual-channel oscilloscope via USB.
3. **Classic Lab Mode:** Seamless connection to conventional benchtop instruments (oscilloscopes, function generators, digital multimeters, bench power supplies) via mechanically durable, optionally populatable through-hole (THT) connectors.

---

## 2. System Requirements & Compatibility Guarantee

### 2.1 100% Backward Compatibility Mandate
* **Zero Stock ETR Modifications:** The Analog Wing works out of the box with unmodified, off-the-shelf Tiny Tapeout ETR Demoboards (`v3.2` and `v3.3`; no desoldering of top-facing headers required).
* **Preserved Pinouts & Connectors:** All existing ETR interfaces—the Hirose DF12 ASIC breakout connectors (`J5`: 60-pin + 50-pin), the top $2.54\,\text{mm}$ $2\times 16$ `ANALOG` header (`J13` on `v3.3` / `J14` on `v3.2`), the middle-right $2\times 5$ `ADC` header (`J12` on `v3.3` / `J16` on `v3.2`), the `v3.3` $1\times 2$ `Iref` header (`J11`), right-edge `MUX/PWR` (`J7`), digital PMOD headers (`J14–J16`), DIP switches (`SW1`), and 7-segment display (`U4`)—remain 100% intact, unobstructed, and functionally unchanged.
* **Additive-Only DevBoard Revisions:** Any optional enhancements proposed for future ETR DevBoard revisions (Section 5) are implemented strictly as parallel, non-breaking additions or DNP (Do Not Populate) footprints.

### 2.2 Functional & Electrical Requirements
* **Multi-PDK Ratiometric Operation:** Seamless support across $1.2\,\text{V}$ / $1.5\,\text{V}$ (IHP LV), $1.8\,\text{V}$ (SKY130 core), and $3.3\,\text{V}$ (SKY130 `VAPWR` used by `mini-MOSbius` and IHP HV) by deriving all signal, bias, DAC, and clamping thresholds from a selectable/buffered target reference $V_{\text{REF,ASIC}}$.
* **ASIC Overvoltage & Latch-Up Protection:** No analog input (`ua[x]`) may be driven below $-0.3\,\text{V}$ or above $V_{\text{REF,ASIC}} + 0.3\,\text{V}$ (and never above $3.6\,\text{V}$ absolute max), even when students connect high-level audio sources ($1\text{–}2\,\text{V}_{\text{rms}}$) or misconfigured benchtop function generators ($\pm 5\,\text{V}$).
* **USB Voltage & Fuse Budget Compliance:** Full PSRR even when laptop USB voltage sags to $4.75\,\text{V}$, while respecting the Demoboard's $350\,\text{mA}$ hold PTC fuse (`F1`, `0ZCK0035FF2G`), which leaves $\le 150\,\text{mA}$ continuous external Wing headroom on Demoboard `VBUS` / `+3V3`.
* **Low-Noise Mixed-Signal Partitioning:** Strict spatial separation between switching digital components (RP2350B, SMPS inductor `L1`, $12\,\text{MHz}$ crystal `Y1`, QSPI flash `U7`, USB-C `J1`, 7-segment `U4`, OLED charge pump) and sensitive analog front-end circuitry.

---

## 3. Mechanical Architecture: Oversized Under-Carrier ("Baseboard") PCB

To survive classroom BNC/SMA coax torque and pushbutton forces while keeping the $50 \times 50\,\text{mm}$ Hirose DF12 ASIC breakout completely accessible for swapping SKY130 and IHP CMOS5 chips, the Analog Wing is designed as an **oversized 4-layer under-carrier PCB** mounted directly beneath the ETR Demoboard:

* **Verified ETR Footprint & Bottom-Left Datum:** All alignment uses the **Bottom-Left $(0, 0)$ corner** as an invariant datum across both ETR `v3.2` ($85.0 \times 80.0\,\text{mm}$) and `v3.3` ($85.0 \times 85.0\,\text{mm}$; $R = 3.2\,\text{mm}$ corner radius, $1.561\,\text{mm}$ 4-layer FR4). Relative to Bottom-Left, `MT2`, `J12` (`ADC`), `J7`/`J8`, `J14–J16` PMODs, and the $50 \times 50\,\text{mm}$ breakout envelope ($X = 20.23\text{–}70.23\,\text{mm}$, $Y_{\text{BL}} = 23.20\text{–}73.20\,\text{mm}$, $5.0\,\text{mm}$ DF12 stack height) remain coordinate-identical; only `MT1` ($Y_{\text{BL}} = 76.0 \to 81.0\,\text{mm}$), `J1` USB-C, and `J13` `ANALOG` ($Y_{\text{BL}} = 75.0 \to 79.0\,\text{mm}$) shift upward in `v3.3`.
* **Exposed Perimeter Apron:** The under-carrier extends beyond the $85 \times 85\,\text{mm}$ ETR footprint (approx.\ $130 \times 120\,\text{mm}$ total) to form an accessible outer apron hosting all BNC/SMA jacks, $3.5\,\text{mm}$ audio jacks, potentiometers, pushbuttons, patch matrix, test loops, and status LEDs. Diagonal breakout pry corners at $(20.23, 73.20)$ and $(70.23, 23.20)\,\text{mm}$ BL remain unobstructed.
* **Two-Bolt Diagonal Mounting + Corner Supports:** Stock ETR Demoboards provide **two diagonal $3.2\,\text{mm}$ M3 mounting holes** plated to `GND`: `MT1` at $(4.0, 81.0)\,\text{mm}$ BL (`v3.3`) / $(4.0, 76.0)\,\text{mm}$ BL (`v3.2`) and `MT2` at $(77.0, 8.5)\,\text{mm}$ BL. The under-carrier uses a **slotted or dual-position M3 footprint at `MT1`** plus $8\text{–}12\,\text{mm}$ M3 standoffs at `MT1`/`MT2` (clearing `B.Cu` solder jumpers `JP2..JP9` and THT tails), paired with **two insulated nylon support posts or silicone bumpers** beneath the unbolted Bottom-Left and Top-Right corners. Tall rubber feet ($\ge 5\,\text{mm}$) or a snap-on 3D-printed ESD-safe bottom insulator tray transfer 100% of cable torque and button forces straight into the lab bench.
* **Non-Destructive Wrap-Around Interconnects:** Because stock ETR Demoboards use top-facing headers (often factory/kit-populated on `J13`/`J12`, or DNP on raw boards), matching shrouded headers are placed on the exposed apron of the under-carrier and connected via ultra-short ($\le 4\,\text{cm}$) **keyed wrap-around IDC ribbon cables** to `J13` (`ANALOG`), `J12` (`ADC`), and optionally `J7` (`VBUS`) / breakout $1\times 12$ (`V_ASIC_SENSE`). This avoids ETR desoldering and absorbs the $4\,\text{mm}$ `v3.2`/`v3.3` `J13` shift.
* **Analog Keep-Out Zone (EMI Shielding):** The PCB area directly beneath the ETR Demoboard's RP2350B `U6` $(43.32, 33.97)\,\text{mm}$ BL, SMPS inductor `L1` $(46.95, 44.40)\,\text{mm}$ BL, $12\,\text{MHz}$ crystal `Y1` $(43.10, 22.70)\,\text{mm}$ BL, QSPI flash `U7` $(45.20, 52.10)\,\text{mm}$ BL, USB-C `J1` $(76.21, 82.50)\,\text{mm}$ BL, and 7-segment display `U4` $(75.50, 23.50)\,\text{mm}$ BL is designated as a **strict analog keep-out zone** (solid grounded shield pour on Layer 1 or a central PCB cutout) to prevent magnetic $dI/dt$ and parallel-plate capacitive coupling ($C = \varepsilon_0 A / d$) into high-impedance `ua[x]` nodes. All active analog circuitry resides on the exposed outer apron.

### 3.1 Validated Stock ETR Interface Summary (`v3.3` Primary; `v3.2` Deltas)

| Interface | `v3.3` / `v3.2` Ref | BOM Status | Verified Signals & Wing Role |
| :--- | :--- | :--- | :--- |
| **`ANALOG` ($2\times 16$)** | `J13` / `J14` | DNP (kit-populated) | 22× analog nets (`/A../X`), 9× `GND`, 1× `+3V3`; `v3.3` adds `SP3022` ESD TVS (5 V/6 V); `v3.2` had $10\,\text{M}\Omega$ pull-downs. |
| **`ADC` ($2\times 5$)** | `J12` / `J16` | DNP (kit-populated) | `GPIO41..43` (`ADC1..3` / `SPI1_CSn,SCK,TX`), `GPIO45` (`J12.7=ADC5`), `GPIO44` (`J12.8=ADC4`), 4× `GND`, `+3V3`. |
| **`Iref` ($1\times 2$)** | `J11` / — | DNP (`v3.3` only) | `GPIO12` PWM current source ($0\text{–}330\,\mu\text{A}$ via `U5`/`Q1`, $\sim 2.2\,\text{V}$ compliance at $100\,\mu\text{A}$), `GND`. |
| **`MUX/PWR` ($1\times 16$)** | `J7` / `J8` | DNP | **Only `VBUS` (5 V) tap (`J7.16`, behind `F1`=350 mA)**, `+3V3`, `GND`, `ctrl_ena/inc/rst`, `res0..4`. |
| **Digital PMODs ($3\times 2\times 6$)** | `J14–J16` / `J11–J13` | **SMT Populated** | `ui_in[0..7]`, `uio[0..7]`, `uo_out[0..7]`; free for detached SPI OLED on `J15` + user trigger on spare `uio`. |
| **Breakout Local ($1\times 12$)** | SKY `J2` / IHP `J1` | DNP on breakout | **Only tap for ASIC core rails** (`VCCD`=1.8 V, `VDD_CORE`=1.2 V, `VDDA`=3.3 V, `VAA`). |

---

## 4. Electrical Architecture (Ratiometric Multi-PDK Concept)

The Analog Wing operates internally on a low-noise $+3.3\,\text{V}$ (or optional $+3.6\,\text{V}$) supply for all op-amps, while deriving **all signal, bias, DAC, clipping, and protection thresholds ratiometrically from** $V_{\text{REF,ASIC}}$.

### 4.1 Subsystem 1: Power Supply, Reference Buffer, Patch Matrix & Analog Front-End
* **Power Budget & Low-Noise LDO ($+3.3\,\text{V}$ / opt. $+3.6\,\text{V}$):** Low-noise LDO (e.g., RT9013-33 or TPS7A20) generating $+3.3\,\text{V}$ from $5\,\text{V}$ `VBUS` with $\ge 1.45\,\text{V}$ dropout headroom at $4.75\,\text{V}$ USB sag (an optional $+3.6\,\text{V}$ LDO variant yields $\ge 1.15\,\text{V}$ dropout margin while giving op-amps $0.3\,\text{V}$ linear headroom above $3.3\,\text{V}$ `mini-MOSbius` rails). Because ETR `VBUS` at `J7.16` sits behind PTC fuse `F1` ($350\,\text{mA}$ hold) and the Demoboard + breakout draw $180\text{–}200\,\text{mA}$, Wing power from `J7.16` is budgeted to $\le 150\,\text{mA}$ continuous; an isolated Wing USB-C/bench $5\,\text{V}$ input jumper is provided for stand-alone or higher-load lab operation without backfeeding ETR `VBUS`.
* **Buffered Target Reference $V_{\text{REF,ASIC}}$ & Mid-Rail $V_{\text{MID}}$:** Because no Demoboard header carries ASIC core voltage ($1.8\,\text{V}$ / $1.2\,\text{V}$), the target reference is selected via a rotary/slide switch (`1.2V / 1.5V / 1.8V / 3.3V`) or optional `Auto-Sense` flying lead to the breakout's $1\times 12$ header (`SKY130 J2.6/J2.12` or `IHP J1.9/J1.6`), then low-impedance buffered as $V_{\text{REF,ASIC}}$. Note that `ttsky25b-minimosbius` uses `VAPWR = 3.3 V` (`uses_3v3: true`, 5 V I/O FETs) whereas IHP CMOS5 LV uses $1.2\,\text{V}$ / $1.5\,\text{V}$. A precision $1:1$ divider + buffer generates the ratiometric virtual ground $V_{\text{MID}} = \frac{1}{2} V_{\text{REF,ASIC}}$ ($0.60\,\text{V}$ / $0.75\,\text{V}$ for IHP LV; $0.90\,\text{V}$ for SKY130 $1.8\,\text{V}$; $1.65\,\text{V}$ for SKY130 `VAPWR` $3.3\,\text{V}$).
* **Shuttle- & PDK-Agnostic `J13` Patch Matrix:** `J13` exposes 22 letters (`/A../X`, skipping `I, O`), with three vertically swapped pairs (`E/F`, `L/M`, `S/T`) and breakout-grounded unused pins (`A, B, E, H, L, M, N, P` on SKY130). Moreover, `mini-MOSbius` moves across shuttles (`ttsky25a/26a`: `K, C, J, D, G, F`; `ttsky25b`: `Q, W, X, R, T, U`). A dedicated **6-channel jumper/crosspoint patch matrix** between the `J13` IDC header and Wing channels (`bus1..5`, `ibias`) prevents shorting grounded breakout lines and supports every shuttle and PDK.
* **Analog Buffers:** Quad CMOS rail-to-rail op-amp with moderate bandwidth and low quiescent current (e.g., MCP664 or OPA4376 instead of the oscillation-prone $250\,\text{MHz}$ OPA4354) buffering `bus1, bus2, bus4` (`ua[0,1,3]` or selectable channels) to $50\,\Omega$ outputs and internal loads, plus buffering the DC sweep potentiometer.
* **Bias Current Source:** On-Wing LM334 ($13\text{–}250\,\mu\text{A}$) with K/F slide switch and a **1N4148 temperature-compensation diode** ($+0.33\,\%/\text{K}$ mitigation). While ETR `v3.3` includes a PWM current source on `J11` (`GPIO12`, $\sim 2.2\,\text{V}$ compliance at $100\,\mu\text{A}$ falling to $\sim 0.7\,\text{V}$ at $250\,\mu\text{A}$), the on-Wing LM334 guarantees `v3.2` compatibility, stand-alone use, and $> 2.0\,\text{V}$ compliance into `mini-MOSbius`'s diode-connected bias mirror ($V_{\text{GS}} \approx 1.0\text{–}1.2\,\text{V}$).

### 4.2 Subsystem 2: Adaptive ASIC Input Protection (Clamping)
* **Protection on Every External `ua[x]` Path:** Demoboard `v3.3`'s `SP3022-01ETG-MS` diodes ($0.25\,\text{pF}$, $V_{\text{RWM}} = 5\,\text{V}$, $V_{\text{BR}} = 6\,\text{V}$) provide ESD protection only, not low-voltage oxide protection. Every external `ua[x]` path includes a series current-limiting resistor ($R_{\text{prot}} \approx 1\,\text{k}\Omega$, min. $0.25\,\text{W}$) paired with fast Schottky clamping diodes (BAT54S) to `GND` and buffered $V_{\text{REF,ASIC}}$. Protection automatically scales to $1.2\,\text{V}$, $1.5\,\text{V}$, $1.8\,\text{V}$, or $3.3\,\text{V}$, respecting SKY130 `tt_asw_3v3` on-chip limits ($R < 500\,\Omega$, $C < 5\,\text{pF}$, $I_{\max} = 4\,\text{mA}$).

### 4.3 Subsystem 3: Tactile Controls & Full Audio-In / Audio-Out
* **Potentiometers:** Two thumbwheel pots for DC sweep ($0 \dots V_{\text{REF,ASIC}}$) and LM334 bias current.
* **Push Buttons:**
  * **Step Button:** Injects a debounced, ratiometric voltage step ($20\,\% \to 80\,\%$ of $V_{\text{REF,ASIC}}$) for instant step-response testing without a laptop.
  * **User/Trigger Button:** Routed via jumper to a spare `uio` pin (all 8 `uio[0..7]` are unused by `mini-MOSbius`).
* **Audio-In Stage ($3.5\,\text{mm}$ TRS Jack):**
  * **Stereo-to-Mono Summing:** Passive summing via two $10\,\text{k}\Omega$ resistors (prevents shorting smartphone/laptop L/R outputs).
  * **Input Attenuator:** $10\,\text{k}\Omega$ logarithmic level pot to scale $1\text{–}2\,\text{V}_{\text{rms}}$ line/headphone outputs down safely for $1.2\,\text{V}$ IHP chips.
  * **AC Coupling & Ratiometric Bias-Tee:** $C_{\text{in}} = 2.2\,\mu\text{F}$ + $100\,\text{k}\Omega$ to $V_{\text{MID}} = \frac{1}{2} V_{\text{REF,ASIC}}$ ($f_c \approx 0.72\,\text{Hz}$, flat across $20\,\text{Hz}\text{–}20\,\text{kHz}$), routed through Subsystem 2 clamping and a slide switch (`Audio-In / 50R / DAC`) to the selected `ua[x]` channel.
* **Headphone-Out ($3.5\,\text{mm}$ TRS Jack):** Post-buffer $20\,\text{Hz}$ DC blocker ($C_{\text{out}} \ge 100\,\mu\text{F}$) + $68\,\Omega$ ear/op-amp protection resistor (safe for $16\,\Omega$ earbuds + 2-student Y-splitter; Tip and Ring driven in parallel).
* **Digital Boot & Loading Rules:** External digital drivers must remain High-Z on `ui_in[0..7]` during RP2350B boot so shuttle ROM auto-detection succeeds (`SW1` OFF); note that `uo_out[0..7]` drive 7-segment display `U4` via $510\,\Omega$ unless `B.Cu` jumpers `JP2..JP9` are cut. On `mini-MOSbius`, the shift register uses `ui_in[0]=dat_in`, `ui_in[1]=enable`, `clk`, `uo_out[0]=dat_out`, and active-low reset on `ui_in[2]` (Kang 196-bit chips) or Tiny Tapeout's `rst_n` pin (TNT 192-bit chips, including `ttihp27a` CMOS5L).

### 4.4 Subsystem 4: Analog Status & Clipping LEDs
* **Precision Level Indicator:** Dedicated dual op-amp (MCP6002) configured as an active precision rectifier + RC decay driving a neutral-white ($4000\,\text{K}\text{–}5000\,\text{K}$) LED—eliminating the $0.6\,\text{V}$ passive diode dead zone (critical for $1.2\,\text{V}$ IHP signals).
* **Ratiometric Clipping Indicator:** Dedicated window comparator (TLV3202 or LM393) monitoring $< 10\,\%\,V_{\text{REF,ASIC}}$ and $> 90\,\%\,V_{\text{REF,ASIC}}$, driving a red LED ($\le 1\,\text{mA}$) with zero PWM noise.

### 4.5 Subsystem 5: On-Wing RP2350B Signal Generator (12-Bit SPI DAC via `J12`)
Because neither the ETR Demoboard nor the RP2350B includes a built-in hardware DAC, an external 12-bit dual SPI DAC (**MCP4922**) is placed **directly on the Analog Wing** and driven over **RP2350B `SPI1` via `J12` Pins 3–5**:
* **Zero-Collision `J12` SPI Assignment:** `J12.3` (`GPIO41` = `SPI1_CSn`), `J12.4` (`GPIO42` = `SPI1_SCK`), and `J12.5` (`GPIO43` = `SPI1_TX`), with `MCP4922` `LDAC` tied to `GND` (write-only SPI, leaving `ui_in`/`uio`/`uo_out` 100% untouched). When SPI clocks are gated/idle during quiet DC or noise measurements, the DAC is **100% silent**.
* **Automatic Ratiometric Scaling:** The MCP4922 `VREF` pin ties directly to buffered $V_{\text{REF,ASIC}}$ (Gain $= 1\times$). It always uses full 12-bit resolution across $0 \dots V_{\text{REF,ASIC}}$ ($1.2\text{–}3.3\,\text{V}$) and cannot overdrive the ASIC in software.

### 4.6 Subsystem 6: Corrected Analog-to-RP2350B ADC Bridge (via `J12.7–8`)
On the RP2350B QFN-80, `uio[1,2]` (`GPIO26, 27`) are digital-only pins without ADC capability; true 12-bit SAR ADC inputs reside on `GPIO40..47`, five of which (`GPIO41..45`) are exposed on `J12`. Pairing `J12.8` (`GPIO44` / `ADC4`) and `J12.7` (`GPIO45` / `ADC5`—note the swapped Pin 7/8 numbering on `J12`) with `SPI1` on `J12.3–5` delivers both DAC stimulus and dual-channel acquisition through a single 10-pin IDC header:
* **True Anti-Aliasing Filter:** $R = 1\,\text{k}\Omega$, $C = 3.3\,\text{nF} \implies f_c \approx 48.2\,\text{kHz}$ (well below $f_{\text{Nyquist}} = 125\,\text{kHz}$ at $250\,\text{kSPS}$/ch, replacing the ineffective $1.59\,\text{MHz}$ filter). The $1\,\text{k}\Omega$ resistor also bounds fault current and protects against unintended pin contention.
* **RP2350B ADC Constraints & Erratum E9:** Unlike Bank 0 digital GPIOs, `GPIO40..47` are **not 5 V tolerant** ($-0.3\,\text{V}$ to $+3.6\,\text{V}$ max, clamping diode to `+3V3`; never drive when the Demoboard is unpowered), and `ADC_AVDD` shares digital `+3V3`. On RP2350 **A2** silicon, firmware must disable the pad input buffer (`IE = 0`) during ADC sampling to avoid Erratum E9 leakage (fixed in A4 stepping).
* **Tight Ground Return & Dynamic Range Boost:** Routed via interleaved `GND–SIG–GND` pins (`J12.1,2,6,9`) in the short wrap-around IDC cable, with a switchable $\times 1$ / $\times 2$ gain stage ahead of the $3.3\,\text{V}$ RP2350B ADC to maximize ENOB for $1.2\,\text{V}$ IHP CMOS5 signals (keeping $\times 1$ for $3.3\,\text{V}$ `mini-MOSbius` signals).

### 4.7 Subsystem 7: Display & Laptop Integration
* **Primary UI (Laptop):** USB-CDC / WebUSB browser interface (oscilloscope, FFT, function generator, Bode plot, CSV export) with selectable PDK profile (`IHP CMOS5 1.2V/1.5V` / `SKY130 1.8V` / `SKY130 VAPWR 3.3V`).
* **Detached OLED (ETR PMOD):** Optional $0.96'' / 1.3''$ SPI OLED (SSD1306/SH1106) plugged directly into ETR `BIDIR` PMOD `J15` (freed because `J12` handles DAC + ADC) as a compact status/trigger/frequency monitor, keeping its $\sim 100\,\text{kHz}$ charge pump off the Analog Wing.

### 4.8 Subsystem 8: Robust Benchtop Lab Instrument Interfaces (Optional DNP THT)
Mechanically durable THT footprints placed along the outer apron (can be left unpopulated/DNP from the factory and hand-soldered later):
* **Coaxial Connectors (THT BNC/SMA Combo):** Buffered `CH1_OUT` / `CH2_OUT` ($50\,\Omega$ series) and `EXT_GEN_IN` (jumper-selectable $50\,\Omega$ termination + Subsystem 2 clamping).
* **Oscilloscope Probe & GND Test Loops:** THT Keystone 5000/5010 loops on `ua[0..4]`, `VREF_ASIC`, `V_MID`, `BIAS_OUT`, and `DAC_OUT`, each paired immediately adjacent to a dedicated `GND` loop for short 10:1 probe ground springs.
* **Multimeter Connections (DNP):** Edge THT pads for $2\,\text{mm}$ banana jacks or $5.08\,\text{mm}$ screw terminals (`GND`, `VREF_ASIC`, and an inline `I_BIAS_MEAS` current-shunt jumper).

---

## 5. Optional Sub-$0.25 ETR DevBoard Enhancements (100% Backward-Compatible)

While ETR `v3.3` already added `J12` (`ADC1..5`), `J11` (`Iref`), and ESD TVS diodes on `J13`, adding the following **near-zero-cost passive and copper-only features** to future ETR Demoboard and breakout revisions eliminates the remaining manual wiring steps without breaking any existing connectors or workflows:

| Optional ETR Feature | Est. BOM | Backward-Compatibility Strategy | Benefit for the Analog Wing |
| :--- | :--- | :--- | :--- |
| **1. `V_ASIC_SENSE` via Unused `DF12` Pins** | $\sim \$0.01$ ($100\,\Omega$ res.) | Route breakout `VCCD`/`VDDA`/`VDD_CORE` through unused `J5` pins (`L25, L29, R14`) to an auxiliary pad; `J13` unchanged. | Makes $V_{\text{REF,ASIC}}$ ($1.2/1.5/1.8/3.3\,\text{V}$) **100% automatic**—eliminates flying lead to breakout $1\times 12$. |
| **2. Expose Spare RP2350B Pins (`GPIO13, ADC6, ADC7`)** | $\$0.00\text{–}\$0.05$ (DNP) | Bring out the 3 unconnected `v3.3` RP2350B pads (`QFN-80` pins 12, 57, 58) alongside `J12`. | Adds `LDAC`/trigger GPIO + 2 more ADC channels while keeping `uio`/`J15` untouched. |
| **3. Parallel Unified Single-Edge Header** | $\$0.00\text{–}\$0.15$ (DNP) | Placed in parallel with `J13` (`ANALOG`) and `J12` (`ADC`) on one edge. | Bundles `ua[x]`, interleaved `AGND`, `5V`, `V_ASIC_SENSE`, and `J12` `SPI1/ADC` on one keyed connector. |
| **4. Higher-Headroom Wing `5V` Tap + Kelvin `AGND`** | $\sim \$0.03$ (0603 bead / $\ge 500\,\text{mA}$ `F1`) | Dedicated post-fuse/bead `5V_WING` tap (or $750\,\text{mA}$ `F1`) + Kelvin `AGND`; main ETR tree unchanged. | Removes the $150\,\text{mA}$ `F1` headroom bottleneck and improves analog return isolation. |
| **5. Breakout `VAPWR`/`VCCD` Shunt Jumpers** | $\sim \$0.02$ (2-pin + shunt) | Replace breakout $0\,\Omega$ supply jumpers (`R14/R15` SKY, `R4/R9` IHP) with closed 2-pin shunts. | Lets students insert an ammeter inline to measure microamp ASIC core/analog currents. |
| **6. 4-Corner Integer-Grid M3 Holes + DXF** | $\$0.00$ (drill/copper) | Upgrade from 2 diagonal holes (`MT1, MT2`) to 4-corner M3 holes on a $5\,\text{mm}$ grid + published DXF. | Eliminates corner flex under BNC/button forces and enables drop-in `v3.x` carriers. |

---

## 6. Consolidated Summary of Improvements

| Area | Original Proposal | Final Validated Multi-PDK Design | Mitigated Risk / Key Gain |
| :--- | :--- | :--- | :--- |
| **Mechanical Mounting** | Unspecified / cantilevered edge wing | **Oversized under-carrier + slotted `MT1`/`MT2` M3 standoffs + corner supports + IDC** | Fits both `v3.2` ($80\,\text{mm}$) and `v3.3` ($85\,\text{mm}$); absorbs BNC torque; keeps DF12 swappable. |
| **Technology Support** | Fixed at $1.8\,\text{V}$ (SKY130) | **Ratiometric via $V_{\text{REF,ASIC}}$ ($1.2/1.5/1.8/3.3\,\text{V}$) + `J13` patch matrix** | Safe across IHP LV, SKY130 core, & $3.3\,\text{V}$ `mini-MOSbius`; handles shuttle/PDK pin shifts. |
| **Analog LDO & Power** | $+4.5\,\text{V}$ from $5\,\text{V}$ USB | **$+3.3\,\text{V}$ (opt. $+3.6\,\text{V}$) LDO + $\le 150\,\text{mA}$ `F1` budget / opt. ext. 5 V** | Prevents PSRR collapse during $4.75\,\text{V}$ USB sag and avoids tripping ETR $350\,\text{mA}$ PTC `F1`. |
| **ASIC Protection** | Unspecified | **$1\,\text{k}\Omega$ + BAT54S clamping to $V_{\text{REF,ASIC}}$ (beyond `v3.3` 5 V TVS)** | Prevents gate-oxide stress, ESD damage, and latch-up from Audio-In or lab gens. |
| **Audio-In** | Simple $0.9\,\text{V}$ bias-tee | **Stereo-to-mono summing + level pot + AC coupling to $V_{\text{MID}}$** | Prevents shorting stereo sources and clipping $1.2\,\text{V}$ IHP chips. |
| **Signal Generator** | Missing (RP2350B has no DAC) | **On-Wing 12-bit MCP4922 on `J12` `SPI1` (`GPIO41–43`), tied to $V_{\text{REF,ASIC}}$** | Full 12-bit resolution, zero `uio` collisions, silent when idle, impossible to overdrive. |
| **ADC Filter** | $1\,\text{k}\Omega / 100\,\text{pF}$ ($1.59\,\text{MHz}$) on `uio[1,2]` | **$1\,\text{k}\Omega / 3.3\,\text{nF}$ ($\approx 48.2\,\text{kHz}$) + opt. $\times 2$ gain on `J12.7–8` (`ADC5/4`)** | Corrects RP2350B QFN-80 ADC pins, true Nyquist anti-aliasing, and higher IHP ENOB. |
| **Controls & LEDs** | Pots only; passive diode LEDs | **+ Step/Trigger buttons; precision rectifier + ratiometric comparator** | Instant step-response testing; eliminates $0.6\,\text{V}$ LED dead zone. |
| **Benchtop Lab I/O** | SMAs only | **DNP THT BNC/SMA, Keystone probe + GND loops, $2\,\text{mm}$ jacks** | Mechanically robust operation with standard lab scopes and multimeters. |
| **ETR Compatibility** | Assumed custom wiring | **100% stock ETR `v3.2`/`v3.3` compatible + optional sub-$0.25 taps** | Works immediately on existing boards while simplifying future revisions. |
