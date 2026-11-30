"""Cutout Billions Shorts engine: build a Blender scene from an episode's build/timeline.json.

Run (make.py does this):  blender --background --factory-startup --python engine/build.py -- <episode_dir>
Writes <episode>/build/scene.blend. Nothing in here is specific to one video: sets, characters, faces,
poses, props, words, camera moves and accents all come from shotlist.json via timeline.json.

World: the camera looks down +Y. A set is a lit-as-is backdrop plane PD metres away that fills the frame.
Characters stand 2.4-2.9 m from the camera, words and props 2.1-2.4 m, so camera moves give parallax and
the depth of field softens the set. Characters are a stack of pose cut-outs under a stack of face images
(ChatGPT expression sheets); code only swaps them, blinks, nods, breathes and adds small squash on a change.
"""
import bpy, math, json, os, sys, random
from mathutils import Vector

EP = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
ENGINE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get("SHORTS_LIBRARY") or os.path.join(os.path.dirname(EP), "library")   # shorts/<slug> -> shorts/library
TL = json.load(open(os.path.join(EP, "build", "timeline.json"), encoding="utf-8"))
META = TL["meta"]; FPS = TL["fps"]; END = TL["frames"]
SETS = json.load(open(os.path.join(LIB, "sets", "sets.json"), encoding="utf-8"))
def F(t): return int(round(t * FPS)) + 1
rnd = random.Random(7)

# ---------------- scene ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'BLENDER_EEVEE'; S.render.fps = FPS; S.frame_start = 1; S.frame_end = END
S.render.resolution_x = 1080; S.render.resolution_y = 1920
S.eevee.taa_render_samples = 16
S.render.use_motion_blur = True
try: S.render.motion_blur_shutter = 0.35
except Exception: pass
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
INK = flat("M_ink", (0.02, 0.02, 0.06))

def plane(n, w, h, mat, c, loc=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    o.name = n; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat); link(o, c)
    if parent: o.parent = parent; o.location = loc
    return o

_imgcache = {}
def img_mat(n, path, emissive=False, fade=0.0):
    key = (path, emissive, fade)
    if key in _imgcache: return _imgcache[key]
    img = bpy.data.images.load(path); m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    if emissive:
        out = nt.nodes["Material Output"]; e = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(t.outputs["Color"], e.inputs["Color"]); nt.links.new(e.outputs[0], out.inputs["Surface"])
    else:
        p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.9
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
        if fade:   # a seated figure is cut at the knees: fade the bottom of the image into the set
            tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHSTEP'
            mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = fade
            mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'
            nt.links.new(tc.outputs["UV"], sp.inputs[0]); nt.links.new(sp.outputs["Y"], mr.inputs[0])
            nt.links.new(t.outputs["Alpha"], mu.inputs[0]); nt.links.new(mr.outputs[0], mu.inputs[1])
            nt.links.new(mu.outputs[0], p.inputs["Alpha"])
        else:
            nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
        # faces and costumes read as drawn: a little self-light so shadows never mud the ink
        p.inputs["Emission Color"].default_value = (1, 1, 1, 1); p.inputs["Emission Strength"].default_value = 0.0
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 0.18
    _imgcache[key] = (m, img); return m, img

def find_png(name, kind):
    """Episode assets win over the library."""
    for p in (os.path.join(EP, "assets", kind, name), os.path.join(EP, "assets", name), os.path.join(LIB, kind, name)):
        if os.path.exists(p): return p
    raise FileNotFoundError(f"{kind}/{name}")

# ---------------- keyframe tracks (one write per frame per channel; later keys win) ----------------
TRACKS = {}
def key(o, path, f, v):
    TRACKS.setdefault((o.as_pointer(), path), (o, path, {}))[2][int(f)] = tuple(v) if hasattr(v, "__len__") else v
def flush():
    for (_, path), (o, p, fr) in TRACKS.items():
        for f in sorted(fr):
            setattr(o, p, fr[f]); o.keyframe_insert(data_path=p, frame=f)
TINY = (0.0001, 0.0001, 0.0001)
def hide_from(o, f): key(o, "scale", f, TINY)
VIS = {}
def vis(o, f0, f1):
    """Like show() without a pop, but ranges of one object are merged first (adjacent shots, same face)."""
    VIS.setdefault(o.as_pointer(), (o, []))[1].append((f0, f1))
def apply_vis():
    for o, rs in VIS.values():
        rs.sort(); m = []
        for a, b in rs:
            if m and a <= m[-1][1] + 1: m[-1] = (m[-1][0], max(b, m[-1][1]))
            else: m.append((a, b))
        for a, b in m: show(o, a, b)
def show(o, f0, f1, s=(1, 1, 1), pop=0):
    """Visible from f0 to f1. pop>0: scale overshoot landing after `pop` frames."""
    s = tuple(s)
    if f0 > 1: key(o, "scale", f0 - 1, TINY)
    if pop:
        key(o, "scale", f0, tuple(x * 0.3 for x in s)); key(o, "scale", f0 + pop, tuple(x * 1.12 for x in s))
        key(o, "scale", f0 + pop + 4, s)
    else:
        key(o, "scale", f0, s)
    key(o, "scale", f1, s); key(o, "scale", f1 + 1, TINY)

# ---------------- camera rig ----------------
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); C_RIG.objects.link(cam); S.camera = cam
cam.data.lens = 35; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
FOC = bpy.data.objects.new("CAM_focus", None); C_RIG.objects.link(FOC); cam.data.dof.focus_object = FOC
# HUD: on-screen words ride with the camera and keep their framed size whatever the lens (punches, crash zooms)
HUD = bpy.data.objects.new("CAM_hud", None); C_RIG.objects.link(HUD); HUD.parent = cam
for i in (0, 1):
    fc = HUD.driver_add("scale", i); dv = fc.driver; dv.type = 'SCRIPTED'
    v = dv.variables.new(); v.name = "lens"; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'CAMERA'; v.targets[0].id = cam.data; v.targets[0].data_path = "lens"
    dv.expression = "35/lens"
CAMZ = 1.3; PD = 8.0
VH = 2 * PD * 18 / 35
PW, PH = VH * 9 / 16 * 1.3, VH * 1.3

def px(xpx, ypx, depth):
    x = (xpx - 540) / 1080 * PW; z = (960 - ypx) / 1920 * PH
    return Vector((x * depth / PD, depth, CAMZ + z * depth / PD))

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def ease_out(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def ease_back(u, k=1.7):
    u = min(1, max(0, u)) - 1; return 1 + u * u * ((k + 1) * u + k)

# preset: (start offset xyz, end offset xyz, lens0, lens1, yaw0 deg, yaw1 deg, curve)
MOVES = {
    "push_in":      ((0, 0, 0), (0, 0.45, 0), 35, 40, 0, 0, "ease"),
    "push_slow":    ((0, 0, 0), (0, 0.22, 0), 35, 37, 0, 0, "ease"),
    "push_close":   ((0, 0, 0.2), (0, 0.28, 0.24), 37, 41, 0, 0, "ease"),
    "pull_out":     ((0, 0.4, 0), (0, -0.15, 0), 41, 33, 0, 0, "ease"),
    "pan_right":    ((-0.3, 0, 0), (0.15, 0.2, 0), 34, 36, 0, 0, "ease"),
    "pan_left":     ((0.3, 0, 0), (-0.15, 0.2, 0), 34, 36, 0, 0, "ease"),
    "arc_right":    ((-0.35, 0.05, 0), (0.3, 0.25, 0), 35, 37, -2.2, 2.0, "ease"),
    "arc_left":     ((0.35, 0.05, 0), (-0.3, 0.25, 0), 35, 37, 2.2, -2.0, "ease"),
    "rise":         ((0, 0, -0.08), (0, 0.22, 0.1), 35, 38, 0, 0, "ease"),
    "drop":         ((0, 0, 0.22), (0, 0.2, -0.04), 35, 38, 0, 0, "ease"),
    "crash_in":     ((0, -0.2, 0.05), (0, 0.3, 0.12), 29, 40, 0, 0, "crash"),
    "drift":        ((0.04, 0, 0), (-0.04, 0.1, 0), 36, 37, 0, 0, "ease"),
}

CAMK = {}   # frame -> (loc, lens, yaw)
def camera(shot):
    c = shot.get("cam", "push_in"); c = {"move": c} if isinstance(c, str) else dict(c)
    p0, p1, l0, l1, y0, y1, curve = MOVES[c.get("move", "push_in")]
    amt = c.get("amount", 1.0); base = Vector((c.get("x", 0), 0, CAMZ + c.get("z", 0)))
    if "lens" in c: l0, l1 = c["lens"]
    f0, f1 = shot["f0"], shot["f1"]; n = max(1, f1 - f0)
    accents = shot.get("accents", [])
    for f in range(f0, f1 + 1):
        u = (f - f0) / n
        e = ease_out(u * 3.2) * 0.85 + 0.15 * ease(u) if curve == "crash" else ease(u)
        loc = base + Vector(p0) * amt + (Vector(p1) - Vector(p0)) * amt * e
        lens = l0 + (l1 - l0) * e; yaw = y0 + (y1 - y0) * e
        # whip in: the shot arrives with a fast lateral settle (motion blur sells it)
        if shot.get("in") == "whip":
            k = ease_out((f - f0) / 7); loc.x += (1 - k) * 0.9 * (1 if shot.get("whip_dir", 1) > 0 else -1)
        for a in accents:
            fa = F(a["t"]); d = f - fa
            if d < 0: continue
            if a.get("type", "punch") == "punch":   # snap closer on the word and hold
                lens *= 1 + a.get("amount", 0.12) * ease_back(d / 6)
            elif a["type"] == "shake" and d < 14:
                amp = a.get("amount", 0.025) * (1 - d / 14)
                loc.x += amp * math.sin(d * 2.3); loc.z += amp * 0.7 * math.cos(d * 3.1)
            elif a["type"] == "zoom_out":
                lens /= 1 + a.get("amount", 0.18) * ease(d / 10)
        CAMK[f] = (loc, lens, yaw)
    foc = shot.get("focus")
    if foc == "set": fd = PD
    elif isinstance(foc, (int, float)): fd = foc
    elif shot.get("_chars"): fd = shot["_chars"][0]["d"]
    else: fd = 2.3
    key(FOC, "location", f0, (0, fd, CAMZ))

# ---------------- sets ----------------
SETOBJ = {}; SCREENS = {}
def get_set(name):
    if name in SETOBJ: return SETOBJ[name]
    d = SETS[name]; m, _ = img_mat("M_set_" + name, find_png(d["png"], "sets"), emissive=True)
    o = plane("SET_" + name, PW, PH, m, C_SET, loc=(0, PD, CAMZ)); o.scale = TINY; hide_from(o, 1)
    SETOBJ[name] = o
    if "screen" in d:
        x0, y0, x1, y1 = d["screen"]
        ms = flat("M_scr_" + name, tuple(d.get("screen_color", (0.7, 0.05, 0.06))), emit=1.6)
        sc = plane("SET_" + name + "_screen", (x1 - x0) / 1080 * PW, (y1 - y0) / 1920 * PH, ms, C_SET,
                   loc=px((x0 + x1) / 2, (y0 + y1) / 2, PD - 0.02))
        sc.scale = TINY; hide_from(sc, 1); SCREENS[name] = (sc, d["screen"])
    return o

# ---------------- lights ----------------
def light(n, t, loc, e, col, size=0.5, rot=None):
    d = bpy.data.lights.new(n, t); d.energy = e; d.color = col; d.shadow_soft_size = size
    o = bpy.data.objects.new(n, d); C_RIG.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    return o
light("LGT_key", "SPOT", (-1.6, 0.4, 3.0), 520, (1, 0.8, 0.6), 1.2, rot=(math.radians(35), 0, math.radians(-30))).data.spot_size = math.radians(110)
light("LGT_fill", "POINT", (0.4, -0.6, 1.6), 70, (0.78, 0.82, 1.0), 2.0)
ACC = light("LGT_accent", "POINT", (1.8, 1.6, 1.6), 260, (1, 0.22, 0.2), 1.0)
light("LGT_rim", "POINT", (0.6, 4.0, 2.6), 160, (0.6, 0.7, 1.0), 1.0)

# ---------------- text ----------------
COLORS = {"white": (1, 1, 1), "gold": (1, 0.82, 0.2), "red": (1, 0.3, 0.27), "green": (0.35, 1, 0.45), "blue": (0.45, 0.75, 1)}
def text(n, body, size, col, loc, outline=True, fitw=None):
    def one(nn, mat, off, dy):
        cu = bpy.data.curves.new(nn, 'FONT'); cu.body = body; cu.size = size; cu.font = FONT
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = off; cu.space_line = 0.85
        o = bpy.data.objects.new(nn, cu); C_TXT.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0)
        o.location = (0, dy, 0); o.data.materials.append(mat); return o
    root = bpy.data.objects.new(n, None); C_TXT.objects.link(root); root.location = loc
    one(n + "_fill", flat("M_" + n, col, emit=1.2), 0, 0).parent = root
    if outline: one(n + "_line", INK, size * 0.07, 0.01).parent = root
    w = max(len(l) for l in body.splitlines()) * size * 0.62
    maxw = fitw if fitw else 0.78 * 2 * loc[1] * (18 / 35) * 9 / 16
    s = min(1.0, maxw / w) if w else 1.0
    root.scale = TINY; return root, s

ZPOS = {"top": 0.7, "upper": 0.42, "mid": 0.0, "lower": -0.12, "bottom": -0.22}   # fraction of the half frame height, + is up
def place_words(shot, it, idx, f0=None, f1=None, body=None):
    body = body or it["text"]; col = COLORS.get(it.get("color", "white"), (1, 1, 1))
    f0 = f0 or F(it["t"]); f1 = f1 or F(it["t_end"])
    if it.get("pos") == "screen" or it.get("_screen"):
        sc, (x0, y0, x1, y1) = SCREENS[shot["set"]]
        loc = px((x0 + x1) / 2, (y0 + y1) / 2, PD - 0.06) + Vector((0, 0, it.get("dz", 0)))
        o, s = text(f"T{idx}", body, it.get("size", 0.42), col, loc, outline=False, fitw=0.85 * (x1 - x0) / 1080 * PW)
    else:
        # words ride with the camera: always framed, never cut by a move (zoom punches still scale them)
        d = it.get("d", 2.2); z = it.get("z", ZPOS.get(it.get("pos", "top"), 0.6))
        o, s = text(f"T{idx}", body, it.get("size", 0.24), col, (0, d, 0), fitw=it.get("fitw"))
        o.parent = HUD; o.rotation_euler = (-math.pi / 2, 0, 0)
        o.location = (it.get("x", 0) * d * 18 / 35 * 9 / 16, z * d * 18 / 35, -d)
    show(o, f0, f1, (s, s, s), pop=5)

# ---------------- characters ----------------
M_SHADOW = None
def shadow_mat():
    m = bpy.data.materials.new("M_contact_shadow"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0, 0, 0, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = 'SUBTRACT'
    vm.inputs[1].default_value = (0.5, 0.5, 0); ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.5
    mr.inputs[3].default_value = 0.5; mr.inputs[4].default_value = 0.0
    nt.links.new(tc.outputs["UV"], vm.inputs[0]); nt.links.new(vm.outputs[0], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Alpha"])
    return m

CH = {}
def character(who):
    if who in CH: return CH[who]
    global M_SHADOW
    M_SHADOW = M_SHADOW or shadow_mat()
    d = os.path.join(LIB, "characters", who); cd = json.load(open(os.path.join(d, "char.json"), encoding="utf-8"))
    root = bpy.data.objects.new("CHR_" + who, None); C_CHR.objects.link(root); root.location = (0, 2.6, -20)
    body = bpy.data.objects.new(who + "_body", None); C_CHR.objects.link(body); body.parent = root
    nz, nw = cd["neck_z"], cd["neck_w"]
    poses = {}
    for name, m in cd["poses"].items():
        h = nw / m["neck_w"] * m["size"]; sc = h / m["size"]
        mat, _ = img_mat(f"M_{who}_{name}", os.path.join(d, "poses", name + ".png"), fade=0.16 if cd["kind"] == "seated" else 0.0)
        o = plane(f"{who}_{name}", h, h, mat, C_CHR,
                  loc=((m["size"] / 2 - m["neck_x"]) * sc, 0, nz + (m["neck_y"] - m["size"] / 2) * sc), parent=body)
        o.scale = TINY; hide_from(o, 1); poses[name] = o
    if cd["kind"] == "standing":
        m = cd["poses"][next(iter(cd["poses"]))]; sc = nw / m["neck_w"]
        feet = nz - (m["bottom"] - m["neck_y"]) * sc
        plane(who + "_shadow", nw * 7, 0.35, M_SHADOW, C_CHR, (0, 0.08, feet + 0.03), root).rotation_euler = (math.radians(80), 0, 0)
    head = bpy.data.objects.new(who + "_head", None); C_CHR.objects.link(head); head.parent = body
    head.location = (0, -0.03, nz - 0.07)
    squash = bpy.data.objects.new(who + "_squash", None); C_CHR.objects.link(squash); squash.parent = head
    faces = {}
    for name, m in cd["faces"].items():
        sc = cd["head_w"] / (m["head_x1"] - m["head_x0"]); h = m["size"] * sc; hc = (m["head_x0"] + m["head_x1"]) / 2
        mat, _ = img_mat(f"M_{who}_face_{name}", os.path.join(d, "faces", name + ".png"))
        o = plane(f"{who}_face_{name}", h, h, mat, C_CHR, loc=((m["size"] / 2 - hc) * sc, -0.001, (m["chin"] - m["size"] / 2) * sc), parent=squash)
        o.scale = TINY; hide_from(o, 1); faces[name] = o
    ch = dict(who=who, cd=cd, root=root, body=body, head=head, squash=squash, poses=poses, faces=faces,
              pose_ev=[], face_ev=[], segs=[])
    CH[who] = ch; return ch

def visibility_from_events(objs, events, segs):
    """events: (frame, name) sorted; segs: visible frame ranges of the character. Each object shows while
    it is the current one AND the character is on screen."""
    events = sorted(events, key=lambda e: e[0])
    for name, o in objs.items():
        on = []
        for i, (f, n) in enumerate(events):
            if n != name: continue
            fe = events[i + 1][0] - 1 if i + 1 < len(events) else END
            for a, b in segs:
                lo, hi = max(a, f), min(b, fe)
                if lo <= hi: on.append((lo, hi))
        for a, b in on:
            vis(o, a, b)

BLINKABLE = {"neutral", "happy", "worried", "confused", "angry", "talk_a", "talk_b", "side_eye"}
def finish_characters():
    for ch in CH.values():
        segs = sorted((s[0], s[1]) for s in ch["segs"])
        # character placement per shot
        r = ch["root"]; OFF = (0, 2.6, -20)
        key(r, "location", 1, OFF)
        ss = sorted(ch["segs"])
        for i, (f0, f1, loc, flip) in enumerate(ss):
            sx = (-1 if flip else 1, 1, 1)
            if f0 > 1 and not (i and ss[i - 1][1] == f0 - 1): key(r, "location", f0 - 1, OFF)
            key(r, "location", f0, loc); key(r, "location", f1, loc)
            key(r, "scale", f0, sx); key(r, "scale", f1, sx)
            if not (i + 1 < len(ss) and ss[i + 1][0] == f1 + 1): key(r, "location", f1 + 1, OFF)
        # blinks: every 2.2-4 s while a blinkable face is on
        fe = sorted(ch["face_ev"], key=lambda e: e[0])
        if "blink" in ch["faces"]:
            add = []
            for a, b in segs:
                f = a + rnd.randint(20, 50)
                while f + 5 < b:
                    cur = [n for t, n in fe if t <= f]
                    cur = cur[-1] if cur else None
                    nxt = [t for t, n in fe if f - 3 < t <= f + 6]
                    if cur in BLINKABLE and not nxt:
                        add += [(f, "blink"), (f + 4, cur)]
                    f += rnd.randint(66, 120)
            fe = sorted(fe + add, key=lambda e: e[0])
        visibility_from_events(ch["faces"], fe, segs)
        visibility_from_events(ch["poses"], ch["pose_ev"], segs)
        # squash-and-settle on every expression or pose change (life), nods on stressed words, breathing
        sq = ch["squash"]; key(sq, "scale", 1, (1, 1, 1))
        changes = sorted({t for t, n in ch["face_ev"] + ch["pose_ev"] if n != "blink"})
        for t in changes:
            if not any(a <= t <= b for a, b in segs) or any(a == t for a, b in segs): continue
            key(sq, "scale", t - 1, (1, 1, 1)); key(sq, "scale", t + 2, (1.05, 1, 0.94)); key(sq, "scale", t + 6, (0.98, 1, 1.03))
            key(sq, "scale", t + 10, (1, 1, 1))
        h = ch["head"]; base = tuple(h.location); key(h, "rotation_euler", 1, (0, 0, 0))
        for i, t in enumerate(F(x) for x in TL["stress"]):
            if any(a + 3 < t < b - 10 for a, b in segs) and not any(abs(t - c) < 8 for c in changes):
                tilt = 4 if i % 2 else -4
                key(h, "rotation_euler", t - 2, (0, 0, 0)); key(h, "rotation_euler", t + 3, (0, math.radians(tilt), 0))
                key(h, "rotation_euler", t + 11, (0, 0, 0))
                key(h, "location", t - 2, base); key(h, "location", t + 3, (base[0], base[1], base[2] - 0.02)); key(h, "location", t + 11, base)
        b = ch["body"]
        for a, e in segs:
            f = a
            while f < e:
                key(b, "scale", f, (1, 1, 1)); key(b, "scale", min(f + 36, e), (1.0, 1, 1.012)); f += 72

# ---------------- props ----------------
PCOUNT = [0]
def prop(shot, it):
    PCOUNT[0] += 1; n = it["name"]
    png = it.get("png", n + ".png")
    path = find_png(png, "props")
    m, img = img_mat("M_prop_" + png, path)
    h = it.get("h", 0.6)
    if it.get("on") == "screen":
        loc = px(*it.get("screen_px", (540, 760)), PD - 0.08)
    else:
        d = it.get("d", 2.35); loc = Vector((it.get("x", 0), d, CAMZ + it.get("z", 0) * d / 2.2))
    o = plane(f"PRP_{n}_{PCOUNT[0]}", h * img.size[0] / img.size[1], h, m, C_PRP, loc=(0, 0, 0))
    o.location = loc
    f0, f1 = F(it["t"]), F(it["t_end"]); s = it.get("s", 1.0); s3 = (s, s, s)
    anim = it.get("anim", "pop")
    if anim == "drop":
        key(o, "location", f0, loc + Vector((0, 0, 0.7))); key(o, "location", f0 + 7, loc - Vector((0, 0, 0.03)))
        key(o, "location", f0 + 11, loc); show(o, f0, f1, s3)
    elif anim in ("slide_left", "slide_right"):
        dx = 1.4 if anim == "slide_left" else -1.4
        key(o, "location", f0, loc + Vector((dx, 0, 0))); key(o, "location", f0 + 8, loc); show(o, f0, f1, s3)
    else:
        key(o, "location", f0, loc); show(o, f0, f1, s3, pop=6)
    if it.get("spin"):
        for f in range(f0, f1 + 1, 3): key(o, "rotation_euler", f, (math.pi / 2, math.radians(4 * math.sin(f / 6)), 0))

# ---------------- shots ----------------
for i, sh in enumerate(TL["shots"]):
    f0, f1 = sh["f0"], sh["f1"]
    so = get_set(sh["set"]); vis(so, f0, f1)
    if sh["set"] in SCREENS and sh.get("screen_on", True):
        sc, _ = SCREENS[sh["set"]]; vis(sc, f0, f1)
    acc = SETS[sh["set"]].get("accent", (1, 0.3, 0.25)); key(ACC.data, "color", f0, acc); key(ACC.data, "energy", f0, 260)
    chars = ([sh["char"]] if "char" in sh else []) + sh.get("chars", [])
    sh["_chars"] = []
    for c in chars:
        ch = character(c["who"]); pl = ch["cd"]["place"]
        d = c.get("d", pl["d"]); loc = (c.get("x", pl["x"]), d, c.get("z", pl["z"]))
        ch["segs"].append((f0, f1, loc, c.get("flip", False))); sh["_chars"].append({"d": d})
        if c.get("pose"): ch["pose_ev"].append((f0, c["pose"]))
        if c.get("face"): ch["face_ev"].append((f0, c["face"]))
    for a in sh.get("acts", []):
        who = a.get("who", chars[0]["who"] if chars else None)
        if a.get("flash"):
            fa = F(a["t"]); key(ACC.data, "energy", fa, 260); key(ACC.data, "energy", fa + 5, 700); key(ACC.data, "energy", fa + 22, 260)
        if not who: continue
        ch = character(who); fa = F(a["t"])
        if a.get("pose"): ch["pose_ev"].append((fa, a["pose"]))
        if a.get("face"): ch["face_ev"].append((fa, a["face"]))
    # optional lip flap when a character is shown speaking a line of the voice
    for c in chars:
        if c.get("talk"):
            ch = character(c["who"]); base = c.get("face", "neutral")
            for w in TL["words"]:
                if sh["t0"] <= w["s"] < sh["t1"] - 0.1:
                    a, b = F(w["s"]), F(w["e"])
                    ch["face_ev"] += [(a, "talk_a"), (max(a + 2, (a + b) // 2), "talk_b"), (b, base)]
    for j, it in enumerate(sh.get("words", [])): place_words(sh, it, f"{i}_{j}")
    for j, it in enumerate(sh.get("screen", [])): place_words(sh, dict(it, _screen=True), f"{i}_s{j}")
    for j, st in enumerate(sh.get("steps", [])):
        for k2, x in enumerate(st["items"]):
            place_words(sh, dict(st, _screen=st.get("pos") == "screen"), f"{i}_st{j}_{k2}", F(x["t"]), F(x["t_end"]), x["text"])
    for it in sh.get("props", []): prop(sh, it)
    camera(sh)

finish_characters()
apply_vis()
for f, (loc, lens, yaw) in CAMK.items():
    key(cam, "location", f, loc); key(cam, "rotation_euler", f, (math.pi / 2, 0, math.radians(yaw)))
    key(cam.data, "lens", f, lens)
flush()
os.makedirs(os.path.join(EP, "build"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(EP, "build", "scene.blend"))
print("BUILD_OK", END, "frames", len(TL["shots"]), "shots")
