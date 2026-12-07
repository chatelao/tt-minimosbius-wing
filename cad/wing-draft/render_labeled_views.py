#!/usr/bin/env python3
"""
Render high-contrast labeled views with one-sentence descriptions for:
  1. ETR DevBoard v3.3 + SKY130 QFN Carrier (cad/devboard-ref/renders/01_iso_top_labeled.png)
  2. Analog-Wing Top Layout Plan (cad/wing-draft/renders/04_wing_top_layout.png)
  3. Complete 3-Board Stack Hero Composite (cad/wing-draft/renders/stack_render.png)
"""

from __future__ import annotations

import pathlib
import sys
from typing import Dict, List, Tuple

import numpy as np
import pyvista as pv
import vtk
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
DEVBOARD_REF_DIR = REPO_ROOT / "cad" / "devboard-ref"

sys.path.insert(0, str(DEVBOARD_REF_DIR))
import build_devboard_ref as bref  # noqa: E402

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def project_points(pl: pv.Plotter, pts_xyz: List[Tuple[float, float, float]], img_h: int) -> List[Tuple[int, int]]:
    out = []
    coord = vtk.vtkCoordinate()
    coord.SetCoordinateSystemToWorld()
    for x, y, z in pts_xyz:
        coord.SetValue(float(x), float(y), float(z))
        dx, dy = coord.GetComputedDisplayValue(pl.renderer)
        out.append((int(dx), int(img_h - dy)))
    return out


def draw_callouts(
    img: Image.Image,
    callouts: List[Tuple[Tuple[int, int], Tuple[int, int], str, str, Tuple[int, int, int], str]],
    title_size: int = 16,
    desc_size: int = 12,
) -> Image.Image:
    """
    callouts: list of (target_px, label_px, title, desc, badge_rgb, align)
      align: 'left' (badge right-aligned to label_px), 'right' (left-aligned), 'center'
    """
    draw = ImageDraw.Draw(img, "RGBA")
    f_title = ImageFont.truetype(FONT_BOLD, title_size)
    f_desc = ImageFont.truetype(FONT_REG, desc_size)

    for (tx, ty), (lx, ly), title, desc, rgb, align in callouts:
        tb = draw.textbbox((0, 0), title, font=f_title)
        db = draw.textbbox((0, 0), desc, font=f_desc)
        tw = max(tb[2] - tb[0], db[2] - db[0])
        th1 = tb[3] - tb[1]
        th2 = db[3] - db[1]
        gap = 4
        pad_x, pad_y = 9, 6
        bw = tw + 2 * pad_x
        bh = th1 + gap + th2 + 2 * pad_y

        if align == "left":
            x0 = lx - bw
        elif align == "right":
            x0 = lx
        else:
            x0 = lx - bw // 2
        y0 = ly - bh // 2
        x1 = x0 + bw
        y1 = y0 + bh

        if tx < x0:
            ex, ey = x0, (y0 + y1) // 2
        elif tx > x1:
            ex, ey = x1, (y0 + y1) // 2
        elif ty < y0:
            ex, ey = (x0 + x1) // 2, y0
        else:
            ex, ey = (x0 + x1) // 2, y1

        draw.line([(tx, ty), (ex, ey)], fill=(255, 255, 255, 225), width=4)
        draw.line([(tx, ty), (ex, ey)], fill=(15, 23, 42, 235), width=2)
        r = 5
        draw.ellipse([(tx - r, ty - r), (tx + r, ty + r)], fill=(*rgb, 255), outline=(255, 255, 255, 255), width=2)

        draw.rounded_rectangle([(x0, y0), (x1, y1)], radius=6, fill=(15, 23, 42, 238), outline=(*rgb, 255), width=2)
        draw.text((x0 + pad_x, y0 + pad_y - 1), title, font=f_title, fill=(248, 250, 252, 255))
        draw.text((x0 + pad_x, y0 + pad_y + th1 + gap - 1), desc, font=f_desc, fill=(203, 213, 225, 255))

    return img


def render_devboard_labeled(dev_meshes: List[Dict]) -> None:
    W, H = 2400, 1650
    pv.global_theme.background = "#f8fafc"
    pl = pv.Plotter(off_screen=True, window_size=(W, H))
    bref.add_meshes_to_plotter(pl, dev_meshes)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(185, -112, 142), (42.5, 42.5, 4.0), (0, 0, 1)]
    pl.render()

    raw_path = DEVBOARD_REF_DIR / "renders" / "_tmp_dev_iso.png"
    pl.screenshot(str(raw_path))

    targets = [
        # (xyz, title, desc, rgb, label_px, align)
        ((15.2, 81.6, 8.0), "J11 IREF (0-330 uA)", "PWM-filtered programmable bias current source on v3.3 boards.", (245, 158, 11), (620, 125), "left"),
        ((44.2, 80.3, 9.5), "J13 ANALOG (2x16: /A../X)", "Routes 22 passive ASIC analog pins from DF12 (varies by shuttle).", (56, 189, 248), (1180, 95), "center"),
        ((76.2, 82.5, 4.5), "J1 USB-C (5V / WebUSB)", "Supplies fused 5V VBUS (350 mA PTC) and RP2350B USB data.", (148, 163, 184), (1760, 155), "right"),
        ((80.0, 62.0, 3.8), "SW2 BOOT", "Selects RP2350B USB UF2 bootloader mode on power-up.", (168, 85, 247), (1830, 300), "right"),
        ((83.0, 34.0, 9.5), "J7 MUX/PWR (VBUS 5V, +3V3)", "Only Demoboard header exposing 5V VBUS alongside project MUX lines.", (239, 68, 68), (1860, 455), "right"),
        ((76.1, 42.2, 9.5), "J12 ADC (SPI1 + ADC4/5)", "Exposes GPIO41-45 for Wing SPI1 DAC and dual-channel 12-bit ADC.", (34, 197, 94), (1860, 610), "right"),
        ((75.5, 23.5, 5.5), "U4 7-SEG (uo_out[0..7])", "Displays ASIC digital outputs via 510R resistors and B.Cu jumpers.", (245, 158, 11), (1860, 765), "right"),
        ((83.0, 7.9, 9.5), "J8 RUN (MCU Reset)", "Short to GND to hold the RP2350B microcontroller in hardware reset.", (168, 85, 247), (1860, 920), "right"),
        ((65.0, 3.2, 5.5), "J16 OUTPUT PMOD (uo_out)", "Right-angle PMOD socket exposing ASIC digital outputs uo_out[0..7].", (34, 197, 94), (1760, 1420), "right"),
        ((42.2, 3.2, 5.5), "J15 BIDIR PMOD (uio[0..7])", "Bidirectional PMOD socket; stays free for a detached SPI OLED.", (34, 197, 94), (1220, 1545), "center"),
        ((19.3, 3.2, 5.5), "J14 INPUT PMOD (ui_in[0..7])", "Input PMOD socket driving or monitoring ASIC digital inputs.", (34, 197, 94), (620, 1450), "left"),
        ((6.6, 2.0, 9.5), "J10/J9/J6/J4 (32p Strip)", "DNP headers completing a 2.54 mm bottom strip with CLK and RST.", (148, 163, 184), (520, 1280), "left"),
        ((3.7, 14.5, 3.5), "SW4 RESET", "Debounced pushbutton driving ~project_rst into the ASIC.", (168, 85, 247), (480, 1105), "left"),
        ((3.7, 27.5, 3.5), "SW3 CLOCK", "Manual single-step project clock button via Schmitt trigger.", (168, 85, 247), (480, 965), "left"),
        ((11.5, 55.0, 7.5), "SW1 DIP (ui_in[0..7])", "8-pos switch pulling ui_in high via 1k; keep OFF for Wing drive.", (148, 163, 184), (500, 665), "left"),
        ((45.2, 48.2, 9.0), "Carrier U4 (ASIC QFN-64)", "Target SKY130 / IHP ASIC mounted on a swappable 50x50 mm carrier.", (239, 68, 68), (540, 400), "left"),
        ((32.5, 69.5, 15.5), "Carrier J2 (1x12 VCCD/VDDA)", "Only tap for locally regulated ASIC core rails (1.8V / 1.2V).", (239, 68, 68), (580, 255), "left"),
    ]

    proj = project_points(pl, [t[0] for t in targets], H)
    pl.close()

    img = Image.open(raw_path).convert("RGBA")
    callouts = [(proj[i], targets[i][4], targets[i][1], targets[i][2], targets[i][3], targets[i][5]) for i in range(len(targets))]
    img = draw_callouts(img, callouts, title_size=16, desc_size=12)

    draw = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(FONT_BOLD, 26)
    draw.text((28, 18), "ETR DevBoard v3.3 + SKY130 QFN Carrier — Connector & Signal Map", font=f_title, fill=(15, 23, 42))

    out_path = DEVBOARD_REF_DIR / "renders" / "01_iso_top_labeled.png"
    img.convert("RGB").save(out_path)
    raw_path.unlink(missing_ok=True)
    print(f"[label] Wrote {out_path}")


def render_wing_top_labeled(wing_meshes: List[Dict]) -> Image.Image:
    W, H = 2600, 1800
    pv.global_theme.background = "#f8fafc"
    pl = pv.Plotter(off_screen=True, window_size=(W, H))
    bref.add_meshes_to_plotter(pl, wing_meshes)
    pts = np.array([[0, 0, -9.8], [85, 0, -9.8], [85, 85, -9.8], [0, 85, -9.8], [0, 0, -9.8]], dtype=float)
    pl.add_lines(pts, color="#38bdf8", width=4, connected=True)
    pl.enable_parallel_projection()
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(49.0, 49.0, 240), (49.0, 49.0, -10.0), (0, 1, 0)]
    pl.camera.parallel_scale = 72
    pl.render()

    raw_path = SCRIPT_DIR / "renders" / "_tmp_wing_top.png"
    pl.screenshot(str(raw_path))

    Z = -8.0
    targets = [
        # Top row (above Y=99)
        ((4.0, 95.0, Z), "J_EXT_GEN_SMA (SMA)", "Compact 6.4 mm coax input with 50R termination and clamping.", (56, 189, 248), (610, 120), "left"),
        ((15.0, 96.5, Z), "TP: ua[0..4], VREF, GND", "Keystone scope probe and adjacent GND spring test loops.", (245, 158, 11), (980, 120), "center"),
        ((45.5, 96.5, Z), "J_DMM (GND, VREF, IBIAS)", "2.54 mm pin/loop taps and inline current-shunt jumper for DMMs.", (34, 197, 94), (1380, 120), "center"),
        ((58.0, 96.2, Z), "SW_STEP (20%->80% VREF)", "Debounced button injecting a ratiometric step for transient tests.", (239, 68, 68), (1760, 120), "center"),
        ((65.0, 96.2, Z), "SW_TRIG (to uio)", "User trigger button routed to a spare digital uio pin.", (239, 68, 68), (2060, 150), "right"),
        ((91.5, 92.2, Z), "AUDIO_IN (3.5mm TRS)", "Stereo-to-mono summed audio biased to V_MID = 1/2 VREF.", (34, 197, 94), (2060, 245), "right"),
        # Left column (pointing into top-left, MT1, and B.Cu apron)
        ((14.5, 89.2, Z), "J_PATCH_MATRIX (6-CH)", "Compact 6-ch crosspoint mapping J13 pins to bus1..5 & ibias.", (56, 189, 248), (610, 240), "left"),
        ((14.0, 91.5, -12.5), "[B.Cu] U_LM334 (13-250 uA)", "Temp-compensated bias current source mounted on apron B.Cu.", (245, 158, 11), (610, 345), "left"),
        ((32.0, 91.5, -12.5), "[B.Cu] U_CLAMP (1k+BAT54S)", "Clamps ua[x] inputs safely to GND and VREF_ASIC (apron B.Cu).", (239, 68, 68), (610, 450), "left"),
        ((45.5, 89.8, Z), "J_ANALOG_IDC (2x16: /A../X)", "Wrap-around ribbon header linking to Demoboard J13.", (56, 189, 248), (610, 555), "left"),
        ((55.0, 91.5, -12.5), "[B.Cu] SW_KF (K/F Range)", "Selects LM334 bias current range and 1N4148 compensation.", (245, 158, 11), (610, 660), "left"),
        ((4.0, 78.5, -10.0), "MT1 SLOT (v3.2 & v3.3)", "Slotted M3 standoff mount fitting both 80 mm and 85 mm boards.", (245, 158, 11), (610, 765), "left"),
        ((4.0, 4.0, -10.0), "SUP1 Nylon Bumper (BL)", "10 mm non-conductive corner rest absorbing cable/button torque.", (148, 163, 184), (610, 1460), "left"),
        # Bottom center
        ((77.0, 8.5, -10.0), "MT2 M3 (77.0, 8.5)", "Fixed 10 mm M3 standoff anchor invariant across v3.2 and v3.3.", (245, 158, 11), (1320, 1665), "center"),
        # Right column (F.Cu controls & connectors + B.Cu SMD ICs)
        ((91.5, 81.0, -13.0), "[B.Cu] J_USB_WING (Opt 5V)", "Isolated 5V input on apron B.Cu bypassing ETR F1 350 mA fuse.", (148, 163, 184), (2060, 340), "right"),
        ((92.5, 79.5, Z), "RV_AUDIO_LVL", "Logarithmic attenuator scaling line audio for 1.2V-3.3V.", (34, 197, 94), (2060, 435), "right"),
        ((92.5, 69.0, Z), "RV_DC_SWEEP (0..VREF)", "Thumbwheel pot sweeping DC stimulus across 0..VREF_ASIC.", (56, 189, 248), (2060, 530), "right"),
        ((91.5, 68.0, -12.5), "[B.Cu] U_LDO (Low-Noise 3.3V)", "Supplies clean 3.3V analog rail on apron B.Cu (>=1.45V dropout).", (239, 68, 68), (2060, 625), "right"),
        ((92.5, 58.5, Z), "RV_IBIAS (Current Pot)", "Thumbwheel pot adjusting LM334 reference bias current.", (56, 189, 248), (2060, 720), "right"),
        ((92.5, 50.0, Z), "SW_VREF (1.2/1.5/1.8/3.3V)", "Selects target ASIC rail or Auto-Sense flying lead.", (239, 68, 68), (2060, 815), "right"),
        ((91.5, 52.0, -12.5), "[B.Cu] U_DAC (MCP4922 12-bit)", "SPI1 DAC on apron B.Cu referenced to VREF_ASIC.", (56, 189, 248), (2060, 910), "right"),
        ((96.5, 41.5, Z), "LED_SIG (Wht) / CLIP (Red)", "Precision rectifier level LED and 10%/90% window clip LED.", (245, 158, 11), (2060, 1005), "right"),
        ((90.5, 41.5, Z), "J_PWR_IDC (2x3: VBUS/3V3)", "Compact 2x3 ribbon header tapping VBUS 5V & +3V3 from J7.", (239, 68, 68), (2060, 1100), "right"),
        ((91.5, 38.0, -12.5), "[B.Cu] U_BUF (Quad RRIO Op-Amp)", "Buffers bus1/2/4 and DC sweep on apron B.Cu.", (56, 189, 248), (2060, 1195), "right"),
        ((90.5, 28.5, Z), "J_ADC_IDC (2x5: SPI1+ADC4/5)", "Bridges SPI1 DAC and 48.2 kHz AAF ADC channels to J12.", (34, 197, 94), (2060, 1290), "right"),
        ((94.8, 17.0, Z), "CH1_OUT_SMA (50R SMA)", "Buffered analog output ch1 (use SMA-to-BNC for bench scope).", (56, 189, 248), (2060, 1385), "right"),
        ((94.8, 9.5, Z), "CH2_OUT_SMA (50R SMA)", "Buffered analog output ch2 (use SMA-to-BNC for bench scope).", (56, 189, 248), (2060, 1480), "right"),
        ((92.2, 2.0, Z), "HP_OUT (3.5mm TRS)", "AC-coupled 68R-protected headphone jack for acoustic tests.", (34, 197, 94), (2060, 1575), "right"),
    ]

    proj = project_points(pl, [t[0] for t in targets], H)
    pl.close()

    img = Image.open(raw_path).convert("RGBA")
    callouts = [(proj[i], targets[i][4], targets[i][1], targets[i][2], targets[i][3], targets[i][5]) for i in range(len(targets))]
    img = draw_callouts(img, callouts, title_size=15, desc_size=12)

    draw = ImageDraw.Draw(img)
    f_title = ImageFont.truetype(FONT_BOLD, 26)
    f_sub = ImageFont.truetype(FONT_REG, 18)
    draw.text(
        (28, 16),
        "Analog-Wing Top Layout (100 x 100 mm JLCPCB Tier, Z = -10.0 mm) — Connectors & Signals",
        font=f_title,
        fill=(15, 23, 42),
    )
    draw.text(
        (28, 50),
        "Offset 14 mm L-Apron | Cyan Box = Demoboard 85 x 85 mm Shadow (AGND Guard Plane Only) | [B.Cu] = Underside Apron SMD",
        font=f_sub,
        fill=(51, 65, 85),
    )

    out_path = SCRIPT_DIR / "renders" / "04_wing_top_layout.png"
    rgb_img = img.convert("RGB")
    rgb_img.save(out_path)
    raw_path.unlink(missing_ok=True)
    print(f"[label] Wrote {out_path}")
    return rgb_img


def update_stack_composite(wing_labeled_img: Image.Image) -> None:
    stack_path = SCRIPT_DIR / "renders" / "stack_render.png"
    stack_img = Image.open(stack_path).convert("RGB")
    sw, sh = stack_img.size  # 2000 x 1400
    pw, ph = sw // 2, sh // 2  # 1000 x 700
    resized_wing = wing_labeled_img.resize((pw, ph), Image.Resampling.LANCZOS)
    stack_img.paste(resized_wing, (pw, 0))
    stack_img.save(stack_path)
    print(f"[label] Updated {stack_path} top-right panel with labeled Wing layout")


def main() -> None:
    dev_step = DEVBOARD_REF_DIR / "etr_devboard_v3p3_with_carrier.step"
    wing_step = SCRIPT_DIR / "wing_layout_draft.step"
    dev_meshes = bref.extract_xcaf_meshes(dev_step, linear_deflection=0.06)
    wing_meshes = bref.extract_xcaf_meshes(wing_step, linear_deflection=0.08)

    render_devboard_labeled(dev_meshes)
    wing_img = render_wing_top_labeled(wing_meshes)
    update_stack_composite(wing_img)


if __name__ == "__main__":
    main()
