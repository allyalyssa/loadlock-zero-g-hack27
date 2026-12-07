# LoadLock submission files

The **two printed parts** are `exports/rail_saddle.stl` and `exports/sensor_cradle.stl`. STEP versions and the two-part STEP assembly are in the same folder. The gray rail and dark sample sensor in the renders are reference objects; they are not print files.

Open `slicer/LoadLock_project.3mf` in PrusaSlicer to inspect both part orientations, supports, 0.20 mm layer height, 25% gyroid infill, and the generic PLA print estimate. `submission/slicer_proof.jpg` records the sliced preview. The profile is a reference setup, so generate G-code with a real printer profile before printing.

`renders/assembly.png` and `renders/assembly_top.png` show different angles of the assembled design. `renders/exploded.png` shows the dovetail interface. `submission/freecad_feature_tree.jpg` shows the construction stages in FreeCAD. `exports/LoadLock.FCStd` is the native FreeCAD review file; `src/loadlock.py` is the parametric source of truth.

`video/LoadLock-slides.pdf` is the 7-slide presentation deck: how the mount works, the CAD checks, and the slicer orientation comparison.

The model and slice were made during the Zero-G Hacks competition window. CAD validity and modeled non-interference were checked, but this prototype has **not** been physically printed or load tested. The design is intended only for a light stationary demonstration payload.
