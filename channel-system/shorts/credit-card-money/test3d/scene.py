"""Credit card Short, 11-second look test: real 3D sets, jointed flat characters, a camera that moves through the room.

Run from channel-system/shorts:
  blender --background --factory-startup --python credit-card-money/test3d/scene.py -- stills 1.2,3.6,5.6,7.2,8.6,10.2
  blender --background --factory-startup --python credit-card-money/test3d/scene.py -- anim 0 11
Frames land in credit-card-money/build/test3d/{stills,frames}. Every frame is a pure function of its time.
"""
import bpy, math, os, sys, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.environ.get("SHORT_EP") or os.path.dirname(HERE)   # another episode can reuse these sets and helpers
LIB = os.path.join(os.path.dirname(EP), "library")
OUT = os.path.join(EP, "build", "test3d")
TEX = os.path.join(OUT, "tex")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["stills", "1.2"]
FPS = 30
DUR = 11.0
rnd = random.Random(11)
R = math.radians

# ------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'BLENDER_EEVEE'
S.render.fps = FPS
S.render.resolution_x, S.render.resolution_y = 1080, 1920
S.eevee.taa_render_samples = 32
for attr, val in (("use_raytracing", True), ("use_shadows", True)):
    try: setattr(S.eevee, attr, val)
    except Exception: pass
S.view_settings.view_transform = 'Standard'
try: S.view_settings.look = 'Medium High Contrast'
except Exception: pass
S.world = bpy.data.worlds.new("W"); S.world.use_nodes = True
bg = S.world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.02, 0.025, 0.05, 1); bg.inputs[1].default_value = 0.22
FONT = bpy.data.fonts.load(r"C:\Windows\Fonts\ariblk.ttf")
COL = S.collection

# ------------------------------------------------------------------ materials
def mat(n, col, rough=0.6, metal=0.0, emit=0.0, emit_col=None):
    m = bpy.data.materials.new(n); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*(emit_col or col), 1)
        p.inputs["Emission Strength"].default_value = emit
    return m

def checker_mat(n, a, b, scale, rough):
    m = mat(n, a, rough); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    ch = nt.nodes.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = scale
    ch.inputs["Color1"].default_value = (*a, 1); ch.inputs["Color2"].default_value = (*b, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"]); nt.links.new(ch.outputs["Color"], p.inputs["Base Color"])
    return m

_img = {}
def img_mat(path, emit=0.22):
    """A drawn part: the picture is the colour, cut out by its alpha, lit by the room but never muddy."""
    if path in _img: return _img[path]
    m = bpy.data.materials.new("I_" + os.path.basename(path)); m.use_nodes = True; nt = m.node_tree
    p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.9
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path)
    cut = nt.nodes.new("ShaderNodeMath"); cut.operation = 'GREATER_THAN'; cut.inputs[1].default_value = 0.5
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = emit
    nt.links.new(t.outputs["Alpha"], cut.inputs[0]); nt.links.new(cut.outputs[0], p.inputs["Alpha"])
    _img[path] = m; return m

def blob_mat():
    m = bpy.data.materials.new("M_blob"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0, 0, 0, 1); p.inputs["Roughness"].default_value = 1
    tc = nt.nodes.new("ShaderNodeTexCoord"); vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = 'SUBTRACT'
    vm.inputs[1].default_value = (0.5, 0.5, 0); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs[1].default_value = 0.12; mr.inputs[2].default_value = 0.5; mr.inputs[3].default_value = 0.55; mr.inputs[4].default_value = 0.0
    nt.links.new(tc.outputs["UV"], vm.inputs[0]); nt.links.new(vm.outputs[0], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Alpha"])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
BLOB = blob_mat()

# ------------------------------------------------------------------ geometry helpers
def empty(n, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(n, None); COL.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def box(n, size, loc, m, rot=(0, 0, 0), parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0) if parent else loc, rotation=rot); o = bpy.context.object   # a child keeps its place in loc, not baked into the mesh
    o.name = n; o.scale = size; bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", 'BEVEL'); b.width = bevel; b.segments = 3
    if parent: o.parent = parent; o.location = loc
    return o

def cyl(n, r, h, loc, m, rot=(0, 0, 0), parent=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot); o = bpy.context.object
    o.name = n; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    try: o.data.use_auto_smooth = True
    except Exception: pass
    em = o.modifiers.new("e", 'EDGE_SPLIT'); em.split_angle = R(40)
    if parent: o.parent = parent; o.location = loc
    return o

def torus(n, R1, r2, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R1, minor_radius=r2, major_segments=64, minor_segments=16, location=loc, rotation=rot)
    o = bpy.context.object; o.name = n; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent; o.location = loc
    return o

def sphere(n, r, loc, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16); o = bpy.context.object
    o.name = n; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent; o.location = loc
    return o

def quad(n, w, h, m, parent=None, loc=(0, 0, 0), origin="center", flat=False):
    """A flat drawn part standing in the XZ plane, facing -Y. origin 'top' hangs it from its top edge.
    flat=True lays it on the floor (XY plane)."""
    z0, z1 = (-h, 0) if origin == "top" else (-h / 2, h / 2)
    if flat: v = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    else: v = [(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z1), (-w / 2, 0, z1)]
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(m); o = bpy.data.objects.new(n, me); COL.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def light(n, kind, loc, energy, col, size=0.5, rot=None, spot=None):
    d = bpy.data.lights.new(n, kind); d.energy = energy; d.color = col
    if kind == 'AREA': d.size = size
    else: d.shadow_soft_size = size
    if spot: d.spot_size = R(spot); d.spot_blend = 0.6
    o = bpy.data.objects.new(n, d); COL.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    if not any(k in n for k in ("key", "vault_spot", "fill", "spend_l_1", "spend_l_2")):   # only the main lights cast shadows
        d.use_shadow = False
    return o

def aim(o, target):
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def text3d(n, body, size, m, loc, rot=(math.pi / 2, 0, 0), extrude=0.0):
    cu = bpy.data.curves.new(n, 'FONT'); cu.body = body; cu.size = size; cu.font = FONT
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    o = bpy.data.objects.new(n, cu); COL.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m); return o

# ------------------------------------------------------------------ drawn textures (Pillow, in Blender's Python or the system one)
INK = (14, 18, 40, 255)
def ensure_textures():
    os.makedirs(TEX, exist_ok=True)
    need = ["torso_hoodie.png", "torso_suit.png", "torso_apron.png", "hand.png", "shoe_white.png", "shoe_black.png", "shoe_brown.png",
            "limb_blue.png", "limb_grey.png", "limb_suit.png", "limb_teal.png", "limb_cream.png",
            "owner_happy.png", "owner_grin.png", "owner_neutral.png", "owner_blink.png", "jacket.png", "card.png"]
    if all(os.path.exists(os.path.join(TEX, f)) for f in need): return
    import subprocess
    subprocess.check_call(["python", "-I", os.path.join(HERE, "draw_parts.py"), TEX])
ensure_textures()
def T(name): return os.path.join(TEX, name)
def HEAD(who, face): return os.path.join(LIB, "characters", who, "faces", face + ".png")

# ------------------------------------------------------------------ characters
UP, FORE, HAND = 0.24, 0.23, 0.13
THIGH, SHIN = 0.18, 0.18
HIP, SHZ = 0.40, 0.83
class Char:
    def __init__(self, name, faces, torso, limb, leg, shoe, head_size=0.66, torso_w=0.5):
        self.name = name; self.faces = {}
        self.root = empty(name + "_root")
        self.body = empty(name + "_body", parent=self.root)
        blob = quad(name + "_blob", 0.75, 0.38, BLOB, parent=self.root, loc=(0, 0, 0.012), flat=True)
        self.torso = quad(name + "_torso", torso_w, 0.5, img_mat(torso), parent=self.body, loc=(0, 0, HIP + 0.23))
        self.neck = empty(name + "_neck", (0, -0.014, SHZ + 0.02), self.body)
        for f, path in faces.items():
            q = quad(f"{name}_face_{f}", head_size, head_size, img_mat(path, emit=0.3), parent=self.neck, loc=(0, 0, head_size * 0.44))
            self.faces[f] = q
        self.j = {}
        for side, sx in (("l", -1), ("r", 1)):
            sh = empty(f"{name}_sh_{side}", (sx * 0.2, -0.007, SHZ), self.body)
            quad(f"{name}_up_{side}", 0.115, UP + 0.05, img_mat(limb), parent=sh, origin="top", loc=(0, 0, 0.03))
            el = empty(f"{name}_el_{side}", (0, -0.001, -UP), sh)
            quad(f"{name}_fore_{side}", 0.105, FORE + 0.05, img_mat(limb), parent=el, origin="top", loc=(0, 0, 0.03))
            hand = quad(f"{name}_hand_{side}", HAND, HAND, img_mat(T("hand.png"), emit=0.3), parent=el, loc=(0, -0.002, -FORE - 0.02))
            hp = empty(f"{name}_hip_{side}", (sx * 0.105, 0.006, HIP + 0.02), self.root)
            quad(f"{name}_thigh_{side}", 0.135, THIGH + 0.05, img_mat(leg), parent=hp, origin="top", loc=(0, 0, 0.03))
            kn = empty(f"{name}_kn_{side}", (0, 0.001, -THIGH), hp)
            quad(f"{name}_shin_{side}", 0.125, SHIN + 0.04, img_mat(leg), parent=kn, origin="top", loc=(0, 0, 0.03))
            quad(f"{name}_shoe_{side}", 0.2, 0.1, img_mat(shoe), parent=kn, loc=(sx * 0.03, -0.002, -SHIN - 0.005))
            self.j[side] = dict(sh=sh, el=el, hand=hand, hip=hp, kn=kn)
        self.pose_track = []; self.pos_track = []; self.face_track = []; self.walks = []; self.phase = rnd.random() * 6

    def hand_world(self, side, pose, pos, yaw):
        sx = -1 if side == "l" else 1
        a1 = R(pose["s" + side]); a2 = a1 + R(pose["e" + side])
        lx = sx * 0.2 + UP * math.sin(a1) + (FORE + 0.02) * math.sin(a2)
        lz = SHZ - UP * math.cos(a1) - (FORE + 0.02) * math.cos(a2) + pose.get("bob", 0)
        return Vector((pos[0] + lx * math.cos(yaw), pos[1] + lx * math.sin(yaw), pos[2] + lz))

REST = dict(sl=-8, el=-6, sr=8, er=6, tilt=0, lean=0, bob=0, hl=0, hr=0, kl=0, kr=0, squash=1.0)
def P(**kw): d = dict(REST); d.update(kw); return d

def sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def back(u, k=1.4):
    u = min(1.0, max(0.0, u)); u -= 1; return 1 + u * u * ((k + 1) * u + k)
def track(tr, t, ease=sm):
    """tr: [(time, value)], value a number, tuple or dict. Smooth between keys; two keys one frame apart make a cut."""
    if t <= tr[0][0]: return tr[0][1]
    for (t0, a), (t1, b) in zip(tr, tr[1:]):
        if t0 <= t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            if isinstance(a, dict): return {k: a[k] + (b[k] - a[k]) * u for k in a}
            if isinstance(a, (tuple, list)): return tuple(x + (y - x) * u for x, y in zip(a, b))
            return a + (b - a) * u
    return tr[-1][1]
def step(tr, t):
    v = tr[0][1]
    for t0, a in tr:
        if t >= t0: v = a
    return v

# ------------------------------------------------------------------ SET 1: the bank
M_FLOOR = checker_mat("M_bank_floor", (0.012, 0.04, 0.05), (0.03, 0.075, 0.085), 1.6, 0.2)
M_WALL = mat("M_bank_wall", (0.03, 0.05, 0.13), 0.7)
M_WOOD = mat("M_wood", (0.2, 0.075, 0.035), 0.35)
M_WOOD2 = mat("M_wood_top", (0.33, 0.14, 0.06), 0.25)
M_STEEL = mat("M_steel", (0.62, 0.66, 0.7), 0.28, 1.0)
M_DSTEEL = mat("M_dark_steel", (0.2, 0.22, 0.26), 0.35, 1.0)
M_BRASS = mat("M_brass", (0.95, 0.62, 0.18), 0.25, 1.0)
M_GOLD = mat("M_gold", (1.0, 0.72, 0.12), 0.3, 1.0, emit=0.25)
M_CREAM = mat("M_cream", (0.75, 0.7, 0.6), 0.5)
M_GLOW = mat("M_glow", (1, 0.75, 0.4), 0.5, emit=5, emit_col=(1, 0.55, 0.22))
M_GREEN = mat("M_lamp_green", (0.05, 0.5, 0.25), 0.3, emit=2.2, emit_col=(0.1, 0.9, 0.4))
M_ROPE = mat("M_rope", (0.55, 0.03, 0.05), 0.7)
M_PAPER = mat("M_paper", (0.92, 0.9, 0.84), 0.8)
M_LEAF = mat("M_leaf", (0.05, 0.3, 0.12), 0.5)
M_POT = mat("M_pot", (0.7, 0.3, 0.15), 0.6)

def build_bank():
    box("bank_floor", (14, 14, 0.1), (0, 1, -0.05), M_FLOOR)
    box("bank_back", (14, 0.3, 7), (0, 4.35, 3.5), M_WALL)
    box("bank_left", (0.3, 14, 7), (-4.2, 1, 3.5), M_WALL)
    box("bank_right", (0.3, 14, 7), (4.2, 1, 3.5), M_WALL)
    box("bank_ceil", (14, 14, 0.2), (0, 1, 6.2), M_WALL)
    for x in (-3.6, -2.4, 2.4, 3.6):                       # wood pilasters on the back wall
        box(f"bank_pil_{x}", (0.5, 0.12, 5.2), (x, 4.16, 2.6), M_WOOD)
    box("bank_wainscot", (8.2, 0.1, 1.0), (0, 4.17, 0.5), M_WOOD)
    box("bank_trim", (8.2, 0.12, 0.07), (0, 4.14, 1.03), M_BRASS)
    box("bank_trim2", (8.2, 0.12, 0.07), (0, 4.14, 4.3), M_BRASS)
    for x in (-3.0, 3.0):                                  # marble columns
        cyl(f"bank_col_{x}", 0.3, 6.2, (x, 3.3, 3.1), M_CREAM)
        cyl(f"bank_colbase_{x}", 0.4, 0.3, (x, 3.3, 0.15), M_CREAM)
    # the vault door
    vz = 2.0
    cyl("vault_frame", 1.72, 0.3, (0, 4.18, vz), M_DSTEEL, rot=(R(90), 0, 0), verts=64)
    cyl("vault_door", 1.5, 0.34, (0, 4.05, vz), M_STEEL, rot=(R(90), 0, 0), verts=64)
    torus("vault_ring", 1.5, 0.07, (0, 3.88, vz), M_DSTEEL, rot=(R(90), 0, 0))
    torus("vault_ring2", 1.0, 0.04, (0, 3.87, vz), M_DSTEEL, rot=(R(90), 0, 0))
    for i in range(14):
        a = i / 14 * math.tau
        cyl(f"vault_bolt_{i}", 0.075, 0.1, (1.25 * math.cos(a), 3.86, vz + 1.25 * math.sin(a)), M_BRASS, rot=(R(90), 0, 0), verts=16)
    wheel = empty("vault_wheel", (0, 3.7, vz))
    torus("vault_wheel_rim", 0.5, 0.05, (0, 0, 0), M_BRASS, rot=(R(90), 0, 0), parent=wheel)
    for i in range(3):
        cyl(f"vault_spoke_{i}", 0.035, 1.0, (0, 0, 0), M_BRASS, rot=(0, R(60 * i), 0), parent=wheel, verts=12)
    cyl("vault_hub", 0.13, 0.3, (0, 0.08, 0), M_BRASS, rot=(R(90), 0, 0), parent=wheel)
    for z in (vz - 0.8, vz + 0.8):
        box(f"vault_hinge_{z}", (0.35, 0.3, 0.45), (1.72, 3.98, z), M_DSTEEL, bevel=0.04)
    # the desk
    box("desk_body", (2.4, 0.9, 0.62), (0, 1.5, 0.31), M_WOOD, bevel=0.02)
    box("desk_top", (2.6, 1.05, 0.06), (0, 1.5, 0.65), M_WOOD2, bevel=0.015)
    box("desk_inlay", (1.9, 0.02, 0.4), (0, 1.045, 0.32), M_WOOD2)
    box("desk_kick", (2.42, 0.92, 0.06), (0, 1.5, 0.03), M_BRASS)
    cyl("lamp_base", 0.1, 0.03, (-0.95, 1.8, 0.695), M_BRASS)
    cyl("lamp_stem", 0.015, 0.3, (-0.95, 1.8, 0.84), M_BRASS, verts=12)
    cyl("lamp_shade", 0.085, 0.36, (-0.95, 1.77, 1.0), M_GREEN, rot=(0, R(90), 0))
    light("lamp_light", 'POINT', (-0.95, 1.65, 0.88), 10, (1, 0.8, 0.5), 0.1)
    for i in range(7): cyl(f"coinstack_{i}", 0.05, 0.012, (1.0 + 0.004 * (i % 2), 1.82, 0.686 + 0.0125 * i), M_GOLD, verts=24)
    for i in range(4): cyl(f"coinstack_b_{i}", 0.05, 0.012, (1.13, 1.76, 0.686 + 0.0125 * i), M_GOLD, verts=24)
    box("papers", (0.3, 0.22, 0.03), (0.35, 1.85, 0.695), M_PAPER, rot=(0, 0, R(12)))
    box("nameplate", (0.34, 0.05, 0.08), (0, 1.1, 0.72), M_BRASS, bevel=0.01)
    # rope line in the foreground, a plant, hanging lamps: things for the camera to pass
    for x in (0.9, 2.3):
        cyl(f"post_{x}", 0.03, 0.95, (x, -2.3, 0.475), M_BRASS, verts=16); sphere(f"post_ball_{x}", 0.06, (x, -2.3, 0.98), M_BRASS)
        cyl(f"post_foot_{x}", 0.14, 0.03, (x, -2.3, 0.015), M_BRASS)
    cyl("rope", 0.025, 1.4, (1.6, -2.3, 0.84), M_ROPE, rot=(0, R(90), 0), verts=12)
    cyl("plant_pot", 0.24, 0.5, (-3.0, 0.6, 0.25), M_POT)
    for i in range(9):
        a = i / 9 * math.tau
        box(f"leaf_{i}", (0.16, 0.02, 0.9), (-3.0 + 0.2 * math.cos(a), 0.6 + 0.2 * math.sin(a), 0.95), M_LEAF,
            rot=(R(22) * math.sin(a), R(-22) * math.cos(a), a), bevel=0.01)
    for i, (x, y) in enumerate([(-2.0, 0.2), (2.0, 0.2), (-2.0, 2.8), (2.0, 2.8), (0, -1.6)]):
        sphere(f"pend_{i}", 0.17, (x, y, 4.3), M_GLOW); cyl(f"pend_rod_{i}", 0.012, 1.8, (x, y, 5.3), M_BRASS, verts=8)
        light(f"pend_l_{i}", 'POINT', (x, y, 4.0), 55, (1, 0.72, 0.42), 0.3)
    k = light("bank_key", 'AREA', (-3.2, -3.4, 4.2), 330, (1, 0.86, 0.7), 2.5); aim(k, (0, 1.4, 1.0))
    f = light("bank_fill", 'AREA', (3.4, -2.6, 2.0), 70, (0.5, 0.7, 1.0), 3.0); aim(f, (0, 1.4, 1.0))
    v = light("bank_vault_spot", 'SPOT', (0, 0.6, 5.6), 800, (0.7, 0.85, 1.0), 0.4, spot=46); aim(v, (0, 4.0, 2.0))
    r = light("bank_rim", 'AREA', (0, 3.6, 3.4), 130, (0.55, 0.8, 1.0), 1.5); aim(r, (0, 1.0, 1.0))
    return wheel
WHEEL = build_bank()

# ------------------------------------------------------------------ SET 2: the shop (40 m away on X)
X0 = 40.0
M_SFLOOR = checker_mat("M_shop_floor", (0.26, 0.13, 0.065), (0.31, 0.165, 0.085), 1.4, 0.45)
M_SWALL = mat("M_shop_wall", (0.5, 0.2, 0.13), 0.8)
M_SWALL2 = mat("M_shop_wall2", (0.16, 0.3, 0.3), 0.8)
M_SHELF = mat("M_shelf", (0.5, 0.3, 0.16), 0.5)
M_COUNTER = mat("M_counter", (0.06, 0.36, 0.36), 0.4)
M_DARK = mat("M_dark", (0.05, 0.05, 0.07), 0.4)
M_SCREEN = mat("M_screen", (0.02, 0.08, 0.07), 0.3, emit=0.5, emit_col=(0.1, 0.5, 0.35))
M_WINDOW = mat("M_window", (0.1, 0.2, 0.5), 0.2, emit=2.4, emit_col=(0.25, 0.45, 1.0))
M_NEON = mat("M_neon", (1, 0.3, 0.5), 0.3, emit=9, emit_col=(1.0, 0.25, 0.5))
M_LED = mat("M_led", (0.1, 1, 0.3), 0.3, emit=0.0, emit_col=(0.2, 1.0, 0.4))
CLOTH = [mat(f"M_cloth_{i}", c, 0.85) for i, c in enumerate(
    [(0.85, 0.25, 0.15), (0.15, 0.3, 0.7), (0.95, 0.75, 0.2), (0.2, 0.55, 0.35), (0.6, 0.25, 0.6), (0.9, 0.9, 0.85), (0.12, 0.12, 0.16)])]

def rack(n, x, y, w, count, seed):
    rr = random.Random(seed)
    for sx in (-w / 2, w / 2):
        cyl(f"{n}_post_{sx}", 0.02, 1.6, (x + sx, y, 0.8), M_DSTEEL, verts=12)
        box(f"{n}_foot_{sx}", (0.06, 0.5, 0.04), (x + sx, y, 0.02), M_DSTEEL)
    cyl(f"{n}_bar", 0.018, w, (x, y, 1.58), M_DSTEEL, rot=(0, R(90), 0), verts=12)
    for i in range(count):
        gx = x - w / 2 + 0.12 + (w - 0.24) * i / max(1, count - 1)
        m = CLOTH[rr.randrange(len(CLOTH))]
        box(f"{n}_coat_{i}", (0.36, 0.07, 0.6 + rr.random() * 0.12), (gx, y + 0.02 * (i % 2), 1.2), m, rot=(0, 0, R(rr.uniform(-14, 14))), bevel=0.03)
        box(f"{n}_hook_{i}", (0.01, 0.01, 0.1), (gx, y, 1.54), M_DSTEEL)

def build_shop():
    box("shop_floor", (10, 12, 0.1), (X0, 0.5, -0.05), M_SFLOOR)
    box("shop_back", (10, 0.3, 5), (X0, 3.65, 2.5), M_SWALL)
    box("shop_back_low", (10, 0.1, 1.1), (X0, 3.47, 0.55), M_SWALL2)
    box("shop_left", (0.3, 12, 5), (X0 - 3.3, 0.5, 2.5), M_SWALL2)
    box("shop_right", (0.3, 12, 5), (X0 + 3.3, 0.5, 2.5), M_SWALL)
    box("shop_ceil", (10, 12, 0.2), (X0, 0.5, 4.6), M_SWALL2)
    box("shop_window", (0.05, 2.6, 2.2), (X0 - 3.12, 0.6, 1.9), M_WINDOW)          # evening street through the window
    for y in (-0.7, 0.6, 1.9): box(f"shop_mullion_{y}", (0.08, 0.07, 2.3), (X0 - 3.08, y, 1.9), M_DARK)
    box("shop_sill", (0.2, 2.8, 0.08), (X0 - 3.05, 0.6, 0.78), M_SHELF)
    light("shop_window_light", 'AREA', (X0 - 2.9, 0.6, 1.9), 150, (0.4, 0.6, 1.0), 2.0, rot=(0, R(-90), 0))
    rr = random.Random(5)
    for row, z in enumerate((1.5, 2.15, 2.8)):                                       # shelves of folded clothes
        box(f"shelf_{row}", (4.4, 0.42, 0.05), (X0 + 0.6, 3.3, z), M_SHELF)
        x = X0 - 1.45
        while x < X0 + 2.6:
            n = rr.randint(2, 4)
            for k in range(n):
                box(f"fold_{row}_{x:.2f}_{k}", (0.34, 0.3, 0.07), (x, 3.3, z + 0.06 + 0.075 * k), CLOTH[rr.randrange(len(CLOTH))], bevel=0.02)
            x += 0.44
    text3d("neon_open", "OPEN", 0.34, M_NEON, (X0 - 1.9, 3.44, 2.55), extrude=0.02)
    light("neon_light", 'POINT', (X0 - 1.9, 3.1, 2.55), 35, (1.0, 0.3, 0.5), 0.4)
    # counter, register, card reader
    box("counter_body", (1.9, 0.75, 0.8), (X0 + 1.0, 1.25, 0.4), M_COUNTER, bevel=0.02)
    box("counter_top", (2.06, 0.9, 0.06), (X0 + 1.0, 1.25, 0.83), M_SHELF, bevel=0.015)
    box("counter_strip", (1.9, 0.02, 0.08), (X0 + 1.0, 0.87, 0.62), M_BRASS)
    box("register_body", (0.42, 0.36, 0.2), (X0 + 1.6, 1.35, 0.96), M_DARK, bevel=0.02)
    box("register_screen", (0.36, 0.03, 0.24), (X0 + 1.6, 1.2, 1.18), M_DARK, rot=(R(-18), 0, 0), bevel=0.01)
    box("register_glass", (0.31, 0.01, 0.19), (X0 + 1.6, 1.182, 1.185), M_SCREEN, rot=(R(-18), 0, 0))
    text3d("register_amt", "$100", 0.085, mat("M_amt", (1, 1, 1), 0.4, emit=4), (X0 + 1.6, 1.172, 1.185), rot=(R(90 - 18), 0, 0))
    cyl("reader_stand", 0.02, 0.14, (X0 + 0.28, 1.0, 0.93), M_DARK, verts=12)
    box("reader", (0.15, 0.03, 0.22), (X0 + 0.28, 0.99, 1.09), M_DARK, rot=(R(-20), 0, 0), bevel=0.012)
    led = box("reader_led", (0.1, 0.006, 0.05), (X0 + 0.28, 0.972, 1.14), M_LED, rot=(R(-20), 0, 0))
    ring = torus("beep_ring", 0.1, 0.006, (X0 + 0.28, 0.9, 1.1), mat("M_ring", (0.3, 1, 0.5), 0.3, emit=3, emit_col=(0.3, 1.0, 0.5)), rot=(R(90), 0, 0))
    quad("jacket", 0.34, 0.39, img_mat(T("jacket.png")), loc=(X0 + 0.62, 1.1, 1.07))
    cyl("jacket_stand", 0.012, 0.2, (X0 + 0.62, 1.11, 0.92), M_BRASS, verts=10)
    cyl("jacket_base", 0.09, 0.02, (X0 + 0.62, 1.11, 0.87), M_BRASS, verts=24)
    rack("rack_fg", X0 - 3.0, -1.5, 1.2, 5, 1)
    rack("rack_bg", X0 - 2.1, 2.6, 1.6, 7, 2)
    rack("rack_r", X0 + 2.4, -0.6, 1.2, 5, 3)
    for i, (x, y) in enumerate([(-1.6, 0.3), (0.2, 0.9), (1.6, 1.3), (0.0, -1.6)]):
        cyl(f"spend_{i}", 0.2, 0.22, (X0 + x, y, 3.3), M_BRASS); sphere(f"spend_b_{i}", 0.09, (X0 + x, y, 3.2), M_GLOW)
        cyl(f"spend_rod_{i}", 0.01, 1.2, (X0 + x, y, 4.0), M_DARK, verts=8)
        light(f"spend_l_{i}", 'SPOT', (X0 + x, y, 3.15), 230, (1, 0.78, 0.5), 0.25, rot=(0, 0, 0), spot=100)
    k = light("shop_key", 'AREA', (X0 - 1.5, -3.5, 3.4), 210, (1, 0.9, 0.75), 3.0); aim(k, (X0 + 0.3, 1.0, 1.0))
    r = light("shop_rim", 'AREA', (X0 + 2.0, 3.0, 3.0), 110, (1.0, 0.6, 0.4), 1.5); aim(r, (X0, 1.0, 1.0))
    return led, ring
LED, RING = build_shop()

# ------------------------------------------------------------------ cast
def faces_of(who, names): return {n: HEAD(who, n) for n in names if os.path.exists(HEAD(who, n))}
YOU = Char("you", {n: T(f"hero_{n}.png") for n in ("neutral", "happy", "grin", "laugh", "confused", "shock", "blink", "side_eye", "worried")},
           T("torso_vest.png"), T("limb_ink.png"), T("limb_ink_leg.png"), T("shoe_white.png"), head_size=0.78, torso_w=0.42)
BANKER = Char("banker", faces_of("friend", ["neutral", "happy", "grin", "sly", "laugh", "blink", "side_eye"]),
              T("torso_suit.png"), T("limb_suit.png"), T("limb_suit.png"), T("shoe_black.png"), head_size=0.7)
OWNER = Char("owner", {n: T(f"owner_{n}.png") for n in ("neutral", "happy", "grin", "blink")},
             T("torso_apron.png"), T("limb_teal.png"), T("limb_cream.png"), T("shoe_brown.png"))

CARD = quad("card", 0.16, 0.1, img_mat(T("card.png"), emit=0.5))
COINS = [cyl(f"coin_{i}", 0.045, 0.012, (0, -50, 0), M_GOLD, verts=24) for i in range(7)]

# ------------------------------------------------------------------ the 11 seconds
# shot times
C1, C2, C3, END = 2.7, 4.7, 7.5, DUR
f = 1 / FPS
YOU_BANK = (-1.2, 0.8, 0)
BANKER_POS = (0.75, 2.2, 0)
YOU.pos_track = [(0, YOU_BANK), (C3 - f, YOU_BANK), (C3, (X0 - 2.6, 0.95, 0)), (9.35, (X0 - 0.42, 1.0, 0)), (END, (X0 - 0.42, 1.0, 0))]
YOU.walks = [(C3, 9.35)]
BANKER.pos_track = [(0, BANKER_POS), (END, BANKER_POS)]
OWNER.pos_track = [(0, (X0 + 1.2, 1.95, 0)), (END, (X0 + 1.2, 1.95, 0))]

YOU.pose_track = [
    (0.0, P()),
    (1.5, P(tilt=4)),
    (2.1, P(sr=42, er=28, tilt=-4, lean=3)),                 # reaches for the card on the desk
    (2.55, P(sr=30, er=95, tilt=3)),                          # lifts it
    (C1, P(sl=-30, el=-110, sr=62, er=72, tilt=2)),          # shot 2: card held up in one hand, other palm out
    (3.4, P(sl=-30, el=-110, sr=62, er=72, tilt=-3, bob=0.01)),
    (4.1, P(sl=-35, el=-112, sr=64, er=74, tilt=5, bob=0.03)),
    (C2 - f, P(sl=-35, el=-112, sr=64, er=74, tilt=5, bob=0.02)),
    (C2, P(sl=-12, el=-20, sr=12, er=20)),                   # shot 3
    (5.9, P(sl=-12, el=-20, sr=12, er=20, tilt=-3)),
    (6.25, P(sl=-70, el=-75, sr=70, er=75, tilt=9, bob=0.03)),   # shrug: so who's paying?
    (C3 - f, P(sl=-66, el=-78, sr=66, er=78, tilt=8, bob=0.02)),
    (C3, P(sl=-10, el=-25, sr=18, er=80)),                   # shop: walks in holding the card
    (9.3, P(sl=-10, el=-25, sr=18, er=80)),
    (9.75, P(sl=-8, el=-10, sr=106, er=14, lean=5, tilt=-3)), # taps the reader
    (10.15, P(sl=-8, el=-10, sr=102, er=18, lean=4, tilt=2)),
    (END, P(sl=-8, el=-10, sr=100, er=20, lean=3, tilt=5, bob=0.02)),
]
YOU.face_track = [(0, "neutral"), (1.1, "happy"), (2.2, "grin"), (C1, "happy"), (3.3, "laugh"), (C2, "happy"),
                  (5.5, "side_eye"), (6.2, "confused"), (C3, "happy"), (9.8, "grin"), (10.4, "laugh")]

BANKER.pose_track = [
    (0.0, P(sl=-40, el=-50, sr=14, er=18)),                   # hand on the card
    (0.55, P(sl=-46, el=-52, sr=14, er=18, lean=-2)),
    (0.95, P(sl=-72, el=-8, sr=14, er=18, lean=-7, tilt=-4)), # the push
    (1.6, P(sl=-60, el=-20, sr=14, er=18, lean=-3)),
    (2.4, P(sl=-20, el=-60, sr=20, er=60)),
    (C1, P(sl=-78, el=-10, sr=14, er=18, lean=-6)),          # shot 2: tossing coins
    (C2 - f, P(sl=-70, el=-20, sr=14, er=18, lean=-5)),
    (C2, P(sl=-24, el=-96, sr=24, er=96)),                   # shot 3: hands folded, sly
    (END, P(sl=-24, el=-96, sr=24, er=96, tilt=4)),
]
BANKER.face_track = [(0, "happy"), (0.9, "grin"), (C1, "grin"), (C2, "sly")]

OWNER.pose_track = [
    (0, P(sl=-18, el=-70, sr=18, er=70)),
    (9.2, P(sl=-18, el=-70, sr=18, er=70)),
    (9.9, P(sl=-40, el=-95, sr=40, er=95, tilt=5, bob=0.02)),
    (END, P(sl=-40, el=-95, sr=40, er=95, tilt=-3, bob=0.02)),
]
OWNER.face_track = [(0, "neutral"), (8.4, "happy"), (9.85, "grin")]
BLINKS = {"you": [0.7, 3.0, 5.2, 8.3], "banker": [1.9, 5.6], "owner": [8.0, 9.3]}

# camera: (time, (x, y, z), (target x, y, z), lens)
CARD_A, CARD_B = Vector((0.33, 1.72, 0.686)), Vector((-0.78, 1.14, 0.686))
CAM = [
    (0.0, (1.3, -3.6, 1.55), (-0.1, 1.8, 1.05), 26),
    (0.9, (0.7, -3.1, 1.4), (-0.1, 1.7, 0.95), 26),
    (2.2, (-0.15, -1.5, 1.15), (-0.8, 1.1, 0.8), 34),
    (C1 - f, (-0.2, -1.35, 1.13), (-0.85, 1.05, 0.82), 34),
    (C1, (-0.5, -1.7, 1.12), (-0.95, 0.8, 1.0), 50),          # close on you and the coins
    (C2 - f, (-0.7, -1.25, 1.1), (-0.98, 0.8, 1.02), 50),
    (C2, (-2.0, -0.9, 0.32), (-0.35, 2.6, 1.5), 22),            # low, looking up at the banker and the vault
    (6.3, (-1.9, -1.4, 0.36), (-0.25, 3.0, 1.65), 22),
    (C3 - f, (-0.55, -0.7, 1.35), (0.0, 4.0, 1.9), 30),          # push toward the shut vault door
    (C3, (X0 - 2.5, -2.9, 1.1), (X0 - 2.2, 0.9, 0.92), 32),    # shop: tracks with you past the rack
    (9.3, (X0 - 0.6, -2.6, 1.1), (X0 + 0.0, 1.0, 0.95), 32),
    (9.85, (X0 + 0.15, -1.9, 1.15), (X0 + 0.35, 1.0, 1.02), 28), # push in on the tap
    (END, (X0 + 0.2, -1.7, 1.15), (X0 + 0.36, 1.0, 1.03), 28),
]
cam_d = bpy.data.cameras.new("CAM"); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36; cam_d.clip_start = 0.05; cam_d.clip_end = 200
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.0
CAMO = bpy.data.objects.new("CAM", cam_d); COL.objects.link(CAMO); S.camera = CAMO
FOCUS = [(0, 5.4), (2.2, 2.9), (C1 - f, 2.9), (C1, 2.55), (C2 - f, 2.1), (C2, 2.2), (6.3, 3.4), (C3 - f, 5.0), (C3, 3.9), (9.3, 3.7), (9.85, 2.95), (END, 2.75)]
FSTOP = [(0, 2.8), (C1 - f, 2.0), (C1, 1.6), (C2 - f, 1.6), (C2, 3.2), (C3 - f, 2.8), (C3, 2.4), (END, 2.0)]

def card_pos(t):
    """On the desk, pushed across, picked up, then in your hand."""
    if t < 0.75: return CARD_A, 0
    if t < 1.75:
        u = 1 - (1 - (t - 0.75) / 1.0) ** 3
        return CARD_A.lerp(CARD_B, u), 0
    return CARD_B, 0

def apply(t):
    fr = int(round(t * FPS)) + 1
    S.frame_set(fr)
    loc, tgt, lens = track([(a, b) for a, b, c, d in CAM], t), track([(a, c) for a, b, c, d in CAM], t), track([(a, d) for a, b, c, d in CAM], t)
    # a breath of handheld drift so the camera is never dead still
    loc = (loc[0] + 0.012 * math.sin(t * 1.3), loc[1], loc[2] + 0.008 * math.sin(t * 1.9 + 1))
    CAMO.location = loc; aim(CAMO, tgt); cam_d.lens = lens
    cam_d.dof.focus_distance = track(FOCUS, t); cam_d.dof.aperture_fstop = track(FSTOP, t)
    state = {}
    for ch in (YOU, BANKER, OWNER):
        pos = track(ch.pos_track, t); pose = dict(track(ch.pose_track, t))
        walking = any(a <= t < b for a, b in ch.walks)
        ph = t * math.tau
        pose["bob"] += 0.008 * math.sin(ph * 0.55 + ch.phase); pose["tilt"] += 1.6 * math.sin(ph * 0.4 + ch.phase)
        if walking:
            w = ph * 2.1
            pose["hl"] = 7 * math.sin(w); pose["hr"] = -7 * math.sin(w); pose["liftl"] = max(0, math.sin(w)); pose["liftr"] = max(0, -math.sin(w))
            pose["kl"] = 0; pose["kr"] = 0
            pose["bob"] += 0.03 * abs(math.sin(w)); pose["lean"] += 4; pose["sl"] += 14 * math.sin(w)
        yaw = math.atan2(loc[0] - pos[0], -(loc[1] - pos[1])) * 0.85       # turn most of the way to the camera
        ch.root.location = pos; ch.root.rotation_euler = (0, 0, yaw)
        ch.body.location = (0, 0, pose["bob"]); ch.body.rotation_euler = (0, R(-pose["lean"]), 0)
        ch.neck.rotation_euler = (0, R(-pose["tilt"]), 0)
        for side in ("l", "r"):
            j = ch.j[side]
            j["sh"].rotation_euler = (0, -R(pose["s" + side]), 0); j["el"].rotation_euler = (0, -R(pose["e" + side]), 0)
            j["hip"].rotation_euler = (0, -R(pose["h" + side]), 0); j["kn"].rotation_euler = (0, -R(pose["k" + side]), 0)
            j["hip"].scale = (1, 1, 1 - 0.32 * pose.get("lift" + side, 0))
        face = step(ch.face_track, t)
        if "blink" in ch.faces and any(b <= t < b + 0.1 for b in BLINKS[ch.name]): face = "blink"
        if face not in ch.faces: face = "neutral" if "neutral" in ch.faces else next(iter(ch.faces))
        for n, q in ch.faces.items(): q.hide_render = q.hide_viewport = (n != face)
        state[ch.name] = (pose, pos, yaw)
    # the card
    pose, pos, yaw = state["you"]
    if t < 2.15:
        p, _ = card_pos(t); CARD.location = p; CARD.rotation_euler = (R(-90), 0, R(25))
    else:
        side = "r" if t >= C3 or t < C1 else "l"
        h = YOU.hand_world(side, pose, pos, yaw)
        CARD.location = (h.x + (0.03 if side == "r" else -0.03), h.y - 0.03, h.z + 0.06); CARD.rotation_euler = (0, R(-12 if side == "r" else 12), yaw)
    CARD.hide_render = (C2 <= t < C3)
    # coins tossed into the open hand in shot 2
    hand = YOU.hand_world("r", pose, pos, yaw)
    bp, bpos, byaw = state["banker"]
    for i, c in enumerate(COINS):
        t0 = C1 + 0.12 + i * 0.2; u = (t - t0) / 0.5
        if t < C1 or t >= C2 or u < 0: c.location = (0, -50, 0); continue
        rest = Vector((hand.x + 0.012 * ((i % 3) - 1), hand.y - 0.02, hand.z + 0.05 + 0.013 * i))
        if u >= 1: c.location = rest; c.rotation_euler = (0, 0, 0); continue
        src = Vector((hand.x + 1.25, hand.y + 0.5, hand.z + 0.15))
        p = src.lerp(rest, u); p.z += 0.55 * 4 * u * (1 - u)
        c.location = p; c.rotation_euler = (u * 9 + i, u * 6, 0)
    # vault wheel gives a little locked rattle on "so who's paying?"
    WHEEL.rotation_euler = (0, R(14) * math.sin(max(0, t - 6.4) * 9) * math.exp(-max(0, t - 6.4) * 2.2) if t > 6.4 else 0, 0)
    # the tap: the reader lights and a ring pops
    tap = 9.78; u = (t - tap) / 0.45
    M_LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0 if t >= tap else 0.0
    if 0 <= u <= 1: RING.scale = (0.5 + 1.3 * back(u),) * 3; RING.hide_render = False
    else: RING.hide_render = True

def render(t, path, scale=100):
    apply(t); S.render.resolution_percentage = scale
    S.render.image_settings.file_format = 'PNG'; S.render.filepath = path
    bpy.ops.render.render(write_still=True)

mode = ARGS[0]
if mode == "stills":
    os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
    for ts in ARGS[1].split(","):
        render(float(ts), os.path.join(OUT, "stills", f"t{float(ts):05.2f}.png"), int(ARGS[2]) if len(ARGS) > 2 else 50)
elif mode == "anim":
    a, b = float(ARGS[1]), float(ARGS[2]); os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
    for fr in range(int(round(a * FPS)), int(round(b * FPS))):
        p = os.path.join(OUT, "frames", f"f{fr:04d}.png")
        if os.path.exists(p): continue
        render(fr / FPS, p, 100)
elif mode == "save":
    apply(float(ARGS[1])); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "test3d.blend"))
