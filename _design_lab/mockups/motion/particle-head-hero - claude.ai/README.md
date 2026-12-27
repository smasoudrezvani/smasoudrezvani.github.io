# Particle head hero loop

Run `./run.sh` to rebuild everything (about 4 minutes on 2 CPU cores, no GPU).
It needs Python 3 with numpy and opencv-python, gcc, and ffmpeg with libx264 and libsvtav1.

| File | What it does |
|---|---|
| `build_head.py` | Blends and smooths the base mesh into a neutral head and marks the eyes, nose, lips, chin and ears |
| `particle_head.py` | The scene: particles, dotted sheets, web, dust, lighting, glow and fade to black |
| `render.c` | Fast drawing core used by `particle_head.py` |
| `encode.sh` | Lossless master to H.264 and AV1 |
| `check.py`, `seam.py` | Check specs, black borders and the loop seam |

Preview single frames with `python3 particle_head.py stills 0 60 120` (written to `build/`).

## Easy things to change in `particle_head.py`

- `CX, CY, S`: head position and size in pixels
- `YAW0, YAW1`: start angle (90 = profile facing right) and the furthest turn
- `SECS`: loop length
- `RAMP`: colours, from electric blue to ice white
- `SHEETS`: number, size and brightness of the dotted sheets
- `MASK`: how early the picture fades to black at each edge

Motion uses only whole cycles per loop, so keep the multipliers of `t` as whole numbers.

## 3-D model source and licence

`model/` holds the MakeHuman base mesh (`base.obj`, "hm08") and shape targets from
https://github.com/makehumancommunity/makehuman (folder `makehuman/data`).
Copyright holders Data Collection AB, Joel Palmius and Jonas Hauquier released these assets under
CC0 1.0 in September 2020, so commercial use is allowed and no credit is required.
The licence text is in `model/LICENSE.ASSETS.md`.

The head mixes six averaged male and female shapes, so it does not depict a real person.
No MakeHuman program code is used.
