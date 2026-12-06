"""Collect the actual constructive CAD stages into a FreeCAD feature tree.

Run this file with FreeCADCmd after `loadlock.py`. The editable parameters live
in `loadlock.py`; the FreeCAD file records each cumulative construction stage
for review and presentation, with the final stage of each part matching the
distributed STEP exports.
"""

from pathlib import Path
import FreeCAD as App
import Part


ROOT = Path(__file__).resolve().parents[1]
STAGES = ROOT / "exports" / "stages"
OUT = ROOT / "exports" / "LoadLock.FCStd"

features = {
    "rail_saddle": [
        "Extruded rail profile",
        "Rounded load path",
        "Open top dovetail guide",
    ],
    "sensor_cradle": [
        "Captive dovetail tongue",
        "Sensor backplate",
        "Load shelf",
        "Front retention lip",
        "Side rails",
        "Airflow vents",
    ],
}

doc = App.newDocument("LoadLock")
for part_name, labels in features.items():
    group = doc.addObject("App::DocumentObjectGroup", part_name)
    group.Label = part_name.replace("_", " ").title()
    previous = None
    for index, label in enumerate(labels, start=1):
        shape_path = STAGES / f"{part_name}_{index:02d}.step"
        shape = Part.Shape()
        shape.read(str(shape_path))
        assert shape.isValid() and len(shape.Solids) == 1, str(shape_path)
        obj = doc.addObject("Part::Feature", f"{part_name}_{index:02d}")
        obj.Label = f"{index:02d} {label}"
        obj.Shape = shape
        obj.addProperty("App::PropertyString", "Construction", "LoadLock")
        obj.Construction = f"Cumulative stage {index} of {len(labels)} from src/loadlock.py"
        group.addObject(obj)
        if previous is not None and App.GuiUp:
            previous.ViewObject.Visibility = False
        previous = obj
    if previous is not None and App.GuiUp:
        previous.ViewObject.Visibility = True

doc.recompute()
doc.saveAs(str(OUT))
print(f"Saved {OUT}")
App.closeDocument(doc.Name)
