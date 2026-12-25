#!/bin/sh
# Rebuild assets/lander.glb from the SolidWorks assembly.
# needs: python3 with numpy, scipy, trimesh, rtree, pillow; node with meshoptimizer and gltfpack (npm i meshoptimizer gltfpack)
# usage: sh make.sh "path/to/RLT-000-000 Full Rocket Assembly.SLDASM"
set -e
cd "$(dirname "$0")"
python3 extract.py "$1"      # faces, component tree, face-ID lists and embedded parts -> work/
python3 vmatch.py            # exact face matches for the parts saved inside the assembly
python3 segment.py           # split each tessellation record into its parts
python3 tubes_all.py         # embedded tube parts, rebuilt from their exact geometry
python3 extlines_all.py      # tube parts saved as separate files, rebuilt from their paths (extpaths.py)
python3 fittings_all.py      # turned fittings, completed from the faces that are there
python3 feedlines.py         # engine feed lines from the throttle valves into Nephas (not in the assembly)
python3 parts.py
node simplify.mjs
python3 assemble.py
npx gltfpack -i work/raw.glb -o ../../assets/lander.glb -mi -cc -km
python3 -c "import base64;b=open('../../assets/lander.glb','rb').read();open('../../assets/lander-glb.js','w').write('// assets/lander.glb as text, for when the page is opened straight from the folder (browsers block fetching local files)\nwindow.LANDER_GLB=\"'+base64.b64encode(b).decode()+'\";\n')"
