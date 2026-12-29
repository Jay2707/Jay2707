Source for the pictures in the profile README. The whole page is one wire.

- `line.py` is the drawing.
- `scene.py` bends it into brass or a glowing filament and ray-traces it with Blender.
- `make.py` holds the words, sets the type and writes `art/`.
- `readme.py` writes the README, links included.

```bash
npm i && pip install bpy==5.3.1 numpy scipy pillow fonttools brotli
```

```bash
python scene.py day && python scene.py night && python make.py && python readme.py
```

It needs Python 3.13 and takes about twenty minutes without a graphics card.
