"""Клейпин как кукла: каждая поза лепится заново по числам и снимается одним кадром.

blender -b --factory-startup -P claypin.py -- <режим> [кадры]
Единица = 100 пикселей исходного стикера 512x512, ноль на полу между ступнями, лицо смотрит в -Y.
"""
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def srgb(r, g, b):
    return tuple(((c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in (r, g, b)) + (1,)


# ---------- материалы ----------

def clay(name, color, dark=0.72, prints=0.25, rough=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = rough
    p.inputs["Subsurface Weight"].default_value = 0.08
    p.inputs["Subsurface Radius"].default_value = (0.12, 0.07, 0.05)
    p.inputs["Specular IOR Level"].default_value = 0.35
    co = n.new("ShaderNodeTexCoord")
    patches = n.new("ShaderNodeTexNoise")  # неровный замес цвета
    patches.inputs["Scale"].default_value = 1.6
    patches.inputs["Detail"].default_value = 5
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[0].color = tuple(c * dark for c in color[:3]) + (1,)
    ramp.color_ramp.elements[1].color = color
    l.new(co.outputs["Object"], patches.inputs["Vector"])
    l.new(patches.outputs[0], ramp.inputs[0])
    l.new(ramp.outputs[0], p.inputs["Base Color"])
    dents = n.new("ShaderNodeTexNoise")
    dents.inputs["Scale"].default_value = 4.5
    dents.inputs["Detail"].default_value = 5
    l.new(co.outputs["Object"], dents.inputs["Vector"])
    ridges = n.new("ShaderNodeTexWave")  # отпечатки пальцев
    ridges.inputs["Scale"].default_value = 3.2
    ridges.inputs["Distortion"].default_value = 16
    ridges.inputs["Detail"].default_value = 1.5
    l.new(co.outputs["Object"], ridges.inputs["Vector"])
    b1 = n.new("ShaderNodeBump")
    b1.inputs["Strength"].default_value = 0.6
    b1.inputs["Distance"].default_value = 0.08
    b2 = n.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = prints * 0.3
    b2.inputs["Distance"].default_value = 0.02
    l.new(dents.outputs[0], b1.inputs["Height"])
    l.new(ridges.outputs[1], b2.inputs["Height"])
    l.new(b1.outputs[0], b2.inputs["Normal"])
    l.new(b2.outputs[0], p.inputs["Normal"])
    return m


def materials():
    return {
        "body": clay("body", srgb(142, 135, 176), 0.50),
        "wing": clay("wing", srgb(108, 106, 158), 0.55),
        "lid": clay("lid", srgb(98, 78, 104), 0.7),
        "eye": clay("eye", srgb(222, 202, 162), 0.82, 0.15, 0.45),
        "dark": clay("dark", srgb(52, 38, 32), 0.7, 0.1),
        "lash": clay("lash", srgb(92, 68, 62), 0.7),
        "lips": clay("lips", srgb(196, 104, 74), 0.68),
        "leg": clay("leg", srgb(126, 78, 52), 0.52),
        "board": clay("board", srgb(104, 92, 76), 0.65),
        "t_yellow": clay("t_yellow", srgb(182, 150, 66), 0.6),
        "t_green": clay("t_green", srgb(112, 116, 70), 0.6),
        "t_teal": clay("t_teal", srgb(44, 104, 104), 0.6),
        "t_red": clay("t_red", srgb(146, 62, 46), 0.6),
        "t_blue": clay("t_blue", srgb(72, 88, 122), 0.6),
    }


# ---------- лепка ----------

def mesh(name, verts, faces, mat, parent, lump=0.0, lump_scale=1.3, seed=0.0):
    if lump:
        off = Vector((seed * 7.1, seed * 3.3, seed * 5.7))
        verts = [Vector(v) for v in verts]
        verts = [v + noise.noise_vector(v * lump_scale + off) * lump for v in verts]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    return ob


def rings(rows, close=True):
    """Поверхность из колец одинакового размера, концы стянуты в точку."""
    k = len(rows[0])
    verts = [v for r in rows for v in r]
    faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)
             for i in range(len(rows) - 1) for j in range(k)]
    if close:
        faces += [tuple(range(k))[::-1], tuple((len(rows) - 1) * k + j for j in range(k))]
    return verts, faces


def smooth_path(points, steps):
    p = [Vector(x) for x in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for s in range(steps):
            t = s / steps
            a, b, c, d = p[i - 1:i + 3]
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


def limb(name, points, wide, thick, flat, mat, parent, seg=28, steps=10, lump=0.03, seed=0.0):
    """Колбаска вдоль кривой. wide и thick: полуширины в узлах, flat: направление тонкой стороны."""
    path = smooth_path(points, steps)
    n = len(path)
    knots = np.linspace(0, 1, len(points))
    flat = Vector(flat)
    rows = []
    for i, c in enumerate(path):
        t = i / (n - 1)
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        side = d.cross(flat).normalized()
        up = side.cross(d).normalized()
        w, h = np.interp(t, knots, wide), np.interp(t, knots, thick)
        rows.append([c + side * math.cos(a) * w + up * math.sin(a) * h for a in (2 * math.pi * j / seg for j in range(seg))])
    # скруглённые концы
    def cap(center, row, d, r):
        res = []
        for q in (0.35, 0.65, 0.85, 0.96):
            res.append([center + (v - center) * math.sqrt(1 - q * q) + d * r * q for v in row])
        return res
    d0, d1 = (path[0] - path[1]).normalized(), (path[-1] - path[-2]).normalized()
    rows = cap(path[0], rows[0], d0, wide[0])[::-1] + rows + cap(path[-1], rows[-1], d1, wide[-1])
    v, f = rings(rows)
    return mesh(name, v, f, mat, parent, lump, 1.6, seed)


PROFILE = [(1.27, 0.02), (1.29, 0.34), (1.35, 0.62), (1.47, 0.88), (1.65, 1.08), (1.95, 1.23), (2.35, 1.30),
           (2.85, 1.24), (3.4, 1.09), (3.9, 0.90), (4.3, 0.68), (4.55, 0.48), (4.70, 0.28), (4.77, 0.02)]
DEPTH = 0.93


def radius_at(z):
    zs, rs = zip(*PROFILE)
    return float(np.interp(z, zs, rs))


def on_body(x, z, out=0.0):
    r = radius_at(z)
    s = max(0.0, 1 - (x / r) ** 2)
    return Vector((x, -(r * DEPTH * math.sqrt(s)) - out, z))


def body(mat, parent):
    zs = [p[0] for p in PROFILE]
    pts = smooth_path([(r, 0, z) for z, r in PROFILE], 6)
    k = 72
    rows = [[Vector((max(p.x, 0.01) * math.cos(a), max(p.x, 0.01) * DEPTH * math.sin(a), p.z))
             for a in (2 * math.pi * j / k for j in range(k))] for p in pts]
    v, f = rings(rows)
    return mesh("body", v, f, mat, parent, 0.085, 1.0, 1)


def ball(name, c, r, mat, parent, scale=(1, 1, 1), lump=0.02, keep=None, seed=0.0):
    rows = []
    for i in range(33):
        a = math.pi * (0.004 + 0.992 * i / 32)
        rows.append([Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))) * r
                     for b in (2 * math.pi * j / 48 for j in range(48))])
    if keep:
        rows = [w for w in rows if keep(w[0].z / r)]
    v, f = rings(rows)
    v = [Vector((p.x * scale[0], p.y * scale[1], p.z * scale[2])) + Vector(c) for p in v]
    return mesh(name, v, f, mat, parent, lump, 2.0, seed)


def box(name, c, R, half, mat, parent, power=0.22):
    """Брусок со скруглёнными углами."""
    e = lambda v: math.copysign(abs(v) ** power, v)
    rows = []
    for i in range(25):
        a = math.pi * (0.002 + 0.996 * i / 24)
        rows.append([Vector((e(math.sin(a)) * e(math.cos(b)) * half[0], e(math.sin(a)) * e(math.sin(b)) * half[1], e(math.cos(a)) * half[2]))
                     for b in (2 * math.pi * j / 48 for j in range(48))])
    v, f = rings(rows)
    return mesh(name, [Vector(c) + R @ p for p in v], f, mat, parent, 0.05, 1.2, 6)


def fuse(objs, voxel=0.03, smooth=10):
    """Слепить детали в один кусок с мягкими швами."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = objs[0]
    r = o.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    s = o.modifiers.new("s", "SMOOTH")
    s.iterations, s.factor = smooth, 0.5
    return o


def face(M, parent, gaze):
    for s in (-1, 1):
        c = Vector((0.37 * s, -0.42, 4.50))
        ball("eye", c, 0.375, M["eye"], parent, lump=0.012, seed=s)
        g = Vector((gaze[0], -1, gaze[1])).normalized()
        ball("pupil", c + g * 0.355, 0.075, M["dark"], parent, lump=0.0)
        # нижнее веко: валик под глазом
        rim = [c + Vector((math.sin(t) * 0.36, -0.20 * math.cos(t) - 0.02, -0.12 - math.cos(t) * 0.235)) for t in np.linspace(-1.35, 1.35, 7)]
        limb("lid", rim, [0.04, 0.06, 0.07, 0.075, 0.07, 0.06, 0.04], [0.04, 0.06, 0.07, 0.075, 0.07, 0.06, 0.04], (0, 1, 0), M["lid"], parent, 14, 5, 0.012, s)
        for i in range(5):  # ресницы веером за глазом
            a = math.radians(-8 + i * 21) * s
            root = c + Vector((math.sin(a) * 0.30, 0.16, math.cos(a) * 0.30))
            tip = c + Vector((math.sin(a) * (0.50 + 0.05 * (i % 2)), 0.14 + 0.05 * (i % 2), math.cos(a) * (0.53 + 0.05 * (i % 2))))
            mid = (root + tip) / 2 + Vector((0.03 * s, 0.03, 0.02))
            limb("lash", [root, mid, tip], [0.085, 0.07, 0.035], [0.08, 0.065, 0.035], (0, 1, 0), M["lash"], parent, 12, 5, 0.012, i)
    xs = (-0.68, -0.45, -0.2, 0, 0.2, 0.45, 0.68)
    up = (3.99, 3.87, 3.80, 3.78, 3.80, 3.87, 3.99)
    lo = (3.93, 3.69, 3.565, 3.535, 3.565, 3.69, 3.93)
    limb("lip_up", [on_body(x, z, 0.05) for x, z in zip(xs, up)], [0.07, 0.10, 0.115, 0.105, 0.115, 0.10, 0.07],
         [0.07, 0.12, 0.14, 0.14, 0.14, 0.12, 0.07], (0, 1, 0), M["lips"], parent, 20, 6, 0.015, 2)
    limb("lip_lo", [on_body(x, z, 0.05) for x, z in zip(xs, lo)], [0.07, 0.12, 0.145, 0.15, 0.145, 0.12, 0.07],
         [0.07, 0.14, 0.17, 0.18, 0.17, 0.14, 0.07], (0, 1, 0), M["lips"], parent, 20, 6, 0.015, 3)


def tie(M, parent):
    rng = np.random.default_rng(4)
    knot = on_body(0, 2.82, 0.06)
    ball("knot", knot, 0.15, M["t_yellow"], parent, (1.1, 0.6, 0.95), 0.03, seed=3)
    for dx, dz, k in ((-0.13, 0.05, "t_yellow"), (0.15, 0.06, "t_yellow"), (0.17, -0.05, "t_green"), (-0.05, -0.13, "t_blue")):
        ball("knot", knot + Vector((dx, 0, dz)), 0.075, M[k], parent, (1.2, 0.7, 0.8), 0.02, seed=dx)
    zs = (2.66, 2.4, 2.1, 1.8, 1.62, 1.46)
    limb("tie", [on_body(0, z, 0.03) for z in zs], [0.09, 0.16, 0.23, 0.29, 0.25, 0.07], [0.05] * 6, (0, 1, 0.0),
         M["t_green"], parent, 24, 6, 0.02, 4)
    keys = ["t_yellow", "t_teal", "t_red", "t_blue", "t_green", "t_teal", "t_red", "t_yellow"]
    for i in range(30):  # пёстрые лепёшки по всему галстуку
        z = rng.uniform(1.52, 2.62)
        w = float(np.interp(z, zs[::-1], [0.03, 0.21, 0.25, 0.19, 0.12, 0.05]))
        x = rng.uniform(-w, w)
        r = rng.uniform(0.05, 0.11)
        ball("dab", on_body(x, z, 0.075), r, M[keys[i % 8]], parent, (rng.uniform(0.7, 1.6), 0.30, rng.uniform(0.7, 1.5)), 0.06, seed=i)
    ball("splash", on_body(0.02, 1.82, 0.08), 0.13, M["t_teal"], parent, (1.2, 0.35, 0.9), 0.05, seed=9)
    for i in range(9):  # звёздочка на галстуке
        a = 2 * math.pi * i / 9
        p = [on_body(0.02 + math.cos(a) * q, 1.82 + math.sin(a) * q * 0.9, 0.10) for q in (0.06, 0.13, 0.2)]
        limb("ray", p, [0.03, 0.024, 0.012], [0.03, 0.024, 0.012], (0, 1, 0), M["t_teal"], parent, 8, 3, 0.005, i)


def leg(M, root, s, foot, pitch, hip_z, turn):
    """foot: положение ступни (x, y, z), pitch: наклон носка вниз, turn: разворот носка наружу."""
    ankle = Vector(foot) + Vector((0, 0.05, 0.30))
    hip = Vector((0.46 * s, 0.0, hip_z))
    knee = (hip + ankle) / 2 + Vector((0.03 * s, -0.10 - 0.5 * max(0, foot[2]), 0))
    parts = [limb("leg", [hip, knee, ankle, ankle - Vector((0, 0.03, 0.14))], [0.19, 0.155, 0.17, 0.23], [0.19, 0.155, 0.17, 0.23],
                  (0, 1, 0.01), M["leg"], root, 20, 7, 0.03, s)]
    R = Matrix.Rotation(turn * s, 3, "Z") @ Matrix.Rotation(pitch, 3, "X")
    for a, ln in ((-0.75, 0.60), (-0.05, 0.72), (0.65, 0.62), (2.9, 0.24)):
        d = Vector((math.sin(a), -math.cos(a), 0))
        pts = [Vector((0, 0.02, 0.17)), d * ln * 0.55 + Vector((0, 0, 0.13)), d * ln + Vector((0, 0, 0.115))]
        pts = [ankle + R @ (p - Vector((0, 0, 0.30))) for p in pts]
        parts.append(limb("toe", pts, [0.18, 0.125, 0.155], [0.15, 0.10, 0.12], (0, 0, 1), M["leg"], root, 16, 6, 0.02, a))
    return fuse(parts, 0.028, 8)


# ---------- позы ----------

REST_R = [(-0.95, 0.05, 3.52), (-1.30, 0.02, 3.05), (-1.55, -0.02, 2.45), (-1.62, -0.05, 1.98)]
ARM_W, ARM_T = [0.20, 0.25, 0.25, 0.13], [0.17, 0.15, 0.13, 0.09]

POSES = {
    "hi": dict(yaw=0, right=REST_R, left=[(1.00, 0.22, 3.30), (1.38, 0.22, 3.58), (1.68, 0.20, 4.05), (1.92, 0.16, 4.52)],
               left_w=[0.34, 0.42, 0.38, 0.19], gaze=(0, 0)),
    "main": dict(yaw=-38, x=0.45, right=[(-0.95, -0.2, 3.30), (-1.36, -0.75, 3.0), (-1.45, -1.35, 2.62), (-1.22, -1.72, 2.36)],
                 left=[(0.92, -0.15, 3.15), (1.34, -0.45, 2.72), (1.12, -1.05, 2.40), (0.66, -1.36, 2.42)],
                 left_w=[0.34, 0.33, 0.29, 0.25], right_w=[0.22, 0.24, 0.23, 0.24], left_t=[0.26, 0.28, 0.25, 0.22], right_t=[0.18, 0.18, 0.17, 0.16],
                 gaze=(-0.35, 0.05), props=True),
}


def walk_pose(i, n=8):
    ph = 2 * math.pi * i / n
    feet = []
    for s, p in ((-1, ph), (1, ph + math.pi)):
        c = math.cos(p)          # +1: нога впереди
        lift = max(0.0, -math.sin(p))  # перенос назад-вперёд по воздуху
        pitch = 0.55 * max(0.0, math.sin(p + 2.4)) * (1 if lift > 0.05 else 0) - 0.25 * max(0, c - 0.8)
        feet.append(((0.40 * s, -0.62 * c, 0.42 * lift), pitch))
    swing = math.cos(ph)
    def arm(s, k):  # рука качается навстречу ноге
        return [(0.92 * s, 0.0, 3.40), (1.28 * s, -0.10 - 0.30 * k, 2.92), (1.42 * s, -0.12 - 0.72 * k, 2.42), (1.36 * s, -0.12 - 0.98 * k, 2.06)]
    return dict(yaw=62, feet=feet, right=arm(-1, -swing), left=arm(1, swing), gaze=(0.0, 0.0),
                bob=0.10 * abs(math.sin(ph)) - 0.05, roll=0.05 * math.sin(ph), lean=0.05, twist=0.10 * swing)


def build(pose, M):
    root = bpy.data.objects.new("root", None)
    bpy.context.collection.objects.link(root)
    trunk = bpy.data.objects.new("trunk", None)
    bpy.context.collection.objects.link(trunk)
    trunk.parent = root
    b = body(M["body"], trunk)
    arms = []
    for key, s in (("right", -1), ("left", 1)):
        pts = [Vector(p) for p in pose[key]]
        out = (pts[1] - Vector((0, 0, pts[1].z)))
        d = (pts[-1] - pts[0]).normalized()
        flat = Vector((0, 1, 0)) if abs(d.y) < 0.5 else out.normalized()
        if key + "_t" not in pose and pose.get("feet"):
            flat = Vector((s, 0, 0.2))
        arms.append(limb(key, pts, pose.get(key + "_w", ARM_W), pose.get(key + "_t", ARM_T), flat, M["body" if pose.get("props") else "wing"], trunk, 28, 10, 0.04, s))
    if pose.get("props"):  # плечи вмазаны в туловище
        fuse([b] + arms, 0.032, 8)
    face(M, trunk, pose["gaze"])
    tie(M, trunk)
    if pose.get("props"):
        back = Matrix.Rotation(-math.radians(pose["yaw"]), 3, "Z")  # ориентируем относительно камеры
        c = back @ Vector((-1.74, -1.50, 2.66))
        R = back @ Matrix.Rotation(math.radians(20), 3, "Z") @ Matrix.Rotation(math.radians(-14), 3, "Y") @ Matrix.Rotation(math.radians(-10), 3, "X")
        box("board", c, R, (0.50, 0.06, 0.50), M["board"], trunk)
        h = Vector(pose["left"][-1])
        limb("pen", [h + Vector((-0.10, -0.24, -0.12)), h + Vector((0.16, -0.26, 0.14)), h + Vector((0.44, -0.24, 0.44))],
             [0.05, 0.095, 0.10], [0.05, 0.095, 0.10], (0, 1, 0), M["board"], trunk, 14, 5, 0.01, 7)
    feet = pose.get("feet") or [((-0.52, -0.05, 0), 0), ((0.48, -0.05, 0), 0)]
    bob = pose.get("bob", 0)
    for s, (f, pitch) in zip((-1, 1), feet):
        leg(M, root, s, f, pitch, 1.62 + bob, 0.12 if pose.get("feet") else 0.38)
    pivot = Matrix.Translation((0, 0, 1.4))
    trunk.matrix_local = Matrix.Translation((0, 0, bob)) @ pivot @ Matrix.Rotation(pose.get("twist", 0), 4, "Z") \
        @ Matrix.Rotation(pose.get("roll", 0), 4, "Y") @ Matrix.Rotation(pose.get("lean", 0), 4, "X") @ pivot.inverted()
    root.rotation_euler.z = math.radians(pose["yaw"])
    root.location.x = pose.get("x", 0)
    return root


# ---------- съёмка ----------

def stage(samples, size=512):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.render.use_persistent_data = False
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.50, 0.46, 0.55, 1)
    bg.inputs[1].default_value = 0.42
    def area(loc, size, power, color):
        d = bpy.data.lights.new("a", "AREA")
        d.size, d.energy, d.color = size, power, color
        o = bpy.data.objects.new("a", d)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 2.4)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area((-5, -6, 8), 3.4, 820, (1.0, 0.90, 0.76))   # тёплый ключевой
    area((6, -5, 3), 5.0, 110, (0.80, 0.84, 1.0))    # холодный заполняющий
    area((3, 6, 6), 3.0, 420, (1.0, 0.82, 0.66))     # контровой
    cam = bpy.data.cameras.new("c")
    cam.type, cam.ortho_scale = "ORTHO", 5.22
    o = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(o)
    tilt = math.radians(7)
    o.location = Vector((0, -20 * math.cos(tilt), 2.49 + 20 * math.sin(tilt)))
    o.rotation_euler = (math.pi / 2 - tilt, 0, 0)
    sc.camera = o


def shoot(name, pose, M):
    before = set(bpy.data.objects)
    build(pose, M)
    bpy.context.scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects) - before:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.orphans_purge(do_recursive=False) if False else None


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    stage(int(os.environ.get("SAMPLES", 48)))
    M = materials()
    for what in args:
        if what.startswith("walk"):
            i = int(what[4:])
            shoot("walk_%d" % (i + 1), walk_pose(i), M)
        else:
            shoot(what, POSES[what], M)
