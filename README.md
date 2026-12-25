# karnvirsamra.com

Portfolio site template. Plain HTML, CSS and a little JavaScript, with no build step. Open `index.html` in a browser to see it.

## What's in the folder

| File | What it is |
| --- | --- |
| `index.html` | Homepage: drawing-sheet hero with your lander in 3D on its four legs (it turns slowly, drag to spin, hover for the P&ID, scroll to hot-fire), projects, hello, experience, say hi |
| `projects/dual-inlet-gn2.html` | Write-up page for the GN2 pressurization project. Copy it for each new project |
| `assets/lander.glb` | The full Riptide assembly as a 3D model, built from `RLT-000-000 Full Rocket Assembly.SLDASM` (about 830 KB) |
| `assets/lander-poster.webp` | A still of that model. It shows while the model loads, and stays if a browser can't run WebGL |
| `assets/lander-glb.js` | The same model written out as text, so the lander still loads when you double-click `index.html` (browsers won't fetch files from your disk). The live site fetches `lander.glb` and never needs this |
| `_source/cad/` | The scripts that turn the SolidWorks assembly into `lander.glb`, and the Nephas outline. GitHub Pages doesn't publish folders that start with `_` |
| `assets/pnid.webp` | Your P&ID (version 5), schematic only. The legend, the "please update" note and the Change / Purpose / Necessity review notes are removed |
| `assets/og.png` | The preview image that shows when someone shares your link |
| `CNAME` | Tells GitHub Pages to serve the site at karnvirsamra.com |

## Fill in your details

Text with an orange highlight is a placeholder. In the code, search for `class="slot"` and for `EDIT:` comments.

1. **Photo:** save a portrait as `assets/karnvir.jpg`, about 800 × 1000 px. The blue "KS" block shows until the photo exists.
2. **Résumé:** `resume.pdf` in the top folder. The header, phone menu and contact buttons all link there. Replace the file to update it.
3. **Email:** `karnvirsamra07@gmail.com` appears twice in the contact section (the `href` and the visible text). If you set up `hello@karnvirsamra.com` (see below), swap it in.
4. **LinkedIn:** set to `linkedin.com/in/karnvirsamra`.
5. **Experience:** filled from your résumé. For a new role or award, copy an `<li>` block and put the newest first.
6. **About:** the highlighted paragraph is for a few sentences about you.
7. **Toolbox:** filled from your résumé. Add or remove `<li>` chips.
8. **Project page:** dates, status, real numbers, your analysis, results and what you learned.
9. **Check the facts.** The engine numbers (2,000 to 500 lbf, 500 to 125 psia), the LOX / LNG propellants, the dual-inlet change and the P&ID itself all go public with this site. Make sure the team is fine with that.

### Add a project

1. In `index.html`, copy the commented-out card at the end of the projects grid, remove the `<!--` and `-->`, and fill it in. A photo or render works in place of a drawing.
2. Copy `projects/dual-inlet-gn2.html` to `projects/your-project.html` and edit it.
3. Update the "2 projects shown" count.

### Change the look

Colours sit at the top of each HTML file. Change them in both files. Pipes follow a fluid code: GN2 is ink, LOX is blue, LNG is orange.

Fonts are Saira (headings) and B612 (body text and readouts; B612 was designed for Airbus cockpit displays). Both load from jsDelivr through Fontsource and are licensed under the SIL Open Font License 1.1.

### The lander hero

**The model** is your full assembly, drawn with three.js (loaded from jsDelivr). Everything in the assembly is in, set up for flight:

- The gimbal and engine mount, the pressurant bottles and their mounts, and the avionics boxes are shown, though they're hidden in the CAD's current display state.
- The cold-flow test pad and the cold flow mounts are left out.
- All four landing legs are in. The CAD already has four leg assemblies, but two of them (Landing Leg Assembly-1 and -9) are hidden, which is why you only see two in SolidWorks. Unhide them there and the CAD will match the site.
- Bolts, washers and screws are left out to keep the file small, and the baffles inside the tanks are hidden. The tube nuts and sleeves on the lines are in.
- The assembly file only keeps some of the faces of many parts, which left gaps in the lines and holes in the fittings. The lines are rebuilt as complete tubes and the turned fittings (nuts, sleeves, adapters, swage tees and crosses) as complete solids. `_source/cad/README.md` explains how, and what to update if you change a line.
- The CAD's Nephas is a placeholder (just the flange and the top of the chamber), so the site turns Nephas from the outline of its render instead. It's bolted to the engine adapter face where the placeholder sits, so it hangs from your gimbal.
- The assembly has no lines from the throttle valves into the engine: its two outlet lines (RLT-012-708 and RLT-012-711) run out sideways and stop. The site draws two feed lines in their place. LOX goes into the injector and LNG into the regen-jacket inlet just above the nozzle exit, each on a 3 in bend ending in an AN nut. They're in `_source/cad/feedlines.py`, so change them there to match your real routing.

The lander turns once every 90 seconds. Dragging sideways spins it. When you let go it coasts, then settles back into the slow turn in whichever direction you last spun it. The arrow keys spin it too when it has focus. To change the speed, edit `IDLE` in the hero script. The poster can't turn, so the drag hint and cursor only appear once the model is on screen.

**Hover (or tap on a phone).** A magnifier shows the part of the P&ID that matches the part of the lander under the pointer, and corner marks outline that hardware on the model. The magnifier sits beside the pointer with a leader to it, so the outlined parts stay in view. There are nine sections, lettered top to bottom on the rail:

- A, solenoid manifold (S1 to S10)
- B, GN2 bottles
- C, LNG tank
- D, LNG main valve
- E, LOX tank
- F, LNG flow: venturi, throttle valve, three pressure transducers and a thermocouple
- G, LOX main valve
- H, LOX flow: the same set on the LOX side
- I, engine

The GN2 bottles and the two flow sections share heights with other sections, so you find them by pointing at their hardware, wherever the spin has taken it. Below the LOX valve, the throttle valve facing you picks the side. Moving the pointer pans across a P&ID window that's bigger than the magnifier, so the left side of a tank shows the LOX side and the right side the LNG side. Outlines are LOX blue, LNG orange, or ink for the rest. Parts round the back are dashed. The rail does the same for keyboard and touch users, and the magnifier then stays on that hardware as the lander turns.

The mapping lives in `ZONES` at the top of the hero script in `index.html`:

- `h` is the band of the lander it covers, as height in metres in the CAD's frame (the foot pads are at −0.887 m). Sections with `pick` have no band. You find them by pointing at their parts.
- `parts` are boxes around the section's hardware, `[x0, x1, y0, y1, z0, z1]` in metres in the CAD's frame, measured from the assembly. They're what gets outlined, and what you point at for `pick` sections. If you move hardware in the CAD, update its box.
- `win` is the matching window of the P&ID as `[left, right, top, bottom]`, in P&ID pixels at 80 dpi.
- `a` is where the rail label sits, `short` is its text, and `name` is the caption under the magnifier.
- `c` is the outline colour: `lox`, `fuel` or `ink`.

The upper tank and its main valve map to the LNG side of the P&ID (right half). The lower tank and its main valve map to the LOX side (left half). The lens magnification is `mag()` in the same script: 1.0 on desktop, 0.8 on phones.

**Scroll.** The hero stays pinned while a simulated hot-fire and hop plays from T−5 s to T+10 s: pressurize, igniter on at T−1 s, ignition at 25% throttle at T−0, ramp to 100% by T+6 s, liftoff at T+6.3 s, then a hover at about 1.4 ft from T+8.5 s. To change the hover, edit `HOVER` (70 drawing units, at 4.3 per inch). Thrust and chamber pressure scale with throttle across the engine's range (500 to 2,000 lbf, 125 to 500 psia). It's an illustration, not test data, and the telemetry box says so. On phones only the lander pins, and the sequence plays as you scroll past it.

**The flame** is matched to the Nephas static-fire photo. It's a translucent pink core with a violet tint at the nozzle, widening into a faint salmon haze. Soft pink-white shock knots sit about two exit diameters apart, and the nozzle mouth glows pink. It sits behind the model, so the legs pass in front of it as the lander turns. It's clipped at the ground, so it keeps reaching the pad while the lander hovers. There it spreads as hot haze and kicks up desert-tan dust. In dark mode it reads as a night firing, with more glow on the vehicle. The colors are CSS variables (`--ph`, `--pc`, `--pv`, `--pk`, `--pkw`, `--dust`) on `.vp`. Nephas is regeneratively cooled, so the nozzle doesn't glow.

**Frost.** Lines, fittings and ball valves in the bottom part of the vehicle (from the propulsion bay up to the top of the LOX tank) are frosted, and the frost thickens through the countdown. Cold vapor sinks off them until ignition. The part colors are `mats` in the hero script. Which parts frost is set in `_source/cad/assemble.py`.

**Rebuilding the model** after the CAD changes: see `_source/cad/README.md`. It takes the `.SLDASM` and writes a new `assets/lander.glb`. If the vehicle's height changes, update `GROUND`, `TOP` and `FLANGE` in the hero script, and take a new poster. The poster's place in the drawing is the `<image id="poster">` line.

**New P&ID version:** run `pdftoppm -png -r 240` on the PDF, crop to the same window (x 262 to 716, y 98 to 1282 at 80 dpi, so times 3 at 240 dpi), and save as `assets/pnid.webp`. If the layout changes, update `PX0`, `PY0`, `PW`, `PH` and the zone windows.

If a visitor has "reduce motion" turned on, the slow turn, flicker, shake, hover bob, vent wisps and billowing dust are off. Dragging still spins the lander, and scrolling still runs the sequence.

## Put it online at karnvirsamra.com

**1. Get the domain.** If you haven't registered it yet, check availability at a registrar such as Cloudflare, Porkbun or Namecheap.

**2. Host it for free on GitHub Pages.**

1. Create a public GitHub repository and upload everything in this folder to the repository root.
2. In the repository, go to Settings → Pages. Under "Build and deployment", choose "Deploy from a branch", then pick `main` and `/ (root)`.
3. Under "Custom domain", enter `karnvirsamra.com` and save. The `CNAME` file in this folder already holds it.

**3. Point the domain at GitHub.** In your registrar's DNS settings, add:

| Type | Name | Value |
| --- | --- | --- |
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | `your-github-username.github.io` |

You can optionally add AAAA records for IPv6 (`2606:50c0:8000::153` through `2606:50c0:8003::153`). DNS changes can take anywhere from a few minutes to a day. Once the domain resolves, tick "Enforce HTTPS" on the Pages settings page. GitHub also recommends verifying the domain in your account settings so no one else can claim it.

Official guide: https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site

Netlify, Cloudflare Pages and Vercel also work: drag this folder into their dashboard, then add the custom domain there. Leave the `CNAME` file in either way, it does no harm.

**4. Set up email at your domain (optional).** Cloudflare Email Routing (if your DNS is on Cloudflare) and most registrars' email forwarding can send `hello@karnvirsamra.com` to your normal inbox for free.

## Preview while you edit

Double-click `index.html`, or run `python3 -m http.server` in this folder and open http://localhost:8000. The photo and résumé links stay broken until those files exist.


