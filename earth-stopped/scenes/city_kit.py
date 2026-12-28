"""Detailed street assets for the human-scale shots: lofted cars, leafed trees, jointed people, built facades.

Everything is modelled here; meshes are shared between instances so that detail stays cheap to path-trace.
"""
import math, random
import bpy
from mathutils import Vector, Matrix

rng = random.Random(11)
_meshes = {}


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def empty(loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new("e", None))
    o.location = loc
    if parent:
        o.parent = parent
    return o


def inst(me, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(me.name, me)
    o.location, o.scale, o.rotation_euler = loc, scale, rot
    if parent:
        o.parent = parent
    return link(o)


def make_mesh(name, verts, faces, mats, smooth=True, mat_index=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.use_smooth = smooth
        if mat_index:
            p.material_index = mat_index[i]
    me.update()
    return me


# ---------------------------------------------------------------- surface detail
def weather(m, scale=1.0, colour=0.22, rough=0.12, bump=0.0, bump_scale=None):
    """Break up a flat material: large colour stains, uneven gloss and optional relief."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")

    def noise(s, detail):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = s, detail
        n.inputs["Roughness"].default_value = 0.65
        L.new(geo.outputs["Position"], n.inputs["Vector"])
        return n.outputs["Fac"]

    def remap(src, lo, hi):
        n = N.new("ShaderNodeMapRange")
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = 0.3, 0.7
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = lo, hi
        L.new(src, n.inputs["Value"])
        return n.outputs["Result"]

    base = tuple(b.inputs["Base Color"].default_value)
    if colour and not b.inputs["Base Color"].is_linked:
        mix = N.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*[c * (1 - colour) for c in base[:3]], 1)
        mix.inputs["B"].default_value = (*[min(c * (1 + colour), 1) for c in base[:3]], 1)
        L.new(remap(noise(0.35 * scale, 8), 0, 1), mix.inputs["Factor"])
        L.new(mix.outputs["Result"], b.inputs["Base Color"])
    if rough and not b.inputs["Roughness"].is_linked:
        r = b.inputs["Roughness"].default_value
        L.new(remap(noise(1.3 * scale, 6), max(r - rough, 0.02), min(r + rough, 1)), b.inputs["Roughness"])
    if bump:
        bp = N.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, bump
        L.new(noise(bump_scale or 30 * scale, 4), bp.inputs["Height"])
        L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def coat(m, amount=1.0):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Coat Weight"].default_value = amount
    b.inputs["Coat Roughness"].default_value = 0.04
    return m


# ---------------------------------------------------------------- cars
def _loft(rows, mats, name, index_of=None, sub=2):
    """rows: list of cross sections (y, half-width, z bottom, z shoulder, z top, top half-width)."""
    verts, faces = [], []
    for y, w, zb, zs, zt, wt in rows:
        ring = [(0, zb), (w * 0.82, zb), (w, zb + 0.10), (w * 1.01, zs), (w * 0.93, zs + 0.07), (wt, zt - 0.03), (wt * 0.6, zt), (0, zt + 0.012)]
        ring += [(-x, z) for x, z in ring[-2:0:-1]]
        verts += [(x, y, z) for x, z in ring]
    n = len(verts) // len(rows)
    idx = []
    for j in range(len(rows) - 1):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
            idx.append(index_of(j, i, n) if index_of else 0)
    faces.append(tuple(range(n))[::-1])
    faces.append(tuple((len(rows) - 1) * n + i for i in range(n)))
    idx += [0, 0]
    me = make_mesh(name, verts, faces, mats, mat_index=idx)
    o = link(bpy.data.objects.new(name, me))
    mod = o.modifiers.new("s", "SUBSURF")
    mod.levels = mod.render_levels = sub
    return o


def _wheel(M):
    if "wheel" not in _meshes:
        verts, faces, idx = [], [], []
        # profile revolved about the axle (x): tyre with rounded shoulder, then recessed rim
        prof = [(-0.13, 0.22), (-0.13, 0.30), (-0.10, 0.345), (-0.05, 0.36), (0.05, 0.36), (0.10, 0.345), (0.13, 0.30), (0.125, 0.245), (0.095, 0.235), (0.06, 0.215), (0.055, 0.06), (0.085, 0.045)]
        n = 40
        for a in range(n):
            ang = a / n * 2 * math.pi
            verts += [(x, r * math.cos(ang), r * math.sin(ang)) for x, r in prof]
        m = len(prof)
        for a in range(n):
            for i in range(m - 1):
                b = (a + 1) % n
                faces.append((a * m + i, b * m + i, b * m + i + 1, a * m + i + 1))
                spoke = i == 9 and (a % 8) >= 3                       # gaps between five spokes
                idx.append(2 if spoke else 0 if i < 7 else 1)
        faces.append(tuple(a * m + m - 1 for a in range(n)))
        idx.append(1)
        _meshes["wheel"] = make_mesh("wheel", verts, faces, [M["tyre"], M["rim"], M["void"]], mat_index=idx)
    return _meshes["wheel"]


def car(paint, M, kind=None):
    kind = kind or rng.choice(("saloon", "saloon", "hatch", "suv", "suv"))
    key = ("car", kind, paint.name)
    if key not in _meshes:
        h = {"saloon": 1.0, "hatch": 1.02, "suv": 1.14}[kind]
        body = [(-2.24, .62, .46, .66, .84, .52), (-2.14, .86, .34, .74, .96, .70), (-1.80, .93, .30, .78, 1.00, .76), (-1.45, .95, .46, .80, 1.00, .78),
                (-1.05, .93, .25, .78, .98, .77), (0.0, .93, .24, .76, .91, .77), (1.05, .93, .25, .73, .86, .76), (1.45, .95, .46, .74, .87, .75),
                (1.82, .92, .30, .72, .83, .70), (2.14, .84, .33, .62, .72, .60), (2.24, .58, .42, .54, .60, .42)]
        body = [(y, w, zb, zs * (1 if h == 1 else 1.05), zt * (1 if h == 1 else 1.06), wt) for y, w, zb, zs, zt, wt in body]
        roofline = {"saloon": [(-1.50, .97), (-1.05, 1.22), (-.62, 1.42), (-.05, 1.47), (.45, 1.40), (.80, 1.22), (1.34, .74)],
                    "hatch": [(-2.02, .98), (-1.80, 1.32), (-1.30, 1.48), (-.30, 1.51), (.40, 1.43), (.80, 1.22), (1.34, .74)],
                    "suv": [(-2.10, 1.04), (-1.95, 1.56), (-1.45, 1.70), (-.30, 1.73), (.35, 1.66), (.80, 1.38), (1.34, .76)]}[kind]
        cab = [(y, .85, .66, min(zt - .14, .90), zt, .64 if zt > 1.15 else .76) for y, zt in roofline]

        def glazing(j, i, n):
            top = i in (5, 6, 7, 8)                      # faces of the roof strip
            side = i in (4, n - 5)
            if j in (0, len(cab) - 2) or j == len(cab) - 3:
                return 1                                 # windscreen and rear window wrap over the top
            if side:
                return 1
            return 0 if top or j else 1
        a = _loft(body, [paint], "body")
        b = _loft(cab, [paint, M["carglass"]], "cab", glazing)
        _meshes[key] = (a.data, b.data)
        bpy.data.objects.remove(a)
        bpy.data.objects.remove(b)
    root = empty()
    for me in _meshes[key]:
        o = inst(me, parent=root)
        mod = o.modifiers.new("s", "SUBSURF")
        mod.levels = mod.render_levels = 2
    for x in (-0.84, 0.84):
        for y in (-1.45, 1.45):
            inst(_wheel(M), (x, y, 0.36), parent=root, rot=(0, 0, 0 if x > 0 else math.pi))
            box(M["void"], (x * 0.93, y, 0.42), (0.12, 0.86, 0.56), parent=root)
        box(paint, (x * 0.87, -0.28, 1.12), (0.04, 0.09, 0.40), (0, -x * 0.30, 0), parent=root, bevel=0.015)  # B pillar
        for dy in (-0.45, 0.62):                                     # door seams
            box(M["void"], (x * 1.105, dy, 0.66), (0.004, 0.012, 0.56), parent=root)
        box(paint, (x * 1.16, 0.92, 1.03), (0.22, 0.13, 0.13), parent=root, bevel=0.04)  # mirrors
        box(M["rim"], (x * 1.11, -0.25, 0.86), (0.015, 0.20, 0.035), parent=root)          # handles
    for x in (-0.56, 0.56):
        box(M["tail"], (x, -2.225, 0.80), (0.36, 0.06, 0.11), parent=root, bevel=0.025)
        box(M["head"], (x, 2.215, 0.64), (0.34, 0.07, 0.09), parent=root, bevel=0.025)
    box(M["void"], (0, 2.23, 0.47), (0.95, 0.05, 0.14), parent=root, bevel=0.02)
    box(M["plate"], (0, -2.245, 0.62), (0.52, 0.02, 0.12), parent=root)
    return root


def box(material, loc, size, rot=(0, 0, 0), parent=None, bevel=0.0):
    key = ("box", material.name, tuple(round(s, 3) for s in size) if bevel else None, round(bevel, 3))
    if key not in _meshes:
        sx, sy, sz = (size if bevel else (1, 1, 1))
        x, y, z = sx / 2, sy / 2, sz / 2
        v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        _meshes[key] = make_mesh("box", v, f, [material], smooth=False)
    o = inst(_meshes[key], loc, (1, 1, 1) if bevel else size, rot, parent)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = bevel, 2
    return o


def tube(material, r0, r1, length, seg=12, key=None):
    """Tapered cylinder from the origin down -z."""
    key = key or ("tube", material.name, round(r0, 3), round(r1, 3), round(length, 3))
    if key not in _meshes:
        v, f = [], []
        for z, r in ((0, r0), (-length, r1)):
            v += [(r * math.cos(i / seg * 2 * math.pi), r * math.sin(i / seg * 2 * math.pi), z) for i in range(seg)]
        for i in range(seg):
            j = (i + 1) % seg
            f.append((i, seg + i, seg + j, j))
        f.append(tuple(range(seg)))
        f.append(tuple(range(seg, 2 * seg))[::-1])
        _meshes[key] = make_mesh("tube", v, f, [material])
    return _meshes[key]


def ball(material):
    key = ("ball", material.name)
    if key not in _meshes:
        v, f, n, m = [], [], 20, 12
        for j in range(m + 1):
            a = -math.pi / 2 + math.pi * j / m
            v += [(0.5 * math.cos(a) * math.cos(i / n * 2 * math.pi), 0.5 * math.cos(a) * math.sin(i / n * 2 * math.pi), 0.5 * math.sin(a)) for i in range(n)]
        for j in range(m):
            for i in range(n):
                f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        _meshes[key] = make_mesh("ball", v, f, [material])
    return _meshes[key]


# ---------------------------------------------------------------- people
def _torso(cloth, length_key):
    key = ("torso", cloth.name)
    if key not in _meshes:
        rings = [(0.90, .150, .105), (1.00, .148, .108), (1.12, .135, .095), (1.28, .172, .118), (1.40, .200, .112), (1.47, .185, .095), (1.52, .075, .065)]
        n, v, f = 16, [], []
        for z, a, b in rings:
            v += [(a * math.cos(i / n * 2 * math.pi), b * math.sin(i / n * 2 * math.pi), z) for i in range(n)]
        for j in range(len(rings) - 1):
            for i in range(n):
                f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        f.append(tuple(range(n))[::-1])
        f.append(tuple((len(rings) - 1) * n + i for i in range(n)))
        _meshes[key] = make_mesh("torso", v, f, [cloth])
    return _meshes[key]


def person(cloth, M, s=1.0):
    """Returns (root, legs); each leg is a hip empty whose child `knee` bends as it swings."""
    root = empty()
    root.scale = (s, s, s)
    trouser = rng.choice(M["trousers"])
    skin = rng.choice(M["skins"])
    legs = []
    for x in (-0.095, 0.095):
        hip = empty((x, 0, 0.93), root)
        inst(tube(trouser, 0.088, 0.062, 0.44), parent=hip)
        knee = empty((0, 0, -0.44), hip)
        knee["knee"] = True
        inst(tube(trouser, 0.062, 0.045, 0.43), parent=knee)
        box(M["shoe"], (0, 0.055, -0.45), (0.105, 0.27, 0.085), parent=knee, bevel=0.035)
        legs.append(hip)
    inst(_torso(cloth, 0), parent=root)
    for x in (-1, 1):
        shoulder = empty((x * 0.215, 0, 1.43), root)
        shoulder.rotation_euler = (0, -x * 0.09, 0)
        inst(ball(cloth), (-x * 0.012, 0, -0.01), (0.12, 0.12, 0.12), parent=shoulder)
        inst(tube(cloth, 0.055, 0.040, 0.30), parent=shoulder)
        elbow = empty((0, 0, -0.30), shoulder)
        elbow.rotation_euler = (0.22, 0, 0)
        inst(tube(cloth, 0.040, 0.030, 0.26), parent=elbow)
        inst(ball(skin), (0, 0, -0.30), (0.062, 0.085, 0.105), parent=elbow)
    inst(tube(skin, 0.048, 0.052, 0.10), (0, 0, 1.60), parent=root)
    inst(ball(skin), (0, 0.008, 1.665), (0.185, 0.215, 0.235), parent=root)
    inst(ball(rng.choice(M["hairs"])), (0, -0.014, 1.71), (0.205, 0.225, 0.18), parent=root)
    return root, legs


def stride(legs, k, amp=0.42):
    for i, hip in enumerate(legs):
        a = k + i * math.pi
        hip.rotation_euler = (math.sin(a) * amp, 0, 0)
        for c in hip.children:
            if c.get("knee"):
                c.rotation_euler = (-max(0.0, math.cos(a)) * amp * 1.6, 0, 0)


# ---------------------------------------------------------------- trees
def _leaf_cluster(M, i):
    key = ("leaves", i)
    if key not in _meshes:
        r = random.Random(100 + i)
        v, f = [], []
        outline = [(0, -0.5), (0.26, -0.22), (0.30, 0.10), (0, 0.5), (-0.30, 0.10), (-0.26, -0.22)]
        for _ in range(230):
            while True:
                p = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
                if p.length <= 1:
                    break
            rot = Matrix.Rotation(r.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(r.gauss(0, 0.8), 3, "X") @ Matrix.Rotation(r.gauss(0, 0.8), 3, "Y")
            size = r.uniform(0.15, 0.24)
            base = len(v)
            v += [tuple(p * 0.62 + rot @ Vector((x * size * 0.8, y * size, 0))) for x, y in outline]
            f.append(tuple(range(base, base + 6)))
        _meshes[key] = make_mesh("leaves%d" % i, v, f, [M["leaf%d" % (i % 3)]], smooth=False)
    return _meshes[key]


def _branch(M, parent, origin, direction, length, radius):
    o = inst(tube(M["trunk"], round(radius, 2), round(radius * 0.55, 2), round(length, 1), 8), origin, parent=parent)
    o.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()


def tree(x, y, M, s=1.0):
    """Returns the crown empty so that it can sway or bend."""
    root = empty((x, y, 0))
    inst(tube(M["trunk"], 0.17 * s, 0.11 * s, 3.0 * s), (0, 0, 3.0 * s), parent=root)
    box(M["void"], (0, 0, 0.165), (1.2, 1.2, 0.02), parent=root)                  # tree pit
    crown = empty((0, 0, 2.9 * s), root)
    for i in range(7):
        a = i / 7 * 6.28 + rng.random()
        d = Vector((math.cos(a), math.sin(a), rng.uniform(0.7, 2.2)))
        length = rng.uniform(1.2, 2.2) * s
        _branch(M, crown, (0, 0, 0), d, length, 0.075 * s)
        tip = d.normalized() * length
        for _ in range(2):
            d2 = d.normalized() + Vector((rng.gauss(0, 0.6), rng.gauss(0, 0.6), rng.gauss(0.1, 0.4)))
            _branch(M, crown, tip * 0.8, d2, 0.9 * s, 0.038 * s)
    for _ in range(58):
        while True:
            p = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            if 0.25 < p.length <= 1:
                break
        k = rng.uniform(0.55, 0.85) * s
        inst(_leaf_cluster(M, rng.randrange(6)), (p.x * 2.0 * s, p.y * 2.0 * s, 1.55 * s + p.z * 1.55 * s), (k, k, k),
             (rng.random() * 6.28, rng.random() * 6.28, rng.random() * 6.28), parent=crown)
    return crown


# ---------------------------------------------------------------- buildings
def built_facade(M, x_face, side, y0, width, height, style):
    """Window bays with real depth on the face that looks at the street (side is -1 west, +1 east)."""
    wall, frame = style["wall"], style["frame"]
    floor, bay = style["floor"], style["bay"]
    nb = max(int(width / bay), 2)
    bay = width / nb
    nf = max(int((height - 5.0) / floor), 1)
    top = 5.0 + nf * floor
    out = -side                                                   # towards the street

    def at(depth, y, z):
        return (x_face + out * depth, y, z)

    # ground floor: shopfront, piers, fascia and door
    box(M["shopglass"], at(-0.12, y0 + width / 2, 2.0), (0.06, width, 3.6))
    for i in range(nb + 1):
        box(frame, at(0.0, y0 + i * bay, 2.0), (0.34, 0.26, 4.0), bevel=0.02)
        if i < nb:
            box(frame, at(-0.05, y0 + (i + 0.5) * bay, 1.9), (0.08, 0.06, 3.4))
            if rng.random() < 0.55:
                box(M["interior"], at(-0.09, y0 + (i + 0.5) * bay, 3.0), (0.02, bay * 0.7, 0.10))
    box(style["trim"], at(0.14, y0 + width / 2, 4.35), (0.5, width + 0.1, 0.9), bevel=0.04)
    # upper floors: spandrels and piers stand proud of recessed glass
    for j in range(nf + 1):
        z = 5.0 + j * floor
        box(wall, at(0.0, y0 + width / 2, z), (0.36, width, floor * style["spandrel"]), bevel=0.03)
        box(style["trim"], at(0.22, y0 + width / 2, z + floor * style["spandrel"] / 2), (0.16, width, 0.07))
    for i in range(nb + 1):
        box(wall, at(0.03, y0 + i * bay, (5.0 + top) / 2), (0.40, style["pier"], top - 5.0), bevel=0.03)
    for i in range(nb):
        yc = y0 + (i + 0.5) * bay
        for j in range(nf):
            z = 5.0 + (j + 0.5) * floor
            gw, gh = bay - style["pier"], floor * (1 - style["spandrel"])
            box(rng.choice(M["panes"]), at(-0.08, yc, z), (0.04, gw, gh))
            box(frame, at(-0.03, yc, z), (0.05, 0.05, gh))
            box(frame, at(-0.03, yc, z + gh * 0.2), (0.05, gw, 0.05))
            if rng.random() < 0.3:                                # half-drawn blind
                d = rng.uniform(0.2, 0.7)
                box(M["blind"], at(-0.05, yc, z + gh * (0.5 - d / 2)), (0.02, gw * 0.96, gh * d))
    box(style["trim"], at(0.18, y0 + width / 2, top + 0.75), (0.7, width + 0.3, 0.45), bevel=0.06)
    return top + 0.5


def roof_clutter(M, x, y, w, d, h):
    for _ in range(rng.randrange(2, 6)):
        sx, sy, sz = rng.uniform(1, 3), rng.uniform(1, 3), rng.uniform(0.6, 1.8)
        box(M["metal"], (x + rng.uniform(-d, d) * 0.3, y + rng.uniform(-w, w) * 0.3, h + sz / 2 + 0.5), (sx, sy, sz), bevel=0.08)
    if rng.random() < 0.5:
        inst(tube(M["metal"], 0.05, 0.05, 4.0), (x, y, h + 4.5))


def street_furniture(M):
    for side in (-1, 1):
        for y in range(2, 130, 9):
            inst(tube(M["metal"], 0.07, 0.09, 0.85), (side * 8.45, y + rng.uniform(-1, 1), 1.0))
        for y in (11, 47, 83):
            e = empty((side * 13.6, y + side * 4, 0.15))                      # bench
            for k in range(3):
                box(M["wood"], (0, 0, 0.46 + 0), (0.14, 1.8, 0.05), parent=e, bevel=0.01).location.x = (k - 1) * 0.17
            box(M["wood"], (side * 0.30, 0, 0.82), (0.05, 1.8, 0.28), (0, side * 0.2, 0), parent=e, bevel=0.01)
            for dy in (-0.75, 0.75):
                box(M["metal"], (0, dy, 0.23), (0.45, 0.07, 0.45), parent=e)
            inst(tube(M["metal"], 0.28, 0.25, 0.95), (side * 13.4, y + side * 4 + 2.0, 1.1))
        e = empty((side * 8.4, 21, 0.15))                                       # traffic light
        inst(tube(M["metal"], 0.08, 0.10, 3.6), (0, 0, 3.6), parent=e)
        box(M["void"], (0, 0, 3.95), (0.34, 0.34, 0.95), parent=e, bevel=0.06)
        for k, m in enumerate((M["lamp_red"], M["void"], M["void"])):
            inst(ball(m), (0, -0.18, 4.25 - 0.30 * k), (0.18, 0.08, 0.18), parent=e)
    for y in (6, 34, 66):
        inst(tube(M["metal"], 0.42, 0.42, 0.02, 24), (rng.uniform(-5, 5), y, 0.012))
    for x in (-7.55, 7.55):                                                      # gutter lines and parking marks
        box(M["line"], (x, 300, 0.004), (0.12, 900, 0.008))
    for side in (-1, 1):                                                         # paving joints
        for y in range(-20, 110):
            box(M["joint"], (side * 12, y * 1.2, 0.153), (7.8, 0.02, 0.004))
        for k in range(1, 6):
            box(M["joint"], (side * (8.2 + k * 1.3), 45, 0.153), (0.02, 130, 0.004))


# ---------------------------------------------------------------- towers seen from the water
def tower(M, x, y, w, h, rot=0.0, lean=(0.0, 0.0), sink=0.0, ruined=False, style=0):
    """A high-rise with real floor slabs and mullions; ruined ones lose their upper glazing to a bare frame."""
    root = empty((x, y, -sink))
    root.rotation_euler = (lean[0], lean[1], rot)
    floor = (3.6, 4.2, 3.3)[style % 3]
    nf = int(h / floor)
    glazed = int(nf * rng.uniform(0.55, 0.85)) if ruined else nf
    pane = M["towerglass"][style % len(M["towerglass"])]
    frame = M["towerframe"][style % len(M["towerframe"])]
    box(pane, (0, 0, glazed * floor / 2), (w - 0.5, w - 0.5, glazed * floor), parent=root)
    for j in range(nf + 1):
        k = 1.0 if j <= glazed else rng.uniform(0.55, 1.0)          # torn floor plates
        box(frame, ((1 - k) * w / 2 * rng.choice((-1, 1)), 0, j * floor), (w * k, w, 0.42), parent=root)
    nb = max(int(w / (2.6, 4.5, 1.8)[style % 3]), 3)
    for i in range(nb + 1):
        u = -w / 2 + i * w / nb
        height = glazed * floor if not ruined else floor * rng.randrange(glazed, nf + 1)
        for px, py, size in ((u, -w / 2 + 0.1, (0.22, 0.3)), (u, w / 2 - 0.1, (0.22, 0.3)), (-w / 2 + 0.1, u, (0.3, 0.22)), (w / 2 - 0.1, u, (0.3, 0.22))):
            box(frame, (px, py, height / 2), (*size, height), parent=root)
    if ruined:
        for _ in range(14):                                          # hanging debris and rubble
            box(M["rock"], (rng.uniform(-w / 2, w / 2), rng.uniform(-w / 2, w / 2), glazed * floor + rng.uniform(0, 1.5)),
                (rng.uniform(0.4, 2.5), rng.uniform(0.2, 1.0), rng.uniform(0.2, 2.5)), (rng.random(), rng.random(), rng.random()), parent=root)
    else:
        roof_clutter(M, 0, 0, w, w, nf * floor - 0.5)
        for o in bpy.context.scene.collection.objects[-6:]:
            if o.parent is None and o is not root and abs(o.location.x) < w:
                o.parent = root
    return root


def growth(M, x, y, z0, z1, width, n):
    """Creepers climbing a face, made of the same leaf clusters as the street trees."""
    for _ in range(n):
        k = rng.uniform(0.7, 2.2)
        z = z0 + (z1 - z0) * rng.random() ** 2
        inst(_leaf_cluster(M, rng.randrange(6)), (x + rng.gauss(0, width / 5), y + rng.uniform(-0.3, 0.3), z), (k, k * 0.45, k * 1.3), (0, rng.uniform(-0.4, 0.4), 0))


# ---------------------------------------------------------------- photographed surfaces and skies (Poly Haven, CC0)
PH = __import__("pathlib").Path(__file__).resolve().parents[1] / "assets" / "hires" / "polyhaven"
_means = {}


def textured(m, name, metres, keep_colour=True, relief=0.012, rough=True):
    """Box-project a photographed texture in world space, tinted so the material keeps its intended colour."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    scale = N.new("ShaderNodeVectorMath")
    scale.operation = "SCALE"
    scale.inputs["Scale"].default_value = 1.0 / metres
    L.new(geo.outputs["Position"], scale.inputs[0])

    def tex(kind, data):
        n = N.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(str(PH / f"{name}_{kind}.jpg"), check_existing=True)
        n.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        n.projection, n.projection_blend = "BOX", 0.15
        L.new(scale.outputs[0], n.inputs["Vector"])
        return n

    diff = tex("diff", False)
    colour = diff.outputs["Color"]
    if keep_colour:
        if name not in _means:
            import array
            px = array.array("f", [0.0]) * len(diff.image.pixels)
            diff.image.pixels.foreach_get(px)
            linear = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
            _means[name] = [sum(linear(v) for v in px[c::4 * 97]) / len(px[c::4 * 97]) for c in range(3)]
        want = b.inputs["Base Color"].default_value
        mul = N.new("ShaderNodeVectorMath")
        mul.operation = "MULTIPLY"
        L.new(colour, mul.inputs[0])
        mul.inputs[1].default_value = [want[c] / max(_means[name][c], 0.01) for c in range(3)]
        colour = mul.outputs[0]
    for link_ in list(b.inputs["Base Color"].links):
        L.remove(link_)
    L.new(colour, b.inputs["Base Color"])
    if rough:
        for link_ in list(b.inputs["Roughness"].links):
            L.remove(link_)
        L.new(tex("rough", True).outputs["Color"], b.inputs["Roughness"])
    bump = N.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = relief
    L.new(diff.outputs["Color"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def photo_sky(name, strength=1.0, tint=(1, 1, 1), turn=0.0, ceiling=8.0):
    """Light the scene with a photographed sky; its sun is capped so the scene's own sun lamp stays in charge."""
    w = bpy.data.worlds.new("photo")
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    tc, mp, env = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping"), N.new("ShaderNodeTexEnvironment")
    mp.inputs["Rotation"].default_value = (0, 0, turn)
    env.image = bpy.data.images.load(str(PH / f"{name}.hdr"), check_existing=True)
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], env.inputs["Vector"])
    cap, mul = N.new("ShaderNodeVectorMath"), N.new("ShaderNodeVectorMath")
    cap.operation, mul.operation = "MINIMUM", "MULTIPLY"
    L.new(env.outputs["Color"], cap.inputs[0])
    cap.inputs[1].default_value = (ceiling, ceiling, ceiling)
    L.new(cap.outputs[0], mul.inputs[0])
    mul.inputs[1].default_value = tint
    L.new(mul.outputs[0], N["Background"].inputs["Color"])
    N["Background"].inputs["Strength"].default_value = strength
