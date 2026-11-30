# Characters v3, exec'd inside build_v3.py (uses its helpers: cutout, disc, arc, plane, flat, k, TINY, INK, WHITE, PINK, C_CHR, A).
# A character = a stack of pose cut-outs (ChatGPT, arms and hands drawn in) that swap on cue, a head image
# (ChatGPT, blank face) sitting on the neck stub, and a face drawn in code with ten expressions.
import json as _json
POSES = _json.load(open(os.path.join(HERE, "poses.json")))   # measured by scene/measure_poses.py

def _shadow_mat():
    m = bpy.data.materials.new("M_contact_shadow"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0, 0, 0, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = 'SUBTRACT'; vm.inputs[1].default_value = (0.5, 0.5, 0)
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.5
    mr.inputs[3].default_value = 0.55; mr.inputs[4].default_value = 0.0
    nt.links.new(tc.outputs["UV"], vm.inputs[0]); nt.links.new(vm.outputs[0], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Alpha"])
    return m
M_SHADOW = _shadow_mat()
M_SWEAT = flat("M_sweat", (0.45, 0.75, 1.0), emit=0.3)
M_CHEEK = flat("M_cheek", (1.0, 0.55, 0.6))

def character(name, pose_pngs, neck_w, neck_z, head_png, HS=0.95):
    root = bpy.data.objects.new(name, None); C_CHR.objects.link(root)
    body = bpy.data.objects.new(name + "_bodyrig", None); C_CHR.objects.link(body); body.parent = root   # breathing
    poses = {}
    for png in pose_pngs:
        m = POSES[png]                       # neck_x, neck_y, torso_w (px), size (px)
        h = neck_w / m["neck_w"] * m["size"]           # plane height (m): every pose gets the same neck width
        sc = h / m["size"]
        o = cutout(f"{name}_{png[:-4]}", png, h, C_CHR, parent=body)
        # the neck-stub top sits exactly at (0, neck_z)
        o.location = ((m["size"] / 2 - m["neck_x"]) * sc, 0, neck_z + (m["neck_y"] - m["size"] / 2) * sc)
        o.scale = TINY
        poses[png[:-4]] = o
    sh = plane(name + "_shadow", neck_w * 8, 0.5, M_SHADOW, C_CHR, (0, 0.06, neck_z - 1.0), root)
    head = bpy.data.objects.new(name + "_head", None); C_CHR.objects.link(head); head.parent = body
    chin = (1150 - 627) / 1254 * HS                       # chin below the head image centre
    head.location = (0, -0.03, neck_z + chin - 0.07)
    cutout(name + "_headimg", head_png, HS, C_CHR, parent=head)
    face = bpy.data.objects.new(name + "_face", None); C_CHR.objects.link(face); face.parent = head
    face.location = (0, -0.01, (627 - 760) / 1254 * HS)
    eyes, pupils, happy = [], [], []
    for sx in (-1, 1):
        e = bpy.data.objects.new(f"{name}_eye{sx}", None); C_CHR.objects.link(e); e.parent = face; e.location = (0.12 * sx, 0, 0.06)
        disc(f"{name}_eye_line{sx}", 0.082, INK, C_CHR, (0, 0.002, 0), e, sz=(1, 1.12))
        disc(f"{name}_eye_white{sx}", 0.068, WHITE, C_CHR, (0, -0.002, 0), e, sz=(1, 1.12))
        pp = bpy.data.objects.new(f"{name}_pupilrig{sx}", None); C_CHR.objects.link(pp); pp.parent = e; pp.location = (0, -0.006, -0.006)
        disc(f"{name}_pupil{sx}", 0.032, INK, C_CHR, (0, 0, 0), pp)
        disc(f"{name}_glint{sx}", 0.009, WHITE, C_CHR, (0.01, -0.002, 0.012), pp)
        hp = arc(f"{name}_happyeye{sx}", 0.12, -0.045, 0.014, INK, C_CHR, (0.12 * sx, -0.004, 0.05), face)
        eyes.append(e); pupils.append(pp); happy.append(hp)
    brows = [arc(f"{name}_brow{sx}", 0.13, 0.025, 0.013, INK, C_CHR, (0.12 * sx, -0.004, 0.2), face) for sx in (-1, 1)]
    mouths = {
        "smile": arc(name + "_m_smile", 0.2, 0.07, 0.014, INK, C_CHR, (0, -0.006, -0.13), face),
        "grin": arc(name + "_m_grin", 0.28, 0.1, 0.016, INK, C_CHR, (0, -0.006, -0.12), face),
        "flat": arc(name + "_m_flat", 0.13, 0.0, 0.013, INK, C_CHR, (0, -0.006, -0.14), face),
        "frown": arc(name + "_m_frown", 0.14, -0.04, 0.013, INK, C_CHR, (0, -0.006, -0.15), face),
        "smirk": arc(name + "_m_smirk", 0.15, 0.045, 0.013, INK, C_CHR, (0.04, -0.006, -0.13), face),
    }
    mouths["smirk"].rotation_euler = (0, math.radians(-14), 0)
    for kk, r, sy in (("open", 0.07, 1.1), ("shout", 0.1, 1.25)):
        om = bpy.data.objects.new(f"{name}_m_{kk}", None); C_CHR.objects.link(om); om.parent = face; om.location = (0, -0.006, -0.155)
        disc(f"{name}_m_{kk}_line", r, INK, C_CHR, (0, 0, 0), om, sz=(1, sy))
        disc(f"{name}_m_{kk}_tongue", r * 0.58, PINK, C_CHR, (0, -0.003, -r * 0.45), om, sz=(1, 0.55))
        mouths[kk] = om
    sweat = disc(name + "_sweat", 0.035, M_SWEAT, C_CHR, (0.27, -0.012, 0.16), face, sz=(0.8, 1.3))
    cheeks = [disc(f"{name}_cheek{sx}", 0.045, M_CHEEK, C_CHR, (0.2 * sx, -0.003, -0.07), face, sz=(1.3, 0.8)) for sx in (-1, 1)]
    ch = dict(root=root, body=body, head=head, eyes=eyes, pupils=pupils, happy=happy, brows=brows, mouths=mouths,
              sweat=sweat, cheeks=cheeks, poses=poses, shadow=sh, cur={})
    for o in happy + [sweat] + cheeks: o.scale = TINY
    return ch

def _step(ch, key, f, objs, which):
    """Switch which one of `objs` (dict name->obj) is visible at frame f, holding the old one until f-1."""
    old = ch["cur"].get(key)
    for nm, o in objs.items():
        if old is not None and f > 1: k(o, "scale", f - 1, (1, 1, 1) if nm == old else TINY)
        k(o, "scale", f, (1, 1, 1) if nm == which else TINY)
    ch["cur"][key] = which

def pose(ch, f, which): _step(ch, "pose", f, ch["poses"], which)

# expression -> (mouth, eyes: normal|happy, eye scale, pupil scale, brow tilt, brow lift, sweat, cheeks, look x)
EXPR = {
    "neutral":  ("flat",  "normal", 1.0, 1.0,   0, 0.00, 0, 0, 0.0),
    "happy":    ("smile", "normal", 1.0, 1.0,   0, 0.01, 0, 1, 0.0),
    "laugh":    ("shout", "happy",  1.0, 1.0,   6, 0.02, 0, 1, 0.0),
    "shock":    ("shout", "normal", 1.35, 0.6, 14, 0.05, 0, 0, 0.0),
    "worried":  ("frown", "normal", 1.05, 0.9, 18, 0.02, 1, 0, 0.0),
    "sly":      ("smirk", "normal", 0.85, 1.0, -10, -0.01, 0, 0, 0.02),
    "side_eye": ("flat",  "normal", 0.9, 1.0,  -6, 0.00, 0, 0, 0.035),
    "angry":    ("frown", "normal", 1.0, 0.9, -22, -0.02, 0, 0, 0.0),
    "confused": ("flat",  "normal", 1.1, 0.9,  12, 0.03, 0, 0, -0.02),
    "talk":     ("open",  "normal", 1.0, 1.0,   4, 0.01, 0, 0, 0.0),
    "grin":     ("grin",  "happy",  1.0, 1.0,   0, 0.02, 0, 1, 0.0),
}
def expr(ch, f, name):
    m, eyemode, es, ps, tilt, lift, sweat, cheeks, lx = EXPR[name]
    _step(ch, "mouth", f, ch["mouths"], m)
    _step(ch, "eyes", f, {"normal": ch["eyes"][0], "happy": ch["happy"][0]}, eyemode)
    _step(ch, "eyes2", f, {"normal": ch["eyes"][1], "happy": ch["happy"][1]}, eyemode)
    for e in ch["eyes"]:
        if eyemode == "normal": k(e, "scale", f, (es, 1, es * 1.0))
    for p in ch["pupils"]:
        k(p, "scale", f, (ps, ps, ps)); k(p, "location", f, (lx, -0.006, -0.006))
    for i, b in enumerate(ch["brows"]):
        sx = -1 if i == 0 else 1
        k(b, "rotation_euler", f, (0, math.radians(tilt * (-sx)), 0)); k(b, "location", f, (0.12 * sx, -0.004, 0.2 + lift))
    _step(ch, "sweat", f, {"on": ch["sweat"]}, "on" if sweat else None)
    _step(ch, "cheeks0", f, {"on": ch["cheeks"][0]}, "on" if cheeks else None)
    _step(ch, "cheeks1", f, {"on": ch["cheeks"][1]}, "on" if cheeks else None)

def blink(ch, f):
    for e in ch["eyes"]:
        s = tuple(e.scale) if e.scale[0] > 0.01 else (1, 1, 1)
        k(e, "scale", f - 1, s); k(e, "scale", f + 1, (s[0], 1, 0.08)); k(e, "scale", f + 4, s)

def alive(ch, f0, f1, nods=()):
    """Breathing for the whole range plus a small head nod on each frame in `nods`."""
    b = ch["body"]; f = f0
    while f < f1:
        k(b, "scale", f, (1, 1, 1)); k(b, "scale", min(f + 36, f1), (1.0, 1, 1.012)); f += 72
    k(b, "scale", f1, (1, 1, 1))
    h = ch["head"]; base = tuple(h.location)
    for i, n in enumerate(nods):
        if f0 + 2 < n < f1 - 8:
            tilt = 4 if i % 2 else -4
            k(h, "rotation_euler", n - 2, (0, 0, 0)); k(h, "rotation_euler", n + 3, (0, math.radians(tilt), 0))
            k(h, "rotation_euler", n + 10, (0, 0, 0))
            k(h, "location", n - 2, base); k(h, "location", n + 3, (base[0], base[1], base[2] - 0.02)); k(h, "location", n + 10, base)
