"""The One-Dollar Deal Coca-Cola Couldn't Escape. The whole Short, timed to audio/timeline.json.

Run from channel-system/shorts (PowerShell), after  python -I coca-cola-dollar/film3d/prep.py :
  $env:SHORT_EP = (Resolve-Path coca-cola-dollar).Path
  blender --background --factory-startup --python coca-cola-dollar/film3d/film.py -- sheet | stills 1.0,3.5 [scale%] | anim <t0> <t1> [scale%] | events
The helpers, the puppet class and the hero come from credit-card-money/test3d (scene.py, board.py, film.py above its shots).
Sets: the boss's office (lines 1, 3, 9), a soda fountain (2), the map table (4, 5, 8), a storeroom (6), a courtroom (7).
One prop runs through the film: the contract, a page that becomes a scroll with no end. Every frame is a pure function of its time.
No logo, no script lettering, no contour bottle anywhere: plain bottles, blank nameplates."""
import os, sys, json
HERE_C = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.dirname(os.path.dirname(HERE_C))
os.environ.setdefault("SHORT_EP", os.path.join(SHORTS, "coca-cola-dollar"))
_base = os.path.join(SHORTS, "credit-card-money", "test3d", "film.py")
_src = open(_base, encoding="utf-8").read().split("# ------------------------------------------------------------------ more things that move")[0]
__file__ = _base
exec(compile(_src, _base, "exec"))
DRAFT = TL.get("draft", False)
rg = random.Random(7)

def A(n, fallback): return art(n) or T(fallback)
def asp(path):
    im = bpy.data.images.load(path, check_existing=True); return im.size[0] / max(1, im.size[1])
def ov(name, fallback, wfrac, dx, dz, tilt):
    """An overlay for a puppet's head (hat, hair, glasses): painted art if it exists, the code-drawn stand-in otherwise."""
    p = A(name, fallback); ART[os.path.basename(p)[4:-4]] = asp(p); return (p, wfrac, dx, dz, tilt)
def pic(n, name, fallback, w, loc=None, emit=0.35, parent=None):
    p = A(name, fallback); return quad(n, w, w / asp(p), img_mat(p, emit=emit), loc=loc or PARK, parent=parent)

# ------------------------------------------------------------------ the cast
def th(name, fallback, tw): return tw / asp(A(name, fallback))          # a torso as tall as its picture makes it
BOSS = Puppet("boss", 0.2, A("boss_torso", "torso_boss.png"), 0.47, th("boss_torso", "torso_boss.png", 0.47), 0.72, T("shoe_brown.png"),
              [ov("boss_hat", "hat_boater.png", 0.9, 0.0, 0.36, -5), ov("boss_mustache", "mustache_walrus.png", 0.56, 0.0, -0.2, 0)])
LAWA = Puppet("lawa", 0.16, A("lawyer_a_torso", "torso_lawyer_a.png"), 0.37, th("lawyer_a_torso", "torso_lawyer_a.png", 0.37), 0.66, T("shoe_black.png"),
              [ov("lawyer_a_hat", "hat_bowler_a.png", 0.86, 0.0, 0.4, -4), ov("lawyer_a_glasses", "specs.png", 0.7, 0.0, -0.1, 0)], up=0.27, fore=0.26)   # a long frock coat over short legs
LAWB = Puppet("lawb", 0.15, A("lawyer_b_torso", "torso_lawyer_b.png"), 0.47, th("lawyer_b_torso", "torso_lawyer_b.png", 0.47), 0.72, T("shoe_black.png"),
              [ov("lawyer_b_hat", "hat_bowler_b.png", 0.86, 0.0, 0.4, 5), ov("banker_mustache", "mustache_walrus.png", 0.5, 0.0, -0.2, 0)])
JUDGE = Puppet("judge", 0.2, A("judge_torso", "torso_robe.png"), 0.5, th("judge_torso", "torso_robe.png", 0.5), 0.72, T("shoe_black.png"),
               [ov("judge_hair", "hair_judge.png", 1.22, 0.0, 0.02, 0), ov("judge_glasses", "specs.png", 0.7, 0.0, -0.08, 0)])
JERK = Puppet("jerk", 0.2, A("jerk_torso", "torso_jerk.png"), 0.45, th("jerk_torso", "torso_jerk.png", 0.45), 0.7, T("shoe_white.png"),
              [ov("jerk_hat", "hat_jerk.png", 0.74, 0.0, 0.42, -6)])
CAST = (HERO_P, BOSS, LAWA, LAWB, JUDGE, JERK)
for p in (BANK_P, OWN_P, CUS_P): p.root.location = PARK
ARMS_X = dict(sl=42, el=96, sr=-42, er=-96)                         # arms folded

# ------------------------------------------------------------------ shared things
XO, XF, XM, XR, XC = 400.0, 440.0, 480.0, 520.0, 560.0
M_CWOOD = mat("M_cwood", (0.24, 0.1, 0.045), 0.4); M_CWOOD2 = mat("M_cwood2", (0.36, 0.17, 0.07), 0.45)
M_DAY = mat("M_day", (0.4, 0.62, 0.95), 0.6, emit=0.9, emit_col=(0.42, 0.66, 1.0))
M_RED = mat("M_cred", (0.8, 0.08, 0.08), 0.5, emit=1.4, emit_col=(1.0, 0.12, 0.1))
def gold_text(n, body, size): return text3d(n, body, size, mat("M_" + n, (1, 0.8, 0.2), 0.3, emit=7, emit_col=(1.0, 0.72, 0.15)), PARK, extrude=0.04)
def red_text(n, body, size): return text3d(n, body, size, mat("M_" + n, (0.85, 0.06, 0.06), 0.4, emit=1.6, emit_col=(1.0, 0.06, 0.05)), PARK, extrude=0.03)
def strip(n, w, length, parent=None):
    """The scroll: a band of pages lying in XY, its HEAD at the origin, the rest running back along +Y. A roll sits on the head."""
    reps = length / w
    me = bpy.data.meshes.new(n); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, length, 0), (-w / 2, length, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate([(0, 0), (1, 0), (1, reps), (0, reps)]): uv.data[i].uv = c
    me.materials.append(img_mat(T("scroll.png"), emit=0.08)); o = bpy.data.objects.new(n, me); COL.objects.link(o); o.location = PARK
    if parent: o.parent = parent
    cyl(n + "_roll", w * 0.16, w * 1.06, (0, 0, w * 0.16), M_PAPER, rot=(0, R(90), 0), parent=o, verts=20)
    return o
def pop(o, t, t0, loc, rot=(R(90), 0, 0), size=1.0):
    k = (t - t0) / 0.3; o.location = loc; o.rotation_euler = rot
    o.scale = (0.001,) * 3 if k < 0 else (size * back(min(1, k)),) * 3
def arc(a, b, u, h):
    p = Vector(a).lerp(Vector(b), u); p.z += h * 4 * u * (1 - u); return p

# ------------------------------------------------------------------ SET: the boss's office
M_OW = mat("M_owall", (0.045, 0.16, 0.13), 0.85); M_OF = checker_mat("M_ofloor", (0.2, 0.1, 0.055), (0.26, 0.135, 0.075), 1.4, 0.45)
DESK = (XO - 0.2, 1.9); DZ = 0.84; WIN = (XO + 2.2, 2.15)             # desk centre and top; window centre x and z
def build_office():
    box("of_floor", (9, 9, 0.1), (XO, 0.5, -0.05), M_OF); box("of_ceil", (9, 9, 0.2), (XO, 0.5, 4.4), M_OW)
    box("of_left", (0.3, 9, 5), (XO - 3.6, 0.5, 2.5), M_OW); box("of_right", (0.3, 9, 5), (XO + 3.6, 0.5, 2.5), M_OW)
    # the back wall is built around a real opening, so the street outside is seen through it
    box("of_back_l", (4.8, 0.3, 5), (XO - 1.1, 3.3, 2.5), M_OW); box("of_back_r", (0.5, 0.3, 5), (XO + 3.35, 3.3, 2.5), M_OW)
    box("of_back_lo", (1.8, 0.3, 1.3), (WIN[0], 3.3, 0.65), M_OW); box("of_back_hi", (1.8, 0.3, 1.4), (WIN[0], 3.3, 3.7), M_OW)
    box("of_wains", (4.8, 0.06, 1.1), (XO - 1.1, 3.12, 0.55), M_CWOOD); box("of_rail", (4.8, 0.1, 0.07), (XO - 1.1, 3.1, 1.12), M_CWOOD2)
    for dx in (-0.9, 0.9): box(f"of_wm_{dx}", (0.07, 0.1, 1.72), (WIN[0] + dx, 3.16, WIN[1]), M_CWOOD2)
    for dz in (-0.86, 0.86): box(f"of_wh_{dz}", (1.9, 0.1, 0.07), (WIN[0], 3.16, WIN[1] + dz), M_CWOOD2)
    box("of_sill", (2.0, 0.24, 0.07), (WIN[0], 3.08, 1.27), M_CWOOD2)
    box("of_sky", (9, 0.05, 6), (WIN[0], 7.4, 2.6), M_DAY); box("of_road", (9, 3.6, 0.1), (WIN[0], 5.3, 1.2), mat("M_road", (0.3, 0.3, 0.36), 0.8, emit=0.6))
    for i, (x, w, h, c) in enumerate(((-2.2, 1.6, 0.9, (0.5, 0.28, 0.2)), (-0.5, 1.5, 1.35, (0.62, 0.5, 0.34)), (1.1, 1.8, 1.05, (0.36, 0.3, 0.4)), (2.9, 1.5, 1.5, (0.55, 0.3, 0.22)))):
        box(f"of_house_{i}", (w, 0.4, h), (WIN[0] + x, 6.9, 1.25 + h / 2), mat(f"M_house{i}", c, 0.8, emit=0.9))
        for k in range(2): box(f"of_hwin_{i}_{k}", (0.3, 0.05, 0.4), (WIN[0] + x - 0.3 + 0.6 * k, 6.68, 1.25 + h * 0.55), mat(f"M_hwin{i}{k}", (0.9, 0.85, 0.6), 0.4, emit=1.0))
    box("desk_body", (2.0, 0.9, 0.78), (DESK[0], DESK[1], 0.39), M_CWOOD, bevel=0.03); box("desk_top", (2.2, 1.04, 0.06), (DESK[0], DESK[1], 0.81), M_CWOOD2, bevel=0.015)
    for sx in (-0.5, 0.5): box(f"desk_panel_{sx}", (0.7, 0.03, 0.5), (DESK[0] + sx, DESK[1] - 0.455, 0.4), M_CWOOD2, bevel=0.01)
    box("chair_back", (0.75, 0.1, 1.5), (DESK[0], 2.95, 0.75), mat("M_chair", (0.4, 0.07, 0.07), 0.6), bevel=0.05)
    cyl("lamp_base", 0.11, 0.03, (DESK[0] - 0.85, DESK[1] + 0.1, DZ + 0.015), M_BRASS); cyl("lamp_post", 0.018, 0.36, (DESK[0] - 0.85, DESK[1] + 0.1, DZ + 0.2), M_BRASS, verts=10)
    box("lamp_shade", (0.36, 0.16, 0.1), (DESK[0] - 0.8, DESK[1] + 0.05, DZ + 0.4), M_GREEN, bevel=0.04)
    light("of_lamp", 'POINT', (DESK[0] - 0.75, DESK[1] - 0.05, DZ + 0.3), 28, (1, 0.8, 0.5), 0.2)
    cyl("inkwell", 0.05, 0.07, (DESK[0] + 0.85, DESK[1] + 0.2, DZ + 0.035), M_DARK, verts=16)
    box("map_frame", (2.9, 0.06, 1.9), (XO - 0.9, 3.12, 2.45), M_CWOOD2, bevel=0.02)
    k = light("office_key", 'AREA', (XO - 2.0, -3.0, 3.4), 190, (1.0, 0.86, 0.66), 3.0); aim(k, (XO - 0.2, 1.9, 1.0))
    f2 = light("office_fill2", 'AREA', (XO + 2.8, -1.6, 1.6), 70, (0.6, 0.75, 1.0), 2.5); aim(f2, (XO - 0.2, 1.9, 0.9))
    light("office_rim", 'AREA', (WIN[0], 2.95, 2.5), 170, (0.75, 0.86, 1.0), 1.6, rot=(R(-60), 0, 0))
build_office()
MAP_HOME = (XO - 0.9, 3.08, 2.45); MAPW = quad("map_wall", 2.7, 2.7 * 0.62, img_mat(T("map_usa.png"), emit=0.35), loc=MAP_HOME)
PAGE = quad("page", 0.36, 0.36 * 700 / 520, img_mat(T("contract.png"), emit=0.08), loc=PARK, flat=True)
DOLLAR = bill("dollar", 0.3, PARK, "peek"); DOLLAR2 = bill("dollar_grin", 0.3, PARK, "run")
BOTTLE = pic("bottle", "bottle_plain", "bottle.png", 0.12)
TXT1 = gold_text("txt_one", "$1", 0.34); TXTB = red_text("txt_billions", "BILLIONS", 0.3)
TRUCK = pic("truck", "truck_red", "truck.png", 2.2, emit=1.0); TRUCK_H = 2.2 / asp(A("truck_red", "truck.png"))
STRIP_O = strip("strip_office", 0.36, 14.0)
PG_HOME = (DESK[0], DESK[1] - 0.2, DZ + 0.05); BILL_HOME = (DESK[0] + 0.62, DESK[1] - 0.25, DZ + 0.03 + 0.127)
def page_at(loc, tilt=10): PAGE.location = loc; PAGE.rotation_euler = (R(tilt), 0, 0)
def office_dress(t, dollar=True, page=True, wall_map=True):
    MAPW.location = MAP_HOME if wall_map else PARK; MAPW.rotation_euler = (0, 0, 0); MAPW.scale = (1, 1, 1)
    if page: page_at(PG_HOME)
    if dollar: DOLLAR.location = (BILL_HOME[0], BILL_HOME[1], BILL_HOME[2] + 0.004 * math.sin(t * 2.2))

# ------------------------------------------------------------------ SET: the soda fountain
M_FW = mat("M_fwall", (0.3, 0.5, 0.44), 0.8); M_FF = checker_mat("M_ffloor", (0.03, 0.03, 0.05), (0.75, 0.72, 0.64), 2.2, 0.3)
M_MARBLE = mat("M_marble", (0.86, 0.84, 0.8), 0.2); M_MIRROR = mat("M_mirror", (0.16, 0.26, 0.3), 0.5)
CTR = (XF, 1.9); CZ = 1.06
def build_fountain():
    box("ft_floor", (9, 9, 0.1), (XF, 0.5, -0.05), M_FF); box("ft_back", (9, 0.3, 5), (XF, 3.3, 2.5), M_FW); box("ft_ceil", (9, 9, 0.2), (XF, 0.5, 4.4), M_FW)
    box("ft_left", (0.3, 9, 5), (XF - 3.6, 0.5, 2.5), M_FW); box("ft_right", (0.3, 9, 5), (XF + 3.6, 0.5, 2.5), M_FW)
    box("ft_mirror_f", (3.5, 0.06, 1.5), (XF, 3.12, 2.45), M_CWOOD2, bevel=0.03); box("ft_mirror", (3.3, 0.02, 1.3), (XF, 3.08, 2.45), M_MIRROR)
    for z in (1.5, 3.35): box(f"ft_shelf_{z}", (3.5, 0.26, 0.05), (XF, 3.02, z), M_CWOOD)
    for i in range(9):                                               # jars and glasses on the back bar: no bottles in this shop
        c = ((0.85, 0.3, 0.25), (0.95, 0.75, 0.3), (0.4, 0.7, 0.5), (0.85, 0.5, 0.7))[i % 4]
        cyl(f"ft_jar_{i}", 0.09, 0.26, (XF - 1.5 + i * 0.375, 3.0, 3.5 + 0.02), mat(f"M_jar{i}", c, 0.25, emit=0.25), verts=16); cyl(f"ft_jarlid_{i}", 0.095, 0.03, (XF - 1.5 + i * 0.375, 3.0, 3.66), M_BRASS, verts=16)
    box("ft_counter", (3.6, 0.74, 1.0), (CTR[0], CTR[1], 0.5), mat("M_ftc", (0.5, 0.16, 0.14), 0.45), bevel=0.03); box("ft_top", (3.8, 0.9, 0.06), (CTR[0], CTR[1], 1.03), M_MARBLE, bevel=0.02)
    for sx in (-1.2, 0, 1.2): box(f"ft_panel_{sx}", (0.9, 0.03, 0.6), (CTR[0] + sx, CTR[1] - 0.375, 0.5), mat(f"M_ftp{sx}", (0.62, 0.22, 0.18), 0.45), bevel=0.02)
    for i in range(3):                                               # three brass draught columns, the middle one is pulled
        x = CTR[0] - 0.4 + 0.4 * i
        cyl(f"tap_col_{i}", 0.05, 0.5, (x, CTR[1] + 0.12, CZ + 0.25), M_BRASS, verts=20); box(f"tap_spout_{i}", (0.05, 0.2, 0.05), (x, CTR[1] + 0.02, CZ + 0.42), M_BRASS, bevel=0.01)
        cyl(f"tap_cap_{i}", 0.065, 0.05, (x, CTR[1] + 0.12, CZ + 0.52), M_GOLD, verts=20)
    h = empty("tap_handle", (CTR[0], CTR[1] + 0.12, CZ + 0.54)); box("tap_handle_bar", (0.035, 0.035, 0.3), (0, 0, 0.15), M_DARK, parent=h, bevel=0.01); sphere("tap_handle_knob", 0.05, (0, 0, 0.32), M_RED, parent=h)
    for i in range(3):
        cyl(f"stool_post_{i}", 0.035, 0.7, (CTR[0] - 1.1 + i * 1.1, 1.3, 0.35), M_STEEL, verts=12); cyl(f"stool_seat_{i}", 0.2, 0.07, (CTR[0] - 1.1 + i * 1.1, 1.3, 0.72), M_RED, verts=24)
    for i, x in enumerate((XF - 1.2, XF + 1.2)):
        cyl(f"ft_cord_{i}", 0.008, 1.0, (x, 1.7, 3.8), M_DARK, verts=6); sphere(f"ft_globe_{i}", 0.2, (x, 1.7, 3.2), mat(f"M_globe{i}", (1, 0.85, 0.6), 0.5, emit=4, emit_col=(1, 0.75, 0.4)))
        light(f"ft_lamp_{i}", 'POINT', (x, 1.6, 3.0), 180, (1, 0.78, 0.5), 0.3)
    k = light("fountain_key", 'AREA', (XF - 1.8, -3.0, 3.2), 250, (1.0, 0.84, 0.62), 3.0); aim(k, (XF, 1.9, 1.1))
    f2 = light("fountain_fill2", 'AREA', (XF + 2.6, -1.4, 1.5), 60, (0.6, 0.8, 0.9), 2.5); aim(f2, (XF, 1.9, 1.0))
    return h
TAPH = build_fountain()
GL_E = quad("glass_e", 0.22, 0.22 * 420 / 240, img_mat(T("glass_empty.png"), emit=0.4), loc=PARK); GL_F = quad("glass_f", 0.22, 0.22 * 420 / 240, img_mat(T("glass_full.png"), emit=0.45), loc=PARK)
GL_TAP = (CTR[0], CTR[1] - 0.14, CZ + 0.2)

# ------------------------------------------------------------------ SET: the map table (a tilted model of the country)
MS, TILT, MY, MZ = 0.005, R(40), 2.2, 1.3
M_MAP = mat("M_mapslab", (0.8, 0.66, 0.38), 0.7); M_MAPE = mat("M_mapedge", (0.4, 0.26, 0.12), 0.6)
OUTLINE = json.load(open(os.path.join(HERE_C, "usmap.json")))["outline"]
def inside(x, y):
    c = False; n = len(OUTLINE)
    for i in range(n):
        (x0, y0), (x1, y1) = OUTLINE[i], OUTLINE[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
    return c
def ml(xi, yi, lz=0.0): return ((xi - 500) * MS, (310 - yi) * MS, lz)        # picture point -> the table's own space
def mw(xi, yi, lz=0.0):                                               # picture point -> world
    lx, ly, _ = ml(xi, yi); c, s_ = math.cos(TILT), math.sin(TILT); return (XM + lx, MY + ly * c - lz * s_, MZ + ly * s_ + lz * c)
def build_map():
    box("mp_floor", (40, 40, 0.1), (XM, 6, -0.05), mat("M_mpfloor", (0.02, 0.05, 0.07), 0.5)); box("mp_backdrop", (40, 0.3, 16), (XM, 7.6, 8), mat("M_mpback", (0.05, 0.12, 0.2), 0.9, emit=0.35, emit_col=(0.07, 0.16, 0.32)))
    box("mp_wains", (40, 0.1, 1.6), (XM, 7.4, 0.8), M_CWOOD); box("mp_wrail", (40, 0.14, 0.1), (XM, 7.36, 1.64), M_CWOOD2)
    for sx in (-2.6, 2.6):                                           # two shaded lamps hang over the table
        cyl(f"mp_cord_{sx}", 0.012, 3.0, (XM + sx, 2.6, 6.2), M_DARK, verts=6); cyl(f"mp_shade_{sx}", 0.5, 0.3, (XM + sx, 2.6, 4.6), M_GREEN, verts=28)
        cyl(f"mp_glow_{sx}", 0.4, 0.02, (XM + sx, 2.6, 4.44), mat(f"M_mpglow{sx}", (1, 0.85, 0.6), 0.5, emit=5, emit_col=(1, 0.78, 0.45)), verts=28)
        light(f"mp_lamp_{sx}", 'POINT', (XM + sx, 2.5, 4.2), 110, (1, 0.8, 0.52), 0.4)
    root = empty("map_root", (XM, MY, MZ)); root.rotation_euler = (TILT, 0, 0)
    n = len(OUTLINE); top = [ml(x, y) for x, y in OUTLINE]; bot = [ml(x, y, -0.1) for x, y in OUTLINE]
    me = bpy.data.meshes.new("map_slab"); me.from_pydata(top + bot, [], [tuple(range(n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    me.materials.append(M_MAP); me.materials.append(M_MAPE)
    for p in me.polygons[1:]: p.material_index = 1
    o = bpy.data.objects.new("map_slab", me); COL.objects.link(o); o.parent = root
    box("map_table", (5.2, 0.12, 3.6), (0, 0, -0.17), M_CWOOD, parent=root, rot=(R(90), 0, 0), bevel=0.02)
    for sx in (-2.2, 2.2): box(f"map_leg_{sx}", (0.14, 0.14, 1.5), (XM + sx, MY + 0.6, 0.75), M_CWOOD)
    k = light("map_key", 'AREA', (XM - 3.0, -3.5, 4.5), 620, (1.0, 0.86, 0.66), 4.0); aim(k, (XM, MY, MZ))
    f2 = light("map_fill2", 'AREA', (XM + 3.5, -2.0, 1.6), 120, (0.5, 0.7, 1.0), 3.0); aim(f2, (XM, MY, MZ))
    light("map_rim", 'AREA', (XM, 5.5, 4.0), 300, (0.5, 0.65, 1.0), 3.0, rot=(R(-120), 0, 0))
    return root
MAPROOT = build_map()
PTS = []
while len(PTS) < 380:
    x, y = rg.uniform(40, 940), rg.uniform(60, 545)
    if inside(x, y) and inside(x + 14, y) and inside(x - 14, y) and inside(x, y + 16): PTS.append((x, y))
PTS[0], PTS[1] = (706, 322), (742, 372)                               # the first two plants: Chattanooga, then Atlanta
PTS[2:] = sorted(PTS[2:], key=lambda p: math.hypot(p[0] - 706, p[1] - 322) + rg.uniform(0, 160))
SHEDS = []; SHED_A = asp(A("shed", "shed.png")); BOT_A = asp(A("bottle_plain", "bottle.png"))
for i, (x, y) in enumerate(PTS):
    w = 0.3 if i < 2 else (0.17 if i < 60 else 0.095)
    q = quad(f"shed_{i}", w, w / SHED_A, img_mat(A("shed", "shed.png"), emit=0.4), parent=MAPROOT, loc=PARK); SHEDS.append((q, ml(x, y, w / SHED_A * 0.5), w))
MBOT = [(quad(f"mbottle_{i}", 0.1, 0.1 / BOT_A, img_mat(A("bottle_plain", "bottle.png"), emit=0.45), parent=MAPROOT, loc=PARK), ml(*PTS[10 + i * 11], 0.18)) for i in range(22)]
PIECES = [(150, 210, 0.36), (300, 300, 0.4), (420, 170, 0.36), (840, 170, 0.3), (760, 440, 0.3), (450, 420, 0.34), (690, 250, 0.4), (540, 300, 0.62)]   # bought back one by one; the last is the big one
M_PIECE = mat("M_piece", (0.72, 0.36, 0.04), 0.7)
PATCH = [(cyl(f"patch_{i}", r, 0.012, PARK, M_PIECE, parent=MAPROOT, verts=40), ml(x, y, 0.008), (x, y)) for i, (x, y, r) in enumerate(PIECES)]
MSACK = [pic(f"msack_{i}", "money_sack", "money_sack.png", 0.34, emit=0.4) for i in range(len(PIECES))]
SLICES = [pic(f"slice_{i}", "map_slice", "map_slice.png", 0.3, emit=0.4) for i in range(6)]
SCIS = pic("scissors", "scissors", "scissors.png", 0.34)
N2 = gold_text("txt_two", "2", 0.5); N1000 = gold_text("txt_thousand", "1,000+", 0.5); N12 = gold_text("txt_twelve", "$12 BILLION", 0.42); N2010 = gold_text("txt_2010", "2010", 0.26)
STRIP_M = strip("strip_map", 0.3, 9.0, parent=MAPROOT)
GIANT = (XM + 0.2, 4.1, -1.9); GSC = 4.5
def sheds(n, t=None, t_each=None):
    """Show the first n plants; with t_each(i), each pops at its own time."""
    for i, (q, loc, w) in enumerate(SHEDS):
        if t_each is not None:
            k = (t - t_each(i)) / 0.22; q.location = loc; q.scale = (0.001,) * 3 if k < 0 else (back(min(1, k)),) * 3
        else: q.location = loc; q.scale = (1, 1, 1) if i < n else (0.001,) * 3

# ------------------------------------------------------------------ SET: the storeroom
M_RW = mat("M_rwall", (0.09, 0.1, 0.26), 0.9); M_RF = checker_mat("M_rfloor", (0.3, 0.12, 0.07), (0.38, 0.17, 0.09), 1.3, 0.6)
TBL = (XR + 0.1, 1.6); TZ = 0.8
def build_store():
    box("sr_floor", (9, 9, 0.1), (XR, 0.5, -0.05), M_RF); box("sr_back", (9, 0.3, 5), (XR, 3.3, 2.5), M_RW); box("sr_ceil", (9, 9, 0.2), (XR, 0.5, 4.4), M_RW)
    box("sr_left", (0.3, 9, 5), (XR - 3.6, 0.5, 2.5), M_RW); box("sr_right", (0.3, 9, 5), (XR + 3.6, 0.5, 2.5), M_RW)
    for z in (1.0, 2.1): box(f"sr_shelf_{z}", (3.2, 0.5, 0.06), (XR + 1.7, 2.95, z), M_CWOOD2)
    for sx in (0.15, 3.25): box(f"sr_post_{sx}", (0.08, 0.5, 2.8), (XR + sx, 2.95, 1.4), M_CWOOD)
    box("sr_table", (1.5, 0.8, 0.07), (TBL[0], TBL[1], TZ - 0.035), M_CWOOD2, bevel=0.015)
    for sx in (-0.65, 0.65):
        for sy in (-0.32, 0.32): box(f"sr_leg_{sx}_{sy}", (0.07, 0.07, TZ - 0.07), (TBL[0] + sx, TBL[1] + sy, (TZ - 0.07) / 2), M_CWOOD)
    box("sr_dado", (9, 0.06, 1.0), (XR, 3.12, 0.5), mat("M_rdado", (0.05, 0.3, 0.3), 0.8)); box("sr_dado_rail", (9, 0.1, 0.08), (XR, 3.1, 1.02), M_CWOOD2)
    box("sr_board", (1.5, 0.05, 1.7), (XR - 1.6, 3.12, 2.2), mat("M_board", (0.9, 0.86, 0.76), 0.8), bevel=0.02)   # the price chart: a bar, no numbers
    box("sr_board_axis", (1.2, 0.02, 0.03), (XR - 1.6, 3.08, 1.55), M_DARK); box("sr_board_axis2", (0.03, 0.02, 1.3), (XR - 2.2, 3.08, 2.2), M_DARK)
    cyl("sr_bulb_cord", 0.008, 1.1, (XR, 1.6, 3.75), M_DARK, verts=6); sphere("sr_bulb", 0.09, (XR, 1.6, 3.15), mat("M_srbulb", (1, 0.85, 0.6), 0.5, emit=6, emit_col=(1, 0.75, 0.4)))
    light("sr_bulb_l", 'POINT', (XR, 1.5, 3.0), 260, (1, 0.78, 0.5), 0.3)
    k = light("store_key", 'AREA', (XR - 2.0, -3.0, 3.2), 140, (1.0, 0.8, 0.6), 3.0); aim(k, (XR, 1.6, 1.0))
    f2 = light("store_fill2", 'AREA', (XR + 2.8, -1.4, 1.4), 60, (0.5, 0.65, 1.0), 2.5); aim(f2, (XR, 1.6, 1.0))
build_store()
for _i, (_x, _z) in enumerate(((0.7, 1.03), (1.5, 1.03), (2.3, 1.03), (1.1, 2.13), (1.9, 2.13), (2.7, 2.13))):
    pic(f"sr_sack_{_i}", "sugar_sack", "sugar_sack.png", 0.56, loc=(XR + _x, 2.75, _z + 0.56 / asp(A("sugar_sack", "sugar_sack.png")) / 2 - 0.02), emit=0.3)
BAR = box("sr_bar", (0.26, 0.03, 1.0), (0, 0, 0), M_RED)        # made at the origin: box() bakes its place into the mesh, and this one moves
ARROW = cyl("sr_arrow", 0.22, 0.03, PARK, M_RED, rot=(R(90), 0, 0), verts=3)
JUG = pic("jug", "syrup_jug", "jug.png", 0.44); LOCK = pic("padlock", "padlock", "padlock.png", 0.13, emit=0.5); FIXED = red_text("txt_fixed", "FIXED PRICE", 0.11)
STRIP_R = strip("strip_store", 0.3, 9.0)

# ------------------------------------------------------------------ SET: the courtroom
M_KW = mat("M_kwall", (0.07, 0.09, 0.17), 0.85); M_KF = checker_mat("M_kfloor", (0.05, 0.06, 0.1), (0.08, 0.09, 0.15), 1.4, 0.3)
M_KWIN = mat("M_kwin", (0.2, 0.35, 0.8), 0.2, emit=1.1, emit_col=(0.3, 0.5, 1.0)); BEN = (XC, 2.5); BZ = 1.5
def build_court():
    box("ct_floor", (10, 12, 0.1), (XC, -0.5, -0.05), M_KF); box("ct_back", (10, 0.3, 6), (XC, 3.8, 3), M_KW); box("ct_ceil", (10, 12, 0.2), (XC, -0.5, 5.4), M_KW)
    box("ct_left", (0.3, 12, 6), (XC - 3.8, -0.5, 3), M_KW); box("ct_right", (0.3, 12, 6), (XC + 3.8, -0.5, 3), M_KW)
    for sx in (-2.6, 2.6):
        box(f"ct_win_{sx}", (1.0, 0.05, 2.6), (XC + sx, 3.62, 3.0), M_KWIN); box(f"ct_winbar_{sx}", (0.06, 0.08, 2.7), (XC + sx, 3.6, 3.0), M_CWOOD)
        for dz in (-0.6, 0.6): box(f"ct_winh_{sx}_{dz}", (1.06, 0.08, 0.06), (XC + sx, 3.6, 3.0 + dz), M_CWOOD)
    box("ct_panel", (3.8, 0.08, 3.4), (XC, 3.6, 2.6), M_CWOOD, bevel=0.03); cyl("ct_seal", 0.42, 0.05, (XC, 3.53, 3.75), M_BRASS, rot=(R(90), 0, 0), verts=40)
    box("ct_bench", (3.4, 0.9, BZ), (BEN[0], BEN[1], BZ / 2), M_CWOOD, bevel=0.04); box("ct_bench_top", (3.6, 1.06, 0.08), (BEN[0], BEN[1], BZ + 0.04), M_CWOOD2, bevel=0.02)
    for sx in (-1.1, 0, 1.1): box(f"ct_bpanel_{sx}", (0.9, 0.03, 1.0), (BEN[0] + sx, BEN[1] - 0.455, 0.8), M_CWOOD2, bevel=0.02)
    box("ct_step", (3.8, 1.0, 1.3), (BEN[0], BEN[1] + 0.75, 0.65), M_CWOOD)
    for sx in (-2.4, 2.4):
        box(f"ct_rail_{sx}", (1.8, 0.08, 0.08), (XC + sx, 0.3, 0.95), M_CWOOD2)
        for k in range(5): box(f"ct_rpost_{sx}_{k}", (0.06, 0.06, 0.95), (XC + sx - 0.8 + 0.4 * k, 0.3, 0.475), M_CWOOD)
    k = light("court_key", 'AREA', (XC - 2.2, -4.0, 4.2), 330, (0.72, 0.82, 1.0), 4.0); aim(k, (XC, 2.2, 1.4))
    f2 = light("court_fill2", 'AREA', (XC + 3.0, -2.0, 1.6), 90, (1.0, 0.7, 0.5), 2.5); aim(f2, (XC, 2.0, 1.2))
    light("court_rim", 'AREA', (XC, 3.3, 4.6), 260, (0.5, 0.65, 1.0), 2.4, rot=(R(-70), 0, 0))
build_court()
GAVEL = pic("gavel", "gavel", "gavel.png", 0.4); PERM = text3d("txt_permanent", "PERMANENT", 0.3, mat("M_txt_permanent", (0.9, 0.05, 0.05), 0.4, emit=3.2, emit_col=(1.0, 0.05, 0.04)), PARK, extrude=0.05)
STRIP_C = strip("strip_court", 0.42, 16.0)
DROP = quad("strip_court_drop", 0.42, BZ + 0.1, img_mat(T("scroll.png"), emit=0.08), loc=PARK)       # the part that hangs down the front of the bench

# ------------------------------------------------------------------ SET: the scales
XQ = 600.0; PIV = (XQ, 2.0, 3.4); ARM = 1.3; HANG = 1.35
M_CURT = [mat(f"M_curtain{i}", c, 0.9) for i, c in enumerate(((0.42, 0.03, 0.06), (0.3, 0.02, 0.05)))]
def build_scales():
    box("sc_floor", (14, 12, 0.1), (XQ, 1.0, -0.05), checker_mat("M_scfloor", (0.07, 0.04, 0.05), (0.1, 0.06, 0.07), 1.2, 0.3))
    for i in range(18): box(f"sc_curtain_{i}", (0.62, 0.3 + 0.14 * (i % 2), 9), (XQ - 5.1 + 0.6 * i, 4.6, 4.5), M_CURT[i % 2], bevel=0.12)   # a red curtain in folds
    box("sc_pelmet", (12, 0.5, 0.7), (XQ, 4.4, 6.6), mat("M_pelmet", (0.85, 0.6, 0.15), 0.4, 0.6)); cyl("sc_base", 0.55, 0.14, (XQ, 2.0, 0.07), M_BRASS, verts=40)
    cyl("sc_post", 0.07, PIV[2], (XQ, 2.0, PIV[2] / 2), M_BRASS, verts=20); sphere("sc_knob", 0.14, (XQ, 2.0, PIV[2] + 0.1), M_GOLD)
    piv = empty("sc_pivot", PIV); box("sc_beam", (ARM * 2 + 0.2, 0.07, 0.09), (0, 0, 0), M_BRASS, parent=piv, bevel=0.02)
    k = light("scales_key", 'AREA', (XQ - 2.4, -3.5, 5.0), 950, (1.0, 0.88, 0.7), 4.0); aim(k, (XQ, 2.0, 1.8))
    f2 = light("scales_fill2", 'AREA', (XQ + 3.2, -2.2, 1.6), 140, (0.6, 0.7, 1.0), 3.0); aim(f2, (XQ, 2.0, 1.6))
    light("scales_rim", 'AREA', (XQ, 4.0, 5.6), 320, (1.0, 0.5, 0.4), 3.0, rot=(R(-110), 0, 0))
    return piv
SPIV = build_scales()
PANS = [(cyl(f"sc_pan_{n}", 0.52, 0.05, PARK, M_BRASS, verts=40), cyl(f"sc_rod_{n}", 0.014, HANG, PARK, M_BRASS, verts=8)) for n in ("l", "r")]
QSACK = [pic(f"qsack_{i}", "money_sack", "money_sack.png", 0.5, emit=0.4) for i in range(8)]
def scales(t, tilt):
    """tilt in degrees, + = the right pan (the cost) goes down. Returns the two pan tops."""
    a = R(tilt); SPIV.rotation_euler = (0, a, 0); out = []
    for (pan, rod), sx in zip(PANS, (-1, 1)):
        ex, ez = PIV[0] + sx * ARM * math.cos(a), PIV[2] - sx * ARM * math.sin(a)
        rod.location = (ex, PIV[1], ez - HANG / 2); pan.location = (ex, PIV[1], ez - HANG); out.append(Vector((ex, PIV[1], ez - HANG + 0.03)))
    return out

# ------------------------------------------------------------------ shots
f = 1 / FPS; L = {i: LN[i]["start"] for i in LN}; E = {i: LN[i]["end"] for i in LN}; A1, A2, A3, A4 = AS
def wm(line, *subs, end=False):
    """The time of the first of these words that the voice track has in this line (whisper spells numbers its own way)."""
    for sub in subs:
        if any(w["line"] == line and sub.lower() in w["w"].lower() for w in WORDS): return wt(line, sub, end=end)
    return LN[line]["start"]
T_SOLD = wm(1, "sold"); T_ONE1 = wm(1, "one", "$1"); T_BILLIONS = wm(1, "billions"); T_HOW = wm(1, "How")
T_PULLED = wm(2, "pulled"); T_DRANK = wm(2, "drank")
T_SIGNED = wm(3, "signed"); T_ONE3 = wm(3, "One", "$1"); T_NOBODY = wm(3, "nobody"); T_END = wm(3, "end")
T_SLICES = wm(4, "slices"); T_TWENTY = wm(4, "twenty", "20"); T_TWO = wm(4, "two"); T_THOUSAND = wm(4, "thousand", "1,000", "1000")
T_EVERY = wm(5, "everywhere"); T_BUILT = wm(5, "built"); T_BEST = wm(5, "Best"); T_RIGHT = wm(5, "Right"); T_WRONG = wm(5, "Wrong")
T_FIXED = wm(6, "fixed"); T_SUGAR = wm(6, "sugar"); T_SHOT = wm(6, "shot"); T_PUSHED = wm(6, "pushed"); T_COURT = wm(6, "court")
T_READ = wm(7, "read"); T_EXIT = wm(7, "exit"); T_PERM = wm(7, "Permanent"); T_BARGAIN = wm(7, "bargain"); T_NEVER = wm(7, "never")
T_DECADES = wm(8, "decades"); T_2010 = wm(8, "2010"); T_BIGGEST = wm(8, "biggest"); T_TWELVE = wm(8, "twelve", "12")
T_FOREVER = wm(9, "Forever"); T_NEXT = wm(9, "Next"); T_TRUCK = wm(9, "truck"); T_DOOR = wm(9, "door"); T_ELSE = wm(9, "probably", "somebody")
C = dict(s1b=T_ONE1 - 0.35, s1c=T_BILLIONS - 0.3, a1=A1["start"] - 0.1, s2=L[2] - 0.12, s3a=L[3] - 0.12, s3b=T_ONE3 - 0.15, s3c=T_NOBODY - 0.2, a2=A2["start"] - 0.1,
         s4a=L[4] - 0.12, s4b=T_TWENTY - 0.25, s5=L[5] - 0.12, s6a=L[6] - 0.12, s6b=T_SUGAR - 0.25, s6c=T_PUSHED - 0.2, s7a=L[7] - 0.12, s7b=T_BARGAIN - 0.25, a3=A3["start"] - 0.1,
         s8a=L[8] - 0.12, s8b=T_2010 - 0.2, s9a=L[9] - 0.12, s9b=T_NEXT - 0.15, s9c=T_ELSE - 0.2, a4=A4["start"] - 0.08)
SHOTS = []
def shot(name, t0, t1, cam, cast=(), props=None, fstop=2.8, focus=None, camfn=None, dip=False):
    SHOTS.append(dict(name=name, t0=t0, t1=t1, cam=cam, cast=cast, props=props, fstop=fstop, focus=focus, camfn=camfn, dip=dip))
def who(p, pos, pose, face, walk=(), talk=(), blink=()):
    return dict(p=p, pos=pos if isinstance(pos, list) else [(0, pos)], pose=pose if isinstance(pose, list) else [(0, pose)], face=face if isinstance(face, list) else [(0, face)], walk=walk, talk=talk, blink=blink)
def hold(p, side, st, o, d=(0, -0.05, 0.02), size=1.0, rot=(0, 0, 0)):
    h = p.hand(side, *st[p.name]); o.location = (h.x + d[0], h.y + d[1], h.z + d[2]); o.scale = (size,) * 3; o.rotation_euler = rot; return h

BO = (DESK[0], 2.5, 0); LA, LB = (XO - 1.3, 1.25, 0), (XO - 1.9, 1.6, 0); HO = (XO + 1.25, 1.0, 0)   # the boss behind his desk, the lawyers, you
# --- line 1: frame one is the whole trade: a dollar held up at the lens, the boss, and the country on his wall. Then the map leaves the wall.
T_AMERICA = wm(1, "America"); LF, LG = (XO - 1.0, 0.55, 0), (XO + 0.75, 0.75, 0)   # the lawyers, close to us, either side of the desk
def p1a(t, st):
    office_dress(t, dollar=False, page=False)
    h = hold(BOSS, "r", st, PAGE, (0.0, -0.06, 0.16), 1.25, (R(90), 0, R(-8)))     # he holds the contract up like a prize
    hold(LAWA, "r", st, DOLLAR, (0.0, -0.06, 0.16), 1.7 + 0.06 * math.sin(t * 7), (0, R(6 * math.sin(t * 5)), 0))
    d = DOLLAR.location; pop(TXT1, t, 0.2, (d[0] + 0.02, d[1] - 0.02, d[2] + 0.5), size=1.0 + 0.04 * math.sin(t * 8))
    k = sm((t - (T_SOLD + 0.15)) / max(0.5, T_AMERICA + 0.1 - T_SOLD - 0.15))     # "sold ... almost all of America": the map goes over the desk
    if k > 0:
        b = Vector(LAWB.hand("l", *st["lawb"])) + Vector((0.1, -0.1, 0.35)); MAPW.location = arc(MAP_HOME, b, k, 0.5)
        MAPW.scale = (1 - 0.62 * k,) * 3; MAPW.rotation_euler = (0, R(-14 * math.sin(k * math.pi)), 0)
t = 0
shot("1a the trade", 0, C["s1b"], [(0, (XO - 0.55, -0.85, 1.32), (XO - 0.45, 2.4, 1.5), 30), (T_SOLD, (XO - 0.4, -1.3, 1.4), (XO - 0.35, 2.4, 1.62), 28), (C["s1b"], (XO - 0.15, -2.0, 1.5), (XO - 0.1, 2.2, 1.5), 27)],
     [who(BOSS, BO, [(0, P(sl=-20, el=-40, sr=118, er=24, lean=4, tilt=-4)), (T_SOLD, P(sl=-20, el=-40, sr=124, er=18, tilt=4)), (T_SOLD + 0.4, P(sl=-150, el=-10, sr=124, er=18, tilt=6, sq=1.04))], [(0, "sly"), (0.9, "happy"), (T_SOLD + 0.2, "grin")], blink=(0.6,)),
      who(LAWA, LF, [(0, P(sr=126, er=14, sl=-10, el=-30, lean=4)), (T_SOLD, P(sr=132, er=10, sl=-10, el=-30, lean=6))], [(0, "grin"), (T_SOLD, "sly")], blink=(1.5,)),
      who(LAWB, LG, [(0, P(sl=-30, el=-40, sr=30, er=40)), (T_SOLD + 0.3, P(sl=-120, el=-30, sr=120, er=30, tilt=-6)), (T_AMERICA + 0.1, P(sl=-100, el=-50, sr=100, er=50, lean=-6, sq=0.97))], [(0, "happy"), (T_SOLD + 0.3, "shock"), (T_AMERICA, "laugh")])], p1a, fstop=4)
def p1b(t, st):
    office_dress(t, dollar=False, wall_map=False); k = (t - (T_ONE1 - 0.25)) / 0.25
    h = Vector(LAWA.hand("r", *st["lawa"])); land = Vector(BILL_HOME)
    DOLLAR.location = arc(h + Vector((0, -0.05, 0.1)), land, sm(k), 0.25) if k < 1 else land
    DOLLAR.scale = (1, 1 + 0.25 * max(0, 1 - abs(k - 1.2) / 0.25), 1) if k >= 1 else (0.8, 0.8, 0.8)
    pop(TXT1, t, T_ONE1 + 0.15, (BILL_HOME[0] + 0.05, DESK[1] + 0.2, DZ + 0.62))
LA1 = (DESK[0] - 0.55, 1.05, 0)
t = C["s1b"]
shot("1b one dollar", C["s1b"], C["s1c"], [(t, (XO + 0.6, -0.1, 1.25), (BILL_HOME[0] - 0.3, DESK[1] + 0.2, 1.12), 36), (C["s1c"], (XO + 0.58, 0.15, 1.22), (BILL_HOME[0] - 0.27, DESK[1] + 0.2, 1.12), 38)],
     [who(BOSS, BO, [(t, P(sl=-60, el=-70, sr=70, er=40)), (T_ONE1 + 0.2, P(sl=-30, el=-90, sr=30, er=90, tilt=-5, sq=1.04))], [(t, "grin"), (T_ONE1 + 0.25, "laugh")]),
      who(LAWA, LA1, [(t, P(sr=96, er=-10, lean=8)), (T_ONE1, P(sr=80, er=20, lean=10)), (T_ONE1 + 0.4, P(sr=20, er=20))], [(t, "sly"), (T_ONE1 + 0.3, "grin")])], p1b, fstop=2.8)
def p1c(t, st):
    office_dress(t, wall_map=False); TXT1.location = (BILL_HOME[0] + 0.05, DESK[1] + 0.2, DZ + 0.62); TXT1.rotation_euler = (R(90), 0, 0)
    k = (t - T_BILLIONS) / 0.3
    if k > 0: TXT1.location = PARK; pop(TXTB, t, T_BILLIONS, (DESK[0] + 0.1, DESK[1] - 0.2, DZ + 1.05 + 0.02 * math.sin(t * 20) * max(0, 1 - k / 3)), size=0.95)
t = C["s1c"]
shot("1c billions", C["s1c"], C["a1"], [(t, (XO + 0.35, -1.5, 1.35), (DESK[0] + 0.1, 2.3, 1.3), 34), (T_BILLIONS + 0.3, (XO + 0.3, -1.1, 1.38), (DESK[0] + 0.1, 2.3, 1.42), 36), (C["a1"], (XO + 0.3, -0.95, 1.38), (DESK[0] + 0.1, 2.3, 1.44), 36)],
     [who(BOSS, BO, [(t, P(sl=-30, el=-90, sr=30, er=90)), (T_BILLIONS + 0.1, P(sl=-70, el=-80, sr=70, er=80, tilt=6, sq=0.95)), (T_HOW, P(sl=-20, el=-20, sr=20, er=20, tilt=-8))], [(t, "laugh"), (T_BILLIONS + 0.05, "shock"), (T_HOW, "worried")])], p1c, fstop=3.2)
t = C["a1"]
shot("a1 bought it", C["a1"], C["s2"], [(t, (XO + 0.95, -0.9, 1.05), (HO[0], 1.0, 1.0), 36), (C["s2"], (XO + 0.98, -0.75, 1.05), (HO[0], 1.0, 1.01), 37)],
     [who(HERO_P, HO, [(t, P(sr=30, er=60)), (t + 0.35, P(sl=-70, el=-50, sr=110, er=30, tilt=7, lean=4))], [(t, "confused"), (t + 0.3, "grin")], talk=[(A1["start"], A1["end"])])],
     lambda t, st: (office_dress(t, wall_map=False), hold(HERO_P, "r", st, DOLLAR2, (0.02, -0.06, 0.12), 0.7)), fstop=2.2)

# --- line 2: a fountain drink
JK = (CTR[0] + 0.5, 2.62, 0.5); HF = (CTR[0] - 0.56, 0.85, 0)
def p2(t, st):
    u = sm((t - (T_PULLED - 0.2)) / 0.3) * (1 - sm((t - (T_PULLED + 0.9)) / 0.3)); TAPH.rotation_euler = (R(-58) * u, 0, 0)
    full = t > T_PULLED + 0.75; g = GL_F if full else GL_E
    if t < T_DRANK - 0.5: g.location = GL_TAP
    else:
        k = sm((t - (T_DRANK - 0.5)) / 0.45); h = Vector(HERO_P.hand("r", *st["hero"])) + Vector((0.02, -0.06, 0.12)); g.location = Vector(GL_TAP).lerp(h, k)
        g.rotation_euler = (0, R(-38) * sm((t - (T_DRANK + 0.15)) / 0.3), 0)
t = C["s2"]
shot("2 the fountain", C["s2"], C["s3a"], [(t, (XF + 0.5, -2.4, 1.55), (XF, 2.2, 1.45), 30), (T_PULLED - 0.3, (XF + 0.3, -0.7, 1.5), (CTR[0] + 0.18, CTR[1], 1.45), 38), (T_PULLED + 0.9, (XF + 0.25, -0.5, 1.48), (CTR[0] + 0.15, CTR[1], 1.4), 40),
                                               (T_DRANK + 0.1, (XF - 0.7, -1.0, 1.2), (HF[0] + 0.1, 1.0, 1.08), 38), (C["s3a"], (XF - 0.72, -0.85, 1.2), (HF[0] + 0.1, 1.0, 1.09), 39)],
     [who(JERK, JK, [(t, P(sl=-20, el=-40, sr=20, er=40)), (T_PULLED - 0.25, P(sl=-120, el=-40, sr=20, er=40, lean=-6)), (T_PULLED + 0.1, P(sl=-96, el=-30, sr=20, er=40, lean=-10)), (T_PULLED + 1.1, P(sl=-20, el=-40, sr=60, er=30))], [(t, "happy"), (T_PULLED, "grin")], blink=(t + 1.0,)),
      who(HERO_P, HF, [(t, P(sr=20, er=30)), (T_DRANK - 0.5, P(sr=70, er=40)), (T_DRANK + 0.1, P(sr=112, er=64, tilt=-10)), (T_DRANK + 1.2, P(sr=60, er=50))], [(t, "happy"), (T_DRANK + 0.1, "look_down"), (T_DRANK + 0.9, "grin")])], p2, fstop=2.8, dip=True)

# --- line 3: two lawyers, a signature, no end date
def p3a(t, st): office_dress(t, dollar=False); hold(LAWA, "r", st, BOTTLE, (0.02, -0.05, 0.14))
t = C["s3a"]
shot("3a the lawyers", C["s3a"], C["s3b"], [(t, (XO - 1.2, -2.4, 1.35), (XO - 1.3, 1.5, 1.12), 30), (T_SIGNED - 0.4, (XO - 0.8, -2.3, 1.4), (XO - 0.75, 1.9, 1.15), 29), (C["s3b"], (XO - 0.5, -1.5, 1.4), (DESK[0] - 0.1, 2.3, 1.2), 33)],
     [who(BOSS, BO, [(t, P(sl=-20, el=-40, sr=20, er=40)), (T_SIGNED - 0.9, P(sl=-80, el=-70, sr=80, er=70, tilt=6)), (T_SIGNED - 0.3, P(sl=-20, el=-60, sr=40, er=96, lean=8))] + [(T_SIGNED - 0.15 + 0.1 * i, P(sl=-20, el=-60, sr=40 + (8 if i % 2 else -6), er=96, lean=8)) for i in range(8)], [(t, "confused"), (T_SIGNED - 0.9, "side_eye"), (T_SIGNED - 0.3, "look_down")]),
      who(LAWA, LA, [(t, P(sr=70, er=50, lean=4)), (t + 1.4, P(sr=96, er=30, lean=6, tilt=4)), (T_SIGNED, P(sr=40, er=60))], [(t, "happy"), (T_SIGNED, "grin")], blink=(t + 0.9,)),
      who(LAWB, LB, [(t, P(sl=-60, el=-60)), (T_SIGNED, P(sl=-150, el=-20, sr=150, er=20, sq=1.05))], [(t, "sly"), (T_SIGNED, "laugh")])], p3a, fstop=3.2, dip=True)
t = C["s3b"]
shot("3b the bill stays", C["s3b"], C["s3c"], [(t, (XO + 0.8, 0.35, 1.12), (BILL_HOME[0], DESK[1], 1.0), 46), (C["s3c"], (XO + 0.78, 0.5, 1.1), (BILL_HOME[0], DESK[1], 1.0), 50)], [],
     lambda t, st: office_dress(t), fstop=2.4)
t = C["s3c"]
shot("3c no end date", C["s3c"], C["a2"], [(t, (DESK[0], 0.7, 1.55), (DESK[0], DESK[1] - 0.2, DZ + 0.05), 50), (T_END, (DESK[0], 0.95, 1.5), (DESK[0], DESK[1] - 0.36, DZ + 0.03), 85), (C["a2"], (DESK[0], 1.0, 1.48), (DESK[0], DESK[1] - 0.37, DZ + 0.03), 92)], [],
     lambda t, st: office_dress(t), fstop=4)
t = C["a2"]
shot("a2 no end date?", C["a2"], C["s4a"], [(t, (XO + 0.95, -0.9, 1.05), (HO[0], 1.0, 1.0), 36), (C["s4a"], (XO + 0.98, -0.75, 1.05), (HO[0], 1.0, 1.01), 37)],
     [who(HERO_P, HO, [(t, P(sr=30, er=60)), (t + 0.3, P(sl=-60, el=-60, sr=60, er=60, tilt=8))], "confused", talk=[(A2["start"], A2["end"])])], lambda t, st: office_dress(t), fstop=2.2)

# --- line 4: slices of the map, then two plants become a thousand
MLA, MLB = (XM - 0.72, 0.2, 0), (XM + 0.7, 0.35, 0)
SL_T = [T_SLICES - 0.5 + 0.42 * i for i in range(6)]
def p4a(t, st):
    sheds(2); hold(LAWA, "r", st, SCIS, (0.06, -0.05, 0.1), 1.0, (0, R(20 * math.sin(t * 14)), 0))
    for i, (q, t0) in enumerate(zip(SLICES, SL_T)):
        k = (t - t0) / 0.55
        if k < 0 or k > 1.6: continue
        a = Vector(LAWB.hand("l" if i % 2 else "r", *st["lawb"])) + Vector((0, -0.06, 0.1)); b = mw(*PTS[2 + i * 9], 0.2)
        q.location = arc(a, b, min(1, k), 0.9); q.rotation_euler = (0, k * 5 * (1 if i % 2 else -1), 0); q.scale = (max(0.001, 1 - sm((k - 1) / 0.5)),) * 3
        if k >= 1: SHEDS[2 + i][0].location = SHEDS[2 + i][1]; SHEDS[2 + i][0].scale = (back(min(1, (k - 1) / 0.3)),) * 3
t = C["s4a"]
shot("4a slices", C["s4a"], C["s4b"], [(t, (XM - 0.2, -4.0, 1.5), (XM, 1.6, 1.5), 28), (C["s4b"], (XM + 0.2, -3.7, 1.7), (XM, 1.9, 1.6), 28)],
     [who(LAWA, MLA, [(t, P(sr=70, er=40))] + [(SL_T[i] - 0.1, P(sr=96, er=20, tilt=(5 if i % 2 else -5))) for i in range(6)], [(t, "sly"), (T_SLICES, "grin")], blink=(t + 1.2,)),
      who(LAWB, MLB, [(t, P(sl=-40, el=-60, sr=40, er=60))] + [x for i in range(6) for x in ((SL_T[i] - 0.15, P(sl=-40, el=-70, sr=40, er=70)), (SL_T[i] + 0.1, P(sl=(-150 if i % 2 else -40), el=-20, sr=(40 if i % 2 else 150), er=20, lean=-5)))], [(t, "happy"), (T_SLICES, "laugh")])], p4a, fstop=4, dip=True)
def t_shed(i):
    if i < 2: return -1
    u = (i - 2) / (len(SHEDS) - 3); return T_TWO + 0.2 + (T_THOUSAND + 0.5 - T_TWO - 0.2) * (u ** 0.55)
def p4b(t, st):
    sheds(0, t, t_shed); n = sum(1 for i in range(len(SHEDS)) if t >= t_shed(i))
    if t < T_THOUSAND - 0.1: pop(N2, t, T_TWO - 0.1, mw(700, 250, 0.75), rot=(R(90) - TILT * 0.4, 0, 0))
    else: pop(N1000, t, T_THOUSAND - 0.1, mw(500, 90, 0.9), rot=(R(90) - TILT * 0.4, 0, 0), size=1.25)
t = C["s4b"]
shot("4b a thousand", C["s4b"], C["s5"], [(t, (XM + 1.5, -1.6, 2.6), mw(710, 340), 46), (T_TWO + 0.6, (XM + 1.2, -2.2, 2.9), mw(650, 320), 38), (T_THOUSAND + 0.3, (XM, -4.2, 3.4), mw(500, 290), 30), (C["s5"], (XM, -4.5, 3.5), mw(500, 280), 30)], [], p4b, fstop=5.6)

# --- line 5: everywhere, on other people's money... wrong
def p5(t, st):
    sheds(len(SHEDS))
    for i, (q, loc) in enumerate(MBOT):
        k = (t - (T_EVERY - 0.3 + 0.045 * i)) / 0.25; q.location = (loc[0], loc[1], loc[2] + 0.03 * abs(math.sin(t * 5 + i))); q.scale = (0.001,) * 3 if k < 0 else (back(min(1, k)),) * 3
    BOSS.root.scale = (GSC,) * 3
    k = sm((t - (T_RIGHT - 0.1)) / (T_WRONG + 0.35 - T_RIGHT))        # the scroll rolls down the map toward us and arrives on "Wrong"
    if t > T_RIGHT - 0.1: STRIP_M.location = (0.1, 1.5 - 4.4 * k, 0.03)
t = C["s5"]
shot("5 everywhere", C["s5"], C["s6a"], [(t, (XM - 0.6, -4.3, 2.6), mw(480, 300), 30), (T_BUILT, (XM - 0.2, -4.9, 2.5), (XM + 0.1, 3.0, 2.3), 27), (T_BEST, (XM, -5.2, 2.5), (XM + 0.2, 3.4, 2.7), 26), (T_RIGHT, (XM, -5.2, 2.5), (XM + 0.2, 3.2, 2.5), 26), (T_WRONG + 0.3, (XM + 0.3, -4.0, 1.9), (XM + 0.1, 1.8, 1.5), 28), (C["s6a"], (XM + 0.3, -3.8, 1.9), (XM + 0.1, 1.8, 1.5), 28)],
     [who(BOSS, [(t, (GIANT[0], GIANT[1], GIANT[2] - 3.2)), (T_BUILT - 0.5, (GIANT[0], GIANT[1], GIANT[2] - 3.2)), (T_BUILT + 0.2, GIANT)], [(t, P(sl=-150, el=-20, sr=150, er=20)), (T_BEST, P(sl=-160, el=10, sr=160, er=-10, sq=1.04)), (T_WRONG, P(sl=-60, el=-90, sr=60, er=90, tilt=-6))],
          [(t, "happy"), (T_BEST, "laugh"), (T_WRONG - 0.05, "shock"), (T_WRONG + 0.7, "worried")])], p5, fstop=5.6)

# --- line 6: the fixed syrup price, then sugar
BR = (TBL[0] + 0.72, 1.35, 0); RA, RB = (XR - 1.0, 1.1, 0), (XR - 1.55, 1.45, 0); JUGP = (TBL[0], TBL[1], TZ + 0.23)
def store(t, st, pull=0.0):
    JUG.location = (JUGP[0] + 0.05 * pull * math.sin(t * 22), JUGP[1], JUGP[2]); LOCK.location = (JUGP[0] - 0.01, JUGP[1] - 0.03, JUGP[2] - 0.12)
    STRIP_R.location = (JUGP[0] - 0.02, JUGP[1] - 0.26, TZ + 0.004); STRIP_R.rotation_euler = (0, 0, R(180)); STRIP_R.scale = (0.8, 1, 1)
    g = sm((t - (T_SHOT - 0.15)) / 0.9); hgt = 0.14 + 0.92 * g
    BAR.location = (XR - 1.6, 3.04, 1.57 + hgt / 2); BAR.scale = (1, 1, hgt); ARROW.location = (XR - 1.6, 3.06, 1.57 + hgt + 0.16); ARROW.rotation_euler = (R(90), 0, 0)
t = C["s6a"]
shot("6a fixed", C["s6a"], C["s6b"], [(t, (TBL[0] + 0.1, -1.3, 1.3), (JUGP[0], JUGP[1], JUGP[2] + 0.1), 40), (T_FIXED + 0.5, (TBL[0] + 0.08, -0.9, 1.26), (JUGP[0], JUGP[1], JUGP[2] + 0.12), 44), (C["s6b"], (TBL[0] + 0.08, -0.8, 1.26), (JUGP[0], JUGP[1], JUGP[2] + 0.12), 44)], [],
     lambda t, st: (store(t, st), pop(FIXED, t, T_FIXED, (JUGP[0] - 0.02, JUGP[1] - 0.06, JUGP[2] + 0.5), size=0.85)), fstop=2.8, dip=True)
t = C["s6b"]
shot("6b sugar", C["s6b"], C["s6c"], [(t, (XR - 0.7, -2.2, 1.6), (XR - 1.25, 3.0, 1.75), 30), (T_SHOT + 0.8, (XR - 0.8, -1.9, 1.7), (XR - 1.3, 3.0, 1.9), 31), (C["s6c"], (XR - 0.8, -1.8, 1.7), (XR - 1.3, 3.0, 1.92), 31)],
     [who(BOSS, (XR - 0.75, 1.7, 0), [(t, P(sl=-20, el=-20, sr=20, er=20)), (T_SHOT, P(sl=-150, el=-20, sr=150, er=20, tilt=-8, sq=1.05))], [(t, "neutral"), (T_SHOT - 0.05, "shock")])],
     lambda t, st: store(t, st), fstop=3.2)
t = C["s6c"]
shot("6c the pull", C["s6c"], C["s7a"], [(t, (XR - 0.1, -3.3, 1.4), (XR - 0.15, 1.4, 1.08), 28), (T_COURT, (XR - 0.25, -3.0, 1.38), (XR - 0.3, 1.4, 1.08), 28), (C["s7a"], (XR - 0.3, -2.9, 1.38), (XR - 0.35, 1.4, 1.08), 28)],
     [who(BOSS, BR, [(t, P(sl=-96, el=-10, sr=30, er=30, lean=-8))] + [(t + 0.2 + 0.16 * i, P(sl=-96, el=(-10 if i % 2 else -24), sr=30, er=30, lean=(-14 if i % 2 else -6), sq=(0.97 if i % 2 else 1.02))) for i in range(12)], [(t, "worried"), (T_COURT, "shock")]),
      who(LAWA, RA, [(t, P(**ARMS_X)), (T_COURT - 0.2, P(sl=42, el=96, sr=110, er=10, tilt=4))], [(t, "side_eye"), (T_COURT - 0.2, "sly")]),
      who(LAWB, RB, P(**ARMS_X), [(t, "neutral"), (T_COURT, "grin")])],
     lambda t, st: store(t, st, 1.0), fstop=3.2)

# --- line 7: the judge finds no exit
JG = (BEN[0] - 0.5, BEN[1] + 0.75, 1.0); KB = (XC - 1.15, 0.9, 0); KA, KL = (XC + 0.95, 0.95, 0), (XC + 1.5, 1.3, 0); HK = (XC - 0.4, -0.6, 0)
JSC = 1.4
def court(t, st, t_roll, gavel=True):
    JUDGE.root.scale = (JSC,) * 3
    k = sm((t - t_roll) / 1.6)
    if t >= t_roll - 0.3:
        DROP.location = (BEN[0] + 0.25, BEN[1] - 0.47, BZ / 2 + 0.04); STRIP_C.location = (BEN[0] + 0.25, BEN[1] - 0.5 - 9.5 * k, 0.012)
    if gavel and "judge" in st:
        hit = max(0, 1 - abs(t - T_PERM) / 0.14); h = JUDGE.hand("r", *st["judge"]); GAVEL.location = (JG[0] + (h.x - JG[0]) * JSC + 0.14, h.y - 0.08, JG[2] + (h.z - JG[2]) * JSC + 0.14); GAVEL.scale = (1.4,) * 3; GAVEL.rotation_euler = (0, R(-50 + 70 * hit), 0)
    if t >= T_PERM: pop(PERM, t, T_PERM, (XC, 1.5, 2.02), size=1.25 + 0.03 * math.sin(t * 9))       # across the room, above every head and below the judge's face
t = C["s7a"]
shot("7a the judge reads", C["s7a"], C["s7b"], [(t, (XC + 0.2, -4.4, 1.5), (XC, 2.6, 1.9), 28), (T_READ + 0.6, (XC + 0.4, -3.0, 0.7), (XC + 0.2, 2.4, 1.7), 26), (T_EXIT, (XC + 0.5, -2.6, 0.5), (XC + 0.2, 2.4, 1.6), 24), (T_PERM + 0.2, (XC + 0.1, -3.6, 1.6), (XC, 2.5, 1.6), 28), (C["s7b"], (XC + 0.1, -3.4, 1.6), (XC, 2.5, 1.62), 28)],
     [who(JUDGE, JG, [(t, P(sl=-30, el=-70, sr=30, er=70, lean=6)), (T_PERM - 0.25, P(sl=-30, el=-70, sr=150, er=10, tilt=-4)), (T_PERM, P(sl=-30, el=-70, sr=70, er=30, lean=10)), (T_PERM + 0.5, P(sl=-30, el=-70, sr=40, er=60))], [(t, "look_down"), (T_EXIT - 0.2, "side_eye"), (T_PERM - 0.2, "neutral")], blink=(t + 1.1,)),
      who(BOSS, KB, [(t, P(sl=-20, el=-40, sr=20, er=40)), (T_PERM, P(sl=-150, el=-20, sr=150, er=20, sq=0.94, tilt=-8))], [(t, "worried"), (T_PERM, "shock")]),
      who(LAWA, KA, P(**ARMS_X), [(t, "sly"), (T_PERM, "grin")]), who(LAWB, KL, [(t, P(**ARMS_X)), (T_PERM + 0.1, P(sl=-150, el=-20, sr=150, er=20, sq=1.05))], [(t, "happy"), (T_PERM, "laugh")])],
     lambda t, st: court(t, st, T_READ + 0.2), fstop=4, dip=True)
t = C["s7b"]
shot("7b never walk away", C["s7b"], C["a3"], [(t, (XC - 1.2, -1.6, 1.15), (KB[0], 0.9, 1.0), 34), (T_NEVER, (XC - 1.0, -1.9, 0.6), (KB[0] + 0.5, 0.9, 0.7), 28), (C["a3"], (XC - 0.95, -2.0, 0.55), (KB[0] + 0.6, 0.9, 0.68), 28)],
     [who(BOSS, [(t, KB), (T_NEVER - 0.2, KB), (T_NEVER + 0.6, (KB[0] - 0.5, 0.9, 0)), (T_NEVER + 0.9, (KB[0] - 0.42, 0.9, 0))], [(t, P(sl=-60, el=-60, sr=60, er=60)), (T_NEVER, P(sl=-30, el=-30, sr=100, er=10, lean=-12))], [(t, "worried"), (T_NEVER + 0.6, "shock")], walk=((T_NEVER - 0.2, T_NEVER + 0.6),))],
     lambda t, st: (court(t, st, T_READ + 0.2, gavel=False), STRIP_R.__setattr__("location", PARK)), fstop=3.2)
t = C["a3"]
shot("a3 forever forever", C["a3"], C["s8a"], [(t, (XC - 0.1, -2.5, 1.05), (HK[0], -0.6, 1.0), 36), (C["s8a"], (XC - 0.08, -2.35, 1.05), (HK[0], -0.6, 1.01), 37)],
     [who(HERO_P, HK, [(t, P(sr=30, er=60)), (t + 0.3, P(sl=-110, el=-30, sr=110, er=30, tilt=-8))], [(t, "shock"), (t + 0.9, "confused")], talk=[(A3["start"], A3["end"])])],
     lambda t, st: court(t, st, T_READ + 0.2, gavel=False), fstop=2.2)

# --- line 8: one dollar on one pan; what it cost, piece by piece, on the other
PB_T = [T_DECADES - 0.3 + (T_2010 - 0.5 - T_DECADES) * i / 6 for i in range(7)] + [T_BIGGEST + 0.1]
QB = (XQ - 0.8, 0.9, 0)
def tilt8(t):
    a = -7.0                                                             # the dollar alone: its pan is the low one
    for i, t0 in enumerate(PB_T):
        k = (t - t0 - 0.45) / 0.3
        if k > 0: a += (11.0 if i == 7 else 3.2) * back(min(1, k), 2.2)
    return a + 0.5 * math.sin(t * 2.3)
def p8(t, st):
    left, right = scales(t, tilt8(t))
    DOLLAR.location = (left.x, left.y - 0.06, left.z + 0.19); DOLLAR.scale = (1.5, 1.5, 1.5)
    for i, (sack, t0) in enumerate(zip(QSACK, PB_T)):
        k = (t - t0) / 0.45; big = i == 7; sz = 2.1 if big else 1.0
        if k < 0: continue
        home = right + Vector(((-0.3, 0.05, 0.32, -0.12, 0.2, -0.28, 0.12, 0.0)[i], -0.05 - 0.012 * i, (0.26, 0.26, 0.26, 0.62, 0.62, 0.3, 0.95, 0.6 * sz)[i] * (1 if not big else 1)))
        sack.location = arc(home + Vector((1.6, 0, 3.4)), home, min(1, k), 0.2) if k < 1 else home
        sack.rotation_euler = (0, (1 - min(1, k)) * 3 + (0.3 if i % 2 else -0.3) * (0 if big else 1), 0); sack.scale = (sz * (1 + 0.12 * max(0, 1 - abs(k - 1.15) / 0.2)),) * 3
    if t >= T_TWELVE - 0.05: pop(N12, t, T_TWELVE - 0.05, (XQ, 1.9, 4.2), size=1.6 + 0.04 * math.sin(t * 9))
t = C["s8a"]
shot("8a piece by piece", C["s8a"], C["s8b"], [(t, (XQ - 0.3, -3.6, 1.6), (XQ - 0.2, 2.0, 2.0), 34), (C["s8b"], (XQ + 0.1, -4.2, 1.7), (XQ, 2.0, 2.1), 34)],
     [who(BOSS, QB, [(t, P(sl=-20, el=-40, sr=20, er=40))] + [(PB_T[i] + 0.4, P(sl=-60, el=-80, sr=60, er=80, tilt=(-8 if i % 2 else 8), sq=(0.96 if i % 2 else 1.0))) for i in range(7)], [(t, "happy"), (PB_T[1], "confused"), (PB_T[3], "worried"), (PB_T[5], "shock")])], p8, fstop=4, dip=True)
t = C["s8b"]
shot("8b twelve billion", C["s8b"], C["s9a"], [(t, (XQ + 0.4, -3.3, 1.6), (XQ + 0.5, 2.0, 1.9), 34), (T_TWELVE - 0.1, (XQ + 0.05, -4.3, 1.6), (XQ, 2.0, 2.2), 34), (T_TWELVE + 0.05, (XQ + 0.05, -4.42, 1.56), (XQ, 2.0, 2.3), 33), (C["s9a"], (XQ, -4.7, 1.6), (XQ, 2.0, 2.35), 33)],
     [who(BOSS, QB, [(t, P(sl=-60, el=-80, sr=60, er=80)), (T_BIGGEST + 0.5, P(sl=-150, el=-20, sr=150, er=20, tilt=-10, sq=1.06)), (T_TWELVE, P(sl=-70, el=-100, sr=70, er=100, tilt=-12, sq=0.9))], [(t, "worried"), (T_BIGGEST + 0.5, "shock")])], p8, fstop=4)

# --- line 9: the dollar is still there; outside, the truck is somebody else's
HW = (XO + 1.15, 2.5, 0)
def p9(t, st, truck=True):
    office_dress(t); STRIP_O.location = (PG_HOME[0], PG_HOME[1] - 0.24, DZ + 0.035); STRIP_O.rotation_euler = (0, 0, R(180)); STRIP_O.scale = (1, 1, 1)
    if truck:                                                    # it rolls in, is square in the pane on "door", then creeps on
        k = sm((t - (T_TRUCK - 0.3)) / max(0.4, T_DOOR - 0.25 - (T_TRUCK - 0.3)))
        TRUCK.location = (WIN[0] + 3.5 - 3.3 * k - 0.12 * max(0, t - T_DOOR), 5.0, 1.4 + TRUCK_H / 2 + 0.008 * math.sin(t * 30)); TRUCK.scale = (-1, 1, 1)
t = C["s9a"]
shot("9a forever was", C["s9a"], C["s9b"], [(t, (XO + 0.9, 0.3, 1.1), (BILL_HOME[0], DESK[1], 1.0), 44), (T_FOREVER, (XO + 0.3, -0.9, 1.5), (DESK[0], DESK[1] - 0.6, 0.7), 30), (C["s9b"], (XO + 0.25, -1.3, 1.6), (DESK[0], DESK[1] - 0.9, 0.6), 28)], [],
     lambda t, st: p9(t, st, False), fstop=3.2, dip=True)
t = C["s9b"]
shot("9b the truck", C["s9b"], C["s9c"], [(t, (XO + 1.7, -0.5, 1.5), (XO + 1.7, 3.0, 1.55), 32), (T_DOOR - 0.2, (XO + 2.2, 0.4, 1.95), (WIN[0] + 0.2, 5.0, 2.05), 31), (C["s9c"], (XO + 2.2, 0.6, 1.95), (WIN[0] + 0.15, 5.0, 2.05), 32)],
     [who(HERO_P, HW, [(t, P(sr=20, er=30)), (T_TRUCK, P(sr=120, er=20, tilt=6))], [(t, "neutral"), (T_TRUCK, "side_eye"), (T_DOOR, "confused")])], lambda t, st: p9(t, st), fstop=5.6)
t = C["s9c"]
shot("9c somebody else's", C["s9c"], C["a4"], [(t, (XO + 0.85, 0.2, 1.12), (BILL_HOME[0], DESK[1], 1.0), 44), (C["a4"], (XO + 0.82, 0.4, 1.1), (BILL_HOME[0], DESK[1], 1.0), 50)], [],
     lambda t, st: p9(t, st), fstop=2.4)
t = C["a4"]
shot("a4 it is", C["a4"], DUR + 1, [(t, (XO + 0.9, -0.3, 1.2), (XO + 1.05, 2.3, 1.08), 34), (DUR, (XO + 0.92, 0.0, 1.18), (XO + 1.05, 2.3, 1.08), 36)],
     [who(HERO_P, HW, [(t, P(sr=120, er=20, tilt=6)), (t + 0.3, P(sl=-40, el=-70, sr=40, er=70, tilt=-6))], [(t, "confused"), (A4["end"], "happy")], talk=[(A4["start"], A4["end"])])], lambda t, st: p9(t, st), fstop=2.8)

# ------------------------------------------------------------------ second angles: no shot holds one view for more than about three seconds
BH = (GIANT[0], GIANT[1], GIANT[2] + 1.14 * GSC)                       # the giant's face
ins(T_BEST - 0.1, T_RIGHT - 0.1, [(T_BEST - 0.1, (XM + 0.5, -2.2, 3.0), BH, 44), (T_RIGHT - 0.1, (XM + 0.45, -1.9, 3.0), BH, 46)], 4)                      # the boss, delighted
_j = (JG[0], JG[1], JG[2] + 1.14 * JSC)
ins(T_EXIT - 0.5, T_PERM - 0.3, [(T_EXIT - 0.5, (XC + 0.3, -1.2, 2.35), _j, 44), (T_PERM - 0.3, (XC + 0.25, -1.0, 2.35), _j, 46)], 3.2)                      # the judge looks up from the page
ins(PB_T[3] - 0.1, PB_T[5] + 0.1, [(PB_T[3] - 0.1, (XQ - 1.45, -0.6, 2.1), (XQ - 1.3, 2.0, 2.3), 40), (PB_T[5] + 0.1, (XQ - 1.45, -0.4, 2.3), (XQ - 1.3, 2.0, 2.6), 42)], 2.8)                # the dollar, riding its pan up

# ------------------------------------------------------------------ apply one time
cam_d = bpy.data.cameras.new("CAM"); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36; cam_d.clip_start = 0.05; cam_d.clip_end = 500; cam_d.dof.use_dof = True
CAMO = bpy.data.objects.new("CAM", cam_d); COL.objects.link(CAMO); S.camera = CAMO
LIGHTS = [o for o in bpy.data.objects if o.type == 'LIGHT']
LOOSE = ([PAGE, DOLLAR, DOLLAR2, BOTTLE, TXT1, TXTB, TRUCK, STRIP_O, GL_E, GL_F, SCIS, N2, N1000, N12, N2010, STRIP_M, BAR, ARROW, JUG, LOCK, FIXED, STRIP_R, GAVEL, PERM, STRIP_C, DROP]
         + MSACK + QSACK + SLICES + [o for pr in PANS for o in pr] + [q for q, _ in MBOT] + [d for d, _, _ in PATCH])
def shot_at(t):
    for s in SHOTS:
        if s["t0"] <= t < s["t1"]: return s
    return SHOTS[-1]
def apply(t):
    s = shot_at(t)
    for p in CAST: p.root.location = PARK; p.root.scale = (1, 1, 1)
    for o in LOOSE: o.location = PARK; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    TAPH.rotation_euler = (0, 0, 0); SPIV.rotation_euler = (0, 0, 0)
    loc, tgt, lens, fst = cam_at(s, t)
    loc = (loc[0] + 0.01 * math.sin(t * 1.3), loc[1], loc[2] + 0.007 * math.sin(t * 1.9 + 1))
    CAMO.location = loc; aim(CAMO, tgt); cam_d.lens = lens
    cam_d.dof.focus_distance = s["focus"] or (Vector(tgt) - Vector(loc)).length; cam_d.dof.aperture_fstop = fst
    st = {}
    for c in s["cast"]:
        p = c["p"]; pos = track(c["pos"], t); pose = dict(track(c["pose"], t)); ph = t * math.tau
        pose["bob"] += 0.008 * math.sin(ph * 0.55 + p.phase); pose["tilt"] += 1.6 * math.sin(ph * 0.4 + p.phase)
        if any(a <= t < b for a, b in c["walk"]):
            w = ph * 2.2; pose["hl"] = 7 * math.sin(w); pose["hr"] = -7 * math.sin(w); pose["liftl"] = max(0, math.sin(w)); pose["liftr"] = max(0, -math.sin(w)); pose["bob"] += 0.03 * abs(math.sin(w)); pose["lean"] += 4
        yaw = math.atan2(loc[0] - pos[0], -(loc[1] - pos[1])) * 0.85
        p.root.location = pos; p.root.rotation_euler = (0, 0, yaw)
        p.body.location = (0, 0, pose["bob"]); p.body.rotation_euler = (0, R(-pose["lean"]), 0); p.body.scale = (2 - pose["sq"], 1, pose["sq"]); p.neck.rotation_euler = (0, R(-pose["tilt"]), 0)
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
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["sheet"]; mode = ARGS[0]
if mode == "events":
    ev = dict(dur=DUR, draft=DRAFT, cuts=all_cuts(SHOTS), dips=[round(s["t1"], 3) for s in SHOTS if s["dip"]], shots=[[s["name"], round(s["t0"], 2), round(s["t1"], 2)] for s in SHOTS],
              sfx=[["paper", 0.3], ["pop", T_ONE1], ["boom", T_BILLIONS], ["pop", T_PULLED + 0.75], ["paper", T_SIGNED - 0.15], ["pop", T_ONE3], ["pop", T_END]]
                  + [["paper", x] for x in SL_T] + [["pop", T_TWO], ["boom", T_THOUSAND], ["pop", T_EVERY], ["paper", T_WRONG], ["boom", T_WRONG], ["pop", T_FIXED], ["boom", T_SHOT + 0.3], ["paper", T_READ + 0.2],
                     ["boom", T_PERM]] + [["cash", x + 0.45] for x in PB_T] + [["pop", T_2010], ["boom", T_TWELVE], ["paper", C["s9a"] + 0.2], ["pop", T_DOOR]])
    json.dump(ev, open(os.path.join(OUT, "events.json"), "w"), indent=1); print("events written")
elif mode in ("stills", "sheet"):
    d = os.path.join(FILM, "stills"); os.makedirs(d, exist_ok=True)
    ts = [float(x) for x in ARGS[1].split(",")] if mode == "stills" else [round(s["t0"] + (min(s["t1"], DUR) - s["t0"]) * k, 2) for s in SHOTS for k in ((0.5,) if s["t1"] - s["t0"] < 1.6 else (0.2, 0.8))]
    sc = int(ARGS[-1]) if len(ARGS) > (2 if mode == "stills" else 1) else 40
    for t in ts: render(t, os.path.join(d, f"t{t:05.2f}.png"), sc)
elif mode == "preview":                                              # motion check: every third frame, small, into film/preview
    a, b = (float(ARGS[1]), min(float(ARGS[2]), DUR)) if len(ARGS) > 2 else (0.0, DUR); sc = int(ARGS[3]) if len(ARGS) > 3 else 25
    d = os.path.join(FILM, "preview"); os.makedirs(d, exist_ok=True)
    for fr in range(int(round(a * FPS)), int(round(b * FPS)), 3):
        p = os.path.join(d, f"f{fr:04d}.png")
        if not os.path.exists(p): render(fr / FPS, p, sc)
elif mode == "anim":
    a, b = float(ARGS[1]), min(float(ARGS[2]), DUR); sc = int(ARGS[3]) if len(ARGS) > 3 else 100
    d = os.path.join(FILM, "frames" if sc == 100 else f"frames{sc}"); os.makedirs(d, exist_ok=True)
    for fr in range(int(round(a * FPS)), int(round(b * FPS))):
        p = os.path.join(d, f"f{fr:04d}.png")
        if not os.path.exists(p): render(fr / FPS, p, sc)
print("FILM_DONE", mode)
