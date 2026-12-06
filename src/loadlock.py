"""Parametric LoadLock concept model, in millimetres.

The rail saddle drops onto a 24 mm square horizontal rack tube. A dovetail
cradle slides downward into it; the cradle's own weight bears on a printed
stop. Both components are printed, with no fasteners or adhesives.

This is a prototype for light, stationary payloads. The geometry has not been
physically load tested and must not be used over people or valuable equipment.
"""

from pathlib import Path
import json

import cadquery as cq
from cadquery import exporters


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "exports"
STAGES: dict[str, list[tuple[str, cq.Workplane]]] = {}

# Primary fit parameters. Change these together for a different rack profile.
RAIL_SIZE = 24.0
RAIL_CLEARANCE_SIDE = 1.0
RAIL_CLEARANCE_REAR = 1.5
RAIL_CLEARANCE_TOP = 0.8
SADDLE_WIDTH = 24.0
SLOT_TOP = 8.0
SLOT_BOTTOM = -18.0
DOVETAIL_CLEARANCE = 0.35


def saddle() -> cq.Workplane:
    """U-shaped rail saddle with a vertical, top-loading female dovetail."""
    front_inner = RAIL_CLEARANCE_SIDE
    rear_inner = -RAIL_SIZE - RAIL_CLEARANCE_REAR
    top_inner = RAIL_CLEARANCE_TOP

    # Broad side profile: rear retention lip, top bridge, front load spine.
    section = [
        (rear_inner - 5.5, -10.0),
        (rear_inner - 5.5, 7.0),
        (8.0, 7.0),
        (8.0, -30.0),
        (front_inner, -30.0),
        (front_inner, top_inner),
        (rear_inner, top_inner),
        (rear_inner, -10.0),
    ]
    body = (
        cq.Workplane("XZ")
        .polyline(section)
        .close()
        .extrude(SADDLE_WIDTH)
        .translate((0, SADDLE_WIDTH / 2, 0))
    )
    STAGES["rail_saddle"] = [("Extruded rail profile", body)]
    # Fillet the profile corners to reduce stress concentrations.
    body = body.edges("|Y").fillet(0.8)
    STAGES["rail_saddle"].append(("Rounded load path", body))

    # Wide root and narrower mouth make the tongue captive in X/Y. It slides
    # downward through the open top, then bears against the bottom stop.
    slot_section = [(8.1, -4.8), (4.0, -6.6), (4.0, 6.6), (8.1, 4.8)]
    slot = (
        cq.Workplane("XY")
        .polyline(slot_section)
        .close()
        .extrude(SLOT_TOP - SLOT_BOTTOM)
        .translate((0, 0, SLOT_BOTTOM))
    )
    body = body.cut(slot)
    STAGES["rail_saddle"].append(("Open top dovetail guide", body))
    return body


def cradle() -> cq.Workplane:
    """Interchangeable ventilated tray with printed dovetail tongue."""
    # All four male faces are inset from the female groove. The 0.35 mm
    # nominal clearance is a starting point, not a universal printer value.
    inset = DOVETAIL_CLEARANCE
    tongue_section = [
        (8.1 + 0.05, -4.8 + inset),
        (4.0 + inset, -6.6 + inset),
        (4.0 + inset, 6.6 - inset),
        (8.1 + 0.05, 4.8 - inset),
    ]
    tongue = (
        cq.Workplane("XY")
        .polyline(tongue_section)
        .close()
        .extrude(23.0)
        .translate((0, 0, SLOT_BOTTOM + 0.5))
    )
    STAGES["sensor_cradle"] = [("Captive dovetail tongue", tongue)]

    # A back plate, bottom shelf, short front lip, and two open side rails.
    # The open top and gaps above the rails leave the payload exposed to air.
    back = cq.Workplane("XY").box(4.85, 22.0, 21.0).translate((10.575, 0, -7.0))
    base = cq.Workplane("XY").box(31.0, 32.0, 5.5).translate((26.5, 0, -20.25))
    front = cq.Workplane("XY").box(4.0, 32.0, 10.0).translate((40.0, 0, -13.0))
    side_a = cq.Workplane("XY").box(28.0, 3.0, 7.0).translate((27.0, -14.5, -14.5))
    side_b = cq.Workplane("XY").box(28.0, 3.0, 7.0).translate((27.0, 14.5, -14.5))
    part = tongue.union(back)
    STAGES["sensor_cradle"].append(("Sensor backplate", part))
    part = part.union(base)
    STAGES["sensor_cradle"].append(("Load shelf", part))
    part = part.union(front)
    STAGES["sensor_cradle"].append(("Front retention lip", part))
    part = part.union(side_a).union(side_b)
    STAGES["sensor_cradle"].append(("Side rails", part))

    # Remove material from the tray floor for air flow and lower print mass.
    vents = (
        cq.Workplane("XY")
        .workplane(offset=-24.0)
        .pushPoints([(22.0, -7.5), (22.0, 7.5), (32.0, -7.5), (32.0, 7.5)])
        .circle(2.25)
        .extrude(8.0)
    )
    part = part.cut(vents)
    STAGES["sensor_cradle"].append(("Airflow vents", part))
    return part


def rail_reference() -> cq.Workplane:
    """Visualization only; not included in any printable export."""
    return cq.Workplane("XY").box(RAIL_SIZE, 80.0, RAIL_SIZE).translate(
        (-RAIL_SIZE / 2, 0, -RAIL_SIZE / 2)
    )


def main() -> None:
    OUT.mkdir(exist_ok=True)
    parts = {"rail_saddle": saddle(), "sensor_cradle": cradle()}
    stats = {}
    for name, part in parts.items():
        shape = part.val()
        assert shape.isValid(), f"{name}: invalid geometry"
        assert len(part.solids().vals()) == 1, f"{name}: expected one solid"
        bounds = shape.BoundingBox()
        stats[name] = {
            "volume_mm3": round(shape.Volume(), 2),
            "size_mm": [round(bounds.xlen, 2), round(bounds.ylen, 2), round(bounds.zlen, 2)],
        }
        exporters.export(part, str(OUT / f"{name}.step"))
        exporters.export(part, str(OUT / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)

    stage_dir = OUT / "stages"
    stage_dir.mkdir(exist_ok=True)
    for part_name, stages in STAGES.items():
        for index, (label, shape) in enumerate(stages, start=1):
            path = stage_dir / f"{part_name}_{index:02d}.step"
            exporters.export(shape, str(path))

    overlap = parts["rail_saddle"].intersect(parts["sensor_cradle"]).val().Volume()
    assert overlap < 1e-5, f"assembled parts intersect by {overlap:.3f} mm^3"
    stats["assembly_interference_mm3"] = round(overlap, 5)
    rail_overlap = parts["rail_saddle"].intersect(rail_reference()).val().Volume()
    assert rail_overlap < 1e-5, f"saddle intersects its 24 mm reference rail by {rail_overlap:.3f} mm^3"
    stats["reference_rail_interference_mm3"] = round(rail_overlap, 5)

    assembly = cq.Compound.makeCompound([part.val() for part in parts.values()])
    exporters.export(assembly, str(OUT / "LoadLock_printed_assembly.step"))
    (OUT / "geometry_report.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
