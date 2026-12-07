# LoadLock

**Elevator pitch:** A fully 3D-printed, fastener-free mount that holds a sensor in mid-air on a rack rail. A dovetail locks two axes, a printed stop the third, and gravity keeps it shut.

## Inspiration
Warehouses and labs keep adding small sensors: temperature loggers, humidity monitors, air-quality nodes. Each one needs a spot on a rack that already exists, and the usual fix is a clamp, a drilled bracket or a zip tie. I wanted a mount with no fastener at all, where the sensor's own weight does the locking. For the "Defying Gravity" challenge, I made gravity part of the mechanism.

## What it does
LoadLock is a two-part, fully 3D-printed mount that holds a sensor in mid-air beside a 24 mm square rack rail.

The rail saddle is a U-profile that drops over the rail. Its top bridge and front spine form the load path, and a rear lip keeps it seated. The sensor cradle is a ventilated tray with a printed dovetail tongue. It slides down into the saddle and lands on a solid printed stop.

The dovetail locks the cradle in two axes and the stop blocks the third. The only open direction is straight up, and the payload's weight keeps that closed. There are no screws, tape, glue or tools anywhere in the mount. The cradle lifts straight out for a sensor swap, and the rail is never modified. (The rail and the sample sensor in the renders are reference objects.)

## How I built it
LoadLock is CAD as code. One parametric CadQuery script, running on the OpenCascade kernel, generates both parts from scratch. I wrote it during the hackathon with Codex assistance. Rail size and every fit clearance are named parameters at the top of the file:

- Rail clearance: 1.0 mm at the sides, 1.5 mm at the rear, 0.8 mm on top
- Dovetail: 0.35 mm clearance on all four mating faces, with a 13.2 mm root that narrows to a 9.6 mm mouth, so the tongue can only travel along the slot
- 0.8 mm fillets on the profile edges to reduce stress concentrations

The build checks its own geometry. Every run tests each part with OpenCascade's validity check, confirms that each one is a single solid, and computes the Boolean intersection volume between the saddle and the cradle and between the saddle and the 24 mm rail. Any overlap of 0.00001 mm³ or more stops the build. Both results are 0.0 mm³.

The same run exports STEP and STL files for each part (STL at 0.05 mm tolerance), a two-part STEP assembly, a JSON geometry report and nine construction-stage STEP files. A FreeCAD script turns those stages into a file that shows the build stage by stage in the feature tree. PrusaSlicer 2.9.7 handles slicing, and Blender renders the stills, the assembly animation and the warehouse scene in the video.

## Print engineering
I sliced six configurations, three orientations per part, and kept the best one for each:

- Rail saddle, broad side down: 56m 56s and 11.83 g, which is 20% faster and 15% lighter than its worst orientation
- Sensor cradle, tray floor down: 1h 10m 53s and 11.48 g, which is 7% faster and 15% lighter than its worst orientation

Together, the chosen orientations save about 19 minutes and 4 g of PLA compared with the worst choices. The profile uses 0.20 mm layers, a 0.4 mm nozzle, four perimeters, 25% gyroid infill, automatic supports and a 3 mm brim. The saved project holds both parts on one plate. PrusaSlicer puts it at about 2 h 9 m and 23.30 g, and both supported slices clear its print-stability check with no warnings.

## How it fits Defying Gravity
- The sensor hangs in mid-air beside the rail, off the ground.
- The support is all 3D-printed, with no screws, tape or glue anywhere in the CAD.
- Gravity is part of the mechanism: the payload's weight is what seats the cradle on its stop.
- Deliverables: STEP and STL for both parts, the PrusaSlicer 3MF project and screenshot, renders, and the FreeCAD feature tree.

## Challenges I ran into
The cradle had to come out easily, while the whole load path stayed printed. An open-top dovetail with a blind stop handled both. It captures the cradle sideways, carries the load through solid material and leaves a single exit, straight up. Tolerancing was the other puzzle. Every sliding face got its own named clearance, so tuning for a different printer is a parameter change and a rebuild.

## Why it's bigger than one clip
A single plastic clip is not the business. The pipeline behind it is: rail size and clearances go in, and one script rebuilds the parts, checks them for valid solids and zero overlap, and exports print-ready files that PrusaSlicer orients and slices. For manufacturers and integrators who keep adding sensors to racks, that points to fitted mounts printed on demand, instead of custom brackets, drilled racks, zip ties and a shelf of bracket inventory.

## What's next
Print a small fit coupon to tune the dovetail clearance for a specific printer, measure a real rack rail, then run repeated-install and sustained-load tests. After that, extend the parameters to more rack profiles and sensor sizes, with the same automatic checks on every build, and test the idea with installers who deploy sensors at scale.
