# Slicer verification

PrusaSlicer 2.9.7 sliced both exported STLs with the checked-in `generic_pla_0.20.ini` profile: a generic 200 × 200 mm FFF bed, 0.4 mm nozzle, PLA, 0.20 mm layers, four perimeters, 25% gyroid infill, automatic supports, and 3 mm brim. The profile is **not matched to a particular physical printer**. Both parts fit on the reference bed. Support structures are allowed by the hackathon rules.

| Part | Orientation | Estimated time | Filament | Decision |
| --- | --- | ---: | ---: | --- |
| Rail saddle | Broad side down, X +90° | 56m 56s | 11.83 g | Selected |
| Rail saddle | Upright | 1h 8m 32s | 13.38 g | More time and material |
| Rail saddle | Narrow side down, Y +90° | 1h 11m 8s | 13.86 g | More time and material |
| Sensor cradle | Tray floor down | 1h 10m 53s | 11.48 g | Selected |
| Sensor cradle | Back down, Y +90° | 1h 14m 5s | 12.72 g | More time and material |
| Sensor cradle | Side down, X +90° | 1h 15m 52s | 13.47 g | More time and material |

**Selected total for separate slices:** 2h 7m 49s and 23.31 g according to the generic profile. The saved combined project slices at approximately 2h 9m and 23.30 g in the PrusaSlicer GUI; see [slicer proof](../submission/slicer_proof.jpg). Actual results depend on the printer, filament, supports, and machine calibration. The selected supported slices completed without PrusaSlicer's print-stability warning; unsupported slices reported overhang or bridging warnings. Slicing success does not establish mechanical strength.

`LoadLock_project.3mf` contains both parts, orientations, and print settings. The individual `.3mf` files preserve each part's orientation, and the checked-in `.ini` also records the reference parameters. The G-code generated during comparison is intentionally excluded from Git because G-code is printer specific; regenerate it using the actual printer profile before printing.
