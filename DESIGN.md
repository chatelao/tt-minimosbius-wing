# Hardware Specification: Multi-PDK Analog-Wing & RP2350 Lab Platform (SKY130 & IHP CMOS5)

## 1. Project Goal & Pedagogical Approach

The goal is a low-barrier, robust, yet fully featured teaching and learning environment for analog circuit design based on a **Tiny Tapeout Board with mini-MOSbius**. The board must be safely usable across technologies for both **SKY130** ($V_{\text{DD}} = 1.8\,\text{V}$) and alternatively **IHP SG13CMOS5L (CMOS5)** ($V_{\text{DD,LV}} = 1.2\,\text{V}$ or $1.5\,\text{V}$, optional HV $3.3\,\text{V}$).

Students should be able to explore analog ASIC circuits in three modes:

1. **Stand-Alone Mode (Directly on the Board):** Intuitive experimentation without a laptop using potentiometers, push buttons, status LEDs, and audio I/O (headphones / audio-in from a smartphone or laptop).

2. **Compact Lab Mode (RP2350 + Laptop):** Precise characterization (IV curves, time-domain waveforms, Bode plots) by using the RP2350 DevBoard as a programmable signal generator and dual-channel measurement instrument via USB.

3. **Classic Lab Mode:** Seamless connection to conventional benchtop instruments (oscilloscopes, function generators, digital multimeters, bench power supplies) via mechanically durable, optionally populatable connectors.

## 2. System Requirements

### 2.1 Functional Requirements

* **Technology Compatibility:** Support for SKY130 ($1.8\,\text{V}$) and IHP CMOS5 ($1.2\,\text{V}$ / $1.5\,\text{V}$ LV-Core) without hardware modifications via a **ratiometric reference architecture coupled to** $V_{\text{DD,ASIC}}$.

* **Manual Stimuli:** At least two potentiometers (DC sweep $0 \dots V_{\text{DD,ASIC}}$, bias current source) as well as dedicated **push buttons** (e.g., for step-response tests and trigger/reset).

* **Visual Feedback:** Immediate indication of signal activity (level) and clipping (near $0\,\text{V}$ or $V_{\text{DD,ASIC}}$) without interfering PWM noise.

* **Full-Featured Audio-In & Audio-Out Interface:**

  * $3.5\,\text{mm}$ **Audio-In (TRS):** Injection of real-world audio signals (music, speech, smartphone/laptop tone generator apps) featuring stereo-to-mono summing, an adjustable input attenuator, and AC coupling to the ratiometric mid-rail voltage $\frac{1}{2} V_{\text{DD,ASIC}}$.

  * $3.5\,\text{mm}$ **Headphone-Out (TRS):** Short-circuit-proof, ear-protected output for direct acoustic evaluation of filters, amplifiers, and distortion.

* **Programmable Signal Generator:** The RP2350 must be able to generate analog test signals (sine, square, triangle, DC ramps, chirp) precisely within the $0 \dots V_{\text{DD,ASIC}}$ range and feed them into the analog inputs (`ua[x]`).

* **Data Acquisition:** Dual-channel digitization of the buffered analog outputs by the RP2350 (up to $250\,\text{kSPS}$/channel) with proper band-limiting.

* **Robust Lab Connectors:** Provision of mechanically stable, optionally unpopulated (DNP – *Do Not Populate*) THT footprints for conventional test equipment (oscilloscope probes, coax cables, banana plugs/alligator clips), allowing the board to be used in a classic electronics lab without flimsy adapters.

* **Laptop & Display Integration:** Primary visualization and control via laptop (USB-CDC / WebUSB); optional small OLED display on the digital PMOD as a compact status and trigger monitor.

### 2.2 Electrical & Protection Requirements

* **Technology-Specific ASIC Protection:** No analog input (`ua[x]`) may be driven below $-0.3\,\text{V}$ or above $V_{\text{DD,ASIC}} + 0.3\,\text{V}$. Especially for **IHP CMOS5 LV transistors** ($1.2\,\text{V}$ / $1.5\,\text{V}$), a fixed $1.8\,\text{V}$ design would otherwise cause gate-oxide stress, ESD overload, or CMOS latch-up. This applies in particular when connecting high-level audio sources ($1\text{–}2\,\text{V}_{\text{rms}}$) or external benchtop function generators ($5\text{–}10\,\text{V}_{\text{pp}}$).

* **Low Noise:** Strict spatial separation between switching digital components (OLED charge pump, RP2350 clock) and analog signal processing.

* **USB Voltage Tolerance:** Full functionality and high power supply rejection ratio (PSRR) even when laptop USB voltage drops down to $4.75\,\text{V}$.

## 3. Improved System Architecture (Ratiometric Multi-PDK Concept)

To safely support both SKY130 and IHP CMOS5, the Analog-Wing operates internally on a low-noise $+3.3\,\text{V}$ supply for all op-amps, while deriving **all signal, bias, clipping, and protection thresholds ratiometrically from the target ASIC supply voltage** $V_{\text{REF,ASIC}}$.

### 3.1 Subsystem 1: Power Supply, Reference Buffer & Analog Front-End

* **Linear Regulator (**$+3.3\,\text{V}$ **instead of** $+4.5\,\text{V}$**):** Use of a low-noise LDO (e.g., RT9013-33 or TPS7A20) generating $+3.3\,\text{V}$ from $5\,\text{V}$ USB.

  * *Rationale:* Provides at least $1.45\,\text{V}$ of dropout headroom even at $4.75\,\text{V}$ USB voltage (maintaining full PSRR) and ample headroom for all target technologies ($1.2\,\text{V}$, $1.5\,\text{V}$, $1.8\,\text{V}$).

* **Buffered Target Reference** $V_{\text{REF,ASIC}}$ **& Mid-Rail Voltage** $V_{\text{MID}}$**:** The core voltage of the mounted Tiny Tapeout ASIC (selectable via jumper/slide switch: `Sense from TT-Board` or locally selectable `1.2V / 1.5V / 1.8V`) is low-impedance buffered via an op-amp as $V_{\text{REF,ASIC}}$. Additionally, a precision $1:1$ divider with a buffer op-amp provides the ratiometric virtual ground $V_{\text{MID}} = \frac{1}{2} V_{\text{REF,ASIC}}$ ($0.9\,\text{V}$ for SKY130; $0.6\,\text{V}$ / $0.75\,\text{V}$ for IHP CMOS5).

* **Analog Buffers:** Quad CMOS rail-to-rail op-amp with moderate bandwidth and low quiescent current (e.g., MCP664 or OPA4376 instead of the oscillation-prone $250\,\text{MHz}$ OPA4354) to buffer `ua[1, 2, 4]` to $50\,\Omega$ outputs and internal loads, as well as to buffer the DC sweep potentiometer.

* **Bias Current Source:** LM334 ($13\text{–}250\,\mu\text{A}$) with K/F slide switch, supplemented with a **compensation diode** (e.g., 1N4148) to reduce temperature drift ($+0.33\,\%/\text{K}$). Thanks to the $+3.3\,\text{V}$ supply, the LM334 remains well within its compliance range even for $1.2\,\text{V}$ IHP loads (with output clamping).

### 3.2 Subsystem 2: Adaptive ASIC Input Protection (SKY130 & IHP CMOS5 Clamping)

* **Protection Circuit on `ua[x]`:** Every externally driven analog input (potentiometer, audio-in, signal generator, external lab jacks) includes a series current-limiting resistor ($R_{\text{prot}} \approx 1\,\text{k}\Omega$, min. $0.25\,\text{W}$) combined with fast Schottky clamping diodes (e.g., BAT54S) to GND and the buffered $V_{\text{REF,ASIC}}$ rail.

  * *Rationale:* Automatically adapts to $1.2\,\text{V}$ / $1.5\,\text{V}$ (IHP CMOS5) or $1.8\,\text{V}$ (SKY130) and protects the silicon even if a high-level laptop line-out ($2\,\text{V}_{\text{rms}}$) or a misconfigured benchtop function generator ($\pm 5\,\text{V}$) is accidentally connected.

### 3.3 Subsystem 3: Tactile Controls & Audio-In / Audio-Out

* **Potentiometers:** Two thumbwheel potentiometers for DC sweep ($0 \dots V_{\text{REF,ASIC}}$, powered directly from $V_{\text{REF,ASIC}}$) and LM334 bias current.

* **Push Buttons:**

  * **Step Button:** Injects a defined ratiometric voltage step (e.g., $20\,\% \to 80\,\%$ of $V_{\text{REF,ASIC}}$) via a debounced switch for immediate step-response measurements without a laptop.

  * **User/Trigger Button:** Connected to a free RP2350 GPIO (e.g., for single-shot triggering or mode switching).

* **Audio-In Stage (**$3.5\,\text{mm}$ **TRS Jack, Detailed):**

  * **Stereo-to-Mono Summing:** Left (Tip) and Right (Ring) channels are passively summed to a mono signal via two separate $10\,\text{k}\Omega$ resistors. This prevents the output stages of connected smartphones or laptops from shorting against each other.

  * **Input Attenuator (Audio Level Potentiometer):** A $10\,\text{k}\Omega$ logarithmic potentiometer (or trimmer) after the summing resistors allows fine adjustment of line/headphone levels ($1\text{–}2\,\text{V}_{\text{rms}}$) down to the usable small-signal swing of the respective ASIC (e.g., $50\,\text{mV}_{\text{pp}}$ to $1.0\,\text{V}_{\text{pp}}$ for IHP CMOS5) without immediately clipping against the protection diodes.

  * **AC Coupling & Ratiometric Bias-Tee:** A coupling capacitor ($C_{\text{in}} = 2.2\,\mu\text{F}$) blocks external DC offsets and biases the audio signal via a $100\,\text{k}\Omega$ resistor precisely to the buffered mid-rail voltage $V_{\text{MID}} = \frac{1}{2} V_{\text{REF,ASIC}}$ ($f_c = \frac{1}{2\pi R C} \approx 0.72\,\text{Hz}$, ensuring no phase or bass roll-off across the entire $20\,\text{Hz}\text{–}20\,\text{kHz}$ audio band).

  * **Protection & Routing:** The conditioned signal is routed through the $1\,\text{k}\Omega$ + BAT54S clamping stage (Subsystem 2) and a slide switch (`Audio-In / 50R / DAC`) directly to analog input `ua[3]`.

* **Headphone-Out (**$3.5\,\text{mm}$ **TRS Jack):** Post-buffer $20\,\text{Hz}$ DC blocker ($C_{\text{out}} \ge 100\,\mu\text{F}$) + $68\,\Omega$ series resistor (protects ears and op-amp even with $16\,\Omega$ earbuds and a 2-student Y-splitter; Tip and Ring driven in parallel).

### 3.4 Subsystem 4: Analog Status & Clipping LEDs

* **Precision Level Indicator:** To avoid the $0.6\,\text{V}$ dead zone of passive diodes (especially critical for small $1.2\,\text{V}$ IHP signals), a dedicated dual op-amp (e.g., MCP6002) is used as an active precision rectifier with RC decay driving a neutral-white LED ($4000\,\text{K}\text{–}5000\,\text{K}$).

* **Ratiometric Clipping Indicator:** A dedicated window comparator (e.g., TLV3202 or LM393) monitors the ratiometric thresholds $< 10\,\%\,V_{\text{REF,ASIC}}$ and $> 90\,\%\,V_{\text{REF,ASIC}}$, driving a red clipping LED ($\le 1\,\text{mA}$) with zero PWM noise.

### 3.5 Subsystem 5: RP2350 Signal Generator Path

Since the RP2350 lacks an internal DAC, a dedicated output path is added on the digital side:

* **Hardware Implementation:** External 12-bit dual SPI DAC (e.g., **MCP4922**) directly on the RP2350 SPI bus (alternatively: high-frequency RP2350 PWM with an active 2nd/3rd-order low-pass filter).

* **Automatic Level Scaling:** The `VREF` pin of the MCP4922 is fed directly from the buffered $V_{\text{REF,ASIC}}$ (Gain $= 1\times$).

  * *Advantage:* Regardless of the technology (SKY130 or IHP CMOS5), the DAC **always utilizes the full 12-bit resolution** across $0 \dots V_{\text{REF,ASIC}}$ and cannot overdrive the silicon in software.

* **Injection:** Selectable via slide switch or jumper to feed `ua[x]` in place of the manual potentiometer / Audio-In.

### 3.6 Subsystem 6: Corrected Analog-to-RP2350 ADC Bridge

* **True Anti-Aliasing Filter:** Adjustment of the RC low-pass filter before `uio[1]` (GPIO26 / ADC0) and `uio[2]` (GPIO27 / ADC1) to a cutoff frequency well below $f_{\text{Nyquist}} = 125\,\text{kHz}$ (at $250\,\text{kSPS}$/channel):

  * *Sizing:* $R = 1\,\text{k}\Omega$, $C = 3.3\,\text{nF} \implies f_c = \frac{1}{2\pi R C} \approx 48.2\,\text{kHz}$ (instead of $1.59\,\text{MHz}$).

  * *Protection:* The $1\,\text{k}\Omega$ resistor simultaneously protects against pin contention if another Tiny Tapeout project drives `uio[1,2]` as digital outputs.

* **Ground Return:** No unshielded 2-pin flying lead. Instead, use a **shielded or tightly twisted connection with a dedicated ground return** (e.g., 4-pin header: `CH1 - GND - CH2 - GND`) to minimize loop area.

* **Dynamic Range Boost (Recommended for IHP** $1.2\,\text{V}$**):** Since a $1.2\,\text{V}$ signal utilizes only $36\,\%$ of the $3.3\,\text{V}$ RP2350 ADC range, a switchable gain stage ($\times 1$ / $\times 2$) ahead of the ADC is recommended to maximize effective resolution (ENOB).

### 3.7 Subsystem 7: Display & Laptop Integration

* **Primary Measurement Tool (Laptop):** USB-CDC or WebUSB interface on the RP2350 for a platform-independent browser UI (oscilloscope, FFT, function generator control, CSV export) with selectable PDK profile (`SKY130 1.8V` / `IHP CMOS5 1.2V/1.5V`).

* **Detached OLED (ETR PMOD):** A $0.96'' / 1.3''$ SPI OLED (SSD1306/SH1106) on the ETR DevBoard's digital PMOD serves as a **status, frequency, and trigger monitor** (plus coarse waveform preview), keeping its $\sim 100\,\text{kHz}$ charge pump physically off the Analog-Wing.

### 3.8 Subsystem 8: Robust Interfaces for Conventional Benchtop Instruments

To allow mechanically safe operation with classic benchtop equipment (oscilloscope, function generator, multimeter), **through-hole (THT), mechanically durable footprints** are provided on the PCB. These can remain unpopulated (**DNP**) from the factory and be easily hand-soldered later as needed:

* **Coaxial Connectors (BNC / SMA Combo Footprint, THT):**

  * **Outputs (`CH1_OUT`, `CH2_OUT`):** Buffered analog outputs with $50\,\Omega$ series resistors for direct coax connection to oscilloscopes or spectrum analyzers. THT mounting legs (instead of SMD-only pads) prevent trace liftoff from heavy BNC cables.

  * **External Stimulus Input (`EXT_GEN_IN`):** THT BNC/SMA footprint with an optionally populatable $50\,\Omega$ termination resistor (jumper-selectable) routed directly through the $1\,\text{k}\Omega$ + BAT54S clamping stage from Subsystem 2.

* **Oscilloscope Probe Test Loops:**

  * Robust THT test loops (e.g., Keystone 5000/5010 series) on all relevant nodes (`ua[0..4]`, `VREF_ASIC`, `V_MID`, `BIAS_OUT`, `DAC_OUT`), each placed directly adjacent to a **dedicated GND test loop** (for short ground-spring connections on 10:1 scope probes).

* **Multimeter & Bench Power Connections (**$2\,\text{mm}$ **/** $4\,\text{mm}$ **Banana Jacks or Screw Terminals, DNP):**

  * Optional THT pads along the board edge for $2\,\text{mm}$ lab jacks (or $5.08\,\text{mm}$ screw terminals) for `GND`, `VREF_ASIC`, and `I_BIAS_MEAS` (a current-measurement jumper that can be opened to insert an ammeter/multimeter in series).

* **Mechanical Strain Relief:**

  * At least four $M3$ mounting holes at the corners for standoffs/rubber feet so the board sits stably on the lab bench without tipping when BNC cables or probes are attached.

## 4. Summary of Improvements (Original vs. Revised)

| Area | Original Proposal | Improved Multi-PDK Design | Mitigated Risk |
| ----- | ----- | ----- | ----- |
| **Technology Support** | Fixed at $1.8\,\text{V}$ (SKY130) | **Ratiometric via** $V_{\text{REF,ASIC}}$ **(**$1.2\,\text{V}$ **/** $1.5\,\text{V}$ **/** $1.8\,\text{V}$**)** | Enables safe operation of both IHP CMOS5 (LV) & SKY130 without hardware changes. |
| **Analog LDO** | $+4.5\,\text{V}$ from $5\,\text{V}$ USB | $+3.3\,\text{V}$ **LDO** | Prevents PSRR collapse during USB voltage sag ($4.75\,\text{V}$). |
| **ASIC Protection** | Unspecified | $1\,\text{k}\Omega$ **+ BAT54S clamping to** $V_{\text{REF,ASIC}}$ | Protects SKY130 & IHP CMOS5 from gate-oxide stress, ESD, and latch-up (even with external function generators / Audio-In). |
| **Audio-In** | Simple $0.9\,\text{V}$ bias-tee without level control | **Stereo-to-mono summing + level pot + AC coupling to** $V_{\text{MID}} = \frac{1}{2} V_{\text{REF,ASIC}}$ | Prevents shorting stereo sources and immediate clipping on $1.2\,\text{V}$ IHP chips. |
| **Signal Generator** | Completely missing | **12-bit SPI DAC (MCP4922) with `VREF`** $= V_{\text{REF,ASIC}}$ | Full 12-bit resolution for all target voltages; impossible to overdrive in software. |
| **ADC Filter** | $1\,\text{k}\Omega / 100\,\text{pF}$ ($1.59\,\text{MHz}$) | $1\,\text{k}\Omega / 3.3\,\text{nF}$ **(**$\approx 48\,\text{kHz}$**) + opt.** $\times 2$ **gain** | Prevents aliasing and improves ENOB for $1.2\,\text{V}$ IHP signals. |
| **Controls** | Pots & switches only | **+ Ratiometric step-response & trigger push buttons** | Enables immediate time-domain testing without a laptop. |
| **LED Drivers** | Passive diode / missing op-amps | **Precision rectifier + ratiometric comparator (**$10\,\% / 90\,\%$**)** | Eliminates $0.6\,\text{V}$ dead zone (essential for $1.2\,\text{V}$ signals). |
| **Benchtop Instruments** | SMAs only (partially unprotected) | **THT BNC/SMA (DNP), Keystone test loops + GND loops,** $2\,\text{mm}$ **jacks & M3 holes** | Mechanically robust operation with scope probes, BNC cables, and multimeters without pad liftoff. |
