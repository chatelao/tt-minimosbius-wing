#!/usr/bin/env python3
"""
Generate authoritative, verified 3D CAD reference models of the Tiny Tapeout
ETR DevBoard (v3.3) mated with the SKY130 QFN ASIC Carrier Board
(breakout-sky-qfn v3.2), plus Wing mechanical/EMI design guides.

Coordinate Datum (Invariant Across All Outputs):
  Origin (0, 0, 0) = Bottom-Left outer corner of ETR Demoboard v3.3 B.Cu.
  +X = Right (0 .. 85.000 mm)
  +Y = Up / North (0 .. 85.000 mm, toward J1 USB-C & J13 ANALOG)
  +Z = Up (Demoboard B.Cu = 0.000 mm, F.Cu seating = +1.556 mm)

Outputs in cad/devboard-ref/:
  - etr_devboard_v3p3_with_carrier.step  (AP214 colored hierarchical assembly)
  - etr_devboard_v3p3_wing_guides.step   (Standoffs, bumpers, EMI, keep-outs)
  - etr_devboard_v3p3_with_carrier.glb   (Colored binary glTF for web/preview)
  - renders/01_iso_top.png
  - renders/02_iso_bottom.png
  - renders/03_side_profiles.png
  - renders/04_wing_guides_overlay.png
"""

from __future__ import annotations

import json
import math
import os
import pathlib
import re
import subprocess
import sys
import urllib.request
from typing import Dict, List, Optional, Tuple

import numpy as np
import pyvista as pv
import trimesh

from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Tool
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakeWire,
)
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import (
    BRepPrimAPI_MakeBox,
    BRepPrimAPI_MakeCylinder,
    BRepPrimAPI_MakePrism,
)
from OCP.GC import GC_MakeArcOfCircle
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec
from OCP.Interface import Interface_Static
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Shape
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import (
    XCAFDoc_ColorGen,
    XCAFDoc_ColorSurf,
    XCAFDoc_DocumentTool,
)
from OCP.collections import Sequence_TDF_Label

# ---------------------------------------------------------------------------
# Paths & Pinned Upstream Sources
# ---------------------------------------------------------------------------
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
INTERFACES_JSON = REPO_ROOT / "devboard-desc" / "interfaces.json"
RENDERS_DIR = SCRIPT_DIR / "renders"

SCRATCH_DIR = pathlib.Path("/tmp/tt-devboard-ref-build")
DEMO_DIR = SCRATCH_DIR / "demo"
CARRIER_DIR = SCRATCH_DIR / "carrier"
CUSTOM_3D_DIR = SCRATCH_DIR / "custom_3d"

UPSTREAM_URLS = {
    DEMO_DIR / "tinytapeout-demo.kicad_pcb": (
        "https://raw.githubusercontent.com/TinyTapeout/tt-demo-pcb/293a3e21/tinytapeout-demo.kicad_pcb"
    ),
    CARRIER_DIR / "breakout-sky-qfn.kicad_pcb": (
        "https://raw.githubusercontent.com/TinyTapeout/breakout-pcb/main/breakout-sky-qfn/breakout-sky-qfn.kicad_pcb"
    ),
    DEMO_DIR / "tinytapeout-kicad-libs" / "3dmodels" / "8bitPianoDIP-193-8MS.STEP": (
        "https://raw.githubusercontent.com/TinyTapeout/tinytapeout-kicad-libs/main/3dmodels/8bitPianoDIP-193-8MS.STEP"
    ),
    CUSTOM_3D_DIR / "QFN-80-1EP_10x10mm_P0.4mm_EP3.4x3.4mm.step": (
        "https://raw.githubusercontent.com/sparkfun/SparkFun-KiCad-Libraries/main/3dmodels/Semiconductor-Standard.3dshapes/QFN-80-1EP_10x10mm_P0.4mm_EP3.4x3.4mm.step"
    ),
}

DOCKER_IMAGE = "kicad/kicad:9.0-full"

# Exact mechanical stackup constants (verified against KiCad PCB & DF12 pads)
DEMO_W = 85.000
DEMO_H = 85.000
CARRIER_W = 50.000
CARRIER_H = 50.000
CARRIER_ORIGIN_X_BL = 20.225
CARRIER_ORIGIN_Y_BL = 23.250
DF12_MATING_HEIGHT = 5.000
KICAD_COPPER_MASK_OFFSET = 0.085  # KiCad STEP places F.Cu at +1.556 and B.Cu at -0.085 relative to core [0..1.471]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def ensure_sources() -> None:
    for dest, url in UPSTREAM_URLS.items():
        if not dest.exists() or dest.stat().st_size == 0:
            dest.parent.mkdir(parents=True, exist_ok=True)
            print(f"[fetch] Downloading {url} -> {dest}")
            urllib.request.urlretrieve(url, dest)
        else:
            print(f"[fetch] Cached: {dest} ({dest.stat().st_size} bytes)")


def preprocess_pcbs() -> Tuple[pathlib.Path, pathlib.Path]:
    """Normalize 3D model paths and WRL->STEP references for headless KiCad 9 CLI."""
    demo_src = (DEMO_DIR / "tinytapeout-demo.kicad_pcb").read_text(encoding="utf-8")
    demo_txt = (
        demo_src.replace("${KICAD6_3DMODEL_DIR}/", "/usr/share/kicad/3dmodels/")
        .replace("${KICAD9_3DMODEL_DIR}/", "/usr/share/kicad/3dmodels/")
        .replace(":KICAD9_3DMODEL_DIR:", "/usr/share/kicad/3dmodels/")
        .replace("${KIPRJMOD}/", "/work/demo/")
        .replace(
            "Connector_PinSocket_2.54mm.3dshapes/PinSocket_2x06_P2.54mm_Horizontal.wrl",
            "Connector_PinSocket_2.54mm.3dshapes/PinSocket_2x06_P2.54mm_Horizontal.step",
        )
        .replace(
            "Display_7Segment.3dshapes/KCSC02-106.wrl",
            "Display_7Segment.3dshapes/KCSC02-106.step",
        )
        .replace(
            "/usr/share/kicad/3dmodels/Package_DFN_QFN.3dshapes/QFN-80-1EP_10x10mm_P0.4mm_EP3.4x3.4mm.step",
            "/custom_3d/QFN-80-1EP_10x10mm_P0.4mm_EP3.4x3.4mm.step",
        )
        .replace(
            '(model "/usr/share/kicad/3dmodels/Package_DFN_QFN.3dshapes/QFN-76-1EP_9x9mm_P0.4mm_EP5.81x6.31mm.wrl"',
            '(model "/usr/share/kicad/3dmodels/Package_DFN_QFN.3dshapes/QFN-76-1EP_9x9mm_P0.4mm_EP5.81x6.31mm.wrl"\n\t\t\t(hide yes)',
        )
    )
    demo_pre = DEMO_DIR / "demo_pre.kicad_pcb"
    demo_pre.write_text(demo_txt, encoding="utf-8")

    sky_src = (CARRIER_DIR / "breakout-sky-qfn.kicad_pcb").read_text(encoding="utf-8")
    sky_txt = (
        sky_src.replace("${KICAD6_3DMODEL_DIR}/", "/usr/share/kicad/3dmodels/")
        .replace("${KICAD9_3DMODEL_DIR}/", "/usr/share/kicad/3dmodels/")
        .replace(":KICAD9_3DMODEL_DIR:", "/usr/share/kicad/3dmodels/")
        .replace(
            "Package_DFN_QFN.3dshapes/QFN-64-1EP_9x9mm_P0.5mm_EP4.1x4.1mm.wrl",
            "Package_DFN_QFN.3dshapes/QFN-64-1EP_9x9mm_P0.5mm_EP4.1x4.1mm.step",
        )
    )
    sky_pre = CARRIER_DIR / "sky_pre.kicad_pcb"
    sky_pre.write_text(sky_txt, encoding="utf-8")
    return demo_pre, sky_pre


def run_kicad_step_exports() -> Dict[str, pathlib.Path]:
    """Run all 5 KiCad CLI STEP exports inside kicad/kicad:9.0-full."""
    uid = os.getuid()
    gid = os.getgid()
    exports = {
        "demo_factory": DEMO_DIR / "demo_factory.step",
        "demo_kit_headers": DEMO_DIR / "demo_kit_headers.step",
        "demo_aux_headers": DEMO_DIR / "demo_aux_headers.step",
        "carrier_factory": CARRIER_DIR / "carrier_factory.step",
        "carrier_j2_header": CARRIER_DIR / "carrier_j2_header.step",
    }

    cmds = [
        "kicad-cli pcb export step --no-dnp --subst-models --force -o /work/demo/demo_factory.step /work/demo/demo_pre.kicad_pcb",
        'kicad-cli pcb export step --subst-models --component-filter "J13,J12,J11,J7" --force -o /work/demo/demo_kit_headers.step /work/demo/demo_pre.kicad_pcb',
        'kicad-cli pcb export step --subst-models --component-filter "J8,J4,J6,J9,J10" --force -o /work/demo/demo_aux_headers.step /work/demo/demo_pre.kicad_pcb',
        "kicad-cli pcb export step --no-dnp --subst-models --force -o /work/carrier/carrier_factory.step /work/carrier/sky_pre.kicad_pcb",
        'kicad-cli pcb export step --subst-models --component-filter "J2" --force -o /work/carrier/carrier_j2_header.step /work/carrier/sky_pre.kicad_pcb',
    ]

    full_bash = " && ".join(cmds)
    docker_cmd = [
        "docker",
        "run",
        "--rm",
        "--user",
        f"{uid}:{gid}",
        "-e",
        "HOME=/tmp",
        "-v",
        f"{DEMO_DIR}:/work/demo",
        "-v",
        f"{CARRIER_DIR}:/work/carrier",
        "-v",
        f"{CUSTOM_3D_DIR}:/custom_3d",
        DOCKER_IMAGE,
        "bash",
        "-c",
        full_bash,
    ]
    print("[kicad-cli] Exporting 5 STEP sub-assemblies via Docker...")
    proc = subprocess.run(docker_cmd, capture_output=True, text=True, check=False)
    combined_out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    for line in combined_out.splitlines():
        if "Could not add 3D model" in line or "File not found" in line:
            raise RuntimeError(f"KiCad missing 3D model detected:\n{combined_out}")
    if proc.returncode != 0:
        raise RuntimeError(f"KiCad CLI failed (rc={proc.returncode}):\n{combined_out}")
    for key, p in exports.items():
        if not p.exists() or p.stat().st_size == 0:
            raise RuntimeError(f"Missing expected export {key}: {p}")
        print(f"[kicad-cli]   {key:20s}: {p.stat().st_size / 1024:.1f} KiB")
    return exports


def get_name(lbl: TDF_Label) -> str:
    na = TDataStd_Name()
    if lbl.FindAttribute(TDataStd_Name.GetID_s(), na):
        return na.Get().ToExtString()
    return ""


def set_name(lbl: TDF_Label, name: str) -> None:
    TDataStd_Name.Set_s(lbl, TCollection_ExtendedString(name))


def shape_bbox(sh: TopoDS_Shape) -> Tuple[float, float, float, float, float, float]:
    b = Bnd_Box()
    BRepBndLib.Add_s(sh, b)
    mn, mx = b.CornerMin(), b.CornerMax()
    return (mn.X(), mx.X(), mn.Y(), mx.Y(), mn.Z(), mx.Z())


def find_pcb_bbox(st, asm_lbl: TDF_Label, expected_w: float, expected_h: float) -> Tuple[float, float, float, float, float, float]:
    comps = Sequence_TDF_Label()
    st.GetComponents_s(asm_lbl, comps)
    for i in range(1, comps.Length() + 1):
        c = comps.Value(i)
        sh = st.GetShape_s(c)
        xmin, xmax, ymin, ymax, zmin, zmax = shape_bbox(sh)
        w = xmax - xmin
        h = ymax - ymin
        t = zmax - zmin
        if abs(w - expected_w) < 0.2 and abs(h - expected_h) < 0.2 and 1.0 < t < 2.0:
            return (xmin, xmax, ymin, ymax, zmin, zmax)
    raise RuntimeError(f"Could not locate {expected_w}x{expected_h} mm PCB solid in {get_name(asm_lbl)}")


def build_combined_assembly(exports: Dict[str, pathlib.Path]) -> pathlib.Path:
    """Merge all 5 KiCad STEP exports into a single datum-aligned AP214 STEP assembly."""
    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    app.InitDocument(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    sub_order = [
        ("demo_factory", "Demoboard_v3p3_Factory_PCBA"),
        ("demo_kit_headers", "Demoboard_v3p3_Kit_Headers"),
        ("demo_aux_headers", "Demoboard_v3p3_Aux_DNP_Headers"),
        ("carrier_factory", "Carrier_SKY_QFN_v3p2_PCBA"),
        ("carrier_j2_header", "Carrier_SKY_QFN_J2_Header"),
    ]

    loaded: Dict[str, TDF_Label] = {}
    for key, pretty_name in sub_order:
        before = Sequence_TDF_Label()
        st.GetFreeShapes(before)
        n_before = before.Length()

        reader = STEPCAFControl_Reader()
        reader.SetColorMode(True)
        reader.SetNameMode(True)
        reader.SetLayerMode(True)
        status = reader.ReadFile(str(exports[key]))
        if int(status) != 1:
            raise RuntimeError(f"STEPCAFControl_Reader failed on {exports[key]}")
        if not reader.Transfer(doc):
            raise RuntimeError(f"STEPCAFControl_Reader.Transfer failed on {exports[key]}")

        after = Sequence_TDF_Label()
        st.GetFreeShapes(after)
        if after.Length() != n_before + 1:
            raise RuntimeError(f"Expected 1 new free shape for {key}, got {after.Length() - n_before}")
        lbl = after.Value(after.Length())
        set_name(lbl, pretty_name)
        loaded[key] = lbl

    # Strip duplicate PCB solid from header-only sub-assemblies
    def strip_pcb_solid(asm_lbl: TDF_Label, expected_w: float, expected_h: float) -> None:
        comps = Sequence_TDF_Label()
        st.GetComponents_s(asm_lbl, comps)
        to_remove = []
        for i in range(1, comps.Length() + 1):
            c = comps.Value(i)
            xmin, xmax, ymin, ymax, zmin, zmax = shape_bbox(st.GetShape_s(c))
            if abs((xmax - xmin) - expected_w) < 0.2 and abs((ymax - ymin) - expected_h) < 0.2 and 1.0 < (zmax - zmin) < 2.0:
                to_remove.append(c)
        for c in to_remove:
            st.RemoveComponent(c)

    strip_pcb_solid(loaded["demo_kit_headers"], DEMO_W, DEMO_H)
    strip_pcb_solid(loaded["demo_aux_headers"], DEMO_W, DEMO_H)
    strip_pcb_solid(loaded["carrier_j2_header"], CARRIER_W, CARRIER_H)

    # Measure PCB bounding boxes for exact datum alignment
    dx0, dx1, dy0, dy1, dz0, dz1 = find_pcb_bbox(st, loaded["demo_factory"], DEMO_W, DEMO_H)
    cx0, cx1, cy0, cy1, cz0, cz1 = find_pcb_bbox(st, loaded["carrier_factory"], CARRIER_W, CARRIER_H)

    print(f"[xcaf] Raw Demoboard PCB bbox: X=[{dx0:.3f},{dx1:.3f}] Y=[{dy0:.3f},{dy1:.3f}] Z=[{dz0:.3f},{dz1:.3f}]")
    print(f"[xcaf] Raw Carrier   PCB bbox: X=[{cx0:.3f},{cx1:.3f}] Y=[{cy0:.3f},{cy1:.3f}] Z=[{cz0:.3f},{cz1:.3f}]")

    # Demoboard transform: B.Cu bottom-left at (0, 0, 0)
    tr_demo = gp_Trsf()
    tr_demo.SetTranslation(gp_Vec(-dx0, -dy0, -dz0))
    loc_demo = TopLoc_Location(tr_demo)

    # Carrier transform: B.Cu seating plane at Z = 1.556 + 5.000 = 6.556 mm -> PCB bottom at 6.641 mm
    demo_fcu_seating_z = (dz1 - dz0) + KICAD_COPPER_MASK_OFFSET
    carrier_pcb_z0 = demo_fcu_seating_z + DF12_MATING_HEIGHT + KICAD_COPPER_MASK_OFFSET
    tr_carrier = gp_Trsf()
    tr_carrier.SetTranslation(
        gp_Vec(-cx0 + CARRIER_ORIGIN_X_BL, -cy0 + CARRIER_ORIGIN_Y_BL, -cz0 + carrier_pcb_z0)
    )
    loc_carrier = TopLoc_Location(tr_carrier)

    root = st.NewShape()
    set_name(root, "ETR_DevBoard_v3p3_With_Carrier")

    for key, pretty_name in sub_order:
        loc = loc_demo if key.startswith("demo_") else loc_carrier
        comp = st.AddComponent(root, loaded[key], loc)
        set_name(comp, pretty_name)

    st.UpdateAssemblies()

    out_step = SCRIPT_DIR / "etr_devboard_v3p3_with_carrier.step"
    Interface_Static.SetCVal_s("write.step.schema", "AP214")
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    writer = STEPCAFControl_Writer()
    writer.SetColorMode(True)
    writer.SetNameMode(True)
    writer.SetLayerMode(True)
    if not writer.Transfer(root, STEPControl_AsIs):
        raise RuntimeError("STEPCAFControl_Writer.Transfer failed")
    writer.Write(str(out_step))
    print(f"[xcaf] Wrote {out_step} ({out_step.stat().st_size / (1024*1024):.2f} MiB)")
    return out_step


# ---------------------------------------------------------------------------
# Wing Mechanical & EMI Reference Guides STEP
# ---------------------------------------------------------------------------
def make_rounded_rect_prism(
    x0: float, y0: float, w: float, h: float, r: float, z0: float, z1: float
) -> TopoDS_Shape:
    p1 = gp_Pnt(x0 + r, y0, z0)
    p2 = gp_Pnt(x0 + w - r, y0, z0)
    p3 = gp_Pnt(x0 + w, y0 + r, z0)
    p4 = gp_Pnt(x0 + w, y0 + h - r, z0)
    p5 = gp_Pnt(x0 + w - r, y0 + h, z0)
    p6 = gp_Pnt(x0 + r, y0 + h, z0)
    p7 = gp_Pnt(x0, y0 + h - r, z0)
    p8 = gp_Pnt(x0, y0 + r, z0)

    c_br = gp_Pnt(x0 + w - r, y0 + r, z0)
    c_tr = gp_Pnt(x0 + w - r, y0 + h - r, z0)
    c_tl = gp_Pnt(x0 + r, y0 + h - r, z0)
    c_bl = gp_Pnt(x0 + r, y0 + r, z0)

    def arc(ps: gp_Pnt, center: gp_Pnt, pe: gp_Pnt) -> TopoDS_Shape:
        mid = gp_Pnt(
            center.X() + r * math.cos(math.atan2(ps.Y() - center.Y(), ps.X() - center.X()) + math.pi / 4),
            center.Y() + r * math.sin(math.atan2(ps.Y() - center.Y(), ps.X() - center.X()) + math.pi / 4),
            z0,
        )
        return BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(ps, mid, pe).Value()).Edge()

    wb = BRepBuilderAPI_MakeWire()
    wb.Add(BRepBuilderAPI_MakeEdge(p1, p2).Edge())
    wb.Add(arc(p2, c_br, p3))
    wb.Add(BRepBuilderAPI_MakeEdge(p3, p4).Edge())
    wb.Add(arc(p4, c_tr, p5))
    wb.Add(BRepBuilderAPI_MakeEdge(p5, p6).Edge())
    wb.Add(arc(p6, c_tl, p7))
    wb.Add(BRepBuilderAPI_MakeEdge(p7, p8).Edge())
    wb.Add(arc(p8, c_bl, p1))
    face = BRepBuilderAPI_MakeFace(wb.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(0.0, 0.0, z1 - z0)).Shape()


def make_box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> TopoDS_Shape:
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()


def make_hollow_cyl(cx: float, cy: float, z0: float, z1: float, od: float, id_mm: float) -> TopoDS_Shape:
    ax = gp_Ax2(gp_Pnt(cx, cy, z0), gp_Dir(0, 0, 1))
    outer = BRepPrimAPI_MakeCylinder(ax, od / 2.0, z1 - z0).Shape()
    inner = BRepPrimAPI_MakeCylinder(ax, id_mm / 2.0, z1 - z0).Shape()
    return BRepAlgoAPI_Cut(outer, inner).Shape()


def make_solid_cyl(cx: float, cy: float, z0: float, z1: float, od: float) -> TopoDS_Shape:
    ax = gp_Ax2(gp_Pnt(cx, cy, z0), gp_Dir(0, 0, 1))
    return BRepPrimAPI_MakeCylinder(ax, od / 2.0, z1 - z0).Shape()


def build_wing_guides() -> pathlib.Path:
    data = json.loads(INTERFACES_JSON.read_text(encoding="utf-8"))

    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    app.InitDocument(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

    root = st.NewShape()
    set_name(root, "ETR_DevBoard_v3p3_Wing_Guides")

    def add_group(group_name: str, items: List[Tuple[str, TopoDS_Shape, Tuple[float, float, float]]]) -> None:
        grp = st.NewShape()
        set_name(grp, group_name)
        for item_name, shape, rgb in items:
            lbl = st.AddShape(shape, False)
            set_name(lbl, item_name)
            ct.SetColor(lbl, Quantity_Color(rgb[0], rgb[1], rgb[2], Quantity_TOC_RGB), XCAFDoc_ColorSurf)
            comp = st.AddComponent(grp, lbl, TopLoc_Location())
            set_name(comp, item_name)
        gcomp = st.AddComponent(root, grp, TopLoc_Location())
        set_name(gcomp, group_name)

    # 1. 10 mm M3 Standoffs (MT1 v3.3, MT2, MT1 v3.2 + slot guide)
    mt_v33 = {m["designator"]: m for m in data["mounting_holes"]["v3p3"]}
    mt_v32 = {m["designator"]: m for m in data["mounting_holes"]["v3p2"]}
    gold = (0.85, 0.68, 0.22)
    cyan = (0.10, 0.72, 0.85)
    standoffs = [
        ("MT1_v3p3_Standoff_10mm", make_hollow_cyl(mt_v33["MT1"]["x_bl"], mt_v33["MT1"]["y_bl"], -10.0, 0.0, 5.5, 3.2), gold),
        ("MT2_Standoff_10mm", make_hollow_cyl(mt_v33["MT2"]["x_bl"], mt_v33["MT2"]["y_bl"], -10.0, 0.0, 5.5, 3.2), gold),
        ("MT1_v3p2_Standoff_10mm", make_hollow_cyl(mt_v32["MT1"]["x_bl"], mt_v32["MT1"]["y_bl"], -10.0, 0.0, 5.5, 3.2), cyan),
        (
            "MT1_Wing_Slot_Guide_v3p2_v3p3",
            make_box(
                mt_v33["MT1"]["x_bl"] - 1.6,
                mt_v33["MT1"]["x_bl"] + 1.6,
                mt_v32["MT1"]["y_bl"],
                mt_v33["MT1"]["y_bl"],
                -10.0,
                -8.5,
            ),
            cyan,
        ),
    ]
    add_group("Standoffs_10mm", standoffs)

    # 2. Corner Support Bumpers (unbolted BL & TR corners)
    nylon = (0.78, 0.78, 0.80)
    add_group(
        "Corner_Support_Bumpers",
        [
            ("Support_Bumper_BL", make_solid_cyl(4.0, 4.0, -10.0, 0.0, 6.0), nylon),
            ("Support_Bumper_TR", make_solid_cyl(81.0, 81.0, -10.0, 0.0, 6.0), nylon),
        ],
    )

    # 3. B.Cu THT Solder-Tail & JP2..JP9 Clearance Zone (-3.0 .. 0.0 mm)
    add_group(
        "BCu_Tail_Clearance_Zone",
        [
            ("BCu_Tail_Clearance_3mm", make_rounded_rect_prism(0.0, 0.0, 85.0, 85.0, 3.2, -3.0, 0.0), (0.62, 0.68, 0.78)),
        ],
    )

    # 4. EMI Keep-Out Zones (Z = -10.0 .. -3.2 mm)
    emi_items = []
    for z in data["emi_keepout_zones"]:
        des = z["designator"]
        b = z["keepout_box_bl"]
        if des == "L1":
            col = (0.90, 0.15, 0.15)
        elif des in ("U1", "SW1"):
            col = (0.90, 0.78, 0.15)
        else:
            col = (0.95, 0.48, 0.10)
        emi_items.append((f"EMI_{des}", make_box(b["x_min"], b["x_max"], b["y_min"], b["y_max"], -10.0, -3.2), col))
    add_group("EMI_Keepout_Zones", emi_items)

    # 5. Access & Insertion Corridors (USB-C, PMODs, Breakout Pry Corners)
    green = (0.20, 0.75, 0.35)
    purple = (0.65, 0.30, 0.80)
    pry_tl, pry_br = data["breakout_envelope"]["pry_corners_bl"]
    add_group(
        "Access_Corridors",
        [
            ("USB_C_Plug_Corridor", make_box(70.2, 82.2, 85.0, 105.0, -1.0, 11.0), green),
            ("PMOD_Insertion_Corridor", make_box(11.0, 74.0, -20.0, 0.0, 0.0, 10.5), green),
            ("Breakout_Pry_Corner_TL", make_box(pry_tl[0] - 6.0, pry_tl[0] + 6.0, pry_tl[1] - 6.0, pry_tl[1] + 6.0, 1.561, 12.0), purple),
            ("Breakout_Pry_Corner_BR", make_box(pry_br[0] - 6.0, pry_br[0] + 6.0, pry_br[1] - 6.0, pry_br[1] + 6.0, 1.561, 12.0), purple),
        ],
    )

    # 6. v3.2 Outline & J14 ANALOG Reference
    j14_v32 = data["connectors"]["v3p2"]["J14"]
    j14_xs = [p["x_bl"] for p in j14_v32["pins"]]
    j14_ys = [p["y_bl"] for p in j14_v32["pins"]]
    add_group(
        "V3p2_Outline_Reference",
        [
            ("V3p2_Top_Edge_80mm", make_box(0.0, 85.0, 79.5, 80.0, 0.0, 1.561), cyan),
            ("V3p2_J14_ANALOG_Box", make_box(min(j14_xs) - 1.3, max(j14_xs) + 1.3, min(j14_ys) - 1.3, max(j14_ys) + 1.3, 1.561, 10.0), cyan),
        ],
    )

    st.UpdateAssemblies()

    out_step = SCRIPT_DIR / "etr_devboard_v3p3_wing_guides.step"
    Interface_Static.SetCVal_s("write.step.schema", "AP214")
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    writer = STEPCAFControl_Writer()
    writer.SetColorMode(True)
    writer.SetNameMode(True)
    writer.Transfer(doc, STEPControl_AsIs)
    writer.Write(str(out_step))
    print(f"[guides] Wrote {out_step} ({out_step.stat().st_size / 1024:.1f} KiB)")
    return out_step


# ---------------------------------------------------------------------------
# Triangulation, Color Resolution & Binary glTF / PyVista Export
# ---------------------------------------------------------------------------
def default_color_for_name(name: str, subasm: str) -> Tuple[int, int, int, int]:
    u = name.upper()
    if name.startswith("=>") or "PCB" in u:
        return (18, 119, 189, 255) if "Demoboard" in subasm else (198, 69, 73, 255)
    if u.startswith(("C", "R", "L", "F")):
        return (160, 130, 95, 255) if u.startswith("C") else (45, 48, 54, 255)
    if u.startswith("D"):
        return (40, 40, 45, 255)
    if u.startswith("U4") and "Demoboard" in subasm:
        return (50, 52, 56, 255)
    if u.startswith(("U", "Y")):
        return (36, 38, 42, 255)
    if u.startswith("SW"):
        return (55, 58, 64, 255)
    if u == "J1" and "Demoboard" in subasm:
        return (185, 190, 198, 255)
    if u.startswith("J"):
        return (42, 44, 48, 255)
    return (140, 145, 152, 255)


def extract_xcaf_meshes(
    step_path: pathlib.Path, linear_deflection: float = 0.08
) -> List[Dict]:
    """Read an XCAF STEP file and return triangulated colored mesh entries."""
    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    app.InitDocument(doc)
    reader = STEPCAFControl_Reader()
    reader.SetColorMode(True)
    reader.SetNameMode(True)
    reader.SetLayerMode(True)
    reader.ReadFile(str(step_path))
    reader.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

    meshes: List[Dict] = []

    def walk(lbl: TDF_Label, parent_loc: TopLoc_Location, subasm_name: str, depth: int = 0) -> None:
        ref = lbl
        if st.IsReference_s(lbl):
            tmp = TDF_Label()
            if st.GetReferredShape_s(lbl, tmp):
                ref = tmp
        loc = parent_loc.Multiplied(st.GetLocation_s(lbl)) if depth > 0 else parent_loc
        nm = get_name(lbl) or get_name(ref) or "part"
        cur_sub = nm if depth == 1 else subasm_name

        if st.IsAssembly_s(ref):
            comps = Sequence_TDF_Label()
            st.GetComponents_s(ref, comps)
            for i in range(1, comps.Length() + 1):
                walk(comps.Value(i), loc, cur_sub, depth + 1)
            return

        sh = st.GetShape_s(ref)
        if sh.IsNull():
            return
        sh_loc = sh.Located(loc)
        BRepMesh_IncrementalMesh(sh_loc, linear_deflection, False, 0.35, True)

        # Resolve label-level color if present
        lbl_rgb: Optional[Tuple[int, int, int, int]] = None
        qcol = Quantity_Color()
        for ctype in (XCAFDoc_ColorSurf, XCAFDoc_ColorGen):
            if ct.GetColor_s(ref, ctype, qcol) or ct.GetColor_s(lbl, ctype, qcol):
                lbl_rgb = (
                    int(round(qcol.Red() * 255)),
                    int(round(qcol.Green() * 255)),
                    int(round(qcol.Blue() * 255)),
                    255,
                )
                break
        if lbl_rgb is None:
            lbl_rgb = default_color_for_name(nm, cur_sub)

        verts: List[List[float]] = []
        faces: List[List[int]] = []
        fcolors: List[Tuple[int, int, int, int]] = []
        v_offset = 0

        exp = TopExp_Explorer(sh_loc, TopAbs_FACE)
        while exp.More():
            face = TopoDS.Face(exp.Current())
            floc = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(face, floc)
            if tri is not None and tri.NbTriangles() > 0:
                f_rgb = lbl_rgb
                fq = Quantity_Color()
                for ctype in (XCAFDoc_ColorSurf, XCAFDoc_ColorGen):
                    if ct.GetColor(face, ctype, fq):
                        f_rgb = (
                            int(round(fq.Red() * 255)),
                            int(round(fq.Green() * 255)),
                            int(round(fq.Blue() * 255)),
                            255,
                        )
                        break

                trsf = floc.Transformation()
                nb_nodes = tri.NbNodes()
                for ni in range(1, nb_nodes + 1):
                    pt = tri.Node(ni).Transformed(trsf)
                    verts.append([pt.X(), pt.Y(), pt.Z()])

                reversed_ori = int(face.Orientation()) == 1
                for ti in range(1, tri.NbTriangles() + 1):
                    n1, n2, n3 = tri.Triangle(ti).Get()
                    if reversed_ori:
                        faces.append([v_offset + n1 - 1, v_offset + n3 - 1, v_offset + n2 - 1])
                    else:
                        faces.append([v_offset + n1 - 1, v_offset + n2 - 1, v_offset + n3 - 1])
                    fcolors.append(f_rgb)

                v_offset += nb_nodes
            exp.Next()

        if faces:
            meshes.append(
                {
                    "name": nm,
                    "subasm": cur_sub,
                    "vertices": np.asarray(verts, dtype=np.float32),
                    "faces": np.asarray(faces, dtype=np.int32),
                    "face_colors": np.asarray(fcolors, dtype=np.uint8),
                    "rgba": lbl_rgb,
                }
            )

    free = Sequence_TDF_Label()
    st.GetFreeShapes(free)
    for i in range(1, free.Length() + 1):
        walk(free.Value(i), TopLoc_Location(), "", 0)
    return meshes


def export_glb(meshes: List[Dict], out_glb: pathlib.Path) -> None:
    scene = trimesh.Scene()
    for idx, m in enumerate(meshes):
        tm = trimesh.Trimesh(
            vertices=m["vertices"],
            faces=m["faces"],
            face_colors=m["face_colors"],
            process=False,
        )
        node_name = f"{m['subasm']}__{m['name']}__{idx}"
        scene.add_geometry(tm, node_name=node_name, geom_name=node_name)
    scene.export(str(out_glb))
    print(f"[glb]  Wrote {out_glb} ({out_glb.stat().st_size / (1024*1024):.2f} MiB)")


# ---------------------------------------------------------------------------
# Automated Round-Trip Geometric Verification
# ---------------------------------------------------------------------------
def verify_step_outputs(asm_step: pathlib.Path, guides_step: pathlib.Path) -> Dict:
    print("[verify] Running round-trip OpenCascade geometric assertions...")
    app = XCAFApp_Application.GetApplication_s()
    doc = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    app.InitDocument(doc)
    reader = STEPCAFControl_Reader()
    reader.SetColorMode(True)
    reader.SetNameMode(True)
    if int(reader.ReadFile(str(asm_step))) != 1 or not reader.Transfer(doc):
        raise AssertionError(f"Failed to re-read {asm_step}")

    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    free = Sequence_TDF_Label()
    st.GetFreeShapes(free)
    assert free.Length() == 1, f"Expected 1 root free shape, got {free.Length()}"
    root = free.Value(1)
    assert get_name(root) == "ETR_DevBoard_v3p3_With_Carrier", f"Unexpected root name: {get_name(root)}"

    sub_map: Dict[str, TDF_Label] = {}
    sub_comps = Sequence_TDF_Label()
    st.GetComponents_s(root, sub_comps)
    assert sub_comps.Length() == 5, f"Expected 5 sub-assemblies, got {sub_comps.Length()}"
    for i in range(1, sub_comps.Length() + 1):
        c = sub_comps.Value(i)
        sub_map[get_name(c)] = c

    def get_parts(sub_name: str) -> List[Tuple[str, Tuple[float, float, float, float, float, float], TopoDS_Shape]]:
        c = sub_map[sub_name]
        loc = st.GetLocation_s(c)
        ref = c
        tmp = TDF_Label()
        if st.GetReferredShape_s(c, tmp):
            ref = tmp
        parts = Sequence_TDF_Label()
        st.GetComponents_s(ref, parts)
        out = []
        for i in range(1, parts.Length() + 1):
            p = parts.Value(i)
            sh = st.GetShape_s(p).Moved(loc)
            out.append((get_name(p), shape_bbox(sh), sh))
        return out

    demo_parts = get_parts("Demoboard_v3p3_Factory_PCBA")
    kit_parts = get_parts("Demoboard_v3p3_Kit_Headers")
    aux_parts = get_parts("Demoboard_v3p3_Aux_DNP_Headers")
    car_parts = get_parts("Carrier_SKY_QFN_v3p2_PCBA")
    j2_parts = get_parts("Carrier_SKY_QFN_J2_Header")

    # 1. Verify Demoboard PCB bounds
    demo_pcbs = [p for p in demo_parts if abs((p[1][1] - p[1][0]) - 85.0) < 0.2 and abs((p[1][3] - p[1][2]) - 85.0) < 0.2]
    assert len(demo_pcbs) == 1, "Demoboard PCB solid not found"
    dbb = demo_pcbs[0][1]
    assert abs(dbb[0] - 0.0) < 0.05 and abs(dbb[1] - 85.0) < 0.05, f"Demo X bad: {dbb}"
    assert abs(dbb[2] - 0.0) < 0.05 and abs(dbb[3] - 85.0) < 0.05, f"Demo Y bad: {dbb}"
    assert abs(dbb[4] - 0.0) < 0.05 and 1.40 < dbb[5] < 1.65, f"Demo Z bad: {dbb}"

    # 2. Verify Carrier PCB bounds
    car_pcbs = [p for p in car_parts if abs((p[1][1] - p[1][0]) - 50.0) < 0.2 and abs((p[1][3] - p[1][2]) - 50.0) < 0.2]
    assert len(car_pcbs) == 1, "Carrier PCB solid not found"
    cbb = car_pcbs[0][1]
    assert abs(cbb[0] - 20.225) < 0.05 and abs(cbb[1] - 70.225) < 0.05, f"Carrier X bad: {cbb}"
    assert abs(cbb[2] - 23.250) < 0.05 and abs(cbb[3] - 73.250) < 0.05, f"Carrier Y bad: {cbb}"
    assert abs(cbb[4] - 6.641) < 0.05 and abs(cbb[5] - 8.112) < 0.05, f"Carrier Z bad: {cbb}"

    # 3. Verify MT1 (4.0, 81.0) & MT2 (77.0, 8.5) M3 cylindrical faces in Demoboard PCB solid
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder

    found_mt1 = False
    found_mt2 = False
    exp = TopExp_Explorer(demo_pcbs[0][2], TopAbs_FACE)
    while exp.More():
        surf = BRepAdaptor_Surface(TopoDS.Face(exp.Current()))
        if surf.GetType() == GeomAbs_Cylinder:
            cyl = surf.Cylinder()
            r = cyl.Radius()
            loc_pt = cyl.Location()
            if abs(r - 1.6) < 0.05:
                if abs(loc_pt.X() - 4.0) < 0.05 and abs(loc_pt.Y() - 81.0) < 0.05:
                    found_mt1 = True
                if abs(loc_pt.X() - 77.0) < 0.05 and abs(loc_pt.Y() - 8.5) < 0.05:
                    found_mt2 = True
        exp.Next()
    assert found_mt1 and found_mt2, f"Missing MT1 ({found_mt1}) or MT2 ({found_mt2}) M3 holes in PCB"

    # 4. Verify DF12 mating engagement (Demoboard J5 vs Carrier J1/J3)
    j5_boxes = sorted([p[1] for p in demo_parts if p[0] == "J5"], key=lambda b: b[0])
    j1_box = [p[1] for p in car_parts if p[0] == "J1"][0]
    j3_box = [p[1] for p in car_parts if p[0] == "J3"][0]
    assert len(j5_boxes) == 2, f"Expected 2 J5 DF12 plugs, got {len(j5_boxes)}"

    for plug, rec, label in [(j5_boxes[0], j1_box, "Left-60p"), (j5_boxes[1], j3_box, "Right-50p")]:
        px = 0.5 * (plug[0] + plug[1])
        py = 0.5 * (plug[2] + plug[3])
        rx = 0.5 * (rec[0] + rec[1])
        ry = 0.5 * (rec[2] + rec[3])
        dxy = math.hypot(px - rx, py - ry)
        print(f"[verify]   DF12 {label:9s}: plug=({px:.3f},{py:.3f}) Z=[{plug[4]:.3f},{plug[5]:.3f}] | rec=({rx:.3f},{ry:.3f}) Z=[{rec[4]:.3f},{rec[5]:.3f}] | dXY={dxy:.3f}mm")
        assert dxy < 0.30, f"DF12 {label} XY mismatch {dxy:.3f} mm"
        assert plug[4] >= 1.50 and rec[5] <= 6.65, f"DF12 {label} Z out of stackup"

    # 5. Key components presence & overall Z stats
    all_factory_names = {p[0] for p in demo_parts}
    for req in ("J1", "J5", "J14", "J15", "J16", "SW1", "SW2", "SW3", "SW4", "U1", "U4", "U6", "U7", "L1", "Y1"):
        assert req in all_factory_names, f"Missing Demoboard component: {req}"
    assert {p[0] for p in kit_parts} == {"J13", "J12", "J11", "J7"}
    assert {p[0] for p in aux_parts} == {"J8", "J4", "J6", "J9", "J10"}
    assert "U4" in {p[0] for p in car_parts}
    assert {p[0] for p in j2_parts} == {"J2"}

    # Overall bounds
    all_boxes = [p[1] for p in demo_parts + kit_parts + aux_parts + car_parts + j2_parts]
    no_j2_boxes = [p[1] for p in demo_parts + kit_parts + aux_parts + car_parts]
    z_min_all = min(b[4] for b in all_boxes)
    z_max_all = max(b[5] for b in all_boxes)
    z_max_no_j2 = max(b[5] for b in no_j2_boxes)

    # 6. Verify guides STEP reads back cleanly
    doc_g = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    app.InitDocument(doc_g)
    rg = STEPCAFControl_Reader()
    rg.SetColorMode(True)
    rg.SetNameMode(True)
    assert int(rg.ReadFile(str(guides_step))) == 1 and rg.Transfer(doc_g)

    stats = {
        "demo_pcb": dbb,
        "carrier_pcb": cbb,
        "z_min_tht": z_min_all,
        "z_max_with_j2": z_max_all,
        "z_max_no_j2": z_max_no_j2,
        "x_span": (min(b[0] for b in all_boxes), max(b[1] for b in all_boxes)),
        "y_span": (min(b[2] for b in all_boxes), max(b[3] for b in all_boxes)),
    }
    print(f"[verify] PASS! Overall X=[{stats['x_span'][0]:.2f},{stats['x_span'][1]:.2f}], Y=[{stats['y_span'][0]:.2f},{stats['y_span'][1]:.2f}], Z=[{z_min_all:.3f},{z_max_all:.3f}] (no J2: {z_max_no_j2:.3f})")
    return stats


# ---------------------------------------------------------------------------
# Headless Multi-Angle Verification Renders
# ---------------------------------------------------------------------------
def add_meshes_to_plotter(pl: pv.Plotter, meshes: List[Dict], opacity: float = 1.0) -> None:
    for m in meshes:
        verts = m["vertices"]
        faces = m["faces"]
        pv_faces = np.hstack([np.full((faces.shape[0], 1), 3, dtype=np.int32), faces]).ravel()
        pd = pv.PolyData(verts, pv_faces)
        rgb = m["face_colors"][:, :3]
        pd.cell_data["RGB"] = rgb
        pl.add_mesh(
            pd,
            scalars="RGB",
            rgb=True,
            smooth_shading=False,
            opacity=opacity,
            show_edges=False,
        )


def render_views(asm_meshes: List[Dict], guide_meshes: List[Dict], stats: Dict) -> None:
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    pv.global_theme.background = "white"

    # 1. Top-front isometric
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1200))
    add_meshes_to_plotter(pl, asm_meshes)
    pl.camera_position = [(145, -75, 115), (42.5, 42.5, 4.0), (0, 0, 1)]
    pl.add_text("ETR Demoboard v3.3 + SKY130 QFN Carrier (Top Isometric)", position="upper_left", font_size=12, color="black")
    pl.screenshot(str(RENDERS_DIR / "01_iso_top.png"))
    pl.close()

    # 2. Bottom-up isometric
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1200))
    add_meshes_to_plotter(pl, asm_meshes)
    pl.camera_position = [(140, -65, -95), (42.5, 42.5, -1.0), (0, 0, 1)]
    pl.add_text("Bottom View (B.Cu, MT1/MT2, PMODs, THT Solder Tails)", position="upper_left", font_size=12, color="black")
    pl.screenshot(str(RENDERS_DIR / "02_iso_bottom.png"))
    pl.close()

    # 3. Orthographic Front (-Y) and Right (+X) side profiles
    pl = pv.Plotter(off_screen=True, shape=(2, 1), window_size=(1600, 1200))
    pl.subplot(0, 0)
    add_meshes_to_plotter(pl, asm_meshes)
    pl.enable_parallel_projection()
    pl.camera_position = [(42.5, -200, 5.0), (42.5, 42.5, 5.0), (0, 0, 1)]
    pl.camera.parallel_scale = 26
    pl.add_text(
        f"Front Elevation (-Y -> +Y) | B.Cu Z=0.000 | F.Cu Z=1.556 | Carrier B.Cu Z=6.556 | THT min={stats['z_min_tht']:.2f}mm",
        position="upper_left",
        font_size=10,
        color="black",
    )

    pl.subplot(1, 0)
    add_meshes_to_plotter(pl, asm_meshes)
    pl.enable_parallel_projection()
    pl.camera_position = [(250, 42.5, 5.0), (42.5, 42.5, 5.0), (0, 0, 1)]
    pl.camera.parallel_scale = 26
    pl.add_text(
        f"Right Elevation (+X -> -X) | DF12 5.00mm stack | Max Z={stats['z_max_with_j2']:.2f}mm (no J2: {stats['z_max_no_j2']:.2f}mm)",
        position="upper_left",
        font_size=10,
        color="black",
    )
    pl.screenshot(str(RENDERS_DIR / "03_side_profiles.png"))
    pl.close()

    # 4. Wing Guides Overlay
    pl = pv.Plotter(off_screen=True, window_size=(1600, 1200))
    add_meshes_to_plotter(pl, asm_meshes, opacity=1.0)
    add_meshes_to_plotter(pl, guide_meshes, opacity=0.45)
    pl.camera_position = [(160, -85, 80), (42.5, 42.5, -2.0), (0, 0, 1)]
    pl.add_text("DevBoard + Carrier with Wing Design Guides (10mm Standoffs, EMI Keep-Outs, Access Corridors)", position="upper_left", font_size=11, color="black")
    pl.screenshot(str(RENDERS_DIR / "04_wing_guides_overlay.png"))
    pl.close()
    print(f"[render] Wrote 4 PNGs in {RENDERS_DIR}")


def main() -> None:
    ensure_sources()
    preprocess_pcbs()
    exports = run_kicad_step_exports()
    asm_step = build_combined_assembly(exports)
    guides_step = build_wing_guides()
    stats = verify_step_outputs(asm_step, guides_step)

    print("[mesh] Triangulating assembly for .glb and renders...")
    asm_meshes = extract_xcaf_meshes(asm_step, linear_deflection=0.08)
    guide_meshes = extract_xcaf_meshes(guides_step, linear_deflection=0.15)
    export_glb(asm_meshes, SCRIPT_DIR / "etr_devboard_v3p3_with_carrier.glb")
    render_views(asm_meshes, guide_meshes, stats)
    print("[done] All reference CAD artifacts built and verified.")


if __name__ == "__main__":
    main()
