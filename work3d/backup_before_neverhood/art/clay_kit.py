"""Пластилин для Blender: материал и простая лепка. 1 единица = 100 пикселей кадра."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix, noise


def srgb(r, g, b):
    return tuple(((c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4) for c in (r, g, b)) + (1,)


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
