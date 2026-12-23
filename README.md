# The Lighthouse — image library 2.0

Original pictures for a personal Home Screen widget: a small fictional Irish Atlantic island, always seen by the same camera, with the same rock and buildings, under every light, sea and season.
Nothing here is private: no names, no location of anyone, no personal data.

| Branch | Holds |
|---|---|
| `v2-main` | `src/` (generators, engine, tests), `manifest.json`, `LICENSES.md` |
| `v2-spring`, `v2-summer`, `v2-autumn`, `v2-winter`, `v2-frost` | finished scenes `{season}/{light}-{sea}.jpg` |
| `v2-night` | `night-green/` (spring, summer), `night-brown/` (autumn, winter), `night-frost/` |
| `v2-life`, `v2-boats` | `life/` and `boats/{sea}-{thing}-{light}.png`: animals, people and boats rendered in the sea of that place |
| `v2-fx` | `fx/`: beam (8 directions, 5 kinds of air), smoke, rain, snow, rainbow, aurora, glow, meteor, fish |
| `main`, `v1-main`, `night`, `spring`, `summer`, `autumn`, `winter` | version 1.0, untouched |

`sea` goes from 0 (calm) to 5 (severe storm). Every light exists in all six seas. Each branch stays below jsDelivr's size limit for a package. The widget reads each branch at a fixed commit, so a change here never alters an installed widget.

## What is new in 2.0
- Sea: 150 wave trains, breakers, foam born at the rocks and on the crests that a current with eddies carries, tears and fades; run-off on wet rock.
- Land: tussocks, heather, gorse, bare soil, moss, lichen, puddles, worn walls, a lived-in yard and jetty, all in the same 3D scene.
- Air: fog and haze are marched through the volume of the scene; the beam is a volume too, and also lights sea and rock.
- Rain has its own render with wet materials. Night follows the season. Frost exists in every light.
- Boats and animals are rendered in place, with wake, shadow and reflection. They are no longer cut-outs.
- Engine: fog and storm no longer change the state of the sea.

## How a scene is made
1. `src/terrain.py`, `src/paint.py`, `src/field.c`: the island of version 1.0 (fixed seed 1921). `src/extras.py` adds the new cover and details on top.
2. `src/arch.py`: lighthouse, cottage, store, walls, path, steps, jetty.
3. `src/water.py`: the sea in six states.
4. `src/stage.py`: Blender Cycles renders each sea dry, wet and under the beam, with every light in its own group. `src/life2.py` renders boats and animals in place.
5. `src/develop.py`, `src/grade.py`, `src/batch.py`: lights are denoised and mixed in linear light for the hour, the weather and the season.
6. `src/fx.py`: clear layers. `src/engine/`: the widget's engine, view and tests.
