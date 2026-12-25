# kit3d: 3D shots for NO WAY.

Use this for the opening shot and one or two big moments per video. Everything else stays 2D (counters, maps, timelines, captions).

## Token rules
1. Read only this file and the closest example set. Don't open `set3d.py` unless something errors.
2. Reuse a set before writing one. A new set should be 10-25 lines.
3. Check with ONE `still` (small, seconds to render). Fix everything you see in one pass. At most two looks.
4. Then run `final` once, in the background, and don't poll it. Don't print render logs (`2>&1 | grep Error`).
5. If a new object will be reused, add it to `set3d.py` as a function and add a line below.

## Make a shot
```bash
pip install bpy opencv-python-headless OpenEXR     # once; bpy needs its matching Python version
python3 kit3d/town_1908.py OUT still               # OUT/0000.png
python3 kit3d/town_1908.py OUT final               # key frames + depth + shot.json
```
In the episode (PIL, 1080x1920), then draw text on it and let the usual grade and captions run:
```python
from plate3d import Plate
P = Plate("OUT")
def s_hook(t):
    img = P.at(t)            # PIL RGBA; t is seconds from the start of this shot
    ...                      # hook text, labels
    return K.from_img(img)
```
Grade that keeps the 3D light: `dict(keep_color=.8, contrast=1.08, grain=.035, flicker=.012, dust=True)`.
Load one Plate per process. Only the camera moves: `Plate` assumes nothing in the scene does. For moving objects, render every frame, or animate a still in Google Flow.

## Example sets
| File | Use for |
|---|---|
| `town_1908.py` | towns, farms, the West, 1880-1920. Add `golden`, `overcast` or `night` as a last argument |
| `arena.py` | sports, crowds, concerts, speeches |
| `cars.py` | cars, products, any object under studio light |

## Building blocks (meters, +Y is away from the camera)
- Outdoors: `street()` `house(x,y,LEFT|RIGHT,w,d,wall=0-4,two=,front=,porch=,tower=)` `water_tower(x,y)` `fences()` `poles()` `grass()` `tree(x,y,h)` `light('golden'|'overcast'|'night')`
- Indoors / studio: `dark_room()` `floor(col,rough)` `lamp(loc,at,power,color,size|cone=)` `glow_wall(x,y,z,r,col,power)` `crowd(y,rows,wide)`
- Subjects: `figure(x,y,'stand'|'walk'|'jump',height,rot,hat=)` `car(x,y,rot,col,'modern'|'vintage')`
- Shapes: `box(mat,x0,x1,y0,y1,z0,z1)` `cyl(mat,x,y,z0,z1,r0,r1)` `paint(name,rgb,rough,emit)` `mat(name,rgb,rough,'siding'|'shingle'|'road'|'ground')`
- Anything detailed (planes, ships, animals): `load_model('file.glb',x,y,rot,size=meters)`. Use CC0 models and note the source in `sources.md`.
- Last line: `shoot(cam_start,cam_end,yaw=(deg,deg),seconds=,lens=35,shift=)`. Higher `shift` shows more sky.

## Look
Light from behind the subject, warm key, long shadows, a slow push-in. Leave room for the hook (y 220-520) and captions (y 1230-1470).
People stay generic: no real likenesses, jersey numbers, logos or car badges. Keep the ILLUSTRATION label.
