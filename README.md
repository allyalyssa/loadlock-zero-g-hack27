# LoadLock

LoadLock is a two-piece, tool-free 3D-printable mount concept for a **24 mm square horizontal rack rail**. A saddle drops over the rail. A removable, ventilated sensor cradle slides down a printed dovetail and rests on a positive stop. The mounted payload hangs off the ground without screws, tape, glue, or other components in the mount.

This repository contains parametric CadQuery source, STEP and STL exports, geometry checks, slicer settings, and presentation assets for the [Zero-G Hacks](https://zero-g-hacks.devpost.com/) “Defying Gravity” challenge.

![LoadLock assembled on a reference rail](renders/assembly.png)

Start with the [submission draft](submission/DEVPOST_DRAFT.md), [slicer comparison](slicer/README.md), [top-side render](renders/assembly_top.png), or [exploded render](renders/exploded.png). The [slicer screenshot](submission/slicer_proof.jpg) and [FreeCAD feature view](submission/freecad_feature_tree.jpg) document the saved files. The rail and sample sensor shown in the renders are reference objects, not print parts.

## Build

Install Python 3.11 and create a virtual environment, then install `requirements.txt`. On Windows, from this folder:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe src\loadlock.py
```

The script creates `exports/rail_saddle.{step,stl}`, `exports/sensor_cradle.{step,stl}`, `exports/LoadLock_printed_assembly.step`, and `exports/geometry_report.json`. The rail geometry in the source is a visualization reference and is not exported for printing.

Create the judge-facing archive with `.venv\Scripts\python.exe src\package_submission.py`. It checks the ZIP contents and the Devpost 35 MB upload limit. To render only the distinct top-side view on a memory-limited machine, run Blender with `-b -P src/render_blender.py -- --top-only`.

`exports/LoadLock.FCStd` opens in FreeCAD and displays cumulative construction stages. The parameter source of truth is `src/loadlock.py`; the FreeCAD stages are review geometry, not editable sketches. Rebuild them with `src/build_freecad.py` using FreeCADCmd after generating the STEP stages.

## Design intent

- The broad U-shaped saddle places the load path through its top bridge and front spine.
- The open-top dovetail prevents the cradle from moving outward; gravity seats it against the printed stop.
- A rear lip helps retain the saddle on the rail while allowing downward installation.
- The cradle has an open top and floor vents, leaving room for airflow around a small sensor.
- The design targets a light, stationary demonstration payload. It has **not** been printed or load tested. Do not mount it over people or valuable equipment.

## Fit and print assumptions

The modeled rail is 24 × 24 mm. Nominal side, rear, and top clearances are 1.0, 1.5, and 0.8 mm. Dovetail side clearance starts at 0.35 mm per face. These values need a small test coupon and adjustment for a specific printer and rail. The current reference profile places the saddle on its broad side and the cradle on its floor, with supports enabled. `slicer/LoadLock_project.3mf` saves both oriented parts and the reference print settings together. See the [slicer report](slicer/README.md) for settings and estimates.

## Status

This is an engineering prototype and a startup hypothesis. Geometry validity and assembly clearance can be checked in CAD; retention, creep, fatigue, and payload capacity require physical testing. A commercial version would need a defined rail catalog, material and environment limits, repeatable fit checks, and customer validation.
