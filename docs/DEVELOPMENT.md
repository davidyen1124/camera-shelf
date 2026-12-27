# Development

## The path of a photo
`src/world.ts` draws the light that falls on the frame (HDR place, or the webcam opened up to light again) →
`src/film.ts` lens pass (bend, fringes, soft and dark corners, flash, date lamp, leaks) → film pass (glow, red halo,
map A light → dye density, grain on the density, map B density → print) → `src/print.ts` border, mount or card.
The digital camera has no film: `chipPass` is our own model of an early sensor.

The light before the lens is kept with every photo (`keepLight`, 8 bits, `y=(v/(v+1))^(1/2.2)`), so "Change film" develops it again.

## Films: `Tools/film/`
`spectral_film_lut` (MIT) turns published datasheets into two 33³ maps per film.
```
python3.12 -m venv .venv && .venv/bin/pip install "git+https://github.com/JanLohse/spectral_film_lut"
.venv/bin/python Tools/film/make_luts.py luts          # maps for all films
.venv/bin/python Tools/film/pack.py luts public/film   # 16-bit, delta, gzip + films.json
.venv/bin/python Tools/film/sheet.py luts x.hdr out.jpg # contact sheet
```
`pack.py` adds a little saturation of our own to some films (`SAT`). Instant films publish no grain data: that curve is ours.

## Places: `Tools/film/places.py <16k.hdr> <id> public/places`
Poly Haven HDRs cut into 16 × 8 tiles of 1024 px over a 4096 base picture. Only the tiles you look at are loaded.
Then add the place to `PLACES` in `src/world.ts` and make its `thumb.webp`.

## Cameras: `blender/`, brief in `docs/3D.md`
Models follow a node contract (`body`, `shutter`, `wind`, `eyeglass`, `eye`, `screen`, `counter`, `slot`, `led`).
`src/hand.ts` finds the parts, `src/pose.ts` holds the maths of hand → eye (checked in Node by `Tools/check.mjs`),
`src/finder.ts` the three kinds of finder. Numbers per camera are in `src/cameras.ts`.

## Traps
- three.js uploads `null` data for a new array texture and WebGL warns: set `source.dataReady = false` first.
- glTF UVs run downwards: the finder shaders flip `v` once, in the vertex shader.
- A flash needs the blurred surroundings; one low mip gives visible squares, so it takes 16 jittered samples.
- An optical finder shows only a sliver from arm's length. `aim()` shrinks the picture into the glass while the camera is in your hands and lets go of it at the eye.
- `backdrop()` runs with a fixed 48° view on purpose: the view that fits the camera is only about 20°.

## Publishing
Pushing `main` runs `.github/workflows/deploy.yml`: check, build, GitHub Pages. The site lives in a subfolder, so every
path in the code is relative (only `public/404.html` and the link picture name `/camera-shelf/`). All our github.io sites
share one origin: settings are saved under `camera-shelf:` (`mem` in `src/ui.ts`), or another site's sound switch
would turn ours off.

## Testing
`node Tools/play.mjs --size phone "await shot('a')"` opens the page in a silent, invisible Chrome on the GPU
(`--cam file.mjpeg` plays a fake webcam). `Tools/qa.md` is the checklist.
