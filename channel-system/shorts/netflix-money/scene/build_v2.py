"""Netflix Short v2: cinematic sets (ChatGPT renders) behind big flat 2D characters, close shots.

Run:  blender --background --factory-startup --python scene/build_v2.py   -> scene/netflix_v2.blend
The camera looks down +Y. Every set is a backdrop plane 8 m away that fills the frame; characters,
props and big text stand 1.7-3 m from the camera and are lit by the scene lights, so the camera's
slow dolly gives parallax and the depth of field blurs the set. Faces are drawn in code.
"""
import bpy, math, json, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); A = os.path.join(ROOT, "assets")
FPS = 30
LINES = json.load(open(os.path.join(ROOT, "audio", "lines.json")))
def F(s): return int(round(s * FPS)) + 1
L = {d["line"]: (F(d["start"]), F(d["end"])) for d in LINES}
END = F(63.4)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
S = bpy.context.scene
S.render.engine = 'BLENDER_EEVEE'; S.render.fps = FPS; S.frame_start = 1; S.frame_end = END
S.render.resolution_x = 1080; S.render.resolution_y = 1920
S.eevee.taa_render_samples = 16
S.view_settings.view_transform = 'Standard'
S.world = bpy.data.worlds.new("W"); S.world.use_nodes = True
S.world.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.03, 0.05, 1)
S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.4
FONT = bpy.data.fonts.load(r"C:\Windows\Fonts\ariblk.ttf")

def coll(n):
    c = bpy.data.collections.new(n); S.collection.children.link(c); return c
C_SET, C_CHR, C_PRP, C_TXT, C_RIG = (coll(n) for n in ("SET", "CHR", "PRP", "TXT", "RIG"))
def link(o, c):
    for x in list(o.users_collection): x.objects.unlink(o)
    c.objects.link(o)

def flat(n, col, emit=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = 0.85
    if emit: p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    return m
INK = flat("M_ink", (0.02, 0.02, 0.06)); WHITE = flat("M_white", (0.97, 0.96, 0.98))
PINK = flat("M_tongue", (0.85, 0.3, 0.35))

def plane(n, w, h, mat, c, loc=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    o.name = n; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat); link(o, c)
    if parent: o.parent = parent
    return o

def img_mat(n, path, emissive=False):
    img = bpy.data.images.load(path); m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    if emissive:  # the set is a finished render: show it as it is, unlit
        out = nt.nodes["Material Output"]; e = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(t.outputs["Color"], e.inputs["Color"]); nt.links.new(e.outputs[0], out.inputs["Surface"])
    else:
        p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.9
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    return m, img

def cutout(n, png, height, c, loc=(0, 0, 0), parent=None):
    m, img = img_mat("M_" + n, os.path.join(A, png))
    return plane(n, height * img.size[0] / img.size[1], height, m, c, loc, parent)

def disc(n, r, mat, c, loc, parent=None, sz=(1, 1)):
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=r, fill_type='NGON', location=loc, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.name = n; o.scale = (sz[0], sz[1], 1); o.data.materials.append(mat); link(o, c)
    if parent: o.parent = parent
    return o

def arc(n, width, bend, thick, mat, c, loc, parent=None):
    """A thick curved line in the XZ plane (mouths, brows): bend > 0 smiles, < 0 frowns."""
    cu = bpy.data.curves.new(n, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = thick; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for p, (x, z) in zip(sp.bezier_points, ((-width / 2, 0), (0, -bend), (width / 2, 0))):
        p.co = (x, 0, z); p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(n, cu); c.objects.link(o); o.location = loc; o.data.materials.append(mat)
    if parent: o.parent = parent
    return o

TINY = (0.0001, 0.0001, 0.0001)
def k(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(data_path=path, frame=f)
def vis(o, f_in, f_out=None, s=(1, 1, 1), pop=0):
    """Show an object from f_in to f_out (cut if pop=0, scale-pop otherwise)."""
    k(o, "scale", 1, TINY)
    if f_in > 1: k(o, "scale", f_in - 1, TINY)
    if pop:
        k(o, "scale", f_in + pop, tuple(x * 1.12 for x in s)); k(o, "scale", f_in + pop + 4, s)
    else:
        k(o, "scale", f_in, s)
    if f_out:
        k(o, "scale", f_out, s); k(o, "scale", f_out + 1, TINY)

# ---------------- camera ----------------
cam = bpy.data.objects.new("CAM_main", bpy.data.cameras.new("CAM_main")); C_RIG.objects.link(cam); S.camera = cam
cam.data.lens = 35; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
cam.rotation_euler = (math.pi / 2, 0, 0)
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.0
FOC = bpy.data.objects.new("CAM_focus", None); C_RIG.objects.link(FOC); cam.data.dof.focus_object = FOC
CAMZ = 1.3; PD = 8.0
VH = 2 * PD * math.tan(math.atan(18 / 35))      # frame height at the set's depth
PW, PH = VH * 9 / 16 * 1.2, VH * 1.2             # a 20% bigger set leaves room for camera moves

def px(xpx, ypx, depth):
    """Point in the set image (1080x1920 px) -> world point at `depth` metres on the same sight line."""
    x = (xpx - 540) / 1080 * PW; z = (960 - ypx) / 1920 * PH
    return Vector((x * depth / PD, depth, CAMZ + z * depth / PD))

SETS = {}
for n in ("wide", "sofa", "table", "tv", "hall"):
    m, _ = img_mat("M_set_" + n, os.path.join(A, f"bg_{n}.png"), emissive=True)
    SETS[n] = plane("SET_" + n, PW, PH, m, C_SET, loc=(0, PD, CAMZ)); SETS[n].scale = TINY

# The TV in bg_tv: its grey screen is x 167-913, y 573-997 px. A lit screen + text sit on it.
M_scr = flat("M_tv_on", (0.72, 0.05, 0.06), emit=1.6)
sc = px(540, 785, PD - 0.02)
SCREEN = plane("SET_tv_screen", 746 / 1080 * PW, 424 / 1920 * PH, M_scr, C_SET, loc=sc)

def text(n, body, size, col, loc, c=C_TXT, outline=True, parent=None, fitw=None):
    def one(nn, mat, off, dy):
        cu = bpy.data.curves.new(nn, 'FONT'); cu.body = body; cu.size = size; cu.font = FONT
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = off; cu.space_line = 0.85
        o = bpy.data.objects.new(nn, cu); c.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0)
        o.location = (0, dy, 0); o.data.materials.append(mat); return o
    root = bpy.data.objects.new(n, None); c.objects.link(root); root.location = loc
    one(n + "_fill", flat("M_" + n, col, emit=1.2), 0, 0).parent = root
    if outline: one(n + "_line", INK, size * 0.06, 0.01).parent = root
    if parent: root.parent = parent
    w = max(len(line) for line in body.splitlines()) * size * 0.74   # Arial Black is about 0.74 em per character
    maxw = fitw if fitw else 0.8 * 2 * loc[1] * (18 / 35) * 9 / 16
    if w > maxw:
        s = maxw / w; root.scale = (s, s, s)
    return root

# ---------------- characters ----------------
def character(name, body_png, body_h, head_png, sleeve, standing):
    root = bpy.data.objects.new(name, None); C_CHR.objects.link(root)
    body = cutout(name + "_body", body_png, body_h, C_CHR, loc=(0, 0, body_h / 2), parent=root)
    HS = 0.95                                   # head image size (m); face circle centre at (621,760) px of 1254
    neck = body_h * (1 - 0.06)
    head = bpy.data.objects.new(name + "_head", None); C_CHR.objects.link(head); head.parent = root
    head.location = (0, -0.03, neck + 0.33)
    cutout(name + "_headimg", head_png, HS, C_CHR, parent=head)
    fz = (627 - 760) / 1254 * HS               # face centre relative to the head image centre
    face = bpy.data.objects.new(name + "_face", None); C_CHR.objects.link(face); face.parent = head; face.location = (0, -0.01, fz)
    eyes = []
    for sx in (-1, 1):
        e = bpy.data.objects.new(f"{name}_eye{sx}", None); C_CHR.objects.link(e); e.parent = face; e.location = (0.12 * sx, 0, 0.06)
        disc(f"{name}_eye_line{sx}", 0.082, INK, C_CHR, (0, 0.002, 0), e, sz=(1, 1.12))
        disc(f"{name}_eye_white{sx}", 0.068, WHITE, C_CHR, (0, -0.002, 0), e, sz=(1, 1.12))
        p = disc(f"{name}_pupil{sx}", 0.032, INK, C_CHR, (0.008 * -sx, -0.006, -0.008), e)
        eyes.append(e)
    brows = [arc(f"{name}_brow{sx}", 0.13, 0.025, 0.013, INK, C_CHR, (0.12 * sx, -0.004, 0.2), face) for sx in (-1, 1)]
    mouths = {
        "smile": arc(name + "_m_smile", 0.2, 0.07, 0.014, INK, C_CHR, (0, -0.006, -0.13), face),
        "flat": arc(name + "_m_flat", 0.13, 0.0, 0.013, INK, C_CHR, (0, -0.006, -0.14), face),
        "frown": arc(name + "_m_frown", 0.14, -0.04, 0.013, INK, C_CHR, (0, -0.006, -0.15), face),
    }
    om = bpy.data.objects.new(name + "_m_open", None); C_CHR.objects.link(om); om.parent = face; om.location = (0, -0.006, -0.15)
    disc(name + "_m_open_line", 0.07, INK, C_CHR, (0, 0, 0), om, sz=(1, 1.1))
    disc(name + "_m_open_tongue", 0.04, PINK, C_CHR, (0, -0.003, -0.03), om, sz=(1, 0.55))
    mouths["open"] = om
    arms = {}
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new(f"{name}_arm{nm}", None); C_CHR.objects.link(piv); piv.parent = root
        piv.location = ((0.25 if standing else 0.26) * sx, 0.01, neck - 0.13)
        plane(f"{name}_arm{nm}_line", 0.12, 0.46, INK, C_CHR, (0, 0.004, -0.21), piv)
        plane(f"{name}_arm{nm}_fill", 0.085, 0.43, flat(f"M_{name}_sleeve", sleeve), C_CHR, (0, 0, -0.21), piv)
        disc(f"{name}_hand{nm}_line", 0.07, INK, C_CHR, (0, 0.002, -0.45), piv)
        disc(f"{name}_hand{nm}", 0.056, WHITE, C_CHR, (0, -0.004, -0.45), piv)
        piv.rotation_euler = (0, math.radians(-12 * sx), 0)
        arms[nm] = piv
    for o in brows: o.rotation_euler = (0, 0, 0)
    return dict(root=root, head=head, eyes=eyes, brows=brows, mouths=mouths, arms=arms)

V = character("CHR_viewer", "viewer_body.png", 1.25, "viewer_head.png", (0.2, 0.45, 0.85), False)
FR = character("CHR_friend", "friend_body.png", 1.55, "friend_head.png", (0.98, 0.67, 0.02), True)

def mouth(ch, f, which):
    old = ch.get("cur")
    for kk, o in ch["mouths"].items():
        if old and f > 1: k(o, "scale", f - 1, (1, 1, 1) if kk == old else TINY)
        k(o, "scale", f, (1, 1, 1) if kk == which else TINY)
    ch["cur"] = which
def arm(ch, side, f, deg): k(ch["arms"][side], "rotation_euler", f, (0, math.radians(deg), 0))
def brows(ch, f, tilt):  # tilt > 0 worried, < 0 cross
    for i, o in enumerate(ch["brows"]): k(o, "rotation_euler", f, (0, math.radians(tilt * (1 if i == 0 else -1)), 0))
def blink(ch, f):
    for e in ch["eyes"]:
        k(e, "scale", f - 1, (1, 1, 1)); k(e, "scale", f + 1, (1, 1, 0.1)); k(e, "scale", f + 4, (1, 1, 1))
def look(ch, f, dx, dz=0):
    for e in ch["eyes"]:
        p = [c for c in e.children if "pupil" in c.name][0]; k(p, "location", f, (dx, -0.006, dz))
def place(ch, f, loc, s=1.0):
    k(ch["root"], "location", f, loc); k(ch["root"], "scale", f, (s, s, s))

# ---------------- props ----------------
P = {n: cutout("PRP_" + n, png, h, C_PRP) for n, png, h in (
    ("bill", "monthly_bill.png", 1.15), ("cancel", "cancel_button.png", 0.55), ("note", "password_note.png", 0.38),
    ("ad", "ad_card.png", 0.9), ("money", "money_stack.png", 0.7), ("remote", "remote.png", 0.32))}
for o in P.values(): o.scale = TINY

# ---------------- lights ----------------
def light(n, t, loc, e, col, size=0.5, rot=None):
    d = bpy.data.lights.new(n, t); d.energy = e; d.color = col; d.shadow_soft_size = size
    o = bpy.data.objects.new(n, d); C_RIG.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    return o
light("LGT_key", "SPOT", (-1.6, 0.4, 3.0), 520, (1, 0.78, 0.55), 1.2, rot=(math.radians(35), 0, math.radians(-30))).data.spot_size = math.radians(110)
light("LGT_fill", "POINT", (0.4, -0.6, 1.6), 60, (0.75, 0.8, 1.0), 2.0)
TVL = light("LGT_tv", "POINT", (1.8, 1.6, 1.6), 260, (1, 0.22, 0.2), 1.0)
light("LGT_rim", "POINT", (0.6, 4.0, 2.6), 160, (0.6, 0.7, 1.0), 1.0)

# ---------------- shots ----------------
SET_SCHED = {n: [] for n in SETS}; CH_SCHED = {}
def shot(f0, f1, set_name, cam0, cam1, lens0=35, lens1=None, focus=2.6):
    """Cut to `set_name` at f0, dolly the camera from cam0 to cam1 until f1."""
    SET_SCHED[set_name].append((f0, f1, None))
    k(cam, "location", f0, cam0); k(cam, "location", f1, cam1)
    cam.data.lens = lens0; cam.data.keyframe_insert("lens", frame=f0)
    cam.data.lens = lens1 or lens0; cam.data.keyframe_insert("lens", frame=f1)
    k(FOC, "location", f0, (0, focus, CAMZ))

mouth(V, 1, "flat"); mouth(FR, 1, "smile")
for t0 in (40, 230, 470, 700, 1050, 1300, 1520, 1760):
    blink(V, t0); blink(FR, t0 + 13)

def cut_char(ch, f0, f1, loc, s=1.0):
    CH_SCHED.setdefault(ch["root"].name, (ch, []))[1].append((f0, f1, loc))

OFF = (0, 2.6, -10)
def apply_schedules():
    for n, segs in list(SET_SCHED.items()) + [("tv_screen", SET_SCHED["tv"])]:
        o = SCREEN if n == "tv_screen" else SETS[n]; segs.sort(); k(o, "scale", 1, TINY)
        for i, (f0, f1, _) in enumerate(segs):
            if not (i and segs[i - 1][1] == f0 - 1):
                if f0 > 1: k(o, "scale", f0 - 1, TINY)
                k(o, "scale", f0, (1, 1, 1))
            k(o, "scale", f1, (1, 1, 1))
            if not (i + 1 < len(segs) and segs[i + 1][0] == f1 + 1): k(o, "scale", f1 + 1, TINY)
    for name, (ch, segs) in CH_SCHED.items():
        segs.sort(key=lambda s: s[0]); r = ch["root"]; k(r, "location", 1, OFF)
        for i, (f0, f1, loc) in enumerate(segs):
            k(r, "location", f0 - 1, segs[i - 1][2] if (i and segs[i - 1][1] == f0 - 1) else OFF)
            k(r, "location", f0, loc); k(r, "location", f1, loc)
            if not (i + 1 < len(segs) and segs[i + 1][0] == f1 + 1): k(r, "location", f1 + 1, OFF)

def cut_prop(n, f0, f1, loc, s=1.0, pop=6):
    o = P[n]; k(o, "location", f0, loc); vis(o, f0, f1, s=(s, s, s), pop=pop)

def tv_words(n, body, size, col, f0, f1, dz=0.0):
    t = text(n, body, size, col, px(540, 785, PD - 0.06) + Vector((0, 0, dz)), outline=False, fitw=0.85 * 746 / 1080 * PW)
    vis(t, f0, f1, s=tuple(t.scale), pop=5); return t

def big_words(n, body, size, col, loc, f0, f1):
    t = text(n, body, size, col, loc); vis(t, f0, f1, s=tuple(t.scale), pop=6); return t

c1 = L[2][0] - 8; c2 = L[3][0] - 6; c3 = L[4][0] - 6; c4 = L[5][0] - 8; c5 = L[6][0] - 8
c6 = L[7][0] - 8; c7 = L[8][0] - 10; c8 = L[9][0] - 6
mid1 = L[1][0] + 112        # "...a single one." -> cut to the viewer for "So how does it make money?"

# L1a: the TV, $17B on shows
shot(1, mid1 - 1, "tv", (0, 0, CAMZ), (0, 0.5, CAMZ), 35, 40, focus=PD)
tv_words("T_spend", "$17 BILLION\nA YEAR ON SHOWS", 0.42, (1, 1, 1), 12, mid1 - 1)
# L1b: the viewer on the sofa, puzzled
shot(mid1, c1 - 1, "sofa", (0.05, 0, CAMZ), (-0.05, 0.25, CAMZ), 35, 38)
cut_char(V, mid1, c1 - 1, (0.05, 2.6, 0.12))
mouth(V, mid1, "flat"); brows(V, mid1, 12); look(V, mid1, 0.02, 0.01); arm(V, "L", mid1, 12); arm(V, "R", mid1, -12)
arm(V, "R", mid1 + 20, -120); arm(V, "L", mid1 + 20, 120)          # shrug
big_words("T_how", "SO HOW?", 0.3, (1, 0.82, 0.2), (0, 2.3, CAMZ + 0.85), mid1 + 18, c1 - 1)

# L2: the monthly bill, 325M+ accounts
shot(c1, c2 - 1, "sofa", (-0.35, 0, CAMZ), (-0.2, 0.3, CAMZ), 33, 36)
cut_char(V, c1, c2 - 1, (-0.38, 2.7, 0.1))
arm(V, "R", c1, -12); arm(V, "L", c1, 12); mouth(V, c1 + 10, "open"); brows(V, c1, -6); look(V, c1 + 10, 0.03)
cut_prop("bill", c1 + 8, c2 - 1, (0.36, 2.35, CAMZ + 0.12), s=0.8)
big_words("T_subs", "325M+\nACCOUNTS", 0.27, (1, 0.82, 0.2), (-0.3, 2.2, CAMZ - 0.78), L[2][0] + 70, c2 - 1)

# L3: the table. A movie earns ONCE; a subscription AGAIN AND AGAIN, until... CANCEL
shot(c2, c3 - 1, "table", (0, 0, CAMZ), (0, 0.35, CAMZ - 0.05), 35, 38, focus=2.4)
big_words("T_once", "MOVIE:\nPAID ONCE", 0.2, (1, 1, 1), (0, 2.3, CAMZ + 0.62), L[3][0] + 25, c3 - 1)
big_words("T_again", "SUBSCRIPTION:\nEVERY MONTH", 0.2, (1, 0.82, 0.2), (0.0, 2.3, CAMZ + 0.12), L[3][0] + 75, c3 - 1)
cut_prop("cancel", L[3][0] + 150, c3 - 1, (0.0, 2.3, CAMZ - 0.62))
k(TVL.data, "energy", L[3][0] + 150, 260); k(TVL.data, "energy", L[3][0] + 165, 600); k(TVL.data, "energy", L[3][0] + 185, 260)

# L4: close-up, one job: stay one more month
shot(c3, c4 - 1, "sofa", (0, 0, CAMZ + 0.2), (0, 0.3, CAMZ + 0.22), 42, 46, focus=2.4)
cut_char(V, c3, c4 - 1, (0.0, 2.4, 0.25))
mouth(V, c3, "smile"); brows(V, c3, 0); look(V, c3, 0, 0); arm(V, "R", c3, -12); arm(V, "L", c3, 12)
big_words("T_stay", "STAY ONE\nMORE MONTH", 0.24, (1, 1, 1), (0, 2.1, CAMZ - 0.35), L[4][0] + 10, c4 - 1)

# L5: autoplay countdown on the TV
shot(c4, c5 - 1, "tv", (0, 0, CAMZ), (0, 0.6, CAMZ), 36, 44, focus=PD)
a, b = L[5]; step = (b - a - 20) // 5
for i, nn in enumerate((5, 4, 3, 2, 1)):
    tv_words(f"T_count{nn}", f"NEXT EPISODE\nIN {nn}", 0.42, (1, 1, 1), a + 10 + i * step, a + 9 + (i + 1) * step)
k(SCREEN.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", c4, 1.6)

# L6: the friend in the hall: shared password -> paying member
shot(c5, c6 - 1, "hall", (-0.2, 0, CAMZ), (0.05, 0.3, CAMZ), 33, 36)
cut_char(FR, c5, c6 - 1, (0.05, 2.8, -0.05))
mouth(FR, c5, "smile"); arm(FR, "L", c5, 12); arm(FR, "R", c5, -12)
arm(FR, "R", L[6][0] + 35, -125); cut_prop("note", L[6][0] + 40, L[6][0] + 150, (0.62, 2.45, CAMZ + 0.35))
arm(FR, "R", L[6][0] + 150, -12); mouth(FR, L[6][0] + 120, "open"); brows(FR, L[6][0] + 120, 14)
big_words("T_pw", "SHARING: OFF", 0.2, (1, 0.35, 0.3), (0, 2.2, CAMZ + 0.95), L[6][0] + 120, L[6][0] + 175)
big_words("T_paid", "NOW A PAYING\nMEMBER", 0.2, (1, 0.82, 0.2), (0, 2.2, CAMZ - 0.85), L[6][0] + 180, c6 - 1)
mouth(FR, L[6][0] + 185, "flat")

# L7: ads on the TV
shot(c6, c7 - 1, "tv", (0, 0, CAMZ), (0, 0.6, CAMZ), 36, 42, focus=PD)
ad_loc = px(540, 735, PD - 0.08); cut_prop("ad", L[7][0] + 20, c7 - 1, tuple(ad_loc), s=1.6)
tv_words("T_ads", "ADS: $1.5 BILLION", 0.32, (1, 0.85, 0.25), L[7][0] + 110, c7 - 1, dz=-0.72)

# L8: the money on the table: $45B, almost all from the same bill
shot(c7, c8 - 1, "table", (0, 0, CAMZ), (0, 0.4, CAMZ + 0.05), 34, 38, focus=2.4)
cut_prop("money", L[8][0] + 10, c8 - 1, (-0.25, 2.35, CAMZ - 0.55))
big_words("T_total", "$45 BILLION\nIN 2025", 0.27, (1, 0.82, 0.2), (0, 2.2, CAMZ + 0.75), L[8][0] + 20, c8 - 1)
cut_prop("bill", L[8][0] + 130, c8 - 1, (0.38, 2.45, CAMZ - 0.25), s=0.75)

# L9: about to cancel... the next episode starts. Then wide: that's the business model.
mid9 = L[9][0] + 95
shot(c8, mid9 - 1, "sofa", (0.2, 0, CAMZ), (0.05, 0.3, CAMZ), 36, 40)
cut_char(V, c8, mid9 - 1, (-0.12, 2.6, 0.12))
cut_prop("remote", c8, mid9 - 1, (0.38, 2.4, CAMZ - 0.45), pop=0)
arm(V, "R", c8, -12); arm(V, "R", c8 + 20, -70); mouth(V, c8, "flat"); brows(V, c8, -8); look(V, c8, 0.035, -0.02)
mouth(V, L[9][0] + 60, "open"); brows(V, L[9][0] + 60, 15); arm(V, "R", L[9][0] + 70, -12)
big_words("T_next", "NEXT EPISODE ▶", 0.2, (1, 1, 1), (0, 2.1, CAMZ + 0.95), L[9][0] + 55, mid9 - 1)
shot(mid9, END, "wide", (0, 0, CAMZ), (0, -0.4, CAMZ), 40, 33, focus=PD)
big_words("T_model", "THE BUSINESS\nMODEL", 0.42, (1, 0.82, 0.2), (0, 2.5, CAMZ + 0.2), L[9][0] + 110, END)

apply_schedules()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "netflix_v2.blend"))
print("BUILD_V2_OK", END)
