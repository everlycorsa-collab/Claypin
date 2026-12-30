"""Серверная: кирпичный подвал с трубами, стойками, вентилятором и щитком.

blender -b --factory-startup -P art/server_room.py -- room|parts
Камера поднята и сдвинута, поэтому плоскость y=0 всё равно ложится в кадр 100 пикселей на единицу.
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import props
from props import *

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot")
W, H = 3576, 1184
FAR, UP = 50.0, 8.0
FLOOR = -4.88   # линия, по которой ходит Клейпин (1080 px)
BACK = 3.4      # стена
leds = []
LOBBY = os.path.join(ROOT, "..", "assets", "source", "office_lobby_bg_level_1_mvp.png")
WIRES = [(92, 128, 74), (142, 134, 128), (84, 112, 150), (188, 106, 64)]  # как провода в лобби
_soft = {}
SATURATION, GAIN = 0.80, np.array([0.90, 0.875, 0.85], np.float32)


# ---------- материалы в стиле лобби ----------

def mat(name, rgb, dark=0.85, rough=0.55, **_):
    """Гладкий пластилин: крупные мягкие вмятины, без мелкой крошки."""
    if name in _soft:
        return _soft[name]
    m = clay("soft_" + name, srgb(*rgb), dark, 0.0, rough)
    noises = [x for x in m.node_tree.nodes if x.type == "TEX_NOISE"]
    noises[0].inputs["Scale"].default_value, noises[0].inputs["Detail"].default_value = 0.9, 1.5
    noises[1].inputs["Scale"].default_value, noises[1].inputs["Detail"].default_value = 1.9, 1.2
    bump = [x for x in m.node_tree.nodes if x.type == "BUMP"]
    bump[0].inputs["Strength"].default_value, bump[0].inputs["Distance"].default_value = 0.55, 0.16
    p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Subsurface Weight"].default_value = 0.22
    p.inputs["Specular IOR Level"].default_value = 0.28
    _soft[name] = m
    return m


def photo(name, crop, size, gain=1.3, turn=False, wrinkles=0.0):
    """Материал с куска фона лобби: та же штукатурка и то же дерево."""
    if name in _soft:
        return _soft[name]
    src = bpy.data.images.load(LOBBY, check_existing=True)
    src.colorspace_settings.name = "Non-Color"
    w, h = src.size
    px = np.empty(w * h * 4, np.float32)
    src.pixels.foreach_get(px)
    x0, y0, x1, y1 = crop
    px = px.reshape(h, w, 4)[h - y1:h - y0, x0:x1]
    im = bpy.data.images.new(name, x1 - x0, y1 - y0)
    im.pixels.foreach_set(px.copy().ravel())
    im.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = 0.6
    p.inputs["Specular IOR Level"].default_value = 0.25
    co, sep, com, mp, tex, mul = (n.new("ShaderNode" + t) for t in ("TexCoord", "SeparateXYZ", "CombineXYZ", "Mapping", "TexImage", "VectorMath"))
    l.new(co.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs["Z" if turn else "X"], com.inputs[0])
    l.new(sep.outputs["X" if turn else "Z"], com.inputs[1])
    if name == "floorwood":
        l.new(sep.outputs["Y"], com.inputs[1])
    mp.inputs["Scale"].default_value = (1 / size, (x1 - x0) / (y1 - y0) / size, 1)
    if wrinkles:
        wob, add, sub = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeVectorMath")
        wob.inputs["Scale"].default_value = 0.45
        sub.operation, sub.inputs[1].default_value = "SUBTRACT", (0.5, 0.5, 0.5)
        turned = n.new("ShaderNodeVectorRotate")
        turned.rotation_type, turned.inputs["Angle"].default_value = "Z_AXIS", math.radians(38)
        scaled = n.new("ShaderNodeVectorMath")
        scaled.operation, scaled.inputs["Scale"].default_value = "SCALE", 1.3
        l.new(co.outputs["Object"], wob.inputs["Vector"])
        l.new(wob.outputs["Color"], sub.inputs[0])
        l.new(sub.outputs[0], scaled.inputs[0])
        l.new(com.outputs[0], turned.inputs["Vector"])
        l.new(turned.outputs[0], add.inputs[0])
        l.new(scaled.outputs[0], add.inputs[1])
        l.new(add.outputs[0], mp.inputs[0])
    else:
        l.new(com.outputs[0], mp.inputs[0])
    tex.image, tex.extension = im, "MIRROR"
    l.new(mp.outputs[0], tex.inputs[0])
    mul.operation = "SCALE"
    mul.inputs["Scale"].default_value = gain
    l.new(tex.outputs[0], mul.inputs[0])
    l.new(mul.outputs[0], p.inputs["Base Color"])
    if wrinkles:  # мягкие косые складки, как на стенах лобби
        nz, wm, b = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapping"), n.new("ShaderNodeBump")
        wm.inputs["Rotation"].default_value = (0, math.radians(52), 0)
        wm.inputs["Scale"].default_value = (0.6, 1, 1.35)
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 0.8, 2.0, 0.5
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = wrinkles, 0.35
        l.new(co.outputs["Object"], wm.inputs[0])
        l.new(wm.outputs[0], nz.inputs["Vector"])
        l.new(nz.outputs[0], b.inputs["Height"])
        l.new(b.outputs[0], p.inputs["Normal"])
    _soft[name] = m
    return m


def plank_wood(turn=False):
    return photo("postwood" if turn else "beamwood", (1585, 700, 1785, 1010), 2.6, 1.35, not turn)


def wood(name="wood", *a, **k):
    return plank_wood()


def at(px, py, y=0.0):
    """Точка на глубине y, которая попадёт в пиксель (px, py)."""
    k = (FAR + y) / FAR
    return Vector(((px - W / 2) / 100 * k, y, UP + ((H / 2 - py) / 100 - UP) * k))


def pixel(p):
    k = FAR / (FAR + p[1])
    return round(p[0] * k * 100 + W / 2), round(H / 2 - (UP + (p[2] - UP) * k) * 100)


def camera():
    cam = bpy.context.scene.camera
    cam.location = (0, -FAR, UP)
    cam.data.angle = 2 * math.atan(W / 200.0 / FAR)
    cam.data.shift_y = -UP / (W / 100.0)
    cam.data.clip_end = 300


def pipe(points, r, m, y=2.4, joints=()):
    pts = [at(px, py, y) for px, py in points]
    limb("pipe", pts, [r] * len(pts), [r] * len(pts), (0, 1, 0.02), m, None, 24, 8, 0.02, points[0][0])
    for px, py, horizontal in joints:
        c = at(px, py, y)
        size = (0.34, r * 2.7, r * 2.7) if horizontal else (r * 2.7, r * 2.7, 0.34)
        brick(c, size, m, power=0.35)


def cable(points, r, m):
    pts = [Vector(p) for p in points]
    limb("cable", pts, [r] * len(pts), [r] * len(pts), (0.1, 1, 0.2), m, None, 14, 7, 0.0, 1)


def masonry():
    """Штукатурка, как в лобби, местами отвалилась до кирпича. Столбы и балка из того же дерева."""
    n, w, vs, fs = 110, 21.0, [], []
    for i in range(n + 1):
        for j in range(n + 1):
            p = Vector((-w + 2 * w * i / n, 0, -6.5 + 14.5 * j / n))
            vs.append(p + Vector((0, BACK + 0.16 * noise.noise(p * 0.55), 0)))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            fs.append((a, a + n + 1, a + n + 2, a + 1))
    mesh("wall", vs, fs, photo("plaster_l", (2712, 262, 3215, 445), 7.4, 1.12, wrinkles=0.6), None)
    tones = [mat("brick%d" % i, c) for i, c in enumerate([(150, 100, 76), (138, 90, 70), (162, 112, 84)])]
    rng = np.random.default_rng(5)
    for cx, cz, rx, rz in ((-10.4, 1.3, 2.2, 1.7), (3.3, -2.9, 2.6, 1.35), (13.6, 1.0, 2.6, 1.9), (-4.6, 4.6, 2.4, 1.0)):
        for row in range(-4, 5):
            for col in range(-3, 4):
                x, z = cx + (col + (0.5 if row % 2 else 0)) * 1.42, cz + row * 0.74
                if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 < 1.0 + rng.uniform(-0.25, 0.2):
                    brick((x, BACK - 0.05, z), (1.33 + rng.uniform(-0.1, 0.05), 0.5, 0.65), tones[rng.integers(3)], rot(y=rng.uniform(-2.5, 2.5)), 0.28)
    post, beam = plank_wood(True), plank_wood()
    for px in (-60, 832, 3262):
        brick((at(px, 0, BACK - 0.35).x, BACK - 0.35, 0.8), (0.78, 0.7, 11.8), post, power=0.12)
    brick((0, BACK - 0.45, 5.75), (44, 0.9, 0.9), beam, power=0.12)
    brick((0, BACK - 0.35, FLOOR + 0.24), (44, 0.4, 0.55), beam, power=0.15)


def floor():
    m = photo("floorwood", (950, 1022, 1950, 1092), 13.0, 1.35)
    rng = np.random.default_rng(3)
    brick((0, -3, FLOOR - 0.75), (46, 16, 0.6), mat("under", (44, 30, 25)))
    for j in range(9):
        x = -22.0 - rng.uniform(0, 5)
        while x < 22:
            w = rng.uniform(6, 10)
            brick((x + w / 2, BACK - 0.9 - j * 1.42, FLOOR - 0.36), (w - 0.05, 1.39, 0.4), m, rot(x=rng.uniform(-0.5, 0.5)), 0.08)
            x += w


def rack(px0, px1, top, body, lean=0.0, seed=0):
    rng = np.random.default_rng(seed)
    y = 1.4
    a, b = at(px0, 1000, y - 0.9), at(px1, 1000, y - 0.9)
    w, h = b.x - a.x, at(0, top, y - 0.9).z - FLOOR
    base = Vector(((a.x + b.x) / 2, y, FLOOR))
    R = rot(y=lean)
    P = lambda x, d, z: base + R @ Vector((x, d, z))
    dark = mat("rackdark", (58, 50, 48))
    brick(P(0, 0.1, h / 2), (w, 1.8, h), body, R, 0.07)
    brick(P(0, -0.78, h / 2 + 0.05), (w - 0.5, 0.16, h - 0.6), dark, R, 0.07)
    fronts = [mat("u%d" % i, c) for i, c in enumerate([(98, 88, 84), (116, 102, 92), (86, 80, 82)])]
    z = 0.62
    while z < h - 0.85:
        t = rng.choice([0.62, 0.62, 0.95])
        brick(P(0, -0.92, z + t / 2), (w - 0.66, 0.22, t - 0.10), fronts[rng.integers(3)], R, 0.12)
        for i in range(5):  # прорези
            brick(P(-w * 0.10 + i * 0.17, -1.04, z + t / 2), (0.07, 0.05, t * 0.5), dark, R, 0.3)
        for i in range(3):
            leds.append(pixel(P(-w / 2 + 0.58 + i * 0.22, -1.08, z + t / 2)))
        brick(P(w / 2 - 0.62, -1.06, z + t / 2), (0.36, 0.14, 0.20), mat("latch", (184, 134, 72)), R, 0.3)
        z += t
    for s in (-1, 1):
        brick(P(s * (w / 2 - 0.35), 0, 0.10), (0.5, 1.7, 0.3), dark, R)
    return P, w, h


def hatch():
    cx = 430
    stone = mat("stone", (160, 138, 116))
    y = BACK - 0.75
    foot = FLOOR
    c = at(cx, 1000, y)
    k = (FAR + y) / FAR
    r = 1.22 * k
    spring = foot + 1.75
    pts = [(c.x - r, foot)] + [(c.x - r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, 21)] + [(c.x + r, foot)]
    mesh("hole", [(x, y - 0.12, z) for x, z in pts], [tuple(range(len(pts)))], void(), None)
    for i in range(9):  # арка из камней
        a = math.pi * (i + 0.5) / 9
        brick((c.x - (r + 0.33) * math.cos(a), y - 0.15, spring + (r + 0.33) * math.sin(a)), (0.66, 0.8, 0.60), stone, rot(y=math.degrees(a)), 0.2)
    for s in (-1, 1):
        for j in range(3):
            brick((c.x + s * (r + 0.33), y - 0.15, foot + 0.3 + j * 0.6), (0.70 + 0.1 * (j % 2), 0.8, 0.57), stone, power=0.2)
    p = at(cx, 560, BACK - 0.75)
    brick(p, (3.3, 0.22, 1.15), mat("signplate", (176, 152, 128)), rot(y=-3), 0.1)
    ink = mat("darkink", (58, 40, 34))
    text("BACKDOOR", p + Vector((0, -0.16, 0.17)), 0.50, ink, rot(y=-3), 0.02, 0.006)
    text("(shhh...)", p + Vector((0, -0.16, -0.27)), 0.36, ink, rot(y=-3), 0.02, 0.006)


def fusebox():
    y = BACK - 0.9
    c = at(2590, 700, y)
    box_m, dark = mat("fbox", (164, 142, 122)), mat("fdark", (72, 52, 44))
    brick(c, (3.5, 1.1, 4.6), box_m, power=0.10)
    brick(c + Vector((0, -0.58, 0)), (3.0, 0.16, 4.1), mat("fdoor", (186, 146, 78)), power=0.09)
    brick(c + Vector((1.15, -0.74, 0.1)), (0.24, 0.24, 0.9), dark, power=0.3)
    # молния
    z = [(0.1, 1.25), (-0.55, 0.1), (-0.05, 0.1), (-0.3, -0.95), (0.55, 0.45), (0.05, 0.45), (0.45, 1.25)]
    n = len(z)
    f, b = [c + Vector((x - 0.1, -0.80, q)) for x, q in z], [c + Vector((x - 0.1, -0.60, q)) for x, q in z]
    mesh("bolt", f + b, [tuple(range(n))[::-1]] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mat("bolt", (164, 72, 50)), None)
    text("DANGER", c + Vector((0, -0.70, -1.45)), 0.50, dark, depth=0.02, bevel=0.008)
    for i, col in enumerate(WIRES):
        x = 2470 + i * 78
        pts = [at(x + 40 * math.sin(i * 2), -60, y), at(x - 26 + 18 * i, 160, y - 0.1), at(x + 14, 330, y), at(x, 475, y)]
        limb("wire", pts, [0.15] * 4, [0.15] * 4, (0, 1, 0), mat("wire%d" % i, col), None, 18, 8, 0.02, i)
        brick(at(x, 470, y), (0.46, 0.5, 0.34), dark, power=0.3)


def bucket():
    c = at(3010, 1040, 0.9)
    c.z = FLOOR
    tin = mat("tin", (140, 128, 120))
    lathe(c, [(0.85, 0), (0.92, 0.1), (1.12, 1.5), (1.24, 1.62), (1.18, 1.72), (1.02, 1.66), (0.2, 1.55)], tin)
    goo = mat("goo", (150, 104, 74))
    ball("goo", c + Vector((0, 0, 1.62)), 1.0, goo, None, (1, 1, 0.5), 0.12)
    ball("goo", c + Vector((-0.35, -0.2, 2.0)), 0.5, goo, None, (1, 1, 0.7), 0.08)
    limb("spill", [c + Vector((0.7, -0.75, 1.7)), c + Vector((0.8, -0.98, 1.3)), c + Vector((0.76, -0.95, 0.75))], [0.2, 0.17, 0.2], [0.14] * 3, (0, 1, 0), goo, None, 16, 6, 0.03)
    ball("puddle", c + Vector((0.9, -0.9, 0.0)), 0.8, goo, None, (1.3, 0.8, 0.12), 0.05)
    brass = mat("copper", (166, 98, 70))
    pipe([(3640, 470), (3300, 470), (3090, 474), (3016, 520), (3010, 640)], 0.36, brass, 1.0, [(3200, 470, True), (3010, 636, False)])
    ball("drip", at(3010, 662, 1.0), 0.28, goo, None, (1, 1, 1.1), 0.03)


def junk():
    beige, dark = mat("beige", (184, 162, 140)), mat("crtglass", (54, 50, 48), rough=0.4)
    def crt(px, z, y, s, R):
        c = Vector((at(px, 0, y).x, y, z))
        brick(c, (2.6 * s, 1.8, 2.1 * s), beige, R, 0.16)
        brick(c + R @ Vector((0, -0.92, 0.08)), (2.1 * s, 0.14, 1.55 * s), dark, R, 0.18)
        return c, R
    crt(3385, FLOOR + 1.12, 1.6, 1.05, rot(z=-7))
    crt(3330, FLOOR + 3.18, 1.7, 0.92, rot(z=10, y=4))
    c, R = crt(3480, FLOOR + 0.85, -0.6, 0.8, rot(z=-16, y=-3))
    for s in (-0.35, 0.35):  # крестики вместо глаз
        for t in (45, -45):
            Q = R @ rot(y=t)
            brick(c + R @ Vector((s, -1.02, 0.18)), (0.42, 0.06, 0.09), mat("deadgreen", (134, 160, 96)), Q, 0.3)
    brick(c + R @ Vector((0, -1.02, -0.25)), (0.6, 0.06, 0.08), mat("deadgreen", (134, 160, 96)), R, 0.3)


def slate():
    """Грифельная доска, на которую игра лепит порядок проводов."""
    y = BACK - 0.7
    c = at(2160, 640, y)
    brick(c, (3.4, 0.28, 1.9), wood("slatewood", (140, 96, 66)), rot(y=2), 0.1)
    brick(c + Vector((0, -0.14, 0)), (2.95, 0.14, 1.45), mat("slate", (62, 56, 52)), rot(y=2), 0.08)
    text("WIRES", c + Vector((-0.1, -0.24, 0.42)), 0.42, mat("chalk", (214, 208, 190), 0.9), rot(y=2), 0.01, 0.004)
    for s in (-1, 1):
        cable([c + Vector((s * 1.3, 0, 0.9)), c + Vector((s * 0.7, 0.1, 1.5)), c + Vector((0, 0.1, 1.95))], 0.035, mat("rope", (150, 126, 90)))
    ball("nail", c + Vector((0, 0, 1.97)), 0.09, mat("fdark", (72, 52, 44)), None, lump=0)


def fan_hole():
    y = BACK - 0.55
    c = at(2160, 270, y)
    rim = mat("rim", (154, 136, 120))
    ball("dark", c + Vector((0, -0.02, 0)), 1.6, void(), None, (1, 0.04, 1), 0)
    pts = [c + Vector((1.62 * math.cos(a), -0.1, 1.62 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 17)]
    limb("ring", pts, [0.22] * 17, [0.22] * 17, (0, 1, 0), rim, None, 20, 6, 0.02)


def ceiling_pipes():
    copper, green, gray = mat("copper", (166, 98, 70)), mat("pgreen", (108, 124, 84)), mat("pgray", (152, 134, 118))
    pipe([(-80, 62), (900, 58), (1900, 66), (2900, 56), (3660, 62)], 0.42, gray, 2.0, [(520, 60, True), (1500, 63, True), (2380, 62, True), (3250, 58, True)])
    pipe([(-80, 158), (500, 160), (690, 166), (742, 220), (746, 600), (746, 1010)], 0.27, copper, 2.1, [(300, 160, True), (746, 420, False), (746, 940, False)])
    pipe([(3660, 176), (3300, 172), (2950, 168), (2900, 120), (2896, -40)], 0.24, green, 2.2, [(3120, 170, True)])
    # вентиль
    c = at(746, 690, 1.5)
    red = mat("valve", (170, 74, 54))
    pts = [c + Vector((0.62 * math.cos(a), -0.25, 0.62 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 13)]
    limb("wheel", pts, [0.12] * 13, [0.12] * 13, (0, 1, 0), red, None, 16, 6, 0.015)
    for a in (0, 60, 120):
        d = rot(y=a) @ Vector((0.6, 0, 0))
        rod(c + d + Vector((0, -0.25, 0)), c - d + Vector((0, -0.25, 0)), 0.07, red)


def grade(path):
    """Приводит яркость и насыщенность к фону лобби и растягивает до размера комнаты."""
    im = bpy.data.images.load(path, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    rgb = px[:, :3]
    gray = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    rgb = gray[:, None] + (rgb - gray[:, None]) * SATURATION
    px[:, :3] = np.clip(rgb * GAIN, 0, 1)
    out = bpy.data.images.new("graded", w, h)
    out.colorspace_settings.name = "Non-Color"
    out.pixels.foreach_set(px.ravel())
    if w != W:
        out.scale(W, H)
    out.filepath_raw, out.file_format = path, "JPEG"
    out.save(quality=93)
    print("MEAN", px[:, :3].mean(0) * 255, "STD", px[:, :3].std(0) * 255)


def room():
    stage(W, H)
    camera()
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    bg = next(x for x in bpy.context.scene.world.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.72, 0.60, 0.50, 1)
    bg.inputs[1].default_value = 0.62
    def lamp(px, py, y, size, power, color, aim):
        light(at(px, py, y), size, power, color)
        o = max((o for o in bpy.data.objects if o.type == "LIGHT"), key=lambda o: o.name)
        o.rotation_euler = (aim - o.location).to_track_quat("-Z", "Y").to_euler()
    lamp(900, -900, -17, 13, 5200, (1.0, 0.88, 0.72), at(1000, 700, 2))
    lamp(2700, -900, -17, 13, 5200, (1.0, 0.88, 0.72), at(2500, 700, 2))
    masonry()
    floor()
    ceiling_pipes()
    hatch()
    cream, blue, red = mat("rcream", (172, 152, 132)), mat("rblue", (104, 112, 126)), mat("rrust", (150, 94, 72))
    A = rack(900, 1230, 300, cream, 0, 1)
    B = rack(1262, 1600, 190, blue, 0, 2)
    C = rack(1650, 1930, 430, red, 3.5, 3)
    sag = [mat("wire%d" % i, c, 0.8) for i, c in enumerate(WIRES)]
    for i in range(4):  # спагетти между стойками и потолком
        y = 0.9 - i * 0.06
        cable([at(1000 + i * 40, 300, 1.4), at(1010 + i * 46, 210 - i * 14, 1.2), at(1150 + i * 40, 150 + i * 10, 1.4), at(1310 + i * 30, 192, 1.4)], 0.085, sag[i])
        cable([at(1480 + i * 32, 190, 1.4), at(1600 + i * 24, 130 + i * 16, 1.2), at(1730 + i * 18, 300 + i * 22, 1.1), at(1770 + i * 26, 432, 1.4)], 0.085, sag[(i + 1) % 4])
        cable([Vector((at(1590 - i * 30, 0, 0.3).x, 0.35, FLOOR + 0.55)), Vector((at(1640, 0, 0).x, -0.2 - i * 0.3, FLOOR + 0.07)), Vector((at(1900 + i * 20, 0, 0).x, -0.9 - i * 0.35, FLOOR + 0.05)), Vector((at(2250, 0, 0).x, 0.1 - i * 0.42, FLOOR + 0.05)), Vector((at(2480 + i * 50, 0, 0).x, 1.3, FLOOR + 0.06)), at(2500 + i * 55, 935, 2.3)], 0.085, sag[(i + 2) % 4])
    fan_hole()
    slate()
    fusebox()
    bucket()
    junk()
    im = bpy.context.scene.render
    im.resolution_percentage = int(os.environ.get("PCT", 100))
    props.OUT = os.path.join(ROOT, "assets")
    shoot("server_room")
    grade(os.path.join(props.OUT, "server_room.jpg"))
    with open(os.path.join(ROOT, "scripts", "server_leds.gd"), "w", encoding="utf8", newline="\n") as f:
        f.write("class_name ServerLeds\n## Где на фоне серверной лампочки. Файл пишет art/server_room.py.\n\nconst AT: Array[Vector2] = [%s]\n" % ", ".join("Vector2(%d, %d)" % p for p in leds))


def parts():
    """Вентилятор и зелёный сосед, который выглядывает из-за стойки."""
    props.OUT = os.path.join(ROOT, "assets", "closeups")
    stage(320, 320, True, 0.6)
    tin = mat("tinfan", (150, 134, 120))
    for i in range(4):
        R = rot(y=i * 90)
        limb("blade", [R @ Vector((0.15, 0, 0)), R @ Vector((0.75, -0.05, 0.12)), R @ Vector((1.36, 0, 0.05))], [0.16, 0.42, 0.36], [0.07] * 3, (0, 1, 0.25), tin, None, 20, 8, 0.02, i)
    ball("hub", (0, -0.12, 0), 0.30, mat("copper", (166, 98, 70)), None, lump=0.02)
    shoot("fan", True)
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    g = mat("gob", (92, 160, 78), 0.7)
    ball("body", (0, 0, -0.45), 0.95, g, None, (0.85, 0.7, 1.15), 0.06)
    for s in (-1, 1):
        limb("ear", [(0.32 * s, 0, 0.45), (0.5 * s, 0, 0.95), (0.62 * s, 0, 1.4)], [0.2, 0.15, 0.07], [0.14, 0.1, 0.06], (0, 1, 0), g, None, 16, 6, 0.02)
        ball("eye", (0.27 * s, -0.62, 0.12), 0.25, mat("eye", (236, 220, 184), 0.9), None, lump=0.01)
        ball("pupil", (0.27 * s + 0.07, -0.86, 0.1), 0.09, mat("ink", (40, 30, 28)), None, lump=0)
    limb("mouth", [(-0.22, -0.7, -0.38), (0.02, -0.76, -0.47), (0.28, -0.7, -0.36)], [0.04] * 3, [0.05] * 3, (0, 1, 0), mat("ink", (40, 30, 28)), None, 12, 6, 0)
    shoot("neighbour", True)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    globals()[sys.argv[sys.argv.index("--") + 1]]()
