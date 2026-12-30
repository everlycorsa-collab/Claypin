"""Крупные планы предметов для godot/assets/closeups.

blender -b --factory-startup -P art/props.py -- shelf cabinet laptop monitor small
Камера смотрит вдоль +Y, плоскость y=0 попадает в кадр ровно 100 пикселей на единицу.
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clay_kit import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot", "assets", "closeups")
I = Matrix.Identity(3)
DIST = 32.0
_mats = {}


def rot(x=0, y=0, z=0):
    return Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y") @ Matrix.Rotation(math.radians(x), 3, "X")


def mat(name, rgb, dark=0.7, **k):
    if name not in _mats:
        _mats[name] = clay(name, srgb(*rgb), dark, **k)
    return _mats[name]


def void(name="void", rgb=(14, 10, 9)):
    """Темнота в проёме: светится своим почти чёрным цветом и не ловит бликов."""
    if name not in _mats:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        n = m.node_tree.nodes
        e = n.new("ShaderNodeEmission")
        e.inputs[0].default_value = srgb(*rgb)
        out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
        m.node_tree.links.new(e.outputs[0], out.inputs["Surface"])
        _mats[name] = m
    return _mats[name]


def wood(name="wood", rgb=(122, 78, 56), grain=(0.22, 2.0, 3.2)):
    if name not in _mats:
        m = clay(name, srgb(*rgb), 0.5)
        n, l = m.node_tree.nodes, m.node_tree.links
        co = next(x for x in n if x.type == "TEX_COORD")
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = grain
        l.new(co.outputs["Object"], mp.inputs["Vector"])
        for x in [x for x in n if x.type == "TEX_NOISE"]:
            l.new(mp.outputs[0], x.inputs["Vector"])
        _mats[name] = m
    return _mats[name]


def brick(c, size, m, R=I, power=0.13):
    return box("b", Vector(c), R, [s / 2 for s in size], m, None, power)


def lathe(c, profile, m, k=64):
    pts = smooth_path([(r, 0, z) for r, z in profile], 7)
    rows = [[Vector((max(p.x, 0.01) * math.cos(a), max(p.x, 0.01) * math.sin(a), p.z)) + Vector(c)
             for a in (2 * math.pi * j / k for j in range(k))] for p in pts]
    v, f = rings(rows)
    return mesh("lathe", v, f, m, None, 0.05, 1.1, c[0])


def rod(a, b, r, m, end=None):
    return limb("rod", [Vector(a), (Vector(a) + Vector(b)) / 2, Vector(b)], [r, r, end or r], [r, r, end or r], (0.02, 1, 0.03), m, None, 20, 6, 0.015, a[0])


def text(s, c, size, m, R=I, depth=0.05, bevel=0.025):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth = s, size, depth, bevel
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(m)
    o = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(c) @ (R @ Matrix.Rotation(math.pi / 2, 3, "X")).to_4x4()
    return o


def wall(y, m, amp=0.10):
    n, w, h = 90, 17.0, 9.0
    vs, fs = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            p = Vector((-w + 2 * w * i / n, 0, -h + 2 * h * j / n))
            vs.append(p + Vector((0, y + amp * noise.noise(p * 0.9) + amp * 0.8 * noise.noise(Vector((p.x * 0.5, 7, p.z * 2.2))), 0)))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            fs.append((a, a + n + 1, a + n + 2, a + 1))
    return mesh("wall", vs, fs, m, None)


def plaster():
    return mat("plaster", (212, 176, 128), 0.8)


def light(loc, size, power, color):
    d = bpy.data.lights.new("a", "AREA")
    d.size, d.energy, d.color = size, power, color
    o = bpy.data.objects.new("a", d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def stage(w, h, transparent=False, key=1.0):
    sc = bpy.context.scene
    r = sc.render
    r.engine = "CYCLES"
    sc.cycles.samples = int(os.environ.get("SAMPLES", 64))
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    r.film_transparent = transparent
    r.resolution_x, r.resolution_y = w, h
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = next(x for x in world.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.60, 0.50, 0.46, 1)
    bg.inputs[1].default_value = 0.32
    light((-9, -13, 12), 5.0, 3600 * key, (1.0, 0.86, 0.68))
    light((12, -14, 2), 8.0, 500 * key, (0.85, 0.86, 1.0))
    cam = bpy.data.cameras.new("c")
    cam.sensor_fit = "HORIZONTAL"
    cam.angle = 2 * math.atan(w / 200.0 / DIST)
    o = bpy.data.objects.new("c", cam)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = (0, -DIST, 0), (math.pi / 2, 0, 0)
    sc.camera = o


def shoot(name, transparent=False):
    im = bpy.context.scene.render.image_settings
    im.file_format = "PNG" if transparent else "JPEG"
    im.color_mode = "RGBA" if transparent else "RGB"
    im.quality = 93
    bpy.context.scene.render.filepath = os.path.join(OUT, name + (".png" if transparent else ".jpg"))
    bpy.ops.render.render(write_still=True)


# ---------- полка ----------

def shelf():
    stage(2600, 1184)
    w = wood()
    gray, terra = mat("gray", (150, 134, 122)), mat("terra", (180, 104, 74))
    wall(1.5, plaster())
    for z in (1.60, -1.95, -5.35):
        brick((0, 0.1, z - 0.27), (17.4, 2.9, 0.54), w)
    # верх: сапог-ваза, яйцо на блюдце, модель офиса
    lathe((-5.6, 0.2, 1.62), [(1.45, 0), (1.55, 0.14), (1.15, 0.5), (0.72, 1.1), (0.62, 2.0), (0.68, 2.9), (0.70, 3.2), (0.3, 3.24)], gray)
    lathe((-2.9, 0.0, 1.62), [(0.62, 0), (0.98, 0.22), (0.98, 0.42), (0.55, 0.45), (0.50, 0.7), (0.52, 1.4), (0.36, 1.85), (0.05, 1.98)], gray)
    brick((4.5, 0.2, 1.72), (4.2, 2.0, 0.22), gray)
    brick((4.4, 0.3, 3.45), (2.7, 1.5, 3.4), gray)
    brick((4.2, 0.3, 5.25), (1.8, 1.0, 0.4), gray)
    hole = mat("hole", (72, 60, 56))
    for i in range(4):
        for j in range(5):
            brick((3.52 + i * 0.6, -0.46, 4.85 - j * 0.5), (0.40, 0.12, 0.28), hole, power=0.2)
    brick((4.42, -0.46, 2.15), (0.66, 0.12, 0.62), hole, power=0.2)
    # середина: книги
    for x, h, t, c, lean in ((-7.3, 2.75, 0.66, (196, 122, 74), 0), (-6.5, 2.62, 0.62, (134, 82, 62), 0), (-5.72, 2.6, 0.62, (74, 88, 122), -4), (-4.75, 2.6, 0.80, (126, 140, 72), -10)):
        brick((x, 0.0, -1.95 + h / 2), (t, 1.9, h), mat("bk%d" % c[0], c), rot(y=lean))
        for q in (-0.75, 0.75):
            brick((x, -0.93, -1.95 + h / 2 + q), (t * 0.85, 0.12, 0.10), mat("bk%d" % c[0], c), rot(y=lean))
    brick((-1.75, 0, -1.68), (3.0, 1.9, 0.52), gray, rot(y=0.5))
    brick((-1.65, 0, -1.18), (2.5, 1.7, 0.46), mat("sand", (206, 152, 92)), rot(z=5))
    # низ: кувшин и песочные часы
    lathe((-4.2, 0, -5.34), [(0.6, 0), (0.95, 0.35), (1.12, 0.9), (0.9, 1.45), (0.42, 1.85), (0.30, 2.3), (0.36, 2.62), (0.1, 2.64)], terra)
    for z in (-5.18, -2.95):
        brick((4.6, 0, z), (2.5, 1.5, 0.32), terra)
    for s in (-1, 1):
        rod((4.6 + s * 1.0, 0, -5.1), (4.6 + s * 0.85, 0, -3.0), 0.17, terra)
    lathe((4.6, 0, -5.04), [(0.55, 0), (0.66, 0.35), (0.42, 0.8), (0.12, 1.0), (0.42, 1.2), (0.62, 1.6), (0.52, 1.95), (0.1, 1.97)], mat("olive", (150, 146, 84)))
    # гайд стоит обложкой к нам; на полке остаётся его тень, сама книга снята отдельно
    R = rot(x=-9, y=3)
    c = Vector((3.2, -0.35, -0.42))
    before = set(bpy.data.objects)
    yellow, ink = mat("yellow", (226, 172, 58), 0.8), mat("ink", (52, 38, 34))
    brick(c + R @ Vector((0.06, 0.16, 0)), (2.36, 0.40, 2.78), mat("paper", (232, 216, 184), 0.85), R, 0.08)
    brick(c, (2.5, 0.16, 2.95), yellow, R, 0.08)
    f = lambda x, z: c + R @ Vector((x, -0.12, z))
    text("TERMINAL", f(0.02, 1.08), 0.46, ink, R)
    text("for teapots", f(0.02, 0.68), 0.36, mat("redink", (166, 54, 40)), R)
    pot = mat("pot", (70, 122, 128))
    ball("pot", f(0, -0.42), 0.56, pot, None, (1.1, 0.35, 0.86), 0.02)
    ball("lid", f(0, 0.10), 0.13, pot, None, (1, 0.8, 0.9), 0.01)
    rod(f(0.5, -0.45), f(0.95, 0.0), 0.13, pot, 0.09)
    limb("handle", [f(-0.5, -0.12), f(-0.92, -0.2), f(-0.9, -0.62), f(-0.5, -0.7)], [0.08] * 4, [0.08] * 4, (0, 1, 0), pot, None, 14, 6, 0.01)
    for s in (-0.2, 0.2):
        ball("eye", f(s, -0.36) + Vector((0, -0.18, 0)), 0.15, mat("eye", (236, 220, 184), 0.9), None, (1, 0.6, 1), 0.0)
        ball("pup", f(s + 0.03, -0.38) + Vector((0, -0.29, 0)), 0.055, ink, None, lump=0.0)
    book = set(bpy.data.objects) - before
    for o in book:
        o.visible_camera = False
    shoot("shelf")
    for o in bpy.data.objects:
        if o.type in ("MESH", "FONT"):
            o.visible_camera = o in book
    bpy.context.scene.render.film_transparent = True
    r = bpy.context.scene.render
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = 1430 / 2600, 1810 / 2600
    r.border_min_y, r.border_max_y = 380 / 1184, 740 / 1184
    shoot("guide", True)


# ---------- шкафчик за стеклом ----------

def cabinet():
    stage(2600, 1184)
    w, wv = wood(), wood("wood_v", grain=(3.2, 2.0, 0.22))
    wall(2.6, plaster())
    brick((0, 1.7, 0), (16, 0.3, 11), mat("back", (150, 142, 112), 0.8))
    for s in (-1, 1):
        brick((s * 8.1, 0, 0.1), (1.25, 3.4, 11.6), wv)
        brick((0, 0, 5.35 if s > 0 else -5.35), (17.4 if s > 0 else 18.6, 3.5 if s > 0 else 4.0, 1.05), w)
    brick((0, 0.2, 0.0), (15.2, 2.6, 0.18), mat("glass", (120, 140, 140), 0.85, rough=0.2))
    brick((0, -1.0, 0), (0.09, 0.1, 9.8), mat("seam", (190, 190, 170), 0.9, rough=0.2))
    brown, steel, dark = mat("brown", (150, 92, 68)), mat("steel", (112, 104, 98)), mat("dk", (66, 56, 52))
    # степлер
    brick((-4.3, 0, 0.42), (5.0, 1.4, 0.55), brown)
    brick((-6.2, 0, 1.15), (0.9, 1.2, 1.2), brown)
    brick((-4.2, 0, 1.75), (4.6, 0.8, 0.22), steel, rot(y=-9))
    brick((-4.2, 0, 2.35), (4.9, 1.15, 0.75), brown, rot(y=-14), 0.3)
    # часы на штампе
    brick((3.6, 0, 0.38), (5.2, 1.7, 0.5), dark)
    brick((3.9, 0.3, 1.6), (2.7, 1.0, 2.1), steel)
    rod((5.2, 0, 2.2), (6.4, -0.2, 2.35), 0.10, steel)
    rod((1.3, -0.4, 0.85), (2.6, -0.4, 1.15), 0.14, dark)
    for x in (3.1, 4.3, 5.4):
        lathe((x, -0.6, 0.6), [(0.34, 0), (0.36, 0.35), (0.22, 0.55), (0.26, 0.8), (0.05, 0.84)], steel)
    face = Vector((3.8, -0.45, 3.35))
    ball("rim", face + Vector((0, 0.1, 0)), 1.22, mat("copper", (126, 78, 62)), None, (1, 0.28, 1), 0.02)
    ball("dial", face, 1.02, mat("dial", (232, 218, 186), 0.9), None, (1, 0.28, 1), 0.01)
    for i in range(12):
        a = math.tau * i / 12
        p = face + Vector((math.sin(a) * 0.80, -0.21, math.cos(a) * 0.80))
        ball("tick", p, 0.075 if i % 3 == 0 else 0.045, dark, None, lump=0)
    rod(face + Vector((0, -0.34, 0)), face + Vector((0.36, -0.34, 0.42)), 0.045, dark)
    rod(face + Vector((0, -0.34, 0)), face + Vector((-0.34, -0.34, 0.24)), 0.06, dark)
    # дырокол
    brick((-4.3, 0, -4.45), (5.2, 1.7, 0.5), brown)
    brick((-5.6, 0, -3.5), (1.3, 1.3, 1.5), steel)
    brick((-4.1, 0, -2.65), (4.6, 1.3, 0.7), brown, rot(y=-6), 0.3)
    ball("knob", (-1.75, 0, -2.42), 0.48, brown, None)
    # машинка с зелёным листом
    brick((3.9, 0, -4.5), (5.4, 1.9, 0.45), dark)
    brick((3.9, 0.3, -3.6), (4.0, 1.2, 1.5), steel)
    rod((1.5, 0.1, -2.8), (6.3, 0.1, -2.8), 0.28, dark)
    brick((3.9, 0.35, -1.9), (2.7, 0.10, 2.3), mat("green", (146, 164, 84), 0.8), rot(x=-8, y=2))
    for j in range(3):
        for i in range(7):
            ball("key", (2.5 + i * 0.46 + j * 0.1, -0.55 - j * 0.24, -3.62 - j * 0.27), 0.17, mat("dial", (232, 218, 186)), None, (1, 0.8, 0.8), 0.01)
    shoot("cabinet")


# ---------- экраны ----------

def laptop():
    stage(2600, 1184)
    wall(3.0, plaster())
    al, key = mat("alu", (158, 150, 144), 0.85), mat("key", (92, 84, 82))
    brick((0, 0.22, 0.42), (17.2, 0.5, 10.3), al, power=0.09)
    brick((0, -0.02, 0.42), (15.9, 0.12, 9.1), mat("bezel", (44, 38, 38)), power=0.05)
    brick((0, -2.6, -5.55), (18.4, 5.4, 0.5), al)
    for j in range(4):
        for i in range(17):
            brick((-7.8 + i * 0.975, -0.9 - j * 0.85, -5.25), (0.82, 0.70, 0.24), key, power=0.3)
    brick((0, 0.3, -5.0), (14.5, 0.5, 1.3), key)
    ball("cam", (0, -0.1, 5.22), 0.09, key, None, lump=0)
    shoot("laptop")


def monitor():
    stage(2600, 1184)
    wall(3.2, plaster())
    beige, green = mat("beige", (196, 178, 156), 0.85), mat("grn", (120, 158, 92))
    brick((0, 1.2, 0.62), (16.4, 3.2, 10.6), beige, power=0.17)
    brick((0, -0.36, 0.82), (14.2, 0.30, 9.0), mat("rim", (84, 74, 70)), power=0.16)
    brick((0, -0.50, 0.82), (13.6, 0.20, 8.5), mat("crt", (34, 36, 32), 0.85), power=0.16)
    brick((0, 0.2, -5.6), (17.0, 3.6, 1.2), beige, power=0.15)
    brick((6.6, -1.62, -5.42), (0.9, 0.2, 0.5), green, power=0.25)
    brick((6.6, -0.42, -4.22), (0.8, 0.2, 0.28), green, power=0.25)
    for i in range(9):
        brick((-6.6 + i * 0.42, -1.62, -5.42), (0.16, 0.14, 0.5), mat("rim", (84, 74, 70)), power=0.3)
    shoot("monitor")


# ---------- мелочь: стрелка, шарик, кубик ----------

def small():
    white = mat("white", (238, 234, 228), 0.86, prints=0.5)
    def one(name, build, size):
        old = set(bpy.data.objects)
        build()
        bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = size
        bpy.context.scene.camera.data.angle = 2 * math.atan(size / 200.0 / DIST)
        shoot(name, True)
        for o in set(bpy.data.objects) - old:
            bpy.data.objects.remove(o, do_unlink=True)
    stage(256, 256, True)
    def arrow():
        lathe_m = mat("disc", (176, 178, 162), 0.85)
        ball("disc", (0, 0.3, 0), 1.12, lathe_m, None, (1, 0.25, 1), 0.05)
        limb("arrow", [(-0.26, -0.1, 0.55), (0.04, -0.12, 0.27), (0.36, -0.12, 0), (0.04, -0.12, -0.27), (-0.26, -0.1, -0.55)], [0.17] * 5, [0.13] * 5, (0, 1, 0), mat("arr", (62, 72, 72)), None, 20, 6, 0.02)
    one("arrow", arrow, 256)
    one("ball", lambda: ball("b", (0, 0, 0), 0.58, white, None, lump=0.05), 128)
    one("block", lambda: brick((0, 0, 0), (1.27, 1.0, 1.27), white, power=0.16), 128)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    globals()[sys.argv[sys.argv.index("--") + 1]]()
