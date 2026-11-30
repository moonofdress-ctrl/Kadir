"""Build the Netflix Short scene (2D characters in a 3D room) and save scene/netflix.blend.

Run:  blender --background --factory-startup --python scene/build.py
Timing comes from audio/lines.json (measured from the voice). Assets come from assets/ (ChatGPT
images) and assets/*.glb (Meshy models on Higgsfield); a missing file falls back to simple shapes.
"""
import bpy, math, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = os.path.join(ROOT, "assets")
LINES = json.load(open(os.path.join(ROOT, "audio", "lines.json")))
FPS = 30
def F(sec): return int(round(sec * FPS)) + 1
L = {d["line"]: (F(d["start"]), F(d["end"])) for d in LINES}
END = F(63.4)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'BLENDER_EEVEE'
S.render.fps = FPS; S.frame_start = 1; S.frame_end = END
S.render.resolution_x = 1080; S.render.resolution_y = 1920
S.eevee.taa_render_samples = 16
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new("WORLD_night"); S.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.02, 0.025, 0.06, 1); bg.inputs[1].default_value = 0.5

FONT = None
for f in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
    if os.path.exists(f): FONT = bpy.data.fonts.load(f); break

def coll(n):
    c = bpy.data.collections.new(n); S.collection.children.link(c); return c
C_ENV, C_PRP, C_CHR, C_RIG, C_TXT = (coll(n) for n in ("ENV", "PRP", "CHR", "RIG", "TXT"))

def link(o, c):
    for x in list(o.users_collection): x.objects.unlink(o)
    c.objects.link(o)

def mat(n, col, rough=0.8, emit=None, es=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = es
    return m

def box(n, loc, size, m, c, rot=(0, 0, 0), bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.name = n
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3
    o.data.materials.append(m); link(o, c)
    if parent: o.parent = parent
    return o

def disc(n, loc, r, depth, m, c, rot=(math.pi / 2, 0, 0), parent=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = n; o.data.materials.append(m); link(o, c)
    if parent: o.parent = parent
    return o

def image_plane(n, fname, height, c, parent=None, loc=(0, 0, 0)):
    """A flat cut-out: plane in the XZ plane (faces -Y), sized from the image's aspect, lit by the scene."""
    path = os.path.join(A, fname)
    if not os.path.exists(path): return None
    img = bpy.data.images.load(path)
    aspect = img.size[0] / max(1, img.size[1])
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object; o.name = n
    o.scale = (height * aspect, height, 1); bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new("M_" + n); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.9
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = 'Linear'
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    o.data.materials.append(m); link(o, c)
    if parent: o.parent = parent
    return o

def text(n, body, size, col, c, parent=None, loc=(0, 0, 0), emit=2.5):
    cu = bpy.data.curves.new(n, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    if FONT: cu.font = FONT
    cu.extrude = 0.004
    o = bpy.data.objects.new(n, cu); c.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, 0)
    o.data.materials.append(mat("M_" + n, col, 0.4, emit=col, es=emit))
    if parent: o.parent = parent
    return o

def key(o, path, frame, value, interp='BEZIER'):
    setattr(o, path, value) if not isinstance(value, tuple) else setattr(o, path, value)
    o.keyframe_insert(data_path=path, frame=frame)
    if o.animation_data and o.animation_data.action:
        for fc in getattr(o.animation_data.action, "fcurves", []):
            for kp in fc.keyframe_points:
                if kp.co[0] == frame: kp.interpolation = interp

def show(o, f_in, f_out=None, s=1.0, pop=6):
    """Scale-pop an object in at f_in (and out at f_out)."""
    if o is None: return
    key(o, "scale", 1, (0.0001,) * 3, 'CONSTANT'); key(o, "scale", max(1, f_in - 1), (0.0001,) * 3, 'CONSTANT')
    key(o, "scale", f_in + pop, (s * 1.12,) * 3); key(o, "scale", f_in + pop + 4, (s,) * 3)
    if f_out:
        key(o, "scale", f_out - 5, (s,) * 3); key(o, "scale", f_out, (0.0001,) * 3, 'CONSTANT')

# ---------------- room ----------------
M_floor = mat("M_floor", (0.20, 0.13, 0.09), 0.55)
M_wall = mat("M_wall", (0.17, 0.21, 0.34), 0.9)
M_wall2 = mat("M_wall_side", (0.14, 0.17, 0.29), 0.9)
M_ceil = mat("M_ceiling", (0.10, 0.11, 0.18), 0.9)
M_wood = mat("M_wood", (0.32, 0.19, 0.10), 0.5)
M_dark = mat("M_dark", (0.03, 0.03, 0.035), 0.3)
M_screen = mat("M_tv_screen", (0, 0, 0), 0.2, emit=(0.55, 0.04, 0.04), es=2.0)
M_rug = mat("M_rug", (0.40, 0.13, 0.15), 1.0)
M_lamp = mat("M_lamp_shade", (0.95, 0.8, 0.55), 0.9, emit=(1, 0.75, 0.4), es=3)
M_win = mat("M_window", (0.02, 0.03, 0.08), 0.2, emit=(0.08, 0.13, 0.32), es=0.8)
M_frame = mat("M_picture", (0.85, 0.65, 0.25), 0.6)
M_art = mat("M_art", (0.15, 0.45, 0.42), 0.8)
M_plant = mat("M_plant", (0.12, 0.42, 0.2), 0.8)
M_pot = mat("M_pot", (0.75, 0.42, 0.3), 0.7)

box("ENV_floor", (0, 0, -0.05), (10, 10, 0.1), M_floor, C_ENV)
box("ENV_wall_back", (0, 2.6, 2), (10, 0.2, 4.2), M_wall, C_ENV)
box("ENV_wall_left", (-3.2, 0, 2), (0.2, 10, 4.2), M_wall2, C_ENV)
box("ENV_ceiling", (0, 0, 3.4), (10, 10, 0.1), M_ceil, C_ENV)
box("ENV_rug", (0, 0.4, 0.005), (3.2, 2.4, 0.01), M_rug, C_ENV)
box("ENV_window", (-1.9, 2.48, 2.2), (1.2, 0.05, 1.1), M_win, C_ENV)
box("ENV_window_frame_h", (-1.9, 2.45, 2.2), (1.3, 0.06, 0.05), M_wood, C_ENV)
box("ENV_window_frame_v", (-1.9, 2.45, 2.2), (0.05, 0.06, 1.2), M_wood, C_ENV)
box("ENV_picture", (0.9, 2.47, 2.1), (0.9, 0.04, 0.6), M_frame, C_ENV)
box("ENV_picture_art", (0.9, 2.44, 2.1), (0.8, 0.03, 0.5), M_art, C_ENV)
box("PRP_plant_pot", (-2.6, 1.0, 0.25), (0.4, 0.4, 0.5), M_pot, C_PRP, bevel=0.04)
for i, (dx, dz, r) in enumerate([(0, 0.75, 0.28), (-0.15, 0.95, 0.2), (0.15, 0.9, 0.22)]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(-2.6 + dx, 1.0, dz)); o = bpy.context.object
    o.name = f"PRP_plant_leaf{i}"; o.data.materials.append(M_plant); link(o, C_PRP)

def import_glb(fname, name, loc, rot_z, target_h):
    p = os.path.join(A, fname)
    if not os.path.exists(p): return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); C_PRP.objects.link(root)
    for o in new:
        link(o, C_PRP)
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    zs = [ (o.matrix_world @ v.co).z for o in new if o.type == 'MESH' for v in o.data.vertices ]
    h = (max(zs) - min(zs)) if zs else 1
    s = target_h / h; root.scale = (s, s, s); bpy.context.view_layer.update()
    zs = [ (o.matrix_world @ v.co).z for o in new if o.type == 'MESH' for v in o.data.vertices ]
    root.location = (loc[0], loc[1], loc[2] - min(zs)); root.rotation_euler = (0, 0, rot_z)
    return root

if not import_glb("sofa.glb", "PRP_sofa", (0, 1.95, 0), 0, 0.95):
    M_sofa = mat("M_sofa", (0.55, 0.30, 0.13), 0.85); M_cush = mat("M_cushion", (0.68, 0.40, 0.2), 0.9)
    box("PRP_sofa_base", (0, 1.9, 0.25), (2.6, 0.95, 0.5), M_sofa, C_PRP, bevel=0.06)
    box("PRP_sofa_back", (0, 2.3, 0.75), (2.6, 0.3, 0.9), M_sofa, C_PRP, bevel=0.08)
    for sx in (-1, 1):
        box(f"PRP_sofa_arm{sx}", (1.38 * sx, 1.9, 0.55), (0.25, 0.95, 0.6), M_sofa, C_PRP, bevel=0.08)
        box(f"PRP_sofa_cush{sx}", (0.62 * sx, 1.85, 0.57), (1.18, 0.8, 0.16), M_cush, C_PRP, bevel=0.06)

box("PRP_table_top", (0, 0.6, 0.42), (1.4, 0.7, 0.06), M_wood, C_PRP, bevel=0.02)
for i, (x, y) in enumerate([(-0.62, 0.32), (0.62, 0.32), (-0.62, 0.88), (0.62, 0.88)]):
    box(f"PRP_table_leg{i}", (x, y, 0.2), (0.06, 0.06, 0.4), M_wood, C_PRP)

TV = bpy.data.objects.new("PRP_tv", None); C_PRP.objects.link(TV)
TV.location = (1.95, -0.7, 0); TV.rotation_euler = (0, 0, math.radians(-38))
if not import_glb("tv.glb", "PRP_tv_model", (0, 0, 0), 0, 1.75):
    box("PRP_tv_stand", (0, 0, 0.3), (1.6, 0.45, 0.6), M_wood, C_PRP, bevel=0.02, parent=TV)
    box("PRP_tv_body", (0, 0, 1.25), (1.75, 0.08, 1.0), M_dark, C_PRP, bevel=0.01, parent=TV)
else:
    bpy.data.objects["PRP_tv_model"].parent = TV
# put the lit screen on the model's glass: measure the panel in TV-local space
bpy.context.view_layer.update()
inv = TV.matrix_world.inverted()
def under_tv(o):
    while o.parent:
        if o.parent == TV: return True
        o = o.parent
    return False
pts = [inv @ (o.matrix_world @ v.co) for o in bpy.data.objects if o.type == 'MESH' and under_tv(o) for v in o.data.vertices]
if pts:
    zmax = max(p.z for p in pts)
    upper = [p for p in pts if p.z > 0.5 * zmax]
    x0, x1 = min(p.x for p in upper), max(p.x for p in upper); z0, z1 = min(p.z for p in upper), zmax
    yf = min(p.y for p in upper)
    SW, SH, SZ, SY = (x1 - x0) * 0.9, (z1 - z0) * 0.96, (z0 + z1) / 2 - 0.005, yf - 0.012
else:
    SW, SH, SZ, SY = 1.6, 0.86, 1.25, -0.05
SCREEN = box("PRP_tv_screen", (0, SY, SZ), (SW, 0.01, SH), M_screen, C_PRP, parent=TV)
print("SCREEN", round(SW,2), round(SH,2), round(SZ,2), round(SY,3))
box("PRP_lamp_pole", (-2.5, 2.0, 0.8), (0.05, 0.05, 1.6), M_dark, C_PRP)
disc("PRP_lamp_shade", (-2.5, 2.0, 1.65), 0.25, 0.35, M_lamp, C_PRP, rot=(0, 0, 0))

# ---------------- camera ----------------
cam = bpy.data.objects.new("CAM_main", bpy.data.cameras.new("CAM_main")); C_RIG.objects.link(cam); S.camera = cam
cam.data.lens = 30
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
TGT = bpy.data.objects.new("CAM_target", None); C_RIG.objects.link(TGT)
cam.data.dof.focus_object = TGT
tc = cam.constraints.new("TRACK_TO"); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'

# ---------------- flat characters ----------------
M_skin = mat("M_skin", (0.96, 0.78, 0.62), 0.9); M_skin2 = mat("M_skin_friend", (0.62, 0.42, 0.28), 0.9)
M_ink = mat("M_ink", (0.03, 0.03, 0.06), 0.9); M_white = mat("M_eye_white", (1, 1, 1), 0.9)
M_hair = mat("M_hair", (0.18, 0.10, 0.06), 0.9); M_hair2 = mat("M_hair_friend", (0.05, 0.04, 0.04), 0.9)
M_blue = mat("M_hoodie", (0.16, 0.42, 0.78), 0.9); M_yel = mat("M_jacket", (0.88, 0.66, 0.15), 0.9)

def character(name, loc, skin, hair, body_png, fallback_mat, sitting):
    root = bpy.data.objects.new(name, None); C_CHR.objects.link(root); root.location = loc
    lt = root.constraints.new("LOCKED_TRACK"); lt.target = cam; lt.track_axis = 'TRACK_NEGATIVE_Y'; lt.lock_axis = 'LOCK_Z'
    body = image_plane(name + "_body", body_png, 0.95 if sitting else 1.2, C_CHR, parent=root, loc=(0, 0, 0.42 if sitting else 0.6))
    if body is None:
        box(name + "_body", (0, 0, 0.45), (0.5, 0.02, 0.62), fallback_mat, C_CHR, parent=root)
    top = 0.98 if sitting else 1.32
    head = bpy.data.objects.new(name + "_head", None); C_CHR.objects.link(head); head.parent = root; head.location = (0, -0.02, top)
    disc(name + "_outline", (0, 0.006, 0), 0.272, 0.01, M_ink, C_CHR, parent=head)
    disc(name + "_face", (0, 0, 0), 0.255, 0.012, skin, C_CHR, parent=head)
    disc(name + "_hair", (0, 0.003, 0.13), 0.24, 0.011, hair, C_CHR, parent=head).scale = (1.05, 1, 0.55)
    eyes = {}
    for sx in (-1, 1):
        e = disc(f"{name}_eye{sx}", (0.09 * sx, -0.01, 0.02), 0.06, 0.008, M_white, C_CHR, parent=head)
        p = disc(f"{name}_pupil{sx}", (0.09 * sx, -0.016, 0.01), 0.028, 0.008, M_ink, C_CHR, parent=head)
        eyes[sx] = (e, p)
    mouths = {
        "flat": box(name + "_mouth_flat", (0, -0.016, -0.1), (0.12, 0.008, 0.022), M_ink, C_CHR, parent=head),
        "smile": disc(name + "_mouth_smile", (0, -0.016, -0.09), 0.075, 0.008, M_ink, C_CHR, parent=head),
        "open": disc(name + "_mouth_open", (0, -0.016, -0.11), 0.045, 0.008, M_ink, C_CHR, parent=head),
    }
    mouths["smile"].scale = (1, 1, 0.45)
    arms = {}
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new(f"{name}_arm{nm}", None); C_CHR.objects.link(piv); piv.parent = root
        piv.location = (0.26 * sx, -0.015, top - 0.33)
        box(f"{name}_arm{nm}_mesh", (0, 0, -0.19), (0.075, 0.012, 0.38), M_blue if sitting else M_yel, C_CHR, parent=piv)
        disc(f"{name}_hand{nm}_outline", (0, 0.004, -0.41), 0.062, 0.01, M_ink, C_CHR, parent=piv)
        disc(f"{name}_hand{nm}", (0, -0.002, -0.41), 0.052, 0.012, skin, C_CHR, parent=piv)
        piv.rotation_euler = (0, math.radians(-18 * sx), 0)
        arms[nm] = piv
    return root, head, mouths, arms, eyes

VIEW, VHEAD, VMOUTH, VARM, VEYES = character("CHR_viewer", (0, 1.72, 0.58), M_skin, M_hair, "viewer_body.png", M_blue, True)
FRND, FHEAD, FMOUTH, FARM, FEYES = character("CHR_friend", (-1.75, 0.9, 0), M_skin2, M_hair2, "friend_body.png", M_yel, False)

def mouth(mouths, frame, which):
    for k, o in mouths.items():
        key(o, "scale", frame, (1, 1, 0.45 if k == "smile" else 1) if k == which else (0.0001, 0.0001, 0.0001), 'CONSTANT')

def arm(piv, frame, deg):
    key(piv, "rotation_euler", frame, (0, math.radians(deg), 0))

# ---------------- props (ChatGPT cut-outs, pop in on cue) ----------------
def prop(n, png, h, loc, face_cam=True, fallback=None):
    o = image_plane(n, png, h, C_PRP, loc=loc)
    if o is None and fallback: o = fallback()
    if o and face_cam:
        lt = o.constraints.new("LOCKED_TRACK"); lt.target = cam; lt.track_axis = 'TRACK_NEGATIVE_Y'; lt.lock_axis = 'LOCK_Z'
    return o

M_red = mat("M_red", (0.85, 0.06, 0.05), 0.35); M_paper = mat("M_paper", (0.95, 0.93, 0.86), 0.9)
M_green = mat("M_money", (0.25, 0.6, 0.3), 0.8); M_note = mat("M_note", (1, 0.86, 0.2), 0.9)
BILL = prop("PRP_bill", "monthly_bill.png", 1.25, (0.95, 1.2, 1.15), fallback=lambda: box("PRP_bill", (0.95, 1.2, 1.15), (0.8, 0.02, 1.2), M_paper, C_PRP))
CANCEL = prop("PRP_cancel", "cancel_button.png", 0.38, (0.45, 0.55, 0.64), fallback=lambda: disc("PRP_cancel", (0.25, 0.6, 0.55), 0.18, 0.12, M_red, C_PRP, rot=(0, 0, 0)))
NOTE = prop("PRP_password", "password_note.png", 0.4, (-1.35, 0.75, 1.1), fallback=lambda: box("PRP_password", (-1.35, 0.75, 1.1), (0.35, 0.01, 0.35), M_note, C_PRP))
MONEY = prop("PRP_money", "money_stack.png", 0.55, (-0.3, 0.6, 0.72), fallback=lambda: box("PRP_money", (-0.3, 0.6, 0.6), (0.5, 0.25, 0.3), M_green, C_PRP))
REMOTE = prop("PRP_remote", "remote.png", 0.3, (-0.45, 0.62, 0.6))

# TV screen text and the ad card live on the screen plane (+ a little in front)
def tv_text(n, body, size, col, z=None):
    zz = SZ if z is None else SZ + (z - 1.25)
    return text(n, body, size * SW / 1.6, col, C_TXT, parent=TV, loc=(0, SY - 0.02, zz), emit=3.0)
WHITE = (1, 1, 1); GOLD = (1.0, 0.78, 0.2); RED = (1.0, 0.25, 0.2)
T = {
    "spend": tv_text("TXT_spend", "$17B\nON SHOWS", 0.22, WHITE),
    "subs": tv_text("TXT_subs", "325M+\nACCOUNTS", 0.22, WHITE),
    "once": tv_text("TXT_once", "MOVIE: PAID ONCE", 0.13, WHITE, 1.42),
    "again": tv_text("TXT_again", "SUB: EVERY MONTH", 0.13, GOLD, 1.1),
    "stay": tv_text("TXT_stay", "STAY 1 MORE\nMONTH", 0.2, WHITE),
    "count": [tv_text(f"TXT_count{i}", f"NEXT EPISODE\nIN {i}", 0.18, WHITE) for i in (5, 4, 3, 2, 1)],
    "pw": tv_text("TXT_pw", "PASSWORD\nSHARING: OFF", 0.17, RED),
    "ads": tv_text("TXT_ads", "ADS: $1.5B", 0.2, GOLD, 1.08),
    "total": tv_text("TXT_total", "$45B\nIN 2025", 0.25, GOLD),
    "next": tv_text("TXT_next", "NEXT EPISODE ▶", 0.17, WHITE),
}
AD = image_plane("PRP_ad", "ad_card.png", 0.5 * SH / 0.86, C_PRP, parent=TV, loc=(0, SY - 0.04, SZ + 0.14))
for k, v in list(T.items()):
    for o in (v if isinstance(v, list) else [v]): key(o, "scale", 1, (0.0001,) * 3, 'CONSTANT')

# ---------------- lights ----------------
def light(n, t, loc, energy, col, rot=None, size=None):
    d = bpy.data.lights.new(n, t); d.energy = energy; d.color = col
    if size is not None: d.shadow_soft_size = size
    o = bpy.data.objects.new(n, d); C_RIG.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    return o
k = light("LGT_key", "SPOT", (-2.2, 0.6, 3.2), 650, (1, 0.8, 0.55), rot=(math.radians(40), 0, math.radians(-55)), size=0.8)
k.data.spot_size = math.radians(95); k.data.spot_blend = 0.6
TVG = light("LGT_tv_glow", "POINT", (1.3, -0.1, 1.3), 220, (1, 0.25, 0.2), size=0.9)
light("LGT_fill", "POINT", (-0.5, -2.8, 2.4), 160, (0.5, 0.6, 1.0), size=1.8)
light("LGT_lamp", "POINT", (-2.5, 2.0, 1.6), 70, (1, 0.7, 0.4), size=0.3)
light("LGT_rim", "POINT", (0.8, 2.3, 2.4), 90, (0.6, 0.7, 1.0), size=0.6)

# ---------------- the timeline (one beat per script line) ----------------
def shot(frame, cam_loc, tgt_loc, lens=None):
    key(cam, "location", frame, cam_loc); key(TGT, "location", frame, tgt_loc)
    if lens: cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=frame)

a, b = L[1]  # 17B, never sells you one, so how?
shot(1, (-2.6, -5.2, 2.2), (1.15, 0.3, 1.2), 30); shot(b, (-1.6, -3.6, 1.7), (1.05, 0.2, 1.2), 30)
show(T["spend"], a + 15, b + 8); mouth(VMOUTH, 1, "flat"); arm(VARM["R"], a, -18); arm(VARM["L"], a, 18)
mouth(VMOUTH, a + 120, "open")
show(REMOTE, 1)

a, b = L[2]  # the monthly bill, 325M+ accounts
shot(a, (-1.3, -3.0, 1.6), (0.4, 1.3, 1.25), 32); shot(b, (-0.6, -2.4, 1.45), (0.5, 1.3, 1.2), 34)
show(BILL, a + 8, L[3][0] + 10); show(T["subs"], a + 70, b + 8); mouth(VMOUTH, a + 10, "flat")

a, b = L[3]  # once vs again and again; the CANCEL button
shot(a, (0.9, -1.6, 0.95), (0.2, 0.6, 0.7), 28); shot(b, (0.2, -1.4, 1.1), (0.15, 0.7, 0.75), 30)
show(T["once"], a + 25, b + 6); show(T["again"], a + 75, b + 6); show(CANCEL, a + 150)
arm(VARM["R"], a + 150, -18); arm(VARM["R"], b - 10, -55)

a, b = L[4]  # one job: stay one more month
shot(a, (-0.7, -1.2, 1.35), (0.0, 1.7, 1.45), 40); shot(b, (-0.4, -0.9, 1.4), (0.0, 1.7, 1.5), 42)
show(T["stay"], a + 10, b + 8); arm(VARM["R"], a + 30, -18); mouth(VMOUTH, a + 30, "smile")

a, b = L[5]  # built to be binged: autoplay countdown
shot(a, (0.2, -3.1, 1.15), (1.95, -0.7, 1.3), 30); shot(b, (0.55, -2.7, 1.3), (1.95, -0.7, 1.3), 33)
step = (b - a - 20) // 5
for i, o in enumerate(T["count"]):
    show(o, a + 10 + i * step, a + 10 + (i + 1) * step, pop=3)
key(TVG.data, "energy", a, 220); key(TVG.data, "energy", a + 40, 420); key(TVG.data, "energy", b, 220)
mouth(VMOUTH, a, "open")

a, b = L[6]  # password crackdown: the friend becomes a paying member
key(FRND, "location", 1, (-4.5, 0.9, 0)); key(FRND, "location", a, (-4.5, 0.9, 0)); key(FRND, "location", a + 30, (-1.75, 0.9, 0))
shot(a, (-2.2, -3.4, 1.7), (-1.0, 1.0, 1.2), 30); shot(b, (-1.6, -2.8, 1.6), (-1.2, 1.0, 1.25), 32)
show(NOTE, a + 40, a + 150); show(T["pw"], a + 120, b + 6); arm(FARM["L"], a + 40, 60); arm(FARM["L"], a + 150, 18)
mouth(FMOUTH, 1, "smile"); mouth(FMOUTH, a + 120, "open"); mouth(FMOUTH, b - 30, "flat")
key(FRND, "location", L[7][0] + 40, (-1.75, 0.9, 0)); key(FRND, "location", L[7][0] + 70, (-4.5, 0.9, 0))

a, b = L[7]  # ads: $1.5B
shot(a, (-0.2, -3.3, 1.5), (1.95, -0.7, 1.3), 32); shot(b, (0.25, -2.9, 1.4), (1.95, -0.7, 1.3), 34)
show(AD, a + 20, b + 5); show(T["ads"], a + 110, b + 8); mouth(VMOUTH, a, "flat")

a, b = L[8]  # $45B, almost all from the same bill
shot(a, (-1.0, -2.6, 2.6), (0.2, 1.0, 0.9), 28); shot(b, (-0.5, -2.2, 2.0), (0.4, 1.1, 1.1), 30)
show(MONEY, a + 10); show(T["total"], a + 20, b + 6); show(BILL, a + 130, b + 10, s=0.9)
mouth(VMOUTH, a + 20, "open")

a, b = L[9]  # about to cancel... the next episode starts. That's the business model.
shot(a, (0.6, -1.5, 1.0), (0.2, 0.9, 0.8), 30); shot(END, (-2.4, -5.0, 2.1), (1.4, 0.1, 1.2), 28)
arm(VARM["R"], a, -18); arm(VARM["R"], a + 30, -62); show(T["next"], a + 60); arm(VARM["R"], a + 90, -18)
mouth(VMOUTH, a + 60, "smile"); key(TVG.data, "energy", a + 60, 420)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "netflix.blend"))
print("BUILD_OK", END, {k: v for k, v in L.items()})
