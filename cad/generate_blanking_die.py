"""Parametric Blanking Die-Set CAD Generator & Binary glTF 2.0 (.glb) Exporter.

Zero external runtime dependencies (Python 3 stdlib only).
Produces named PBR-shaded meshes matching Stamping Expert blanking.v1.0.0
parametric geometry, plus a deterministic mating-clearance interference check.

Illustrative prototype geometry only — NOT certified tooling CAD.
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Dict, List, Tuple


DEFAULT_PARAMS: Dict[str, float] = {
    "sheet_thickness_mm": 1.40,
    "uts_mpa": 980.0,
    "clearance_pct_per_side": 12.0,
    "punch_width_mm": 120.0,
    "punch_depth_mm": 80.0,
    "punch_height_mm": 54.0,
    "bolster_width_mm": 280.0,
    "bolster_depth_mm": 160.0,
    "guide_post_radius_mm": 10.0,
}


def check_die_interference(params: Dict[str, float] | None = None) -> Dict[str, object]:
    """Deterministic mating-clearance & interference evaluator.

    Perturbing punch_width_mm upward or clearance_pct_per_side <= 0 catches
    die-cavity collision, guide-post encroachment, and AHSS window excursions.
    """
    p = {**DEFAULT_PARAMS, **(params or {})}
    t = p["sheet_thickness_mm"]
    uts = p["uts_mpa"]
    clr_pct = p["clearance_pct_per_side"]
    clr_mm = t * (clr_pct / 100.0)
    punch_w = p["punch_width_mm"]
    die_cavity_w = punch_w + 2.0 * clr_mm
    # Optional explicit override to simulate a perturbed mating cavity
    if "die_cavity_width_mm" in p:
        die_cavity_w = p["die_cavity_width_mm"]
        clr_mm = (die_cavity_w - punch_w) / 2.0
        clr_pct = (clr_mm / t) * 100.0 if t > 0 else -100.0

    findings: List[Dict[str, str]] = []
    status = "PASS"

    if die_cavity_w <= punch_w:
        status = "CRITICAL_INTERFERENCE"
        findings.append({
            "code": "punch_die_collision",
            "severity": "CRITICAL_BLOCK",
            "detail": f"Punch width {punch_w:.2f} mm >= die cavity {die_cavity_w:.2f} mm (clearance {clr_mm:.3f} mm/side).",
        })
    else:
        c_min = 10.0 if uts >= 780.0 else 6.0
        c_max = 15.0 if uts >= 780.0 else 10.0
        if clr_pct < c_min:
            status = "REVIEW_REQUIRED"
            findings.append({
                "code": "under_clearance",
                "severity": "REVIEW_REQUIRED",
                "detail": f"Clearance {clr_pct:.1f}%/side below {c_min:.1f}% AHSS/steel window.",
            })
        elif clr_pct > c_max:
            status = "REVIEW_REQUIRED"
            findings.append({
                "code": "over_clearance",
                "severity": "REVIEW_REQUIRED",
                "detail": f"Clearance {clr_pct:.1f}%/side exceeds {c_max:.1f}% window (burr growth risk).",
            })

    guide_post_span_x = p["bolster_width_mm"] - 2.0 * 24.0
    max_ram_width = guide_post_span_x - 2.0 * p["guide_post_radius_mm"] - 6.0
    ram_width = min(p["bolster_width_mm"] * 0.70, 196.0)
    if ram_width >= guide_post_span_x - 2.0 * p["guide_post_radius_mm"]:
        status = "CRITICAL_INTERFERENCE"
        findings.append({
            "code": "guide_post_interference",
            "severity": "CRITICAL_BLOCK",
            "detail": f"Ram width {ram_width:.1f} mm encroaches guide-post clearance envelope {max_ram_width:.1f} mm.",
        })

    return {
        "status": status,
        "clearance_mm_per_side": round(clr_mm, 4),
        "clearance_pct_per_side": round(clr_pct, 2),
        "punch_width_mm": round(punch_w, 2),
        "die_cavity_width_mm": round(die_cavity_w, 3),
        "findings": findings,
        "illustrative_only": True,
    }


def _make_box(cx: float, cy: float, cz: float, wx: float, wy: float, wz: float) -> Tuple[List[float], List[float], List[int]]:
    """Create unit-centered box mesh (positions, normals, triangle indices)."""
    hx, hy, hz = wx / 2.0, wy / 2.0, wz / 2.0
    faces = [
        # (normal, 4 corners CCW)
        ((0, 0, 1),  [(-hx,-hy, hz), ( hx,-hy, hz), ( hx, hy, hz), (-hx, hy, hz)]),
        ((0, 0,-1),  [( hx,-hy,-hz), (-hx,-hy,-hz), (-hx, hy,-hz), ( hx, hy,-hz)]),
        ((1, 0, 0),  [( hx,-hy, hz), ( hx,-hy,-hz), ( hx, hy,-hz), ( hx, hy, hz)]),
        ((-1,0, 0),  [(-hx,-hy,-hz), (-hx,-hy, hz), (-hx, hy, hz), (-hx, hy,-hz)]),
        ((0, 1, 0),  [(-hx, hy, hz), ( hx, hy, hz), ( hx, hy,-hz), (-hx, hy,-hz)]),
        ((0,-1, 0),  [(-hx,-hy,-hz), ( hx,-hy,-hz), ( hx,-hy, hz), (-hx,-hy, hz)]),
    ]
    pos: List[float] = []
    nrm: List[float] = []
    idx: List[int] = []
    for fi, (n, corners) in enumerate(faces):
        base = fi * 4
        for x, y, z in corners:
            pos.extend([cx + x, cy + y, cz + z])
            nrm.extend(n)
        idx.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return pos, nrm, idx


def _make_cylinder_y(cx: float, y0: float, y1: float, cz: float, r: float, segs: int = 16) -> Tuple[List[float], List[float], List[int]]:
    """Create vertical cylinder along Y axis."""
    pos: List[float] = []
    nrm: List[float] = []
    idx: List[int] = []
    for i in range(segs):
        a0 = (2.0 * math.pi * i) / segs
        a1 = (2.0 * math.pi * (i + 1)) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        base = len(pos) // 3
        pos.extend([
            cx + r * c0, y0, cz + r * s0,
            cx + r * c1, y0, cz + r * s1,
            cx + r * c1, y1, cz + r * s1,
            cx + r * c0, y1, cz + r * s0,
        ])
        nrm.extend([c0, 0, s0, c1, 0, s1, c1, 0, s1, c0, 0, s0])
        idx.extend([base, base + 2, base + 1, base, base + 3, base + 2])
    return pos, nrm, idx


def build_blanking_die_glb(output_path: Path, params: Dict[str, float] | None = None) -> Dict[str, object]:
    """Generate a valid binary glTF 2.0 (.glb) blanking die assembly."""
    p = {**DEFAULT_PARAMS, **(params or {})}
    interference = check_die_interference(p)
    s = 0.01  # mm -> scene meters-ish scale (100 mm = 1.0 unit)

    bw = p["bolster_width_mm"] * s
    bd = p["bolster_depth_mm"] * s
    pw = p["punch_width_mm"] * s
    pd = p["punch_depth_mm"] * s
    clr = max(0.02, p["sheet_thickness_mm"] * (p["clearance_pct_per_side"] / 100.0) * s * 6.0)
    shoe_w = (bw - pw - 2.0 * clr) / 2.0
    gp_r = p["guide_post_radius_mm"] * s
    gp_x = bw / 2.0 - 0.24
    gp_z = bd / 2.0 - 0.24

    parts = [
        ("Lower_Bolster", _make_box(0.0, 0.14, 0.0, bw, 0.28, bd), [0.16, 0.20, 0.27, 1.0], 0.85, 0.35),
        ("Lower_Die_Shoe_L", _make_box(-(pw / 2.0 + clr + shoe_w / 2.0), 0.48, 0.0, shoe_w, 0.40, bd * 0.78), [0.24, 0.31, 0.42, 1.0], 0.80, 0.32),
        ("Lower_Die_Shoe_R", _make_box(+(pw / 2.0 + clr + shoe_w / 2.0), 0.48, 0.0, shoe_w, 0.40, bd * 0.78), [0.24, 0.31, 0.42, 1.0], 0.80, 0.32),
        ("DP980_Strip", _make_box(0.0, 0.71, 0.0, bw * 1.25, 0.055, pd * 1.05), [0.78, 0.84, 0.90, 1.0], 0.92, 0.22),
        ("Punch_Block", _make_box(0.0, 1.15, 0.0, pw, 0.54, pd), [0.22, 0.74, 0.97, 1.0], 0.75, 0.28),
        ("Upper_Ram", _make_box(0.0, 1.60, 0.0, bw * 0.70, 0.36, bd * 0.78), [0.15, 0.22, 0.32, 1.0], 0.82, 0.38),
        ("Upper_Ram_Trim", _make_box(0.0, 1.44, 0.0, bw * 0.71, 0.05, bd * 0.79), [0.96, 0.62, 0.04, 1.0], 0.45, 0.40),
        ("Guide_Post_FL", _make_cylinder_y(-gp_x, 0.28, 1.92,  gp_z, gp_r), [0.85, 0.88, 0.92, 1.0], 0.95, 0.16),
        ("Guide_Post_FR", _make_cylinder_y( gp_x, 0.28, 1.92,  gp_z, gp_r), [0.85, 0.88, 0.92, 1.0], 0.95, 0.16),
        ("Guide_Post_BL", _make_cylinder_y(-gp_x, 0.28, 1.92, -gp_z, gp_r), [0.85, 0.88, 0.92, 1.0], 0.95, 0.16),
        ("Guide_Post_BR", _make_cylinder_y( gp_x, 0.28, 1.92, -gp_z, gp_r), [0.85, 0.88, 0.92, 1.0], 0.95, 0.16),
        ("Upper_Crown", _make_box(0.0, 2.02, 0.0, bw, 0.24, bd), [0.12, 0.16, 0.23, 1.0], 0.85, 0.36),
    ]

    bin_buf = bytearray()
    buffer_views: List[Dict[str, object]] = []
    accessors: List[Dict[str, object]] = []
    materials: List[Dict[str, object]] = []
    meshes: List[Dict[str, object]] = []
    nodes: List[Dict[str, object]] = []

    def _pad4(b: bytearray) -> None:
        while len(b) % 4 != 0:
            b.append(0)

    for mi, (name, (pos, nrm, idx), rgba, metallic, roughness) in enumerate(parts):
        # Position accessor
        p_off = len(bin_buf)
        bin_buf.extend(struct.pack(f"<{len(pos)}f", *pos))
        _pad4(bin_buf)
        p_bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": p_off, "byteLength": len(pos) * 4, "target": 34962})
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        p_acc = len(accessors)
        accessors.append({
            "bufferView": p_bv, "componentType": 5126, "count": len(pos) // 3, "type": "VEC3",
            "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)],
        })

        # Normal accessor
        n_off = len(bin_buf)
        bin_buf.extend(struct.pack(f"<{len(nrm)}f", *nrm))
        _pad4(bin_buf)
        n_bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": n_off, "byteLength": len(nrm) * 4, "target": 34962})
        n_acc = len(accessors)
        accessors.append({"bufferView": n_bv, "componentType": 5126, "count": len(nrm) // 3, "type": "VEC3"})

        # Index accessor (UNSIGNED_SHORT)
        i_off = len(bin_buf)
        bin_buf.extend(struct.pack(f"<{len(idx)}H", *idx))
        _pad4(bin_buf)
        i_bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": i_off, "byteLength": len(idx) * 2, "target": 34963})
        i_acc = len(accessors)
        accessors.append({"bufferView": i_bv, "componentType": 5123, "count": len(idx), "type": "SCALAR"})

        materials.append({
            "name": f"{name}_Mat",
            "pbrMetallicRoughness": {"baseColorFactor": rgba, "metallicFactor": metallic, "roughnessFactor": roughness},
        })
        meshes.append({
            "name": name,
            "primitives": [{"attributes": {"POSITION": p_acc, "NORMAL": n_acc}, "indices": i_acc, "material": mi}],
        })
        nodes.append({"name": name, "mesh": mi})

    gltf = {
        "asset": {"version": "2.0", "generator": "Stamping Expert V6.2 parametric blanking CAD (stdlib)"},
        "scene": 0,
        "scenes": [{"name": "Blanking_Die_Set_V6_2", "nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": materials,
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(bin_buf)}],
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_buf)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    json_chunk = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    bin_chunk = struct.pack("<II", len(bin_buf), 0x004E4942) + bytes(bin_buf)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(header + json_chunk + bin_chunk)

    return {
        "output_path": str(output_path),
        "bytes": total_len,
        "part_count": len(parts),
        "interference": interference,
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "blanking_die_v6_2.glb"
    res = build_blanking_die_glb(out)
    print(json.dumps(res, indent=2))
