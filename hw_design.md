# Hardware Specification: Multi-PDK Analog-Wing Under-Carrier & RP2350 Lab Platform (SKY130 & IHP CMOS5)

## 1. Project Goal & Pedagogical Approach

The goal is a low-barrier, mechanically bulletproof, and fully featured teaching and learning environment for analog circuit design based on a **Tiny Tapeout ETR DevBoard with mini-MOSbius**. The platform must safely support both **SKY130** ($V_{\text{DD}} = 1.8\,\text{V}$) and **IHP SG13CMOS5L (CMOS5)** ($V_{\text{DD,LV}} = 1.2\,\text{V}$ or $1.5\,\text{V}$, optional HV $3.3\,\text{V}$) without hardware modifications, while maintaining **100% backward compatibility** with stock ETR DevBoards and existing headers.

Students can explore analog ASIC circuits in three modes:

1. **Stand-Alone Mode (Directly on the Board):** Intuitive experimentation without a laptop using potentiometers, push buttons, perceptual/clipping LEDs, and audio I/O (headphones / audio-in from a smartphone or laptop).
2. **Compact Lab Mode (RP2350 + Laptop):** Precise characterization (IV curves, time-domain waveforms, Bode plots) by using the RP2350 DevBoard as a programmable signal generator (via an on-Wing SPI DAC) and dual-channel oscilloscope via USB.
3. **Classic Lab Mode:** Seamless connection to conventional benchtop instruments (oscilloscopes, function generators, digital multimeters, bench power supplies) via mechanically durable, optionally populatable through-hole (THT) connectors.

---

## 2. System Requirements & Compatibility Guarantee

### 2.1 100% Backward Compatibility Mandate
* **Zero Stock ETR Modifications:** The Analog Wing must work out of the box with unmodified, off-the-shelf Tiny Tapeout ETR DevBoards (no desoldering of top-facing headers required).
* **Preserved Pinouts & Connectors:** All existing ETR interfaces—the Hirose DF12 ASIC breakout connectors, the top $2.54\,\text{mm}$ `ANALOG` header, the bottom-right $5\times 2$ `ADC` header, digital PMOD headers, DIP switches, and 7-segment display—remain 100% intact, unobstructed, and functionally unchanged.
* **Additive-Only DevBoard Revisions:** Any optional enhancements proposed for future ETR DevBoard revisions (Section 5) must be implemented strictly as parallel, non-breaking additions or DNP (Do Not Populate) footprints.

### 2.2 Functional & Electrical Requirements
* **Multi-PDK Ratiometric Operation:** Seamless support for SKY130 ($1.8\,\text{V}$) and IHP CMOS5 ($1.2\,\text{V}$ / $1.5\,\text{V}$) by deriving all signal, bias, DAC, and clamping thresholds from a buffered target reference $V_{\text{REF,ASIC}}$.
* **ASIC Overvoltage & Latch-Up Protection:** No analog input (`ua[x]`) may be driven below $-0.3\,\text{V}$ or above $V_{\text{DD,ASIC}} + 0.3\,\text{V}$, even when students connect high-level audio sources ($1\text{–}2\,\text{V}_{\text{rms}}$) or misconfigured benchtop function generators ($\pm 5\,\text{V}$).
* **USB Voltage Tolerance:** Full functionality and high power supply rejection ratio (PSRR) even when laptop USB voltage sags to $4.75\,\text{V}$.
* **Low-Noise Mixed-Signal Partitioning:** Strict spatial separation between switching digital components (RP2350, USB-C, OLED charge pump) and sensitive analog front-end circuitry.

---

## 3. Mechanical Architecture: Oversized Under-Carrier ("Baseboard") PCB

To survive classroom BNC/SMA coax torque and pushbutton forces while keeping the Hirose DF12 ASIC breakout completely accessible for swapping SKY130 and IHP CMOS5 chips, the Analog Wing is designed as an **oversized 4-layer under-carrier PCB** mounted directly beneath the ETR DevBoard:

* **Exposed Perimeter Apron:** The under-carrier extends beyond the ETR DevBoard's footprint (approx. $130 \times 120\,\text{mm}$ total) to form an accessible outer apron hosting all BNC/SMA jacks, 3.5 mm audio jacks, potentiometers, pushbuttons, test loops, and status LEDs.
* **Direct Load Path & Strain Relief:** The ETR DevBoard bolts onto the under-carrier via four **M3 standoffs ($8\text{–}12\,\text{mm}$ height)** for bottom-side clearance. The under-carrier rests directly on **tall rubber feet ($\ge 5\,\text{mm}$)** or a snap-on 3D-printed ESD-safe bottom insulator tray, transferring 100% of cable torque and button forces straight into the lab bench instead of $2.54\,\text{mm}$ solder joints.
* **Non-Destructive Wrap-Around Interconnects:** Because stock ETR DevBoards use top-facing headers, matching shrouded headers are placed on the exposed apron of the under-carrier and connected via two ultra-short ($\le 4\,\text{cm}$) **keyed wrap-around IDC ribbon cables** (interleaved `GND–SIG–GND` where possible). This avoids ETR desoldering and eliminates kinematic tolerance stack-up.
* **Analog Keep-Out Zone (EMI Shielding):** The PCB area directly beneath the ETR DevBoard's RP2350B, USB-C, and 7-segment display is designated as a **strict analog keep-out zone** (solid grounded shield pour on Layer 1 or a central PCB cutout) to prevent parallel-plate capacitive coupling ($C = \varepsilon_0 A / d$) into high-impedance `ua[x]` nodes. All active analog circuitry resides on the exposed outer apron.

---

## 4. Electrical Architecture (Ratiometric Multi-PDK Concept)

The Analog Wing operates internally on a low-noise $+3.3\,\text{V}$ supply for all op-amps, while deriving **all signal, bias, DAC, clipping, and protection thresholds ratiometrically from** $V_{\text{REF,ASIC}}$.

### 4.1 Subsystem 1: Power Supply, Reference Buffer & Analog Front-End
* **Linear Regulator ($+3.3\,\text{V}$ instead of $+4.5\,\text{V}$):** Low-noise LDO (e.g., RT9013-33 or TPS7A20) generating $+3.3\,\text{V}$ from $5\,\text{V}$ USB. Provides $\ge 1.45\,\text{V}$ dropout headroom even at $4.75\,\text{V}$ USB sag, maintaining full PSRR.
* **Buffered Target Reference $V_{\text{REF,ASIC}}$ & Mid-Rail $V_{\text{MID}}$:** The target ASIC core voltage (selectable via jumper/slide switch: `Auto-Sense from ETR` or local `1.2V / 1.5V / 1.8V`) is low-impedance buffered as $V_{\text{REF,ASIC}}$. A precision $1:1$ divider + buffer generates the ratiometric virtual ground $V_{\text{MID}} = \frac{1}{2} V_{\text{REF,ASIC}}$ ($0.9\,\text{V}$ for SKY130; $0.6\,\text{V}$ / $0.75\,\text{V}$ for IHP CMOS5).
* **Analog Buffers:** Quad CMOS rail-to-rail op-amp with moderate bandwidth and low quiescent current (e.g., MCP664 or OPA4376 instead of the oscillation-prone $250\,\text{MHz}$ OPA4354) buffering `ua[1, 2, 4]` to $50\,\Omega$ outputs and internal loads, plus buffering the DC sweep potentiometer.
* **Bias Current Source:** LM334 ($13\text{–}250\,\mu\text{A}$) with K/F slide switch and a **1N4148 temperature-compensation diode** to mitigate its $+0.33\,\%/\text{K}$ drift.

### 4.2 Subsystem 2: Adaptive ASIC Input Protection (SKY130 & IHP CMOS5 Clamping)
* **Protection on Every External `ua[x]` Path:** Series current-limiting resistor ($R_{\text{prot}} \approx 1\,\text{k}\Omega$, min. $0.25\,\text{W}$) paired with fast Schottky clamping diodes (BAT54S) to `GND` and buffered $V_{\text{REF,ASIC}}$. Automatically scales protection to $1.2\,\text{V}$, $1.5\,\text{V}$, or $1.8\,\text{V}$.

### 4.3 Subsystem 3: Tactile Controls & Full Audio-In / Audio-Out
* **Potentiometers:** Two thumbwheel pots for DC sweep ($0 \dots V_{\text{REF,ASIC}}$) and LM334 bias current.
* **Push Buttons:**
  * **Step Button:** Injects a debounced, ratiometric voltage step ($20\,\% \to 80\,\%$ of $V_{\text{REF,ASIC}}$) for instant step-response testing without a laptop.
  * **User/Trigger Button:** Routed to a free RP2350 GPIO for single-shot triggering or mode switching.
* **Audio-In Stage ($3.5\,\text{mm}$ TRS Jack):**
  * **Stereo-to-Mono Summing:** Passive summing via two $10\,\text{k}\Omega$ resistors (prevents shorting smartphone/laptop L/R outputs).
  * **Input Attenuator:** $10\,\text{k}\Omega$ logarithmic level pot to scale $1\text{–}2\,\text{V}_{\text{rms}}$ line/headphone outputs down to $50\,\text{mV}_{\text{pp}}\text{–}1.0\,\text{V}_{\text{pp}}$ without clipping $1.2\,\text{V}$ IHP chips.
  * **AC Coupling & Ratiometric Bias-Tee:** $C_{\text{in}} = 2.2\,\mu\text{F}$ + $100\,\text{k}\Omega$ to $V_{\text{MID}} = \frac{1}{2} V_{\text{REF,ASIC}}$ ($f_c \approx 0.72\,\text{Hz}$, flat across $20\,\text{Hz}\text{–}20\,\text{kHz}$), routed through Subsystem 2 clamping and a slide switch (`Audio-In / 50R / DAC`) to `ua[3]`.
* **Headphone-Out ($3.5\,\text{mm}$ TRS Jack):** Post-buffer $20\,\text{Hz}$ DC blocker ($C_{\text{out}} \ge 100\,\mu\text{F}$) + $68\,\Omega$ ear/op-amp protection resistor (safe for $16\,\Omega$ earbuds + 2-student Y-splitter).

### 4.4 Subsystem 4: Analog Status & Clipping LEDs
* **Precision Level Indicator:** Dedicated dual op-amp (MCP6002) configured as an active precision rectifier + RC decay driving a neutral-white ($4000\,\text{K}\text{–}5000\,\text{K}$) LED—eliminates the $0.6\,\text{V}$ passive diode dead zone (critical for $1.2\,\text{V}$ IHP signals).
* **Ratiometric Clipping Indicator:** Dedicated window comparator (TLV3202 or LM393) monitoring $< 10\,\%\,V_{\text{REF,ASIC}}$ and $> 90\,\%\,V_{\text{REF,ASIC}}$, driving a red LED ($\le 1\,\text{mA}$) with zero PWM noise.

### 4.5 Subsystem 5: On-Wing RP2350 Signal Generator (12-Bit SPI DAC)
Because neither the ETR DevBoard nor the RP2350B includes a built-in hardware DAC, the signal generator is placed **directly on the Analog Wing**:
* **Hardware:** External 12-bit dual SPI DAC (**MCP4922**) driven by the RP2350 SPI bus. When SPI clocks are gated/idle during quiet DC or noise measurements, the DAC is **100% silent**.
* **Automatic Ratiometric Scaling:** The MCP4922 `VREF` pin ties directly to buffered $V_{\text{REF,ASIC}}$ (Gain $= 1\times$). It always uses the full 12-bit resolution across $0 \dots V_{\text{REF,ASIC}}$ and cannot overdrive the ASIC in software.

### 4.6 Subsystem 6: Corrected Analog-to-RP2350 ADC Bridge
* **True Anti-Aliasing Filter:** $R = 1\,\text{k}\Omega$, $C = 3.3\,\text{nF} \implies f_c \approx 48.2\,\text{kHz}$ (well below $f_{\text{Nyquist}} = 125\,\text{kHz}$ at $250\,\text{kSPS}$/ch, replacing the ineffective $1.59\,\text{MHz}$ filter). The $1\,\text{k}\Omega$ resistor also protects against pin contention if another TT project drives `uio[1,2]`.
* **Tight Ground Return:** Routed via interleaved `GND–SIG–GND` pins in the short wrap-around IDC cable.
* **Dynamic Range Boost:** Switchable $\times 1$ / $\times 2$ gain stage ahead of the $3.3\,\text{V}$ RP2350 ADC to maximize effective resolution (ENOB) for $1.2\,\text{V}$ IHP CMOS5 signals.

### 4.7 Subsystem 7: Display & Laptop Integration
* **Primary UI (Laptop):** USB-CDC / WebUSB browser interface (oscilloscope, FFT, function generator, Bode plot, CSV export) with selectable PDK profile (`SKY130 1.8V` / `IHP CMOS5 1.2V/1.5V`).
* **Detached OLED (ETR PMOD):** Optional $0.96'' / 1.3''$ SPI OLED (SSD1306/SH1106) plugged directly into the ETR DevBoard's digital PMOD header as a compact status/trigger/frequency monitor, keeping its $\sim 100\,\text{kHz}$ charge pump off the Analog Wing.

### 4.8 Subsystem 8: Robust Benchtop Lab Instrument Interfaces (Optional DNP THT)
Mechanically durable THT footprints placed along the outer apron (can be left unpopulated/DNP from the factory and hand-soldered later):
* **Coaxial Connectors (THT BNC/SMA Combo):** Buffered `CH1_OUT` / `CH2_OUT` ($50\,\Omega$ series) and `EXT_GEN_IN` (jumper-selectable $50\,\Omega$ termination + Subsystem 2 clamping).
* **Oscilloscope Probe & GND Test Loops:** THT Keystone 5000/5010 loops on `ua[0..4]`, `VREF_ASIC`, `V_MID`, `BIAS_OUT`, and `DAC_OUT`, each paired immediately adjacent to a dedicated `GND` loop for short 10:1 probe ground springs.
* **Multimeter Connections (DNP):** Edge THT pads for $2\,\text{mm}$ banana jacks or $5.08\,\text{mm}$ screw terminals (`GND`, `VREF_ASIC`, and an inline `I_BIAS_MEAS` current-shunt jumper).

---

## 5. Optional Sub-$0.25 ETR DevBoard Enhancements (100% Backward-Compatible)

If a future revision of the Tiny Tapeout ETR DevBoard is planned, adding the following **near-zero-cost passive and copper-only features** drastically simplifies building and wiring the Analog Wing **without breaking any existing connectors, pinouts, or digital workflows**:

| Optional ETR DevBoard Feature | Est. BOM | Backward-Compatibility Strategy | Benefit for the Analog Wing |
| :--- | :--- | :--- | :--- |
| **1. `V_ASIC_SENSE` Tap** | $\sim \$0.01$ ($100\,\Omega$ res.) | Added as an auxiliary pad/pin; existing `ANALOG` pinout unchanged. | Makes $V_{\text{REF,ASIC}}$ ($1.2\,\text{V}$ / $1.5\,\text{V}$ / $1.8\,\text{V}$) **100% automatic**—zero manual voltage switches. |
| **2. Unshared RP2350B Aux-SPI + ADC Header** | $\$0.00\text{–}\$0.05$ (DNP) | Uses spare RP2350B GPIOs (out of 48) on a separate header; `uio` bus untouched. | Drives the Wing's MCP4922 DAC & ADC feedback with **zero pin collisions** against any TT project. |
| **3. Parallel Unified Single-Edge Header Footprint** | $\$0.00\text{–}\$0.15$ (DNP) | Placed in parallel with existing top `ANALOG` and bottom-right `ADC` headers. | Bundles `ua[0..7]`, interleaved `AGND`, `5V`, `V_ASIC_SENSE`, and `AUX_SPI/ADC` on one keyed edge (cuts loop area $>80\%$). |
| **4. Ferrite-Filtered `5V_USB` + Kelvin `AGND` Tap** | $\sim \$0.03$ (0603 bead $\ge 500\,\text{mA}$) | Dedicated tap feeding the Wing's $3.3\,\text{V}$ LDO; main ETR power tree unchanged. | Clean $5\,\text{V}$ power and single-point analog ground without bodge wires to USB-C. |
| **5. `VAPWR` Current-Sense Shunt Jumper** | $\sim \$0.02$ (2-pin + shunt) | Populated with a closed shunt by default (behaves identically to a solid trace). | Lets students insert an ammeter inline to measure microamp ASIC bias currents. |
| **6. Integer-Grid M3 Mounting Holes + Published DXF** | $\$0.00$ (drill/copper) | Frozen on an exact $5\,\text{mm}$ integer grid with $6\,\text{mm}$ keep-out rings. | Enables drop-in under-carrier PCBs and 3D-printed trays with zero caliper guesswork. |

---

## 6. Consolidated Summary of Improvements

| Area | Original Proposal | Final Validated Multi-PDK Design | Mitigated Risk / Key Gain |
| :--- | :--- | :--- | :--- |
| **Mechanical Mounting** | Unspecified / cantilevered edge wing | **Oversized under-carrier PCB + M3 standoffs + wrap-around IDC cables** | Absorbs BNC/button torque into bench; keeps ASIC swappable; zero ETR mods. |
| **Technology Support** | Fixed at $1.8\,\text{V}$ (SKY130) | **Ratiometric via $V_{\text{REF,ASIC}}$ ($1.2\,\text{V}$ / $1.5\,\text{V}$ / $1.8\,\text{V}$)** | Safe operation of both IHP CMOS5 (LV) & SKY130 without hardware changes. |
| **Analog LDO** | $+4.5\,\text{V}$ from $5\,\text{V}$ USB | **$+3.3\,\text{V}$ low-noise LDO** | Prevents PSRR collapse during $4.75\,\text{V}$ laptop USB sag. |
| **ASIC Protection** | Unspecified | **$1\,\text{k}\Omega$ + BAT54S clamping to $V_{\text{REF,ASIC}}$** | Prevents gate-oxide stress, ESD damage, and latch-up from Audio-In or lab gens. |
| **Audio-In** | Simple $0.9\,\text{V}$ bias-tee | **Stereo-to-mono summing + level pot + AC coupling to $V_{\text{MID}}$** | Prevents shorting stereo sources and clipping $1.2\,\text{V}$ IHP chips. |
| **Signal Generator** | Missing (RP2350 has no DAC) | **On-Wing 12-bit SPI DAC (MCP4922) tied to $V_{\text{REF,ASIC}}$** | Full 12-bit resolution for all PDKs; silent when idle; impossible to overdrive. |
| **ADC Filter** | $1\,\text{k}\Omega / 100\,\text{pF}$ ($1.59\,\text{MHz}$) | **$1\,\text{k}\Omega / 3.3\,\text{nF}$ ($\approx 48.2\,\text{kHz}$) + opt. $\times 2$ gain** | True Nyquist anti-aliasing and improved ENOB for $1.2\,\text{V}$ IHP signals. |
| **Controls & LEDs** | Pots only; passive diode LEDs | **+ Step/Trigger buttons; precision rectifier + ratiometric comparator** | Instant step-response testing; eliminates $0.6\,\text{V}$ LED dead zone. |
| **Benchtop Lab I/O** | SMAs only | **DNP THT BNC/SMA, Keystone probe + GND loops, $2\,\text{mm}$ jacks** | Mechanically robust operation with standard lab scopes and multimeters. |
| **ETR Compatibility** | Assumed custom wiring | **100% compatible with stock ETR + optional sub-$0.25 passive taps** | Works immediately on existing boards while simplifying future revisions. |
