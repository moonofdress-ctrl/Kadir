"""Netflix Never Sold You a Show. The whole Short, timed to audio/timeline.json.

Run from channel-system/shorts (PowerShell):
  $env:SHORT_EP = (Resolve-Path netflix-money).Path
  blender --background --factory-startup --python netflix-money/film3d/film.py -- sheet | stills 1.0,3.5 [scale%] | anim <t0> <t1> [scale%] | events
The helpers, the puppet class and the hero come from credit-card-money/test3d (scene.py, board.py, film.py above its shots).
Every frame is a pure function of its time."""
import os, sys
HERE_N = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.dirname(os.path.dirname(HERE_N))
os.environ.setdefault("SHORT_EP", os.path.join(SHORTS, "netflix-money"))
_base = os.path.join(SHORTS, "credit-card-money", "test3d", "film.py")
_src = open(_base, encoding="utf-8").read().split("# ------------------------------------------------------------------ more things that move")[0]
__file__ = _base
exec(compile(_src, _base, "exec"))
XL, XF, XB, XM = 200.0, 240.0, 280.0, 320.0                            # living room, film lot, city block, remote close-up
def A(n): return art(n) or T("hand.png")
def asp(n, d=1.0): return ART.get(n, d)

SHOW_P = Puppet("show", 0.27, tx(art("showman_torso"), "torso_suit.png"), 0.36, 0.36 / asp("showman_torso", 0.62), 0.68, T("shoe_black.png"),
                [(art("showman_hair"), 0.92, 0.0, 0.3, 0), (art("showman_shades"), 0.72, 0.0, -0.085, 0)], up=0.27, fore=0.26)
BUD_P = Puppet("bud", 0.17, tx(art("buddy_hoodie"), "torso_hoodie.png"), 0.46, 0.46 / asp("buddy_hoodie", 1.0), 0.72, T("shoe_white.png"),
               [(art("customer_cap"), 0.82, 0.0, 0.43, 0)])
CAST = (HERO_P, SHOW_P, BUD_P)
for p in (BANK_P, OWN_P, CUS_P): p.root.location = PARK

# ------------------------------------------------------------------ SET: the living room
M_LW = mat("M_lwall", (0.05, 0.12, 0.16), 0.85); M_LF = checker_mat("M_lfloor", (0.2, 0.11, 0.07), (0.24, 0.14, 0.09), 1.6, 0.5)
M_SOFA = mat("M_sofa", (0.62, 0.2, 0.12), 0.8); M_SOFA2 = mat("M_sofa2", (0.5, 0.15, 0.09), 0.8); M_RUG = mat("M_rug", (0.3, 0.24, 0.18), 0.95)
M_TVB = mat("M_tvb", (0.03, 0.03, 0.05), 0.35); M_CITYW = mat("M_cityw", (0.1, 0.16, 0.4), 0.3, emit=1.3, emit_col=(0.2, 0.35, 0.9))
M_TV = mat("M_tvscreen", (0.3, 0.02, 0.06), 0.3, emit=1.1, emit_col=(0.95, 0.1, 0.24))
TVN = M_TV.node_tree.nodes["Principled BSDF"]
SY, SEAT = 2.0, 0.44; SEAT_H, SEAT_B = XL - 1.55, XL - 0.3                # sofa depth line, seat height, the two seats
TVP = (XL + 1.55, 2.2, 0); TVYAW = R(-28)
def build_living():
    box("lv_floor", (9, 9, 0.1), (XL, 0.5, -0.05), M_LF); box("lv_back", (9, 0.3, 5), (XL, 3.3, 2.5), M_LW)
    box("lv_left", (0.3, 9, 5), (XL - 3.3, 0.5, 2.5), M_LW); box("lv_right", (0.3, 9, 5), (XL + 3.3, 0.5, 2.5), M_LW); box("lv_ceil", (9, 9, 0.2), (XL, 0.5, 4.4), M_LW)
    box("lv_skirt", (9, 0.08, 0.16), (XL, 3.13, 0.08), M_WOOD); box("lv_rug", (3.6, 2.4, 0.02), (XL - 0.3, 1.0, 0.01), M_RUG)
    box("lv_win", (1.7, 0.05, 1.5), (XL - 2.0, 3.14, 2.3), M_CITYW)
    for dx in (-0.88, 0, 0.88): box(f"lv_wm_{dx}", (0.07, 0.08, 1.6), (XL - 2.0 + dx, 3.12, 2.3), M_WOOD)
    box("lv_wsill", (1.9, 0.18, 0.07), (XL - 2.0, 3.08, 1.5), M_WOOD); box("lv_whead", (1.9, 0.1, 0.07), (XL - 2.0, 3.1, 3.08), M_WOOD)
    # sofa
    box("sofa_seat", (2.3, 0.95, SEAT), (XL - 0.9, SY, SEAT / 2), M_SOFA, bevel=0.06); box("sofa_back", (2.3, 0.28, 1.0), (XL - 0.9, SY + 0.5, 0.5), M_SOFA2, bevel=0.08)
    for sx in (-1.25, 1.25): box(f"sofa_arm_{sx}", (0.28, 1.0, 0.66), (XL - 0.9 + sx, SY, 0.33), M_SOFA2, bevel=0.08)
    for i, x in enumerate((XL - 1.45, XL - 0.35)): box(f"sofa_cush_{i}", (1.02, 0.2, 0.52), (x, SY + 0.32, SEAT + 0.3), M_SOFA, rot=(R(-12), 0, 0), bevel=0.08)
    box("sofa_pillow", (0.42, 0.14, 0.4), (XL - 1.9, SY + 0.2, SEAT + 0.24), mat("M_pillow", (0.1, 0.5, 0.5), 0.9), rot=(R(-14), 0, R(12)), bevel=0.08)
    # coffee table
    box("ct_top", (1.4, 0.62, 0.05), (XL - 0.7, 0.6, 0.38), M_WOOD2, bevel=0.015)
    for sx in (-0.6, 0.6):
        for sy in (0.38, 0.82): box(f"ct_leg_{sx}_{sy}", (0.05, 0.05, 0.36), (XL - 0.7 + sx, sy, 0.18), M_WOOD)
    cyl("mug", 0.045, 0.1, (XL - 0.25, 0.7, 0.455), mat("M_mug", (0.9, 0.85, 0.75), 0.4), verts=20)
    # TV on a low stand, turned toward the sofa and the camera
    tv = empty("tv_root", TVP); tv.rotation_euler = (0, 0, TVYAW)
    box("tv_stand", (1.7, 0.42, 0.45), (0, 0.05, 0.225), M_WOOD, parent=tv, bevel=0.02); box("tv_neck", (0.22, 0.1, 0.16), (0, 0.05, 0.52), M_TVB, parent=tv)
    box("tv_body", (1.62, 0.07, 0.96), (0, 0.05, 1.06), M_TVB, parent=tv, bevel=0.015); box("tv_screen", (1.52, 0.02, 0.86), (0, 0.005, 1.06), M_TV, parent=tv)
    scr = empty("tv_scr", (0, -0.03, 1.06), tv)
    light("lv_tvglow", 'AREA', (XL + 0.9, 1.6, 1.1), 55, (1.0, 0.25, 0.4), 1.2, rot=(R(90), 0, TVYAW + R(180)))
    # floor lamp, plant, shelf, calendar
    cyl("fl_post", 0.02, 1.7, (XL - 2.75, 2.5, 0.85), M_BRASS, verts=10); cyl("fl_base", 0.16, 0.03, (XL - 2.75, 2.5, 0.015), M_BRASS); cyl("fl_shade", 0.22, 0.3, (XL - 2.75, 2.5, 1.8), mat("M_shade", (1, 0.8, 0.5), 0.6, emit=2.2, emit_col=(1, 0.7, 0.35)))
    light("lv_lamp", 'POINT', (XL - 2.6, 2.3, 1.7), 140, (1, 0.75, 0.45), 0.3)
    box("lv_shelf", (1.5, 0.24, 0.05), (XL + 0.9, 3.05, 2.9), M_WOOD)
    for i, cc in enumerate(((0.8, 0.3, 0.2), (0.2, 0.4, 0.6), (0.9, 0.7, 0.2), (0.3, 0.6, 0.4), (0.6, 0.3, 0.6))):
        box(f"lv_book_{i}", (0.07, 0.18, 0.26 + 0.04 * (i % 3)), (XL + 0.35 + 0.1 * i, 3.05, 3.06 + 0.02 * (i % 3)), mat(f"M_book{i}", cc, 0.8))
    cyl("lv_pot", 0.2, 0.36, (XL + 2.8, 2.7, 0.18), M_POT)
    for i in range(8):
        a = i / 8 * math.tau; box(f"lv_leaf_{i}", (0.14, 0.02, 0.8), (XL + 2.8 + 0.16 * math.cos(a), 2.7 + 0.16 * math.sin(a), 0.75), M_LEAF, rot=(R(20) * math.sin(a), R(-20) * math.cos(a), a), bevel=0.01)
    k = light("living_key", 'AREA', (XL - 1.5, -3.2, 3.4), 210, (0.75, 0.82, 1.0), 3.0); aim(k, (XL - 0.3, 1.6, 0.9))
    f2 = light("living_fill2", 'AREA', (XL + 2.6, -1.5, 1.6), 60, (1.0, 0.5, 0.5), 2.5); aim(f2, (XL - 0.6, 1.8, 0.9))
    light("living_rim", 'AREA', (XL - 0.9, 3.0, 2.6), 120, (0.5, 0.7, 1.0), 1.5, rot=(R(-60), 0, 0))
    return tv, scr
TV, SCR = build_living()
# painted dressing, used when the pictures exist
def dress(n, name, w, loc, emit=0.35):
    return quad(n, w, w / asp(name, 1.0), img_mat(art(name), emit=emit), loc=loc) if art(name) else None
dress("lv_poster_a", "wall_poster_a", 0.78, (XL - 0.85, 3.13, 2.5)); dress("lv_poster_b", "wall_poster_b", 0.7, (XL + 2.4, 3.13, 2.35))
dress("lv_plant", "houseplant", 1.0, (XL + 2.7, 2.55, 0.62)); dress("lv_pizza", "pizza_box", 0.46, (XL - 0.3, 0.66, 0.55)); dress("lv_blanket", "throw_blanket", 0.62, (XL - 0.05, SY + 0.33, 0.86))
HOME_T = quad("hero_home", 0.455 * asp("hero_home_torso", 0.94), 0.455, img_mat(art("hero_home_torso"), emit=0.38), parent=HERO_P.body, loc=HERO_P.torso.location) if art("hero_home_torso") else None
CAL = quad("lv_cal", 0.6, 0.6 / asp("calendar", 1.0), img_mat(A("calendar"), emit=0.35), loc=(XL + 0.15, 3.12, 2.15))
CALPG = [quad(f"lv_calpg_{i}", 0.56, 0.5, img_mat(A("calendar"), emit=0.35), loc=PARK) for i in range(3)]
WALLET = quad("wallet", 0.36, 0.36 / asp("wallet", 1.2), img_mat(A("wallet"), emit=0.35), loc=(XL - 1.0, 0.55, 0.52))
POPCORN = quad("popcorn", 0.3, 0.3 / asp("popcorn", 0.8), img_mat(A("popcorn"), emit=0.35), loc=PARK)
LEGS = {n: quad(f"sitlegs_{n}", 0.3, 0.35, img_mat(T("sit_legs.png"), emit=0.25), loc=PARK) for n in ("hero", "bud")}
def seat(p, x): return (x, SY - 0.2, SEAT - p.HIP + 0.03)
def sit_legs(n, x): LEGS[n].location = (x, SY - 0.5, SEAT - 0.19)
def scr_w(lx, lz, off=-0.03):
    """A point on the TV screen (lx right, lz up from its centre) in world space."""
    c, s_ = math.cos(TVYAW), math.sin(TVYAW); return Vector((TVP[0] + lx * c - off * s_, TVP[1] + lx * s_ + off * c, 1.06 + lz))
# things that live on the screen
CLIFF = quad("scr_cliff", 1.1, 0.82, img_mat(T("cliff.png"), emit=0.5), parent=SCR, loc=PARK)
HANGER = quad("scr_hanger", 0.2, 0.35, img_mat(T("hanger.png"), emit=0.6), parent=SCR, loc=PARK)
POSTER = quad("scr_poster", 0.8 * asp("soda_poster", 0.75), 0.8, img_mat(A("soda_poster"), emit=0.9), parent=SCR, loc=PARK)
M_UI = mat("M_ui", (1, 1, 1), 0.4, emit=5)
BAR_BG = box("scr_bar_bg", (1.2, 0.006, 0.05), PARK, mat("M_uibg", (0.2, 0.2, 0.25), 0.5, emit=0.4), parent=SCR); BAR = box("scr_bar", (1.2, 0.008, 0.05), PARK, M_UI, parent=SCR)
RINGC = torus("scr_ring", 0.2, 0.022, PARK, M_UI, rot=(R(90), 0, 0), parent=SCR)
NUMS = {n: text3d(f"scr_num_{n}", str(n), 0.24, M_UI, PARK) for n in (3, 2, 1)}
for o in NUMS.values(): o.parent = SCR
PLAY = cyl("scr_play", 0.16, 0.01, PARK, M_UI, rot=(R(90), 0, R(-90)), parent=SCR, verts=3)
TILES = []                                                           # a home screen of plain coloured tiles: no logo, no titles
for _i, (_lx, _lz, _w, _h, _c) in enumerate([(-0.3, 0.17, 0.84, 0.38, (0.25, 0.5, 1.0)), (0.46, 0.17, 0.5, 0.38, (0.9, 0.3, 0.6))] + [(-0.6 + 0.3 * _k, -0.12 - 0.19 * _r, 0.26, 0.15, _cc) for _r in range(2) for _k, _cc in enumerate(((1, 0.55, 0.1), (0.3, 0.85, 0.5), (0.9, 0.25, 0.6), (0.3, 0.6, 1.0), (1, 0.85, 0.2)))]):
    TILES.append((box(f"scr_tile_{_i}", (_w, 0.006, _h), PARK, mat(f"M_tile{_i}", _c, 0.4, emit=1.2, emit_col=_c), parent=SCR), (_lx, -0.004, _lz)))

# ------------------------------------------------------------------ SET: the film lot
def build_lot():
    M_ASPH = mat("M_asph", (0.05, 0.055, 0.07), 0.6); M_HANG = mat("M_hangar", (0.3, 0.26, 0.2), 0.7); M_DOOR = mat("M_hdoor", (0.16, 0.2, 0.26), 0.5)
    M_SKYN = mat("M_skyn", (0.03, 0.04, 0.12), 1, emit=0.5, emit_col=(0.12, 0.14, 0.4))
    box("lot_ground", (40, 40, 0.1), (XF, 6, -0.05), M_ASPH); box("lot_sky", (90, 0.1, 50), (XF, 26, 20), M_SKYN)
    box("lot_hangar", (10, 5, 6.5), (XF + 0.5, 10.5, 3.25), M_HANG); box("lot_hroof", (10.6, 5.4, 0.4), (XF + 0.5, 10.5, 6.6), M_DARK)
    box("lot_door", (5.2, 0.1, 4.6), (XF + 0.5, 7.96, 2.3), M_DOOR)
    for i in range(9): box(f"lot_slat_{i}", (5.2, 0.12, 0.05), (XF + 0.5, 7.94, 0.5 + i * 0.5), M_DARK)
    box("lot_glow", (4.4, 0.05, 0.5), (XF + 0.5, 7.9, 0.25), M_GLOW)
    cyl("lot_tower", 1.2, 1.8, (XF - 6.2, 12, 9.2), M_HANG); cyl("lot_tower_cap", 1.3, 0.3, (XF - 6.2, 12, 10.2), M_DARK)
    for dx, dy in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)): cyl(f"lot_tleg_{dx}_{dy}", 0.07, 8.4, (XF - 6.2 + dx, 12 + dy, 4.2), M_DARK, verts=8)
    for x in (-4.4, 5.4):
        cyl(f"lot_lamp_{x}", 0.05, 4.2, (XF + x, 6.4, 2.1), M_DARK, verts=10); sphere(f"lot_lampb_{x}", 0.2, (XF + x, 6.4, 4.3), M_GLOW)
        light(f"lot_lampl_{x}", 'POINT', (XF + x, 6.0, 4.0), 500, (1, 0.75, 0.45), 0.4)
    for i, (x, y) in enumerate(((-3.6, 5.2), (-3.2, 5.6), (4.2, 5.0))): box(f"lot_crate_{i}", (0.8, 0.8, 0.8), (XF + x, y, 0.4), M_WOOD, rot=(0, 0, R(12 * i)))
    k = light("lot_key", 'AREA', (XF - 4, -3, 6), 1300, (1.0, 0.85, 0.65), 4); aim(k, (XF, 3, 1))
    f2 = light("lot_fill2", 'AREA', (XF + 5, -2, 3), 260, (0.45, 0.6, 1.0), 4); aim(f2, (XF, 3, 1))
    sp = light("lot_spot", 'SPOT', (XF + 0.6, 1.0, 7), 2200, (1, 0.95, 0.8), 0.3, spot=40); aim(sp, (XF + 0.6, 3.2, 1.2))
build_lot()
dress("lot_night", "sky_night", 70, (XF, 25.8, 16), emit=0.9); dress("lot_skyline", "skyline", 44, (XF, 21, 5.5), emit=0.5)
CAMH = 2.7; CAMW = CAMH * asp("film_camera", 1.0); CAMPOS = (XF + 0.9, 3.4, CAMH / 2)
FCAM = quad("film_camera", CAMW, CAMH, img_mat(A("film_camera"), emit=0.3), loc=CAMPOS)
HOPPER = Vector((CAMPOS[0] - CAMW * 0.36, CAMPOS[1] - 0.05, CAMH * 0.8)); LENS = Vector((CAMPOS[0] + CAMW * 0.42, CAMPOS[1] - 0.05, CAMH * 0.62))
PILE = [quad(f"cashpile_{i}", 0.5, 0.5 / asp("cash_bundle", 1.4), img_mat(A("cash_bundle"), emit=0.35), loc=(XF - 2.1 + 0.3 * (i % 4) + 0.1 * (i // 4), 3.0 - 0.04 * i, 0.16 + 0.24 * (i // 4))) for i in range(11)]
BUNDLES = [quad(f"bundle_{i}", 0.42, 0.42 / asp("cash_bundle", 1.4), img_mat(A("cash_bundle"), emit=0.4), loc=PARK) for i in range(6)]
FLY = [quad(f"fly_{i}", 0.5, 0.5 / asp("clapper" if i % 2 == 0 else "film_reel", 1.0), img_mat(A("clapper" if i % 2 == 0 else "film_reel"), emit=0.4), loc=PARK) for i in range(8)]
SHOVEL = quad("shovel", 0.5, 0.5 / asp("shovel", 0.5), img_mat(A("shovel"), emit=0.35), loc=PARK)
MEGA = quad("megaphone", 0.34, 0.34 / asp("megaphone", 1.3), img_mat(A("megaphone"), emit=0.35), loc=PARK)
GOLDTXT = lambda n, s_, sz: text3d(n, s_, sz, mat("M_" + n, (1, 0.8, 0.2), 0.3, emit=7, emit_col=(1.0, 0.72, 0.15)), PARK, extrude=0.04)
N17 = GOLDTXT("n17", "$17 BILLION+", 0.9); box("n17_board", (9.2, 0.3, 1.7), (XF + 0.5, 8.6, 7.8), M_DARK)

# ------------------------------------------------------------------ SET: the block and the tower
WINS = []
def build_city():
    M_ROADC = mat("M_roadc", (0.04, 0.045, 0.07), 0.5); M_BLD = mat("M_bld", (0.12, 0.13, 0.2), 0.8); M_BLD2 = mat("M_bld2", (0.08, 0.09, 0.15), 0.8)
    M_SKYC = mat("M_skyc", (0.03, 0.04, 0.14), 1, emit=0.55, emit_col=(0.16, 0.14, 0.5)); M_TOW = mat("M_tower", (0.06, 0.05, 0.1), 0.4, 0.6)
    box("ct_road", (60, 30, 0.1), (XB, 2, -0.05), M_ROADC); box("ct_walk", (60, 2.4, 0.16), (XB, 4.8, 0.03), mat("M_walkc", (0.14, 0.14, 0.19), 0.7)); box("ct_sky", (120, 0.1, 70), (XB, 30, 26), M_SKYC)
    box("ct_block", (9, 3, 14), (XB - 2.0, 7.5, 7), M_BLD); box("ct_block_roof", (9.4, 3.3, 0.3), (XB - 2.0, 7.5, 14.1), M_BLD2)
    for r in range(8):
        for c in range(5):
            m = mat(f"M_win_{r}_{c}", (0.3, 0.02, 0.06), 0.3, emit=1.0, emit_col=(0.95, 0.1, 0.24))
            x, z = XB - 2.0 - 3.3 + c * 1.65, 1.9 + r * 1.55
            box(f"ct_win_{r}_{c}", (1.0, 0.06, 0.95), (x, 5.98, z), m); box(f"ct_sill_{r}_{c}", (1.16, 0.2, 0.06), (x, 5.92, z - 0.5), M_BLD2)
            WINS.append((x, z, m.node_tree.nodes["Principled BSDF"], rr.random() * 6))
    box("ct_door", (1.2, 0.08, 1.4), (XB - 2.0, 5.98, 0.7), M_DARK)
    for i, (x, w, h, y) in enumerate(((-11, 6, 18, 10), (-16, 5, 11, 8), (12, 5, 9, 12), (17, 6, 15, 11), (3.2, 2.4, 6, 9.5))): box(f"ct_far_{i}", (w, 3, h), (XB + x, y, h / 2), M_BLD2)
    for i in range(40):
        bx = XB + rr.choice((-11, -16, 12, 17)) + rr.uniform(-2, 2); box(f"ct_farwin_{i}", (0.5, 0.05, 0.6), (bx, rr.choice((6.48, 8.48, 9.48)), rr.uniform(2, 10)), M_GLOW if i % 4 else M_DARK)
    # the tower with a screen for a face
    TXW = XB + 7.2
    box("tw_body", (3.4, 3.2, 17), (TXW, 7.6, 8.5), M_TOW, bevel=0.05); box("tw_base", (4.4, 4.2, 1.2), (TXW, 7.6, 0.6), M_TOW, bevel=0.05)
    box("tw_screen", (2.6, 0.06, 4.2), (TXW, 5.97, 11.4), M_TV); box("tw_door", (1.4, 0.08, 1.7), (TXW, 5.48, 0.85), mat("M_twdoor", (0.6, 0.1, 0.2), 0.3, emit=3, emit_col=(1.0, 0.2, 0.35)))
    light("tw_glow", 'POINT', (TXW, 4.6, 11.4), 2500, (1.0, 0.2, 0.35), 1.0); light("tw_doorl", 'POINT', (TXW, 4.8, 1.0), 400, (1.0, 0.25, 0.4), 0.5)
    for x in (-7.5, -3.0, 2.6):
        cyl(f"ct_lamp_{x}", 0.05, 3.6, (XB + x, 4.0, 1.8), M_DARK, verts=10); sphere(f"ct_lampb_{x}", 0.2, (XB + x, 4.0, 3.7), M_GLOW); light(f"ct_lampl_{x}", 'POINT', (XB + x, 3.7, 3.4), 220, (1, 0.72, 0.42), 0.3)
    k = light("city_key", 'AREA', (XB - 6, -8, 12), 3200, (0.55, 0.65, 1.0), 8); aim(k, (XB, 6, 4))
    f2 = light("city_fill2", 'AREA', (XB + 6, -6, 4), 700, (1.0, 0.45, 0.5), 6); aim(f2, (XB, 6, 3))
    return TXW
TXW = build_city()
dress("ct_night", "sky_night", 120, (XB, 29.8, 28), emit=0.9); dress("ct_skyline", "skyline", 70, (XB, 24, 9), emit=0.5)
CROWN = quad("tw_crown", 3.6, 3.6 / asp("tv_antenna_crown", 1.0), img_mat(A("tv_antenna_crown"), emit=0.5), loc=(TXW, 7.6, 17 + 1.8 / asp("tv_antenna_crown", 1.0) - 0.1))
N325 = GOLDTXT("n325", "325 MILLION", 0.95); box("n325_board", (8.6, 0.3, 1.6), (XB - 2.0, 7.2, 15.3), M_DARK)
N45 = GOLDTXT("n45", "$45\nBILLION", 1.0); N45.data.space_line = 0.85
N15 = GOLDTXT("n15", "$1.5 BILLION", 0.2)
JUMP = [(bill(f"jump_{i}", rr.uniform(0.5, 0.62), PARK, "run", flip=rr.random() < 0.5), w, rr.random() * 3.2, rr.uniform(2.6, 3.6)) for i, w in enumerate(WINS)]
MOUND = [bill(f"mound_{i}", 0.6, (TXW + rr.uniform(-1.6, 1.6), 5.0 - rr.random() * 0.8, 0.3 + rr.random() * 1.1 * (1 - abs(rr.uniform(-1, 1)))), "run", flip=rr.random() < 0.5) for i in range(26)]
for q in MOUND: q.rotation_euler = (0, rr.uniform(-0.7, 0.7), 0)

def city(t):
    for x, z, n, ph in WINS: n.inputs["Emission Strength"].default_value = 0.9 + 0.5 * math.sin(t * 3 + ph) * math.sin(t * 1.3 + ph * 2)
    for q, (x, z, n, ph), off, sp in JUMP:                              # out of the window, down to the pavement, along the street to the tower
        a = (t + off) % 3.2
        if a < 0.25: q.location = (x, 5.8, z - 0.2); q.scale = (a / 0.25,) * 3; continue
        q.scale = (1, 1, 1); a -= 0.25; fall = math.sqrt(2 * z / 9.0)
        if a < fall: q.location = (x + 0.5 * a, 5.6 - 1.3 * min(1, a / 0.4), z - 0.2 + 1.2 * a - 4.5 * a * a if z - 0.2 + 1.2 * a - 4.5 * a * a > 0.3 else 0.3); q.rotation_euler = (0, a * 5, 0); continue
        a -= fall; xx = x + 0.5 * fall + sp * a * 1.9
        q.location = (min(xx, TXW), 4.3 - 0.0 * a + (1.0 * sm((xx - TXW + 2) / 2) if xx > TXW - 2 else 0), 0.3 + 0.06 * abs(math.sin(t * 10 + ph))); q.rotation_euler = (0, 0.16 * math.sin(t * 10 + ph), 0)
        if xx > TXW + 0.3: q.scale = (0.001,) * 3

# ------------------------------------------------------------------ SET: the remote, close
def build_macro():
    box("mc_back", (6, 0.2, 6), (XM, 1.2, 1.5), M_SOFA); box("mc_cush", (6, 1.2, 0.3), (XM, 0.5, 0.3), M_SOFA2, bevel=0.1)
    rem = empty("remote", (XM, 0, 1.0)); rem.rotation_euler = (R(-18), 0, R(6))
    box("rm_body", (0.5, 0.1, 1.5), (0, 0, 0), mat("M_rem", (0.16, 0.17, 0.22), 0.4), parent=rem, bevel=0.06)
    for i in range(9): cyl(f"rm_btn_{i}", 0.045, 0.03, (-0.13 + 0.13 * (i % 3), -0.06, -0.15 - 0.16 * (i // 3)), mat(f"M_rmb{i}", (0.5, 0.52, 0.58), 0.5), rot=(R(90), 0, 0), parent=rem, verts=20)
    btn = cyl("rm_cancel", 0.17, 0.07, (0, -0.07, 0.38), mat("M_cancel", (0.9, 0.08, 0.1), 0.35, emit=1.2, emit_col=(1.0, 0.1, 0.12)), rot=(R(90), 0, 0), parent=rem, verts=40)
    xo = text3d("rm_x", "X", 0.2, mat("M_rmx", (1, 1, 1), 0.4, emit=1.5), (0, 0, 0)); xo.parent = rem; xo.location = (0, -0.112, 0.38)
    k = light("macro_key", 'AREA', (XM - 1.5, -2.5, 2.5), 160, (1.0, 0.5, 0.55), 2.0); aim(k, (XM, 0, 1.0)); f2 = light("macro_fill2", 'AREA', (XM + 1.6, -2.0, 1.0), 50, (0.5, 0.7, 1.0), 2.0); aim(f2, (XM, 0, 1.0))
    return rem, btn
REMOTE, CANCEL = build_macro()
THUMB = (quad("thumb", 0.72, 0.72 / asp("thumb_hand", 1.0), img_mat(art("thumb_hand"), emit=0.5), loc=PARK) if art("thumb_hand") else quad("thumb", 0.42, 0.42, img_mat(T("hand.png"), emit=0.5), loc=PARK)); THARM = quad("thumb_arm", 0.5, 1.6, img_mat(T("limb_ink.png"), emit=0.05), loc=PARK, origin="top")
def macro(t, press):
    """press 0 = thumb away, 1 = on the button."""
    bx, bz = XM + 0.04, 1.36; wob = 0.03 * math.sin(t * 7)
    x = bx + 0.75 * (1 - press) + wob; z = bz - 0.55 * (1 - press) + wob * 0.5; y = -0.35 + 0.18 * (1 - press)
    if art("thumb_hand"): THUMB.location = (x + 0.24, y, z - 0.26); return CANCEL.__setattr__("scale", (1, 1, 1 - 0.5 * max(0, press - 0.9) * 10))
    THUMB.location = (x, y, z); THARM.location = (x + 0.03, y + 0.01, z - 0.05); THARM.rotation_euler = (0, R(-32), 0)
    CANCEL.scale = (1, 1, 1 - 0.5 * max(0, press - 0.9) * 10)

# ------------------------------------------------------------------ shots
f = 1 / FPS; L = {i: LN[i]["start"] for i in LN}; E = {i: LN[i]["end"] for i in LN}; A1, A2, A3, A4 = AS
T17 = wt(1, "seventeen"); T_NEVER = wt(1, "never"); T_COFFEE = wt(2, "coffee"); T_LITTLE = wt(2, "little"); T_WALKS = wt(2, "walks"); T325 = wt(3, "three")
T_TICKET = wt(4, "ticket"); T_AGAIN = wt(4, "again"); T_UNTIL = wt(4, "until"); T_CANCEL = wt(4, "Cancel"); T_THATS = wt(5, "That's"); T_NEXT = wt(5, "next")
T23 = wt(6, "2023"); T_SHARED = wt(6, "shared"); T_BUDDY = wt(6, "buddy"); T_PAYS = wt(6, "pays"); T_ADS = wt(7, "ads"); T25 = wt(7, "those"); T15 = wt(7, "half")
T45 = wt(8, "45"); T_NEARLY = wt(8, "Nearly"); T_THUMB = wt(9, "thumb"); T_NEW = wt(9, "new"); T_LUCK = wt(9, "luck"); T_PRODUCT = wt(9, "product")
C = dict(n1b=T_NEVER - 0.25, a1=A1["start"] - 0.1, n2=L[2] - 0.12, n3=L[3] - 0.12, n4a=L[4] - 0.12, n4b=T_UNTIL - 0.15, a2=A2["start"] - 0.1, n5a=L[5] - 0.12, n5b=T_THATS - 0.15,
         a3=A3["start"] - 0.1, n6=L[6] - 0.12, n7=L[7] - 0.12, n8=L[8] - 0.12, n9a=L[9] - 0.12, n9b=T_NEW - 0.2, a4=A4["start"] - 0.1)
SHOTS = []
def shot(name, t0, t1, cam, cast=(), props=None, fstop=2.8, focus=None, camfn=None, dip=False):
    SHOTS.append(dict(name=name, t0=t0, t1=t1, cam=cam, cast=cast, props=props, fstop=fstop, focus=focus, camfn=camfn, dip=dip))
def who(p, pos, pose, face, walk=(), talk=(), blink=()):
    return dict(p=p, pos=pos if isinstance(pos, list) else [(0, pos)], pose=pose if isinstance(pose, list) else [(0, pose)], face=face if isinstance(face, list) else [(0, face)], walk=walk, talk=talk, blink=blink)
def tv(col, strength):
    TVN.inputs["Emission Color"].default_value = (*col, 1); TVN.inputs["Emission Strength"].default_value = strength
def menu(g=0.0):
    """The TV at rest shows its home screen; g flashes it red as a bill goes in."""
    for o, loc in TILES: o.location = loc
    tv((0.5, 0.04, 0.1), 0.25 + 2.8 * g)
RED = (0.95, 0.1, 0.24)
def pop(o, t, t0, loc, rot=(R(90), 0, 0), size=1.0):
    k = (t - t0) / 0.3; o.location = loc; o.rotation_euler = rot
    o.scale = (0.001,) * 3 if k < 0 else (size * back(min(1, k)) * (1 if (t - t0 > 0.5 or int(t * 30) % 3) else 0.6),) * 3

# --- line 1: the film lot
SHV = (XF - 1.0, 3.1, 0)
def scoop(t):
    """One scoop every 0.8 s: phase 0 down in the pile, 0.5 thrown."""
    return ((t - 0.1) % 0.8) / 0.8
def p1a(t, st):
    u = scoop(t); h = SHOW_P.hand("r", *st["show"])
    SHOVEL.location = (h.x + 0.1, h.y - 0.05, h.z + 0.05); SHOVEL.rotation_euler = (0, R(40 - 110 * sm(u / 0.5) if u < 0.5 else -70 + 110 * sm((u - 0.5) / 0.5)), 0); SHOVEL.scale = (1.5, 1.5, 1.5)
    for i, b in enumerate(BUNDLES):
        a = (t - 0.5 - 0.4 * i) % 2.4
        if a > 0.7 or t < 0.5 + 0.4 * i: continue
        k = a / 0.7; p = Vector((SHV[0] + 0.5, 3.1, 1.5)).lerp(HOPPER, k); p.z += 1.1 * 4 * k * (1 - k); b.location = p; b.rotation_euler = (0, k * 9 + i, 0)
    for i, q in enumerate(FLY):
        a = (t - 0.9 - 0.33 * i) % 2.64
        if a > 1.3 or t < 0.9 + 0.33 * i: continue
        k = a / 1.3; d = Vector((1.6 + 0.5 * (i % 3), -2.6 - 0.4 * (i % 2), 1.4 + 0.5 * (i % 4))); p = LENS + d * k; p.z -= 1.2 * k * k
        q.location = p; q.rotation_euler = (0, k * 7 * (1 if i % 2 else -1), 0); q.scale = (0.6 + 1.3 * k,) * 3
    pop(N17, t, T17, (XF + 0.5, 8.38, 7.8))
    FCAM.location = (CAMPOS[0] + 0.012 * math.sin(t * 31), CAMPOS[1], CAMPOS[2] + 0.012 * math.sin(t * 37)); FCAM.rotation_euler = (0, R(1.5 * math.sin(t * 9)), 0)
def show_scoop(t0, t1):
    out = []; t = t0
    while t < t1:
        out += [(t, P(sl=10, el=40, sr=30, er=30, lean=10, tilt=6)), (t + 0.32, P(sl=20, el=60, sr=110, er=20, lean=-8, tilt=-6, sq=1.04)), (t + 0.55, P(sl=20, el=60, sr=120, er=10, lean=-6))]; t += 0.8
    return out
shot("1a lot", 0, C["n1b"], [(0, (XF - 1.5, 0.1, 1.0), (XF - 0.85, 3.2, 1.2), 30), (T17 - 0.2, (XF - 0.3, -4.2, 1.6), (XF + 0.2, 3.4, 2.2), 26), (C["n1b"], (XF - 0.1, -5.6, 2.2), (XF + 0.4, 6.0, 4.4), 24)],
     [who(SHOW_P, SHV, show_scoop(0.1, C["n1b"]), [(0, "grin"), (1.4, "happy")])], p1a, fstop=4)
GH, GS = (XF - 0.8, 0.3, 0), (XF + 0.75, 0.6, 0)
def p1b(t, st):
    h = HERO_P.hand("r", *st["hero"]); WALLET.location = (h.x + 0.04, h.y - 0.05, h.z + 0.08); WALLET.scale = (0.8, 0.8, 0.8)
    h2 = SHOW_P.hand("l", *st["show"]); MEGA.location = (h2.x - 0.08, h2.y - 0.05, h2.z + 0.02); MEGA.scale = (-1, 1, 1)
    N17.location = (XF + 0.5, 8.38, 7.8); N17.rotation_euler = (R(90), 0, 0)
t = C["n1b"]; wag = [(t + 0.5 + 0.22 * i, P(sl=-30, el=-20, sr=(150 if i % 2 else 120), er=20, tilt=(7 if i % 2 else -7))) for i in range(14)]
shot("1b not for sale", C["n1b"], C["a1"], [(t, (XF - 0.1, -3.5, 1.05), (XF - 0.05, 0.5, 1.0), 32), (C["a1"], (XF - 0.1, -3.0, 1.05), (XF - 0.05, 0.5, 1.0), 32)],
     [who(HERO_P, GH, [(t, P(sr=70, er=30, lean=4)), (t + 1.5, P(sr=76, er=24, lean=6, tilt=4)), (wt(1, "So"), P(sr=30, er=60, tilt=-6))], [(t, "happy"), (t + 1.2, "confused"), (wt(1, "So"), "side_eye")]),
      who(SHOW_P, GS, [(t, P(sl=-30, el=-20, sr=40, er=60))] + wag, [(t, "grin"), (t + 0.5, "sly")])], p1b, fstop=4)
t = C["a1"]
shot("a1 paying", C["a1"], C["n2"], [(t, (XF - 0.5, -1.6, 1.0), (XF - 0.8, 0.3, 0.98), 34), (C["n2"], (XF - 0.52, -1.45, 1.0), (XF - 0.8, 0.3, 0.99), 34)],
     [who(HERO_P, GH, [(t, P(sr=30, er=60)), (t + 0.3, P(sl=-60, el=-60, sr=60, er=60, tilt=8))], "confused", talk=[(A1["start"], A1["end"])])],
     lambda t, st: (WALLET.__setattr__("location", HERO_P.hand("r", *st["hero"]) + Vector((0.04, -0.05, 0.08))), WALLET.__setattr__("scale", (0.8, 0.8, 0.8))), fstop=2, dip=True)

# --- line 2: one little bill walks into the TV
SITP = P(sl=14, el=60, sr=-14, er=-60)
def room(t, st, buddy=False, popcorn=True):
    sit_legs("hero", SEAT_H)
    if buddy: sit_legs("bud", SEAT_B)
    if popcorn: POPCORN.location = (XL - 0.92, SY - 0.25, SEAT + 0.2)
    WALLET.location = (XL - 1.0, 0.55, 0.52); CAL.location = (XL + 0.15, 3.12, 2.15)
def bill_to_tv(q, t, t0, start=None):
    """Out of the wallet, along the table, down to the floor, across the rug and into the screen. Returns 0..1 as it enters."""
    a = t - t0; tgt = scr_w(-0.2, -0.1, -0.12)
    if a < 0: return 0
    if a < 0.5: q.location = (XL - 1.0, 0.5, 0.56 + 0.16 * sm(a / 0.5)); q.scale = (1.25, 1.25 * sm(a / 0.4), 1.25); return 0
    a -= 0.5
    if a < 1.0: q.location = (XL - 0.95 + 0.85 * a, 0.5, 0.53 + 0.02 * abs(math.sin(a * 14))); q.rotation_euler = (0, 0.12 * math.sin(a * 14), 0); q.scale = (-1.25, 1.25, 1.25); return 0
    a -= 1.0
    if a < 0.4: u = a / 0.4; p = Vector((XL - 0.1, 0.5, 0.53)).lerp(Vector((XL + 0.3, 0.9, 0.14)), u); p.z += 0.25 * 4 * u * (1 - u); q.location = p; q.scale = (-1.25, 1.25, 1.25); return 0
    a -= 0.4
    if a < 0.9: u = a / 0.9; p = Vector((XL + 0.3, 0.9, 0.14)).lerp(Vector((XL + 1.0, 1.7, 0.14)), u); p.z += 0.03 * abs(math.sin(a * 16)); q.location = p; q.rotation_euler = (0, 0.15 * math.sin(a * 16), 0); q.scale = (-1.25, 1.25, 1.25); return 0
    a -= 0.9; u = min(1, a / 0.45); p = Vector((XL + 1.0, 1.7, 0.14)).lerp(tgt, u); p.z += 0.5 * 4 * u * (1 - u) * 0.6; q.location = p; k = 1 - sm((u - 0.7) / 0.3); q.scale = (-1.25 * k, 1.25 * k, 1.25 * k)
    return sm((u - 0.6) / 0.4) * (1 if a < 0.9 else max(0, 1 - (a - 0.9) / 0.5))
T_B1 = T_LITTLE - 0.9
def p2(t, st):
    room(t, st); g = bill_to_tv(TIP[0], t, T_B1); menu(g)
t = C["n2"]
shot("2 the bill", C["n2"], C["n3"], [(t, (XL - 0.6, -1.5, 0.95), (XL - 0.95, 0.55, 0.55), 40), (T_B1 + 0.5, (XL - 0.7, -1.3, 0.85), (XL - 0.9, 0.55, 0.58), 44), (T_B1 + 1.6, (XL - 0.2, -1.6, 0.8), (XL - 0.1, 0.55, 0.5), 40),
                                           (T_B1 + 2.9, (XL + 0.2, -1.6, 0.8), (XL + 0.9, 1.6, 0.6), 30), (C["n3"], (XL + 0.5, -0.9, 0.95), (XL + 1.35, 2.1, 1.0), 30)],
     [who(HERO_P, seat(HERO_P, SEAT_H), SITP, [(t, "happy"), (t + 2.5, "grin")], blink=(t + 1.3,))], p2, fstop=2.8, dip=True)
# --- line 3: 325 million accounts
def p3(t, st): city(t); pop(N325, t, T325, (XB - 2.0, 6.98, 15.3))
t = C["n3"]
shot("3 the block", C["n3"], C["n4a"], [(t, (XB - 2.4, -1.5, 5.5), (XB - 2.2, 6, 6.2), 34), (T325, (XB - 1.0, -9, 4.0), (XB - 0.5, 6, 8.2), 24), (C["n4a"], (XB + 1.2, -12.5, 2.4), (XB + 1.6, 6, 8.0), 24)], [], p3, fstop=5.6, dip=True)
# --- line 4: again and again, until one button
FLIPS = [T_AGAIN - 0.9, T_AGAIN - 0.2, T_AGAIN + 0.5]
def p4a(t, st):
    room(t, st); g = 0
    for i, (q, tf) in enumerate(zip(HERO[:1] + TIP[:2], FLIPS)):
        a = t - tf
        if 0 <= a < 1.4:
            u = a / 1.4; p = Vector((XL - 0.4, 0.95, 0.14)).lerp(scr_w(-0.2, -0.1, -0.12), sm(u)); p.z += 0.04 * abs(math.sin(a * 16)) + 0.5 * sm((u - 0.7) / 0.3) * (1 - sm((u - 0.7) / 0.3)) * 4 * 0.3
            k = 1 - sm((u - 0.8) / 0.2); q.location = p; q.scale = (1.25 * k,) * 3 if q in TIP else (0.5 * k,) * 3; g = max(g, sm((u - 0.75) / 0.25))
        pg = CALPG[i]
        if 0 <= a < 1.0: pg.location = (XL + 0.15 + 0.8 * a, 3.0 - 1.2 * a, 2.1 - 1.8 * a * a + 0.4 * a); pg.rotation_euler = (a * 3, a * 4, a * 2)
    menu(g)
t = C["n4a"]
shot("4a again", C["n4a"], C["n4b"], [(t, (XL - 0.3, -3.0, 1.2), (XL - 0.25, 1.8, 1.1), 24), (C["n4b"], (XL - 0.1, -2.6, 1.2), (XL + 0.0, 1.9, 1.15), 25)],
     [who(HERO_P, seat(HERO_P, SEAT_H), [(t, SITP), (T_TICKET, P(sl=14, el=60, sr=20, er=-100, tilt=4)), (T_AGAIN, SITP)], [(t, "happy"), (T_AGAIN - 0.9, "side_eye"), (T_AGAIN + 0.6, "confused")])], p4a, fstop=4)
def p4b(t, st): macro(t, 0.55 * sm((t - C["n4b"]) / 0.8) + 0.3 * sm((t - T_CANCEL + 0.1) / 0.3))
t = C["n4b"]
shot("4b button", C["n4b"], C["a2"], [(t, (XM + 0.5, -3.6, 1.2), (XM, 0, 1.1), 44), (T_CANCEL, (XM + 0.25, -2.4, 1.3), (XM + 0.02, 0, 1.3), 48), (C["a2"], (XM + 0.2, -2.2, 1.32), (XM + 0.02, 0, 1.32), 48)], [], p4b, fstop=2.4, dip=True)
t = C["a2"]
shot("a2 anytime", C["a2"], C["n5a"], [(t, (XL - 1.0, -0.2, 1.0), (SEAT_H, SY - 0.2, 0.95), 36), (C["n5a"], (XL - 1.02, -0.05, 1.0), (SEAT_H, SY - 0.2, 0.96), 36)],
     [who(HERO_P, seat(HERO_P, SEAT_H), [(t, SITP), (t + 0.3, P(sl=-70, el=-50, sr=70, er=50, tilt=7))], "happy", talk=[(A2["start"], A2["end"])])], lambda t, st: (room(t, st), menu()), fstop=2.2)
# --- line 5: keep your thumb off that button
SHTV = (XL + 2.1, 3.0)
def p5a(t, st):
    room(t, st); menu()
    if "show" in st: h = SHOW_P.hand("l", *st["show"]); MEGA.location = (h.x - 0.08, h.y - 0.05, h.z + 0.04); MEGA.scale = (-1.2, 1.2, 1.2)
t = C["n5a"]
shot("5a showman", C["n5a"], C["n5b"], [(t, (XL + 0.3, -2.4, 1.3), (XL + 0.6, 2.4, 1.2), 28), (C["n5b"], (XL + 0.35, -1.6, 1.3), (XL + 0.6, 2.6, 1.25), 28)],
     [who(HERO_P, seat(HERO_P, SEAT_H), SITP, [(t, "side_eye")]),
      who(SHOW_P, [(t, (XL + 1.5, 2.9, 0)), (t + 0.45, (XL + 0.45, 2.75, 0)), (C["n5b"], (XL + 0.45, 2.75, 0))],
          [(t, P(sl=-20, el=-40, sr=20, er=40)), (t + 0.5, P(sl=-150, el=-20, sr=150, er=20, sq=1.06)), (wt(5, "keep"), P(sl=-60, el=-70, sr=110, er=30, lean=-6, tilt=-6)), (wt(5, "thumb"), P(sl=-60, el=-70, sr=80, er=40, lean=-10, tilt=-8))],
          [(t, "shock"), (wt(5, "keep"), "worried"), (wt(5, "thumb") + 0.3, "side_eye_l")])], p5a, fstop=3.2)
def screen_show(t, t_cliff, t_count):
    """What plays on the TV: the cliffhanger, then the countdown to the next episode. Returns the screen colour."""
    if t < t_count:
        CLIFF.location = (-0.22, 0, -0.02); k = sm((t - t_cliff) / 0.3)
        HANGER.location = (0.03, -0.004, -0.14 + 0.02 * math.sin(t * 6)); HANGER.rotation_euler = (0, R(9 * math.sin(t * 4.2)), 0); HANGER.scale = (1.7 * k, 1.7 * k, 1.7 * k)
        return (0.2, 0.4, 0.85), 1.0
    a = t - t_count; d = 2.1; u = min(1, a / d)
    if u < 1: BAR_BG.location = (0, -0.002, -0.33); BAR.location = (-0.6 * (1 - u), -0.004, -0.33); BAR.scale = (max(0.001, u), 1, 1)
    n = 3 - min(2, int(u * 3)); RINGC.location = (0, -0.004, 0.02); RINGC.rotation_euler = (R(90), 0, 0); RINGC.scale = (1 + 0.15 * (1 - ((u * 3) % 1)),) * 3
    if u < 1:
        o = NUMS[n]; o.location = (0, -0.006, 0.02); o.rotation_euler = (R(90), 0, 0); o.scale = (1 + 0.4 * max(0, 1 - ((u * 3) % 1) / 0.25),) * 3; return (0.05, 0.05, 0.1), 0.6
    RINGC.location = PARK
    if a - d < 0.15: return (1.0, 0.6, 0.7), 2.6
    CLIFF.location = (-0.22, 0, -0.02); HANGER.location = (0.03, -0.004, -0.14 + 0.02 * math.sin(t * 6)); HANGER.rotation_euler = (0, R(9 * math.sin(t * 4.2)), 0); HANGER.scale = (1.7, 1.7, 1.7)
    if a - d < 0.9: PLAY.location = (0.2, -0.01, 0.2); PLAY.rotation_euler = (R(90), R(90), 0); PLAY.scale = (1 + 0.5 * max(0, 1 - (a - d - 0.15) / 0.2),) * 3
    return (0.2, 0.4, 0.85), 1.0
T_COUNT5 = T_NEXT - 0.5
def p5b(t, st): room(t, st); tv(*screen_show(t, C["n5b"], T_COUNT5))
def tvcam(dist, lz=0.0, lx=0.0):
    c = scr_w(lx, lz, -dist); return (c.x, c.y, c.z)
t = C["n5b"]
shot("5b cliffhanger", C["n5b"], C["a3"], [(t, tvcam(2.6, 0.1), tuple(scr_w(0, 0)), 34), (T_COUNT5, tvcam(2.0, 0.05), tuple(scr_w(0, 0)), 36), (C["a3"], tvcam(1.8, 0.02), tuple(scr_w(0, 0)), 36)], [], p5b, fstop=4)
t = C["a3"]
shot("a3 one more", C["a3"], C["n6"], [(t, (XL - 1.8, 0.3, 1.08), (SEAT_H, SY - 0.2, 1.1), 40), (C["n6"], (XL - 1.78, 0.42, 1.08), (SEAT_H, SY - 0.2, 1.1), 41)],
     [who(HERO_P, seat(HERO_P, SEAT_H), [(t, P(sl=14, el=60, sr=70, er=40)), (t + 0.5, P(sl=14, el=60, sr=-14, er=-60, sq=0.93, lean=-4))], [(t, "worried"), (t + 0.5, "happy")], talk=[(A3["start"], A3["end"])])],
     lambda t, st: (room(t, st), menu()), fstop=2.2, dip=True)
# --- line 6: shared passwords
SHS = (XL - 0.92, SY + 0.82)
def p6(t, st):
    room(t, st, buddy=True, popcorn=False); menu(); city(t); N325.location = (XB - 2.0, 6.98, 15.3); N325.rotation_euler = (R(90), 0, 0)
    hb = BUD_P.hand("l", *st["bud"]); POPCORN.location = (hb.x - 0.02, hb.y - 0.06, hb.z + 0.02); POPCORN.scale = (1.1, 1.1, 1.1)
    if st["show"][1][2] > -1.0:
        h = SHOW_P.hand("r", *st["show"]); TAG.location = PARK; READER.location = (h.x + 0.03, h.y - 0.05, h.z - 0.04)
    if t > T_BUDDY + 0.2 and t < T_PAYS + 0.3:
        h2 = BUD_P.hand("r", *st["bud"]); CARD.location = (h2.x + 0.02, h2.y - 0.05, h2.z + 0.06); CARD.rotation_euler = (0, R(-20), 0)
    a = t - T_PAYS - 0.1
    if a > 0:                                                          # a bill leaves the buddy's pocket too
        u = min(1, a / 1.3); p = Vector((SEAT_B + 0.1, SY - 0.55, SEAT + 0.1)).lerp(scr_w(-0.2, -0.1, -0.12), sm(u)); p.z += 0.4 * 4 * u * (1 - u) * 0.5
        k = 1 - sm((u - 0.85) / 0.15); HERO[1].location = p; HERO[1].scale = (0.5 * k,) * 3; menu(sm((u - 0.8) / 0.2) * k)
READER = quad("card_reader", 0.2, 0.2 / asp("card_reader", 0.7), img_mat(A("card_reader"), emit=0.4), loc=PARK)
t = C["n6"]
shot("6 buddy", C["n6"], C["n7"], [(t, (XL - 0.9, -2.6, 1.2), (XL - 0.9, SY, 0.95), 30), (T_SHARED, (XL - 0.85, -2.2, 1.3), (XL - 0.85, SY, 1.1), 30), (C["n7"], (XL - 0.7, -1.9, 1.25), (XL - 0.6, SY, 1.05), 30)],
     [who(HERO_P, seat(HERO_P, SEAT_H), SITP, [(t, "happy"), (T_SHARED, "side_eye"), (T_PAYS, "grin")]),
      who(BUD_P, seat(BUD_P, SEAT_B), [(t, P(sl=-20, el=-90, sr=30, er=100)), (t + 0.7, P(sl=-20, el=-90, sr=40, er=130, tilt=4)), (T_SHARED + 0.4, P(sl=-20, el=-90, sr=150, er=20, sq=1.06)), (T_BUDDY + 0.3, P(sl=-20, el=-90, sr=20, er=70)), (T_PAYS, P(sl=-20, el=-90, sr=10, er=110, tilt=-6))],
          [(t, "happy"), (t + 0.7, "laugh"), (T_SHARED + 0.35, "shock"), (T_BUDDY + 0.4, "worried")]),
      who(SHOW_P, [(t, (SHS[0], SHS[1], -2.0)), (T_SHARED - 0.1, (SHS[0], SHS[1], -2.0)), (T_SHARED + 0.35, (SHS[0], SHS[1], 0.22)), (C["n7"], (SHS[0], SHS[1], 0.22))],
          [(t, P(sl=-20, el=-30, sr=20, er=30)), (T_SHARED + 0.5, P(sl=-150, el=-20, sr=24, er=10, lean=6)), (T_BUDDY, P(sl=-30, el=-60, sr=30, er=-4, lean=10, tilt=6))], [(t, "grin"), (T_BUDDY, "sly")])], p6, fstop=3.2)
# --- line 7: ads
HATP = scr_w(0.15, -0.72, -0.5)
def p7(t, st):
    room(t, st); tv((1.0, 0.45, 0.12), 0.7); k = back(min(1, max(0, (t - C["n7"] - 0.15) / 0.3))); POSTER.location = (0, -0.004, 0); POSTER.scale = (k, k, k)
    h = SHOW_P.hand("r", *st["show"]); HAT.location = (h.x + 0.02, h.y - 0.06, h.z + 0.14)
    for i, c in enumerate(COINS + EXTRA):
        a = (t - T_ADS - 0.11 * i) % 1.45
        if t < T_ADS + 0.11 * i or a > 0.75: continue
        u = a / 0.75; p = scr_w(-0.3 + 0.07 * (i % 9), -0.2, -0.08).lerp(Vector(HAT.location) + Vector((0, 0, 0.1)), u); p.z += 0.35 * 4 * u * (1 - u); c.location = p; c.rotation_euler = (u * 9 + i, u * 6, 0)
    hp = Vector(HAT.location); pop(N15, t, T15, (hp.x - 0.35, hp.y - 0.25, hp.z + 0.62), rot=(R(90), 0, TVYAW * 0.6))
HAT = quad("gold_hat", 0.46, 0.46 / asp("showman_hat", 1.0), img_mat(A("showman_hat"), emit=0.45), loc=PARK); EXTRA = [coin(f"adcoin_{i}", PARK) for i in range(6)]
t = C["n7"]; _s7 = scr_w(-0.72, 0, -0.32); SH7 = (_s7.x, _s7.y)
shot("7 ads", C["n7"], C["n8"], [(t, tvcam(3.0, 0.1, -0.25), tuple(scr_w(-0.25, 0.0)), 30), (T_ADS, tvcam(2.9, 0.05, -0.35), tuple(scr_w(-0.3, -0.05)), 30), (C["n8"], tvcam(2.8, 0.0, -0.4), tuple(scr_w(-0.3, -0.1)), 30)],
     [who(SHOW_P, [(t, (SH7[0], SH7[1], -1.6)), (T_ADS - 0.5, (SH7[0], SH7[1], -1.6)), (T_ADS - 0.1, (SH7[0], SH7[1], -0.42)), (C["n8"], (SH7[0], SH7[1], -0.42))],
          [(t, P(sl=-20, el=-40, sr=60, er=40)), (T_ADS, P(sl=-20, el=-40, sr=96, er=6, lean=6)), (T15, P(sl=-150, el=-20, sr=96, er=6, lean=6, sq=1.05))], [(t, "grin"), (T15, "laugh")])], p7, fstop=4, dip=True)
# --- line 8: add it up
def p8(t, st):
    city(t); N325.location = (XB - 2.0, 6.98, 15.3); N325.rotation_euler = (R(90), 0, 0); pop(N45, t, T45, (TXW, 5.9, 7.2))
t = C["n8"]
shot("8 tower", C["n8"], C["n9a"], [(t, (XB + 2.2, -2.0, 0.6), (TXW - 1.0, 5, 3.5), 24), (T45, (XB + 3.0, -5.0, 2.6), (TXW - 0.3, 6, 7.6), 26), (C["n9a"], (XB + 3.8, -7.5, 5.0), (TXW, 6, 10.2), 30)], [], p8, fstop=5.6, dip=True)
# --- line 9: that's the product
def p9a(t, st): macro(t, 0.3 + 0.62 * sm((t - C["n9a"]) / (C["n9b"] - C["n9a"] - 0.1)))
t = C["n9a"]
shot("9a thumb", C["n9a"], C["n9b"], [(t, (XM + 0.4, -3.2, 1.15), (XM, 0, 1.15), 46), (C["n9b"], (XM + 0.2, -2.0, 1.32), (XM + 0.03, 0, 1.33), 50)], [], p9a, fstop=2.4)
T_COUNT9 = C["n9b"] - 1.7
def p9b(t, st): room(t, st); tv(*screen_show(t, -99, T_COUNT9))
t = C["n9b"]
shot("9b new episode", C["n9b"], C["a4"], [(t, tvcam(2.4, 0.05), tuple(scr_w(0, 0)), 36), (t + 0.9, tvcam(2.4, 0.05), tuple(scr_w(0, 0)), 36), (T_LUCK - 0.1, (XL + 0.0, -3.0, 1.2), (XL + 0.0, 1.8, 1.1), 24), (C["a4"], (XL - 0.1, -2.6, 1.2), (XL - 0.3, 1.8, 1.05), 25)],
     [who(HERO_P, seat(HERO_P, SEAT_H), [(t, P(sl=14, el=60, sr=90, er=30, lean=6)), (T_LUCK, P(sl=14, el=60, sr=60, er=40, lean=2)), (T_PRODUCT, P(sl=14, el=60, sr=-14, er=-60, sq=0.92, lean=-6))], [(t, "worried"), (T_LUCK, "side_eye"), (T_PRODUCT + 0.2, "happy")]),
      who(SHOW_P, [(t, (XL + 1.5, 2.9, 0)), (T_LUCK, (XL + 1.5, 2.9, 0)), (T_LUCK + 0.4, (XL + 0.45, 2.75, 0)), (C["a4"], (XL + 0.45, 2.75, 0))],
          [(t, P(sl=-20, el=-40, sr=20, er=40)), (T_PRODUCT, P(sl=-20, el=-40, sr=150, er=20, tilt=6))], [(t, "grin"), (T_PRODUCT, "sly")])], p9b, fstop=3.2)
def pa4(t, st):
    room(t, st); menu(); k = back(min(1, max(0, (t - A4["start"] - 0.15) / 0.35)))
    PEEK[0].location = (XL - 1.0, 0.5, 0.56 + 0.2 * k); PEEK[0].scale = (1.3, 1.3, 1.3); PEEK[0].rotation_euler = (0, R(8 * math.sin(t * 2.5)), 0)
t = C["a4"]
shot("a4 next month", C["a4"], DUR + 0.2, [(t, (XL - 0.7, -1.6, 0.95), (XL - 1.0, 0.55, 0.62), 40), (DUR + 0.2, (XL - 0.8, -1.2, 0.88), (XL - 1.0, 0.55, 0.62), 42)],
     [who(HERO_P, seat(HERO_P, SEAT_H), SITP, "happy", talk=[(A4["start"], A4["end"])])], pa4, fstop=2.8)

# ------------------------------------------------------------------ second angles: no shot holds one view for more than about three seconds
ins(T17 - 0.15, C["n1b"], [(T17 - 0.15, (XF - 0.2, -4.4, 1.4), (XF + 0.4, 6, 3.9), 24), (C["n1b"], (XF - 0.1, -5.4, 2.0), (XF + 0.4, 6, 4.4), 24)], 5.6)                 # up at the sign
ins(C["n4a"], T_TICKET + 0.95, [(C["n4a"], (XL - 0.55, 0.0, 1.05), (SEAT_H, SY - 0.2, 0.98), 34), (T_TICKET + 0.95, (XL - 0.6, 0.15, 1.05), (SEAT_H, SY - 0.2, 0.99), 35)], 2.4)  # you, close
ins(FLIPS[1] - 0.1, C["n4b"], [(FLIPS[1] - 0.1, (XL + 0.1, 0.0, 0.25), (XL + 0.7, 1.7, 0.6), 24), (C["n4b"], (XL + 0.16, 0.15, 0.27), (XL + 0.74, 1.7, 0.64), 24)], 4)       # on the rug, the bills march to the screen
_t = wt(5, "Keep") - 0.1
ins(_t, C["n5b"], [(_t, (XL + 0.3, 0.7, 1.4), (XL + 0.62, 2.75, 1.36), 38), (C["n5b"], (XL + 0.34, 0.9, 1.4), (XL + 0.62, 2.75, 1.37), 40)], 2.4)                              # the showman, worried
ins(T23 - 0.1, T_SHARED + 0.25, [(T23 - 0.1, (XL - 2.0, -0.3, 0.8), (XL - 0.9, SY, 1.05), 30), (T_SHARED + 0.25, (XL - 1.9, -0.1, 0.82), (XL - 0.9, SY, 1.08), 31)], 3.2)         # the sofa from low on the left
ins(T_SHARED + 0.25, T_BUDDY + 0.9, [(T_SHARED + 0.25, (XL - 0.15, 0.2, 1.22), (XL - 0.62, SY + 0.3, 1.25), 36), (T_BUDDY + 0.9, (XL - 0.2, 0.4, 1.22), (XL - 0.62, SY + 0.3, 1.25), 38)], 2.8)  # the showman and the buddy
ins(T_ADS + 0.3, T25 + 0.2, [(T_ADS + 0.3, tvcam(1.5, -0.2, -0.15), tuple(scr_w(-0.15, -0.3)), 34), (T25 + 0.2, tvcam(1.35, -0.2, -0.2), tuple(scr_w(-0.18, -0.3)), 35)], 2.8)   # coins out of the screen
ins(T15 - 0.15, C["n8"], [(T15 - 0.15, tvcam(2.7, -0.6, -0.3), tuple(scr_w(-0.3, 0.06)), 30), (C["n8"], tvcam(2.55, -0.6, -0.3), tuple(scr_w(-0.3, 0.08)), 30)], 2.8)       # the hat fills up
ins(T45 - 0.1, T45 + 1.5, [(T45 - 0.1, (TXW - 2.6, -3.2, 0.7), (TXW - 0.2, 6, 6.2), 20), (T45 + 1.5, (TXW - 2.3, -4.0, 0.8), (TXW - 0.2, 6, 6.6), 20)], 5.6)
ins(C["n6"], T23 - 0.1, [(C["n6"], (XB - 0.5, -7.0, 2.2), (XB - 1.6, 6, 6.0), 30), (T23 - 0.1, (XB - 1.0, -4.5, 3.0), (XB - 1.8, 6, 6.6), 34)], 5.6)                               # the same homes, from the street                                # up the tower
ins(T_NEARLY - 0.05, C["n9a"], [(T_NEARLY - 0.05, (TXW - 2.8, 2.4, 0.45), (TXW - 0.3, 4.8, 0.75), 28), (C["n9a"], (TXW - 2.5, 2.7, 0.5), (TXW - 0.2, 4.9, 0.8), 30)], 4)        # the bills walk in at the door

# ------------------------------------------------------------------ apply one time
cam_d = bpy.data.cameras.new("CAM"); cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36; cam_d.clip_start = 0.05; cam_d.clip_end = 500; cam_d.dof.use_dof = True
CAMO = bpy.data.objects.new("CAM", cam_d); COL.objects.link(CAMO); S.camera = CAMO
LIGHTS = [o for o in bpy.data.objects if o.type == 'LIGHT']
LOOSE = ([WALLET, POPCORN, SHOVEL, MEGA, N17, N325, N45, N15, HAT, READER, THUMB, THARM, CARD, CLIFF, HANGER, POSTER, BAR, BAR_BG, RINGC, PLAY] + list(NUMS.values()) + list(LEGS.values())
         + [o for o, _ in TILES] + CALPG + BUNDLES + FLY + HERO + TIP + PEEK + COINS + EXTRA)
FILM = os.path.join(OUT, "film"); os.makedirs(FILM, exist_ok=True)
def shot_at(t):
    for s in SHOTS:
        if s["t0"] <= t < s["t1"]: return s
    return SHOTS[-1]
def apply(t):
    s = shot_at(t)
    for p in CAST: p.root.location = PARK
    for o in LOOSE: o.location = PARK; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
    THARM.rotation_euler = (0, 0, 0); FCAM.location = CAMPOS; CANCEL.scale = (1, 1, 1); tv(RED, 1.10)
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
    if HOME_T:                                                        # the hoodie at home, the vest outside
        home = "hero" in st and s["name"] not in ("1b not for sale", "a1 paying"); HOME_T.hide_render = not home; HERO_P.torso.hide_render = home
    if s["props"]: s["props"](t, st)
    for o in LIGHTS: o.hide_render = abs(o.location.x - loc[0]) > 18

def render(t, path, scale=100):
    S.frame_set(int(round(t * FPS)) + 1); apply(t); S.render.resolution_percentage = scale
    S.render.image_settings.file_format = 'PNG'; S.render.filepath = path; bpy.ops.render.render(write_still=True)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["sheet"]; mode = ARGS[0]
if mode == "events":
    ev = dict(dur=DUR, cuts=all_cuts(SHOTS), dips=[round(s["t1"], 3) for s in SHOTS if s["dip"]], shots=[[s["name"], round(s["t0"], 2), round(s["t1"], 2)] for s in SHOTS],
              sfx=[["cash", 0.6], ["cash", 1.4], ["pop", T17], ["paper", T_B1 + 0.2], ["pop", T_B1 + 3.2], ["pop", T325], ["paper", FLIPS[0]], ["paper", FLIPS[1]], ["paper", FLIPS[2]], ["pop", T_CANCEL],
                   ["pop", C["n5a"] + 0.45], ["beep", T_COUNT5], ["pop", T_SHARED + 0.35], ["beep", T_PAYS], ["cash", T_ADS + 0.3], ["pop", T15], ["pop", T45], ["beep", T_COUNT9], ["pop", T_COUNT9 + 2.1], ["paper", A4["start"] + 0.15], ["boom", T17], ["boom", T325], ["boom", T45]])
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
