# LoadLock — a tool-free mount for sensors on existing racks

## One-line pitch

LoadLock hangs a small sensor off a square rack rail using only two 3D-printed parts: a rail saddle and a removable cradle. No drilled holes, screws, tape, or glue are needed in the mount.

## The problem

Facilities often need to position small devices on existing structures. A different rail shape or sensor enclosure can turn a simple installation into a custom bracket job. This prototype explores a repeatable, printed interface for one common form: a 24 mm square horizontal rail.

## How it works

The wide saddle drops over the rail. Its top bridge carries vertical load; the long front spine and short rear lip locate it around the rail. The cradle slides downward into a captive dovetail and seats against a solid printed stop. A small sensor or demonstration block rests on the cradle's ventilated shelf. Both printed parts can be removed without altering the rail.

## Design and manufacturing

The model is generated from the parameter-driven CadQuery source in `src/loadlock.py`. It exports individual STEP and STL files plus a two-part STEP assembly. The FreeCAD file shows each cumulative construction stage. The two model solids and the assembled interface pass CAD validity and interference checks. The reference rail is a visualization aid, not a print part.

For a generic PLA/0.4 mm FFF reference profile, PrusaSlicer selected the saddle on its broad side and the cradle on its tray floor. At 0.20 mm layers, four perimeters, 25% gyroid infill, automatic supports, and a 3 mm brim, the saved combined project estimates about 2h 9m and 23.30 g of filament. These are estimates from a generic profile, not measurements from a physical print.

## What was verified

- Both parts export as valid, single-solid STEP and STL geometry.
- There is no modeled interference between the assembled printed parts or between the saddle and a 24 mm reference rail.
- Both STLs slice with the saved reference settings; three orientations of each part were compared.
- The combined project was opened in PrusaSlicer and sliced; the feature-stage file was opened in FreeCAD. Screenshots are saved in this folder.

## What still needs testing

The prototype has not been physically printed or load tested. Dovetail fit, sustained load, material creep, and repeated installation need testing before any real deployment. This is for light, stationary demonstration loads only, not overhead safety use.

## Longer-term direction

The company hypothesis is a catalog of validated, custom-fit mounting recipes for facility sensor deployments. The first customer test would ask installers whether mounting time, fit failures, and part inventory are meaningful problems. A scalable business would require those repeatable deployments and proven reliability; the printed clip alone is not a defensible company.

## 60-second walkthrough script

"Here is LoadLock, a two-part printed mount for a square warehouse rack. The blue saddle drops over an existing rail. The turquoise cradle slides into a dovetail and stops at the bottom, so its load goes through solid printed geometry. This sample sensor sits on the shelf, off the floor and away from the rack. The open sides and floor vents leave airflow around it. There are no screws, glue, or tape in the mounting design. I modeled both parts from scratch, checked for solid geometry and assembly interference, then compared print orientations in PrusaSlicer. The selected reference slice uses a broad-side saddle and floor-down cradle with supports. The next step is a real fit and load test on a measured rail."
