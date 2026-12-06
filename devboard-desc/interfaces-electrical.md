# Electrical Interfaces — Tiny Tapeout ETR Demoboard (`v3.3` / `v3.2`)

This document specifies every electrical interface, power rail, protection stage, loading circuit, and RP2350B pin mapping of the **Tiny Tapeout ETR Demoboard** (`v3.3` primary, `v3.2` deltas noted) and its **SKY130 / IHP / GF180** breakout boards.

---

## 1. Power Tree, Supply Rails & Wing Current Budget

### 1.1 Demoboard Power Architecture

Power enters via USB Type-C (`J1`, `USB-TYPE-C-019`, `5.1 kΩ` CC pull-downs `R2`/`R3` for 5 V USB-C sink advertisement; `27 Ω` `R40`/`R41` + `0603ESDA-AEC1` ESD TVS `D1`/`D2` on `usb_d+`/`usb_d-`):

```text
J1 (USB-C 5V) ──[VBUSRW]──> F1 (0ZCK0035FF2G, 350 mA hold PTC)
                               │ [/vfused]
                               ▼
                            FB1 (MFBM1V1608-121-R, 120 Ω @ 100 MHz)
                               │ [VBUS ≈ 5.0 V]
                               ├───> U1 (TLV1117LV33DCYR, 3.3 V / 1 A LDO) ──> [+3V3]
                               ├───> J7 Pin 16 (VBUS header tap)
                               ├───> J5 Pins R2, R4 (DF12 +5V to breakout)
                               └───> D3 (Yellow USB LED via R17 = 1.2 kΩ)
```

| Rail / Component | Nominal Voltage | Key Part / Ratings | Exposed On | Notes for Wing Designers |
| :--- | :--- | :--- | :--- | :--- |
| **`VBUSRW`** | `4.75–5.25 V` | `J1` USB-C VBUS pins (`A4/A9/B4/B9`) | *Internal only* | Unfused USB input before `F1`. |
| **`VBUS`** | `4.75–5.25 V` (minus `F1`/`FB1` drop) | Protected by `F1` (`0ZCK0035FF2G`, **350 mA hold**) + `FB1` (`120 Ω`) | `J7.16`, `J5.R2/R4` | **Only 5 V tap on Demoboard.** Shares `F1` 350 mA budget with entire board + breakout. |
| **`+3V3`** | `3.3 V` | `U1` (`TLV1117LV33DCYR`, 1 A cap, low-dropout; max 450 mV @ 800 mA) | `J13.32`, `J12.10`, `J7.2/14`, `J14/15/16.6/12`, `J5.L1/R8/R10` | Powers RP2350B (`IOVDD`, `ADC_AVDD`, `VREG_VIN`), Flash, 7-seg, DIP pull-ups, `/IREF`, and breakouts. Can back-power board if USB unplugged. |
| **`+1V1`** (`DVDD`) | `1.1 V` | RP2350B internal SMPS (`L1 = 3.3 µH` on `VREG_LX`) | *Internal only* | Core supply for RP2350B; `L1` is a switching noise source. |
| **`V_ASIC_CORE`** (`VCCD`/`VDD_CORE`) | `1.8 V` (SKY) / `1.2 V` (IHP) | Local `AP2112K` LDO on breakout PCB | **Breakout `1×12` header only** (`SKY130 J2`, `IHP J1`) | **Not routed back to Demoboard headers.** Must be tapped from breakout or selected locally on Wing. |

### 1.2 Wing Power Budget & Status LEDs

- **PTC Fuse Limit (`F1`):** A stock ETR Demoboard + ASIC breakout draws **`180–200 mA`** from USB `5 V` (`tinytapeout.com` quickstart). Because `VBUS` at `J7.16` and `+3V3` both flow through `F1` (`350 mA` hold), the continuous external Wing power budget from Demoboard rails is **$\le 150\,\text{mA}$** (with peaks well under the trip threshold). Wings driving heavy loads (audio headphones, multiple op-amps, OLED, or high-power LDOs) should either keep total consumption $< 100\text{–}150\,\text{mA}$ or provide an independent USB-C / bench `5 V` supply (isolated from backfeeding `VBUS`).
- **Back-Powering:** All breakout boards currently draw power from `+3V3` (`J5.L1`, `R8`, `R10`) rather than `+5V`, so feeding `+3V3` on any header powers the Demoboard and ASIC when USB is disconnected.
- **Indicator LEDs** (`CSL1901YW1`, yellow, $V_f \approx 1.8\text{–}2.0\,\text{V}$): `D3` = `VBUS` (`R17 = 1.2 kΩ`), `D4` = `+3V3` (`R18 = 510 Ω`), `D5` = `GPIO11` `/RPLED` (`R36 = 510 Ω`).

### 1.3 Breakout Board Local Power Regulation (`SKY130` vs `IHP`)

| Breakout PCB | Core LDO (`U1`) | Core Rail | I/O & Analog Rail Strategy | Detection Pull-Downs |
| :--- | :--- | :--- | :--- | :--- |
| **`breakout-sky-qfn`** (`v3p2`) | `AP2112K-1.8TRG1` (`VCC_{REG}` fed by `+3V3` via `R2=0Ω`; `R1=+5V` DNP) | **`VCCD` = `1.8 V`** (via `R14=0Ω`) | `U2` is DNP; `R4=0Ω` (`+3V3→/VDIN`) + `R8=0Ω` (`/VDIN→VDD_{REG}`) + `R13/R15=0Ω` tie **`VDD_IO = VDDA = 3.3 V`**. | `R9 = 1 kΩ` (`/c_ena→GND`), `R10 = 1 kΩ` (`/hd_c_rst_n→GND`, bridged via `R5=0Ω` to `/c_rst_n`) |
| **`breakout-ihp-qfn`** (`v1p2`) | `AP2112K-1.2TRG1` (`VCORE_{REG}` fed by `+3V3` via `R3=0Ω`; `R1=+5V` DNP) | **`VDD_CORE` = `1.2 V`** (via `R4=0Ω`) | `U2` is DNP; `R7=0Ω` (`+3V3→/VDIN`) + `R6=0Ω` + `R8=0Ω` tie **`VDD_IO = 3.3 V`**; `R9` (`VIO_REG→VAA`) is **DNP**. | `R11 = 1 kΩ` (`/enable→GND`), `R10 = 1 kΩ` (`/rst_n→GND`) |

> **Target ASIC Note (`ttsky25b-minimosbius`):** `info.yaml` specifies `uses_3v3: true`. On `SKY130`, `VDPWR` (`1.8 V`) powers digital shift-register logic while `VAPWR` (`3.3 V`, connected to `VDDA`) powers the analog blocks and `tt_asw_3v3` transmission gates.

---

## 2. Analog Header — `J13` (`v3.3`) / `J14` (`v3.2`) (`2×16` Vertical `2.54 mm`)

`J13` (`ANALOG`) routes up to **22 analog channels (`/A`–`/X`, skipping `I` and `O`)** directly from the left-side `DF12NB(5.0)-60DP` breakout connector (`J5.L`), along with 9× `GND` pins and 1× `+3V3` pin.

### 2.1 Visual Pinout Grid (Top View, Looking Down at Demoboard Top Edge)

```text
Top/Outer Row (Y_BL = 81.54 mm, Y_TL = 3.46 mm) — Even Pins:
[ 2:/A ] [ 4:/C ] [ 6:GND] [ 8:/E ] [10:/G ] [12:/J ] [14:GND] [16:/L ] [18:/N ] [20:/Q ] [22:GND] [24:/S ] [26:/U ] [28:/W ] [30:GND] [32:+3V3]
[ 1:GND] [ 3:/B ] [ 5:/D ] [ 7:/F ] [ 9:GND] [11:/H ] [13:/K ] [15:/M ] [17:GND] [19:/P ] [21:/R ] [23:/T ] [25:GND] [27:/V ] [29:/X ] [31:GND ]
Bottom/Inner Row (Y_BL = 79.00 mm, Y_TL = 6.00 mm) — Odd Pins (Square Pad Pin 1 = Leftmost)
```

> **Layout Trap — Non-Alternating Pairs (`E/F`, `L/M`, `S/T`):** While most letters alternate bottom→top (`B/C`, `H/J`, `P/Q`, `V/W`), **three pairs are vertically swapped in pin-number order**:
> - `E` = Pin 8 (top), `F` = Pin 7 (bottom)
> - `L` = Pin 16 (top), `M` = Pin 15 (bottom)
> - `S` = Pin 24 (top), `T` = Pin 23 (bottom)
> Always verify against net names `/A../X` rather than assuming odd/even letter parity!

### 2.2 Complete 32-Pin Mapping Across Revisions & PDK Breakouts

| `J13` Pin (`v3.3`) | Row (`Y_BL`) | Net | `DF12` Pin | `v3.3` ESD (`SP3022-01ETG-MS`) | `v3.2` Pull-Down | `SKY130` (`breakout-sky-qfn`) | `IHP` (`breakout-ihp-qfn`) | `GF180` (`breakout-gf-cob`) |
| :---: | :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | Bottom (`79.00`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **2** | Top (`81.54`) | `/A` | `L2` | `D8` | `10 MΩ` (`R32`) | `GND` | `GND` | `/an0` |
| **3** | Bottom (`79.00`) | `/B` | `L4` | `D12` | `10 MΩ` | `GND` | `/an0` | `/an1` |
| **4** | Top (`81.54`) | `/C` | `L6` | `D16` | `10 MΩ` | **`/an0`** | `/an1` | `/an2` |
| **5** | Bottom (`79.00`) | `/D` | `L10` | `D20` | `10 MΩ` | **`/an1`** | `/an2` | `/an3` |
| **6** | Top (`81.54`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **7** | Bottom (`79.00`) | `/F` | `L14` | `D26` | `10 MΩ` | **`/an2`** | `/an3` | `/an5` |
| **8** | Top (`81.54`) | `/E` | `L12` | `D24` | `10 MΩ` | `GND` | `GND` | `/an4` |
| **9** | Bottom (`79.00`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **10** | Top (`81.54`) | `/G` | `L18` | `D9` | `10 MΩ` (`R33`) | **`/an3`** | `/an4` | `/an6` |
| **11** | Bottom (`79.00`) | `/H` | `L20` | `D13` | `10 MΩ` | `GND` | `GND` | `/an7` |
| **12** | Top (`81.54`) | `/J` | `L22` | `D17` | `10 MΩ` | **`/an4`** | `/an5` | `/an8` |
| **13** | Bottom (`79.00`) | `/K` | `L26` | `D21` | `10 MΩ` | **`/an5`** | `/an6` | `/an9` |
| **14** | Top (`81.54`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **15** | Bottom (`79.00`) | `/M` | `L30` | `D27` | `10 MΩ` | `GND` | `GND` | `/an11` |
| **16** | Top (`81.54`) | `/L` | `L28` | `D25` | `10 MΩ` | `GND` | `/an7` | `/an10` |
| **17** | Bottom (`79.00`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **18** | Top (`81.54`) | `/N` | `L34` | `D6` | `10 MΩ` | `GND` | `/an8` | `/an12` |
| **19** | Bottom (`79.00`) | `/P` | `L36` | `D10` | `10 MΩ` | `GND` | `GND` | `/an13` |
| **20** | Top (`81.54`) | `/Q` | `L38` | `D14` | `10 MΩ` | **`/an11`** | `/an9` | `/an14` |
| **21** | Bottom (`79.00`) | `/R` | `L42` | `D18` | `10 MΩ` | **`/an10`** | `/an10` | `/an15` |
| **22** | Top (`81.54`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **23** | Bottom (`79.00`) | `/T` | `L46` | `D7` | `10 MΩ` | **`/an9`** | `/an11` | `/an17` |
| **24** | Top (`81.54`) | `/S` | `L44` | `D22` | `10 MΩ` | `/res_an16` | `GND` | `/an16` |
| **25** | Bottom (`79.00`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **26** | Top (`81.54`) | `/U` | `L50` | `D11` | `10 MΩ` | **`/an8`** | `/an12` | `/an18` |
| **27** | Bottom (`79.00`) | `/V` | `L52` | `D15` | `10 MΩ` | `/res_an19` | `/an13` | `/an19` |
| **28** | Top (`81.54`) | `/W` | `L54` | `D19` | `10 MΩ` | **`/an7`** | `/an14` | `/an20` |
| **29** | Bottom (`79.00`) | `/X` | `L58` | `D23` | `10 MΩ` (`R53`) | **`/an6`** | `/an15` | `/an21` |
| **30** | Top (`81.54`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **31** | Bottom (`79.00`) | `GND` | `L59` | — | — | `GND` | `GND` | `GND` |
| **32** | Top (`81.54`) | `+3V3` | `L1` | — | — | `+3V3` | `+3V3` | `+3V3` |

### 2.3 Analog Protection, Switch Limits & `mini-MOSbius` Shuttle Mapping

- **`v3.3` TVS Diodes (`D6..D27`, `SP3022-01ETG-MS`, SOD-882):** Bidirectional low-capacitance ESD diodes (`0.25 pF`, $V_{\text{RWM}} = 5\,\text{V}$, $V_{\text{BR}} = 6\,\text{V}$ min, `500 nA` max leakage). They do **not** clamp above $1.2\text{–}3.3\,\text{V}$, so the Wing must provide external ratiometric clamping (`1 kΩ` + Schottky diodes to `GND` and $V_{\text{REF,ASIC}}$). Note that `v3.2`'s `10 MΩ` pull-downs (`R32..R53`) were removed in `v3.3`.
- **On-Chip SKY130 Analog Path Limits (`tt_asw_3v3` mux switch):** $R_{\text{path}} < 500\,\Omega$, $C_{\text{path}} < 5\,\text{pF}$, $I_{\max} = 4\,\text{mA}$.
- **WARNING — `SKY130` Breakout Grounds Unused Letters:** On `breakout-sky-qfn`, letters `A, B, E, H, L, M, N, P` are tied directly to `GND` on the breakout PCB (and `B`..`X` subset varies on IHP). Never drive an active voltage source into a `J13` pin without confirming it is not shorted to `GND` by the installed breakout!

#### `mini-MOSbius` (`tt_um_mosbius`) Shuttle Analog Pin Mapping

Because each Tiny Tapeout shuttle places `mini-MOSbius` in a different tile block sharing the chip's 12 SKY130 analog pins (`an0..an11`), its external `J13` pinout shifts between shuttles:

| `ua[x]` | Signal (`mini-MOSbius`) | `ttsky25a` (#490) & `ttsky26a` (#494) (`an0..5`) | `ttsky25b` (#526) (`an6..11`) |
| :--- | :--- | :--- | :--- |
| `ua[0]` | `bus1` | **`K`** (`J13` Pin 13, `an5`) | **`Q`** (`J13` Pin 20, `an11`) |
| `ua[1]` | `bus2` | **`C`** (`J13` Pin 4, `an0`) | **`W`** (`J13` Pin 28, `an7`) |
| `ua[2]` | `bus3` | **`J`** (`J13` Pin 12, `an4`) | **`X`** (`J13` Pin 29, `an6`) |
| `ua[3]` | `bus4` | **`D`** (`J13` Pin 5, `an1`) | **`R`** (`J13` Pin 21, `an10`) |
| `ua[4]` | `bus5` | **`G`** (`J13` Pin 10, `an3`) | **`T`** (`J13` Pin 23, `an9`) |
| `ua[5]` | `ibias` (`100 µA` nominal) | **`F`** (`J13` Pin 7, `an2`) | **`U`** (`J13` Pin 26, `an8`) |

Digital pins for `tt_um_mosbius` are shuttle-invariant: `ui_in[0] = dat_in`, `ui_in[1] = enable`, `ui_in[2] = rst_n`, `clk = shift clock (posedge)`, `uo_out[0] = dat_out`.

---

## 3. ADC & Aux-SPI Header — `J12` (`v3.3`) / `J16` (`v3.2`) (`2×5` Vertical `2.54 mm`)

Located on the middle-right of the Demoboard (`X_BL = 74.88..77.42 mm`, `Y_BL = 37.10..47.26 mm`), `J12` exposes five dedicated RP2350B ADC/GPIO pins (`GPIO41..45`).

> **Pin-Order Trap:** Pin 7 is `/ADC5` (`GPIO45`) and Pin 8 is `/ADC4` (`GPIO44`) — reversed relative to Pins 3/4/5!

| `J12` Pin (`v3.3`) | Col / Row (`X_BL, Y_BL`) | Net | RP2350B GPIO (QFN-80 Pin) | `F1` SPI | `F2` UART | `F3` I2C | `F4` PWM | Recommended Wing Role |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Left, Bottom (`74.88, 37.10`) | `GND` | — | — | — | — | — | Ground return |
| **2** | Right, Bottom (`77.42, 37.10`) | `GND` | — | — | — | — | — | Ground return |
| **3** | Left (`74.88, 39.64`) | `/ADC1` | `GPIO41` (`52`) | **`SPI1 CSn`** | `UART1 RX` | `I2C0 SCL` | `PWM8 B` | **`SPI1_CSn`** to on-Wing DAC (e.g., MCP4922) |
| **4** | Right (`77.42, 39.64`) | `/ADC2` | `GPIO42` (`53`) | **`SPI1 SCK`** | `UART1 CTS` | `I2C1 SDA` | `PWM9 A` | **`SPI1_SCK`** to on-Wing DAC |
| **5** | Left (`74.88, 42.18`) | `/ADC3` | `GPIO43` (`54`) | **`SPI1 TX`** | `UART1 RTS` | `I2C1 SCL` | `PWM9 B` | **`SPI1_MOSI`** to on-Wing DAC |
| **6** | Right (`77.42, 42.18`) | `GND` | — | — | — | — | — | Shielded ground between SPI & ADCs |
| **7** | Left (`74.88, 44.72`) | **`/ADC5`** | `GPIO45` (`56`) | `SPI1 CSn` | `UART0 RX` | `I2C0 SCL` | `PWM10 B` | **ADC Channel B** (12-bit SAR, `0–3.3 V`) |
| **8** | Right (`77.42, 44.72`) | **`/ADC4`** | `GPIO44` (`55`) | `SPI1 RX` | `UART0 TX` | `I2C0 SDA` | `PWM10 A` | **ADC Channel A** (12-bit SAR, `0–3.3 V`) |
| **9** | Left, Top (`74.88, 47.26`) | `GND` | — | — | — | — | — | Ground return |
| **10** | Right, Top (`77.42, 47.26`) | `+3V3` | — | — | — | — | — | Auxiliary `3.3 V` supply |

### Electrical Notes on `J12` / RP2350B ADCs
- **Zero-Collision Combined DAC + Dual-ADC Operation:** Because `GPIO41..45` are completely separate from `ui_in`, `uio`, `uo_out`, `mng`, and `ctrl` pins, an Analog Wing plugged into `J12` can drive a write-only SPI DAC (`MCP4922` with `LDAC` tied low) on `Pins 3–5` and sample 2× analog outputs (`250 kSPS/ch`, `500 kSPS` aggregate RP2350 ADC mux) on `Pins 7–8` simultaneously with zero Tiny Tapeout project conflicts. (`ADC0` = `GPIO40` is used on `uo_out7`, `ADC6/7` = `GPIO46/47` are unconnected on the PCB).
- **ADC Voltage Limits (NOT 5 V-Tolerant!):** Unlike digital Bank 0 GPIOs, `GPIO40..47` have internal ESD clamping diodes to `IOVDD` (`+3V3`). Voltage must stay within `-0.3 V` to `+3.6 V` (`3.3 V` full scale) and **must not be driven when the Demoboard is unpowered**.
- **`ADC_AVDD` Noise Floor:** `U6` pin 59 (`ADC_AVDD`) is tied directly to digital `+3V3` (`C5 = 100 nF` decoupling). Keep analog traces short and add external RC anti-aliasing (`e.g., 1 kΩ / 3.3 nF`, $f_c \approx 48.2\,\text{kHz}$) and an optional `×2` gain stage for `1.2 V` IHP signals.
- **RP2350-E9 Erratum (A2 Silicon):** Early RP2350 A2 stepping chips exhibit input-buffer leakage (~`120 µA` latch near `~2.2 V`) when `GPIO.IE = 1` with high-impedance sources or weak pull-downs (`> 8.2 kΩ`). Always set `IE = 0` (`pad input disabled`) when using `GPIO41..45` as ADC inputs, and use `≤ 8.2 kΩ` pull-downs if any digital input is used (fixed in RP2350 A4 stepping).

---

## 4. Programmable Current Source Header — `J11` (`v3.3` Only, `1×2` Vertical `2.54 mm`)

Located top-left near `MT1` and `J13` (`X_BL = 13.90..16.44 mm`, `Y_BL = 81.56 mm`), silkscreened **`Iref`**:

| `J11` Pin | `X_BL, Y_BL` | Net | Function |
| :---: | :---: | :--- | :--- |
| **1** | `(16.441, 81.564)` | `GND` | Ground reference |
| **2** | `(13.901, 81.564)` | `/IREF` | High-side programmable current source (`0–330 µA` theoretical, `~250 µA` nominal) |

### Circuit Topology & Equations (`U5`, `Q1`)

```text
RP2350B GPIO12 (/IREFPWM, 1 MHz PWM, duty = 0xffff - level)
  ──> R34 (10 kΩ) ──┬──> R35 (10 kΩ) ──┬──> U5 (+) MCP6001
                    │                  │
                 C22 (1 µF)         C23 (1 µF)        +3V3 ── R25 (10 kΩ) ──┬── U5 (-)
                                                                             │
                                                      U5 (OUT) ──> Q1 Gate (DMG2305UX-7 PMOS)
                                                                      │ Source ──┘
                                                                      │ Drain  ──> J11.2 (/IREF)
```

- **Transfer Function:** Firmware in `analog_current_source.py` drives `GPIO12` with `1 MHz` PWM using inverted duty `0xffff - level`. As `level` increases, the PWM duty cycle decreases, lowering the filtered op-amp reference $V_+ = 3.3\,\text{V} \cdot (1 - \frac{\text{level}}{65535})$, which `U5` mirrors onto `Q1`'s source (`R25 = 10 kΩ` to `+3V3`):
  $$I_{\text{REF}} = \frac{3.3\,\text{V} - V_+}{10\,\text{k}\Omega} = \frac{3.3\,\text{V}}{10\,\text{k}\Omega} \cdot \frac{\text{level}}{65535} \approx 0\text{–}330\,\mu\text{A}$$
- **Compliance Voltage:** $V_{\text{IREF,max}} \approx 3.3\,\text{V} - I_{\text{REF}}\cdot 10\,\text{k}\Omega - |V_{DS,\text{sat}}|$ (`~2.2 V` at `100 µA`, `~0.7 V` at `250 µA`). Note that at `250 µA`, compliance is too low for loads above `0.7 V` (such as diode-connected NMOS stacks near `1.0 V`), making an on-Wing `LM334` useful for high-compliance biasing and `v3.2` compatibility.
- **SDK Control:** `tt.analog_current_source.level = 20000` (`0–0xffff`); `tt.analog_current_source.enabled = True`. When disabled, `GPIO12` drives `1` (`3.3 V`), turning `Q1` off.

---

## 5. Digital PMOD Sockets — `J14`, `J15`, `J16` (`v3.3`) / `J11`, `J12`, `J13` (`v3.2`) (`2×6` RA Female)

Three Digilent PMOD Host 1A sockets (`PPTC062LJBN-RC`) sit along the bottom edge on an exact **`22.86 mm` (`0.900"`) center-to-center pitch**. Note that looking from the front edge, **Pin 1 is on the right** and **Pin 6 is on the left** (`Pin 1..6` = inner/top row at `Y_BL = 4.50 mm`; `Pin 7..12` = outer/bottom row at `Y_BL = 1.96 mm`).

| PMOD Pin | `J14` (`INPUT`, `v3.2: J11`) | `J15` (`BIDIR`, `v3.2: J12`) | `J16` (`OUTPUT`, `v3.2: J13`) | Row (`Y_BL`) |
| :---: | :--- | :--- | :--- | :---: |
| **1** | `ui_in0` (`GPIO17`) | `uio0` (`GPIO25`) | `uo_out0` (`GPIO33`) | Inner (`4.50`) |
| **2** | `ui_in1` (`GPIO18`) | `uio1` (`GPIO26`) | `uo_out1` (`GPIO34`) | Inner (`4.50`) |
| **3** | `ui_in2` (`GPIO19`) | `uio2` (`GPIO27`) | `uo_out2` (`GPIO35`) | Inner (`4.50`) |
| **4** | `ui_in3` (`GPIO20`) | `uio3` (`GPIO28`) | `uo_out3` (`GPIO36`) | Inner (`4.50`) |
| **5** | `GND` | `GND` | `GND` | Inner (`4.50`) |
| **6** | `+3V3` | `+3V3` | `+3V3` | Inner (`4.50`) |
| **7** | `/ui_in4` (`GPIO21`) | `/uio4` (`GPIO29`) | `/uo_out4` (`GPIO37`) | Outer (`1.96`) |
| **8** | `/ui_in5` (`GPIO22`) | `/uio5` (`GPIO30`) | `/uo_out5` (`GPIO38`) | Outer (`1.96`) |
| **9** | `/ui_in6` (`GPIO23`) | `/uio6` (`GPIO31`) | `/uo_out6` (`GPIO39`) | Outer (`1.96`) |
| **10** | `/ui_in7` (`GPIO24`) | `/uio7` (`GPIO32`) | `/uo_out7` (`GPIO40`) | Outer (`1.96`) |
| **11** | `GND` | `GND` | `GND` | Outer (`1.96`) |
| **12** | `+3V3` | `+3V3` | `+3V3` | Outer (`1.96`) |

### Digital Loading, Switches & Boot Pitfalls
- **`SW1` Input DIP Loading (`ui_in[0..7]`):** Each switch connects its `ui_in[x]` net to `+3V3` via a `1 kΩ` series resistor (`R1, R4..R10`). Leave all 8 switches **OFF** when driving `ui_in` from RP2350B or a Wing.
- **Boot Shuttle Detection Conflict:** During startup, MicroPython queries the breakout's project 0 ROM over `ui_in` / `uo_out`. **Do not drive `ui_in[0..7]` during RP2350B reset/boot** unless `force_shuttle` is configured in `config.ini`.
- **`U4` 7-Segment LED Loading (`uo_out[0..7]`):** Each `uo_out[0..7]` pin drives a segment (`A, B, C, D, E, F, G, DP`) of common-cathode display `U4` (`157112V12700`, $V_f \approx 2.0\,\text{V}$) through a `510 Ω` resistor (`R19, R20, R21, R24, R26, R28, R30, R32`) and bridged `B.Cu` solder jumpers `JP2..JP9`. When `uo_out` drives `3.3 V`, the 7-seg sinks `~2.5 mA/pin`. Sever `JP2..JP9` if pure unloaded CMOS output levels are required.
- **Standard Tiny Tapeout PMOD Pinouts:** Common Tiny Tapeout peripherals use `J15` (`uio[0..7]`) for **SPI** (`0=CS, 1=MOSI, 2=MISO, 3=SCK`), **I2C** (`2=SCL, 3=SDA`), **QSPI PSRAM** (`0=CS0, 1=SD0, 2=SD1, 3=SCK, 4=SD2, 5=SD3, 6=CS1, 7=CS2`), or **Audio** (`uio[7]` / `uo_out[7]`), and `J16` for **Tiny VGA** (`uo_out[0..7]`). Using `J12` (`GPIO41..45`) for an Analog Wing's DAC/ADC leaves **all three digital PMODs (`J14–J16`) free** for e.g. a detached SPI OLED display!

---

## 6. Bottom-Edge Continuous 32-Pin Strip (`J10`, `J14`, `J9`, `J15`, `J6`, `J16`, `J4`)

Along `Y_BL = 1.96 mm` (`Y_TL = 83.04 mm`), the outer row of the three PMODs and four DNP `1×4`/`1×3` headers (`J10, J9, J6, J4`) form a **single contiguous `2.54 mm` pitch 32-pin grid** (`X_BL = 2.84..81.58 mm`), enabling a unified bottom-edge mezzanine connector if `J10, J9, J6, J4` are populated:

| Strip # | `X_BL` (mm) | Connector & Pin | Net | Notes | Strip # | `X_BL` (mm) | Connector & Pin | Net | Notes |
| :---: | :---: | :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **1** | `2.84` | `J10.4` | `ui_in3` | `GPIO20` | **17** | `43.48` | `J15.9` | `/uio6` | `GPIO31` |
| **2** | `5.38` | `J10.3` | `ui_in2` | `GPIO19` | **18** | `46.02` | `J15.8` | `/uio5` | `GPIO30` |
| **3** | `7.92` | `J10.2` | `ui_in1` | `GPIO18` | **19** | `48.56` | `J15.7` | `/uio4` | `GPIO29` |
| **4** | `10.46` | `J10.1` | `ui_in0` | `GPIO17` | **20** | `51.10` | `J6.3` | `uio2` | `GPIO27` |
| **5** | `13.00` | `J14.12` | `+3V3` | `INPUT` PMOD | **21** | `53.64` | `J6.2` | `uio1` | `GPIO26` |
| **6** | `15.54` | `J14.11` | `GND` | `INPUT` PMOD | **22** | `56.18` | `J6.1` | `uio0` | `GPIO25` |
| **7** | `18.08` | `J14.10` | `/ui_in7` | `GPIO24` | **23** | `58.72` | `J16.12` | `+3V3` | `OUTPUT` PMOD |
| **8** | `20.62` | `J14.9` | `/ui_in6` | `GPIO23` | **24** | `61.26` | `J16.11` | `GND` | `OUTPUT` PMOD |
| **9** | `23.16` | `J14.8` | `/ui_in5` | `GPIO22` | **25** | `63.80` | `J16.10` | `/uo_out7` | `GPIO40` (7-seg `DP`) |
| **10** | `25.70` | `J14.7` | `/ui_in4` | `GPIO21` | **26** | `66.34` | `J16.9` | `/uo_out6` | `GPIO39` (7-seg `G`) |
| **11** | `28.24` | `J9.3` | `ext_project_clk` | **Bridged to `GPIO16` via `JP1`** | **27** | `68.88` | `J16.8` | `/uo_out5` | `GPIO38` (7-seg `F`) |
| **12** | `30.78` | `J9.2` | `~{project_rst}` | `GPIO14` + `SW4` (`R23=1 kΩ`) | **28** | `71.42` | `J16.7` | `/uo_out4` | `GPIO37` (7-seg `E`) |
| **13** | `33.32` | `J9.1` | `uio3` | `GPIO28` | **29** | `73.96` | `J4.4` | `uo_out3` | `GPIO36` (7-seg `D`) |
| **14** | `35.86` | `J15.12` | `+3V3` | `BIDIR` PMOD | **30** | `76.50` | `J4.3` | `uo_out2` | `GPIO35` (7-seg `C`) |
| **15** | `38.40` | `J15.11` | `GND` | `BIDIR` PMOD | **31** | `79.04` | `J4.2` | `uo_out1` | `GPIO34` (7-seg `B`) |
| **16** | `40.94` | `J15.10` | `/uio7` | `GPIO32` | **32** | `81.58` | `J4.1` | `uo_out0` | `GPIO33` (7-seg `A`) |

- **`J9.3` (`ext_project_clk`):** Cut `JP1` (`F.Cu`) to inject an external ASIC project clock directly on `J9.3` without contending with `GPIO16`; keep `GPIO16` high-Z if `JP1` remains bridged.
- **`J9.2` (`~{project_rst}`):** Driven through `R23 = 1 kΩ` from debounced pushbutton `SW4` + Schmitt inverter `U3` (`NC7SP14P5X`) and directly by `GPIO14` (normally High-Z).

---

## 7. Right-Edge Headers — `J7` (`1×16` MUX/Power/Reserved) & `J8` (`1×2` `RUN`)

### 7.1 `J7` (`v3.3`) / `J8` (`v3.2`) — `1×16` Right-Edge Header (`X_BL = 83.00 mm`)

| `J7` Pin (`v3.3`) | `Y_BL` (mm) | Net | Pull-Up / Circuit | Notes |
| :---: | :---: | :--- | :--- | :--- |
| **1** | `14.22` | `GND` | — | Ground |
| **2** | `16.76` | `+3V3` | `U1` LDO out | `3.3 V` supply |
| **3** | `19.30` | `GND` | — | Ground |
| **4** | `21.84` | `ctrl_sel_inc` | `R37 = 5.1 kΩ` to `+3V3` | RP2350B `GPIO2` → `J5.R47` (project mux clock) |
| **5** | `24.38` | `ctrl_ena` | `R38 = 10 kΩ` to `+3V3` | RP2350B `GPIO0` → `J5.R46` (pulled low by breakout `1 kΩ` for carrier detect) |
| **6** | `26.92` | `~{ctrl_sel_rst}` | `R39 = 10 kΩ` to `+3V3` | RP2350B `GPIO1` → `J5.R43` (pulled low by breakout `1 kΩ` for carrier detect) |
| **7** | `29.46` | `GND` | — | Ground |
| **8** | `32.00` | `res0` | Direct to `J5.R39` | Reserved pass-through to breakout DF12 (`R39`) |
| **9** | `34.54` | `res1` | Direct to `J5.R37` | Reserved pass-through to breakout DF12 (`R37`) |
| **10** | `37.08` | `res2` | Direct to `J5.R35` | Reserved pass-through to breakout DF12 (`R35`) |
| **11** | `39.62` | `res3` | Direct to `J5.R31` | Reserved pass-through to breakout DF12 (`R31`) |
| **12** | `42.16` | `res4` | Direct to `J5.R29` | Reserved pass-through to breakout DF12 (`R29`) |
| **13** | `44.70` | `GND` | — | Ground |
| **14** | `47.24` | `+3V3` | `U1` LDO out | `3.3 V` supply |
| **15** | `49.78` | `GND` | — | Ground |
| **16** | `52.32` | **`VBUS`** | Post-`F1`/`FB1` (`5 V`) | **Only external `5 V` tap on Demoboard** (`≤ 150 mA` remaining under `F1`) |

> **Carrier Detection Warning (`ctrl_ena`, `~{ctrl_sel_rst}`):** On boot, `demoboard_detect.py` reads `GPIO0` and `GPIO1` (`ctrl_ena`, `~{ctrl_sel_rst}`); if both are LOW (overpowering `10 kΩ` pull-ups `R38/R39` via the `1 kΩ` pull-downs on the ASIC breakout), the firmware identifies an ASIC carrier. Do not pull these pins HIGH externally.

### 7.2 `J8` (`v3.3`) / `J7` (`v3.2`) — `1×2` RP2350B Reset (`X_BL = 83.00 mm`)

| `J8` Pin | `Y_BL` (mm) | Net | Function |
| :---: | :---: | :--- | :--- |
| **1** | `6.605` | `GND` | Ground |
| **2** | `9.145` | `/RUN` | RP2350B `RUN` (Pin 35); short to `GND` to hold MCU in reset |

---

## 8. Breakout Carrier `J5` (`DF12NB`) & Breakout `1×12` Local Headers

### 8.1 Demoboard `J5` (`DF12NB(5.0)-60DP` Left + `DF12NB(5.0)-50DP` Right)

`J5` mates to the breakout board's underside receptacles (`60-pin` + `50-pin`, `0.5 mm` pitch, `5.0 mm` stack height):

- **Left 60-Pin (`L1..L60`):**
  - **Odd pins (`L1..L59`):** `L1=+3V3`; `L5,7,9,13,15,17,21,23` = `uio[0..7]`; `L31,33,37,39,41,45,47,49` = `ui_in[0..7]`; `L53` = `~{project_rst}`; `L57` = `/project_clk`; `L3,11,19,27,35,43,51,55,59` = `GND` (`L25, L29` NC).
  - **Even pins (`L2..L58`):** `L2,4,6,10,12,14,18,20,22,26,28,30,34,36,38,42,44,46,50,52,54,58` = **`/A../X` analog channels** (routed directly to `J13`); `L8,16,24,32,40,48,56` = `GND` (`L60` NC).
- **Right 50-Pin (`R1..R50`):**
  - **Odd pins (`R1..R49`):** `R3,5,7,9,13,15,17,19` = `uo_out[7..0]`; `R29,31,35,37,39` = `res4..res0` (routed to `J7.12..8`; on SKY130 breakout `res3..1` map to ASIC `/RES3..1` and `res4,0` to `/reserved4,3`); `R43` = `~{ctrl_sel_rst}`; `R47` = `ctrl_sel_inc`; `R1,11,21,33,41,45` = `GND`.
  - **Even pins (`R2..R50`):** `R2,R4` = **`VBUS` (`+5V`)**; `R8,R10` = `+3V3`; `R16,18,22,26,30,36,40,42` = **`/mng7..0`** (`GPIO10..3`; `mng1/mng2` = optional `24LC02` EEPROM I2C on breakout, `mng7` = FPGA detect pulled down by `R33 = 10 kΩ`); `R46` = `ctrl_ena`; `R6,12,20,28,38,44,48` = `GND`.

### 8.2 Breakout `1×12` Local Header (`SKY130 J2` / `IHP J1`) — Only Tap for `V_ASIC_CORE`

Each `50 × 50 mm` breakout board has an unpopulated `1×12` (`2.54 mm`) header near its top edge (`Y_local ≈ 3.7–4.0 mm` from top of breakout) exposing the locally regulated ASIC power domains and MUX lines:

| Pin | `SKY130` (`breakout-sky-qfn`, `J2`) | `IHP` (`breakout-ihp-qfn`, `J1`) | Purpose for Wing / Lab Probe |
| :---: | :--- | :--- | :--- |
| **1** | `GND` | `GND` | Ground reference |
| **2** | `/c_ena` | `/increment` | Project MUX line (note order swap between SKY/IHP!) |
| **3** | `/hd_c_rst_n` | `/rst_n` | Project MUX line |
| **4** | `/c_sel_inc` | `/enable` | Project MUX line |
| **5** | `VCC_{REG}` (`1.8 V`) | `VIO_{REG}` (`3.3 V`) | Pre-jumper regulated output (`R14` on SKY, `R8` on IHP) |
| **6** | **`VCCD` (`1.8 V` core)** | `VAA` (DNP unless `R9` bridged) | **SKY130 `V_ASIC_CORE` (`1.8 V`) sense**; IHP analog rail |
| **7** | `GND` | `GND` | Ground reference |
| **8** | `VDD_{REG}` (`3.3 V`) | `VCORE_{REG}` (`1.2 V`) | Pre-jumper regulated output |
| **9** | `VDD_{IO}` (`3.3 V`) | **`VDD_{CORE}` (`1.2 V` core)** | SKY130 I/O rail; **IHP `V_ASIC_CORE` (`1.2 V`) sense** |
| **10** | `GND` | `GND` | Ground reference |
| **11** | `VDD_{REG}` (`3.3 V`) | `VIO_{REG}` (`3.3 V`) | Pre-jumper regulated output |
| **12** | **`VDDA` (`3.3 V` analog)** | `VDD_{IO}` (`3.3 V`) | **SKY130 `VAPWR` (`3.3 V`) sense** (`R15` feeds `VDDA`); I/O rail |

---

## 9. Complete RP2350B (`U6`, `QFN-80`) Pin Allocation Table

| GPIO / Pin | QFN-80 | Demoboard Net | Exposed Header(s) | Tiny Tapeout SDK Role & Notes |
| :--- | :---: | :--- | :--- | :--- |
| `GPIO0` | `77` | `ctrl_ena` | `J7.5`, `J5.R46` | `CTRL_SEL_ENA` (`R38 = 10 kΩ` pull-up; carrier detect) |
| `GPIO1` | `78` | `~{ctrl_sel_rst}` | `J7.6`, `J5.R43` | `CTRL_SEL_nRST` (`R39 = 10 kΩ` pull-up; carrier detect) |
| `GPIO2` | `79` | `ctrl_sel_inc` | `J7.4`, `J5.R47` | `CTRL_SEL_INC` (`R37 = 5.1 kΩ` pull-up) |
| `GPIO3` | `80` | `/mng0` | `J5.R42` | `MNG00` (breakout internal only) |
| `GPIO4` | `1` | `/mng1` | `J5.R40` | `MNG01` (breakout `24LC02` SDA if fitted) |
| `GPIO5` | `2` | `/mng2` | `J5.R36` | `MNG02` (breakout `24LC02` SCL if fitted) |
| `GPIO6` | `3` | `/mng3` | `J5.R30` | `MNG03` |
| `GPIO7` | `4` | `/mng4` | `J5.R26` | `MNG04` (`R29 = 10 kΩ` DNP to `GND`) |
| `GPIO8` | `6` | `/mng5` | `J5.R22` | `MNG05` (`R31 = 10 kΩ` DNP to `GND`) |
| `GPIO9` | `7` | `/mng6` | `J5.R18` | `MNG06` |
| `GPIO10` | `8` | `/mng7` | `J5.R16` | `MNG07` (FPGA detect; `R33 = 10 kΩ` to `GND`) |
| `GPIO11` | `9` | `/RPLED` | *Internal only* | `RP_LED` (yellow LED `D5` via `R36 = 510 Ω`) |
| `GPIO12` | `11` | `/IREFPWM` | *Internal → `J11.2`* | `ANALOG_CURRENT_SOURCE` (`v3.3` PWM to `U5`/`Q1`) |
| **`GPIO13`** | `12` | `/RP2350/GPIO13` | *Unconnected* | **Unused internal pad** |
| `GPIO14` | `13` | `~{project_rst}` | `J9.2`, `J5.L53` | `PROJECT_nRST` (also driven by `SW4`/`U3` via `R23 = 1 kΩ`) |
| `GPIO15` | `14` | `/man_clk` | *Internal (`SW3`)* | `MANUAL_PROJCLK` (`U2` Schmitt inverter; low-state detects `v3.3`) |
| `GPIO16` | `16` | `/project_clk` | `J5.L57` (`J9.3` via `JP1`) | `RP_PROJCLK` (`JP1` bridged to `ext_project_clk` on `J9.3`) |
| `GPIO17..20` | `17..20` | `ui_in0..3` | `J14.1..4`, `J10.1..4`, `J5.L31..39` | `UI_IN0..3` (loaded by `SW1` `1 kΩ` pull-ups if ON) |
| `GPIO21..24` | `21..23, 25` | `/ui_in4..7` | `J14.7..10`, `J5.L41..49` | `UI_IN4..7` (loaded by `SW1` `1 kΩ` pull-ups if ON) |
| `GPIO25..27` | `26..28` | `uio0..2` | `J15.1..3`, `J6.1..3`, `J5.L5..9` | `UIO0..2` (**Digital only on RP2350B — no ADC!**) |
| `GPIO28` | `36` | `uio3` | `J15.4`, `J9.1`, `J5.L13` | `UIO3` (**Digital only on RP2350B — no ADC!**) |
| `GPIO29..32` | `37..40` | `/uio4..7` | `J15.7..10`, `J5.L15..23` | `UIO4..7` |
| `GPIO33..36` | `42..45` | `uo_out0..3` | `J16.1..4`, `J4.1..4`, `J5.R19..13` | `UO_OUT0..3` (7-seg `A..D` via `510 Ω` & `JP2..JP5`) |
| `GPIO37..39` | `46..48` | `/uo_out4..6` | `J16.7..9`, `J5.R9..5` | `UO_OUT4..6` (7-seg `E..G` via `510 Ω` & `JP6..JP8`) |
| `GPIO40` | `49` | `/uo_out7` | `J16.10`, `J5.R3` | `UO_OUT7` (`ADC0` consumed by `uo_out7` + 7-seg `DP` via `JP9`) |
| **`GPIO41`** | `52` | `/ADC1` | **`J12.3`** | `ADC1` / `SPI1 CSn` / `I2C0 SCL` / `UART1 RX` / `PWM8 B` |
| **`GPIO42`** | `53` | `/ADC2` | **`J12.4`** | `ADC2` / `SPI1 SCK` / `I2C1 SDA` / `UART1 CTS` / `PWM9 A` |
| **`GPIO43`** | `54` | `/ADC3` | **`J12.5`** | `ADC3` / `SPI1 TX` / `I2C1 SCL` / `UART1 RTS` / `PWM9 B` |
| **`GPIO44`** | `55` | `/ADC4` | **`J12.8`** | `ADC4` / `SPI1 RX` / `I2C0 SDA` / `UART0 TX` / `PWM10 A` |
| **`GPIO45`** | `56` | `/ADC5` | **`J12.7`** | `ADC5` / `SPI1 CSn` / `I2C0 SCL` / `UART0 RX` / `PWM10 B` |
| **`GPIO46..47`** | `57..58` | `/RP2350/ADC6..7` | *Unconnected* | Unused internal `ADC6`/`ADC7` pads |
| `RUN` | `35` | `/RUN` | `J8.2` | Active-low MCU reset |
| `QSPI_SS` | `75` | `/BOOT` | *Internal (`SW2`)* | Bootloader button (`SW2` via `R13 = 1 kΩ` to `GND`; `R12 = 10 kΩ` pull-up) |
| `SWCLK`/`SWDIO` | `33, 34` | `/RP2350/SWCLK, SWDIO` | *Unconnected* | Not brought out to headers on Demoboard |
