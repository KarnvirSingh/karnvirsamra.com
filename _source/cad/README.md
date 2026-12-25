# Lander model from SolidWorks

These scripts turn `RLT-000-000 Full Rocket Assembly.SLDASM` into `assets/lander.glb`, without SolidWorks. They read the display tessellation that SolidWorks saves inside the assembly, the component tree with each part's position, and the parts that are saved inside the assembly file itself.

## Run it

You need Python 3 with numpy, scipy, trimesh, rtree, fast-simplification and pillow, and Node with `meshoptimizer` and `gltfpack`:

    pip install numpy scipy trimesh rtree fast-simplification pillow
    npm install meshoptimizer gltfpack
    sh make.sh "path/to/RLT-000-000 Full Rocket Assembly.SLDASM"

It takes a few minutes. The steps are:

1. `extract.py` pulls the faces of every part, the component tree, the list of face IDs each part has (`Contents/DisplayLists`) and the parts saved inside the assembly into `work/`.
2. `vmatch.py` finds exactly which faces belong to the parts saved inside the assembly.
3. `segment.py` splits each block of faces into its parts. It picks the split that agrees with each part's face-ID list and with those exact matches.
4. `tubes_all.py` rebuilds the tube parts saved inside the assembly from their exact geometry (straight runs, bends and ends).
5. `extlines_all.py` rebuilds the tube parts saved as separate files from their centre lines, which are written out in `extpaths.py`.
6. `fittings_all.py` completes the turned fittings: tube nuts and sleeves, adapters, swage tees, crosses and elbows.
7. `feedlines.py` draws the two engine feed lines, which the assembly doesn't have (see below).
8. `parts.py` picks the parts to show and writes one mesh per part.
9. `simplify.mjs` thins out dense parts. Lines and the completed fittings are left as they are.
10. `assemble.py` places every instance, adds the feed lines and colours parts by family.
11. `gltfpack` compresses the result into `../../assets/lander.glb`.
12. The last line writes `../../assets/lander-glb.js`, the same model as text for opening the site from your disk.

## Why lines and fittings are rebuilt

The assembly only keeps some of the faces of many parts. A tube might keep one bend and one end, or a union cross only some of its nut faces. Drawn as they are, lines show gaps and fittings look like broken shells. So:

- **Tubes saved inside the assembly** (most of the lines) are rebuilt exactly from the geometry stored with them.
- **Tubes saved as separate files** (RLT-009-701 to 705, RLT-010-701 and 703 to 709) aren't stored in the assembly. Their centre lines are in `extpaths.py`. They were worked out from the faces that are there, the number of sweep segments each part has, the sketch origin, and the AN nut and sleeve pairs or swage fittings at their far ends. Each rebuilt tube matches the faces in the file to within 0.35 mm. **If you change one of these lines, update its entry in `extpaths.py`.** Making them virtual parts in SolidWorks (right-click, Make Virtual) stores them inside the assembly like the other lines, and `tubes_all.py` then picks them up exactly.
- **Turned fittings** are rebuilt as solids of revolution from the faces that are there, with hex sections where the flats show a hex. Threads become plain cylinders. The arm layout of each tee, cross and elbow is in `SW` at the top of `lathe.py`.

## Engine feed lines

The assembly has no lines from the throttle valves into the engine. Its two outlet lines, RLT-012-708 (LOX) and RLT-012-711 (LNG), leave the valves and run out sideways into open air. `assemble.py` leaves those two out, and `feedlines.py` draws feed lines in their place from the same valve outlets.

- **LOX** drops 33 mm, turns toward the engine on a 3 in bend and enters the injector 20 mm above the mounting flange.
- **LNG** drops 315 mm, turns on a 3 in bend and enters the regen-jacket inlet just above the nozzle exit, where the Nephas render shows its fitting.

Each line ends in an AN nut on a short boss at the engine wall. The routing is a stand-in. To match the real lines, change `FEEDS` (valve outlet, inlet height, engine radius there) or the path in `build()`. Once the lines are in the CAD, delete the `REPLACED` line in `assemble.py` and stop running `feedlines.py`.

## What to change

- **Which parts show:** `instances()` in `build.py`. `EXCL_TOP` leaves out the test pad and cold flow mounts. `SHOW_HIDDEN_TOP` brings back parts that are hidden in the CAD (the gimbal, Nephas, the pressurant bottles, the legs and the avionics boxes). `FASTENER` leaves out bolts, washers and screws. Tube nuts and sleeves are kept.
- **Part families and colours:** `category()` in `export.py` sorts parts into families such as frame, tank, valve, line, fitting and leg. The colours on the site are set in the hero script (`mats`), by family.
- **Frost:** `assemble.py` frosts lines, fittings and ball valves whose centre is between 0.05 m and 1.80 m in height.
- **Detail:** the target triangle counts are in `parts.py`, and the error limits in `simplify.mjs`.

## Known limits

SolidWorks doesn't document this format. A few small vendor parts (mostly in the avionics boxes) can't be split reliably, so they're left out. Valves and brackets keep only the faces SolidWorks saved, which can leave small holes on close inspection. If a part ever shows up in the wrong place after a rebuild, leave it out in `build.py`.

`nephas_profile.py` measures the Nephas outline from `engine.webp` and prints the `NEPHAS` and `THROAT` lines for the hero script.
