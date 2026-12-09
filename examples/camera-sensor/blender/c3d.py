"""The hybrid style's 3D shots, built and rendered in Blender (EEVEE) from this script alone.

One world at true relative scale: phone (cm), sensor chip (mm), pixels (micrometres),
silicon lattice (lattice constant a = 5.43 angstrom). The camera never cuts: the world is
scaled about the point of interest, so a single move runs from the phone to the atoms.

Every frame is a pure function of absolute video time, like the 2D engine.

  blender -b --python blender/c3d.py -- still 100.9 out.png
  blender -b --python blender/c3d.py -- range 90 155.4 out/3d [k n]     (worker k of n)
"""
import bpy, bmesh, sys, os, math, json, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # the project folder
sys.path.insert(0, ROOT)
import physics as P

FPS, W, H = 60, 1920, 1080
A_CM = 5.431e-8                      # silicon lattice constant in cm
UNIT = {0: 1.0, 1: 0.1, 2: 1e-4, 3: A_CM}   # level unit in cm: cm, mm, micrometre, a
CAM_D, HALF = 10.0, 2.025            # camera distance and visible half-height at the focus (50 mm lens)
RANGES = [(15.6, 21.3), (89.9, 155.5)]

PAL = dict(bg="#0d0f14", fg="#efe9dc", electron="#ffd84d", hole="#ff6ec7", donor="#39c5bb", acceptor="#ff9e4a",
           si="#3a4352", si_edge="#77839a", metal="#8d99ab", panel="#1a1f29")


def srgb(hx):
    hx = hx.lstrip("#")
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def lin3(rgb):
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def ramp(t, a, b):
    return ease((t - a) / (b - a))


def lerp(a, b, k):
    return a + (b - a) * k


def span(t, a, b, fi=0.35, fo=0.35):
    return min(ramp(t, a, a + fi), 1 - ramp(t, b - fo, b))


def logfade(h, lo, hi):
    """0 below lo, 1 above hi, smooth in log h."""
    return ease((math.log(h) - math.log(lo)) / (math.log(hi) - math.log(lo)))


def wander(seed, t, c, r, speed=1.0):
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.28) for _ in range(6)]
    fr = [rr.uniform(0.5, 1.3) * speed for _ in range(6)]
    return Vector((c[0] + r[0] * (0.6 * math.sin(fr[0] * t + ph[0]) + 0.4 * math.sin(fr[1] * 1.7 * t + ph[1])),
                   c[1] + r[1] * (0.6 * math.sin(fr[2] * t + ph[2]) + 0.4 * math.sin(fr[3] * 1.7 * t + ph[3])),
                   c[2] + r[2] * (0.6 * math.sin(fr[4] * t + ph[4]) + 0.4 * math.sin(fr[5] * 1.7 * t + ph[5]))))


# ---------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
scene.render.fps = FPS
scene.eevee.taa_render_samples = 8
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.compression = 20
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (*srgb(PAL["bg"]), 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

MATS = {}


def mat(name, base, emit=None, strength=0.0, alpha=1.0, rough=0.5, metallic=0.0, rim=0.0, blend=False):
    """Principled material. Object colour alpha fades the object (dithered), so whole levels can dissolve."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = alpha
    nt.links.new(oi.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Alpha"])
    e = emit if emit is not None else base
    if rim > 0:
        # soft rim: emission grows toward grazing angles, which reads as a lit edge on a dark ball
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY_ADD"
        m2.inputs[1].default_value = rim
        m2.inputs[2].default_value = strength
        nt.links.new(lw.outputs["Facing"], m2.inputs[0])
        nt.links.new(m2.outputs[0], b.inputs["Emission Strength"])
    else:
        b.inputs["Emission Strength"].default_value = strength
    b.inputs["Emission Color"].default_value = (*e, 1)
    m.surface_render_method = "BLENDED" if blend else "DITHERED"
    MATS[name] = m
    return m


def mesh_sphere(name, r=1.0, seg=24):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    return me


def mesh_cyl(name, r=1.0, seg=12):
    """Unit cylinder along +Z from 0 to 1."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=1.0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.5))
    for f in bm.faces:
        f.smooth = len(f.verts) == 4
    bm.to_mesh(me)
    bm.free()
    return me


def mesh_box(name, sx=1.0, sy=1.0, sz=1.0, bevel=0.0, seg=3):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, verts=bm.verts, vec=(sx, sy, sz))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect="EDGES", profile=0.5)
        for f in bm.faces:
            f.smooth = True
    bm.to_mesh(me)
    bm.free()
    return me


def mesh_torus(name, R=1.0, r=0.25, seg=28, tube=10):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(tube):
            b = 2 * math.pi * j / tube
            ring.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), r * math.sin(b), (R + r * math.cos(b)) * math.sin(a))))
        rings.append(ring)
    for i in range(seg):
        for j in range(tube):
            f = bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % tube], rings[i][(j + 1) % tube]))
            f.smooth = True
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return me


ROOTS = {}
LEVEL_OBJS = {0: [], 1: [], 2: [], 3: []}
for lv in range(4):
    e = bpy.data.objects.new("root%d" % lv, None)
    scene.collection.objects.link(e)
    ROOTS[lv] = e


def add(lv, name, me, material, loc=(0, 0, 0), scale=(1, 1, 1), fade_group=True):
    o = bpy.data.objects.new(name, me)
    o.parent = ROOTS[lv]
    o.location = loc
    o.scale = scale if hasattr(scale, "__len__") else (scale, scale, scale)
    if material is not None and len(me.materials) == 0:
        me.materials.append(material)
    scene.collection.objects.link(o)
    if material is not None and me.materials[0] != material:
        # shared mesh, different material: link the slot to the object instead of the mesh
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = material
    o["a"] = 1.0            # own alpha, multiplied by the level alpha every frame
    LEVEL_OBJS[lv].append(o)
    return o


def stick(o, p, q, r):
    """Place a unit +Z cylinder between p and q."""
    p, q = Vector(p), Vector(q)
    d = q - p
    o.location = p
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.scale = (r, r, d.length)


ME_SPH = mesh_sphere("sph")
ME_SPH_LO = mesh_sphere("sphlo", seg=12)
ME_CYL = mesh_cyl("cyl")
ME_TOR = mesh_torus("tor")


def photon_curve(name, lam, sigma, amp, radius, n=120):
    """Wave packet travelling along -Z: Gaussian envelope times a sine, as a tube."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(n - 1)
    L = 2.6 * sigma
    for i in range(n):
        z = -L + 2 * L * i / (n - 1)
        x = amp * math.exp(-z * z / (2 * sigma * sigma)) * math.sin(2 * math.pi * z / lam)
        sp.points[i].co = (x, 0, z, 1)
    return cu


def photon_mat(nm):
    c = lin3(P.wavelength_rgb(nm))
    return mat("ph%d" % nm, c, c, 6.0)


# =============================================================== level 0: the phone (cm)
PH_C = Vector((2.0, -5.9, 0.0))            # phone centre; the main lens sits at the origin
m_body = mat("body", srgb("#1a1f29"), srgb("#77839a"), 0.02, rough=0.35, metallic=0.6, rim=0.5)
m_bump = mat("bump", srgb("#232a36"), srgb("#77839a"), 0.02, rough=0.3, metallic=0.7, rim=0.6)
m_ring = mat("ring", srgb("#8d99ab"), srgb("#8d99ab"), 0.15, rough=0.25, metallic=1.0, rim=0.8)
m_glass = mat("glass", srgb("#0d0f14"), srgb("#3a4352"), 0.05, alpha=0.55, rough=0.05, rim=0.4)
add(0, "body", mesh_box("body", 7.2, 15.0, 0.8, 0.35, 6), m_body, (PH_C.x, PH_C.y, -0.1))
add(0, "bump", mesh_box("bumpm", 3.5, 3.5, 0.22, 0.1, 5), m_bump, (0.72, -0.72, 0.36))
for i, (lx, ly) in enumerate(((0, 0), (1.45, -1.45))):
    add(0, "ring%d" % i, mesh_torus("ringm%d" % i, 0.78, 0.09, 96, 14), m_ring, (lx, ly, 0.5)).rotation_euler = (math.pi / 2, 0, 0)
    add(0, "barrel%d" % i, mesh_cyl("barrelm%d" % i, 0.78, 40), mat("barrel", srgb("#0d0f14"), None, 0, rough=0.6), (lx, ly, 0.3), (1, 1, 0.16))
    g_ = add(0, "glass%d" % i, mesh_cyl("glassm%d" % i, 0.7, 40), m_glass, (lx, ly, 0.455), (1, 1, 0.03))
add(0, "flash", mesh_cyl("flashm", 0.2, 24), mat("flashmat", srgb("#efe9dc"), srgb("#efe9dc"), 0.6), (1.5, 0.05, 0.46), (1, 1, 0.03))

# =============================================================== level 1: the sensor chip (mm)
Z_TOP_UM = 1.2                               # silicon surface sits 1.2 um above the origin (the lattice is inside the pixel)
CHIP_W, CHIP_H = 6.0, 4.5


def chip_material():
    m = bpy.data.materials.new("chip")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.005
    br.inputs["Brick Width"].default_value = 0.075
    br.inputs["Row Height"].default_value = 0.075
    br.inputs["Color1"].default_value = (*srgb("#3a465c"), 1)
    br.inputs["Color2"].default_value = (*srgb("#46536e"), 1)
    br.inputs["Mortar"].default_value = (*srgb("#12151c"), 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.55
    b.inputs["Roughness"].default_value = 0.4
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Alpha"], b.inputs["Alpha"])
    m.surface_render_method = "DITHERED"
    return m


chip_plane = add(1, "chip", mesh_box("chipm", CHIP_W, CHIP_H, 0.02), chip_material(), (0, 0, -0.012))
add(1, "pkg", mesh_box("pkgm", CHIP_W + 1.6, CHIP_H + 1.6, 0.3, 0.08, 3), mat("pkg", srgb("#161a22"), srgb("#77839a"), 0.02, rough=0.5, rim=0.3), (0, 0, -0.18))
for k in range(17):
    for sgn in (-1, 1):
        add(1, "pad", mesh_box("padm", 0.16, 0.26, 0.02), mat("pad", srgb("#8d99ab"), srgb("#8d99ab"), 0.5, metallic=1.0, rough=0.3),
            (-CHIP_W / 2 + 0.2 + k * (CHIP_W - 0.4) / 16, sgn * (CHIP_H / 2 + 0.42), -0.02))

# hook: photons falling on the chip, each leaving one electron (symbolic at this scale, as in the 2D version)
HOOK_EV = []
_r = random.Random(12)
_t = 17.9
while _t < 21.4:
    HOOK_EV.append((_t, _r.choice([450, 550, 650]), _r.uniform(-2.2, 2.2), _r.uniform(-1.5, 1.5)))
    _t += _r.expovariate(1 / 0.085) + 0.02
CU1 = {nm: photon_curve("cu1_%d" % nm, 0.16 * nm / 550, 0.22, 0.09, 0.016, 80) for nm in (450, 550, 650)}
HOOK_OBJ = []
for i, (t0, nm, x, y) in enumerate(HOOK_EV):
    po = bpy.data.objects.new("hp%d" % i, CU1[nm])
    po.parent = ROOTS[1]
    if len(CU1[nm].materials) == 0:
        CU1[nm].materials.append(photon_mat(nm))
    scene.collection.objects.link(po)
    eo = add(1, "he%d" % i, ME_SPH_LO, mat("efree", srgb(PAL["electron"]), srgb(PAL["electron"]), 5.0), (x, y, 0.03), 0.035)
    LEVEL_OBJS[1].remove(eo)
    HOOK_OBJ.append((po, eo))

# =============================================================== level 2: pixels (micrometres)
PITCH, NPIX, DEPTH = 2.0, 10, 5.0             # 21 x 21 patch
m_si2 = mat("si2", srgb("#2a3140"), srgb("#77839a"), 0.03, alpha=0.30, rough=0.4, rim=0.25)
m_well = mat("well", srgb(PAL["donor"]), srgb(PAL["donor"]), 0.22, alpha=0.30, rough=0.5, rim=0.5)
m_fill = mat("fill", srgb("#c9a93a"), srgb(PAL["electron"]), 0.55, alpha=0.6)
m_wire = mat("wire", srgb("#8d99ab"), srgb("#8d99ab"), 0.12, metallic=1.0, rough=0.35)
ME_SI2 = mesh_box("si2m", PITCH - 0.12, PITCH - 0.12, DEPTH)
WELL_W, WELL_TOP, WELL_H = 1.5, 0.25, 1.7     # n region: 0.25 to 1.95 um deep
ME_WELL = mesh_box("wellm", WELL_W, WELL_W, WELL_H)
ME_FILL = mesh_box("fillm", WELL_W - 0.1, WELL_W - 0.1, 1.0)
ME_WIRE = mesh_box("wirem", PITCH * 0.7, 0.16, 0.12)
PIX = {}
_r = random.Random(7)
FILL_OBJS = []
for j in range(-NPIX, NPIX + 1):
    for i in range(-NPIX, NPIX + 1):
        x, y = i * PITCH, j * PITCH
        si = add(2, "si", ME_SI2, m_si2, (x, y, Z_TOP_UM - DEPTH / 2))
        we = add(2, "well", ME_WELL, m_well, (x, y, Z_TOP_UM - WELL_TOP - WELL_H / 2))
        objs = [si, we]
        if (i, j) != (0, 0):
            f = _r.uniform(0.08, 0.8)
            fi = add(2, "fill", ME_FILL, m_fill, (x, y, Z_TOP_UM - WELL_TOP - WELL_H + 0.04 + f * WELL_H * 0.2), (1, 1, f * WELL_H * 0.4))
            objs.append(fi)
            FILL_OBJS.append(fi)
        if abs(i) <= 4 and abs(j) <= 2:
            for k in range(2):
                objs.append(add(2, "wire", ME_WIRE, m_wire, (x + (0.2 if k else -0.2), y - 0.4 + 0.8 * k, Z_TOP_UM - DEPTH - 0.25 - 0.3 * k)))
        PIX[(i, j)] = objs
add(2, "base", mesh_box("basem", (2 * NPIX + 1) * PITCH + 2, (2 * NPIX + 1) * PITCH + 2, 0.3), mat("base", srgb("#161a22"), None, 0, rough=0.6),
    (0, 0, Z_TOP_UM - DEPTH - 1.0))

# photons into the centre pixel: exponential absorption depth, one electron each
V_PH = 4.6                                    # um per second on screen
PIX_EV = []
_r = random.Random(5)
_t, _n = 136.9, 0
while _t < 150.5:
    nm = (450, 650, 550)[_n % 3] if _n < 6 else _r.choice([450, 550, 650])
    PIX_EV.append((_t, nm, _r.uniform(-0.62, 0.62), _r.uniform(-0.45, 0.1), _r.expovariate(1.0 / P.ABS_DEPTH_UM[nm])))
    _t += _r.expovariate(1 / 0.30) + 0.08
    _n += 1
Z_ENTER = Z_TOP_UM + 3.2


def pix_t_abs(e):
    t0, nm, x, y, d = e
    return t0 + (Z_ENTER - (Z_TOP_UM - min(d, DEPTH + 0.4))) / V_PH


def pix_collected(t):
    return sum(1 for e in PIX_EV if e[4] <= DEPTH and pix_t_abs(e) + 0.7 <= t)


def pix_slot(n):
    per = 8
    return Vector((-0.6 + (n % per) * 0.171, -0.62, Z_TOP_UM - WELL_TOP - WELL_H + 0.14 + (n // per) * 0.16))


CU2 = {nm: photon_curve("cu2_%d" % nm, nm / 1000.0, 0.42, 0.17, 0.028, 100) for nm in (450, 550, 650)}
m_efree = mat("efree", srgb(PAL["electron"]), srgb(PAL["electron"]), 5.0)
m_hole = mat("holem", srgb(PAL["hole"]), srgb(PAL["hole"]), 4.0)
PIX_OBJ = []
for i, e in enumerate(PIX_EV):
    nm = e[1]
    po = bpy.data.objects.new("pp%d" % i, CU2[nm])
    po.parent = ROOTS[2]
    if len(CU2[nm].materials) == 0:
        CU2[nm].materials.append(photon_mat(nm))
    scene.collection.objects.link(po)
    eo = add(2, "pe%d" % i, ME_SPH_LO, m_efree, (0, 0, 0), 0.06)
    ho = add(2, "phl%d" % i, ME_TOR, m_hole, (0, 0, 0), 0.06)
    fo = add(2, "pf%d" % i, ME_SPH_LO, mat("flash%d" % nm, lin3(P.wavelength_rgb(nm)), lin3(P.wavelength_rgb(nm)), 2.0, alpha=0.35, blend=True), (0, 0, 0), 0.1)
    for o in (eo, ho, fo):
        LEVEL_OBJS[2].remove(o)
    PIX_OBJ.append((po, eo, ho, fo))

# =============================================================== level 3: the silicon lattice (units of a)
LX, LZ = 3.3, 0.95
S2 = math.sqrt(2) / 4                         # spacing of (110) planes, 0.354 a


def cr(p):
    """Crystal coordinates -> world, looking down [110]."""
    return Vector(((p[0] - p[1]) / math.sqrt(2), (p[0] + p[1]) / math.sqrt(2), p[2]))


ATOMS = {}      # key (4x,4y,4z) -> dict(pos, sub, plane)
for i in range(-8, 9):
    for j in range(-8, 9):
        for k in range(-3, 4):
            for f in ((0, 0, 0), (0, 2, 2), (2, 0, 2), (2, 2, 0)):
                for b in (0, 1):
                    key = (4 * i + f[0] + b, 4 * j + f[1] + b, 4 * k + f[2] + b)
                    w = cr([c / 4 for c in key])
                    plane = round(w.y / S2)
                    if abs(w.x) <= LX and abs(w.z) <= LZ and abs(plane) <= 1:
                        ATOMS[key] = dict(pos=w, sub=b, plane=plane)
BONDS = []      # (keyA, keyB)
for key, at in ATOMS.items():
    if at["sub"] == 0:
        for d in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)):
            q = (key[0] + d[0], key[1] + d[1], key[2] + d[2])
            if q in ATOMS:
                BONDS.append((key, q))

m_si = mat("si", srgb(PAL["si"]), srgb(PAL["si_edge"]), 0.05, rough=0.45, rim=0.9)
m_si_far = mat("si_far", srgb("#262c37"), srgb(PAL["si_edge"]), 0.02, rough=0.6, rim=0.35)
m_bond = mat("bond", srgb("#4a5363"), srgb("#77839a"), 0.12, rough=0.5)
m_bond_far = mat("bond_far", srgb("#2c333f"), srgb("#77839a"), 0.03, rough=0.6)
m_ebound = mat("ebound", srgb("#c9a93a"), srgb(PAL["electron"]), 1.1)
m_ebound_far = mat("ebound_far", srgb("#6f5f2a"), srgb(PAL["electron"]), 0.25)
m_donor = mat("donor", srgb(PAL["donor"]), srgb(PAL["donor"]), 0.8, rough=0.4)
m_acc = mat("acc", srgb("#f07f1e"), srgb("#f07f1e"), 0.55, rough=0.4)
m_sign = mat("sign", srgb(PAL["bg"]), srgb(PAL["bg"]), 0.0, rough=0.8)
m_hi = mat("hi", srgb(PAL["fg"]), srgb(PAL["fg"]), 2.2)
R_AT, R_BOND, R_E = 0.085, 0.016, 0.026
ME_SPH_A = bpy.data.meshes.new_from_object(bpy.data.objects.new("tmpa", ME_SPH)) if False else mesh_sphere("sphA")
ME_SPH_F = mesh_sphere("sphF")
ME_CYL_A, ME_CYL_F = mesh_cyl("cylA"), mesh_cyl("cylF")
ME_E_A, ME_E_F = mesh_sphere("eA", seg=12), mesh_sphere("eF", seg=12)
ATOM_OBJ, SLOT_OBJ, SLOT_POS = {}, {}, {}
for key, at in ATOMS.items():
    near = at["plane"] == 0
    ATOM_OBJ[key] = add(3, "at", ME_SPH_A if near else ME_SPH_F, m_si if near else m_si_far, at["pos"], R_AT)
for bi, (ka, kb) in enumerate(BONDS):
    pa, pb = ATOMS[ka]["pos"], ATOMS[kb]["pos"]
    near = ATOMS[ka]["plane"] == 0 and ATOMS[kb]["plane"] == 0
    o = add(3, "bond", ME_CYL_A if near else ME_CYL_F, m_bond if near else m_bond_far)
    stick(o, pa, pb, R_BOND)
    for w, f in enumerate((0.36, 0.64)):
        pos = pa.lerp(pb, f)
        SLOT_POS[(bi, w)] = pos
        SLOT_OBJ[(bi, w)] = add(3, "e", ME_E_A if near else ME_E_F, m_ebound if near else m_ebound_far, pos, R_E)


def plane0(key):
    return ATOMS[key]["plane"] == 0


def bonds_of(key):
    return [bi for bi, (a, b) in enumerate(BONDS) if a == key or b == key]


def nearest_atom(x, z, need4=True, skip=()):
    best, bd = None, 1e9
    for key, at in ATOMS.items():
        if key in skip or at["plane"] != 0 or (need4 and len(bonds_of(key)) < 4):
            continue
        d = (at["pos"].x - x) ** 2 + (at["pos"].z - z) ** 2
        if d < bd:
            best, bd = key, d
    return best


def inplane_bond(x, z):
    """In-plane bond (both atoms in the middle plane) whose midpoint is nearest (x, z)."""
    best, bd = None, 1e9
    for bi, (a, b) in enumerate(BONDS):
        if plane0(a) and plane0(b):
            m = (ATOMS[a]["pos"] + ATOMS[b]["pos"]) / 2
            d = (m.x - x) ** 2 + (m.z - z) ** 2
            if d < bd:
                best, bd = bi, d
    return best


def bond_mid(bi):
    a, b = BONDS[bi]
    return (ATOMS[a]["pos"] + ATOMS[b]["pos"]) / 2


C_ATOM = nearest_atom(-0.35, 0.0)                     # the atom whose four bonds are counted
C_BONDS = bonds_of(C_ATOM)
HI_OBJ = []
for bi in C_BONDS:
    a, b = BONDS[bi]
    o = add(3, "hi", ME_CYL, m_hi)
    stick(o, ATOMS[a]["pos"], ATOMS[b]["pos"], R_BOND * 2.1)
    HI_OBJ.append(o)
HI_RING = add(3, "hiring", ME_TOR, m_hi, ATOMS[C_ATOM]["pos"], R_AT * 1.45)

HIT1 = inplane_bond(0.55, 0.3)                        # bond the green photon breaks (s06)
P_SITE = nearest_atom(-1.05, -0.1)
B_SITE = nearest_atom(1.05, -0.1)
HIT2 = inplane_bond(0.0, 0.05)                        # bond broken inside the depletion zone (s08)
ZONE = 1.42                                           # half-width of the depletion zone, in a


def pick_sites(xs_zs, taken):
    out = []
    for (x, z) in xs_zs:
        k = nearest_atom(x, z, need4=False, skip=taken)      # never drop a dopant: counts must match the carriers
        out.append(k)
        taken.add(k)
    return out


_taken = {P_SITE, B_SITE, C_ATOM}
DZ_P = [P_SITE] + pick_sites([(-0.55, 0.6), (-0.7, -0.75), (-1.2, 0.75)], _taken)
DZ_B = [B_SITE] + pick_sites([(0.55, -0.6), (0.7, 0.75), (1.2, -0.75)], _taken)
N_BULK = pick_sites([(-2.0, 0.5), (-2.6, -0.5), (-3.0, 0.7), (-1.9, -0.8)], _taken)
P_BULK = pick_sites([(2.0, -0.5), (2.6, 0.5), (3.0, -0.7), (1.9, 0.8)], _taken)
ME_ION = mesh_box("ionm", 1, 1, 1, 0.12, 3)
ME_BAR = mesh_box("barm", 1, 1, 1)
ION = {}
for key in DZ_P + N_BULK + DZ_B + P_BULK:
    donor = key in DZ_P or key in N_BULK
    pos = ATOMS[key]["pos"]
    cube = add(3, "ion", ME_ION, m_donor if donor else m_acc, pos, R_AT * 1.75)
    bars = [add(3, "bar", ME_BAR, m_sign, pos + Vector((0, -R_AT * 0.9, 0)), (R_AT * 1.05, R_AT * 0.12, R_AT * 0.26))]
    if donor:
        bars.append(add(3, "bar", ME_BAR, m_sign, pos + Vector((0, -R_AT * 0.9, 0)), (R_AT * 0.26, R_AT * 0.12, R_AT * 1.05)))
    ION[key] = (cube, bars, donor)

# mobile carriers in the lattice
E_FREE = [add(3, "ef%d" % i, ME_SPH, m_efree, (0, 0, 0), 0.05) for i in range(10)]
HOLES = [add(3, "hl%d" % i, ME_TOR, m_hole, (0, 0, 0), 0.05) for i in range(10)]
FLASH = [add(3, "fl%d" % i, ME_SPH, mat("flashw", srgb(PAL["fg"]), srgb(PAL["fg"]), 5.0, alpha=0.6), (0, 0, 0), 0.1) for i in range(8)]
for o in E_FREE + HOLES + FLASH:
    LEVEL_OBJS[3].remove(o)
CU3 = {nm: photon_curve("cu3_%d" % nm, 0.2 * nm / 550, 0.34, 0.13, 0.02, 110) for nm in (550, 1300)}
PH3 = {}
for nm in (550, 1300):
    c = lin3(P.wavelength_rgb(nm)) if nm < 800 else srgb("#a8483c")
    CU3[nm].materials.append(mat("ph3_%d" % nm, c, c, 6.0 if nm < 800 else 3.0))
    for tag in ("a", "b"):
        o = bpy.data.objects.new("ph3_%d%s" % (nm, tag), CU3[nm])
        o.parent = ROOTS[3]
        scene.collection.objects.link(o)
        PH3[(nm, tag)] = o
ZONE_BOX = add(3, "zone", mesh_box("zonem", 2 * ZONE, 3 * S2, 2 * LZ + 0.3), mat("zonemat", srgb(PAL["fg"]), srgb(PAL["fg"]), 0.25, alpha=0.07, blend=True), (0, 0, 0))
LEVEL_OBJS[3].remove(ZONE_BOX)
ARROWS = []
m_arrow = mat("arrow", srgb(PAL["fg"]), srgb(PAL["fg"]), 2.5)
ME_CONE = bpy.data.meshes.new("cone")
_bm = bmesh.new()
bmesh.ops.create_cone(_bm, cap_ends=True, segments=16, radius1=1.0, radius2=0.0, depth=1.0)
_bm.to_mesh(ME_CONE)
_bm.free()
for z in (-0.5, 0.0, 0.5):
    sh = add(3, "ash", ME_CYL, m_arrow)
    stick(sh, (-0.62, -S2 * 1.6, z + 0.12), (0.5, -S2 * 1.6, z + 0.12), 0.02)
    hd = add(3, "ahd", ME_CONE, m_arrow, (0.6, -S2 * 1.6, z + 0.12), (0.06, 0.06, 0.2))
    hd.rotation_euler = (0, math.pi / 2, 0)
    LEVEL_OBJS[3].remove(sh)
    LEVEL_OBJS[3].remove(hd)
    ARROWS.append((sh, hd))

# camera and lights
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 50
cam_data.sensor_width = 36
cam_data.clip_start, cam_data.clip_end = 0.05, 2000
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
for i, (rot, energy, colr) in enumerate((((0.9, 0.2, -0.6), 2.6, (1, 0.97, 0.92)), ((1.2, 0, 2.4), 1.2, (0.7, 0.8, 1.0)), ((-0.4, 0.3, 0.5), 0.6, (0.8, 0.85, 1.0)))):
    ld = bpy.data.lights.new("sun%d" % i, "SUN")
    ld.energy = energy
    ld.color = colr
    ld.use_shadow = False
    lo = bpy.data.objects.new("sun%d" % i, ld)
    lo.rotation_euler = rot
    scene.collection.objects.link(lo)


# =============================================================== the camera move
def cam_state(t):
    """-> h (visible half-height at the focus, cm), focus (cm), elevation, azimuth (degrees)."""
    a = A_CM
    um = 1e-4
    if t < 30:                                       # hook: push in on the lens until the sensor fills the frame
        u = ramp(t, 15.9, 20.9)
        h = math.exp(lerp(math.log(10.5), math.log(0.36), u))
        f = PH_C * (1 - ramp(t, 15.9, 18.6))
        return h, f, lerp(50, 70, u), lerp(20, 4, u)
    if t < 94.6:                                     # the zoom: phone -> lens -> sensor -> pixel -> lattice
        u = ramp(t, 90.1, 94.5)
        lh = lerp(math.log10(11.0), math.log10(1.4 * a), u)
        h = 10 ** lh
        f = PH_C * (1 - ramp(lh, 1.0, 0.0) if lh < 1.0 else 1.0)
        el = lerp(58, 78, clamp((1.04 - lh) / 2.5)) if lh > -3 else lerp(78, 5, ramp(lh, -3.0, -6.2))
        az = lerp(22, 0, clamp((1.04 - lh) / 2.0)) if lh > -3 else lerp(0, 20, ramp(lh, -3.6, -6.8))
        return h, f, el, az
    if t < 136.0:                                    # in the lattice
        h = 1.4 * a
        h *= lerp(1.0, 1.12, ramp(t, 111.0, 114.0))
        k8 = ramp(t, 121.8, 123.6)
        h *= lerp(1.0, 1.36, k8)
        fz = lerp(0.0, -0.62, k8) * a                # make room for the hill inset under the lattice
        az = 20 + 5 * math.sin((t - 94.5) * 0.23) - 8 * k8
        el = 5 + 2 * math.sin((t - 94.5) * 0.17)
        return h, Vector((0, 0, fz)), el, az
    if t < 150.2:                                    # back out to one pixel, seen from the side
        u = ramp(t, 136.0, 137.9)
        h0, f0 = 1.4 * 1.12 * 1.36 * a, Vector((0, 0, -0.62 * a))
        h = math.exp(lerp(math.log(h0), math.log(3.5 * um), u))
        f = f0.lerp(Vector((0.9 * um, 0, (Z_TOP_UM - DEPTH / 2 + 0.25) * um)), u)
        return h, f, lerp(6, 7, u), lerp(12, 14 + 3 * math.sin((t - 138) * 0.2), u)
    u = ramp(t, 150.2, 154.9)                        # back out to the whole chip
    h = math.exp(lerp(math.log(3.5 * um), math.log(0.34), u))
    f = Vector((0.9 * um, 0, (Z_TOP_UM - DEPTH / 2 + 0.25) * um)) * (1 - ramp(t, 150.2, 152.0))
    return h, f, lerp(7, 66, ramp(t, 150.4, 153.6)), lerp(14, 6, u)


def set_alpha(o, a):
    a = clamp(a)
    o.hide_render = a < 0.004
    o.color = (1, 1, 1, a)


def place(o, pos, scale=None, a=1.0, la=1.0):
    o.location = pos
    if scale is not None:
        o.scale = (scale, scale, scale)
    set_alpha(o, a * la)


def face_cam(o):
    """Rings are modelled in the XZ plane; turn them toward the camera."""
    o.rotation_mode = "QUATERNION"
    d = (cam.matrix_world.translation - o.matrix_world.translation)
    o.rotation_quaternion = d.to_track_quat("Y", "Z")


def hop_path(start_bi, direction, n):
    """Chain of in-plane bonds stepping in +x or -x from a starting bond (for hole hopping)."""
    path = [start_bi]
    cur = bond_mid(start_bi)
    for _ in range(n):
        best, bd = None, 1e9
        for bi, (a, b) in enumerate(BONDS):
            if bi in path or not (plane0(a) and plane0(b)):
                continue
            m = bond_mid(bi)
            dx = (m.x - cur.x) * direction
            if 0.2 < dx < 0.6:
                d = abs(m.z - cur.z) + abs(dx - 0.354)
                if d < bd:
                    best, bd = bi, d
        if best is None:
            break
        path.append(best)
        cur = bond_mid(best)
    return path


# ---- lattice story, absolute times (mirrors the 2D scenes s06-s08)
T_HIT1, T_RECOMB = 100.5, 113.3
T_P_IN, T_E2, T_PPLUS = 114.0, 114.5, 117.5
T_B_IN, T_H2, T_HOP1, T_HOP2 = 119.1, 119.9, 120.7, 121.45
T_MORE, T_MEET = 122.4, [125.0, 125.7, 126.3, 126.9]
T_ZONE, T_ARROW, T_HIT2 = 127.3, 128.4, 131.5
B_HOLE_BOND = [bi for bi in bonds_of(B_SITE) if plane0(BONDS[bi][0]) and plane0(BONDS[bi][1])][0]
B_HOPS = hop_path(B_HOLE_BOND, +1, 2)
H2_HOPS = hop_path(HIT2, +1, 5)


def slot_of(bi, near_key=None):
    """Which of the two electrons in a bond: the one nearer a given atom, else index 0."""
    if near_key is None:
        return (bi, 0)
    a, b = BONDS[bi]
    return (bi, 0) if a == near_key else (bi, 1)


def hole_chain(t, path, t0, times, hop=0.35):
    """Hole starts in path[0] at t0 and hops along the path at the given times.
    Returns (hole position, {slot: position override}, {slot hidden})."""
    slots = [(bi, 0) for bi in path]
    idx, frac = 0, 0.0
    for k, th in enumerate(times):
        if k + 1 >= len(slots):
            break
        if t >= th + hop:
            idx = k + 1
        elif t >= th:
            idx, frac = k, ease((t - th) / hop)
            break
    over, hidden = {}, set()
    if t < t0:
        return None, over, hidden
    # electrons that have already hopped sit one slot back along the path
    for k in range(1, idx + 1):
        over[slots[k]] = SLOT_POS[slots[k - 1]]
    hidden.add(slots[0]) if idx == 0 and frac == 0 else None
    if frac > 0 and idx + 1 < len(slots):
        over[slots[idx + 1]] = SLOT_POS[slots[idx + 1]].lerp(SLOT_POS[slots[idx]], frac)
        hpos = SLOT_POS[slots[idx]].lerp(SLOT_POS[slots[idx + 1]], frac)
    else:
        hpos = SLOT_POS[slots[idx]]
    if idx == 0:
        hidden.add(slots[0])
    return hpos, over, hidden


def update(t):
    h, focus, el, az = cam_state(t)
    S = HALF / h
    for lv in range(4):
        ROOTS[lv].scale = (S * UNIT[lv],) * 3
        ROOTS[lv].location = -S * focus
    e, a = math.radians(min(el, 89.6)), math.radians(az)
    cam.location = (CAM_D * math.cos(e) * math.sin(a), -CAM_D * math.cos(e) * math.cos(a), CAM_D * math.sin(e))
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (-Vector(cam.location)).to_track_quat("-Z", "Y")

    # which levels are on screen
    la = {0: logfade(h, 0.22, 0.7),
          1: logfade(h, 1.2e-3, 3.5e-3),
          2: (1 - logfade(h, 3.0e-3, 9e-3)) * logfade(h, 1.6e-7, 6e-7),
          3: 1 - logfade(h, 3.0e-7, 2.0e-6)}
    fa = ramp(t, 136.8, 138.2) * (1 - ramp(t, 149.8, 151.0))      # neighbours' charge only in the side view
    for o in FILL_OBJS:
        o["a"] = fa
    for lv in range(4):
        for o in LEVEL_OBJS[lv]:
            set_alpha(o, la[lv] * o["a"])
    anchors, vals = {}, {}

    # ---------------- hook photons on the chip
    for (po, eo), (t0, nm, x, y) in zip(HOOK_OBJ, HOOK_EV):
        dt = t - t0
        vis = t < 30 and la[1] > 0.01
        po.hide_render = not (vis and 0 <= dt < 0.5)
        if not po.hide_render:
            po.location = (x, y, 0.3 + 2.2 * (1 - dt / 0.5))
        set_alpha(eo, (clamp((dt - 0.5) * 6) if vis else 0) * la[1])

    # ---------------- pixel: cut-away rows in front of the centre pixel when seen from the side
    if la[2] > 0.004:
        side = 1 - clamp((el - 18) / 22)
        for (i, j), objs in PIX.items():
            k = 1.0
            if j < 0:
                k = 1 - side
            elif side > 0 and (i, j) != (0, 0):
                k = lerp(1.0, 0.55 if j == 0 else 0.3, side)
            for o in objs:
                set_alpha(o, la[2] * k * o["a"])
        n_in = 0
        for (po, eo, ho, fo), ev in zip(PIX_OBJ, PIX_EV):
            t0, nm, x, y, d = ev
            ta = pix_t_abs(ev)
            absorbed = d <= DEPTH
            zd = Z_TOP_UM - d
            po.hide_render = True
            for o in (eo, ho, fo):
                set_alpha(o, 0)
            if t < t0 or t0 > 150.3:
                continue
            if t < ta:
                z = Z_ENTER - (t - t0) * V_PH
                po.hide_render = False
                po.location = (x, y, z)
                continue
            if not absorbed:
                continue
            idx = n_in
            n_in += 1
            dt = t - ta
            if dt < 0.5:
                place(fo, (x, y, zd), 0.08 + 0.3 * dt / 0.5, (1 - dt / 0.5), la[2])
            if dt < 0.9:
                place(ho, (x + 0.12 * dt, y, zd - 0.55 * dt), 0.07, 1 - dt / 0.9, la[2])
            k = ramp(dt, 0.0, 0.7)
            place(eo, Vector((x, y, zd)).lerp(pix_slot(idx), k), 0.062, 1.0, la[2])
        vals["count"] = pix_collected(t)
    else:
        for (po, eo, ho, fo) in PIX_OBJ:
            po.hide_render = True
            for o in (eo, ho, fo):
                set_alpha(o, 0)

    # ---------------- lattice
    for o in E_FREE + HOLES + FLASH:
        set_alpha(o, 0)
    for o in PH3.values():
        o.hide_render = True
    L3 = la[3]
    if L3 > 0.004:
        over, hidden = {}, set()
        ei = hi = fi = 0

        def efree(pos, a=1.0, s=0.05):
            nonlocal ei
            place(E_FREE[ei], pos, s, a, L3)
            ei += 1
            return E_FREE[ei - 1]

        def hole(pos, a=1.0, s=0.05):
            nonlocal hi
            place(HOLES[hi], pos, s, a, L3)
            hi += 1
            return HOLES[hi - 1]

        def flash(pos, t0, dur=0.5, s=0.45):
            nonlocal fi
            dt = t - t0
            if 0 <= dt < dur:
                place(FLASH[fi], pos, 0.06 + s * (dt / dur), (1 - dt / dur) ** 1.5, L3)
            fi += 1

        # four bonds
        for n, o in enumerate(HI_OBJ):
            set_alpha(o, span(t, 95.3 + 0.55 * n, 98.5, 0.3, 0.4) * L3)
        set_alpha(HI_RING, span(t, 94.9, 98.5, 0.3, 0.4) * L3)
        if 94.5 < t < 99:
            anchors["catom"] = ATOMS[C_ATOM]["pos"]
            for n, bi in enumerate(C_BONDS):
                anchors["cb%d" % n] = bond_mid(bi)

        # s06: green photon breaks a bond
        hit = bond_mid(HIT1)
        s1 = (HIT1, 0)
        if 98.9 <= t < T_HIT1:
            o = PH3[(550, "a")]
            o.hide_render = False
            o.location = (hit.x, hit.y, hit.z + (T_HIT1 - t) * 1.9)
        flash(hit, T_HIT1)
        if T_HIT1 <= t < T_RECOMB:
            hidden.add(s1)
            k = ramp(t, T_HIT1, T_HIT1 + 1.2)
            home = wander(11, t, (hit.x + 0.62, -0.1, hit.z + 0.42), (0.14, 0.05, 0.12))
            back = ramp(t, T_RECOMB - 0.9, T_RECOMB)
            ep = SLOT_POS[s1].lerp(home, k).lerp(SLOT_POS[s1], back)
            efree(ep)
            hole(SLOT_POS[s1], ramp(t, T_HIT1, T_HIT1 + 0.3))
            anchors["e1"], anchors["h1"], anchors["hit"] = ep, SLOT_POS[s1], hit
        flash(SLOT_POS[s1], T_RECOMB, 0.45, 0.3)
        if 98.7 <= t < 106.2:
            anchors["hit"] = hit
        # infrared goes straight through
        if 106.3 <= t < 110.9:
            o = PH3[(1300, "a")]
            o.hide_render = False
            irp = Vector((-1.05, 0, 2.6 - (t - 106.5) * 1.25))
            o.location = irp
            anchors["ir"] = irp

        # dopants
        def ion_state(key, a_in, a_sign):
            cube, bars, donor = ION[key]
            set_alpha(cube, a_in * L3)
            for b in bars:
                set_alpha(b, a_in * a_sign * L3)
            set_alpha(ATOM_OBJ[key], (1 - a_in) * L3)

        more = ramp(t, T_MORE, T_MORE + 0.8)
        for key in ION:
            if key == P_SITE:
                ion_state(key, ramp(t, T_P_IN, T_P_IN + 0.8), ramp(t, T_PPLUS, T_PPLUS + 0.7))
            elif key == B_SITE:
                ion_state(key, ramp(t, T_B_IN, T_B_IN + 0.7), ramp(t, T_HOP1, T_HOP1 + 0.4))
            else:
                ion_state(key, more, 1.0)
        pp, bp = ATOMS[P_SITE]["pos"], ATOMS[B_SITE]["pos"]
        if 113.9 < t < 122.0:
            anchors["P"], anchors["B"] = pp, bp

        # carriers. index 0 = the pair from the first two dopants, 1..3 = other zone dopants, 4..7 bulk (stay)
        def n_home(i, tt):
            c = [(-0.75, -0.12, 0.45), (-0.5, -0.12, -0.5), (-1.3, -0.12, 0.3), (-0.9, -0.12, -0.8),
                 (-2.1, -0.12, 0.1), (-2.7, -0.12, -0.3), (-2.4, -0.12, 0.6), (-1.9, -0.12, -0.6)][i]
            return wander(100 + i, tt, c, (0.28, 0.04, 0.22), 1.3)

        def p_home(i, tt):
            c = [(1.5, -0.12, 0.35), (0.5, -0.12, 0.5), (1.3, -0.12, -0.3), (0.9, -0.12, 0.8),
                 (2.1, -0.12, -0.1), (2.7, -0.12, 0.3), (2.4, -0.12, -0.6), (1.9, -0.12, 0.6)][i]
            return wander(200 + i, tt, c, (0.28, 0.04, 0.22), 1.3)

        meet_pt = [Vector((0.0, -0.12, 0.3)), Vector((-0.1, -0.12, -0.45)), Vector((0.12, -0.12, 0.0)), Vector((0.0, -0.12, -0.75))]
        # spare electron from phosphorus
        if t >= T_E2:
            for i in range(8):
                a_in = ramp(t, T_E2, T_E2 + 0.4) if i == 0 else more
                if a_in <= 0:
                    continue
                pos = n_home(i, t)
                if i == 0:
                    pos = (pp + Vector((0.12, -0.1, 0.12))).lerp(pos, ramp(t, T_E2, T_E2 + 1.3))
                if i < 4:
                    tm = T_MEET[i]
                    if t >= tm:
                        continue
                    pos = pos.lerp(meet_pt[i], ramp(t, tm - 1.3, tm))
                efree(pos, a_in)
                if i == 0 and t < 122:
                    anchors["e2"] = pos
        # hole from boron: first as a missing bond electron that hops, then roaming on the p side
        b_slots_t0 = T_H2
        hpos, ov, hd = hole_chain(t, B_HOPS, b_slots_t0, [T_HOP1, T_HOP2])
        if t >= T_B_IN + 0.3:
            hidden.add((B_HOPS[0], 0))
        if hpos is not None:
            over.update(ov)
            hidden |= hd
        for i in range(8):
            if i == 0:
                if hpos is None:
                    continue
                a_in = ramp(t, T_H2, T_H2 + 0.4)
                pos = hpos
            else:
                a_in = more
                if a_in <= 0:
                    continue
                pos = p_home(i, t)
            if i < 4:
                tm = T_MEET[i]
                if t >= tm:
                    if i == 0:
                        # the bonds along the boron hole's path are whole again
                        for s in [(bi, 0) for bi in B_HOPS]:
                            over.pop(s, None)
                            hidden.discard(s)
                    continue
                pos = pos.lerp(meet_pt[i], ramp(t, tm - 1.3, tm))
            hole(pos, a_in)
            if i == 0 and t < 122:
                anchors["h2"] = pos
        for i in range(4):
            flash(meet_pt[i], T_MEET[i], 0.5, 0.35)

        # depletion zone and field
        set_alpha(ZONE_BOX, ramp(t, T_ZONE, T_ZONE + 0.8) * L3 * (1 - ramp(t, 135.9, 136.4)))
        for (sh, hd_) in ARROWS:
            ka = ramp(t, T_ARROW, T_ARROW + 0.7) * L3 * (1 - ramp(t, 135.9, 136.4))
            set_alpha(sh, ka)
            set_alpha(hd_, ka)
        if 122 < t < 136.6:
            anchors["nside"] = Vector((-2.35, 0, LZ + 0.42))
            anchors["pside"] = Vector((2.35, 0, LZ + 0.42))
            anchors["zone"] = Vector((0, 0, LZ + 0.42))
            anchors["latbot"] = Vector((0, 0, -LZ - 0.25))
        # s08: photon absorbed inside the zone, pair swept apart
        hit2 = bond_mid(HIT2)
        if T_HIT2 - 1.5 <= t < T_HIT2:
            o = PH3[(550, "b")]
            o.hide_render = False
            o.location = (hit2.x, hit2.y, hit2.z + (T_HIT2 - t) * 1.9)
        flash(hit2, T_HIT2)
        if t >= T_HIT2:
            times = [T_HIT2 + 0.35 + 0.34 * k for k in range(len(H2_HOPS) - 1)]
            hpos2, ov, hd = hole_chain(t, H2_HOPS, T_HIT2, times, hop=0.3)
            over.update(ov)
            hidden |= hd
            t_end = times[-1] + 0.3 if times else T_HIT2
            roam = wander(260, t, (2.3, -0.12, -0.45), (0.25, 0.04, 0.2), 1.3)      # stays in the p bulk, outside the zone
            hole(hpos2.lerp(roam, ramp(t, t_end, t_end + 1.2)))
            s2 = (HIT2, 0)
            ke = ramp(t, T_HIT2, T_HIT2 + 1.9)
            ep = SLOT_POS[s2].lerp(Vector((-1.75, -0.12, hit2.z + 0.25)), ke).lerp(wander(160, t, (-2.3, -0.12, 0.4), (0.25, 0.04, 0.2), 1.3), ramp(t, T_HIT2 + 1.9, T_HIT2 + 3.0))
            efree(ep)
            anchors["e9"], anchors["h9"] = ep, hpos2.lerp(roam, ramp(t, t_end, t_end + 1.2))
            vals["sweep"] = ke

        # bond electrons: base position unless moved or missing
        for key, o in SLOT_OBJ.items():
            if key in hidden:
                set_alpha(o, 0)
            else:
                o.location = over.get(key, SLOT_POS[key])
                set_alpha(o, L3)

    # ---------------- pixel-scale anchors
    if 135.9 < t < 150.4:
        for k in range(6):
            anchors["d%d" % k] = (Vector((-PITCH / 2 + 0.06, -PITCH / 2, Z_TOP_UM - k)), 2)
        anchors["well"] = (Vector((-WELL_W / 2, -PITCH / 2, Z_TOP_UM - WELL_TOP - 0.35)), 2)
        anchors["ntag"] = (Vector((WELL_W / 2 - 0.16, -PITCH / 2, Z_TOP_UM - WELL_TOP - 0.3)), 2)
        anchors["ptag"] = (Vector((PITCH / 2 - 0.25, -PITCH / 2, Z_TOP_UM - DEPTH + 0.35)), 2)
        anchors["pixtop"] = (Vector((0, -PITCH / 2, Z_TOP_UM)), 2)
        anchors["pixbot"] = (Vector((0, -PITCH / 2, Z_TOP_UM - DEPTH)), 2)

    bpy.context.view_layer.update()
    for o in HOLES:
        if not o.hide_render:
            face_cam(o)
    for (po, eo, ho, fo) in PIX_OBJ:
        if not ho.hide_render:
            face_cam(ho)
    bpy.context.view_layer.update()
    out = {}
    for name, v in anchors.items():
        lv = 3
        if isinstance(v, tuple):
            v, lv = v
        wpos = ROOTS[lv].matrix_world @ Vector(v)
        ndc = world_to_camera_view(scene, cam, wpos)
        out[name] = [round(ndc.x * W, 1), round((1 - ndc.y) * H, 1)]
    return dict(anchors=out, vals=vals, h=h, levels={k: round(v, 3) for k, v in la.items()})


def in_ranges(t):
    return any(a <= t <= b for a, b in RANGES)


def render(t, path):
    info = update(t)
    # the two zoom-throughs (pixel and lattice both on screen) are about 10x heavier per sample and move fast
    heavy = 92.2 < t < 94.7 or 135.8 < t < 138.1
    scene.eevee.taa_render_samples = 14 if heavy else 32
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return info


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    if argv[0] == "still":
        info = render(float(argv[1]), argv[2])
        print("INFO", json.dumps(info))
    elif argv[0] == "info":
        print("ATOMS", len(ATOMS), "BONDS", len(BONDS), "plane0", sum(1 for a in ATOMS.values() if a["plane"] == 0))
        print("C_BONDS", len(C_BONDS), "B_HOPS", B_HOPS, "H2_HOPS", H2_HOPS, "ions", len(ION))
    elif argv[0] == "range":
        t0, t1, outdir = float(argv[1]), float(argv[2]), argv[3]
        k, n = (int(argv[4]), int(argv[5])) if len(argv) > 5 else (0, 1)
        os.makedirs(outdir, exist_ok=True)
        meta = {}
        f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
        for f in range(f0, f1):
            if f % n != k:
                continue
            path = os.path.join(outdir, "f%06d.png" % f)
            mpath = os.path.join(outdir, "f%06d.json" % f)
            if os.path.exists(path) and os.path.exists(mpath):
                continue
            info = render(f / FPS, path)
            with open(mpath, "w") as fh:
                json.dump(info, fh)
