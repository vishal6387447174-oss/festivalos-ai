"""
Multi-Asset Architectural glTF 2.0 Binary (.glb) PBR Pipeline for FESTIVALOS AI.
Generates 4 multi-material PBR architectural assets in both `digital-twin-3d/assets/`
and `frontend/public/models/`:
  1. festival_stage_rig.glb     — Pro concert truss stage, cantilevered roof, LED wall, line arrays, wing decks & stairs
  2. exhibition_pavilion.glb    — Architectural steel-and-glass exhibition pavilion with skylight ribs & colonnade
  3. festival_command_booth.glb — Operations / registration / medical architectural kiosk with canopy & signage mast
  4. campus_light_mast.glb      — Sleek architectural plaza luminaire mast with dual LED flood heads
"""
import json
import struct
from pathlib import Path


def make_box(cx, cy, cz, sx, sy, sz):
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    faces = [
        ([cx - hx, cy - hy, cz + hz], [cx + hx, cy - hy, cz + hz], [cx + hx, cy + hy, cz + hz], [cx - hx, cy + hy, cz + hz], [0, 0, 1]),
        ([cx + hx, cy - hy, cz - hz], [cx - hx, cy - hy, cz - hz], [cx - hx, cy + hy, cz - hz], [cx + hx, cy + hy, cz - hz], [0, 0, -1]),
        ([cx - hx, cy + hy, cz + hz], [cx + hx, cy + hy, cz + hz], [cx + hx, cy + hy, cz - hz], [cx - hx, cy + hy, cz - hz], [0, 1, 0]),
        ([cx - hx, cy - hy, cz - hz], [cx + hx, cy - hy, cz - hz], [cx + hx, cy - hy, cz + hz], [cx - hx, cy - hy, cz + hz], [0, -1, 0]),
        ([cx + hx, cy - hy, cz + hz], [cx + hx, cy - hy, cz - hz], [cx + hx, cy + hy, cz - hz], [cx + hx, cy + hy, cz + hz], [1, 0, 0]),
        ([cx - hx, cy - hy, cz - hz], [cx - hx, cy - hy, cz + hz], [cx - hx, cy + hy, cz + hz], [cx - hx, cy + hy, cz - hz], [-1, 0, 0]),
    ]
    pos, norm, idx = [], [], []
    base = 0
    for v0, v1, v2, v3, n in faces:
        pos.extend([v0, v1, v2, v3])
        norm.extend([n, n, n, n])
        idx.extend([base, base + 1, base + 2, base, base + 2, base + 3])
        base += 4
    return pos, norm, idx


def write_multi_material_glb(scene_name, mesh_name, materials, groups, out_paths):
    """
    materials: list of dicts (glTF PBR material specs)
    groups: list of (material_index, list_of_box_tuples)
    """
    bin_chunks = []
    buffer_views = []
    accessors = []
    primitives = []
    byte_offset = 0

    def append_chunk(raw_bytes, target):
        nonlocal byte_offset
        pad = (4 - (len(raw_bytes) % 4)) % 4
        padded = raw_bytes + (b"\x00" * pad)
        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": byte_offset, "byteLength": len(raw_bytes), "target": target})
        bin_chunks.append(padded)
        byte_offset += len(padded)
        return bv_idx

    for mat_idx, boxes in groups:
        all_pos, all_norm, all_idx = [], [], []
        v_off = 0
        for b in boxes:
            p, n, ix = make_box(*b)
            all_pos.extend(p)
            all_norm.extend(n)
            all_idx.extend([i + v_off for i in ix])
            v_off += len(p)
        min_p = [min(v[i] for v in all_pos) for i in range(3)]
        max_p = [max(v[i] for v in all_pos) for i in range(3)]

        pos_bv = append_chunk(b"".join(struct.pack("<3f", *v) for v in all_pos), 34962)
        norm_bv = append_chunk(b"".join(struct.pack("<3f", *n) for n in all_norm), 34962)
        idx_bv = append_chunk(b"".join(struct.pack("<H", i) for i in all_idx), 34963)

        pos_acc = len(accessors)
        accessors.append({"bufferView": pos_bv, "componentType": 5126, "count": len(all_pos), "type": "VEC3", "min": min_p, "max": max_p})
        norm_acc = len(accessors)
        accessors.append({"bufferView": norm_bv, "componentType": 5126, "count": len(all_norm), "type": "VEC3"})
        idx_acc = len(accessors)
        accessors.append({"bufferView": idx_bv, "componentType": 5123, "count": len(all_idx), "type": "SCALAR"})

        primitives.append({"attributes": {"POSITION": pos_acc, "NORMAL": norm_acc}, "indices": idx_acc, "material": mat_idx})

    bin_blob = b"".join(bin_chunks)
    gltf = {
        "asset": {"version": "2.0", "generator": "FestivalOS-AI-Architectural-GLB-Pipeline-v2"},
        "scene": 0,
        "scenes": [{"nodes": [0], "name": scene_name}],
        "nodes": [{"mesh": 0, "name": mesh_name}],
        "materials": materials,
        "meshes": [{"name": mesh_name, "primitives": primitives}],
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }
    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    glb = (
        struct.pack("<4sII", b"glTF", 2, total_len)
        + struct.pack("<I4s", len(json_bytes), b"JSON")
        + json_bytes
        + struct.pack("<I4s", len(bin_blob), b"BIN\x00")
        + bin_blob
    )
    for p in out_paths:
        Path(p).parent.mkdir(parents=True, exist_ok=True)
        Path(p).write_bytes(glb)


def build_all_assets():
    # 1. Concert Stage Truss Rig
    stage_mats = [
        {"name": "AnodizedTrussSteel", "pbrMetallicRoughness": {"baseColorFactor": [0.16, 0.20, 0.28, 1.0], "metallicFactor": 0.85, "roughnessFactor": 0.28}},
        {"name": "StageDeckComposite", "pbrMetallicRoughness": {"baseColorFactor": [0.10, 0.12, 0.16, 1.0], "metallicFactor": 0.15, "roughnessFactor": 0.72}},
        {"name": "LEDBackdropScreen", "pbrMetallicRoughness": {"baseColorFactor": [0.05, 0.18, 0.34, 1.0], "metallicFactor": 0.25, "roughnessFactor": 0.18}, "emissiveFactor": [0.08, 0.32, 0.58]},
        {"name": "AcousticLineArray", "pbrMetallicRoughness": {"baseColorFactor": [0.07, 0.08, 0.10, 1.0], "metallicFactor": 0.45, "roughnessFactor": 0.52}},
    ]
    stage_groups = [
        (0, [
            (-6.2, 4.6, -3.4, 0.42, 8.6, 0.42), (6.2, 4.6, -3.4, 0.42, 8.6, 0.42),
            (-6.2, 4.6, 3.4, 0.42, 8.6, 0.42), (6.2, 4.6, 3.4, 0.42, 8.6, 0.42),
            (0.0, 8.9, -3.4, 13.4, 0.5, 0.45), (0.0, 8.9, 3.4, 13.4, 0.5, 0.45),
            (-6.2, 8.9, 0.0, 0.45, 0.5, 7.2), (6.2, 8.9, 0.0, 0.45, 0.5, 7.2),
            (0.0, 9.25, 0.0, 14.0, 0.28, 8.2),  # Cantilevered weatherproof roof canopy
            (-3.0, 8.6, 0.0, 0.22, 0.32, 6.8), (0.0, 8.6, 0.0, 0.22, 0.32, 6.8), (3.0, 8.6, 0.0, 0.22, 0.32, 6.8),
            (-8.0, 4.0, 0.0, 0.32, 7.4, 0.32), (8.0, 4.0, 0.0, 0.32, 7.4, 0.32),  # PA wing towers
            (-7.1, 7.5, 0.0, 2.0, 0.32, 0.32), (7.1, 7.5, 0.0, 2.0, 0.32, 0.32),
        ]),
        (1, [
            (0.0, 0.55, 0.0, 13.6, 1.1, 7.8),   # Main deck
            (0.0, 0.25, 4.35, 3.4, 0.5, 0.9),   # Front center steps
            (-7.8, 0.45, -0.8, 2.2, 0.9, 5.4),  # Stage-left tech wing
            (7.8, 0.45, -0.8, 2.2, 0.9, 5.4),   # Stage-right tech wing
        ]),
        (2, [
            (0.0, 4.8, -3.25, 10.8, 5.2, 0.22), # Main LED video wall
            (-7.6, 4.9, 0.5, 1.8, 2.8, 0.18),   # Left IMAG side screen
            (7.6, 4.9, 0.5, 1.8, 2.8, 0.18),    # Right IMAG side screen
        ]),
        (3, [
            (-5.4, 6.4, 3.2, 0.75, 2.3, 0.65),  # Left flown line-array
            (5.4, 6.4, 3.2, 0.75, 2.3, 0.65),   # Right flown line-array
            (-4.2, 1.35, 3.3, 1.2, 0.55, 0.8),  # Front subwoofers
            (0.0, 1.35, 3.3, 1.2, 0.55, 0.8),
            (4.2, 1.35, 3.3, 1.2, 0.55, 0.8),
        ]),
    ]
    write_multi_material_glb("FestivalStageRig", "ProConcertStageAssembly", stage_mats, stage_groups, [
        "digital-twin-3d/assets/festival_stage_rig.glb",
        "frontend/public/models/festival_stage_rig.glb",
    ])

    # 2. Architectural Exhibition Pavilion
    pav_mats = [
        {"name": "ArchitecturalSteel", "pbrMetallicRoughness": {"baseColorFactor": [0.22, 0.26, 0.34, 1.0], "metallicFactor": 0.75, "roughnessFactor": 0.30}},
        {"name": "ArchitecturalGlass", "pbrMetallicRoughness": {"baseColorFactor": [0.22, 0.48, 0.68, 0.55], "metallicFactor": 0.15, "roughnessFactor": 0.08}, "alphaMode": "BLEND"},
        {"name": "WarmTimberSoffit", "pbrMetallicRoughness": {"baseColorFactor": [0.54, 0.36, 0.22, 1.0], "metallicFactor": 0.05, "roughnessFactor": 0.65}},
    ]
    pav_cols = []
    for x in (-5.5, -1.8, 1.8, 5.5):
        for z in (-3.8, 3.8):
            pav_cols.append((x, 2.6, z, 0.34, 5.2, 0.34))
    pav_cols.extend([
        (0.0, 5.35, 0.0, 12.6, 0.36, 9.2),      # Cantilevered steel roof deck
        (0.0, 0.2, 0.0, 12.2, 0.4, 8.8),        # Travertine plinth
    ])
    pav_groups = [
        (0, pav_cols),
        (1, [(0.0, 2.6, -3.65, 10.6, 4.6, 0.12), (-5.35, 2.6, 0.0, 0.12, 4.6, 7.2), (5.35, 2.6, 0.0, 0.12, 4.6, 7.2)]),
        (2, [(0.0, 5.12, 0.0, 11.8, 0.14, 8.4)]),
    ]
    write_multi_material_glb("ExhibitionPavilion", "ArchitecturalExhibitionPavilion", pav_mats, pav_groups, [
        "digital-twin-3d/assets/exhibition_pavilion.glb",
        "frontend/public/models/exhibition_pavilion.glb",
    ])

    # 3. Festival Command / Registration / Medical Kiosk Booth
    booth_mats = [
        {"name": "BrushedAluminum", "pbrMetallicRoughness": {"baseColorFactor": [0.76, 0.80, 0.86, 1.0], "metallicFactor": 0.72, "roughnessFactor": 0.28}},
        {"name": "KioskDarkSlate", "pbrMetallicRoughness": {"baseColorFactor": [0.12, 0.16, 0.24, 1.0], "metallicFactor": 0.25, "roughnessFactor": 0.55}},
        {"name": "InfoCyanStrip", "pbrMetallicRoughness": {"baseColorFactor": [0.06, 0.72, 0.86, 1.0], "metallicFactor": 0.1, "roughnessFactor": 0.2}, "emissiveFactor": [0.06, 0.52, 0.68]},
    ]
    booth_groups = [
        (0, [(-1.8, 1.6, -1.2, 0.16, 3.2, 0.16), (1.8, 1.6, -1.2, 0.16, 3.2, 0.16), (-1.8, 1.6, 1.2, 0.16, 3.2, 0.16), (1.8, 1.6, 1.2, 0.16, 3.2, 0.16), (0.0, 3.25, 0.2, 4.4, 0.22, 3.4)]),
        (1, [(0.0, 0.55, 0.0, 3.8, 1.1, 2.5), (0.0, 1.8, -1.18, 3.6, 2.4, 0.16)]),
        (2, [(0.0, 3.25, 1.92, 4.1, 0.14, 0.08)]),
    ]
    write_multi_material_glb("FestivalCommandBooth", "OperationsKioskBooth", booth_mats, booth_groups, [
        "digital-twin-3d/assets/festival_command_booth.glb",
        "frontend/public/models/festival_command_booth.glb",
    ])

    # 4. Architectural Campus Light Mast
    mast_mats = [
        {"name": "GraphitePole", "pbrMetallicRoughness": {"baseColorFactor": [0.14, 0.17, 0.22, 1.0], "metallicFactor": 0.82, "roughnessFactor": 0.32}},
        {"name": "WarmLEDHead", "pbrMetallicRoughness": {"baseColorFactor": [1.0, 0.94, 0.82, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.15}, "emissiveFactor": [0.95, 0.86, 0.62]},
    ]
    mast_groups = [
        (0, [(0.0, 0.25, 0.0, 0.42, 0.5, 0.42), (0.0, 3.6, 0.0, 0.14, 6.8, 0.14), (0.0, 6.85, 0.0, 1.4, 0.12, 0.16)]),
        (1, [(-0.55, 6.76, 0.0, 0.38, 0.08, 0.22), (0.55, 6.76, 0.0, 0.38, 0.08, 0.22)]),
    ]
    write_multi_material_glb("CampusLightMast", "ArchitecturalLightMast", mast_mats, mast_groups, [
        "digital-twin-3d/assets/campus_light_mast.glb",
        "frontend/public/models/campus_light_mast.glb",
    ])


if __name__ == "__main__":
    build_all_assets()
    print("Generated 4 multi-material architectural GLB PBR assets successfully.")
