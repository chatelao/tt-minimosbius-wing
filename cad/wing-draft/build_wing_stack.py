#!/usr/bin/env python3
"""
Draft 3D mechanical layout of the compact 100 x 100 mm Multi-PDK Analog-Wing
under-carrier PCB (JLCPCB promo tier), stack it beneath the ETR DevBoard v3.3
+ SKY130 QFN Carrier reference assembly, verify all 3D clearances/keep-outs,
and render the complete stack.

Coordinate Datum (Invariant with cad/devboard-ref/):
  Origin (0, 0, 0) = Bottom-Left outer corner of ETR Demoboard v3.3 B.Cu.
  Wing PCB Envelope = X in [-1.0, +99.0] mm, Y in [-1.0, +99.0] mm (100.0 x 100.0 mm)
  Offset L-Apron = 14.0 mm on Top (Y = 85..99) & Right (X = 85..99)
  Wing PCB Top Face (F.Cu) = Z = -10.000 mm (10 mm M3 standoffs at MT1 & MT2)
  Wing PCB Bottom Face (B.Cu) = Z = -11.600 mm (1.6 mm 4-layer FR4; SMD ICs on apron B.Cu)
  Bench Rubber Feet = Z = -16.600 .. -11.600 mm (5.0 mm tall)
"""

from __future__ import annotations

import json
import pathlib
import sys
from typing import Dict, List, Tuple

import numpy as np
import pyvista as pv

from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.Interface import Interface_Static
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS_Shape
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_ColorSurf, XCAFDoc_DocumentTool
from OCP.collections import Sequence_TDF_Label

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
DEVBOARD_REF_DIR = REPO_ROOT / "cad" / "devboard-ref"
DEVBOARD_STEP = DEVBOARD_REF_DIR / "etr_devboard_v3p3_with_carrier.step"
INTERFACES_JSON = REPO_ROOT / "devboard-desc" / "interfaces.json"
RENDERS_DIR = SCRIPT_DIR / "renders"

sys.path.insert(0, str(DEVBOARD_REF_DIR))
import build_devboard_ref as bref  # noqa: E402

# 100 x 100 mm JLCPCB Promo-Tier Wing Envelope (offset L-apron on Top & Right)
WING_X0 = -1.0
WING_X1 = 99.0   # Width = 100.0 mm (14.0 mm right apron)
WING_Y0 = -1.0
WING_Y1 = 99.0   # Height = 100.0 mm (14.0 mm top apron)
WING_W = WING_X1 - WING_X0
WING_H = WING_Y1 - WING_Y0
WING_R = 3.2
WING_Z_TOP = -10.000
WING_THICK = 1.600
WING_Z_BOT = WING_Z_TOP - WING_THICK  # -11.600
FOOT_H = 5.000                        # -16.600 .. -11.600


def set_name(lbl: TDF_Label, name: str) -> None:
    TDataStd_Name.Set_s(lbl, TCollection_ExtendedString(name))


def make_rounded_plate_with_holes(
    x0: float,
    y0: float,
    w: float,
    h: float,
    r: float,
    z0: float,
    z1: float,
    holes: List[Tuple[float, float, float]],
    slots_y: List[Tuple[float, float, float, float]],
) -> TopoDS_Shape:
    shape = bref.make_rounded_rect_prism(x0, y0, w, h, r, z0, z1)
    for cx, cy, dia in holes:
        ax = gp_Ax2(gp_Pnt(cx, cy, z0 - 0.5), gp_Dir(0, 0, 1))
        cyl = BRepPrimAPI_MakeCylinder(ax, dia / 2.0, (z1 - z0) + 1.0).Shape()
        shape = BRepAlgoAPI_Cut(shape, cyl).Shape()
    for cx, y_a, y_b, dia in slots_y:
        for cy in (y_a, y_b):
            ax = gp_Ax2(gp_Pnt(cx, cy, z0 - 0.5), gp_Dir(0, 0, 1))
            cyl = BRepPrimAPI_MakeCylinder(ax, dia / 2.0, (z1 - z0) + 1.0).Shape()
            shape = BRepAlgoAPI_Cut(shape, cyl).Shape()
        box = BRepPrimAPI_MakeBox(
            gp_Pnt(cx - dia / 2.0, min(y_a, y_b), z0 - 0.5),
            gp_Pnt(cx + dia / 2.0, max(y_a, y_b), z1 + 0.5),
        ).Shape()
        shape = BRepAlgoAPI_Cut(shape, box).Shape()
    return shape


def make_box_at(cx: float, cy: float, w: float, d: float, z0: float, h: float) -> TopoDS_Shape:
    return BRepPrimAPI_MakeBox(
        gp_Pnt(cx - w / 2.0, cy - d / 2.0, z0),
        gp_Pnt(cx + w / 2.0, cy + d / 2.0, z0 + h),
    ).Shape()


def make_cyl_z(cx: float, cy: float, dia: float, z0: float, h: float) -> TopoDS_Shape:
    ax = gp_Ax2(gp_Pnt(cx, cy, z0), gp_Dir(0, 0, 1))
    return BRepPrimAPI_MakeCylinder(ax, dia / 2.0, h).Shape()


def make_sma_tht(cx: float, cy: float, z0: float, facing: str) -> List[Tuple[str, TopoDS_Shape, Tuple[float, float, float]]]:
    """Compact 6.35 x 6.35 mm THT right-angle SMA jack facing +X or +Y."""
    gold = (0.85, 0.68, 0.22)
    items = [("Base", make_box_at(cx, cy, 6.4, 6.4, z0, 6.4), gold)]
    if facing == "+X":
        ax = gp_Ax2(gp_Pnt(cx + 3.2, cy, z0 + 3.2), gp_Dir(1, 0, 0))
        items.append(("Barrel", BRepPrimAPI_MakeCylinder(ax, 3.1, 7.5).Shape(), gold))
    elif facing == "+Y":
        ax = gp_Ax2(gp_Pnt(cx, cy + 3.2, z0 + 3.2), gp_Dir(0, 1, 0))
        items.append(("Barrel", BRepPrimAPI_MakeCylinder(ax, 3.1, 7.5).Shape(), gold))
    return items


def make_trs_35mm(cx: float, cy: float, z0: float, facing: str) -> List[Tuple[str, TopoDS_Shape, Tuple[float, float, float]]]:
    dark = (0.14, 0.14, 0.16)
    silver = (0.78, 0.80, 0.83)
    items = []
    if facing == "+Y":
        items.append(("Body", make_box_at(cx, cy, 11.5, 12.0, z0, 5.0), dark))
        ax = gp_Ax2(gp_Pnt(cx, cy + 6.0, z0 + 2.5), gp_Dir(0, 1, 0))
        items.append(("Sleeve", BRepPrimAPI_MakeCylinder(ax, 2.8, 2.5).Shape(), silver))
    elif facing == "+X":
        items.append(("Body", make_box_at(cx, cy, 12.0, 11.5, z0, 5.0), dark))
        ax = gp_Ax2(gp_Pnt(cx + 6.0, cy, z0 + 2.5), gp_Dir(1, 0, 0))
        items.append(("Sleeve", BRepPrimAPI_MakeCylinder(ax, 2.8, 2.5).Shape(), silver))
    return items


def make_pot_knob(cx: float, cy: float, z0: float) -> List[Tuple[str, TopoDS_Shape, Tuple[float, float, float]]]:
    return [
        ("Base", make_box_at(cx, cy, 9.5, 9.5, z0, 4.5), (0.18, 0.35, 0.65)),
        ("Shaft", make_cyl_z(cx, cy, 6.0, z0 + 4.5, 7.0), (0.20, 0.20, 0.22)),
    ]


def make_tact_btn(cx: float, cy: float, z0: float) -> List[Tuple[str, TopoDS_Shape, Tuple[float, float, float]]]:
    return [
        ("Body", make_box_at(cx, cy, 5.2, 5.2, z0, 3.2), (0.20, 0.20, 0.22)),
        ("Cap", make_cyl_z(cx, cy, 3.0, z0 + 3.2, 2.2), (0.82, 0.22, 0.18)),
    ]


def build_wing_step() -> Tuple[pathlib.Path, List[Dict]]:
    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    app.InitDocument(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

    root = st.NewShape()
    set_name(root, "Analog_Wing_100x100_Draft")

    placed_components: List[Dict] = []

    def add_part(parent: TDF_Label, name: str, shape: TopoDS_Shape, rgb: Tuple[float, float, float], record: bool = False) -> None:
        lbl = st.AddShape(shape, False)
        set_name(lbl, name)
        ct.SetColor(lbl, Quantity_Color(rgb[0], rgb[1], rgb[2], Quantity_TOC_RGB), XCAFDoc_ColorSurf)
        comp = st.AddComponent(parent, lbl, TopLoc_Location())
        set_name(comp, name)
        if record:
            placed_components.append({"name": name, "bbox": bref.shape_bbox(shape)})

    # 1. Wing PCB (100 x 100 x 1.6 mm, matte green/teal soldermask)
    pcb_holes = [
        (77.0, 8.5, 3.2),  # MT2
    ]
    slots_y = [
        (4.0, 76.0, 81.0, 3.2),  # Slotted MT1 for v3.2 & v3.3
    ]
    pcb_shape = make_rounded_plate_with_holes(
        WING_X0, WING_Y0, WING_W, WING_H, WING_R, WING_Z_BOT, WING_Z_TOP, pcb_holes, slots_y
    )
    grp_pcb = st.NewShape()
    set_name(grp_pcb, "Wing_PCB_100x100")
    add_part(grp_pcb, "Wing_PCB_4L_FR4", pcb_shape, (0.08, 0.38, 0.22), record=False)
    st.AddComponent(root, grp_pcb, TopLoc_Location())

    # 2. Mounting Hardware (10 mm M3 standoffs, nylon corner bumpers, 5 mm rubber bench feet)
    grp_hw = st.NewShape()
    set_name(grp_hw, "Wing_Mounting_Hardware")
    gold = (0.85, 0.68, 0.22)
    nylon = (0.82, 0.82, 0.84)
    rubber = (0.14, 0.14, 0.16)
    add_part(grp_hw, "Standoff_MT1_10mm", bref.make_hollow_cyl(4.0, 81.0, WING_Z_TOP, 0.0, 5.5, 3.2), gold)
    add_part(grp_hw, "Standoff_MT2_10mm", bref.make_hollow_cyl(77.0, 8.5, WING_Z_TOP, 0.0, 5.5, 3.2), gold)
    add_part(grp_hw, "Bumper_BL_10mm", bref.make_solid_cyl(4.0, 4.0, WING_Z_TOP, 0.0, 6.0), nylon)
    add_part(grp_hw, "Bumper_TR_10mm", bref.make_solid_cyl(81.0, 81.0, WING_Z_TOP, 0.0, 6.0), nylon)
    foot_coords = [(4.0, 4.0), (94.0, 4.0), (94.0, 94.0), (4.0, 94.0)]
    for idx, (fx, fy) in enumerate(foot_coords, start=1):
        add_part(grp_hw, f"Bench_Foot_{idx}", make_cyl_z(fx, fy, 8.0, WING_Z_BOT - FOOT_H, FOOT_H), rubber)
    st.AddComponent(root, grp_hw, TopLoc_Location())

    # 3. Wing L-Apron Components (F.Cu user I/O & headers + B.Cu low-profile SMD ICs)
    grp_comp = st.NewShape()
    set_name(grp_comp, "Wing_L_Apron_Components")

    black_hdr = (0.15, 0.16, 0.18)
    ic_dark = (0.18, 0.19, 0.21)
    silver = (0.76, 0.78, 0.82)

    # --- Top Apron F.Cu (Y = 85..99 mm, keeping USB-C corridor X=70.2..82.2 clear) ---
    for sub, sh, col in make_sma_tht(4.0, 94.8, WING_Z_TOP, "+Y"):
        add_part(grp_comp, f"J_EXT_GEN_SMA_{sub}", sh, col, record=True)
    for i, tx in enumerate(np.linspace(11.0, 19.0, 4)):
        add_part(grp_comp, f"TP_LOOP_{i+1}", make_cyl_z(float(tx), 96.5, 2.0, WING_Z_TOP, 4.2), gold, record=True)
    add_part(grp_comp, "J_PATCH_MATRIX_6CH", make_box_at(14.5, 89.2, 13.5, 6.5, WING_Z_TOP, 7.5), (0.15, 0.28, 0.55), record=True)
    add_part(grp_comp, "J_ANALOG_IDC_2x16", make_box_at(45.5, 89.8, 45.6, 8.6, WING_Z_TOP, 8.5), black_hdr, record=True)
    add_part(grp_comp, "J_DMM_3POS", make_box_at(45.5, 96.5, 9.0, 3.0, WING_Z_TOP, 6.0), (0.12, 0.45, 0.25), record=True)
    for sub, sh, col in make_tact_btn(58.0, 96.2, WING_Z_TOP):
        add_part(grp_comp, f"SW_STEP_{sub}", sh, col, record=True)
    for sub, sh, col in make_tact_btn(65.0, 96.2, WING_Z_TOP):
        add_part(grp_comp, f"SW_TRIG_{sub}", sh, col, record=True)
    # Top-Right (right of USB-C corridor X=70.2..82.2)
    for sub, sh, col in make_trs_35mm(91.5, 92.2, WING_Z_TOP, "+Y"):
        add_part(grp_comp, f"J_AUDIO_IN_TRS_{sub}", sh, col, record=True)

    # --- Right Apron F.Cu (X = 85..99 mm, Y = -1..85 mm) ---
    for sub, sh, col in make_pot_knob(92.5, 79.5, WING_Z_TOP):
        add_part(grp_comp, f"RV_AUDIO_LVL_{sub}", sh, col, record=True)
    for sub, sh, col in make_pot_knob(92.5, 69.0, WING_Z_TOP):
        add_part(grp_comp, f"RV_DC_SWEEP_{sub}", sh, col, record=True)
    for sub, sh, col in make_pot_knob(92.5, 58.5, WING_Z_TOP):
        add_part(grp_comp, f"RV_IBIAS_{sub}", sh, col, record=True)
    add_part(grp_comp, "SW_VREF_SEL", make_box_at(92.5, 50.0, 9.5, 4.8, WING_Z_TOP, 4.2), black_hdr, record=True)
    add_part(grp_comp, "J_PWR_IDC_2x3", make_box_at(90.5, 41.5, 8.0, 8.5, WING_Z_TOP, 8.5), black_hdr, record=True)
    add_part(grp_comp, "LED_LEVEL_WHT", make_cyl_z(96.5, 43.5, 2.8, WING_Z_TOP, 3.8), (0.95, 0.95, 0.90), record=True)
    add_part(grp_comp, "LED_CLIP_RED", make_cyl_z(96.5, 39.5, 2.8, WING_Z_TOP, 3.8), (0.90, 0.15, 0.15), record=True)
    add_part(grp_comp, "J_ADC_IDC_2x5", make_box_at(90.5, 28.5, 8.0, 15.0, WING_Z_TOP, 8.5), black_hdr, record=True)
    for sub, sh, col in make_sma_tht(94.8, 17.0, WING_Z_TOP, "+X"):
        add_part(grp_comp, f"J_CH1_OUT_SMA_{sub}", sh, col, record=True)
    for sub, sh, col in make_sma_tht(94.8, 9.5, WING_Z_TOP, "+X"):
        add_part(grp_comp, f"J_CH2_OUT_SMA_{sub}", sh, col, record=True)
    for sub, sh, col in make_trs_35mm(92.2, 2.0, WING_Z_TOP, "+X"):
        add_part(grp_comp, f"J_HP_OUT_TRS_{sub}", sh, col, record=True)

    # --- Outer Apron B.Cu Low-Profile SMD ICs (Z = -13.4 .. -11.6 mm, zero EMI shadow!) ---
    add_part(grp_comp, "B_CU_U_CLAMP_ARRAY", make_box_at(32.0, 91.5, 18.0, 4.5, WING_Z_BOT - 1.2, 1.2), ic_dark, record=True)
    add_part(grp_comp, "B_CU_U_LM334_BIAS", make_box_at(14.0, 91.5, 6.0, 5.0, WING_Z_BOT - 1.6, 1.6), ic_dark, record=True)
    add_part(grp_comp, "B_CU_SW_KF_RANGE", make_box_at(55.0, 91.5, 7.0, 3.5, WING_Z_BOT - 1.8, 1.8), black_hdr, record=True)
    add_part(grp_comp, "B_CU_J_USB_WING_5V", make_box_at(91.5, 81.0, 9.0, 7.5, WING_Z_BOT - 3.2, 3.2), silver, record=True)
    add_part(grp_comp, "B_CU_U_LDO_3V3", make_box_at(91.5, 68.0, 4.5, 3.5, WING_Z_BOT - 1.4, 1.4), ic_dark, record=True)
    add_part(grp_comp, "B_CU_U_MCP4922_DAC", make_box_at(91.5, 52.0, 6.0, 9.0, WING_Z_BOT - 1.8, 1.8), ic_dark, record=True)
    add_part(grp_comp, "B_CU_U_QUAD_OPAMP", make_box_at(91.5, 38.0, 6.0, 9.0, WING_Z_BOT - 1.8, 1.8), ic_dark, record=True)
    add_part(grp_comp, "B_CU_U_LED_CLIP_CMP", make_box_at(91.5, 25.0, 5.5, 6.0, WING_Z_BOT - 1.6, 1.6), ic_dark, record=True)

    st.AddComponent(root, grp_comp, TopLoc_Location())
    st.UpdateAssemblies()

    out_wing = SCRIPT_DIR / "wing_layout_draft.step"
    Interface_Static.SetCVal_s("write.step.schema", "AP214")
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    w = STEPCAFControl_Writer()
    w.SetColorMode(True)
    w.SetNameMode(True)
    w.Transfer(root, STEPControl_AsIs)
    w.Write(str(out_wing))
    print(f"[wing] Wrote {out_wing} ({out_wing.stat().st_size / 1024:.1f} KiB)")
    return out_wing, placed_components


def build_stacked_assembly(wing_step: pathlib.Path) -> pathlib.Path:
    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    app.InitDocument(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    def load_into_doc(path: pathlib.Path) -> TDF_Label:
        before = Sequence_TDF_Label()
        st.GetFreeShapes(before)
        n_before = before.Length()
        r = STEPCAFControl_Reader()
        r.SetColorMode(True)
        r.SetNameMode(True)
        r.SetLayerMode(True)
        assert int(r.ReadFile(str(path))) == 1, f"Failed reading {path}"
        assert r.Transfer(doc), f"Failed transfer {path}"
        after = Sequence_TDF_Label()
        st.GetFreeShapes(after)
        assert after.Length() == n_before + 1
        return after.Value(after.Length())

    dev_lbl = load_into_doc(DEVBOARD_STEP)
    wing_lbl = load_into_doc(wing_step)

    root = st.NewShape()
    set_name(root, "ETR_DevBoard_Carrier_Wing_Stack_100x100")
    st.AddComponent(root, dev_lbl, TopLoc_Location())
    st.AddComponent(root, wing_lbl, TopLoc_Location())
    st.UpdateAssemblies()

    out_stack = SCRIPT_DIR / "devboard_carrier_wing_stack.step"
    Interface_Static.SetCVal_s("write.step.schema", "AP214")
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    w = STEPCAFControl_Writer()
    w.SetColorMode(True)
    w.SetNameMode(True)
    w.Transfer(root, STEPControl_AsIs)
    w.Write(str(out_stack))
    print(f"[stack] Wrote {out_stack} ({out_stack.stat().st_size / (1024*1024):.2f} MiB)")
    return out_stack


def verify_stack_clearances(placed_components: List[Dict]) -> None:
    data = json.loads(INTERFACES_JSON.read_text(encoding="utf-8"))
    emi_zones = data["emi_keepout_zones"]

    def overlaps_xy(b: Tuple[float, float, float, float, float, float], x0: float, x1: float, y0: float, y1: float) -> bool:
        return not (b[1] <= x0 or b[0] >= x1 or b[3] <= y0 or b[2] >= y1)

    for c in placed_components:
        nm = c["name"]
        bb = c["bbox"]
        # 1. No active component under Demoboard 85x85 mm footprint (EMI + THT tails)
        assert not overlaps_xy(bb, 0.0, 85.0, 0.0, 85.0), f"{nm} intrudes into Demoboard 85x85 core: {bb}"
        # 2. No component inside EMI keepouts
        for ez in emi_zones:
            kb = ez["keepout_box_bl"]
            assert not overlaps_xy(bb, kb["x_min"], kb["x_max"], kb["y_min"], kb["y_max"]), (
                f"{nm} intrudes into EMI keepout {ez['designator']}"
            )
        # 3. USB-C plug corridor (X=70.2..82.2, Y=85..105, Z>-1.0)
        if overlaps_xy(bb, 70.2, 82.2, 85.0, 105.0):
            assert bb[5] <= -1.0, f"{nm} blocks USB-C plug corridor: {bb}"
        # 4. PMOD insertion corridor (X=11..74, Y=-20..0, Z>0.0)
        if overlaps_xy(bb, 11.0, 74.0, -20.0, 0.0):
            assert bb[5] <= 0.0, f"{nm} blocks PMOD insertion corridor: {bb}"
        # 5. B.Cu components must clear bench surface (Z >= -16.6)
        assert bb[4] >= WING_Z_BOT - FOOT_H + 1.0, f"{nm} too close to bench: {bb}"

    print(f"[verify] PASS! Verified {len(placed_components)} 100x100 Wing components: 0 EMI/THT/USB-C/PMOD/bench collisions.")


def render_stack(stack_step: pathlib.Path, wing_step: pathlib.Path) -> None:
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    stack_meshes = bref.extract_xcaf_meshes(stack_step, linear_deflection=0.08)
    wing_meshes = bref.extract_xcaf_meshes(wing_step, linear_deflection=0.08)

    pv.global_theme.background = "#f8fafc"

    # 1. Stack Top Isometric
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1200))
    bref.add_meshes_to_plotter(pl, stack_meshes)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(175, -105, 118), (48.0, 48.0, -2.0), (0, 0, 1)]
    pl.add_text("Complete Stack: SKY130 Carrier + ETR DevBoard v3.3 + 100x100 Wing (Top Isometric)", position="upper_left", font_size=11, color="#0f172a")
    pl.screenshot(str(RENDERS_DIR / "01_stack_iso_top.png"))
    pl.close()

    # 2. Stack Bottom Isometric (showing B.Cu SMD ICs on outer apron + 5 mm feet)
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1200))
    bref.add_meshes_to_plotter(pl, stack_meshes)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(170, -90, -105), (48.0, 48.0, -8.0), (0, 0, 1)]
    pl.add_text("Complete Stack Bottom View (100x100 Wing B.Cu SMD ICs, 5 mm Bench Feet)", position="upper_left", font_size=11, color="#0f172a")
    pl.screenshot(str(RENDERS_DIR / "02_stack_iso_bottom.png"))
    pl.close()

    # 3. Side Elevation Profiles
    pl = pv.Plotter(off_screen=True, shape=(2, 1), window_size=(1800, 1200))
    pl.subplot(0, 0)
    bref.add_meshes_to_plotter(pl, stack_meshes)
    pl.enable_parallel_projection()
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(49.0, -240, -2.0), (49.0, 49.0, -2.0), (0, 0, 1)]
    pl.camera.parallel_scale = 34
    pl.add_text("Front Elevation (-Y -> +Y) | Feet Z=-16.6 | Wing Z=-11.6..-10.0 | 10mm Standoffs | DevBoard Z=0..1.56 | Carrier Z=6.56..8.11", position="upper_left", font_size=10, color="#0f172a")

    pl.subplot(1, 0)
    bref.add_meshes_to_plotter(pl, stack_meshes)
    pl.enable_parallel_projection()
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(260, 49.0, -2.0), (49.0, 49.0, -2.0), (0, 0, 1)]
    pl.camera.parallel_scale = 34
    pl.add_text("Right Elevation (+X -> -X) | SMAs, TRS Jacks, Pots, IDC Headers, PMOD & USB-C Clearances", position="upper_left", font_size=10, color="#0f172a")
    pl.screenshot(str(RENDERS_DIR / "03_stack_side_profiles.png"))
    pl.close()

    # 4. Hero 2x2 Composite Render (top-right replaced by render_labeled_views.py)
    pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(2000, 1400))
    pl.subplot(0, 0)
    bref.add_meshes_to_plotter(pl, stack_meshes)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(175, -105, 118), (48.0, 48.0, -2.0), (0, 0, 1)]
    pl.add_text("Complete Stack (100x100 Wing + DevBoard + Carrier)", position="upper_left", font_size=11, color="#0f172a")

    pl.subplot(0, 1)
    bref.add_meshes_to_plotter(pl, wing_meshes)
    pts = np.array([[0, 0, -9.8], [85, 0, -9.8], [85, 85, -9.8], [0, 85, -9.8], [0, 0, -9.8]], dtype=float)
    pl.add_lines(pts, color="#38bdf8", width=3, connected=True)
    pl.enable_parallel_projection()
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(49.0, 49.0, 220), (49.0, 49.0, -10.0), (0, 1, 0)]
    pl.camera.parallel_scale = 68
    pl.add_text("100 x 100 mm Wing Top Layout (Z=-10 mm)", position="upper_left", font_size=11, color="#0f172a")

    pl.subplot(1, 0)
    bref.add_meshes_to_plotter(pl, stack_meshes)
    pl.enable_parallel_projection()
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(49.0, -240, -2.0), (49.0, 49.0, -2.0), (0, 0, 1)]
    pl.camera.parallel_scale = 36
    pl.add_text("Front Elevation (-Y -> +Y) | 10 mm Standoffs + 5 mm Feet", position="upper_left", font_size=10, color="#0f172a")

    pl.subplot(1, 1)
    bref.add_meshes_to_plotter(pl, stack_meshes)
    pl.enable_parallel_projection()
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = [(260, 49.0, -2.0), (49.0, 49.0, -2.0), (0, 0, 1)]
    pl.camera.parallel_scale = 36
    pl.add_text("Right Elevation (+X -> -X) | DF12 5 mm + 100x100 Wing", position="upper_left", font_size=10, color="#0f172a")

    pl.screenshot(str(RENDERS_DIR / "stack_render.png"))
    pl.close()

    bref.export_glb(stack_meshes, SCRIPT_DIR / "devboard_carrier_wing_stack.glb")
    print(f"[render] Wrote PNGs in {RENDERS_DIR}")


def main() -> None:
    wing_step, placed = build_wing_step()
    verify_stack_clearances(placed)
    stack_step = build_stacked_assembly(wing_step)
    render_stack(stack_step, wing_step)
    print("[done] 100x100 Wing layout & complete stack built, verified, and rendered.")


if __name__ == "__main__":
    main()
