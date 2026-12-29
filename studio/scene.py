"""Ray-traces the wire on its wall with Blender. python scene.py day|night [strip ...] -> out/*.npy (linear light)
For the night header it also renders each stretch of 'jay' lit on its own, so make.py can move light along the wire."""
import math
import os
import random
import sys
from pathlib import Path
import bpy
import numpy as np
import line

OUT = Path(__file__).parent / 'out'
PAD = 32  # page units rendered beyond each cut, so neighbouring strips denoise alike
PARTS = 14  # stretches of the name that can light separately
mode, only = sys.argv[1], sys.argv[2:]
night = mode == 'night'
SCALE = float(os.environ.get('SCALE', 2))  # SCALE=1 for a quick look
SAMPLES = 48 if night else 32
TOP = dict(line.CUTS)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.view_settings.view_transform = 'Raw'
c = sc.cycles
c.samples, c.use_denoising, c.denoiser, c.max_bounces = SAMPLES, True, 'OPENIMAGEDENOISE', 4
c.sample_clamp_indirect = 8
sc.render.image_settings.file_format = 'OPEN_EXR'
sc.render.image_settings.color_depth = '32'


def material(name, colour, rough, metal=0.0, glow=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = rough, metal
    if glow:
        b.inputs['Emission Color'].default_value = (*glow[0], 1)
        b.inputs['Emission Strength'].default_value = glow[1]
    return m


def add(name, data, mat, x=0, y=0, z=0):
    o = bpy.data.objects.new(name, data)
    o.location = (x, y, z)
    if mat:
        data.materials.append(mat)
    sc.collection.objects.link(o)
    return o


# the wall: plaster with a fine grain and slow trowel marks
wall = material('wall', (.075, .070, .066) if night else (.76, .70, .61), .92)
n = wall.node_tree
pos, prev = n.nodes.new('ShaderNodeNewGeometry'), None
for scale, dist, detail in ((.55, .10, 3), (4.5, .012, 5), (38, .0035, 4)):
    tex, bump = n.nodes.new('ShaderNodeTexNoise'), n.nodes.new('ShaderNodeBump')
    tex.inputs['Scale'].default_value, tex.inputs['Detail'].default_value = scale, detail
    bump.inputs['Distance'].default_value = dist
    n.links.new(pos.outputs['Position'], tex.inputs['Vector'])
    n.links.new(tex.outputs[0], bump.inputs['Height'])
    if prev:
        n.links.new(prev.outputs[0], bump.inputs['Normal'])
    prev = bump
n.links.new(prev.outputs[0], n.nodes['Principled BSDF'].inputs['Normal'])
me = bpy.data.meshes.new('wall')
me.from_pydata([(-20, 20, 0), (30, 20, 0), (30, -62, 0), (-20, -62, 0)], [], [(3, 2, 1, 0)])
add('wall', me, wall)

# the wire, standing a little off the wall
P = line.smooth(line.wire())
arc_z = lambda i: .19 + .055 * math.sin(i / 23) + .035 * math.sin(i / 9.3 + 1)
end = next(i for i, p in enumerate(P) if p[0] > 740)  # where the name hands over to the rest
brass = material('brass', (.83, .53, .20), .24, 1)
WARM = (1, .40, .10)


def strand(name, a, b, mat):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', .034, 4, True
    s = cu.splines.new('POLY')
    s.points.add(b - a - 1)
    s.points.foreach_set('co', [v for i in range(a, b) for v in (P[i][0] / 100, -P[i][1] / 100, arc_z(i), 1)])
    s.use_smooth = True
    return add(name, cu, mat)


glows = []
if night:
    for k in range(PARTS):
        glows.append(material(f'part{k}', (.3, .2, .1), .4, 0, (WARM, 1)))
        strand(f'part{k}', end * k // PARTS, end * (k + 1) // PARTS + 1, glows[-1])
    glows.append(material('rest', (.3, .2, .1), .4, 0, (WARM, 1)))
    strand('rest', end, len(P), glows[-1])
else:
    strand('wire', 0, len(P), brass)

for x, y, r in line.BEADS:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r / 100, location=(x / 100, -y / 100, .2))
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(glows[-1] if night else brass)

w = sc.world = bpy.data.worlds.new('w')
w.use_nodes = True
bg = w.node_tree.nodes['Background']
bg.inputs[0].default_value, bg.inputs[1].default_value = ((.30, .36, .50, 1), .55) if night else ((.90, .90, .96, 1), .62)
if not night:
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy, sun.color, sun.angle = 4.4, (1, .85, .64), math.radians(2.0)
    so = add('sun', sun, None)
    so.rotation_euler = (math.radians(-38), math.radians(-46), 0)
    # something for the brass to reflect
    for x, size, e in ((-9, 5, 260), (16, 4, 120)):
        for y in range(-42, 6, 8):
            a = bpy.data.lights.new('card', 'AREA')
            a.shape, a.size, a.size_y, a.energy = 'RECTANGLE', size, 8, e * 1.5
            o = add('card', a, None, x, y, 7)
            o.rotation_euler = (0, math.radians(-52 if x < 0 else 52), 0)
            o.visible_diffuse = False
    # leaves outside the window: never seen, only their shadows
    rnd = random.Random(3)
    leaf = bpy.data.meshes.new('leaf')
    ring = [(.5 - .5 * math.cos(t), .16 * math.sin(t) * (1.15 - .3 * math.cos(t)), .03 * math.sin(2 * t)) for t in [i * math.pi / 8 for i in range(16)]]
    leaf.from_pydata(ring, [], [list(range(16))])
    leaf.materials.append(material('leaf', (.05, .08, .03), .9))
    LIGHT = so.rotation_euler.to_matrix() @ __import__('mathutils').Vector((0, 0, 1))
    for px, py, ang, count, size in ((880, 30, 196, 13, 1.45), (900, 470, 200, 11, 1.3), (-60, 1300, -8, 13, 1.35), (900, 2070, 190, 13, 1.35), (900, 2900, 186, 13, 1.45), (900, 3960, 170, 13, 1.45)):
        for i in range(count):
            t = i / count
            a = math.radians(ang + 26 * t)
            x, y = px / 100 + math.cos(a) * t * 4.2, -py / 100 + math.sin(a) * t * 4.2
            z = 5.2
            o = bpy.data.objects.new('leaf', leaf)
            sc.collection.objects.link(o)
            o.location = (x + LIGHT.x / LIGHT.z * z, y + LIGHT.y / LIGHT.z * z, z)
            o.rotation_euler = (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), a + (1 if i % 2 else -1) * rnd.uniform(.5, .85))
            o.scale = (size * (1.15 - .6 * t),) * 3
            o.visible_camera = o.visible_glossy = o.visible_diffuse = False

cam = bpy.data.cameras.new('cam')
cam.type = 'ORTHO'
sc.camera = add('cam', cam, None, 0, 0, 30)


def shoot(name, y0, y1, scale):
    y0, y1 = y0 - PAD, y1 + PAD
    sc.render.resolution_x, sc.render.resolution_y = round(line.W * scale), round((y1 - y0) * scale)
    cam.ortho_scale = max(line.W, y1 - y0) / 100
    sc.camera.location = (line.W / 200, -(y0 + y1) / 200, 30)
    sc.render.filepath = str(OUT / f'{name}.exr')
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath)
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], -1)[::-1, :, :3]
    p = round(PAD * scale)
    np.save(OUT / f'{name}.npy', a[p:-p].astype(np.float16))
    bpy.data.images.remove(im)
    Path(sc.render.filepath).unlink()


def power(fn):
    for i, m in enumerate(glows):
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = fn(i)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    G = 4.2
    for (name, y0), (_, y1) in zip(line.CUTS, line.CUTS[1:]):
        if only and name not in only:
            continue
        if name == 'name' and night:
            c.samples = 32
            for k in range(PARTS + 1):  # 0..13 the name, 14 the rest of the wire and the beads
                bg.inputs[1].default_value = .55 if k == PARTS else 0
                power(lambda i: G if i == k else 0)
                shoot(f'name-night-{k}', y0, y1, 1.5)
            c.samples = SAMPLES
            bg.inputs[1].default_value = .55
        power(lambda i: G)
        shoot(f'{name}-{mode}', y0, y1, SCALE)
