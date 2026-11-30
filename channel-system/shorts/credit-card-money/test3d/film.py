"""Who Pays for Your Free Credit Card? The whole Short, timed to audio/timeline.json.

Run from channel-system/shorts:
  blender --background --factory-startup --python credit-card-money/test3d/film.py -- stills 1.0,3.5,...   [scale%]
  blender --background --factory-startup --python credit-card-money/test3d/film.py -- sheet                  (one still per shot)
  blender --background --factory-startup --python credit-card-money/test3d/film.py -- anim <t0> <t1> [scale%]
  blender --background --factory-startup --python credit-card-money/test3d/film.py -- events                 (writes build/test3d/events.json)
Sets and props come from scene.py and board.py; this file adds the cast, the shots and the motion.
Every frame is a pure function of its time."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "board.py"), encoding="utf-8").read().split("# ------------------------------------------------------------------ frames")[0]
_argv = list(sys.argv); sys.argv = sys.argv[:sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv
exec(compile(_src, os.path.join(HERE, "board.py"), "exec"))
sys.argv = _argv
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["sheet"]
FILM = os.path.join(OUT, "film"); os.makedirs(FILM, exist_ok=True)
S.eevee.taa_render_samples = int(os.environ.get('FILM_SAMPLES', 16))
try: S.eevee.use_raytracing = os.environ.get('FILM_RT', '1') == '1'
except Exception: pass
TL = json.load(open(os.path.join(EP, "audio", "timeline.json"), encoding="utf-8"))
DUR = TL["dur"]; LN = {l["line"]: l for l in TL["lines"]}; AS = TL["asides"]; WORDS = TL["words"]
def wt(line, sub, nth=0, end=False):
    """Time a word of a line is spoken (whisper spelling: '$100', '$98', '$158', '$160', '2025,', '22')."""
    hits = [w for w in WORDS if w["line"] == line and sub.lower() in w["w"].lower()]
    if not hits: return LN[line]["start"]
    w = hits[min(nth, len(hits) - 1)]; return w["e"] if end else w["s"]
ART = json.load(open(T("art.json"))) if os.path.exists(T("art.json")) else {}
def art(n): return T(f"art_{n}.png") if n in ART else None

# ------------------------------------------------------------------ the cast: one drawn head, painted clothes, ink limbs
for old in (YOU, BANKER, OWNER, CUST): old.root.location = PARK
FACES = ["neutral", "happy", "grin", "laugh", "confused", "shock", "worried", "side_eye", "side_eye_l", "sly", "look_down", "blink", "talk_a", "talk_b"]
class Puppet:
    def __init__(s, name, seg, torso, tw, th, hs, shoe, overlays=(), up=0.23, fore=0.22, shw=None):
        s.name = name; s.UP, s.FORE = up, fore; s.hs = hs
        s.HIP = 2 * seg + 0.035; s.SHZ = s.HIP + th * 0.82; s.NECK = s.HIP + th - 0.07; s.shw = shw if shw is not None else tw * 0.44
        s.root = empty(name + "_root"); s.body = empty(name + "_body", parent=s.root)
        quad(name + "_blob", 0.7, 0.34, BLOB, parent=s.root, loc=(0, 0, 0.012), flat=True)
        s.torso = quad(name + "_torso", tw, th, img_mat(torso, emit=0.38), parent=s.body, loc=(0, 0, s.HIP + th / 2 - 0.03))
        s.neck = empty(name + "_neck", (0, -0.014, s.NECK), s.body)
        s.cz = 0.33 * hs - 0.04                                     # head circle centre above the neck
        s.faces = {f: quad(f"{name}_f_{f}", hs, hs, img_mat(T(f"head_{f}.png"), emit=0.55), parent=s.neck, loc=(0, 0, s.cz + 0.1 * hs)) for f in FACES}
        for i, (tex, wfrac, dx, dz, tilt) in enumerate(overlays):  # hat, hair, glasses, moustache: width as a share of the head picture
            if not tex: continue
            asp = ART.get(os.path.basename(tex)[4:-4], 1.0); w = wfrac * hs
            q = quad(f"{name}_ov_{i}", w, w / asp, img_mat(tex, emit=0.4), parent=s.neck, loc=(dx * hs, -0.004 - 0.002 * i, s.cz + dz * hs))
            q.rotation_euler = (0, R(tilt), 0)
        s.j = {}
        for side, sx in (("l", -1), ("r", 1)):
            sh = empty(f"{name}_sh_{side}", (sx * s.shw, -0.007, s.SHZ), s.body)
            quad(f"{name}_up_{side}", 0.14, up + 0.05, img_mat(T("limb_ink.png"), emit=0.05), parent=sh, origin="top", loc=(0, 0, 0.03))
            el = empty(f"{name}_el_{side}", (0, -0.001, -up), sh)
            quad(f"{name}_fore_{side}", 0.14, fore + 0.05, img_mat(T("limb_ink.png"), emit=0.05), parent=el, origin="top", loc=(0, 0, 0.03))
            quad(f"{name}_hand_{side}", 0.115, 0.115, img_mat(T("hand.png"), emit=0.3), parent=el, loc=(0, -0.002, -fore - 0.02))
            hp = empty(f"{name}_hip_{side}", (sx * min(0.1, tw * 0.22), 0.006, s.HIP + 0.02), s.root)
            quad(f"{name}_thigh_{side}", 0.15, seg + 0.05, img_mat(T("limb_ink_leg.png"), emit=0.05), parent=hp, origin="top", loc=(0, 0, 0.03))
            kn = empty(f"{name}_kn_{side}", (0, 0.001, -seg), hp)
            quad(f"{name}_shin_{side}", 0.15, seg + 0.04, img_mat(T("limb_ink_leg.png"), emit=0.05), parent=kn, origin="top", loc=(0, 0, 0.03))
            quad(f"{name}_shoe_{side}", 0.19, 0.095, img_mat(shoe), parent=kn, loc=(sx * 0.03, -0.002, -seg - 0.005))
            s.j[side] = dict(sh=sh, el=el, hip=hp, kn=kn)
        s.phase = rnd.random() * 6
    def hand(s, side, pose, pos, yaw):
        sx = -1 if side == "l" else 1; a1 = R(pose["s" + side]); a2 = a1 + R(pose["e" + side])
        lx = sx * s.shw + s.UP * math.sin(a1) + (s.FORE + 0.02) * math.sin(a2)
        lz = s.SHZ - s.UP * math.cos(a1) - (s.FORE + 0.02) * math.cos(a2) + pose.get("bob", 0)
        return Vector((pos[0] + lx * math.cos(yaw), pos[1] + lx * math.sin(yaw), pos[2] + lz))

def tx(a, fallback): return a or T(fallback)
HERO_P = Puppet("hero", 0.17, tx(art("hero_torso"), "torso_vest.png"), 0.43, 0.455, 0.74, T("shoe_white.png"),
                [(art("hero_beanie"), 0.72, 0.0, 0.44, -4)])
BANK_P = Puppet("bank", 0.27, tx(art("banker_torso"), "torso_suit.png"), 0.34, 0.55, 0.66, T("shoe_black.png"),
                [(art("banker_hat"), 0.64, 0.02, 0.55, -7), (art("banker_mustache"), 0.5, 0.0, -0.2, 0), (art("banker_monocle"), 0.3, 0.15, -0.14, 0)], up=0.27, fore=0.26)
OWN_P = Puppet("own", 0.11, tx(art("owner_torso"), "torso_apron.png"), 0.5, 0.525, 0.74, T("shoe_brown.png"),
               [(art("owner_hair"), 0.9, 0.0, 0.2, 0), (art("owner_glasses"), 0.78, 0.0, -0.2, 0)], up=0.2, fore=0.2)
CUS_P = Puppet("cus", 0.18, tx(art("customer_torso"), "torso_hoodie.png"), 0.42, 0.455, 0.7, T("shoe_white.png"),
               [(art("customer_cap"), 0.82, 0.0, 0.43, 0)])
CAST = (HERO_P, BANK_P, OWN_P, CUS_P)
OWN_STEP = 0.42                                                      # the shop owner stands on a hidden box behind her counter

REST = dict(sl=-8, el=-6, sr=8, er=6, tilt=0, lean=0, bob=0, hl=0, hr=0, liftl=0, liftr=0, sq=1.0)
def P(**kw): d = dict(REST); d.update(kw); return d
INS = []                                                             # a second angle cut into a shot: the action goes on, only the camera changes
def ins(t0, t1, cam, fstop=None): INS.append((t0, t1, cam, fstop))
def cam_at(s, t):
    for a, b, cm, fs in INS:
        if a <= t < b: return track([(k[0], k[1]) for k in cm], t), track([(k[0], k[2]) for k in cm], t), track([(k[0], k[3]) for k in cm], t), fs or s["fstop"]
    if s["camfn"]: return (*s["camfn"](t), s["fstop"])
    cm = s["cam"]; return track([(a, b) for a, b, c, d in cm], t), track([(a, c) for a, b, c, d in cm], t), track([(a, d) for a, b, c, d in cm], t), s["fstop"]
def all_cuts(shots):
    cs = [round(s["t0"], 3) for s in shots[1:]]
    for a, b, *_ in INS:
        for x in (a, b):
            if all(abs(x - c) > 0.08 for c in cs) and 0.08 < x < DUR - 0.08: cs.append(round(x, 3))
    return sorted(cs)

# ------------------------------------------------------------------ more things that move
# painted dressing for the street, used when the pictures exist: a night sky, a far skyline, shop fronts over the plain boxes
def dress(n, name, w, loc, emit=0.35, rz=0.0):
    if not art(name): return None
    q = quad(n, w, w / ART.get(name, 1.0), img_mat(art(name), emit=emit), loc=loc); q.rotation_euler = (0, 0, rz); return q
dress("st_night_a", "sky_night", 110, (XS, 51.8, 26), emit=0.9); dress("st_night_b", "sky_night", 110, (XS, -15.8, 26), emit=0.9)
dress("st_skyline_a", "skyline", 80, (XS, 46, 12), emit=0.5); dress("st_skyline_b", "skyline", 80, (XS, -13, 10), emit=0.5)
for _sx in (-1, 1):
    for _i in range(7):
        dress(f"st_front_{_sx}_{_i}", f"shop_front_{(_i + (0 if _sx < 0 else 3)) % 6 + 1}", 5.0, (XS + _sx * 4.9, -6 + _i * 5.2, 2.5), emit=0.55, rz=R(90) * -_sx)
JACKET = bpy.data.objects["jacket"]; JSTAND = [bpy.data.objects["jacket_stand"], bpy.data.objects["jacket_base"]]
KBILL = bpy.data.objects["k_bill"]; KPAGE = bpy.data.objects["k_page"]; HINGE = bpy.data.objects["v_hinge"]; VWHEEL = bpy.data.objects["v_door_wheel"]
VSPOKES = [bpy.data.objects[f"v_door_sp_{i}"] for i in range(3)]
TRICKLE = [bpy.data.objects[f"v_trickle_{i}"] for i in range(6)]
FLOOD = [(o, o.location.copy(), rr.uniform(1.6, 2.6), rr.random() * 3.4) for o in bpy.data.objects if o.name.startswith("v_flood")]
PAGES = [KPAGE] + [quad(f"k_page_{i}", 0.56, 0.5, img_mat(T("calendar.png")), loc=PARK) for i in range(2)]
TAG100 = text3d("price_tag_100", "$100", 0.06, mat("M_tag100", (0.1, 0.1, 0.16), 0.5), PARK)
NEON158 = text3d("neon_158", "$158 BILLION", 0.95, mat("M_n158", (1, 0.8, 0.2), 0.3, emit=7, emit_col=(1.0, 0.72, 0.15)), PARK, extrude=0.04)
box("neon_158_board", (9.4, 0.3, 2.0), (XS, 31.6, 9.0), M_DARK)
NEON160 = text3d("neon_160", "$160\nBILLION", 0.5, mat("M_n160", (1, 0.8, 0.2), 0.3, emit=6, emit_col=(1.0, 0.75, 0.2)), PARK, extrude=0.03)
NEON160.data.align_x = 'CENTER'; NEON160.data.space_line = 0.85
TXT22 = text3d("txt_22", "+22%", 0.2, mat("M_t22", (0.85, 0.08, 0.1), 0.5, emit=1.2, emit_col=(1.0, 0.1, 0.12)), PARK)
SMALLBILL = quad("small_bill", 0.3, 0.4, img_mat(T("paper_bill.png"), emit=0.25), loc=PARK)
GUNQ = quad("gun_art", 0.2, 0.2 / ART.get("price_gun", 1.3), img_mat(art("price_gun"), emit=0.3), loc=PARK) if art("price_gun") else GUN
RIVER = []
for i in range(110):
    lane = rr.uniform(-2.6, 2.6); src = -1 if i % 2 else 1
    q = bill(f"river_{i}", rr.uniform(0.4, 0.58), PARK, "run", flip=rr.random() < 0.5)
    RIVER.append((q, lane, src, rr.uniform(2.6, 4.2), rr.random() * 40, rr.random() * 6))
for q in RUNNERS: q.location = PARK
for _o in bpy.data.objects:
    if _o.name.startswith("rack_fg"): _o.location.y -= 40
EXTRACOINS = [coin(f"xcoin_{i}", PARK) for i in range(6)]

def river(t, t0):
    """Bills leave the shop doors and run down the road to the bank."""
    for q, lane, src, sp, ph, wob in RIVER:
        y = -6 + ((t - t0 + 12) * sp + ph) % 36
        k = sm((y + 6) / 9)                                           # from a doorway on the pavement into the road
        x = XS + (src * 4.6) * (1 - k) + lane * k
        if y > 27: x = XS + (x - XS) * max(0.12, 1 - (y - 27) / 4)   # funnel into the bank door
        z = 0.24 + 0.16 * (1 - k) + 0.05 * abs(math.sin(t * 9 + wob)) + (0.6 * sm((y - 29.4) / 1.6) if y > 29.4 else 0)
        q.location = (x, y, z); q.rotation_euler = (0, 0.16 * math.sin(t * 9 + wob), 0)

def vault_fall(t):
    for i, o in enumerate(TRICKLE): o.location.z = 0.3 + (3.2 - ((t * 1.5 + i * 0.55) % 3.2)); o.rotation_euler = (t * 3 + i, t * 2, 0)
    for o, base, sp, ph in FLOOD:
        o.location = (base.x + 0.06 * math.sin(t * 3 + ph), base.y, 0.3 + (3.3 - ((t * sp + ph) % 3.3)))
        o.rotation_euler = (o.rotation_euler[0], math.sin(t * 4 + ph), 0) if o.type == 'MESH' and "flood_b" in o.name else (t * 4 + ph, t * 3, 0)

# ------------------------------------------------------------------ shots
f = 1 / FPS
L = {i: LN[i]["start"] for i in LN}; E = {i: LN[i]["end"] for i in LN}
A1, A2, A3, A4 = AS
T_TAP = wt(2, "tap"); T_BEEP = wt(2, "Beep"); T_98 = wt(3, "ninety"); T_158 = wt(5, "fifty"); T_PRICE = wt(5, "every"); T_WRONG = wt(6, "Wrong")
T_22 = wt(7, "twenty"); T_JACKET7 = wt(7, "jacket"); T_160 = wt(8, "sixty"); T_FLOOD = wt(8, "flood"); T_TAP9 = wt(9, "tap"); T_PAID = wt(9, "Somebody")
C = dict(s1b=wt(1, "Then") - 0.1, s1c=wt(1, "Banks") - 0.12, a1=A1["start"] - 0.1, s2a=L[2] - 0.12, s2b=wt(2, "You") - 0.1, a2=A2["start"] - 0.1,
         s3=L[3] - 0.12, s4a=L[4] - 0.12, s4b=wt(4, "That's") - 0.2, s5a=L[5] - 0.1, s5b=wt(5, "So") - 0.15, s6a=L[6] - 0.12, s6b=wt(6, "so") - 0.1,
         a3=A3["start"] - 0.1, s7a=L[7] - 0.12, s7b=wt(7, "Now") - 0.15, a4=A4["start"] - 0.08, s8=L[8] - 0.12, s9a=L[9] - 0.12, s9b=wt(9, "Next") - 0.15)
SHOTS = []
def shot(name, t0, t1, cam, cast=(), props=None, fstop=2.8, focus=None, camfn=None, dip=False):
    SHOTS.append(dict(name=name, t0=t0, t1=t1, cam=cam, cast=cast, props=props, fstop=fstop, focus=focus, camfn=camfn, dip=dip))
def who(p, pos, pose, face, walk=(), talk=(), blink=()):
    return dict(p=p, pos=pos if isinstance(pos, list) else [(0, pos)], pose=pose if isinstance(pose, list) else [(0, pose)],
                face=face if isinstance(face, list) else [(0, face)], walk=walk, talk=talk, blink=blink)

HB, BB = (-0.85, 0.9, 0), (0.5, 2.15, 0)                               # hero and banker in the bank
# --- line 1: the bank hands you a card, then pays you
def p1a(t, st):
    h = BANK_P.hand("l", *st["bank"]) if t < 1.45 else HERO_P.hand("r", *st["hero"])
    CARD.location = (h.x - (0.05 if t < 1.45 else -0.03), h.y - 0.05, h.z + 0.04); CARD.rotation_euler = (0, R(16 if t < 1.45 else -10 + 40 * sm((t - 1.5) / 0.6)), 0)
    CARD.scale = (1.25, 1.25, 1.25)
shot("1a card", 0, C["s1b"], [(0, (-0.75, -1.6, 0.98), (-0.36, 1.5, 0.95), 30), (2.0, (-0.5, -1.9, 0.98), (-0.2, 1.6, 0.92), 32), (C["s1b"], (-0.52, -2.0, 0.98), (-0.2, 1.6, 0.92), 32)],
     [who(HERO_P, HB, [(0, P(sr=18, er=30)), (0.9, P(sr=22, er=34, tilt=4)), (1.4, P(sr=60, er=16, lean=4)), (1.9, P(sr=36, er=92, tilt=-5)), (C["s1b"], P(sr=34, er=96, tilt=-6))],
          [(0, "neutral"), (1.0, "side_eye"), (1.7, "look_down")], blink=(0.6,)),
      who(BANK_P, BB, [(0, P(sl=-74, el=-8, sr=14, er=20, lean=-7, tilt=-3)), (1.3, P(sl=-80, el=-4, sr=14, er=20, lean=-9, tilt=-4)), (1.9, P(sl=-30, el=-60, sr=18, er=40, lean=-2))],
          [(0, "grin")], blink=(1.6,))], p1a)
def p1b(t, st):
    h = HERO_P.hand("l", *st["hero"]); CARD.location = (h.x - 0.03, h.y - 0.04, h.z + 0.05); CARD.rotation_euler = (0, R(12), 0)
    hand = HERO_P.hand("r", *st["hero"])
    for i, c in enumerate(COINS):
        t0 = C["s1b"] + 0.2 + i * 0.17; u = (t - t0) / 0.5
        if u < 0: continue
        rest = Vector((hand.x + 0.012 * ((i % 3) - 1), hand.y - 0.03, hand.z + 0.05 + 0.013 * i))
        if u >= 1: c.location = rest; continue
        p = Vector((hand.x + 1.3, hand.y + 0.6, hand.z + 0.2)).lerp(rest, u); p.z += 0.55 * 4 * u * (1 - u); c.location = p; c.rotation_euler = (u * 9 + i, u * 6, 0)
shot("1b coins", C["s1b"], C["s1c"], [(C["s1b"], (-0.4, -1.4, 0.92), (-0.82, 0.9, 0.92), 38), (C["s1c"], (-0.5, -1.15, 0.92), (-0.84, 0.9, 0.94), 38)],
     [who(HERO_P, HB, [(C["s1b"], P(sl=-30, el=-108, sr=62, er=72)), (C["s1b"] + 0.75, P(sl=-30, el=-108, sr=64, er=74, sq=0.94)), (C["s1b"] + 0.95, P(sl=-32, el=-110, sr=64, er=74, sq=1.04, tilt=4)),
                     (C["s1c"], P(sl=-34, el=-112, sr=66, er=76, tilt=6))], [(C["s1b"], "side_eye"), (C["s1b"] + 0.7, "shock"), (C["s1b"] + 1.15, "happy")]),
      who(BANK_P, BB, P(sl=-84, el=-6, sr=14, er=20, lean=-6), "grin")], p1b, fstop=1.8)
def p1c(t, st):
    b = st["bank"][1]; k = sm((t - C["s1c"] - 0.5) / 0.5)
    SACK.location = (b[0] + 0.62 - 0.2 * k, b[1] + 0.1, 1.0 + 0.02 * math.sin(t * 5)); SACK.scale = (1.7, 1.7, 1.7)
    WHEEL.rotation_euler = (0, R(16) * math.sin(max(0, t - C["a1"] + 0.9) * 9) * math.exp(-max(0, t - C["a1"] + 0.9) * 2.4), 0)
t = C["s1c"]
shot("1c vault", C["s1c"], C["a1"], [(t, (-1.7, -0.5, 0.32), (0.3, 2.6, 1.45), 24), (t + 1.0, (-1.55, -0.8, 0.36), (0.3, 2.8, 1.6), 24), (C["a1"], (-0.35, 0.2, 1.3), (0.05, 4.0, 1.95), 30)],
     [who(HERO_P, HB, P(sl=-30, el=-108, sr=20, er=30), [(t, "happy"), (t + 0.9, "side_eye")]),
      who(BANK_P, BB, [(t, P(sl=-20, el=24, sr=30, er=-40, lean=3)), (t + 0.9, P(sl=-20, el=24, sr=22, er=-50, lean=5, tilt=5))], [(t, "grin"), (t + 0.6, "sly")])], p1c, fstop=4)
t = C["a1"]
shot("a1 catch", C["a1"], C["s2a"], [(t, (-0.55, -0.9, 1.0), (-0.86, 0.9, 0.98), 34), (C["s2a"], (-0.6, -0.75, 1.0), (-0.86, 0.9, 0.99), 34)],
     [who(HERO_P, HB, [(t, P(sl=-12, el=-20, sr=24, er=30)), (t + 0.3, P(sl=-12, el=-20, sr=28, er=118, tilt=8, lean=2))], "confused", talk=[(A1["start"], A1["end"])])], None, fstop=1.8)
# --- line 2: the shop
def p2a(t, st):
    h = HERO_P.hand("r", *st["hero"]); CARD.location = (h.x + 0.03, h.y - 0.03, h.z + 0.05); CARD.rotation_euler = (0, R(-12), 0)
t = C["s2a"]; SX = X0 - 0.42
shot("2a walk in", C["s2a"], C["s2b"], [(t, (X0 - 2.3, -2.9, 1.05), (X0 - 2.2, 0.95, 0.85), 32), (C["s2b"], (X0 - 0.5, -2.5, 1.05), (X0 - 0.1, 1.0, 0.9), 32)],
     [who(HERO_P, [(t, (X0 - 2.7, 0.95, 0)), (C["s2b"] - 0.1, (SX, 1.0, 0))], P(sl=-10, el=-25, sr=18, er=80), "neutral", walk=[(t, C["s2b"] - 0.1)]),
      who(OWN_P, (X0 + 1.2, 1.95, OWN_STEP), [(t, P(sl=20, el=70, sr=-20, er=-70)), (t + 1.0, P(sl=20, el=70, sr=150, er=20, tilt=5)), (t + 1.6, P(sl=20, el=70, sr=140, er=40, tilt=-3)), (C["s2b"], P(sl=20, el=70, sr=150, er=20))],
          [(t, "neutral"), (t + 0.8, "happy")])], p2a, fstop=3.2)
def p2b(t, st):
    tj = T_BEEP + 0.45
    if t < T_BEEP + 0.9:
        h = HERO_P.hand("r", *st["hero"]); CARD.location = (h.x + 0.03, h.y - 0.03, h.z + 0.05); CARD.rotation_euler = (0, R(-12), 0)
    M_LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0 if t >= T_BEEP else 0.0
    u = (t - T_BEEP) / 0.45
    if 0 <= u <= 1: RING.hide_render = False; RING.scale = (0.5 + 1.3 * back(u),) * 3
    if t > tj:                                                          # the jacket comes off the counter into your hand
        k = sm((t - tj) / 0.45); h = HERO_P.hand("l", *st["hero"]); a = Vector((X0 + 0.62, 1.1, 1.07)); b = Vector((h.x - 0.02, h.y - 0.06, h.z - 0.12))
        p = a.lerp(b, k); p.z += 0.25 * 4 * k * (1 - k); JACKET.location = p
t = C["s2b"]; tw = T_BEEP + 1.05
shot("2b tap", C["s2b"], C["a2"], [(t, (X0 - 0.1, -2.2, 1.08), (X0 + 0.1, 1.0, 0.98), 27), (T_BEEP, (X0 - 0.1, -1.9, 1.08), (X0 + 0.1, 1.0, 1.0), 28), (C["a2"], (X0 - 0.2, -2.0, 1.08), (X0 - 0.05, 1.0, 0.98), 28)],
     [who(HERO_P, [(t, (SX, 1.0, 0)), (tw, (SX, 1.0, 0)), (C["a2"] + 0.6, (X0 - 2.4, 0.9, 0))],
          [(t, P(sl=-10, el=-25, sr=18, er=80)), (T_TAP + 0.1, P(sl=-8, el=-10, sr=104, er=14, lean=5, tilt=-3)), (T_BEEP + 0.4, P(sl=-8, el=-10, sr=100, er=18, lean=4)),
           (T_BEEP + 0.9, P(sl=-70, el=-40, sr=20, er=60, tilt=4)), (C["a2"], P(sl=-60, el=-50, sr=14, er=30))],
          [(t, "neutral"), (T_BEEP + 0.15, "happy")], walk=[(tw, C["a2"] + 1)]),
      who(OWN_P, (X0 + 1.2, 1.95, OWN_STEP), [(t, P(sl=20, el=70, sr=-20, er=-70)), (T_BEEP + 0.5, P(sl=-80, el=-20, sr=18, er=70, lean=-4)), (T_BEEP + 1.0, P(sl=-40, el=-95, sr=40, er=95, tilt=4))],
          [(t, "happy"), (T_BEEP + 0.2, "grin")])], p2b, fstop=3.2)
def pa2(t, st):
    h = HERO_P.hand("l", *st["hero"]); JACKET.location = (h.x - 0.02, h.y - 0.06, h.z - 0.14); JACKET.scale = (1.2, 1.2, 1.2)
    h2 = HERO_P.hand("r", *st["hero"])
    for i, c in enumerate(COINS[:4]): c.location = (h2.x + 0.012 * (i % 2), h2.y - 0.03, h2.z + 0.05 + 0.013 * i)
t = C["a2"]; AP = (X0 - 2.2, 0.3, 0)
shot("a2 jacket", C["a2"], C["s3"], [(t, (X0 - 1.85, -1.5, 0.98), (X0 - 2.2, 0.3, 0.9), 34), (C["s3"], (X0 - 1.9, -1.3, 0.98), (X0 - 2.2, 0.3, 0.92), 34)],
     [who(HERO_P, AP, [(t, P(sl=-70, el=-70, sr=64, er=74)), (A2["end"], P(sl=-74, el=-74, sr=66, er=76, tilt=7, bob=0.02))], "happy", talk=[(A2["start"], A2["end"])])], pa2, fstop=2)
# --- line 3: a hundred went in, ninety-eight came out
def p3(t, st):
    AMT100.hide_render = t >= T_98; AMT98.hide_render = t < T_98
    if t >= T_98: AMT98.scale = (1 + 0.5 * max(0, 1 - (t - T_98) / 0.25),) * 3
t = C["s3"]; OP = (X0 + 1.02, 1.95, OWN_STEP)
shot("3 screen", C["s3"], C["s4a"], [(t, (X0 + 1.25, -1.1, 1.2), (X0 + 1.22, 1.5, 1.14), 32), (T_98 - 0.2, (X0 + 1.25, -0.8, 1.2), (X0 + 1.24, 1.5, 1.16), 34), (T_98 + 0.2, (X0 + 1.27, -0.5, 1.2), (X0 + 1.26, 1.5, 1.17), 36), (C["s4a"], (X0 + 1.27, -0.45, 1.2), (X0 + 1.26, 1.5, 1.17), 36)],
     [who(OWN_P, OP, [(t, P(sl=-150, er=40, sr=18)), (t + 0.5, P(sl=-140, el=-30, sr=18, er=40, tilt=4)), (t + 1.2, P(sl=20, el=70, sr=40, er=60, tilt=-6, lean=4)),
                     (T_98 + 0.05, P(sl=20, el=70, sr=40, er=60, tilt=-6, lean=6)), (T_98 + 0.3, P(sl=-150, el=-25, sr=150, er=25, tilt=3, sq=1.06)), (C["s4a"], P(sl=-152, el=-28, sr=152, er=28, tilt=-4))],
          [(t, "happy"), (t + 1.2, "side_eye"), (T_98, "shock"), (T_98 + 1.0, "worried")], blink=(t + 0.8,))], p3)
# --- line 4: two dollars slip out the back door
def bills_tiptoe(t, t0):
    for i, (tp, run) in enumerate(zip(TIP, HERO)):
        d = 0.28 * i; a = t - t0 - d
        if a < 0: tp.location = (X0 + 1.55 + 0.1 * i, 1.03, 0.9); tp.scale = (1, 0.4, 1); continue
        if a < 0.45: tp.location = (X0 + 1.55 + 0.1 * i - 0.25 * sm(a / 0.45), 1.02, 0.9 + 0.06 * sm(a / 0.45) + 0.1 * math.sin(math.pi * a / 0.45)); tp.scale = (1, 0.4 + 0.6 * sm(a / 0.3), 1); continue
        a -= 0.45
        if a < 1.15:
            x = X0 + 1.3 + 0.1 * i + 0.72 * (a / 1.15); tp.location = (x, 1.02, 0.945 + 0.02 * abs(math.sin(a * 14))); tp.rotation_euler = (0, 0.12 * math.sin(a * 14), 0); tp.scale = (-1, 1, 1); continue
        a -= 1.15; tp.location = PARK
        if a < 0.4:
            u = a / 0.4; p = Vector((X0 + 2.05, 1.05, 0.95)).lerp(Vector((X0 + 2.3, 1.5, 0.1)), u); p.z += 0.3 * 4 * u * (1 - u)
        else:
            u = min(1, (a - 0.4) / 0.9); p = Vector((X0 + 2.3, 1.5, 0.1)).lerp(Vector((X0 + 2.55, 3.3, 0.1)), u); p.z += 0.03 * abs(math.sin(a * 16))
        run.location = p; run.scale = (0.42, 0.42, 0.42); run.rotation_euler = (0, 0.15 * math.sin(a * 16), 0)
t = C["s4a"]
shot("4a escape", C["s4a"], C["s4b"], [(t, (X0 + 0.8, -0.1, 1.04), (X0 + 1.45, 1.1, 0.99), 42), (t + 1.7, (X0 + 1.4, -0.1, 1.04), (X0 + 2.0, 1.1, 0.99), 42), (t + 2.3, (X0 + 1.7, 0.2, 0.7), (X0 + 2.4, 2.2, 0.4), 36), (C["s4b"], (X0 + 2.45, 2.75, 0.8), (X0 + 2.55, 3.5, 0.75), 36)],
     [who(OWN_P, (X0 + 0.55, 1.95, OWN_STEP), P(sl=-150, el=-25, sr=150, er=25), "worried")], lambda t, st: bills_tiptoe(t, C["s4a"] + 0.15), fstop=3.2, dip=True)
def cam4b(t):
    u = (t - C["s4b"]) / (C["s5a"] - C["s4b"]); by = 5.5 + 3.6 * (t - C["s4b"]); ang = R(55 + 150 * sm(u)); r = 3.0 + 1.2 * sm(u)
    loc = (XS + 0.8 + r * math.sin(ang) * 0.75, by + r * math.cos(ang), 0.42 + 0.5 * sm(u))
    tgt = Vector((XS + 0.8, by, 0.32)).lerp(Vector((XS, 31, 3.6)), sm((u - 0.5) / 0.5) * 0.75)
    return loc, tuple(tgt), 26
def p4b(t, st):
    by = 5.5 + 3.6 * (t - C["s4b"]); river(t, C["s4b"])
    for i, h in enumerate(HERO):
        h.location = (XS + 0.5 + 0.7 * i, by - 0.5 * i, 0.27 + 0.06 * abs(math.sin(t * 10 + i))); h.rotation_euler = (0, 0.18 * math.sin(t * 10 + i), 0); h.scale = (1.15, 1.15, 1.15)
shot("4b street", C["s4b"], C["s5a"], [], [], p4b, fstop=4, camfn=cam4b)
# --- line 5: they are not alone
def p5a(t, st):
    river(t, C["s4b"]); k = (t - T_158) / 0.3
    NEON158.location = (XS, 31.38, 9.0); NEON158.rotation_euler = (R(90), 0, 0)
    NEON158.scale = (0.001,) * 3 if k < 0 else ((back(min(1, k)) * (1 if (t - T_158 > 0.5 or int(t * 30) % 3) else 0.6),) * 3)
t = C["s5a"]; by5 = 5.5 + 3.6 * (C["s5a"] - C["s4b"])
shot("5a river", C["s5a"], C["s5b"], [(t, cam4b(C["s5a"] - f)[0], cam4b(C["s5a"] - f)[1], 26), (T_158 - 0.2, (XS + 0.4, by5 - 3, 3.2), (XS, 31, 6.4), 26), (C["s5b"], (XS, by5, 4.6), (XS, 31, 7.4), 30)],
     [], p5a, fstop=5.6, dip=True)
def p5b(t, st):
    tc = T_PRICE; TAG.location = (X0 + 0.64, 1.06, 1.45); TAG.rotation_euler = (0, R(-6), 0); TAG.scale = (1.7, 1, 1.7)
    for o, on in ((TAG100, t < tc), (TAGTXT, t >= tc)):
        o.location = (X0 + 0.64, 1.045, 1.45) if on else PARK; o.rotation_euler = (R(90), R(-6), 0); o.scale = (1.9, 1.9, 1.9)
    TAGTXT.scale = (1.9 * (1 + 0.6 * max(0, 1 - (t - tc) / 0.25)),) * 3 if t >= tc else (1.9, 1.9, 1.9)
    h = OWN_P.hand("l", *st["own"]); GUNQ.location = (h.x - 0.06, h.y - 0.05, h.z + 0.02); GUNQ.scale = (1.3, 1.3, 1.3)
t = C["s5b"]
shot("5b price", C["s5b"], C["s6a"], [(t, (X0 + 0.75, -0.8, 1.1), (X0 + 0.92, 1.4, 1.08), 40), (T_PRICE, (X0 + 0.77, -0.55, 1.1), (X0 + 0.92, 1.4, 1.08), 42), (C["s6a"], (X0 + 0.77, -0.5, 1.1), (X0 + 0.92, 1.4, 1.08), 42)],
     [who(OWN_P, (X0 + 1.15, 1.95, OWN_STEP), [(t, P(sl=-40, el=-60, sr=20, er=60)), (T_PRICE - 0.15, P(sl=-66, el=-34, sr=20, er=60, lean=-5)), (T_PRICE, P(sl=-76, el=-22, sr=20, er=60, lean=-8, sq=0.95)), (T_PRICE + 0.25, P(sl=-60, el=-44, sr=20, er=60, tilt=6))],
          [(t, "worried"), (T_PRICE - 0.3, "side_eye_l"), (T_PRICE + 0.1, "sly")])], p5b)
# --- line 6: a few cents back
HS, BS = (XS - 1.15, 28.0, 0), (XS + 0.9, 31.2, 0.6)
def toss(t, st, t0):
    b = HERO_P.hand("r", *st["hero"]); a = BANK_P.hand("l", *st["bank"]) if "bank" in st else b
    for i, c in enumerate(EXTRACOINS):
        u = (t - t0 - 0.22 * i) / 0.6
        if u < 0: c.location = (a.x, a.y - 0.03, a.z + 0.05 + 0.013 * i); continue
        rest = Vector((b.x + 0.012 * ((i % 3) - 1), b.y - 0.03, b.z + 0.05 + 0.013 * i))
        if u >= 1: c.location = rest; continue
        p = a.lerp(rest, u); p.z += 1.1 * 4 * u * (1 - u); c.location = p; c.rotation_euler = (u * 9, u * 5, 0)
def p6(t, st): river(t, C["s4b"]); toss(t, st, C["s6a"] + 0.45)
t = C["s6a"]
shot("6a points", C["s6a"], C["s6b"], [(t, (XS - 2.0, 24.9, 0.95), (XS + 0.1, 31, 1.9), 26), (C["s6b"], (XS - 1.9, 25.4, 0.95), (XS + 0.1, 31, 1.85), 27)],
     [who(HERO_P, HS, [(t, P(sr=20, er=30)), (t + 0.5, P(sl=-20, el=-40, sr=70, er=70, tilt=5)), (C["s6b"], P(sl=-20, el=-40, sr=70, er=72, tilt=6, bob=0.02))], [(t, "neutral"), (t + 1.1, "happy")]),
      who(BANK_P, BS, [(t, P(sl=26, el=84, sr=-20, er=-70)), (t + 0.45, P(sl=-100, el=-10, sr=20, er=70, lean=-6)), (t + 1.5, P(sl=-80, el=-30, sr=20, er=70, lean=-4)), (C["s6b"], P(sl=26, el=84, sr=-26, er=-84))], "grin")], p6, fstop=4)
t = C["s6b"]; BFACE = (BS[0], BS[1], BS[2] + BANK_P.NECK + BANK_P.cz)
shot("6b wrong", C["s6b"], C["a3"], [(t, (XS - 1.6, 25.6, 1.0), (XS - 1.15, 28, 0.95), 36), (T_WRONG - 0.12, (XS - 1.55, 25.9, 1.0), (XS - 1.15, 28, 0.96), 37), (T_WRONG + 0.12, (XS - 0.6, 27.4, 1.3), BFACE, 52), (C["a3"], (XS - 0.55, 27.6, 1.32), BFACE, 56)],
     [who(HERO_P, HS, [(t, P(sl=-20, el=-40, sr=70, er=72, tilt=6)), (t + 0.9, P(sl=-150, el=-20, sr=70, er=72, tilt=-5, bob=0.03))], [(t, "happy"), (t + 0.8, "grin")]),
      who(BANK_P, BS, P(sl=26, el=84, sr=-26, er=-84, tilt=5), [(t, "grin"), (T_WRONG - 0.1, "sly")])], lambda t, st: (river(t, C["s4b"]), toss(t, st, -9)), fstop=2.8)
t = C["a3"]
shot("a3 points", C["a3"], C["s7a"], [(t, (XS - 1.5, 26.0, 1.0), (XS - 1.15, 28, 0.98), 36), (C["s7a"], (XS - 1.47, 26.15, 1.0), (XS - 1.15, 28, 0.99), 36)],
     [who(HERO_P, HS, [(t, P(sl=-20, el=-40, sr=74, er=80, tilt=6)), (A3["end"], P(sl=-20, el=-40, sr=80, er=84, tilt=-4, bob=0.02))], "grin", talk=[(A3["start"], A3["end"])])],
     lambda t, st: (river(t, C["s4b"]), toss(t, st, -9)), fstop=2, dip=True)
# --- line 7: one month you don't pay the full bill
HK = (XK - 0.78, 0.42, 0)
def p7a(t, st):
    k = sm((t - wt(7, "don't")) / 0.4); SMALLBILL.location = (XK + 0.1 + 0.45 * k, 0.8, 0.96); SMALLBILL.rotation_euler = (R(-12), 0, R(-18 * k)); KBILL.scale = (0.001,) * 3
    KPAGE.location = (XK + 0.55, 2.9, 2.25); KPAGE.rotation_euler = (0, 0, 0); KPAGE.scale = (1.1, 1.1, 1.1)
t = C["s7a"]
shot("7a kitchen", C["s7a"], C["s7b"], [(t, (XK - 0.8, -1.35, 1.1), (XK - 0.52, 0.8, 0.98), 28), (C["s7b"], (XK - 0.62, -1.2, 1.08), (XK - 0.42, 0.8, 1.0), 28)],
     [who(HERO_P, HK, [(t, P(sr=60, er=30, lean=4)), (wt(7, "don't"), P(sr=64, er=24, lean=6)), (wt(7, "don't") + 0.4, P(sr=96, er=6, lean=8)), (C["s7b"], P(sl=-20, el=-100, sr=20, er=100, lean=-4, tilt=5))],
          [(t, "look_down"), (wt(7, "don't") + 0.3, "side_eye"), (wt(7, "full"), "happy")])], p7a, fstop=3.2)
GROW = [(C["s7b"] + 0.2, 0.4), (T_22 - 0.5, 0.7), (T_22 + 0.1, 1.0), (T_JACKET7 - 0.5, 1.22)]
def p7b(t, st):
    sc = 0.25; pop = 0
    for tg, v in GROW:
        if t >= tg: sc = v; pop = max(0, 1 - (t - tg) / 0.22)
    sc *= 1 + 0.18 * pop; SMALLBILL.location = PARK
    KBILL.scale = (sc, sc, sc); KBILL.location = (XK + 0.42, 0.86, 0.76 + 0.55 * sc); KBILL.rotation_euler = (0, R(3 * math.sin(t * 3)), 0)
    if t >= T_22 - 0.05:
        TXT22.location = (XK + 0.42, 0.83, 0.76 + 0.55 * sc - 0.03 * sc); TXT22.rotation_euler = (R(90), R(-8), 0); TXT22.scale = (1.35 * sc * (1 + 0.6 * max(0, 1 - (t - T_22) / 0.25)),) * 3
    for i, pg in enumerate(PAGES):                                     # a calendar page tears off with every jump
        tg = GROW[i][0] if i < len(GROW) else 99; a = t - tg
        if a < 0 or a > 1.2: pg.location = (XK + 0.55, 2.9, 2.25) if (i == 0 and a < 0) else PARK; pg.rotation_euler = (0, 0, 0); continue
        pg.location = (XK + 0.55 + 0.9 * a, 2.6 - 1.6 * a, 2.2 - 1.6 * a * a + 0.5 * a); pg.rotation_euler = (a * 3, a * 4, a * 2); pg.scale = (1, 1, 1)
t = C["s7b"]
shot("7b interest", C["s7b"], C["a4"], [(t, (XK - 0.62, -1.2, 1.08), (XK - 0.42, 0.8, 1.0), 28), (T_22, (XK - 0.1, -1.6, 1.15), (XK - 0.08, 0.9, 1.2), 25), (T_JACKET7 - 0.15, (XK - 0.08, -1.6, 1.15), (XK - 0.05, 0.9, 1.25), 25), (T_JACKET7 + 0.2, (XK + 0.9, -1.5, 1.1), (XK + 1.2, 1.1, 1.0), 34), (C["a4"], (XK + 0.95, -1.4, 1.1), (XK + 1.25, 1.1, 1.0), 34)],
     [who(HERO_P, HK, [(t, P(sl=-20, el=-100, sr=20, er=100, lean=-4)), (GROW[1][0] + 0.1, P(sl=-40, el=-90, sr=40, er=90, lean=-8, tilt=-4)), (GROW[2][0] + 0.15, P(sl=-150, el=-20, sr=150, er=20, lean=-12, sq=1.05)), (C["a4"], P(sl=-152, el=-22, sr=152, er=22, lean=-12))],
          [(t, "happy"), (GROW[0][0], "side_eye"), (GROW[1][0], "worried"), (GROW[2][0], "shock")])], p7b, fstop=3.2)
t = C["a4"]
def pa4(t, st): p7b(C["a4"] - f, st)
shot("a4 jacket", C["a4"], C["s8"], [(t, (XK - 0.6, -1.3, 1.0), (XK - 0.78, 0.42, 0.98), 34), (C["s8"], (XK - 0.62, -1.15, 1.0), (XK - 0.78, 0.42, 0.99), 34)],
     [who(HERO_P, HK, P(sl=-150, el=-22, sr=96, er=10, lean=-6, tilt=6), "shock", talk=[(A4["start"], A4["end"])])], pa4, fstop=2, dip=True)
# --- line 8: the vault opens
T_OPEN = C["s8"] + 0.55
def p8(t, st):
    k = 1 - (1 - min(1, max(0, (t - T_OPEN - 0.7) / 1.5))) ** 3; HINGE.rotation_euler = (0, 0, R(-112 * k))
    spin = R(-420) * sm((t - T_OPEN) / 0.8); VWHEEL.rotation_euler = (R(90), spin, 0)
    for i, sp in enumerate(VSPOKES): sp.rotation_euler = (0, R(60 * i) + spin, 0)
    vault_fall(t); ks = (t - T_160) / 0.3
    NEON160.location = (XV - 0.62, 7.0, 1.55); NEON160.rotation_euler = (R(90), 0, 0); NEON160.scale = (0.001,) * 3 if ks < 0 else (1.15 * back(min(1, ks)),) * 3
t = C["s8"]
shot("8 vault", C["s8"], C["s9a"], [(t, (XV - 1.8, 0.2, 0.5), (XV - 0.55, 5.0, 1.8), 22), (T_OPEN + 2.2, (XV - 0.9, -0.4, 1.15), (XV - 0.2, 5.0, 1.9), 25), (T_FLOOD + 0.6, (XV - 0.25, 0.9, 1.45), (XV, 6.2, 2.2), 24), (C["s9a"], (XV - 0.1, 1.9, 1.55), (XV + 0.05, 6.4, 2.2), 24)],
     [who(HERO_P, (XV - 1.15, 2.2, 0), [(t, P(sr=20, er=30)), (T_OPEN + 1.2, P(sl=-150, el=-25, sr=150, er=25, sq=1.05, lean=-6)), (T_OPEN + 2.4, P(sl=-20, el=-30, sr=80, er=10, tilt=6))],
          [(t, "side_eye"), (T_OPEN + 0.9, "shock"), (T_OPEN + 2.6, "side_eye")]),
      who(BANK_P, (XV - 2.0, 2.8, 0), [(t, P(sl=26, el=84, sr=-26, er=-84)), (T_OPEN + 0.2, P(sl=-30, el=-90, sr=100, er=10, lean=5)), (T_OPEN + 2.0, P(sl=26, el=84, sr=-26, er=-84, tilt=5))], [(t, "sly"), (T_OPEN + 2.0, "grin")])],
     p8, fstop=5.6, dip=True)
# --- line 9: only free if you pay in full; somebody just paid
def p9a(t, st):
    h = HERO_P.hand("r", *st["hero"]); CARD.location = (h.x + 0.02, h.y - 0.04, h.z + 0.07); CARD.rotation_euler = (0, R(-8 + 6 * math.sin(t * 2)), 0); CARD.scale = (1.3, 1.3, 1.3)
t = C["s9a"]
shot("9a card", C["s9a"], C["s9b"], [(t, (X0 - 0.1, -1.6, 1.0), (SX + 0.18, 1.0, 0.95), 34), (C["s9b"], (X0 - 0.15, -1.35, 1.0), (SX + 0.18, 1.0, 0.97), 34)],
     [who(HERO_P, (SX, 1.0, 0), [(t, P(sl=-10, el=-20, sr=36, er=100, tilt=-6)), (wt(9, "only"), P(sl=-10, el=-20, sr=40, er=104, tilt=-8)), (wt(9, "full") + 0.2, P(sl=-10, el=-20, sr=30, er=60, tilt=5))],
          [(t, "look_down"), (wt(9, "if"), "side_eye"), (wt(9, "full") + 0.2, "neutral")], blink=(t + 1.2,))], p9a, fstop=2.4)
def p9b(t, st):
    h = CUS_P.hand("r", *st["cus"]); CARD2.location = (h.x + 0.03, h.y - 0.03, h.z + 0.05); CARD2.rotation_euler = (0, R(-12), 0)
    tb = T_TAP9 + 0.35; M_LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0 if t >= tb else 0.0
    u = (t - tb) / 0.45
    if 0 <= u <= 1: RING.hide_render = False; RING.scale = (0.5 + 1.3 * back(u),) * 3
    for i, pk in enumerate(PEEK):
        k = back(min(1, max(0, (t - T_PAID - 0.25 * i) / 0.35)))
        pk.location = (X0 + 1.52 + 0.17 * i, 1.0 - 0.01 * i, 0.9 + 0.085 * k); pk.rotation_euler = (0, R((8 if i else -8) * math.sin(t * 2.5 + i)), 0)
t = C["s9b"]; tb = T_TAP9 + 0.35
shot("9b again", C["s9b"], DUR + 0.2, [(t, (X0 + 0.45, -1.9, 1.1), (X0 + 0.45, 1.0, 1.0), 27), (tb + 0.1, (X0 + 0.5, -1.7, 1.1), (X0 + 0.5, 1.0, 1.0), 27), (DUR + 0.3, (X0 + 0.62, -1.5, 1.1), (X0 + 0.6, 1.0, 1.0), 27)],
     [who(CUS_P, [(t, (X0 - 1.0, 0.95, 0)), (T_TAP9 - 0.1, (SX, 1.0, 0))], [(t, P(sl=-10, el=-25, sr=18, er=80)), (T_TAP9, P(sl=-10, el=-25, sr=18, er=80)), (tb, P(sl=-8, el=-10, sr=104, er=14, lean=5)), (tb + 0.6, P(sl=-8, el=-10, sr=100, er=18, lean=4))],
          "happy", walk=[(t, T_TAP9 - 0.1)]),
      who(OWN_P, (X0 + 1.05, 1.95, OWN_STEP), [(t, P(sl=20, el=70, sr=-20, er=-70)), (tb + 0.3, P(sl=-40, el=-95, sr=40, er=95, tilt=4))], [(t, "neutral"), (tb, "happy")])], p9b, fstop=3.2)

# ------------------------------------------------------------------ second angles: no shot holds one view for more than about three seconds
ins(C["s2b"], T_BEEP + 0.5, [(C["s2b"], (X0 - 0.2, 0.2, 1.3), (X0 + 0.24, 0.98, 1.12), 46), (T_BEEP + 0.5, (X0 - 0.12, 0.32, 1.27), (X0 + 0.25, 0.98, 1.12), 50)], 2.4)      # the card on the reader
_t = wt(3, "hundred") - 0.1
ins(_t, _t + 1.0, [(_t, (X0 + 2.0, 0.25, 1.1), (X0 + 1.58, 1.17, 1.19), 44), (_t + 1.0, (X0 + 1.93, 0.4, 1.12), (X0 + 1.58, 1.17, 1.19), 46)], 2.8)                        # the screen, from below
ins(T_98 - 0.08, T_98 + 0.8, [(T_98 - 0.08, (X0 + 1.48, 0.3, 1.32), (X0 + 1.6, 1.17, 1.19), 58), (T_98 + 0.8, (X0 + 1.5, 0.42, 1.31), (X0 + 1.6, 1.17, 1.19), 62)], 2.8)        # $98, close
_t = C["s5a"] + 1.15
ins(_t, T_158 - 0.35, [(_t, (XS + 0.6, 21.5, 0.3), (XS - 0.2, 12, 0.75), 22), (T_158 - 0.35, (XS + 0.5, 22.6, 0.36), (XS - 0.2, 12, 0.85), 22)], 4)                             # down on the road, the bills run at you
ins(T_22 - 0.05, T_22 + 0.9, [(T_22 - 0.05, (XK + 0.02, -0.3, 1.16), (XK + 0.42, 0.85, 1.3), 36), (T_22 + 0.9, (XK + 0.08, -0.15, 1.18), (XK + 0.42, 0.85, 1.32), 38)], 2.8)    # +22%, close
ins(T_OPEN + 0.95, T_OPEN + 1.95, [(T_OPEN + 0.95, (XV - 0.72, 0.85, 1.02), (XV - 1.15, 2.2, 1.02), 40), (T_OPEN + 1.95, (XV - 0.76, 1.0, 1.02), (XV - 1.15, 2.2, 1.03), 42)], 2.0)  # your face as the vault opens
ins(T_OPEN + 1.95, T_FLOOD + 1.3, [(T_OPEN + 1.95, (XV - 0.5, 4.3, 0.4), (XV + 0.05, 6.3, 2.6), 20), (T_FLOOD + 1.3, (XV - 0.4, 4.6, 0.45), (XV + 0.05, 6.3, 2.9), 20)], 4)      # looking up into the falling money
ins(T_PAID - 0.1, DUR + 0.3, [(T_PAID - 0.1, (X0 + 1.42, -0.2, 1.03), (X0 + 1.6, 1.05, 0.99), 42), (DUR + 0.3, (X0 + 1.48, 0.25, 1.03), (X0 + 1.6, 1.05, 0.99), 42)], 3.2)     # the register, somebody just paid
bpy.data.objects["kitchen_fill2"].data.energy = 380; bpy.data.objects["kitchen_key"].data.energy = 1900
bpy.data.objects["vaultset_key"].data.energy = 560; bpy.data.objects["vaultset_fill2"].data.energy = 170

# ------------------------------------------------------------------ apply one time
cam_d = bpy.data.cameras.new("CAM"); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36; cam_d.clip_start = 0.05; cam_d.clip_end = 400; cam_d.dof.use_dof = True
CAMO = bpy.data.objects.new("CAM", cam_d); COL.objects.link(CAMO); S.camera = CAMO
LIGHTS = [o for o in bpy.data.objects if o.type == 'LIGHT']
LOOSE = [TXT22, SACK, TAG, TAGTXT, TAG100, GUN, GUNQ, CARD, CARD2, SMALLBILL, NEON158, NEON160] + HERO + TIP + PEEK + AIRCOINS + COINS + EXTRACOINS + PAGES[1:] + [q for q, *_ in RIVER]
JHOME = JACKET.location.copy(); KBHOME = KBILL.location.copy()
def shot_at(t):
    for s in SHOTS:
        if s["t0"] <= t < s["t1"]: return s
    return SHOTS[-1]
def apply(t):
    s = shot_at(t)
    for p in CAST: p.root.location = PARK
    for o in LOOSE: o.location = PARK; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    AMT100.hide_render = False; AMT98.hide_render = True; RING.hide_render = True; JACKET.location = JHOME; JACKET.scale = (1, 1, 1)
    KBILL.location = KBHOME; KBILL.scale = (1, 1, 1); HINGE.rotation_euler = (0, 0, 0); WHEEL.rotation_euler = (0, 0, 0)
    M_LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    loc, tgt, lens, fst = cam_at(s, t)
    loc = (loc[0] + 0.01 * math.sin(t * 1.3), loc[1], loc[2] + 0.007 * math.sin(t * 1.9 + 1))
    CAMO.location = loc; aim(CAMO, tgt); cam_d.lens = lens
    cam_d.dof.focus_distance = s["focus"] or (Vector(tgt) - Vector(loc)).length; cam_d.dof.aperture_fstop = fst
    st = {}
    for c in s["cast"]:
        p = c["p"]; pos = track(c["pos"], t); pose = dict(track(c["pose"], t)); ph = t * math.tau
        pose["bob"] += 0.008 * math.sin(ph * 0.55 + p.phase); pose["tilt"] += 1.6 * math.sin(ph * 0.4 + p.phase)
        if any(a <= t < b for a, b in c["walk"]):
            w = ph * 2.2; pose["hl"] = 7 * math.sin(w); pose["hr"] = -7 * math.sin(w); pose["liftl"] = max(0, math.sin(w)); pose["liftr"] = max(0, -math.sin(w))
            pose["bob"] += 0.03 * abs(math.sin(w)); pose["lean"] += 4; pose["sl"] += 16 * math.sin(w); pose["tilt"] += 3 * math.sin(w)
        yaw = math.atan2(loc[0] - pos[0], -(loc[1] - pos[1])) * 0.85
        p.root.location = pos; p.root.rotation_euler = (0, 0, yaw)
        p.body.location = (0, 0, pose["bob"]); p.body.rotation_euler = (0, R(-pose["lean"]), 0); p.body.scale = (2 - pose["sq"], 1, pose["sq"])
        p.neck.rotation_euler = (0, R(-pose["tilt"]), 0)
        for side in ("l", "r"):
            j = p.j[side]; j["sh"].rotation_euler = (0, -R(pose["s" + side]), 0); j["el"].rotation_euler = (0, -R(pose["e" + side]), 0)
            j["hip"].rotation_euler = (0, -R(pose["h" + side]), 0); j["hip"].scale = (1, 1, 1 - 0.32 * pose["lift" + side])
        face = step(c["face"], t)
        for a, b in c["talk"]:
            if a <= t < b: face = ("talk_a", "talk_b", "talk_a", face)[int((t - a) * 11) % 4]
        if any(b <= t < b + 0.1 for b in c["blink"]): face = "blink"
        for n, q in p.faces.items(): q.hide_render = q.hide_viewport = (n != face)
        st[p.name] = (pose, pos, yaw)
    if s["props"]: s["props"](t, st)
    for o in LIGHTS: o.hide_render = abs(o.location.x - loc[0]) > 18

def render(t, path, scale=100):
    S.frame_set(int(round(t * FPS)) + 1); apply(t); S.render.resolution_percentage = scale
    S.render.image_settings.file_format = 'PNG'; S.render.filepath = path; bpy.ops.render.render(write_still=True)

mode = ARGS[0]
if mode == "events":
    ev = dict(dur=DUR, cuts=all_cuts(SHOTS), dips=[round(s["t1"], 3) for s in SHOTS if s["dip"]], shots=[[s["name"], round(s["t0"], 2), round(s["t1"], 2)] for s in SHOTS],
              sfx=[["cash", C["s1b"] + 0.7], ["beep", T_BEEP], ["pop", T_98], ["paper", C["s4a"] + 0.6], ["pop", T_158], ["pop", T_PRICE], ["cash", C["s6a"] + 1.0], ["pop", T_WRONG],
                   ["paper", GROW[0][0]], ["paper", GROW[1][0]], ["pop", GROW[2][0]], ["paper", GROW[3][0]], ["cash", T_FLOOD], ["pop", T_160], ["beep", T_TAP9 + 0.35], ["pop", T_PAID + 0.1], ["boom", T_158], ["boom", T_OPEN + 0.7], ["boom", T_160]])
    json.dump(ev, open(os.path.join(OUT, "events.json"), "w"), indent=1); print("events written")
elif mode in ("stills", "sheet"):
    d = os.path.join(FILM, "stills"); os.makedirs(d, exist_ok=True)
    ts = [float(x) for x in ARGS[1].split(",")] if mode == "stills" else [round(s["t0"] + (min(s["t1"], DUR) - s["t0"]) * k, 2) for s in SHOTS for k in ((0.5,) if s["t1"] - s["t0"] < 1.6 else (0.2, 0.8))]
    sc = int(ARGS[-1]) if mode == "stills" and len(ARGS) > 2 else 40
    for t in ts: render(t, os.path.join(d, f"t{t:05.2f}.png"), sc)
elif mode == "anim":
    a, b = float(ARGS[1]), min(float(ARGS[2]), DUR); sc = int(ARGS[3]) if len(ARGS) > 3 else 100
    d = os.path.join(FILM, "frames" if sc == 100 else f"frames{sc}"); os.makedirs(d, exist_ok=True)
    for fr in range(int(round(a * FPS)), int(round(b * FPS))):
        p = os.path.join(d, f"f{fr:04d}.png")
        if not os.path.exists(p): render(fr / FPS, p, sc)
print("FILM_DONE", mode)
