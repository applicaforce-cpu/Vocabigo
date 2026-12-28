"""Human-scale scenes, built from scratch in Blender and path-traced with Cycles.

  python scenes/blender_city.py <shot> [--stills 0,75] [--fps 15] [--res 1920x1080]

shots: morning | storm | surge | ruins | settlement
Frames go to renders/frames/<shot>/; existing frames are skipped, so a render can be resumed.
"""
import argparse, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from city_kit import car, person, tree, stride, built_facade, roof_clutter, street_furniture, weather, coat, tower, growth, textured, photo_sky

ROOT = Path(__file__).resolve().parents[1]
DUR = {"morning": 13.0, "storm": 11.0, "surge": 9.0, "ruins": 8.0, "settlement": 16.0}
rng = random.Random(4)


# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, metal=0.0, emit=None, strength=1.0, alpha=1.0, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def facade(name, wall, glass_rough, lit=0.0, floor=3.2, bay=2.4):
    """Window grid from world coordinates: glass panes, mullions, a few lit rooms."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]

    def math_(op, a, c=None):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    u = math_("ADD", sep.outputs["X"], sep.outputs["Y"])
    fx, fz = math_("FRACT", math_("DIVIDE", u, bay)), math_("FRACT", math_("DIVIDE", sep.outputs["Z"], floor))
    pane = math_("MULTIPLY", math_("GREATER_THAN", fx, 0.14), math_("GREATER_THAN", fz, 0.28))
    nz = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Normal"], nz.inputs[0])
    pane = math_("MULTIPLY", pane, math_("LESS_THAN", math_("ABSOLUTE", nz.outputs["Z"]), 0.5))
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L.new(pane, mix.inputs["Factor"])
    mix.inputs["A"].default_value = (*wall, 1)
    mix.inputs["B"].default_value = (0.015, 0.028, 0.045, 1)
    L.new(mix.outputs["Result"], b.inputs["Base Color"])
    L.new(math_("SUBTRACT", 0.8, math_("MULTIPLY", pane, 0.8 - glass_rough)), b.inputs["Roughness"])
    L.new(math_("MULTIPLY", pane, 0.55), b.inputs["Metallic"])
    if lit > 0:
        wn = N.new("ShaderNodeTexWhiteNoise")
        cmb = N.new("ShaderNodeCombineXYZ")
        L.new(math_("FLOOR", math_("DIVIDE", u, bay)), cmb.inputs["X"])
        L.new(math_("FLOOR", math_("DIVIDE", sep.outputs["Z"], floor)), cmb.inputs["Y"])
        L.new(cmb.outputs[0], wn.inputs["Vector"])
        on = math_("MULTIPLY", pane, math_("GREATER_THAN", wn.outputs["Value"], 1 - lit))
        b.inputs["Emission Color"].default_value = (1.0, 0.62, 0.28, 1)
        L.new(math_("MULTIPLY", on, 2.2), b.inputs["Emission Strength"])
    return m


# ---------------------------------------------------------------- geometry
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


_meshes = {}


def mesh(kind, material):
    key = (kind, material.name)
    if key not in _meshes:
        if kind == "cube":
            bpy.ops.mesh.primitive_cube_add(size=1)
        elif kind == "ball":
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5)
        elif kind == "rough":
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.5)
            for v in bpy.context.object.data.vertices:
                v.co *= 0.72 + rng.random() * 0.55
        elif kind == "cyl":
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.5, depth=1)
        o = bpy.context.object
        me = o.data
        bpy.data.objects.remove(o)
        if kind == "ball":
            for p in me.polygons:
                p.use_smooth = True
        me.materials.clear()
        me.materials.append(material)
        _meshes[key] = me
    return _meshes[key]


def obj(kind, material, loc, scale=(1, 1, 1), rot=(0, 0, 0), parent=None, bevel=0.0):
    o = bpy.data.objects.new(kind, mesh(kind, material))
    o.location, o.scale, o.rotation_euler = loc, scale, rot
    if parent:
        o.parent = parent
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = bevel / max(scale), 3
    return link(o)


def empty(loc=(0, 0, 0)):
    o = bpy.data.objects.new("e", None)
    o.location = loc
    return link(o)


def materials():
    M = dict(
        road=mat("road", (0.028, 0.029, 0.032), 0.62), walk=mat("walk", (0.22, 0.20, 0.18), 0.85),
        line=mat("line", (0.7, 0.68, 0.6), 0.6), kerb=mat("kerb", (0.32, 0.30, 0.28), 0.8),
        carglass=mat("carglass", (0.02, 0.03, 0.04), 0.05, 0.6), tyre=mat("tyre", (0.012, 0.012, 0.012), 0.8),
        chrome=mat("chrome", (0.6, 0.6, 0.62), 0.2, 1.0), tail=mat("tail", (0.3, 0.01, 0.01), 0.3, emit=(1, 0.03, 0.01), strength=2),
        head=mat("head", (0.8, 0.8, 0.8), 0.2, emit=(1, 0.93, 0.8), strength=0.25),
        skin=mat("skin", (0.38, 0.21, 0.13), 0.55), hair=mat("hair", (0.03, 0.018, 0.01), 0.6),
        trouser=mat("trouser", (0.035, 0.045, 0.07), 0.8), trunk=mat("trunk", (0.07, 0.045, 0.03), 0.9),
        leaf0=mat("leaf0", (0.055, 0.14, 0.03), 0.6), leaf1=mat("leaf1", (0.10, 0.19, 0.035), 0.6),
        leaf2=mat("leaf2", (0.16, 0.20, 0.04), 0.6), metal=mat("metal", (0.10, 0.11, 0.12), 0.35, 1.0),
        roof=mat("roof", (0.10, 0.09, 0.085), 0.85), awning=mat("awning", (0.35, 0.07, 0.04), 0.7),
        paper=mat("paper", (0.72, 0.68, 0.6), 0.7), shard=mat("shard", (0.5, 0.65, 0.75), 0.03, 0.8),
        rock=mat("rock", (0.10, 0.07, 0.05), 0.95), sand=mat("sand", (0.30, 0.20, 0.11), 0.95),
    )
    paints = [(0.30, 0.012, 0.01), (0.008, 0.035, 0.12), (0.45, 0.46, 0.48), (0.008, 0.008, 0.01), (0.62, 0.63, 0.62), (0.015, 0.09, 0.08), (0.09, 0.095, 0.10)]
    M["paint"] = [coat(mat("paint%d" % i, c, 0.32, 0.65 if i != 4 else 0.0)) for i, c in enumerate(paints)]
    cloths = [(0.16, 0.025, 0.02), (0.015, 0.03, 0.08), (0.22, 0.17, 0.10), (0.02, 0.055, 0.04), (0.35, 0.33, 0.30), (0.012, 0.012, 0.015), (0.07, 0.07, 0.075)]
    M["cloth"] = [weather(mat("cloth%d" % i, c, 0.85), 12, 0.15, 0.05) for i, c in enumerate(cloths)]
    M["trousers"] = [mat("trousers%d" % i, c, 0.85) for i, c in enumerate([(0.015, 0.02, 0.04), (0.01, 0.01, 0.012), (0.09, 0.07, 0.045), (0.05, 0.06, 0.09)])]
    M["skins"] = [mat("skin%d" % i, c, 0.5) for i, c in enumerate([(0.55, 0.33, 0.22), (0.38, 0.21, 0.13), (0.17, 0.085, 0.045), (0.62, 0.42, 0.32)])]
    M["hairs"] = [mat("hair%d" % i, c, 0.45) for i, c in enumerate([(0.008, 0.006, 0.004), (0.05, 0.025, 0.01), (0.14, 0.09, 0.035), (0.20, 0.19, 0.18)])]
    M.update(
        rim=mat("rim", (0.55, 0.56, 0.58), 0.28, 1.0), void=mat("void", (0.004, 0.004, 0.005), 0.7), plate=mat("plate", (0.7, 0.66, 0.4), 0.35),
        shoe=mat("shoe", (0.012, 0.009, 0.008), 0.35), wood=weather(mat("wood", (0.11, 0.055, 0.022), 0.55), 8, 0.35, 0.1),
        joint=mat("joint", (0.07, 0.065, 0.06), 0.9), lamp_red=mat("lamp_red", (0.3, 0.01, 0.01), 0.3, emit=(1, 0.04, 0.01), strength=6),
        shopglass=mat("shopglass", (0.012, 0.016, 0.018), 0.03, 0.55), interior=mat("interior", (0.8, 0.6, 0.35), 0.5, emit=(1.0, 0.72, 0.42), strength=3),
        blind=mat("blind", (0.35, 0.32, 0.26), 0.8),
    )
    tints = [(0.012, 0.022, 0.032), (0.025, 0.040, 0.052), (0.006, 0.010, 0.016), (0.040, 0.046, 0.050), (0.018, 0.030, 0.030)]
    M["panes"] = [weather(mat("pane%d" % i, c, 0.025, 0.75), 2.0, 0.0, 0.02) for i, c in enumerate(tints)]
    for n in ("leaf0", "leaf1", "leaf2"):
        b = M[n].node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.45
        b.inputs["Subsurface Weight"].default_value = 0.0
    weather(M["road"], 1.0, 0.45, 0.25, 0.006, 45)
    weather(M["walk"], 1.0, 0.22, 0.10, 0.004, 25)
    weather(M["kerb"], 2.0, 0.2, 0.1, 0.003)
    weather(M["line"], 3.0, 0.3, 0.15)
    weather(M["metal"], 3.0, 0.2, 0.12)
    weather(M["trunk"], 6.0, 0.4, 0.05, 0.03, 9)
    weather(M["roof"], 0.6, 0.3, 0.1, 0.01)
    weather(M["sand"], 0.25, 0.4, 0.0, 0.08, 5)
    weather(M["rock"], 1.0, 0.45, 0.0, 0.12, 6)
    walls = [(0.36, 0.27, 0.19), (0.24, 0.085, 0.05), (0.48, 0.44, 0.37), (0.10, 0.11, 0.12), (0.22, 0.22, 0.22)]
    textured(M["road"], "asphalt_02", 5.0, relief=0.008)
    textured(M["walk"], "concrete_pavement", 3.0, relief=0.01)
    textured(M["kerb"], "concrete_wall_008", 2.0)
    textured(M["trunk"], "bark_brown_02", 0.9, relief=0.05)
    textured(M["rock"], "rock_face_03", 3.5, relief=0.12)
    textured(M["sand"], "coast_sand_rocks_02", 6.0, relief=0.15)
    textured(M["roof"], "concrete_wall_008", 6.0)
    return M, walls


# ---------------------------------------------------------------- world and camera
def sky(horizon, zenith, sun_col, sun_dir, cloud=0.5, strength=1.0, stars=0.0):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = N["Background"]
    bg.inputs["Strength"].default_value = strength
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])

    def node(t, **inputs):
        n = N.new(t)
        for k, v in inputs.items():
            n.inputs[k].default_value = v
        return n

    mr = node("ShaderNodeMapRange", **{"From Min": 0.0, "From Max": 0.55})
    L.new(sep.outputs["Z"], mr.inputs["Value"])
    grad = N.new("ShaderNodeValToRGB")
    e = grad.color_ramp.elements
    e[0].color, e[1].color = (*horizon, 1), (*zenith, 1)
    e.new(0.28).color = (*[h * 0.4 + z * 0.6 for h, z in zip(horizon, zenith)], 1)
    L.new(mr.outputs["Result"], grad.inputs["Fac"])
    # sun glow
    dot = N.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    L.new(tc.outputs["Generated"], dot.inputs[0])
    dot.inputs[1].default_value = Vector(sun_dir).normalized()
    glow = node("ShaderNodeMath")
    glow.operation = "POWER"
    mx = node("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    L.new(dot.outputs["Value"], mx.inputs[0])
    L.new(mx.outputs[0], glow.inputs[0])
    glow.inputs[1].default_value = 36.0
    add = node("ShaderNodeMix")
    add.data_type, add.blend_type = "RGBA", "ADD"
    L.new(glow.outputs[0], add.inputs["Factor"])
    L.new(grad.outputs["Color"], add.inputs["A"])
    add.inputs["B"].default_value = (*sun_col, 1)
    # clouds
    mp = node("ShaderNodeMapping", Scale=(1.0, 1.0, 3.5))
    L.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nz = node("ShaderNodeTexNoise", Scale=2.2, Detail=9.0, Roughness=0.62)
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    cr = node("ShaderNodeMapRange", **{"From Min": 0.66 - cloud * 0.22, "From Max": 0.80 - cloud * 0.12})
    L.new(nz.outputs["Fac"], cr.inputs["Value"])
    cm = node("ShaderNodeMix")
    cm.data_type = "RGBA"
    L.new(cr.outputs["Result"], cm.inputs["Factor"])
    L.new(add.outputs["Result"], cm.inputs["A"])
    cm.inputs["B"].default_value = (*[min(h * 0.55 + s * 0.35 + 0.12, 1.2) for h, s in zip(horizon, sun_col)], 1)
    out = cm.outputs["Result"]
    if stars:
        vor = node("ShaderNodeTexVoronoi", Scale=260.0)
        L.new(tc.outputs["Generated"], vor.inputs["Vector"])
        lt = node("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        L.new(vor.outputs["Distance"], lt.inputs[0])
        lt.inputs[1].default_value = 0.07
        mul = node("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        L.new(lt.outputs[0], mul.inputs[0])
        L.new(mr.outputs["Result"], mul.inputs[1])
        sm = node("ShaderNodeMix")
        sm.data_type, sm.blend_type = "RGBA", "ADD"
        L.new(mul.outputs[0], sm.inputs["Factor"])
        L.new(out, sm.inputs["A"])
        sm.inputs["B"].default_value = (stars, stars, stars * 1.2, 1)
        out = sm.outputs["Result"]
    L.new(out, bg.inputs["Color"])
    bg.inputs["Color"].links  # keep linked


def sun(direction, color, energy, angle=1.5):
    d = bpy.data.lights.new("sun", "SUN")
    d.color, d.energy, d.angle = color, energy, math.radians(angle)
    o = link(bpy.data.objects.new("sun", d))
    o.rotation_euler = Vector(direction).normalized().to_track_quat("Z", "Y").to_euler()


def camera(lens, fstop=None, focus=20.0):
    c = bpy.data.cameras.new("c")
    c.lens = lens
    c.clip_end = 6000
    if fstop:
        c.dof.use_dof, c.dof.aperture_fstop, c.dof.focus_distance = True, fstop, focus
    o = link(bpy.data.objects.new("cam", c))
    bpy.context.scene.camera = o
    return o


def aim(cam, pos, target, roll=0.0):
    cam.location = pos
    q = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y")
    e = q.to_euler()
    e.rotate_axis("Z", roll)
    cam.rotation_euler = e


def haze(color, density, box=(900, 900, 90)):
    m = bpy.data.materials.new("haze")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    v = N.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (*color, 1)
    v.inputs["Density"].default_value = density
    v.inputs["Anisotropy"].default_value = 0.45
    L.new(v.outputs[0], N["Material Output"].inputs["Volume"])
    return obj("cube", m, (0, 250, box[2] / 2 - 1), box)


def smooth(a, b, x):
    k = min(max((x - a) / (b - a), 0), 1)
    return k * k * (3 - 2 * k)


# ---------------------------------------------------------------- street (morning + storm)
def buildings(M, walls, lit, ymax=420):
    fac = [facade("f%d" % i, w, 0.08 + 0.05 * i, lit) for i, w in enumerate(walls)]
    for m in fac:
        weather(m, 1.0, 0.0, 0.0, 0.01, 8)
    solid = [weather(mat("wall%d" % i, w, 0.82), 1.0, 0.3, 0.1, 0.012, 14) for i, w in enumerate(walls)]
    for m, (name, metres) in zip(solid, (("beige_wall_001", 3.0), ("red_brick_03", 2.2), ("grey_plaster_02", 3.0), ("concrete_wall_008", 3.0), ("brick_wall_001", 2.4))):
        textured(m, name, metres)
    trims = [weather(mat("trim%d" % i, tuple(min(c * 1.5 + 0.04, 0.8) for c in w), 0.6), 2.0, 0.2, 0.1) for i, w in enumerate(walls)]
    frames = [mat("frame_dark", (0.02, 0.022, 0.025), 0.35, 0.8), mat("frame_light", (0.45, 0.45, 0.43), 0.4, 0.6)]
    styles = [dict(wall=solid[i], trim=trims[i], frame=frames[i % 2], floor=(3.3, 3.5, 3.2, 3.6, 3.4)[i], bay=(2.6, 2.2, 3.0, 1.9, 3.4)[i],
                   spandrel=(0.34, 0.40, 0.30, 0.18, 0.24)[i], pier=(0.55, 0.75, 0.45, 0.16, 0.30)[i]) for i in range(len(walls))]
    made = []
    for side in (-1, 1):
        y = -40.0
        while y < ymax:
            w, depth = rng.uniform(11, 22), rng.uniform(10, 18)
            h = rng.uniform(13, 34) if y < 120 else rng.uniform(20, 85)
            x = side * (15.5 + depth / 2)
            near = -20 < y < 135
            k = rng.randrange(len(walls))
            if near:
                h = built_facade(M, side * 15.5, side, y + 0.3, w - 0.6, h, styles[k])
                obj("cube", solid[k], (x + side * 0.3, y + w / 2, h / 2), (depth - 0.6, w - 0.62, h))
            else:
                obj("cube", fac[k], (x, y + w / 2, h / 2), (depth, w - 0.6, h), bevel=0.12)
            obj("cube", M["roof"], (x + side * 0.2, y + w / 2, h + 0.35), (depth, w - 0.2, 0.7), bevel=0.1)
            roof_clutter(M, x, y + w / 2, w, depth, h)
            if near and rng.random() < 0.6:
                inner = side * 15.3
                made.append(obj("cube", rng.choice(M["cloth"]), (inner - side * 0.8, y + w / 2, 3.75), (1.8, w - 3, 0.07), (0, side * 0.22, 0), bevel=0.02))
            y += w
    for _ in range(90):                                     # skyline behind the street
        h = rng.uniform(30, 150)
        x = rng.choice((-1, 1)) * rng.uniform(38, 190)
        obj("cube", rng.choice(fac), (x, rng.uniform(80, 620), h / 2), (rng.uniform(14, 26), rng.uniform(14, 26), h), bevel=0.3)
    for x, h in ((-9, 120), (14, 165), (-30, 190), (36, 100), (3, 90)):
        obj("cube", fac[3], (x, 640 + h, h / 2), (24, 24, h), bevel=1.5)
    return made


def street(M, walls, lit=0.0):
    obj("cube", M["road"], (0, 300, -0.5), (16, 900, 1))
    for side in (-1, 1):
        obj("cube", M["walk"], (side * 12, 300, -0.38), (8, 900, 1.06))
        obj("cube", M["kerb"], (side * 8.05, 300, -0.36), (0.25, 900, 1.1))
    obj("cube", M["rock"], (0, 300, -1.2), (2000, 2000, 1))
    for y in range(-30, 420, 7):
        obj("cube", M["line"], (0, y, 0.005), (0.16, 3.2, 0.01))
    for x in range(-7, 8, 2):
        obj("cube", M["line"], (x + 0.1, 17, 0.006), (0.9, 3.6, 0.01))
    awnings = buildings(M, walls, lit)
    street_furniture(M)
    crowns, lamps = [], []
    for side in (-1, 1):
        for y in range(-4, 230, 15):
            crowns.append(tree(side * 9.6, y + rng.uniform(-2, 2), M, rng.uniform(0.85, 1.15)))
        for y in range(3, 260, 22):
            e = empty((side * 8.6, y, 0))
            obj("cyl", M["metal"], (0, 0, 3.2), (0.16, 0.16, 6.4), parent=e)
            obj("cube", M["metal"], (-side * 0.8, 0, 6.4), (1.7, 0.1, 0.1), parent=e)
            obj("cube", M["head"], (-side * 1.55, 0, 6.3), (0.5, 0.22, 0.1), parent=e)
            lamps.append(e)
    cars = []
    for lane, d in ((2.2, 1), (5.6, 1), (-2.2, -1), (-5.6, -1)):
        y = rng.uniform(4, 20)
        while y < 260:
            c = car(rng.choice(M["paint"]), M)
            c.rotation_euler = (0, 0, 0 if d > 0 else math.pi)
            cars.append((c, lane, y, d, rng.uniform(5.5, 9.0)))
            y += rng.uniform(13, 30)
    people = []
    for i in range(46):
        side = rng.choice((-1, 1))
        p, legs = person(rng.choice(M["cloth"]), M, rng.uniform(0.92, 1.05))
        d = rng.choice((-1, 1))
        p.rotation_euler = (0, 0, 0 if d > 0 else math.pi)
        people.append((p, legs, side * rng.uniform(10.2, 14.2), rng.uniform(-2, 90), d, rng.uniform(1.0, 1.6), rng.random() * 6.28))
    return dict(cars=cars, people=people, crowns=crowns, lamps=lamps, awnings=awnings)


def walkers(S, t):
    for p, legs, x, y, d, v, ph in S["people"]:
        k = t * v * 3.4 + ph
        p.location = (x, y + d * v * t, abs(math.sin(k)) * 0.04)
        stride(legs, k)


def build_morning():
    M, walls = materials()
    sdir = (0.34, 0.78, 0.30)
    photo_sky("kloofendal_48d_partly_cloudy_puresky", 0.9, (1.05, 0.98, 0.92), turn=2.2)
    sun((0.22, -0.62, 0.62), (1.0, 0.78, 0.55), 5.0)
    sdir_fill = sun((-0.7, 0.3, 0.6), (0.55, 0.68, 1.0), 1.1)
    S = street(M, walls)
    cam = camera(30, fstop=2.8, focus=14)
    table = obj("cyl", M["metal"], (-10.6, 4.6, 1.02), (0.8, 0.8, 0.05))
    obj("cyl", M["metal"], (-10.6, 4.6, 0.6), (0.08, 0.08, 0.9))
    obj("cyl", M["paper"], (-10.55, 4.55, 1.14), (0.14, 0.14, 0.18))

    def update(t):
        for c, lane, y, d, v in S["cars"]:
            c.location = (lane, y + d * v * t, 0)
        walkers(S, t)
        for i, cr in enumerate(S["crowns"]):
            cr.rotation_euler = (0.025 * math.sin(t * 1.3 + i), 0.03 * math.sin(t * 1.1 + i * 2), 0)
        k = smooth(5.0, 13.0, t)                           # pavement level, then crane up over the street
        pos = Vector((-12.7, -1.0 + 1.3 * t, 1.65)).lerp(Vector((-3.0, -14 + t, 27.0)), k)
        pos.x = -12.7 + 9.7 * smooth(8.0, 13.0, t)              # leave the pavement only once above the tree crowns
        tgt = Vector((-4.0, 30, 2.6)).lerp(Vector((1.0, 130, 14.0)), k)
        aim(cam, pos, tgt)
        cam.data.dof.focus_distance = 12 + 90 * k
        cam.data.lens = 34 - 8 * k
    return update


def build_storm():
    M, walls = materials()
    sdir = (0.5, 0.6, 0.25)
    photo_sky("kloofendal_overcast_puresky", 0.55, (1.0, 0.55, 0.28))
    sun((0.65, -0.1, 0.30), (1.0, 0.55, 0.25), 3.0, 3)
    S = street(M, walls)
    dust = haze((0.55, 0.30, 0.14), 0.001, (500, 700, 70))
    dnode = dust.data.materials[0].node_tree.nodes["Principled Volume"].inputs["Density"]
    bits = []                                               # debris carried east (+x in this street)
    kinds = [("cube", M["paper"], (0.5, 0.35, 0.02)), ("cube", M["shard"], (0.35, 0.02, 0.5)),
             ("rough", M["rock"], (0.35, 0.35, 0.3)), ("rough", M["leaf1"], (0.45, 0.45, 0.2)),
             ("cube", M["roof"], (2.0, 1.2, 0.08)), ("cube", M["metal"], (0.1, 3.0, 0.1))]
    for i in range(1500):
        kind, m, s = rng.choices(kinds, weights=(22, 30, 20, 20, 5, 3))[0]
        s = tuple(v * rng.uniform(0.5, 1.4) for v in s)
        o = obj(kind, m, (0, 0, -10), s)
        bits.append((o, rng.uniform(-90, 90), rng.uniform(-10, 130) ** 1.0, rng.uniform(0.2, 20) ** 1.0,
                     rng.uniform(34, 80), rng.random() * 6.28, rng.uniform(3, 11)))
    cam = camera(24)

    def update(t):
        gust = smooth(1.2, 3.4, t)                          # the ground has stopped; the air arrives
        dnode.default_value = 0.0006 + 0.0065 * smooth(2.0, 8.0, t)
        walkers(S, t * (1 - smooth(1.0, 2.2, t)) + min(t, 1.0) * smooth(1.0, 2.2, t))
        for n, (p, legs, x, y, d, v, ph) in enumerate(S["people"]):
            k = smooth(2.0 + (n % 5) * 0.25, 3.2 + (n % 5) * 0.25, t)
            if k > 0:                                       # sheltering figures crouch and vanish into the dust
                p.location.z -= 0.9 * k
        for i, (c, lane, y, d, v) in enumerate(S["cars"]):
            start = 2.3 + (lane + 6) * 0.09 + (i % 7) * 0.22
            a = max(t - start, 0.0)
            base_y = y + d * v * min(t, start)
            c.location = (lane + 5.5 * a * a, base_y + d * 1.5 * a, max(0.0, 1.9 * a * a - 0.3 * a) if i % 3 else 0.0)
            c.rotation_euler = (a * a * (0.5 + (i % 4) * 0.2), a * a * 1.1 * (1 if i % 2 else -1), (0 if d > 0 else math.pi) + a * 0.8)
        for i, cr in enumerate(S["crowns"]):
            cr.rotation_euler = (0.05 * math.sin(t * 9 + i), gust * (0.85 + 0.12 * math.sin(t * 13 + i * 3)), 0)
        for i, e in enumerate(S["lamps"]):
            e.rotation_euler = (0, smooth(3.0 + (i % 9) * 0.35, 4.6 + (i % 9) * 0.35, t) * (1.0 + 0.4 * (i % 3) / 3), 0)
        for i, a in enumerate(S["awnings"]):
            k = max(t - 2.4 - (i % 11) * 0.3, 0)
            a.delta_location = (7 * k * k, 2 * k, 2.2 * k)
            a.delta_rotation_euler = (k * 1.7, k * 2.3, 0)
        for i, (o, x0, y, z, v, ph, spin) in enumerate(bits):
            start = 1.3 + (i % 100) / 100 * 1.6
            a = t - start
            if a <= 0:
                o.location = (0, 0, -20)
                continue
            x = ((x0 + v * a) + 90) % 180 - 90
            o.location = (x, y + 3 * math.sin(a * 1.7 + ph), max(0.1, z * (0.3 + 0.7 * smooth(0, 1.5, a)) + 1.6 * math.sin(a * 3 + ph)))
            o.rotation_euler = (a * spin, a * spin * 0.7 + ph, ph)
        shake = gust * 0.06
        aim(cam, (-7.0 - 0.6 * gust + shake * math.sin(t * 31), -6 + 0.5 * t, 2.2 + shake * math.sin(t * 23)),
            (2.0 + 2.0 * gust, 40, 7.0), roll=0.02 * gust * math.sin(t * 7) + 0.03 * gust)
    return update


# ---------------------------------------------------------------- sea (surge + ruins)
def ocean(deep, choppiness, wave_scale, foam_bias):
    m = mat("water", deep, 0.07, 0.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    att = nt.nodes.new("ShaderNodeAttribute")
    att.attribute_name = "foam"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = foam_bias, foam_bias + 0.5
    nt.links.new(att.outputs["Fac"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*deep, 1)
    mix.inputs["B"].default_value = (0.75, 0.78, 0.8, 1)
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=2)
    o = bpy.context.object
    mod = o.modifiers.new("o", "OCEAN")
    mod.geometry_mode, mod.resolution, mod.viewport_resolution = "GENERATE", 16, 16
    mod.spatial_size, mod.repeat_x, mod.repeat_y = 110, 10, 10
    mod.wave_scale, mod.choppiness, mod.wind_velocity = wave_scale, choppiness, 24
    mod.use_foam, mod.foam_layer_name, mod.foam_coverage = True, "foam", 0.15
    mod.use_normals = True
    o.data.materials.append(m)
    o.location = (-550, -200, 0)
    return mod


def towers(M, walls, n, y0, y1, ruined=False, lit=0.0):
    M["towerglass"] = [weather(mat("tglass%d" % i, c, 0.06, 0.8), 0.4, 0.0, 0.04) for i, c in enumerate([(0.05, 0.09, 0.12), (0.10, 0.09, 0.07), (0.025, 0.035, 0.05)])]
    M["towerframe"] = [weather(mat("tframe%d" % i, c, 0.6, 0.3), 0.8, 0.35, 0.15, 0.02, 3) for i, c in enumerate([(0.30, 0.29, 0.26), (0.09, 0.09, 0.10), (0.42, 0.33, 0.24)])]
    for m in M["towerframe"]:
        textured(m, "concrete_wall_008", 5.0)
    for _ in range(n):
        h = rng.uniform(18, 95)
        x, y = rng.uniform(-260, 260), rng.uniform(y0, y1)
        if abs(x) < 24:
            x += math.copysign(30, x or 1)
        w = rng.uniform(12, 24)
        lean = (rng.uniform(-0.07, 0.07), rng.uniform(-0.10, 0.10)) if ruined else (0.0, 0.0)
        sink = rng.uniform(4, 16) if ruined else 0.0
        tower(M, x, y, w, h, rng.uniform(-0.4, 0.4) if ruined else 0.0, lean, sink, ruined, rng.randrange(3))
        if ruined and y < 260:
            growth(M, x, y - w * 0.56, 0.5, (h - sink) * 0.65, w, 45)


def build_surge():
    M, walls = materials()
    sdir = (-0.35, 0.8, 0.2)
    photo_sky("kloofendal_48d_partly_cloudy_puresky", 0.4, (0.95, 0.72, 0.55), turn=4.2)
    sun((-0.6, 0.2, 0.3), (1.0, 0.66, 0.4), 3.6, 2)
    sun((0.35, -0.8, 0.45), (0.72, 0.80, 1.0), 1.7)
    mod = ocean((0.010, 0.045, 0.055), 1.1, 3.2, 0.05)
    towers(M, walls, 110, 170, 520)
    wm = mat("surgewater", (0.02, 0.085, 0.10), 0.09)
    foam = mat("foam", (0.78, 0.82, 0.84), 0.85)
    # the advancing wall of water: a ridge of overlapping, noisy masses with spray
    import mathutils.noise as mn
    verts, faces, nx, nz = [], [], 420, 40
    for j in range(nz + 1):
        for i in range(nx + 1):
            verts.append((0, 0, 0))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("wave")
    me.from_pydata(verts, [], faces)
    me.materials.append(wm)
    me.materials.append(foam)
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 1 if (p.index // nx) > nz * 0.80 else 0
    link(bpy.data.objects.new("wave", me))
    spray = [(obj("rough", foam, (0, 0, -30), (s, s, s)), rng.uniform(-230, 230), rng.random(), rng.uniform(0.6, 1.8))
             for s in (rng.uniform(0.06, 0.42) for _ in range(2600))]
    cam = camera(28)

    def height_at(x, t):
        return 15 + 7 * mn.noise((x * 0.03, t * 0.25, 1.3)) + 3 * mn.noise((x * 0.11, t * 0.6, 4.0))

    def update(t):
        mod.time = 1.0 + t * 1.3
        front = 30 + 15.0 * t
        for v in me.vertices:
            i, j = v.index % (nx + 1), v.index // (nx + 1)
            x, k = -240 + 480 * i / nx, j / nz
            h = height_at(x, t)
            curl = math.sin(k * math.pi * 0.5) ** 6
            y = front - 26 * (1 - k) ** 1.5 + 7 * curl + 2.5 * mn.noise((x * 0.08, k * 4, t * 0.7)) + 7 * mn.noise((x * 0.015, t * 0.2, 9))
            z = h * math.sin(k * math.pi * 0.5) ** 1.7 - 2.6 * curl * k ** 8 + 1.2 * mn.noise((x * 0.2, k * 9 - t * 2.0, 2))
            v.co = (x, y, z - 0.6)
        me.update()
        for o, x, ph, sp in spray:
            k = (ph + t * sp * 0.6) % 1.0
            o.location = (x + 2 * k, front + 7 + 9 * k, height_at(x, t) - 2 + 7 * math.sin(k * math.pi) * sp - 8 * k * k)
        aim(cam, (-14 + 1.1 * t, -46 + 2.5 * t, 21 + 0.8 * t), (0, front + 30, 10), roll=-0.015)
    return update


def build_ruins():
    M, walls = materials()
    sdir = (0.18, 0.92, 0.07)
    photo_sky("qwantani_dusk_2_puresky", 0.55, (1.0, 0.68, 0.45), turn=1.6)
    sun((0.3, 0.9, 0.12), (1.0, 0.6, 0.32), 3.2, 1)
    sun((-0.5, -0.7, 0.5), (0.55, 0.68, 1.0), 1.3)
    mod = ocean((0.012, 0.050, 0.052), 0.5, 0.35, 0.6)
    towers(M, walls, 46, 80, 420, ruined=True)
    for _ in range(420):
        x, y = rng.uniform(-70, 70), rng.uniform(2, 90)
        s = rng.uniform(0.3, 3.2)
        obj("rough", M["rock"], (x, y, rng.uniform(-1.0, 0.1)), (s, s * rng.uniform(0.6, 1.8), s * 0.6), (rng.random(), rng.random(), rng.random()))
    road = weather(mat("oldroad", (0.05, 0.048, 0.045), 0.6), 1.0, 0.55, 0.3, 0.05, 6)
    textured(road, "cracked_concrete", 3.0, relief=0.04)
    for i in range(14):                                      # our roads, cracked and breaking the shallows
        for px in range(4):
            for py in range(3):
                x = -3 + i * 0.5 - 4.1 + px * 2.75 + rng.uniform(-0.12, 0.12)
                y = 8 + i * 9 - 2.7 + py * 2.7 + rng.uniform(-0.12, 0.12)
                obj("cube", road, (x, y, 0.33 + rng.uniform(-0.12, 0.14)), (rng.uniform(2.45, 2.7), rng.uniform(2.35, 2.65), 0.3),
                    (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(-0.09, 0.02)), bevel=0.07)
        obj("cube", M["line"], (-3 + i * 0.5, 8 + i * 9, 0.62), (0.22, 3.4, 0.02), (0, 0, -0.05))
        for _ in range(16):
            r = rng.uniform(0.08, 0.45)
            obj("rough", M["rock"], (-3 + i * 0.5 + rng.uniform(-6, 6), 8 + i * 9 + rng.uniform(-4.5, 4.5), 0.45), (r, r, r * 0.6), (rng.random(), rng.random(), rng.random()))
    a, _ = person(M["cloth"][2], M)
    a.location = (-2.0, 24, 0.6)
    b, _ = person(M["cloth"][1], M, 0.7)
    b.location = (-0.9, 24.4, 0.6)
    cam = camera(32, fstop=4, focus=30)

    def update(t):
        mod.time = 1.0 + t * 0.6
        aim(cam, (6 - 0.9 * t, -6 + 1.4 * t, 4.6 + 0.35 * t), (-2 + 0.2 * t, 60, 8))
    return update


# ---------------------------------------------------------------- twilight settlement
def build_settlement():
    M, walls = materials()
    sdir = (-0.85, 0.5, 0.045)
    sky((1.0, 0.36, 0.10), (0.015, 0.025, 0.09), (3.2, 1.2, 0.3), sdir, cloud=0.25, strength=0.8, stars=1.6)
    sun((-0.85, 0.5, 0.09), (1.0, 0.48, 0.20), 3.0, 1)
    import mathutils.noise as mn

    def ground(x, y):
        d = smooth(10, 60, abs(x - 6))
        far = smooth(120, 320, y)
        return d * 3.5 * (mn.noise((x * 0.03, y * 0.03, 0)) + 0.4) + far * 55 * max(mn.noise((x * 0.008, y * 0.006, 3)) + 0.45, 0) + 0.25 * mn.noise((x * 0.25, y * 0.25, 1))

    nx, ny = 260, 300
    verts = [(x, y, ground(x, y)) for y in (-40 + j * 2.0 for j in range(ny + 1)) for x in (-260 + i * 2.0 for i in range(nx + 1))]
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("t")
    me.from_pydata(verts, [], faces)
    me.materials.append(M["sand"])
    for p in me.polygons:
        p.use_smooth = True
    link(bpy.data.objects.new("t", me))
    for _ in range(900):
        x, y = rng.uniform(-90, 90), rng.uniform(-5, 200)
        if abs(x - 4) > 6:
            s = rng.uniform(0.15, 1.6) ** 1.6
            obj("rough", M["rock"], (x, y, ground(x, y)), (s, s, s * 0.7), (rng.random(), rng.random(), rng.random()))
    glass = mat("domeglass", (0.75, 0.85, 0.9), 0.03, 0.0, alpha=0.12, trans=0.9)
    grow = mat("grow", (0.3, 0.05, 0.3), 0.5, emit=(1.0, 0.18, 0.75), strength=4)
    warm = mat("warm", (0.5, 0.3, 0.1), 0.5, emit=(1.0, 0.55, 0.2), strength=7)
    for cx, cy, r in ((-24, 46, 11), (-42, 76, 15), (-16, 92, 8), (34, 66, 10), (-30, 130, 12), (46, 112, 14)):
        z = ground(cx, cy)
        obj("ball", glass, (cx, cy, z), (2 * r, 2 * r, 1.3 * r))
        obj("cyl", M["metal"], (cx, cy, z + 0.4), (2.05 * r, 2.05 * r, 1.0))
        for i in range(12):                                  # ribs
            a = i * math.pi / 6
            for k in range(10):
                p0, p1 = k / 10 * math.pi / 2, (k + 1) / 10 * math.pi / 2
                a0 = Vector((cx + r * math.cos(p0) * math.cos(a), cy + r * math.cos(p0) * math.sin(a), z + 0.65 * r * math.sin(p0)))
                a1 = Vector((cx + r * math.cos(p1) * math.cos(a), cy + r * math.cos(p1) * math.sin(a), z + 0.65 * r * math.sin(p1)))
                obj("cyl", M["metal"], (a0 + a1) / 2, (0.14, 0.14, (a1 - a0).length), (a1 - a0).to_track_quat("Z", "Y").to_euler())
        for row in range(-int(r * 0.6), int(r * 0.6), 2):
            obj("cube", grow, (cx + row, cy, z + 1.9), (0.18, r * 1.15, 0.12))
            for k in range(int(r * 1.3)):
                obj("rough", M["leaf1"], (cx + row, cy - r * 0.6 + k * 0.95, z + 1.3), (0.85, 0.85, 0.8))
    for x, y in ((14, 36), (20, 52), (16, 74), (-9, 60), (-7, 118), (22, 98)):
        z = ground(x, y)
        obj("cube", M["metal"], (x, y, z + 1.6), (4.2, 7, 2.6), bevel=0.9)
        obj("cube", warm, (x - 2.13 * math.copysign(1, x), y, z + 1.9), (0.05, 4.6, 0.7))
        for wx in (-1.9, 1.9):
            for wy in (-2.4, 0, 2.4):
                obj("cyl", M["tyre"], (x + wx, y + wy, z + 0.6), (1.3, 1.3, 0.6), (0, math.pi / 2, 0))
    for x, y in ((-60, 150), (58, 170), (30, 210)):
        z = ground(x, y)
        obj("cyl", M["metal"], (x, y, z + 14), (0.8, 0.8, 28))
        obj("ball", M["tail"], (x, y, z + 28), (1.1, 1.1, 1.1))
    folk = []
    for i in range(17):                                      # the caravan, walking after the sunset
        x = 4.0 + rng.uniform(-1.4, 1.4) - i * 0.12
        y = 9 + i * 3.1 + rng.uniform(-0.8, 0.8)
        p, legs = person(M["cloth"][i % 6], M, 0.68 if i % 6 == 3 else rng.uniform(0.94, 1.04))
        p.rotation_euler = (0, 0, 0.3)
        obj("cube", M["cloth"][(i + 2) % 6], (0, -0.27, 1.3), (0.42, 0.26, 0.55), parent=p, bevel=0.09)
        if i % 4 == 0:
            obj("ball", warm, (0.42, 0.1, 0.95), (0.16, 0.16, 0.2), parent=p)
        folk.append((p, legs, x, y, rng.random() * 6.28))
    cam = camera(32, fstop=3.2, focus=18)

    def update(t):
        for p, legs, x, y, ph in folk:
            k = t * 3.6 + ph
            xx, yy = x - 0.33 * t, y + 1.1 * t
            p.location = (xx, yy, ground(xx, yy) + abs(math.sin(k)) * 0.04)
            stride(legs, k, 0.4)
        k = smooth(4.5, 12, t)
        pos = Vector((8.6, -1 + 1.1 * t, 2.1)).lerp(Vector((20, -8 + t, 17)), k)
        tgt = Vector((-3, 34, 2.4)).lerp(Vector((-14, 90, 3)), k)
        aim(cam, pos, tgt)
        cam.data.dof.focus_distance = 16 + 50 * k
    return update


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shot", choices=list(DUR))
    ap.add_argument("--stills")
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--samples", type=int, default=20)
    a = ap.parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    update = globals()["build_" + a.shot]()
    sc = bpy.context.scene
    W, H = map(int, a.res.split("x"))
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = a.samples, True, 0.03
    cy.use_denoising = True
    cy.max_bounces, cy.transparent_max_bounces = 4, 8
    cy.volume_bounces = 0
    cy.sample_clamp_indirect = 8
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = {"morning": 0.7, "storm": 2.3, "surge": 0.15, "ruins": 0.45, "settlement": 0.25}[a.shot]
    out = ROOT / "renders" / "frames" / a.shot
    out.mkdir(parents=True, exist_ok=True)
    total = int(DUR[a.shot] * a.fps)
    frames = [int(x) for x in a.stills.split(",")] if a.stills else range(total)
    for n in frames:
        path = out / (f"still_{n:04d}.png" if a.stills else f"{n:04d}.png")
        if path.exists() and not a.stills:
            continue
        update(n / a.fps)
        sc.render.filepath = str(path.with_suffix(".tmp.png"))
        bpy.ops.render.render(write_still=True)
        path.with_suffix(".tmp.png").rename(path)
        print(f"FRAME {a.shot} {n + 1}/{total}", flush=True)


if __name__ == "__main__":
    main()
