# The Lighthouse — image library

Original pictures for a personal Home Screen widget: a small fictional Irish Atlantic island, always seen by the same camera, with the same geometry, under every light, sea and season.
Nothing here is private: no names, no location of anyone, no personal data.

| Branch | Holds |
|---|---|
| `main` | `src/` (all generators and the shared JavaScript engine), `manifest.json`, `LICENSES.md` |
| `spring`, `summer`, `autumn`, `winter` | finished scenes `{season}/{light}-{sea}.jpg`; `winter` also holds `frost/` |
| `night` | night scenes, `fx/` (beam, rain, snow, rainbow, aurora, glow, meteor, fish) and `life/` (boats and fauna in 12 lights) |

`sea` goes from 0 (calm) to 5 (severe storm). Each branch stays below jsDelivr's size limit for a package. The widget reads each branch at a fixed commit, so a change here never alters an installed widget.

## How a scene is made
1. `src/field.c`, `src/terrain.py`, `src/paint.py`: a volume with tilted beds, joints and an arch becomes the island (fixed seed 1921), with turf and flowers.
2. `src/arch.py`: lighthouse, cottage, store, walls, path, steps, jetty.
3. `src/water.py`: a spectrum of 96 wave trains with shelter behind the island, surf, foam and spray, in six states.
4. `src/stage.py`: Blender Cycles renders each sea once, with the sky, seven suns, the moon, the lantern and the windows in separate light groups.
5. `src/develop.py`, `src/grade.py`, `src/batch.py`: each light is denoised and all are mixed in linear light for the hour, the weather and the season.
6. `src/life.py`, `src/lifegrade.py`, `src/fx.py`: cut-outs and clear layers with the same camera and lights.

## Checked
`src/jobs.json` holds the test scenarios, `src/shoot.mjs` runs the real widget code and `src/paint.py` draws what it lays out: see `previews/scenarios.jpg`. `src/exist.mjs` runs 12,000 random moments and looks for missing files. `src/t.mjs` compares sun and moon with Astronomy Engine.
